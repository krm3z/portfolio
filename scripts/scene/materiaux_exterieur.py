"""Matières de l'extérieur détaillé (étape G), appelées par materiaux.py.

- Modèles Poly Haven (lanterne, rochers) : textures grises de travail sur leurs propres UV ; neige posée sur le
  dessus des rochers selon la normale du monde.
- MAT_GLACE : stalactites, glace grise lisse et translucide.
- MAT_TERRAIN : neige proche et lointaine mêlées, roche selon le masque de pente et d'affleurements, chemin tassé.
- MAT_NEIGE (toit, perron, cheminée) : la texture photo ne garde que 30 % de son contraste (ses traces sombres
  ressemblaient à du bois sur le toit) ; une ondulation douce la remplace.
- MAT_SAPIN et MAT_MONTAGNES : gris sombre ou neige selon la couleur de sommets NEIGE.
Aucune teinte : tout reste gris (contrôle de la DA dans materiaux.py) ; l'ambre ne vient que des EMI_*.
"""

import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import commun  # noqa: E402

# matière → (préfixe des textures, rugosité de base, force de la normale, métal) ; UV du modèle
MODELES = {
    "MAT_LANTERNE": ("lanterne", 0.35, 0.6, 1.0),
    "MAT_ROCHER_07": ("rocher-07", 0.75, 1.0, 0.0),
    "MAT_ROCHER_09": ("rocher-09", 0.75, 1.0, 0.0),
    "MAT_BLOC_01": ("bloc-01", 0.75, 1.0, 0.0),
}
NEIGE_SUR_ROCHERS = 0.62  # la neige tient sur les faces dont la normale monte à plus de ~52° (cos > 0,62)
# Neige poudreuse : part du contraste des photos gardée (le reste vient de la couleur de la DA, #6F7377)
CONTRASTE_NEIGE = {"MAT_NEIGE": 0.3, "terrain": 0.45}
ONDULATION = 0.06  # variation douce de la neige (± 6 %), comme des congères à l'échelle de quelques mètres


def _maths(nt, op: str, a, b=None):
    """Nœud Math : a et b sont des sorties de nœuds ou des nombres."""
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


def _melange(nt, facteur, a, b, genre: str = "RGBA"):
    """Nœud Mix de a vers b : couleurs (RGBA), vecteurs (VECTOR) ou nombres (FLOAT)."""
    m = nt.nodes.new("ShaderNodeMix")
    m.data_type = genre
    entrees, sortie = {"RGBA": ((6, 7), 2), "VECTOR": ((4, 5), 1), "FLOAT": ((2, 3), 0)}[genre]
    if isinstance(facteur, (int, float)):
        m.inputs[0].default_value = facteur
    else:
        nt.links.new(facteur, m.inputs[0])
    for i, v in zip(entrees, (a, b)):
        if isinstance(v, (tuple, int, float)):
            m.inputs[i].default_value = v[:3] if genre == "VECTOR" else v
        else:
            nt.links.new(v, m.inputs[i])
    return m.outputs[sortie]


def _plage(nt, valeur, de_min: float, de_max: float):
    """Map Range en smoothstep de [de_min, de_max] vers [0, 1]."""
    m = nt.nodes.new("ShaderNodeMapRange")
    m.interpolation_type = "SMOOTHSTEP"
    m.inputs["From Min"].default_value = de_min
    m.inputs["From Max"].default_value = de_max
    nt.links.new(valeur, m.inputs["Value"])
    return m.outputs["Result"]


def _bruit_centre(nt, vecteur, echelle: float, detail: float = 4.0):
    """Bruit de Perlin centré sur 0 (de -0,5 à 0,5 environ)."""
    b = nt.nodes.new("ShaderNodeTexNoise")
    b.inputs["Scale"].default_value = echelle
    b.inputs["Detail"].default_value = detail
    nt.links.new(vecteur, b.inputs["Vector"])
    return _maths(nt, "SUBTRACT", b.outputs["Fac"], 0.5)


def _ondule(nt, couleur, vecteur, echelle: float):
    """Multiplie une couleur par 1 ± ONDULATION (bruit doux) : la neige ne paraît pas plate ni répétée."""
    facteur = _maths(nt, "ADD", 1.0, _maths(nt, "MULTIPLY", _bruit_centre(nt, vecteur, echelle, 2.0), 2 * ONDULATION))
    gris = nt.nodes.new("ShaderNodeCombineColor")
    for canal in ("Red", "Green", "Blue"):
        nt.links.new(facteur, gris.inputs[canal])
    m = nt.nodes.new("ShaderNodeMix")
    m.data_type, m.blend_type = "RGBA", "MULTIPLY"
    m.inputs[0].default_value = 1.0
    nt.links.new(couleur, m.inputs[6])
    nt.links.new(gris.outputs["Color"], m.inputs[7])
    return m.outputs[2]


def neige_douce(neige_hexa: str) -> None:
    """MAT_NEIGE : la photo ne garde que CONTRASTE_NEIGE de son contraste, normale atténuée, ondulation douce."""
    nt = bpy.data.materials["MAT_NEIGE"].node_tree
    bsdf = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
    photo = bsdf.inputs["Base Color"].links[0].from_socket
    adoucie = _melange(nt, CONTRASTE_NEIGE["MAT_NEIGE"], commun.lineaire(neige_hexa), photo)
    position = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    nt.links.new(_ondule(nt, adoucie, position, 0.7), bsdf.inputs["Base Color"])
    for n in nt.nodes:
        if n.bl_idname == "ShaderNodeNormalMap":
            n.inputs["Strength"].default_value = 0.15


def _nouvel_arbre(nom: str):
    """Vide la matière et renvoie (arbre, BSDF principled déjà relié à la sortie)."""
    mat = bpy.data.materials[nom]
    nt = mat.node_tree
    nt.nodes.clear()
    sortie, bsdf = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], sortie.inputs["Surface"])
    return nt, bsdf


def neige_dessus(nom: str, neige_hexa: str) -> None:
    """Neige sur le dessus des rochers : la normale du monde décide, le bord est cassé par un bruit."""
    nt = bpy.data.materials[nom].node_tree
    bsdf = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
    couleur = bsdf.inputs["Base Color"].links[0].from_socket
    rugosite = bsdf.inputs["Roughness"].links[0].from_socket
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep.inputs[0])
    monte = _maths(nt, "ADD", sep.outputs["Z"], _maths(nt, "MULTIPLY", _bruit_centre(nt, geo.outputs["Position"], 1.8), 0.5))
    part = _plage(nt, monte, NEIGE_SUR_ROCHERS - 0.08, NEIGE_SUR_ROCHERS + 0.08)
    nt.links.new(_melange(nt, part, couleur, commun.lineaire(neige_hexa)), bsdf.inputs["Base Color"])
    nt.links.new(_melange(nt, part, rugosite, 0.95, "FLOAT"), bsdf.inputs["Roughness"])


def glace(hexa: str) -> None:
    """Stalactites : glace grise, lisse et translucide."""
    nt, p = _nouvel_arbre("MAT_GLACE")
    p.inputs["Base Color"].default_value = commun.lineaire(hexa)
    p.inputs["Roughness"].default_value = 0.08
    p.inputs["Transmission Weight"].default_value = 0.8
    p.inputs["IOR"].default_value = 1.31


def terrain(neige_hexa: str) -> None:
    """Neige proche (3 m) et lointaine (14 m) mêlées contre la répétition ; roche (4 m) selon MASQUE.R (pente
    > 38° et affleurements), bord cassé par un bruit ; chemin tassé (MASQUE.G) 18 % plus sombre.
    UV du terrain : X et Y en mètres (terrain.py)."""
    nt, bsdf = _nouvel_arbre("MAT_TERRAIN")
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UVMap"

    def carte(fichier: str, tuile: float, donnees: bool = False):
        echelle = nt.nodes.new("ShaderNodeVectorMath")
        echelle.operation = "SCALE"
        nt.links.new(uv.outputs["UV"], echelle.inputs[0])
        echelle.inputs["Scale"].default_value = 1.0 / tuile
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = commun.image(fichier, donnees=donnees)
        nt.links.new(echelle.outputs["Vector"], tex.inputs["Vector"])
        return tex.outputs["Color"]

    def relief(couleur, force: float):
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = force
        nm.uv_map = "UVMap"
        nt.links.new(couleur, nm.inputs["Color"])
        return nm.outputs["Normal"]

    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "MASQUE"
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(attr.outputs["Color"], sep.inputs[0])
    # Bord de la roche : un bruit large (0,35) et un bruit fin (1,6) pour qu'il ne soit jamais une courbe nette
    bord = _maths(nt, "ADD", _maths(nt, "MULTIPLY", _bruit_centre(nt, uv.outputs["UV"], 0.35, 6.0), 0.6), _maths(nt, "MULTIPLY", _bruit_centre(nt, uv.outputs["UV"], 1.6, 3.0), 0.3))
    roche = _plage(nt, _maths(nt, "ADD", sep.outputs["Red"], bord), 0.42, 0.62)
    # Roche saupoudrée : des plaques de neige restent posées dans la roche (la roche affleure, elle n'est pas nue)
    texture_roche = carte("roche-couleur.jpg", 4.0)
    tache = _maths(nt, "ADD", _bruit_centre(nt, uv.outputs["UV"], 0.9, 4.0), _maths(nt, "MULTIPLY", _bruit_centre(nt, uv.outputs["UV"], 3.0, 3.0), 0.5))
    plaques = _plage(nt, _maths(nt, "ADD", tache, _maths(nt, "MULTIPLY", sep.outputs["Red"], -0.1)), -0.06, 0.06)
    roche = _maths(nt, "MULTIPLY", roche, _maths(nt, "SUBTRACT", 1.0, _maths(nt, "MULTIPLY", plaques, 0.8)))
    photos = _melange(nt, 0.35, carte("neige-couleur.jpg", 3.0), carte("neige-loin-couleur.jpg", 14.0))
    neige = _melange(nt, CONTRASTE_NEIGE["terrain"], commun.lineaire(neige_hexa), photos)
    neige = _ondule(nt, neige, uv.outputs["UV"], 0.06)
    base = _melange(nt, roche, neige, texture_roche)
    tasse = _maths(nt, "SUBTRACT", 1.0, _maths(nt, "MULTIPLY", sep.outputs["Green"], 0.18))
    gris = nt.nodes.new("ShaderNodeCombineColor")
    for canal in ("Red", "Green", "Blue"):
        nt.links.new(tasse, gris.inputs[canal])
    teinte = nt.nodes.new("ShaderNodeMix")
    teinte.data_type, teinte.blend_type = "RGBA", "MULTIPLY"
    teinte.inputs[0].default_value = 1.0
    nt.links.new(base, teinte.inputs[6])
    nt.links.new(gris.outputs["Color"], teinte.inputs[7])
    nt.links.new(teinte.outputs[2], bsdf.inputs["Base Color"])
    normale = _melange(nt, roche, relief(carte("neige-normale.jpg", 3.0, True), 0.22), relief(carte("roche-normale.jpg", 4.0, True), 0.9), "VECTOR")
    nt.links.new(normale, bsdf.inputs["Normal"])
    nt.links.new(_melange(nt, roche, 0.95, 0.88, "FLOAT"), bsdf.inputs["Roughness"])


def neige_par_couleur(nom: str, sombre: str, neige_hexa: str, contraste: float, echelle_bruit: float) -> None:
    """Gris sombre ou neige selon la couleur de sommets NEIGE ; le bord est cassé par un bruit (coordonnées objet)."""
    nt, bsdf = _nouvel_arbre(nom)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "NEIGE"
    coords = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    valeur = _maths(nt, "ADD", attr.outputs["Fac"], _maths(nt, "MULTIPLY", _bruit_centre(nt, coords, echelle_bruit), contraste))
    part = _plage(nt, valeur, 0.4, 0.6)
    nt.links.new(_melange(nt, part, commun.lineaire(sombre), commun.lineaire(neige_hexa)), bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.93


def appliquer(m: dict, principled_texture) -> list:
    """Règle toutes les matières de l'extérieur présentes dans le fichier ; renvoie leurs noms."""
    faites = []
    for nom, (prefixe, rugosite, normale, metal) in MODELES.items():
        if nom in bpy.data.materials:
            principled_texture(nom, prefixe, rugosite, normale, metal)
            if nom != "MAT_LANTERNE":
                neige_dessus(nom, m["MAT_NEIGE"])
            faites.append(nom)
    reglages = [
        ("MAT_NEIGE", lambda: neige_douce(m["MAT_NEIGE"])),
        ("MAT_GLACE", lambda: glace(m["MAT_GLACE"])),
        ("MAT_TERRAIN", lambda: terrain(m["MAT_NEIGE"])),
        ("MAT_SAPIN", lambda: neige_par_couleur("MAT_SAPIN", m["MAT_SAPIN"], m["MAT_NEIGE"], 0.5, 3.0)),
        ("MAT_MONTAGNES", lambda: neige_par_couleur("MAT_MONTAGNES", m["MAT_ROCHE"], m["MAT_NEIGE"], 0.45, 0.08)),
    ]
    for nom, regler in reglages:
        if nom in bpy.data.materials:
            regler()
            faites.append(nom)
    return faites
