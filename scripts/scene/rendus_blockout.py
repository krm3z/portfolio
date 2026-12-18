"""Rendus de l'arrêt 1 (blockout) : argile depuis chaque caméra, silhouettes de nuit, vues de dessus.

Lancement (sans fenêtre, le fichier n'est pas modifié) :
  blender.exe --background blender/scene.blend --python scripts/scene/rendus_blockout.py

Sortie : making-of/phase-03/blockout/brut/*.png (converties en WebP et assemblées par scripts/scene-planches.mjs).
- argile : une matière grise unique, ciel gris, soleil doux ; la vitre est masquée pour voir l'intérieur ;
- nuit : albédos de la nuit tombée, ciel en dégradé et brouillard FogExp2 recalculés dans le compositeur depuis
  la profondeur (la passe Mist de Blender ne fait pas d'exp²), lumières intérieures, halo sur les sources ambre ;
- dessus : orthographiques, pour la vue cotée (annotée par le script Node).
"""

import json
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
import commun  # noqa: E402

SORTIE = commun.chemin("making-of", "phase-03", "blockout", "brut")
BUREAU, MOBILE = (1440, 900), (780, 1688)  # le mobile est rendu en 2× de 390 × 844
INTERIEURES = ("ACCUEIL", "APROPOS", "COMPETENCES", "CONTACT")


def ambiance_nuit() -> dict:
    with open(commun.chemin("design", "ambiance.json"), encoding="utf-8") as f:
        return json.load(f)["choisi"]["valeurs"]


def argile() -> bpy.types.Material:
    mat = commun.materiau("MAT_ARGILE_RENDU", "#A3A5A7", 0.75)
    return mat


def monde(nom: str, couleur: tuple, force: float) -> bpy.types.World:
    w = bpy.data.worlds.get(nom) or bpy.data.worlds.new(nom)
    fond = next(n for n in w.node_tree.nodes if n.bl_idname == "ShaderNodeBackground")
    fond.inputs["Color"].default_value = couleur
    fond.inputs["Strength"].default_value = force
    return w


def lumiere(sc: bpy.types.Scene, nom: str, genre: str, position, energie: float, couleur=(1, 1, 1), taille: float = 1.0, regard=None) -> bpy.types.Object:
    donnees = bpy.data.lights.new(nom, genre)
    donnees.energy = energie
    donnees.color = couleur[:3]
    if genre == "AREA":
        donnees.size = taille
    obj = bpy.data.objects.new(nom, donnees)
    obj.location = Vector(position)
    if regard is not None:
        obj.rotation_mode = "QUATERNION"
        obj.rotation_quaternion = Vector(regard).normalized().to_track_quat("-Z", "Y")
    sc.collection.objects.link(obj)
    return obj


def jouer(clip: str, image: int) -> None:
    rig = bpy.data.objects["RIG_interieur"]
    ad = rig.animation_data
    action = next(a for a in bpy.data.actions if a.name == clip or a.name.split("|")[-1] == clip or a.name.startswith(clip + "_") or a.name.endswith("_" + clip))
    ad.action = action
    if len(getattr(action, "slots", [])):
        ad.action_slot = action.slots[0]
    for sc in bpy.data.scenes:
        sc.frame_set(image)


def poser_avatar(frappe: bool) -> None:
    """Accueil, à propos, contact : sitIdle face à la vitre ; compétences : typing, chaise à -90°."""
    with open(commun.chemin("blender", "avatar-offsets.json"), encoding="utf-8") as f:
        dec = json.load(f)["assise"]["decalage_racine_depuis_ANCHOR_SEAT"]["blender"]
    c = commun.cotes()
    bpy.data.objects["CHAISE_PIVOT"].rotation_euler = (0, 0, math.radians(c["interieur"]["rotationChaiseFrappe"]) if frappe else 0)
    bpy.data.objects["RIG_interieur"].location = dec["typing" if frappe else "sitIdle"]
    jouer("typing" if frappe else "sitIdle", 120 if frappe else 1)


def compositeur_nuit(sc: bpy.types.Scene, nuit: dict) -> None:
    """Ciel en dégradé + brouillard FogExp2 (1 − exp(−(densité × profondeur)²)) + halo sur l'ambre."""
    sc.view_layers[0].use_pass_z = True
    sc.render.film_transparent = True
    g = bpy.data.node_groups.new("COMPOSITEUR_NUIT", "CompositorNodeTree")
    g.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    n, lien = g.nodes, g.links.new
    rl = n.new("CompositorNodeRLayers")
    rl.scene = sc

    def maths(op, a, b=None, valeur=None):
        m = n.new("ShaderNodeMath")
        m.operation = op
        lien(a, m.inputs[0])
        if b is not None:
            lien(b, m.inputs[1])
        if valeur is not None:
            m.inputs[1].default_value = valeur
        return m.outputs[0]

    def melange(facteur, a, b):
        m = n.new("ShaderNodeMix")
        m.data_type = "RGBA"
        lien(facteur, m.inputs[0])
        if isinstance(a, tuple):
            m.inputs[6].default_value = a
        else:
            lien(a, m.inputs[6])
        if isinstance(b, tuple):
            m.inputs[7].default_value = b
        else:
            lien(b, m.inputs[7])
        return m.outputs[2]

    profondeur = rl.outputs["Depth"]
    dd = maths("MULTIPLY", profondeur, valeur=nuit["brouillard"]["densite"])
    brouillard = maths("SUBTRACT", maths("EXPONENT", maths("MULTIPLY", maths("POWER", dd, valeur=2.0), valeur=-1.0)), valeur=0.0)
    part = n.new("ShaderNodeMath")
    part.operation = "SUBTRACT"
    part.inputs[0].default_value = 1.0
    lien(brouillard, part.inputs[1])
    voile = melange(part.outputs[0], rl.outputs["Image"], commun.lineaire(nuit["brouillard"]["couleur"]))
    coords = n.new("CompositorNodeImageCoordinates")
    lien(rl.outputs["Image"], coords.inputs[0])
    sep = n.new("ShaderNodeSeparateXYZ")
    lien(coords.outputs["Normalized"], sep.inputs[0])
    hauteur = n.new("ShaderNodeMapRange")
    hauteur.inputs["From Min"].default_value = 0.3
    hauteur.inputs["From Max"].default_value = 1.0
    hauteur.interpolation_type = "SMOOTHSTEP"
    lien(sep.outputs["Y"], hauteur.inputs["Value"])
    ciel = melange(hauteur.outputs[0], commun.lineaire(nuit["ciel"]["horizon"]), commun.lineaire(nuit["ciel"]["haut"]))
    image = melange(rl.outputs["Alpha"], ciel, voile)
    halo = n.new("CompositorNodeGlare")
    try:
        halo.inputs["Type"].default_value = "Bloom"
    except (TypeError, KeyError):
        pass
    halo.inputs["Threshold"].default_value = nuit["post"]["bloom"]["seuil"]
    halo.inputs["Strength"].default_value = 0.6
    lien(image, halo.inputs["Image"])
    sortie = n.new("NodeGroupOutput")
    lien(halo.outputs["Image"], sortie.inputs[0])
    sc.compositing_node_group = g


def rendre(sc: bpy.types.Scene, camera: str, taille: tuple, nom: str, echantillons: int = 32) -> str:
    sc.camera = bpy.data.objects[camera]
    sc.render.resolution_x, sc.render.resolution_y = taille
    sc.render.resolution_percentage = 100
    sc.eevee.taa_render_samples = echantillons
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    fichier = os.path.join(SORTIE, nom + ".png")
    sc.render.filepath = fichier
    bpy.ops.render.render(write_still=True, scene=sc.name)
    return fichier


def preparer_argile() -> None:
    clair = monde("MONDE_ARGILE", (0.55, 0.56, 0.57, 1.0), 1.0)
    for sc in bpy.data.scenes:
        sc.world = clair
        sc.view_layers[0].material_override = argile()
        sc.render.film_transparent = False
        sc.compositing_node_group = None
        lumiere(sc, f"SOLEIL_ARGILE_{sc.name}", "SUN", (0, 0, 50), 2.5, regard=(0.45, 0.75, -0.6))
    lumiere(bpy.data.scenes["INTERIEUR"], "PLAFONNIER_ARGILE", "AREA", (0.3, 2.8, 3.6), 600.0, taille=3.0, regard=(0, 0, -1))
    bpy.data.objects["FENETRE"].hide_render = True


def preparer_nuit(nuit: dict) -> None:
    lum = nuit["lumieres"]
    sombre = monde("MONDE_NUIT", commun.lineaire(lum["hemisphere"]["ciel"]), 0.5)
    ambre = commun.lineaire(nuit["fenetre"]["emissif"])
    for sc in bpy.data.scenes:
        sc.world = sombre
        sc.view_layers[0].material_override = None
        for obj in [o for o in sc.collection.objects if o.name.startswith(("SOLEIL_ARGILE", "PLAFONNIER_ARGILE"))]:
            bpy.data.objects.remove(obj, do_unlink=True)
        compositeur_nuit(sc, nuit)
    bpy.data.objects["FENETRE"].hide_render = False
    ext = bpy.data.scenes["EXTERIEUR"]
    lumiere(ext, "LUNE", "SUN", (0, 0, 50), 0.35, commun.lineaire(lum["directionnelle"]["couleur"]), regard=(0.3, 0.6, -0.75))
    reperes = bpy.data.scenes["INTERIEUR"]["reperes_interieur"]
    # Réglage provisoire du blockout (la vraie lumière se règle à l'arrêt 2) : vitrage lisible en ambre, feu non brûlé.
    feu = next(n for n in bpy.data.materials["EMI_FEU"].node_tree.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
    feu.inputs["Emission Strength"].default_value = 2.0
    for sc in bpy.data.scenes:  # lumières intérieures (aux ancres ANCHOR_LIGHT_*) : elles éclairent aussi la neige devant la vitre
        lumiere(sc, f"LAMPE_{sc.name}", "POINT", reperes["lampe"], 60.0, ambre)
        lumiere(sc, f"FEU_{sc.name}", "POINT", reperes["feu"], 50.0, ambre)
        lumiere(sc, f"ECRAN_{sc.name}", "AREA", reperes["centre_ecran"], 4.0, commun.lineaire("#F7D3A0"), 0.6, regard=reperes["normale_ecran"])
        lumiere(sc, f"FACADE_{sc.name}", "AREA", (0.0, 0.3, 2.2), 12.0, commun.lineaire(lum["directionnelle"]["couleur"]), 4.0, regard=(0, 1, 0))


def cameras_dessus() -> list:
    ext = bpy.data.scenes["EXTERIEUR"]
    vues = []
    # Le plan de la cabane est une coupe à 2,40 m (comme un plan d'architecte) : le toit ne cache plus l'intérieur.
    for nom, centre, echelle, coupe in (("DESSUS_TERRAIN", (0, 0), 130.0, None), ("DESSUS_CABANE", (0, 2.2), 14.0, 2.4)):
        donnees = bpy.data.cameras.new(nom)
        donnees.type = "ORTHO"
        donnees.ortho_scale = echelle
        donnees.clip_end = 1000
        if coupe is not None:
            donnees.clip_start = 200 - coupe
        obj = bpy.data.objects.new(nom, donnees)
        obj.location = (centre[0], centre[1], 200)
        ext.collection.objects.link(obj)
        vues.append((nom, centre, echelle))
    return vues


def main() -> dict:
    os.makedirs(SORTIE, exist_ok=True)
    fichiers = []
    c = commun.cotes()
    # 1. Argile depuis chaque caméra (bureau et mobile)
    preparer_argile()
    for nom in c["cameras"]:
        cle = nom.removeprefix("ANCHOR_CAM_")
        base = cle.removesuffix("_MOBILE")
        interieure = base in INTERIEURES
        poser_avatar(frappe=(base == "COMPETENCES"))
        sc = bpy.data.scenes["INTERIEUR" if interieure else "EXTERIEUR"]
        taille = MOBILE if cle.endswith("_MOBILE") else BUREAU
        fichiers.append(rendre(sc, "CAM_" + cle, taille, "argile-" + cle.lower().replace("_", "-")))
    # 2. Vues de dessus (argile). Pour le plan de la cabane, tout ce qui est au-dessus de la coupe est masqué :
    #    coupé par la caméra, le toit porterait encore son ombre sur l'intérieur.
    poser_avatar(frappe=False)
    vues = cameras_dessus()
    au_dessus = ("CABANE_TOIT", "NEIGE_TOIT", "NEIGE_CHEMINEE", "CHEMINEE_EXT", "DOUBLAGE", "POUTRES", "CABANE_PIGNON", "PIGNON_INT")
    # Vue de dessus : moteur Workbench, à plat, une teinte par matière et des contours. En argile sous un ciel
    # uniforme, toutes les faces horizontales ont la même luminosité et le plan devient illisible.
    ext = bpy.data.scenes["EXTERIEUR"]
    ext.render.engine = "BLENDER_WORKBENCH"
    ext.display.shading.light = "FLAT"
    ext.display.shading.color_type = "MATERIAL"
    ext.display.shading.show_object_outline = True
    ext.display.shading.object_outline_color = (0.05, 0.05, 0.06)
    ext.display.shading.show_cavity = False
    ext.view_layers[0].material_override = None
    for nom, _, _ in vues:
        coupe = nom == "DESSUS_CABANE"
        for o in au_dessus:
            bpy.data.objects[o].hide_render = coupe
        fichiers.append(rendre(ext, nom, (1600, 1600), nom.lower().replace("_", "-"), 16))
    for o in au_dessus:
        bpy.data.objects[o].hide_render = False
    ext.render.engine = "BLENDER_EEVEE"
    ext.view_layers[0].material_override = argile()
    # 3. Silhouettes de nuit (extérieur) et accueil de nuit
    preparer_nuit(ambiance_nuit())
    for cle in ("GENESE", "LARGE", "ARRIVEE", "LARGE_MOBILE"):
        taille = MOBILE if cle.endswith("_MOBILE") else BUREAU
        fichiers.append(rendre(bpy.data.scenes["EXTERIEUR"], "CAM_" + cle, taille, "nuit-" + cle.lower().replace("_", "-"), 48))
    fichiers.append(rendre(bpy.data.scenes["INTERIEUR"], "CAM_ACCUEIL", BUREAU, "nuit-accueil", 48))
    infos = {"vues_dessus": [{"nom": n, "centre": list(ct), "echelle_m": e, "pixels": 1600} for n, ct, e in vues], "fichiers": [os.path.basename(f) for f in fichiers]}
    with open(os.path.join(SORTIE, "rendus.json"), "w", encoding="utf-8") as f:
        json.dump(infos, f, ensure_ascii=False, indent=2)
    return infos


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=False))
