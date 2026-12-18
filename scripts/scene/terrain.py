"""Terrain de 120 × 120 m (scène EXTERIEUR, collection TERRAIN), chemin tassé et PATH_AVATAR. Blockout.

Bruits de mathutils.noise (les mêmes qu'A.N.T. Landscape) à graine fixe : le terrain se refait à l'identique.
La cabane est posée sur un épaulement d'un sommet ; le terrain descend vers la droite (+X) et vers l'avant (-Y).
Couleur de sommets MASQUE : R = roche (pente > 38° et affleurements), G = chemin tassé. Elle préfigure la texture
de données. Étape G : affleurements de roche (bruit, pentes > 16°), maillage réduit à ≈ 40 000 triangles en gardant
le détail près de la cabane, du chemin et du premier plan des caméras, UV en mètres (X, Y) pour les textures.
"""

import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector, noise

sys.path.insert(0, os.path.dirname(__file__))
import chemin  # noqa: E402
import commun  # noqa: E402


def lisse(a, b, x):
    """smoothstep de a à b, sur des tableaux numpy."""
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def bruit_brut(t: dict, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Bruit de relief (hetero_terrain) et bruit fin, bruts, à graine fixe."""
    br = t["bruit"]
    noise.seed_set(t["graine"])
    brut = np.array([noise.hetero_terrain(Vector((a * br["echelle"], b * br["echelle"], 0.0)), br["H"], br["lacunarite"], br["octaves"], br["decalage"], noise_basis="PERLIN_ORIGINAL") for a, b in zip(x, y)])
    fin = np.array([noise.noise(Vector((a * br["echelleFine"], b * br["echelleFine"], 3.7))) for a, b in zip(x, y)])
    return brut, fin


def relief(t: dict, x: np.ndarray, y: np.ndarray, stats: tuple[float, float]) -> np.ndarray:
    """Hauteur brute : plan incliné, sommet, falaise à droite, bruits atténués près de la cabane.

    `stats` = moyenne et écart type du bruit sur toute la grille : le même réglage pour un point isolé du chemin.
    """
    p, so, fa, br, ep = t["pente"], t["sommet"], t["falaise"], t["bruit"], t["epaulement"]
    h = p["parMetreX"] * x + p["parMetreY"] * y
    h += so["hauteur"] * np.exp(-((x - so["x"]) ** 2 + (y - so["y"]) ** 2) / (2 * so["rayon"] ** 2))
    h -= fa["chute"] * lisse(fa["x"] - fa["largeur"] / 2, fa["x"] + fa["largeur"] / 2, x) * (1 - lisse(fa["yMax"] - 6, fa["yMax"] + 6, y))
    brut, fin = bruit_brut(t, x, y)
    r = np.hypot(x - ep["centre"][0], y - ep["centre"][1])
    attenuation = lisse(ep["rayonPlat"], ep["rayonRaccord"] + 8, r)
    h += attenuation * (br["amplitude"] * (brut - stats[0]) / stats[1] + br["amplitudeFine"] * fin)
    # Épaulement : un replat de neige à la hauteur de la première marche, raccordé en douceur.
    raccord = lisse(ep["rayonPlat"], ep["rayonRaccord"], r)
    return ep["hauteurNeige"] + (h - ep["hauteurNeige"]) * raccord


def affleurements(t: dict, x: np.ndarray, y: np.ndarray, pente: np.ndarray) -> np.ndarray:
    """Roche qui perce la neige sur les pentes moyennes, jamais sur l'épaulement.

    Deux octaves de bruit : les grandes taches (≈ 9 m) et un contour déchiqueté (≈ 3 m) ; une seule octave
    donnait des ellipses lisses, comme des taches d'huile.
    """
    af, ep = t["affleurements"], t["epaulement"]
    noise.seed_set(af["graine"])
    e = af["echelle"]
    b = np.array([noise.noise(Vector((a * e, c * e, 0.5))) + 0.5 * noise.noise(Vector((a * e * 3.1, c * e * 3.1, 2.5))) for a, c in zip(x, y)])
    r = np.hypot(x - ep["centre"][0], y - ep["centre"][1])
    return lisse(af["seuil"], af["seuil"] + 0.2, b) * lisse(af["penteMin"], af["penteMin"] + 12, pente) * lisse(ep["rayonRaccord"], ep["rayonRaccord"] + 8, r)


def poids_detail(t: dict, x: np.ndarray, y: np.ndarray, d_chemin: np.ndarray, cameras: list) -> np.ndarray:
    """1 là où le maillage garde tout son détail (cabane, chemin, premier plan des caméras), 0 ailleurs."""
    rd = t["reduction"]
    ep = t["epaulement"]
    w = 1 - lisse(rd["rayonCabane"], rd["rayonCabane"] + 6, np.hypot(x - ep["centre"][0], y - ep["centre"][1]))
    w = np.maximum(w, 1 - lisse(rd["margeChemin"], rd["margeChemin"] + 3, d_chemin))
    for cx, cy in cameras:
        w = np.maximum(w, 1 - lisse(rd["premierPlan"], rd["premierPlan"] + 6, np.hypot(x - cx, y - cy)))
    return w


def reduire(obj: bpy.types.Object, sc: bpy.types.Scene, cible: int, poids: np.ndarray) -> None:
    """Décimation Collapse appliquée sans opérateur, le groupe DETAIL (poids 1) étant protégé.

    Dans Blender, un poids fort rend une arête moins chère à effondrer : on inverse donc le groupe.
    """
    groupe = obj.vertex_groups.new(name="DETAIL")
    for i, w in enumerate(poids):
        if w > 0.0:
            groupe.add([i], float(w), "REPLACE")
    mod = obj.modifiers.new("REDUIRE", "DECIMATE")
    mod.ratio = cible / (2 * len(obj.data.polygons))
    mod.vertex_group = "DETAIL"
    mod.invert_vertex_group = True
    mod.vertex_group_factor = 200.0  # force de la protection
    graphe = sc.view_layers[0].depsgraph
    graphe.update()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(graphe))
    obj.modifiers.remove(mod)
    obj.vertex_groups.remove(groupe)
    ancien = obj.data
    obj.data = me
    bpy.data.meshes.remove(ancien)


def uv_metres(obj: bpy.types.Object) -> None:
    """UV = (X, Y) du monde en mètres : les matières règlent la taille des tuiles."""
    me = obj.data
    couche = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3) + np.array(obj.location)
    indices = np.zeros(len(me.loops), dtype=np.int64)
    me.loops.foreach_get("vertex_index", indices)
    couche.data.foreach_set("uv", co[indices][:, :2].ravel())


def distances_au_chemin(x: np.ndarray, y: np.ndarray, centre: np.ndarray, abscisses: np.ndarray):
    """Distance de chaque point à la ligne médiane du chemin et abscisse curviligne du point le plus proche."""
    a, b = centre[:-1], centre[1:]
    ab = b - a
    long2 = (ab ** 2).sum(axis=1)
    d_min = np.full(x.shape, np.inf)
    s_min = np.zeros(x.shape)
    for i in range(len(ab)):
        u = np.clip(((x - a[i, 0]) * ab[i, 0] + (y - a[i, 1]) * ab[i, 1]) / long2[i], 0.0, 1.0)
        px, py = a[i, 0] + u * ab[i, 0], a[i, 1] + u * ab[i, 1]
        d = np.hypot(x - px, y - py)
        plus_pres = d < d_min
        d_min = np.where(plus_pres, d, d_min)
        s_min = np.where(plus_pres, abscisses[i] + u * np.sqrt(long2[i]), s_min)
    return d_min, s_min


def main() -> dict:
    c = commun.cotes()
    t = c["terrain"]
    ch = t["chemin"]
    sc = bpy.data.scenes["EXTERIEUR"]
    col = commun.collection(sc, "TERRAIN")
    commun.vider(col)
    col_ancres = commun.collection(sc, "ANCRES_EXT")
    for nom in ("PATH_AVATAR", "ANCHOR_PATH_START"):
        if nom in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[nom], do_unlink=True)

    # Grille
    n = int(round(t["taille"] / t["pas"])) + 1
    axe = np.linspace(-t["taille"] / 2, t["taille"] / 2, n)
    gx, gy = np.meshgrid(axe, axe)
    x, y = gx.ravel(), gy.ravel()
    brut, _ = bruit_brut(t, x, y)
    stats = (float(brut.mean()), float(brut.std()))
    h = relief(t, x, y, stats)

    # Chemin : courbe lissée, rééchantillonnée à pas constant, profil de pente bornée
    def hauteur_en(px, py):
        return float(relief(t, np.array([px]), np.array([py]), stats)[0])

    centre2d = chemin.reechantillonner(chemin.catmull_rom(ch["points"]), ch["pasEchantillon"])
    profil = chemin.profil([hauteur_en(px, py) for px, py in centre2d], ch["pasEchantillon"], ch["penteMax"])
    centre = np.array(centre2d)
    abscisses = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(centre, axis=0).T))])

    proche = (x > centre[:, 0].min() - 4) & (x < centre[:, 0].max() + 4) & (y > centre[:, 1].min() - 4) & (y < centre[:, 1].max() + 4)
    d, s = np.full(x.shape, np.inf), np.zeros(x.shape)
    d[proche], s[proche] = distances_au_chemin(x[proche], y[proche], centre, abscisses)
    hp = np.interp(s, abscisses, profil)
    demi = ch["largeur"] / 2
    alignement = lisse(demi, demi + 1.5, d)
    h = hp + (h - hp) * alignement
    masque_chemin = 1 - lisse(demi - 0.1, demi + 0.15, d)
    h -= ch["tassement"] * masque_chemin

    # Congère au pied des pans : la neige s'accumule contre le toit qui descend jusqu'au sol. Elle enterre la fin
    # de la neige du toit (arrêtée à 40 cm) et le bas des pans. Dehors seulement : jamais sous le plancher.
    cg, cab = t["congere"], commun.cotes()["cabane"]
    hors_bout = np.maximum(np.maximum(-cab["debordAvant"] - y, y - (cab["profondeur"] + cab["debordArriere"])), 0.0)
    cote = np.abs(x)
    congere = cg["hauteur"] * (cote >= cg["xInterieur"]) * (1 - lisse(0.0, cg["largeur"], cote - cab["largeur"] / 2)) * (1 - lisse(0.0, cg["debordBouts"], hors_bout))
    h += congere

    # Masque de roche par la pente (38° : consigne 4.2), lissé sur ± 4°
    grille = h.reshape(n, n)
    dy, dx = np.gradient(grille, t["pas"])
    pente = np.degrees(np.arctan(np.hypot(dx, dy))).ravel()
    roche = lisse(34.0, 42.0, pente)
    roche = np.maximum(roche, affleurements(t, x, y, pente))

    # Maillage : faces dont le centre est dans le disque utile (les anneaux de montagnes prennent le relais)
    idx = np.arange(n * n).reshape(n, n)
    quads = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], axis=-1).reshape(-1, 4)
    cx, cy = x[quads].mean(axis=1), y[quads].mean(axis=1)
    quads = quads[np.hypot(cx, cy) <= t["rayonUtile"]]
    utiles = np.unique(quads)
    renumero = np.full(n * n, -1)
    renumero[utiles] = np.arange(len(utiles))
    sommets = np.stack([x[utiles], y[utiles], h[utiles]], axis=1)
    faces = renumero[quads]

    m = c["materiaux"]
    mat = bpy.data.materials.get("MAT_TERRAIN") or bpy.data.materials.new("MAT_TERRAIN")
    arbre = mat.node_tree
    p = next(nd for nd in arbre.nodes if nd.bl_idname == "ShaderNodeBsdfPrincipled")
    attr = next((nd for nd in arbre.nodes if nd.bl_idname == "ShaderNodeAttribute"), None) or arbre.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "MASQUE"
    melange = next((nd for nd in arbre.nodes if nd.bl_idname == "ShaderNodeMix"), None) or arbre.nodes.new("ShaderNodeMix")
    melange.data_type = "RGBA"
    melange.inputs[6].default_value = commun.lineaire(m["MAT_NEIGE"])
    melange.inputs[7].default_value = commun.lineaire(m["MAT_ROCHE"])
    arbre.links.new(attr.outputs["Color"], melange.inputs[0])  # entrée 0 : facteur réel du mélange de couleurs
    arbre.links.new(melange.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.92

    obj = commun.objet("TERRAIN", sommets.tolist(), faces.tolist(), col, mat)
    couleurs = obj.data.color_attributes.new("MASQUE", "FLOAT_COLOR", "POINT")
    rgba = np.zeros((len(utiles), 4), dtype=np.float32)
    rgba[:, 0], rgba[:, 1], rgba[:, 3] = roche[utiles], masque_chemin[utiles], 1.0
    couleurs.data.foreach_set("color", rgba.ravel())
    cameras = [tuple(cam["position"][:2]) for nom, cam in c["cameras"].items() if nom in ("ANCHOR_CAM_GENESE", "ANCHOR_CAM_ARRIVEE")]
    triangles_avant = 2 * len(faces)
    reduire(obj, sc, t["reduction"]["triangles"], poids_detail(t, x[utiles], y[utiles], d[utiles], cameras))
    uv_metres(obj)
    for poly in obj.data.polygons:
        poly.use_smooth = True

    # PATH_AVATAR : polyligne (arêtes isolées) posée sur la neige tassée ; longueur et durée en propriétés
    points = [(px, py, z - ch["tassement"]) for (px, py), z in zip(centre2d, profil)]
    longueur = chemin.longueur(points)
    path = commun.objet("PATH_AVATAR", points, [], col_ancres, origine=(0.0, 0.0, 0.0), aretes=[(i, i + 1) for i in range(len(points) - 1)])
    path["longueur_m"] = round(longueur, 3)
    path["vitesse_m_s"] = chemin.VITESSE_MARCHE
    path["duree_s"] = round(chemin.duree_marche(longueur), 2)
    path["pas_m"] = ch["pasEchantillon"]
    depart = Vector(points[0])
    tangente = Vector(points[1]) - depart
    commun.ancre("ANCHOR_PATH_START", depart, col_ancres, regard=(tangente.x, tangente.y), proprietes={"note": "début de PATH_AVATAR"})

    pentes_chemin = [abs(points[i + 1][2] - points[i][2]) / ch["pasEchantillon"] for i in range(len(points) - 1)]
    return {
        "sommets": len(obj.data.vertices), "triangles_avant": triangles_avant, "triangles": sum(len(p.vertices) - 2 for p in obj.data.polygons),
        "hauteur_min": round(float(h.min()), 2), "hauteur_max": round(float(h.max()), 2),
        "part_roche": round(float((roche[utiles] > 0.5).mean()), 3),
        "chemin_m": round(longueur, 2), "chemin_s": round(chemin.duree_marche(longueur), 2),
        "pente_chemin_max": round(max(pentes_chemin), 3), "z_depart": round(points[0][2], 2), "z_arrivee": round(points[-1][2], 2),
    }


if __name__ == "__main__":
    __result__ = main()
