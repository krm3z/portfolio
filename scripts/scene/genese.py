"""Genèse de l'entrée (étape I) : CABANE_FILAIRE et CABANE_POINTS, dans la collection GENESE de la scène EXTERIEUR.

- CABANE_FILAIRE : arêtes isolées (sans faces), posées sur les coordonnées exactes de la cabane. Deux sources :
  1. les arêtes vives des volumes de la cabane (bord libre, ou angle entre les deux faces au-dessus du seuil) ;
  2. le calepinage des deux pans du toit : des rangs parallèles au faîtage et des joints décalés d'un demi-bloc
     d'un rang à l'autre, comme les blocs dessinés de la référence A2.
  Les doublons (même segment à 1 mm près) sont retirés.
- CABANE_POINTS : sommets isolés, tirés au hasard sur ces arêtes en proportion de leur longueur (graine fixe) :
  c'est vers eux que convergent les points du nuage de départ, dans le site.

Réglages : blender/scene-cotes.json → genese. À lancer après cabane.py.
"""

import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
import commun  # noqa: E402

PRECISION = 3  # arrondi des extrémités, en décimales de mètre (1 mm) : sert à repérer les doublons


def aretes_vives(obj: bpy.types.Object, angle_deg: float, longueur_min: float) -> list:
    """Arêtes vives d'un objet, en coordonnées du monde : bord libre, ou faces voisines à plus de `angle_deg`."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    seuil = math.radians(angle_deg)
    segments = []
    for e in bm.edges:
        faces = e.link_faces
        vive = len(faces) != 2 or faces[0].normal.angle(faces[1].normal, 0.0) > seuil
        if vive and e.calc_length() >= longueur_min:
            segments.append((e.verts[0].co.copy(), e.verts[1].co.copy()))
    bm.free()
    return segments


def au_sol(segments: list) -> list:
    """Coupe les segments au niveau du sol (z = 0) : les volumes descendent 0,3 m sous la neige, la genèse non."""
    sortie = []
    for a, b in segments:
        if a.z < 0 and b.z < 0:
            continue
        if a.z < 0 or b.z < 0:
            haut, bas = (a, b) if a.z >= 0 else (b, a)
            bas = haut.lerp(bas, haut.z / (haut.z - bas.z))
            a, b = haut, bas
        sortie.append((a, b))
    return sortie


def calepinage_toit(af: commun.AFrame, cab: dict, g: dict) -> list:
    """Rangs et joints sur le dessus des deux pans du toit (du débord avant au débord arrière)."""
    y0, y1 = -cab["debordAvant"], cab["profondeur"] + cab["debordArriere"]
    z_bas = g["toitZBas"]
    x_bas = af.demi_ext - z_bas / af.tan  # bord bas du dessus du pan, à z_bas
    rampant = math.hypot(x_bas, af.faitage - z_bas)
    rangs = max(1, round(rampant / g["rang"]))
    blocs = max(1, round((y1 - y0) / g["bloc"]))
    pas_y = (y1 - y0) / blocs

    def point(cote: int, u: float, y: float) -> Vector:
        """u = 0 au bord bas, 1 au faîtage ; cote = +1 (pan droit) ou -1 (pan gauche)."""
        return Vector((cote * x_bas * (1 - u), y, z_bas + (af.faitage - z_bas) * u))

    segments = []
    for cote in (1, -1):
        for r in range(rangs + 1):  # lignes de rang, coupées à chaque joint pour rester des arêtes isolées courtes
            u = r / rangs
            for b in range(blocs):
                segments.append((point(cote, u, y0 + b * pas_y), point(cote, u, y0 + (b + 1) * pas_y)))
        for r in range(rangs):  # joints : décalés d'un demi-bloc un rang sur deux
            ua, ub = r / rangs, (r + 1) / rangs
            decalage = 0.5 * pas_y if r % 2 else 0.0
            y = y0 + decalage + (0 if decalage else pas_y)
            while y < y1 - 1e-6:
                segments.append((point(cote, ua, y), point(cote, ub, y)))
                y += pas_y
    return segments


def cle(a: Vector, b: Vector) -> tuple:
    pa, pb = tuple(round(v, PRECISION) for v in a), tuple(round(v, PRECISION) for v in b)
    return (pa, pb) if pa <= pb else (pb, pa)


def sans_doublons(segments: list) -> list:
    vus, sortie = set(), []
    for a, b in segments:
        k = cle(a, b)
        if k not in vus and k[0] != k[1]:
            vus.add(k)
            sortie.append((a, b))
    return sortie


def tirer_points(segments: list, n: int, graine: int) -> list:
    """n points sur les segments, chaque segment tiré en proportion de sa longueur (même graine = mêmes points)."""
    alea = random.Random(graine)
    cumul, total = [], 0.0
    for a, b in segments:
        total += (b - a).length
        cumul.append(total)
    points = []
    for _ in range(n):
        cible = alea.random() * total
        bas, haut = 0, len(cumul) - 1
        while bas < haut:  # recherche dichotomique du segment qui contient la distance tirée
            milieu = (bas + haut) // 2
            if cumul[milieu] < cible:
                bas = milieu + 1
            else:
                haut = milieu
        a, b = segments[bas]
        points.append(a.lerp(b, alea.random()))
    return points


def main() -> dict:
    c = commun.cotes()
    g, cab = c["genese"], c["cabane"]
    af = commun.AFrame(c)
    sc = bpy.data.scenes["EXTERIEUR"]
    col = commun.collection(sc, "GENESE")
    commun.vider(col)
    mat = commun.emissif("EMI_GENESE", c["materiaux"]["EMI_GENESE"], 1.0)

    segments = []
    for nom in g["objets"]:
        segments += aretes_vives(bpy.data.objects[nom], g["angleArete"], g["longueurMin"])
    vives = len(segments)
    segments = sans_doublons(au_sol(segments) + calepinage_toit(af, cab, g))

    sommets, index, aretes = [], {}, []
    for a, b in segments:
        ids = []
        for p in (a, b):
            k = tuple(round(v, PRECISION) for v in p)
            if k not in index:
                index[k] = len(sommets)
                sommets.append(p)
            ids.append(index[k])
        aretes.append(tuple(ids))
    filaire = commun.objet("CABANE_FILAIRE", sommets, [], col, mat, aretes=aretes)
    points = tirer_points(segments, g["points"], g["graine"])
    nuage = commun.objet("CABANE_POINTS", points, [], col, mat)
    longueur = sum((b - a).length for a, b in segments)
    for obj in (filaire, nuage):
        obj.hide_render = True  # objets du site : ni dans les rendus fixes, ni dans les cuissons
        obj["note"] = "genèse de l'entrée : le site dessine les arêtes, puis les points convergent et la cabane devient matière"
    filaire["aretes"] = len(aretes)
    filaire["longueur_m"] = round(longueur, 2)
    nuage["points"] = len(points)
    nuage["graine"] = g["graine"]
    return {"aretes": len(aretes), "dont_aretes_vives": vives, "sommets": len(sommets), "longueur_m": round(longueur, 1), "points": len(points)}


if __name__ == "__main__":
    __result__ = main()
