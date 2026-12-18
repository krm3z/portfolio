"""Ciel et brouillard de la nuit tombée (étape G), pour les rendus Cycles. Le site refait la même chose en code.

Ciel (monde MONDE_NUIT) : les rayons de caméra voient un dégradé selon la hauteur angulaire (horizon → haut du ciel
à 30°) et un voile de nuages très doux ; les autres rayons gardent la lumière d'ambiance uniforme d'eclairage.py.
Brouillard (compositeur) : FogExp2 de ambiance.json sur tout ce qui n'est pas le ciel, plus des nappes de brume à
des hauteurs fixes (la « brume basse » de l'ambiance) lues dans la passe Position de Cycles. Halo sur l'ambre.
Réglages : blender/scene-cotes.json → ciel.
"""

import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import commun  # noqa: E402

LOIN = 1.0e5  # au-delà, la profondeur est celle du ciel (pas de géométrie)


def _maths(nt, op: str, a, b=None):
    m = nt.nodes.new("ShaderNodeMath")
    m.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            m.inputs[i].default_value = v
        else:
            nt.links.new(v, m.inputs[i])
    return m.outputs[0]


def _plage(nt, valeur, de_min: float, de_max: float):
    m = nt.nodes.new("ShaderNodeMapRange")
    m.interpolation_type = "SMOOTHSTEP"
    m.inputs["From Min"].default_value = de_min
    m.inputs["From Max"].default_value = de_max
    nt.links.new(valeur, m.inputs["Value"])
    return m.outputs["Result"]


def _melange(nt, facteur, a, b):
    m = nt.nodes.new("ShaderNodeMix")
    m.data_type = "RGBA"
    nt.links.new(facteur, m.inputs[0])
    for i, v in ((6, a), (7, b)):
        if isinstance(v, tuple):
            m.inputs[i].default_value = v
        else:
            nt.links.new(v, m.inputs[i])
    return m.outputs[2]


def monde(nuit: dict, reglages: dict) -> None:
    """Ajoute au monde MONDE_NUIT le ciel vu par la caméra (dégradé par l'élévation et nuages doux)."""
    w = bpy.data.worlds["MONDE_NUIT"]
    nt = w.node_tree
    fond = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeBackground")
    for n in [n for n in nt.nodes if n.label == "ciel"]:
        nt.nodes.remove(n)
    avant = set(nt.nodes)
    ambiance = tuple(fond.inputs["Color"].default_value)
    direction = nt.nodes.new("ShaderNodeTexCoord").outputs["Generated"]  # dans un monde : la direction du rayon
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(direction, sep.inputs[0])
    elevation = _plage(nt, sep.outputs["Z"], 0.0, math.sin(math.radians(reglages["hautDegres"])))
    degrade = _melange(nt, elevation, commun.lineaire(nuit["ciel"]["horizon"]), commun.lineaire(nuit["ciel"]["haut"]))
    # Nuages : un bruit projeté sur un plafond (direction / hauteur), atténué près de l'horizon et au zénith
    plafond = nt.nodes.new("ShaderNodeVectorMath")
    plafond.operation = "DIVIDE"
    nt.links.new(direction, plafond.inputs[0])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")  # (x, y) / (z + 0,12) : projection sur un plafond de nuages
    hauteur = _maths(nt, "ADD", sep.outputs["Z"], 0.12)
    for axe in ("X", "Y"):
        nt.links.new(hauteur, comb.inputs[axe])
    comb.inputs["Z"].default_value = 1.0
    nt.links.new(comb.outputs[0], plafond.inputs[1])
    bruit = nt.nodes.new("ShaderNodeTexNoise")
    bruit.inputs["Scale"].default_value = reglages["nuages"]["echelle"]
    bruit.inputs["Detail"].default_value = 6.0
    bruit.inputs["Roughness"].default_value = 0.55
    nt.links.new(plafond.outputs[0], bruit.inputs["Vector"])
    voile = _maths(nt, "MULTIPLY", _maths(nt, "SUBTRACT", bruit.outputs["Fac"], 0.5), reglages["nuages"]["contraste"])
    voile = _maths(nt, "MULTIPLY", voile, _plage(nt, sep.outputs["Z"], 0.02, 0.25))
    eclat = _maths(nt, "ADD", voile, 1.0)
    ciel = nt.nodes.new("ShaderNodeMix")
    ciel.data_type, ciel.blend_type = "RGBA", "MULTIPLY"
    ciel.inputs[0].default_value = 1.0
    nt.links.new(degrade, ciel.inputs[6])
    gris = nt.nodes.new("ShaderNodeCombineColor")
    for canal in ("Red", "Green", "Blue"):
        nt.links.new(eclat, gris.inputs[canal])
    nt.links.new(gris.outputs[0], ciel.inputs[7])
    camera = nt.nodes.new("ShaderNodeLightPath").outputs["Is Camera Ray"]
    nt.links.new(_melange(nt, camera, ambiance, ciel.outputs[2]), fond.inputs["Color"])
    for n in set(nt.nodes) - avant:
        n.label = "ciel"


def compositeur(sc: bpy.types.Scene, nuit: dict, reglages: dict) -> None:
    """Brouillard exp² hors du ciel, nappes de brume par la hauteur (passe Position), halo sur l'ambre."""
    vl = sc.view_layers[0]
    vl.use_pass_z = True
    vl.use_pass_position = True
    sc.render.film_transparent = False
    ancien = sc.compositing_node_group
    g = bpy.data.node_groups.new("COMPOSITEUR_CIEL", "CompositorNodeTree")
    g.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = g.nodes.new("CompositorNodeRLayers")
    rl.scene = sc
    profondeur = rl.outputs["Depth"]
    sol = _maths(g, "LESS_THAN", profondeur, LOIN)  # 1 sur la géométrie, 0 sur le ciel
    dd = _maths(g, "MULTIPLY", profondeur, nuit["brouillard"]["densite"])
    clair = _maths(g, "EXPONENT", _maths(g, "MULTIPLY", _maths(g, "POWER", dd, 2.0), -1.0))  # part non voilée
    sep = g.nodes.new("ShaderNodeSeparateXYZ")
    g.links.new(rl.outputs["Position"], sep.inputs[0])
    for nappe in reglages["nappes"]:
        epaisseur = _maths(g, "SUBTRACT", 1.0, _plage(g, _maths(g, "ABSOLUTE", _maths(g, "SUBTRACT", sep.outputs["Z"], nappe["hauteur"])), 0.0, nappe["demiEpaisseur"]))
        loin = _plage(g, profondeur, nappe["debut"], nappe["pleine"])
        part = _maths(g, "MULTIPLY", _maths(g, "MULTIPLY", epaisseur, loin), nappe["opacite"])
        clair = _maths(g, "MULTIPLY", clair, _maths(g, "SUBTRACT", 1.0, part))
    voile = _maths(g, "MULTIPLY", _maths(g, "SUBTRACT", 1.0, clair), sol)
    image = _melange(g, voile, rl.outputs["Image"], commun.lineaire(nuit["brouillard"]["couleur"]))
    halo = g.nodes.new("CompositorNodeGlare")
    try:
        halo.inputs["Type"].default_value = "Bloom"
    except (TypeError, KeyError):
        pass
    halo.inputs["Threshold"].default_value = nuit["post"]["bloom"]["seuil"]
    halo.inputs["Strength"].default_value = 0.6
    g.links.new(image, halo.inputs["Image"])
    sortie = g.nodes.new("NodeGroupOutput")
    g.links.new(halo.outputs["Image"], sortie.inputs[0])
    sc.compositing_node_group = g
    if ancien is not None and ancien.users == 0:
        bpy.data.node_groups.remove(ancien)
