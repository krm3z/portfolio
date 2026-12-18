"""Mobilier fini de l'intérieur (étape H), appelé par interieur.py. Remplace les pavés du blockout.

Mêmes noms d'objets et mêmes cotes que le blockout (mobilier assis validé en phase 02, chaise 58 × 52 cm validée à
l'arrêt 1) : seuls le détail et la matière changent. Les objets animés par le site restent séparés : CHAISE_PIVOT,
ECRAN_DALLE, FEU (flammes : CHALEUR = 1 à la base, 0 à la pointe ; le site les fait scintiller), BRAISES.
Réglages : blender/scene-cotes.json → interieur.detail.
"""

import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

sys.path.insert(0, os.path.dirname(__file__))
import commun  # noqa: E402

ANGLE_VIF = 35.0  # au-delà, l'arête reste vive (ombrage lisse ailleurs)


# ---------------------------------------------------------------- outils de maillage

def lisser(obj: bpy.types.Object, angle: float = ANGLE_VIF) -> None:
    """Ombrage lisse, arêtes vives au-delà de `angle` degrés ; normales recalculées vers l'extérieur."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    limite = math.radians(angle)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0.0) < limite
    bm.to_mesh(obj.data)
    bm.free()


def arrondir(obj: bpy.types.Object, rayon: float, segments: int = 2) -> bpy.types.Object:
    """Chanfrein arrondi sur toutes les arêtes (meubles : aucune arête parfaitement vive)."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=rayon, segments=segments, affect="EDGES", profile=0.5, clamp_overlap=True)
    bm.to_mesh(obj.data)
    bm.free()
    lisser(obj)
    return obj


def boite_r(nom, x0, x1, y0, y1, z0, z1, col, mat, rayon, segments=2, origine=None):
    return arrondir(commun.boite(nom, x0, x1, y0, y1, z0, z1, col, mat, origine), rayon, segments)


def tour(nom: str, profil: list, centre, col, mat, segments: int = 24, origine=None) -> bpy.types.Object:
    """Surface de révolution autour de la verticale de `centre` (x, y) ; profil [(rayon, z)] de bas en haut.
    Un rayon nul ferme le volume en pointe (fond, couvercle)."""
    cx, cy = centre
    sommets, faces, anneaux = [], [], []
    for r, z in profil:
        if r <= 1e-6:
            anneaux.append([len(sommets)])
            sommets.append((cx, cy, z))
            continue
        anneaux.append(list(range(len(sommets), len(sommets) + segments)))
        sommets += [(cx + r * math.cos(2 * math.pi * k / segments), cy + r * math.sin(2 * math.pi * k / segments), z) for k in range(segments)]
    for a, b in zip(anneaux, anneaux[1:]):
        n = segments
        if len(a) == 1 and len(b) > 1:
            faces += [(a[0], b[(k + 1) % n], b[k]) for k in range(n)]
        elif len(b) == 1 and len(a) > 1:
            faces += [(a[k], a[(k + 1) % n], b[0]) for k in range(n)]
        elif len(a) > 1:
            faces += [(a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]) for k in range(n)]
    obj = commun.objet(nom, sommets, faces, col, mat, origine if origine is not None else (cx, cy, profil[0][1]))
    lisser(obj, 50.0)
    return obj


def cylindre_entre(nom: str, a, b, rayon: float, col, mat, segments: int = 10) -> bpy.types.Object:
    """Cylindre fermé de a à b (bûches, bras, mâts inclinés)."""
    a, b = Vector(a), Vector(b)
    obj = tour(nom, [(0.0, 0.0), (rayon, 0.0), (rayon, (b - a).length), (0.0, (b - a).length)], (0.0, 0.0), col, mat, segments, origine=(0, 0, 0))
    rot = (b - a).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    obj.data.transform(Matrix.Translation(a) @ rot)
    obj.location = (0, 0, 0)
    lisser(obj)
    return obj


def buche(nom: str, a, b, rayon: float, graine: float, col, mat) -> bpy.types.Object:
    """Bûche de a à b : rayon irrégulier le long du bois (8 anneaux), éclats sur le flanc (bruit 3D), bouts
    chanfreinés. (En simples cylindres, les bûches ressemblaient à des tuyaux.)"""
    a, b = Vector(a), Vector(b)
    longueur = (b - a).length
    anneaux = 8
    profil = [(0.0, 0.0), (rayon * 0.86, 0.0)]
    for i in range(anneaux + 1):
        t = i / anneaux
        k = 1 + 0.12 * noise.noise(Vector((graine, t * 3.0, 0.5)))
        profil.append((rayon * k, min(max(longueur * t, 0.006), longueur - 0.006)))
    profil += [(rayon * 0.86, longueur), (0.0, longueur)]
    obj = tour(nom, profil, (0.0, 0.0), col, mat, 16, origine=(0, 0, 0))
    for v in obj.data.vertices:  # éclats : le flanc (pas les bouts) gonfle ou se creuse selon un bruit 3D
        if math.hypot(v.co.x, v.co.y) > rayon * 0.5 and 0.005 < v.co.z < longueur - 0.005:
            f = 1 + 0.09 * noise.noise(v.co * 45.0 + Vector((graine, 0.0, 0.0)))
            v.co.x, v.co.y = v.co.x * f, v.co.y * f
    rot = (b - a).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    obj.data.transform(Matrix.Translation(a) @ rot)
    obj.location = (0, 0, 0)
    return obj


def boite_tournee(nom, centre, dims, rotation: Matrix, col, mat) -> bpy.types.Object:
    """Pavé de dimensions (dx, dy, dz) centré en `centre`, tourné par `rotation` (Matrix 3×3)."""
    dx, dy, dz = (d / 2 for d in dims)
    coins = [Vector((sx * dx, sy * dy, sz * dz)) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    c = Vector(centre)
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return commun.objet(nom, [c + rotation @ p for p in coins], faces, col, mat, c)


# ---------------------------------------------------------------- matières propres à l'étape H

# Réglages des flammes et des braises (étape H, validés). export.py les recopie dans les extras de EMI_FEU et EMI_BRAISES :
# glTF ne porte pas ces nœuds (bruit, attribut CHALEUR, Layer Weight), le site les rejoue dans un shader.
FLAMMES = {
    "bruit_echelle": 18.0, "bruit_detail": 4.0,
    "etirement": (1.6, 1.6, 0.45),  # stries verticales : le bruit varie peu en hauteur (z de Blender)
    "couverture_min": 0.12, "couverture_max": 0.7, "bruit_amplitude": 1.1,  # corps de la flamme, bord rongé par le bruit
    "opacite": 0.7, "teinte_puissance": 3.0, "force_base": 0.12, "force_puissance": 1.3,
}
BRAISES = {"bruit_echelle": 45.0, "bruit_detail": 4.0, "fissures_min": 0.55, "fissures_max": 0.8, "base": "#161617",
           "rugosite": 0.95}


def matiere_feu(mat: bpy.types.Material, ambre: tuple, clair: tuple, force: float) -> None:
    """Flammes translucides : chaque langue laisse voir celles de derrière (le cœur, où elles se superposent, est plus
    vif), le bord est fondu (face vue de biais = transparente), la pointe s'effiloche (bruit) et pâlit.
    CHALEUR = 1 à la base, 0 à la pointe. Couleur : ambre pur aux pointes, ambre éclairci (`clair`) au cœur.
    Force mesurée pour ne pas brûler l'image (arrêt 2 : « sans surexposition »).
    Tour 2 de l'étape H : les langues faisaient des cônes pleins couleur crème ; le bruit est étiré à la verticale
    (stries qui montent), il ronge davantage la pointe, et le blanc du cœur est réservé à la base."""
    nt = mat.node_tree
    nt.nodes.clear()
    n, lien = nt.nodes, nt.links.new

    def maths(op, a, b=None):
        noeud = n.new("ShaderNodeMath")
        noeud.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                noeud.inputs[i].default_value = v
            else:
                lien(v, noeud.inputs[i])
        return noeud.outputs[0]

    attr = n.new("ShaderNodeAttribute")
    attr.attribute_name = "CHALEUR"
    h = attr.outputs["Fac"]
    bruit = n.new("ShaderNodeTexNoise")
    bruit.inputs["Scale"].default_value = FLAMMES["bruit_echelle"]
    bruit.inputs["Detail"].default_value = FLAMMES["bruit_detail"]
    etire = n.new("ShaderNodeMapping")
    etire.inputs["Scale"].default_value = FLAMMES["etirement"]
    lien(n.new("ShaderNodeTexCoord").outputs["Object"], etire.inputs["Vector"])
    lien(etire.outputs["Vector"], bruit.inputs["Vector"])
    couverture = n.new("ShaderNodeMapRange")  # 0 au-dessus de la flamme, 1 dans le corps ; bord rongé par le bruit
    couverture.interpolation_type = "SMOOTHSTEP"
    couverture.inputs["From Min"].default_value = FLAMMES["couverture_min"]
    couverture.inputs["From Max"].default_value = FLAMMES["couverture_max"]
    lien(maths("ADD", h, maths("MULTIPLY", maths("SUBTRACT", bruit.outputs["Fac"], 0.5), FLAMMES["bruit_amplitude"])),
         couverture.inputs["Value"])
    biais = n.new("ShaderNodeLayerWeight")
    biais.inputs["Blend"].default_value = 0.5
    doux = maths("SUBTRACT", 1.0, biais.outputs["Facing"])
    opacite = maths("MULTIPLY", maths("MULTIPLY", couverture.outputs["Result"], doux), FLAMMES["opacite"])
    teinte = n.new("ShaderNodeMix")
    teinte.data_type = "RGBA"
    lien(maths("POWER", h, FLAMMES["teinte_puissance"]), teinte.inputs[0])
    teinte.inputs[6].default_value = ambre
    teinte.inputs[7].default_value = clair
    em = n.new("ShaderNodeEmission")
    lien(teinte.outputs[2], em.inputs["Color"])
    base = FLAMMES["force_base"]  # force = (base + (1 - base) · CHALEUR^puissance) · force
    lien(maths("MULTIPLY", maths("ADD", base, maths("MULTIPLY", maths("POWER", h, FLAMMES["force_puissance"]), 1.0 - base)),
               force), em.inputs["Strength"])
    melange = n.new("ShaderNodeMixShader")
    lien(opacite, melange.inputs[0])
    lien(n.new("ShaderNodeBsdfTransparent").outputs[0], melange.inputs[1])
    lien(em.outputs[0], melange.inputs[2])
    lien(melange.outputs[0], n.new("ShaderNodeOutputMaterial").inputs["Surface"])
    mat.surface_render_method = "BLENDED"
    mat.diffuse_color = (*ambre[:3], 1.0)


def matiere_buche(mat: bpy.types.Material, hexa: str) -> None:
    """Bûche charbonnée : gris très sombre, mat, marbré par un bruit allongé le long du bois, léger relief.
    (La photo de bois-exterieur est un bardage : ses joints faisaient des planches sur les bûches.)"""
    nt = mat.node_tree
    nt.nodes.clear()
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Roughness"].default_value = 0.95
    coord = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    etire = nt.nodes.new("ShaderNodeMapping")
    etire.inputs["Scale"].default_value = (2.0, 10.0, 10.0)  # fibres le long de X : les bûches sont couchées selon X
    nt.links.new(coord, etire.inputs["Vector"])
    bruit = nt.nodes.new("ShaderNodeTexNoise")
    bruit.inputs["Scale"].default_value = 30.0
    bruit.inputs["Detail"].default_value = 6.0
    nt.links.new(etire.outputs["Vector"], bruit.inputs["Vector"])
    teinte = nt.nodes.new("ShaderNodeMapRange")
    teinte.data_type = "FLOAT_VECTOR"
    teinte.inputs[9].default_value = [c * 0.55 for c in commun.lineaire(hexa)[:3]]  # To Min (vecteur)
    teinte.inputs[10].default_value = [c * 1.25 for c in commun.lineaire(hexa)[:3]]  # To Max (vecteur)
    nt.links.new(bruit.outputs["Color"], teinte.inputs["Vector"])
    nt.links.new(teinte.outputs["Vector"], p.inputs["Base Color"])
    bosse = nt.nodes.new("ShaderNodeBump")
    bosse.inputs["Strength"].default_value = 0.4
    nt.links.new(bruit.outputs["Fac"], bosse.inputs["Height"])
    nt.links.new(bosse.outputs["Normal"], p.inputs["Normal"])
    nt.links.new(p.outputs["BSDF"], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])


def matiere_braises(mat: bpy.types.Material, ambre: tuple, force: float) -> None:
    """Braises : charbon gris très sombre dont les fissures rougeoient (bruit en coordonnées objet)."""
    nt = mat.node_tree
    nt.nodes.clear()
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = commun.lineaire(BRAISES["base"])
    p.inputs["Roughness"].default_value = BRAISES["rugosite"]
    p.inputs["Emission Color"].default_value = ambre
    bruit = nt.nodes.new("ShaderNodeTexNoise")
    bruit.inputs["Scale"].default_value = BRAISES["bruit_echelle"]
    bruit.inputs["Detail"].default_value = BRAISES["bruit_detail"]
    nt.links.new(nt.nodes.new("ShaderNodeTexCoord").outputs["Object"], bruit.inputs["Vector"])
    fissures = nt.nodes.new("ShaderNodeMapRange")
    fissures.inputs["From Min"].default_value = BRAISES["fissures_min"]
    fissures.inputs["From Max"].default_value = BRAISES["fissures_max"]
    fissures.inputs["To Max"].default_value = force
    nt.links.new(bruit.outputs["Fac"], fissures.inputs["Value"])
    nt.links.new(fissures.outputs["Result"], p.inputs["Emission Strength"])
    nt.links.new(p.outputs["BSDF"], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])


def image_graphique(fichier: str, largeur: int = 512, hauteur: int = 384, graine: int = 11) -> bpy.types.Image:
    """Graphique abstrait noir et blanc pour le cadre : quadrillage fin, une aire grise, deux courbes noires.
    Aucune donnée réelle : un motif, comme une gravure. Écrit dans blender/textures/scene/."""
    alea = np.random.default_rng(graine)
    img = np.full((hauteur, largeur), 0.86, np.float32)
    img[::48, :] = 0.74
    img[:, ::48] = 0.74
    x = np.arange(largeur)
    courbes = []
    for amplitude, base in ((0.22, 0.55), (0.14, 0.32)):
        marche = np.cumsum(alea.normal(0, 1, largeur))
        marche = np.convolve(marche, np.ones(31) / 31, mode="same")
        marche = (marche - marche.min()) / max(1e-6, np.ptp(marche))
        courbes.append(((base + amplitude * (marche - 0.5)) * hauteur).astype(int))
    for xi in x:  # aire sous la première courbe
        img[: courbes[0][xi], xi] = np.minimum(img[: courbes[0][xi], xi], 0.62)
    for c in courbes:
        for xi in x:
            img[max(0, c[xi] - 1): c[xi] + 2, xi] = 0.06
    rgba = np.stack([img, img, img, np.ones_like(img)], axis=2)
    nom = os.path.splitext(fichier)[0]
    ancienne = bpy.data.images.get(nom)
    if ancienne is not None:
        bpy.data.images.remove(ancienne)
    im = bpy.data.images.new(nom, largeur, hauteur, alpha=False)
    im.pixels.foreach_set(rgba.ravel())
    chemin_png = commun.chemin("blender", "textures", "scene", fichier)
    im.filepath_raw = chemin_png
    im.file_format = "PNG"
    im.save()
    im.filepath = "//textures/scene/" + fichier
    return im


def matiere_toile(mat: bpy.types.Material, im: bpy.types.Image) -> None:
    nt = mat.node_tree
    nt.nodes.clear()
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Roughness"].default_value = 0.9
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = im
    carte = nt.nodes.new("ShaderNodeUVMap")
    carte.uv_map = "UVMap"
    nt.links.new(carte.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(p.outputs["BSDF"], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])


def matiere_ombre(mat: bpy.types.Material, im: bpy.types.Image) -> None:
    """Noir dont l'alpha vient de l'image (ombre douce posée sur le sol, pour le site)."""
    nt = mat.node_tree
    nt.nodes.clear()
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = im
    nt.links.new(tex.outputs["Alpha"], p.inputs["Alpha"])
    nt.links.new(p.outputs["BSDF"], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
    mat.surface_render_method = "BLENDED"


def ombre_chaise(fichier: str, taille: int = 256) -> bpy.types.Image:
    """Ombre douce sous la chaise (pour le site : la chaise tourne, elle n'est pas cuite). Noir, alpha radial."""
    u = np.linspace(-1, 1, taille)
    r = np.hypot(*np.meshgrid(u, u))
    alpha = np.clip(1 - r, 0, 1) ** 1.8 * 0.55
    rgba = np.stack([np.zeros_like(r), np.zeros_like(r), np.zeros_like(r), alpha], axis=2).astype(np.float32)
    nom = os.path.splitext(fichier)[0]
    ancienne = bpy.data.images.get(nom)
    if ancienne is not None:
        bpy.data.images.remove(ancienne)
    im = bpy.data.images.new(nom, taille, taille, alpha=True)
    im.pixels.foreach_set(rgba.ravel())
    im.filepath_raw = commun.chemin("blender", "textures", "scene", fichier)
    im.file_format = "PNG"
    im.save()
    im.filepath = "//textures/scene/" + fichier
    return im


# ---------------------------------------------------------------- bureau

def bureau(it: dict, sol: float, col, mats: dict) -> dict:
    """Bureau en noyer, écran 32″ sur bras, clavier à touches, souris, carnet, tasse, lampe de banquier."""
    s, b, d = it["siege"], it["bureau"], it["detail"]
    x1 = s["x"] - it["bordBureauDevantAssise"]
    x0 = x1 - b["profondeur"]
    y0 = s["y"] + b["decalageY"]
    y1 = y0 + b["longueur"]
    plateau = sol + it["plateau"]
    ep = b["epaisseurPlateau"]
    db = d["bureau"]
    morceaux = [boite_r("BUREAU_PLATEAU", x0, x1, y0, y1, plateau - ep, plateau, col, mats["noyer"], db["arrondi"])]
    # Pieds fuselés (section carrée qui s'affine vers le sol), en retrait de 4 cm
    for i, (px, py) in enumerate([(x0 + 0.06, y0 + 0.06), (x1 - 0.06, y0 + 0.06), (x1 - 0.06, y1 - 0.06), (x0 + 0.06, y1 - 0.06)]):
        h, l = db["piedHaut"] / 2, db["piedBas"] / 2
        z0, z1 = sol, plateau - ep
        coins = [(px - l, py - l, z0), (px + l, py - l, z0), (px + l, py + l, z0), (px - l, py + l, z0),
                 (px - h, py - h, z1), (px + h, py - h, z1), (px + h, py + h, z1), (px - h, py + h, z1)]
        pied = commun.objet(f"BUREAU_PIED_{i}", coins, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], col, mats["noyer"], (px, py, z0))
        morceaux.append(arrondir(pied, 0.004, 1))
    # Ceinture sous le plateau, sauf du côté de l'avatar (x1) : les genoux restent libres
    c, e = db["ceinture"], 0.02
    zc0, zc1 = plateau - ep - c, plateau - ep
    morceaux += [boite_r("BUREAU_CEINTURE_FOND", x0 + 0.04, x0 + 0.04 + e, y0 + 0.08, y1 - 0.08, zc0, zc1, col, mats["noyer"], 0.003, 1),
                 boite_r("BUREAU_CEINTURE_G", x0 + 0.08, x1 - 0.08, y0 + 0.04, y0 + 0.04 + e, zc0, zc1, col, mats["noyer"], 0.003, 1),
                 boite_r("BUREAU_CEINTURE_D", x0 + 0.08, x1 - 0.08, y1 - 0.04 - e, y1 - 0.04, zc0, zc1, col, mats["noyer"], 0.003, 1)]
    commun.fusionner("BUREAU", morceaux)

    # Écran : la dalle (objet animé, UV 0–1 en 16:9) ne change pas ; coque fine, cadre, bras à deux segments, pince
    ec = it["ecran"]
    a = math.radians(ec["rotation"])
    n = Vector((math.cos(a), -math.sin(a), 0.0))
    t = Vector((math.sin(a), math.cos(a), 0.0))
    z = Vector((0.0, 0.0, 1.0))
    centre = Vector((x0 + ec["retraitDuBordArriere"], s["y"] - 0.1, plateau + ec["basAuDessusDuPlateau"] + ec["hauteur"] / 2))
    w, h = ec["largeur"] / 2, ec["hauteur"] / 2
    coins = [centre - t * w - z * h, centre + t * w - z * h, centre + t * w + z * h, centre - t * w + z * h]
    dalle = commun.objet("ECRAN_DALLE", coins, [(0, 1, 2, 3)], col, mats["ecran"], centre)
    uv = dalle.data.uv_layers.new(name="UVMap")
    for boucle, coord in zip(dalle.data.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[boucle.index].uv = coord
    rot = Matrix((t, -n, z)).transposed()  # repère de l'écran : x = t, y = -n (vers l'arrière), z = haut
    coque = boite_tournee("ECRAN_COQUE", centre - n * 0.016, (ec["largeur"] + 0.02, 0.022, ec["hauteur"] + 0.02), rot, col, mats["noir"])
    arrondir(coque, 0.004, 1)
    dos = boite_tournee("ECRAN_DOS", centre - n * 0.04, (0.16, 0.03, 0.16), rot, col, mats["noir"])
    pince_x = x0 + 0.05
    base_bras = Vector((pince_x, centre.y, plateau + 0.02))
    coude = Vector((pince_x + 0.02, centre.y, centre.z - 0.02))
    morceaux = [coque, arrondir(dos, 0.01, 1),
                boite_r("ECRAN_PINCE", pince_x - 0.03, pince_x + 0.03, centre.y - 0.04, centre.y + 0.04, plateau, plateau + 0.025, col, mats["noir"], 0.004, 1),
                cylindre_entre("ECRAN_MAT", base_bras, coude, 0.014, col, mats["noir"]),
                cylindre_entre("ECRAN_BRAS", coude, centre - n * 0.05, 0.012, col, mats["noir"])]
    commun.fusionner("ECRAN_SUPPORT", morceaux)

    # Clavier : socle arrondi et touches en rangées ; le dessus des touches est à la cote validée (0,705)
    kx, ky = x1 - it["clavierDepuisLeBord"], s["y"] - it["clavierLateral"]
    dc = d["clavier"]
    dessus = sol + it["clavier"]
    socle = dessus - 0.014  # touches de 1,4 cm sur un socle épais : le dessus des touches reste à 0,705
    morceaux = [boite_r("CLAVIER_SOCLE", kx - 0.07, kx + 0.07, ky - 0.22, ky + 0.22, plateau, socle, col, mats["noir"], 0.005, 2)]
    pas_x, pas_y = 0.122 / dc["rangees"], 0.42 / dc["touches"]
    for r in range(dc["rangees"]):
        cx = kx - 0.061 + pas_x * (r + 0.5)
        for k in range(dc["touches"]):
            cy = ky - 0.21 + pas_y * (k + 0.5)
            if r == dc["rangees"] - 1 and 4 <= k <= 10:  # barre d'espace : rangée côté avatar (x le plus grand)
                if k == 4:
                    cy, larg = ky - 0.21 + pas_y * 7.5, pas_y * 7 - 0.004
                else:
                    continue
            else:
                larg = pas_y - 0.004
            morceaux.append(commun.boite(f"TOUCHE_{r}_{k}", cx - pas_x / 2 + 0.002, cx + pas_x / 2 - 0.002, cy - larg / 2, cy + larg / 2, socle - 0.002, dessus, col, mats["noir"]))
    commun.fusionner("CLAVIER", morceaux)
    souris = tour("SOURIS", [(0.0, 0.0), (0.03, 0.0), (0.032, 0.012), (0.026, 0.026), (0.014, 0.034), (0.0, 0.036)], (0.0, 0.0), col, mats["noir"], 16, origine=(0, 0, 0))
    souris.data.transform(Matrix.Translation((kx, ky + 0.355, plateau)) @ Matrix.Diagonal((1.75, 1.15, 1.0, 1.0)))
    souris.location = (0, 0, 0)

    # Carnet (couverture, pages, élastique) et tasse (anse, café), au bout du bureau côté fond
    la = it["lampe"]
    cote_vitre = la.get("cote") == "vitre"
    yb = y1 if cote_vitre else y0
    sens = -1 if cote_vitre else 1
    ya, yb2 = sorted((yb + sens * 0.1, yb + sens * 0.38))
    morceaux = [boite_r("CARNET_COUV", x1 - 0.42, x1 - 0.22, ya, yb2, plateau, plateau + 0.016, col, mats["livres"][0], 0.003, 1),
                commun.boite("CARNET_PAGES", x1 - 0.418, x1 - 0.225, ya + 0.004, yb2 - 0.004, plateau + 0.003, plateau + 0.0135, col, mats["livres"][3]),
                commun.boite("CARNET_ELASTIQUE", x1 - 0.42 - 0.001, x1 - 0.22 + 0.001, yb2 - 0.05, yb2 - 0.042, plateau - 0.0005, plateau + 0.0175, col, mats["noir"])]
    commun.fusionner("CARNET", morceaux)
    tx, ty = x1 - 0.15, yb + sens * 0.18
    tasse = tour("TASSE", [(0.0, plateau), (0.036, plateau), (0.04, plateau + 0.006), (0.044, plateau + 0.095), (0.04, plateau + 0.095),
                           (0.037, plateau + 0.012), (0.0, plateau + 0.012)], (tx, ty), col, mats["ceramique"], 20)
    cafe = tour("TASSE_CAFE", [(0.0, plateau + 0.078), (0.0405, plateau + 0.078), (0.0, plateau + 0.0785)], (tx, ty), col, mats["noir"], 20)
    anse = []
    for k in range(7):
        a0, a1 = math.pi * (-0.5 + k / 7), math.pi * (-0.5 + (k + 1) / 7)
        p0 = Vector((tx + 0.044 + 0.022 * math.cos(a0), ty, plateau + 0.05 + 0.025 * math.sin(a0)))
        p1 = Vector((tx + 0.044 + 0.022 * math.cos(a1), ty, plateau + 0.05 + 0.025 * math.sin(a1)))
        anse.append(cylindre_entre(f"ANSE_{k}", p0, p1, 0.005, col, mats["ceramique"], 6))
    commun.fusionner("TASSE", [tasse, cafe, *anse])

    # Lampe de banquier : socle en laiton, tige, abat-jour en demi-cylindre de verre sombre (dedans : émission adoucie)
    lx, ly = x0 + la["retraitX"], (y0 + la["retraitY"]) if cote_vitre else (y1 - la["retraitY"])
    zab = plateau + la["hauteurAbatJour"]
    pieces = [tour("LAMPE_SOCLE", [(0.0, plateau), (0.075, plateau), (0.075, plateau + 0.012), (0.06, plateau + 0.03), (0.018, plateau + 0.036), (0.0, plateau + 0.036)], (lx, ly), col, mats["laiton"], 24),
              cylindre_entre("LAMPE_TIGE", (lx, ly, plateau + 0.03), (lx, ly, zab - 0.035), 0.008, col, mats["laiton"], 10),
              cylindre_entre("LAMPE_POTENCE", (lx, ly - 0.06, zab - 0.035), (lx, ly + 0.06, zab - 0.035), 0.006, col, mats["laiton"], 8)]
    commun.fusionner("LAMPE", pieces)
    da = d["abatJour"]
    r_ext, r_int, demi = da["rayon"], da["rayon"] - 0.004, da["longueur"] / 2
    sommets, faces, mat_idx = [], [], []
    pas = 12
    for k in range(pas + 1):  # demi-cylindre ouvert vers le bas, axe le long de Y
        ang = math.pi * k / pas
        for r in (r_ext, r_int):
            for yy in (ly - demi, ly + demi):
                sommets.append((lx + r * math.cos(ang), yy, zab - 0.02 + r * math.sin(ang) * 0.75))
    for k in range(pas):
        a, b2 = 4 * k, 4 * (k + 1)
        faces += [(a, b2, b2 + 1, a + 1), (a + 2, a + 3, b2 + 3, b2 + 2)]
        mat_idx += [0, 1]  # dehors : verre sombre ; dedans : émission
    for i0 in (0, 4 * pas):  # tranches des bords longs
        faces.append((i0, i0 + 1, i0 + 3, i0 + 2))
        mat_idx.append(0)
    faces += [tuple(4 * k for k in range(pas + 1)), tuple(4 * k + 1 for k in range(pas, -1, -1))]  # bouts : demi-disques
    mat_idx += [0, 0]
    abat = commun.objet("LAMPE_ABAT_JOUR", sommets, faces, col, mats["abatJour"], (lx, ly, zab))
    abat.data.materials.append(mats["lampe"])
    for poly, m in zip(abat.data.polygons, mat_idx):
        poly.material_index = m
    lisser(abat, 50.0)
    return {"centre_ecran": centre, "normale_ecran": n, "lampe": Vector((lx, ly, zab - 0.07)), "clavier": (kx, ky)}


# ---------------------------------------------------------------- chaise

def chaise(it: dict, sol: float, col, mats: dict) -> bpy.types.Object:
    """Chaise pivotante capitonnée aux cotes validées : CHAISE_BASE fixe, CHAISE_PIVOT tourne autour du pied."""
    s, ch = it["siege"], it["chaise"]
    x, y = s["x"], s["y"]
    dessus = sol + it["assise"]
    dessous = dessus - ch["epaisseurAssise"]
    pieces = []
    for k in range(5):
        a = 2 * math.pi * k / 5 + math.pi / 2
        bout = Vector((x + ch["rayonPietement"] * math.cos(a), y + ch["rayonPietement"] * math.sin(a), sol + 0.055))
        pieces.append(cylindre_entre(f"CHAISE_BRANCHE_{k}", (x, y, sol + 0.075), bout, 0.016, col, mats["noir"], 8))
        pieces.append(tour(f"CHAISE_ROULETTE_{k}", [(0.0, sol), (0.022, sol + 0.004), (0.025, sol + 0.025), (0.018, sol + 0.045), (0.0, sol + 0.048)], (bout.x, bout.y), col, mats["noir"], 10))
    pieces.append(tour("CHAISE_VERIN", [(0.0, sol + 0.06), (0.045, sol + 0.06), (0.03, sol + 0.1), (0.022, sol + 0.12), (0.022, dessous - 0.03), (0.05, dessous - 0.02), (0.0, dessous)], (x, y), col, mats["noir"], 16))
    commun.fusionner("CHAISE_BASE", pieces)

    lx, ly = ch["assiseLargeur"] / 2, ch["assiseProfondeur"] / 2
    ra = it["detail"]["chaise"]["arrondi"]
    pivot = (x, y, sol)
    morceaux = [boite_r("CHAISE_ASSISE", x - lx, x + lx, y - ly, y + ly, dessous, dessus, col, mats["cuir"], ra, 3, origine=pivot),
                boite_r("CHAISE_DOSSIER", x - lx - 0.02, x + lx + 0.02, y + ly, y + ly + 0.1, dessous, dessus + ch["dossierHauteur"], col, mats["cuir"], ra, 3)]
    # Capitons : une couture horizontale en creux sur le dossier (bande sombre) et sur l'assise
    morceaux.append(commun.boite("CHAISE_COUTURE", x - lx + 0.03, x + lx - 0.03, y + ly - 0.002, y + ly + 0.001, dessus + ch["dossierHauteur"] * 0.45, dessus + ch["dossierHauteur"] * 0.45 + 0.006, col, mats["noir"]))
    for cote in (-1, 1):
        cx = x + cote * (lx + 0.02)
        morceaux.append(boite_r(f"CHAISE_ACCOUDOIR_{cote}", cx - 0.035, cx + 0.035, y - ly + 0.03, y + ly, dessus, dessus + ch["accoudoirs"], col, mats["cuir"], 0.015, 2))
    return commun.fusionner("CHAISE_PIVOT", morceaux)


# ---------------------------------------------------------------- cheminée et feu

def langue(nom: str, base: Vector, hauteur: float, largeur: float, penche: Vector, graine: int, col, mat) -> bpy.types.Object:
    """Une langue de flamme : renflée en bas, effilée en haut, axe ondulé (bruit), bord irrégulier ; CHALEUR = 1 → 0."""
    niveaux, cote = 12, 8
    sommets, chaleur, faces = [], [], []
    for i in range(niveaux):
        t = i / niveaux
        rayon = largeur * math.sin(math.pi * min(1.0, 0.15 + t * 0.95)) ** 0.7 * (1 - t) ** 0.45
        onde = Vector((noise.noise(Vector((graine, t * 2.2, 0.0))), 0.4 * noise.noise(Vector((t * 2.2, graine, 1.0))), 0.0))
        centre = base + penche * t * t + onde * largeur * 1.6 * t + Vector((0.0, 0.0, hauteur * t))
        torsion = 0.9 * t + graine
        for k in range(cote):
            a = 2 * math.pi * k / cote + torsion
            bosse = 1 + 0.5 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, t * 6 + graine)))
            sommets.append(centre + Vector((math.cos(a) * rayon * bosse, math.sin(a) * rayon * 0.6 * bosse, 0.0)))
            chaleur.append(1 - t)
    pointe = len(sommets)
    sommets.append(base + penche + Vector((0.0, 0.0, hauteur)))
    chaleur.append(0.0)
    fond = len(sommets)
    sommets.append(base)
    chaleur.append(1.0)
    for i in range(niveaux - 1):
        for k in range(cote):
            a, b = i * cote + k, i * cote + (k + 1) % cote
            faces.append((a, b, b + cote, a + cote))
    dernier = (niveaux - 1) * cote
    faces += [(dernier + k, dernier + (k + 1) % cote, pointe) for k in range(cote)]
    faces += [((k + 1) % cote, k, fond) for k in range(cote)]
    obj = commun.objet(nom, sommets, faces, col, mat, base)
    attr = obj.data.color_attributes.new("CHALEUR", "FLOAT_COLOR", "POINT")
    for i, v in enumerate(chaleur):
        attr.data[i].color = (v, v, v, 1.0)
    lisser(obj, 80.0)
    return obj


def feu_et_braises(df: dict, fx: float, fy: float, zb: float, col, mats: dict) -> None:
    """Bûches (3), lit de braises et flammes (FEU), toutes à graine fixe."""
    alea = random.Random(df["graine"])
    buches = [buche("BUCHE_0", (fx - 0.2, fy - 0.06, zb + 0.045), (fx + 0.2, fy - 0.045, zb + 0.045), 0.045, 1.3, col, mats["bois"]),
              buche("BUCHE_1", (fx - 0.19, fy + 0.07, zb + 0.05), (fx + 0.21, fy + 0.08, zb + 0.05), 0.05, 4.1, col, mats["bois"]),
              buche("BUCHE_2", (fx - 0.13, fy - 0.08, zb + 0.125), (fx + 0.14, fy + 0.1, zb + 0.135), 0.04, 7.7, col, mats["bois"])]
    lisser(commun.fusionner("BUCHES", buches), 50.0)  # (à 10 pans sans lissage, les facettes se voyaient)
    morceaux = []
    for k in range(df["braises"]):  # éclats de charbon (octaèdres déformés) sous et entre les bûches
        c = Vector((fx + alea.uniform(-0.19, 0.19), fy + alea.uniform(-0.06, 0.11), zb + 0.006))  # pas devant les bûches
        r = alea.uniform(0.008, 0.022)
        pts = [c + Vector(v) * r * alea.uniform(0.7, 1.3) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 0.7), (0, 0, -0.3))]
        morceaux.append(commun.objet(f"BRAISE_{k}", pts, [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)], col, mats["braises"], c))
    commun.fusionner("BRAISES", morceaux)
    flammes = []
    for k, (dx, dy, h, l) in enumerate(df["langues"]):
        penche = Vector((alea.uniform(-0.08, 0.08), alea.uniform(-0.03, 0.02), 0.0)) * (h / 0.3)
        flammes.append(langue(f"FLAMME_{k}", Vector((fx + dx, fy + dy, zb + 0.05)), h, l, penche, k * 1.7, col, mats["feu"]))
    commun.fusionner("FEU", flammes)  # origine : base de la première flamme (le site anime l'objet entier)


def cheminee(af, it: dict, sol: float, fond: float, col, mats: dict) -> dict:
    """Cheminée en pierre avec un vrai foyer en creux (garni de suie), âtre, manteau, feu, pile de bûches."""
    ch, fo, at = it["cheminee"], it["cheminee"]["foyer"], it["cheminee"]["atre"]
    y_face = fond - ch["profondeur"]
    p = fo["profondeur"]

    def haut(x: float) -> float:
        return af.z_dessous_toit(x) - af.doublage * af.tan

    blocs = [commun.prisme_y("CHEMINEE_FOND", [(ch["x0"], sol), (ch["x1"], sol), (ch["x1"], haut(ch["x1"])), (ch["x0"], haut(ch["x0"]))], y_face + p, fond, col, mats["pierre"]),
             commun.prisme_y("CHEMINEE_G", [(ch["x0"], sol), (fo["x0"], sol), (fo["x0"], haut(fo["x0"])), (ch["x0"], haut(ch["x0"]))], y_face, y_face + p, col, mats["pierre"]),
             commun.prisme_y("CHEMINEE_D", [(fo["x1"], sol), (ch["x1"], sol), (ch["x1"], haut(ch["x1"])), (fo["x1"], haut(fo["x1"]))], y_face, y_face + p, col, mats["pierre"]),
             commun.prisme_y("CHEMINEE_LINTEAU", [(fo["x0"], sol + fo["z1"]), (fo["x1"], sol + fo["z1"]), (fo["x1"], haut(fo["x1"])), (fo["x0"], haut(fo["x0"]))], y_face, y_face + p, col, mats["pierre"]),
             commun.boite("CHEMINEE_SEUIL", fo["x0"], fo["x1"], y_face, y_face + p, sol, sol + fo["z0"], col, mats["pierre"])]
    commun.fusionner("CHEMINEE_INT", blocs)
    s = 0.012  # garniture de suie, juste devant la pierre
    zb, zh = sol + fo["z0"], sol + fo["z1"]
    suie = [commun.boite("SUIE_FOND", fo["x0"], fo["x1"], y_face + p - s, y_face + p, zb, zh, col, mats["suie"]),
            commun.boite("SUIE_G", fo["x0"], fo["x0"] + s, y_face, y_face + p, zb, zh, col, mats["suie"]),
            commun.boite("SUIE_D", fo["x1"] - s, fo["x1"], y_face, y_face + p, zb, zh, col, mats["suie"]),
            commun.boite("SUIE_HAUT", fo["x0"], fo["x1"], y_face, y_face + p, zh - s, zh, col, mats["suie"]),
            commun.boite("SUIE_SOL", fo["x0"], fo["x1"], y_face, y_face + p, zb, zb + 0.004, col, mats["suie"])]
    commun.fusionner("FOYER", suie)
    boite_r("ATRE", at["x0"], at["x1"], y_face - at["profondeur"], y_face, sol, sol + at["hauteur"], col, mats["pierre"], 0.01, 1)
    boite_r("MANTEAU", ch["x0"] - 0.05, ch["x1"] + 0.05, y_face - 0.15, y_face, sol + ch["manteau"], sol + ch["manteau"] + 0.06, col, mats["noyer"], 0.006, 2)
    fx, fy = (fo["x0"] + fo["x1"]) / 2, y_face + p * 0.45
    feu_et_braises(it["detail"]["feu"], fx, fy, zb, col, mats)
    # Pile de bûches à côté de l'âtre (entre la bibliothèque et la cheminée)
    pile = []
    pb = it["detail"]["pileBuches"]
    alea = random.Random(pb["graine"])
    for rang, (nb, z) in enumerate(((3, 0.05), (2, 0.135), (1, 0.215))):
        for k in range(nb):
            yy = fond - 0.06 - (k + 0.5 + (3 - nb) / 2) * 0.1
            r = alea.uniform(0.042, 0.052)
            pile.append(cylindre_entre(f"PILE_{rang}_{k}", (pb["x"] - 0.2, yy, sol + z), (pb["x"] + 0.2 + alea.uniform(-0.03, 0.03), yy + alea.uniform(-0.01, 0.01), sol + z), r, col, mats["bois"], 10))
    commun.fusionner("PILE_BUCHES", pile)
    # LUM_FEU : dans les flammes, au-dessus des bûches (devant la bouche, elle éclairait la face avant des bûches)
    return {"feu": Vector((fx, fy - 0.055, zb + 0.28)), "y_face": y_face}


# ---------------------------------------------------------------- fond de la pièce et entrée

def bibliotheque(it: dict, sol: float, fond: float, col, mats: dict) -> None:
    """Bibliothèque en noyer (montants, plinthe, 4 tablettes) et une centaine de livres gris, debout, couchés ou penchés."""
    bi, dl = it["bibliotheque"], it["detail"]["livres"]
    x0, x1, y0, y1 = bi["x0"], bi["x1"], fond - bi["profondeur"], fond
    e = 0.022
    niveaux = [sol + 0.06 + k * 0.375 for k in range(5)]
    morceaux = [boite_r("BIB_G", x0, x0 + e, y0, y1, sol, sol + bi["hauteur"], col, mats["noyer"], 0.003, 1),
                boite_r("BIB_D", x1 - e, x1, y0, y1, sol, sol + bi["hauteur"], col, mats["noyer"], 0.003, 1),
                boite_r("BIB_HAUT", x0, x1, y0, y1, sol + bi["hauteur"] - 0.025, sol + bi["hauteur"], col, mats["noyer"], 0.003, 1),
                commun.boite("BIB_PLINTHE", x0 + e, x1 - e, y0 + 0.02, y1, sol, sol + 0.06, col, mats["noyer"]),
                commun.boite("BIB_DOS", x0 + e, x1 - e, y1 - 0.01, y1, sol + 0.06, sol + bi["hauteur"] - 0.025, col, mats["noyer"])]
    morceaux += [boite_r(f"BIB_TABLETTE_{k}", x0 + e, x1 - e, y0, y1 - 0.01, z - 0.02, z, col, mats["noyer"], 0.003, 1) for k, z in enumerate(niveaux[1:], 1)]
    commun.fusionner("BIBLIOTHEQUE", morceaux)
    alea = random.Random(dl["graine"])
    livres = []
    for n, z in enumerate(niveaux):
        x = x0 + e + alea.uniform(0.01, 0.06)
        fin = x1 - e - 0.01
        while x < fin - 0.03:
            if alea.random() < 0.12:  # un vide
                x += alea.uniform(0.04, 0.12)
                continue
            mat = alea.choice(mats["livres"])
            prof = alea.uniform(0.15, bi["profondeur"] - 0.06)
            if alea.random() < 0.1 and fin - x > 0.3:  # pile de livres couchés
                larg = alea.uniform(0.2, 0.28)
                zz = z
                for k in range(alea.randint(2, 4)):
                    ep = alea.uniform(0.025, 0.045)
                    livres.append(commun.boite(f"LIVRE_{n}_{len(livres)}", x, x + larg * alea.uniform(0.85, 1.0), y0 + 0.02, y0 + 0.02 + prof, zz, zz + ep, col, alea.choice(mats["livres"])))
                    zz += ep
                x += larg + 0.01
                continue
            larg = alea.uniform(dl["epaisseur"][0], dl["epaisseur"][1])
            haut = alea.uniform(dl["hauteur"][0], dl["hauteur"][1])
            if alea.random() < 0.08 and x + 0.12 < fin:  # livre penché contre le précédent
                angle = math.radians(alea.uniform(8, 16))
                rot = Matrix.Rotation(-angle, 3, "Y")
                centre = Vector((x + larg / 2 + haut / 2 * math.sin(angle), y0 + 0.02 + prof / 2, z + haut / 2 * math.cos(angle) + larg / 2 * math.sin(angle)))
                livres.append(boite_tournee(f"LIVRE_{n}_{len(livres)}", centre, (larg, prof, haut), rot, col, mat))
                x += larg + haut * math.sin(angle) + 0.005
                continue
            livres.append(commun.boite(f"LIVRE_{n}_{len(livres)}", x, x + larg, y0 + 0.02, y0 + 0.02 + prof, z, z + haut, col, mat))
            x += larg + alea.uniform(0.0, 0.004)
    commun.fusionner("LIVRES", livres)


def mur_du_fond(af, it: dict, sol: float, col, mats: dict) -> dict:
    """Bibliothèque, cheminée, cadre, vase avec une branche de sapin."""
    fond = af.fond - 0.03
    bibliotheque(it, sol, fond, col, mats)
    reperes = cheminee(af, it, sol, fond, col, mats)
    ch, y_face = it["cheminee"], reperes.pop("y_face")
    fx = (ch["foyer"]["x0"] + ch["foyer"]["x1"]) / 2
    zc = sol + ch["manteau"] + 0.5
    lc, hc, bord = 0.25, 0.2, 0.03
    cadre = [boite_r("CADRE_H", fx - lc, fx + lc, y_face - 0.03, y_face, zc + 2 * hc - bord, zc + 2 * hc, col, mats["noir"], 0.003, 1),
             boite_r("CADRE_B", fx - lc, fx + lc, y_face - 0.03, y_face, zc, zc + bord, col, mats["noir"], 0.003, 1),
             boite_r("CADRE_G", fx - lc, fx - lc + bord, y_face - 0.03, y_face, zc + bord, zc + 2 * hc - bord, col, mats["noir"], 0.003, 1),
             boite_r("CADRE_D", fx + lc - bord, fx + lc, y_face - 0.03, y_face, zc + bord, zc + 2 * hc - bord, col, mats["noir"], 0.003, 1)]
    commun.fusionner("CADRE", cadre)
    toile = commun.objet("CADRE_TOILE", [(fx - lc + bord, y_face - 0.012, zc + bord), (fx + lc - bord, y_face - 0.012, zc + bord),
                                         (fx + lc - bord, y_face - 0.012, zc + 2 * hc - bord), (fx - lc + bord, y_face - 0.012, zc + 2 * hc - bord)],
                         [(0, 1, 2, 3)], col, mats["toile"], (fx, y_face - 0.012, zc + hc))
    uv = toile.data.uv_layers.new(name="UVMap")
    for boucle, coord in zip(toile.data.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[boucle.index].uv = coord
    # Vase en céramique (tour) et branche de sapin : tige courbe et brins d'aiguilles
    vx, vy, vz = ch["x0"] + 0.15, y_face - 0.08, sol + ch["manteau"] + 0.06
    vase = tour("VASE", [(0.0, vz), (0.04, vz), (0.055, vz + 0.05), (0.05, vz + 0.12), (0.03, vz + 0.18), (0.033, vz + 0.2), (0.027, vz + 0.2), (0.024, vz + 0.17), (0.0, vz + 0.17)], (vx, vy), col, mats["ceramique"], 20)
    alea = random.Random(it["detail"]["branche"]["graine"])
    tige = [Vector((vx, vy, vz + 0.15)), Vector((vx + 0.02, vy - 0.01, vz + 0.3)), Vector((vx + 0.07, vy - 0.02, vz + 0.42)), Vector((vx + 0.14, vy - 0.03, vz + 0.5))]
    morceaux = [cylindre_entre(f"TIGE_{k}", a, b, 0.004, col, mats["noyer"], 6) for k, (a, b) in enumerate(zip(tige, tige[1:]))]
    for k in range(it["detail"]["branche"]["brins"]):
        i = alea.randint(1, len(tige) - 2)
        f = alea.random()
        p = tige[i].lerp(tige[i + 1], f)
        cote = alea.choice((-1, 1))
        d = Vector((cote * alea.uniform(0.04, 0.08), alea.uniform(-0.02, 0.02), alea.uniform(0.0, 0.03)))
        largeur = Vector((0.0, 0.012, 0.0))
        morceaux.append(commun.objet(f"BRIN_{k}", [p - largeur, p + largeur, p + d + largeur * 0.3, p + d - largeur * 0.3], [(0, 1, 2, 3)], col, mats["sapin"], p))
    commun.fusionner("BRANCHE", morceaux)
    return reperes


def entree(it: dict, sol: float, col, mats: dict) -> None:
    """Portemanteau (pied à trois branches, mât, quatre patères), skis aux spatules relevées, tapis."""
    pm = it["portemanteau"]
    pieces = [tour("PORTEMANTEAU_MAT", [(0.0, sol + 0.02), (0.022, sol + 0.02), (0.022, sol + pm["hauteur"]), (0.03, sol + pm["hauteur"] + 0.03), (0.0, sol + pm["hauteur"] + 0.05)], (pm["x"], pm["y"]), col, mats["noyer"], 12)]
    for k in range(3):
        a = 2 * math.pi * k / 3 + math.pi / 6
        pieces.append(cylindre_entre(f"PORTEMANTEAU_PIED_{k}", (pm["x"], pm["y"], sol + 0.06), (pm["x"] + 0.24 * math.cos(a), pm["y"] + 0.24 * math.sin(a), sol + 0.012), 0.014, col, mats["noyer"], 8))
    for k in range(4):  # la patère k = 0 porte le manteau (ANCHOR_COAT : vers -Y, à la hauteur du crochet)
        a = -math.pi / 2 + k * math.pi / 2
        z = sol + pm["crochet"] - (0.0 if k % 2 == 0 else 0.08)
        bout = Vector((pm["x"] + 0.12 * math.cos(a), pm["y"] + 0.12 * math.sin(a), z))
        pieces.append(cylindre_entre(f"PORTEMANTEAU_PATERE_{k}", (pm["x"], pm["y"], z - 0.05), bout, 0.008, col, mats["laiton"], 8))
    commun.fusionner("PORTEMANTEAU", pieces)

    sk = it["skis"]
    skis = []
    for i, dx in enumerate((-0.05, 0.05)):
        bas = Vector((sk["x"] + dx, sk["y"] + 0.26, sol))
        haut = Vector((sk["x"] + dx, sk["y"] - 0.04, sol + sk["longueur"] * 0.99))
        axe = (haut - bas).normalized()
        devant = Vector((0.0, 1.0, 0.0)).cross(axe).cross(axe).normalized() * -1  # perpendiculaire à l'axe, vers la pièce
        sommets, faces, pas = [], [], 12
        for k in range(pas + 1):
            t = k / pas
            spatule = max(0.0, (t - 0.86) / 0.14) ** 2 * 0.09  # la pointe se relève vers la pièce
            c = bas.lerp(haut, t) + devant * spatule
            demi = 0.035 * (1.0 if t < 0.9 else 1 - (t - 0.9) * 3)
            for sx in (-1, 1):
                for sz in (-1, 1):
                    sommets.append(c + Vector((sx * demi, 0.0, 0.0)) + devant * (sz * 0.009))
        for k in range(pas):
            a, b = 4 * k, 4 * (k + 1)
            faces += [(a, a + 1, b + 1, b), (a + 2, b + 2, b + 3, a + 3), (a, b, b + 2, a + 2), (a + 1, a + 3, b + 3, b + 1)]
        faces += [(0, 2, 3, 1), (4 * pas, 4 * pas + 1, 4 * pas + 3, 4 * pas + 2)]
        ski = commun.objet(f"SKI_{i}", sommets, faces, col, mats["noyer"], bas)
        lisser(ski)
        skis.append(ski)
    commun.fusionner("SKIS", skis)
    ta = it["tapis"]
    boite_r("TAPIS", ta["x0"], ta["x1"], ta["y0"], ta["y1"], sol, sol + 0.012, col, mats["tapis"], 0.004, 1)


def plan_ombre(it: dict, sol: float, col, mat) -> None:
    """Ombre douce sous la chaise, pour le site seulement (masquée dans les rendus Cycles, où la chaise a son ombre)."""
    s, r = it["siege"], it["chaise"]["rayonPietement"] + 0.12
    o = commun.objet("PLAN_OMBRE_CHAISE", [(s["x"] - r, s["y"] - r, sol + 0.013), (s["x"] + r, s["y"] - r, sol + 0.013), (s["x"] + r, s["y"] + r, sol + 0.013), (s["x"] - r, s["y"] + r, sol + 0.013)],
                     [(0, 1, 2, 3)], col, mat, (s["x"], s["y"], sol))
    uv = o.data.uv_layers.new(name="UVMap")
    for boucle, coord in zip(o.data.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[boucle.index].uv = coord
    o.hide_render = True
