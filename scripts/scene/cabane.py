"""Cabane A-frame, côté extérieur (scène EXTERIEUR, collection CABANE). Étape G : extérieur détaillé.

Cotes : blender/scene-cotes.json → cabane (volumes de l'arrêt 1) et cabane.detail (détails de l'étape G).
Le doublage intérieur et le mobilier sont dans interieur.py ; les textures et les UV dans materiaux.py.

Détails : neige du toit en grille bruitée avec une corniche au bord avant, stalactites pendues à la corniche,
rives (planches de bord), cheminée relevée avec couronnement, conduit, chapeau et congère côté amont,
porte en planches rainurées (pentures et poignée en métal noir), perron en planches avec de la neige hors de l'abri,
appui de la vitre, lanterne Poly Haven réduite (EMI_LANTERNE), plan imposteur derrière la vitre (pour le site).
"""

import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

sys.path.insert(0, os.path.dirname(__file__))
import commun  # noqa: E402

SOUS_SOL = -0.3  # les volumes descendent sous le sol : pas de jour au-dessus de la neige quand le terrain ondule
ENFOUI = 0.01  # la neige s'enfonce d'1 cm dans ce qui la porte : pas de jour entre les deux


def materiaux(c: dict) -> dict:
    m = c["materiaux"]
    return {
        "bois": commun.materiau("MAT_BOIS_EXTERIEUR", m["MAT_BOIS_EXTERIEUR"], 0.9),
        "neige": commun.materiau("MAT_NEIGE", m["MAT_NEIGE"], 0.95),
        "menuiserie": commun.materiau("MAT_MENUISERIE", m["MAT_MENUISERIE"], 0.6),
        "pierre": commun.materiau("MAT_PIERRE", m["MAT_PIERRE"], 0.9),
        "metal": commun.materiau("MAT_METAL_NOIR", m["MAT_METAL_NOIR"], 0.55, 1.0),
        "glace": commun.materiau("MAT_GLACE", m["MAT_GLACE"], 0.1),
        "lanterne": commun.materiau("MAT_LANTERNE", m["MAT_METAL_NOIR"], 0.5, 1.0),
        "vitre": commun.vitre("MAT_VITRE", m["MAT_VITRE"]),
        "verre_lanterne": commun.emissif("EMI_LANTERNE", m["EMI_AMBRE"], 3.0),
        "joints": commun.emissif("EMI_JOINTS", m["EMI_AMBRE"], 1.5),
        "porte_int": commun.emissif("EMI_PORTE_INTERIEUR", m["EMI_AMBRE"], 2.0),
        "imposteur": commun.materiau("MAT_IMPOSTEUR_VITRE", m["MAT_MENUISERIE"], 1.0),
    }


def normales_dehors(obj: bpy.types.Object) -> None:
    """Remet les normales vers l'extérieur (maillages construits à la main)."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()


def lisse(a: float, b: float, x: float) -> float:
    """Smoothstep de a vers b (a > b permis : la courbe descend)."""
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def coussin(nom: str, x0: float, x1: float, y0: float, y1: float, z: float, h: float, col, mat, graine: int = 0, pas: int = 10):
    """Congère posée sur un plan horizontal : contour irrégulier qui s'amincit jusqu'à zéro, plus épaisse côté y1
    (contre le mur), dessus bosselé à deux échelles. (Avant l'étape H : un pavé arrondi, « boudiné ».)"""
    sommets, faces = [], []
    for j in range(pas + 1):
        for i in range(pas + 1):
            u, v = i / pas, j / pas
            x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * v
            # Distance « rectangle arrondi » au centre (1 sur le bord), cassée par un bruit : le contour serpente
            d = (abs(2 * u - 1) ** 3 + abs(2 * v - 1) ** 3) ** (1 / 3) + 0.2 * noise.noise(Vector((x * 3.1, y * 3.1, graine + 0.5)))
            forme = 0.0 if i in (0, pas) or j in (0, pas) else lisse(1.0, 0.5, d)
            congere = 0.7 + 0.55 * v  # le vent pousse la neige contre le mur
            bosse = 1 + 0.3 * noise.noise(Vector((x * 2.3, y * 2.3, graine))) + 0.12 * noise.noise(Vector((x * 7.0, y * 7.0, graine + 3)))
            sommets.append((x, y, z - ENFOUI + (h + ENFOUI) * forme * congere * bosse))
    for j in range(pas):
        for i in range(pas):
            a = j * (pas + 1) + i
            faces.append((a, a + 1, a + pas + 2, a + pas + 1))
    # Dessous : un seul polygone sous le bord (les sommets du bord sont au niveau du support)
    bord = [j * (pas + 1) + i for i in range(pas + 1) for j in (0,)] + [j * (pas + 1) + pas for j in range(1, pas + 1)]
    bord += [pas * (pas + 1) + i for i in range(pas - 1, -1, -1)] + [j * (pas + 1) for j in range(pas - 1, 0, -1)]
    faces.append(tuple(reversed(bord)))
    obj = commun.objet(nom, sommets, faces, col, mat, ((x0 + x1) / 2, (y0 + y1) / 2, z))
    normales_dehors(obj)
    return obj


# ---------------------------------------------------------------- toit et neige

def toit(af: commun.AFrame, cab: dict, col, mats: dict) -> bpy.types.Object:
    """Deux pans épais (0,30 m) du débord avant au débord arrière, et les rives (planches de bord) devant et derrière."""
    y0, y1 = -cab["debordAvant"], cab["profondeur"] + cab["debordArriere"]
    bas_ext = af.demi_ext - SOUS_SOL / af.tan
    bas_int = af.demi_int0 - SOUS_SOL / af.tan
    sommet_int = af.demi_int0 * af.tan
    droit = [(bas_ext, SOUS_SOL), (0.0, af.faitage), (0.0, sommet_int), (bas_int, SOUS_SOL)]
    gauche = [(-x, z) for x, z in reversed(droit)]
    pans = [commun.prisme_y("CABANE_TOIT_D", droit, y0, y1, col, mats["bois"]), commun.prisme_y("CABANE_TOIT_G", gauche, y0, y1, col, mats["bois"])]
    # Rives : la tranche du pan, élargie de `debord` de chaque côté (planche de bord en bois)
    r = cab["detail"]["rives"]
    d, e = r["debord"], r["epaisseur"]
    hx = d / af.sin  # décalage horizontal d'une ligne de pente de d (perpendiculairement)
    nz = af.demi_ext / math.hypot(af.faitage, af.demi_ext)  # composante verticale de la normale du pan
    rive = [(bas_ext + hx, SOUS_SOL), (0.0, af.faitage + d / nz), (0.0, sommet_int - d / nz), (bas_int - hx, SOUS_SOL)]
    for nom, (ya, yb) in (("AVANT", (y0 - e, y0)), ("ARRIERE", (y1, y1 + e))):
        pans.append(commun.prisme_y(f"RIVE_{nom}_D", rive, ya, yb, col, mats["bois"]))
        pans.append(commun.prisme_y(f"RIVE_{nom}_G", [(-x, z) for x, z in reversed(rive)], ya, yb, col, mats["bois"]))
    return commun.fusionner("CABANE_TOIT", pans)


def epaisseur_neige(n: dict, t: float, x: float, y: float) -> float:
    """Épaisseur de la neige (perpendiculaire au pan) : 20 cm au faîtage, 38 cm en bas, bruit doux."""
    d = n["detail"]
    k = d["echelleBruit"]
    bruit = noise.noise(Vector((x * k, y * k, d["graine"]))) + 0.5 * noise.noise(Vector((x * 2.7 * k, y * 2.7 * k, d["graine"] + 3)))
    return n["faitage"] + (n["bas"] - n["faitage"]) * t + d["bruit"] * bruit


def rangees_y(cab: dict) -> list:
    """Rangées le long de Y : (y, part de l'épaisseur, affaissement). Corniche arrondie devant, bord arrondi derrière."""
    d = cab["detail"]["neigeToit"]
    y0, y1 = -cab["debordAvant"], cab["profondeur"] + cab["debordArriere"]
    c, a = d["corniche"], d["affaissement"]
    devant = [(y0 - c * s, math.sqrt(max(0.0, 1 - s * s)), a * s * s) for s in (1.0, 0.8, 0.55, 0.25)]
    milieu = [(y0 + (y1 - y0) * k / d["pasProfondeur"], 1.0, 0.0) for k in range(d["pasProfondeur"] + 1)]
    derriere = [(y1 + 0.03, 0.7, 0.01), (y1 + 0.05, 0.0, 0.02)]
    return devant + milieu + derriere


def neige_toit(af: commun.AFrame, cab: dict, col, mat) -> bpy.types.Object:
    """Neige des pans : grille bruitée fermée (dessus, dessous, bords), les deux côtés se rejoignent au faîtage."""
    n = dict(cab["neigeToit"], detail=cab["detail"]["neigeToit"])
    hyp = math.hypot(af.faitage, af.demi_ext)
    nx, nz = af.faitage / hyp, af.demi_ext / hyp  # normale extérieure du pan droit
    pas = n["detail"]["pasPente"]
    rangees = rangees_y(cab)
    couches = []
    for cote in (1, -1):
        dessus, dessous = [], []
        for y, part, chute in rangees:
            for i in range(pas + 1):
                t = i / pas
                z = af.faitage - t * (af.faitage - n["arretAuDessusDuSol"])
                x = (af.faitage - z) / af.tan
                e = epaisseur_neige(n, t, 0.0 if i == 0 else x, y) * part
                if i == 0:  # faîtage : point commun aux deux côtés, à la verticale de l'arête
                    haut = (0.0, y, af.faitage + e / nz - chute)
                else:
                    haut = (cote * (x + nx * e), y, z + nz * e - chute)
                dessus.append(haut)
                dessous.append((cote * (x - nx * ENFOUI), y, z - nz * ENFOUI - chute))
        nb = pas + 1
        total = len(dessus)
        faces = []
        for j in range(len(rangees) - 1):
            for i in range(pas):
                a = j * nb + i
                faces.append((a, a + 1, a + nb + 1, a + nb))
                faces.append((total + a, total + a + nb, total + a + nb + 1, total + a + 1))
        for j in range(len(rangees) - 1):  # bords du faîtage et du bas
            for i in (0, pas):
                a = j * nb + i
                faces.append((a, a + nb, total + a + nb, total + a))
        for j in (0, len(rangees) - 1):  # bouts avant et arrière
            for i in range(pas):
                a = j * nb + i
                faces.append((a, total + a, total + a + 1, a + 1))
        obj = commun.objet(f"NEIGE_TOIT_{'D' if cote > 0 else 'G'}", dessus + dessous, faces, col, mat)
        normales_dehors(obj)
        couches.append(obj)
    return commun.fusionner("NEIGE_TOIT", couches)


def dessus_neige(af: commun.AFrame, cab: dict, x: float) -> float:
    """Hauteur du dessus de la neige du toit à l'abscisse |x| (sans le bruit) : sert aux stalactites et à la congère."""
    n = cab["neigeToit"]
    z_pan = (af.demi_ext - abs(x)) * af.tan
    t = min(1.0, max(0.0, (af.faitage - z_pan) / (af.faitage - n["arretAuDessusDuSol"])))
    e = n["faitage"] + (n["bas"] - n["faitage"]) * t
    hyp = math.hypot(af.faitage, af.demi_ext)
    nx, nz = af.faitage / hyp, af.demi_ext / hyp
    return z_pan + e * (nz + af.tan * nx)  # décalage le long de la normale, ramené à la verticale


def stalactites(af: commun.AFrame, cab: dict, col, mat) -> bpy.types.Object:
    """Stalactites pendues à la corniche avant : cônes à 6 pans, un peu tordus, plus longues en bas du pan."""
    s = cab["detail"]["stalactites"]
    porte = cab["porte"]
    alea = random.Random(s["graine"])
    y = -cab["debordAvant"] - 0.6 * cab["detail"]["neigeToit"]["corniche"]
    pieces = []
    for cote in (1, -1):
        for k in range(s["parCote"]):
            z = s["zMin"] + (s["zMax"] - s["zMin"]) * (k + alea.uniform(0.1, 0.9)) / s["parCote"]
            x = cote * (af.faitage - z) / af.tan
            haut = z - 0.03  # sous la corniche, qui repose sur le dessus du pan (à la hauteur z pour cette abscisse)
            bas_du_pan = 1 - (z - s["zMin"]) / (s["zMax"] - s["zMin"])
            longueur = s["longueur"][0] + (s["longueur"][1] - s["longueur"][0]) * alea.random() * (0.4 + 0.6 * bas_du_pan)
            if abs(x - porte["x"]) < porte["largeur"] / 2 + 0.3 and haut - longueur < 2.6:
                continue  # rien au-dessus du passage de la porte
            rayon = alea.uniform(*s["rayon"])
            penche = Vector((alea.uniform(-0.03, 0.03), alea.uniform(-0.02, 0.02)))
            anneaux = [(0.0, rayon), (0.35, rayon * 0.62), (0.7, rayon * 0.32), (1.0, 0.0)]
            sommets, faces = [], []
            for h, r in anneaux[:-1]:
                for a in range(6):
                    th = 2 * math.pi * a / 6
                    rr = r * alea.uniform(0.85, 1.1)
                    sommets.append((x + rr * math.cos(th) + penche.x * h, y + rr * math.sin(th) + penche.y * h, haut - longueur * h))
            sommets.append((x + penche.x, y + penche.y, haut - longueur))
            for anneau in range(2):
                for a in range(6):
                    b = (a + 1) % 6
                    faces.append((anneau * 6 + a, anneau * 6 + b, (anneau + 1) * 6 + b, (anneau + 1) * 6 + a))
            pointe = len(sommets) - 1
            faces += [(12 + a, 12 + (a + 1) % 6, pointe) for a in range(6)]
            faces.append(tuple(range(5, -1, -1)))
            pieces.append(commun.objet(f"STALACTITE_{len(pieces):02d}", sommets, faces, col, mat, (x, y, haut)))
    obj = commun.fusionner("STALACTITES", pieces)
    normales_dehors(obj)
    return obj


# ---------------------------------------------------------------- façade, porte, perron

def pignon_et_socle(af: commun.AFrame, cab: dict, col, mat) -> None:
    """Pignon arrière plein (face extérieure) et socle de la façade sous la vitre."""
    sommet_int = af.demi_int0 * af.tan
    triangle = [(-af.demi_int(SOUS_SOL), SOUS_SOL), (af.demi_int(SOUS_SOL), SOUS_SOL), (0.0, sommet_int)]
    commun.prisme_y("CABANE_PIGNON", triangle, af.fond + 0.02, cab["profondeur"], col, mat)
    socle = [(-af.demi_int(SOUS_SOL), SOUS_SOL), (af.demi_int(SOUS_SOL), SOUS_SOL), (af.demi_int(af.sol), af.sol), (-af.demi_int(af.sol), af.sol)]
    commun.prisme_y("CABANE_SOCLE", socle, 0.0, cab["epaisseurFacade"], col, mat)


def facade(af: commun.AFrame, cab: dict, col, mats: dict) -> None:
    """Vitre (FENETRE) percée pour la porte, menuiseries et appui, liserés, plan chaud, plan imposteur."""
    s, ep = cab["sectionMenuiserie"], cab["epaisseurFacade"]
    p = cab["porte"]
    px0, px1 = p["x"] - p["largeur"] / 2, p["x"] + p["largeur"] / 2
    jambage_g, jambage_d = px0 - s / 2, px1 + s / 2
    linteau = cab["traverses"][0]
    sommet_int = af.demi_int0 * af.tan
    ym = ep / 2
    contour = [
        (-af.demi_int(af.sol), af.sol), (jambage_g, af.sol), (jambage_g, linteau), (jambage_d, linteau),
        (jambage_d, af.sol), (af.demi_int(af.sol), af.sol), (0.0, sommet_int),
    ]
    commun.objet("FENETRE", [(x, ym, z) for x, z in contour], [tuple(range(len(contour)))], col, mats["vitre"], (0.0, ym, af.sol))

    barres = []
    for cote in (1, -1):  # montants obliques le long des pans
        bande = [(af.demi_int(af.sol), af.sol), (0.0, sommet_int), (0.0, sommet_int - s * af.tan), (af.demi_int(af.sol) - s, af.sol)]
        if cote < 0:
            bande = [(-x, z) for x, z in reversed(bande)]
        barres.append(commun.prisme_y(f"MENUISERIE_PAN_{cote}", bande, 0.0, ep, col, mats["menuiserie"]))
    for x in (jambage_g, jambage_d):
        barres.append(commun.boite(f"MENUISERIE_JAMBAGE_{x:.3f}", x - s / 2, x + s / 2, 0.0, ep, af.sol, linteau + s / 2, col, mats["menuiserie"]))
    for x in cab["montantsBas"]:
        haut = sommet_int - s if x == 0.0 else linteau
        barres.append(commun.boite(f"MENUISERIE_MONTANT_{x:.3f}", x - s / 2, x + s / 2, 0.0, ep, af.sol, haut, col, mats["menuiserie"]))
    for z in cab["traverses"]:
        d = af.demi_int(z + s / 2)
        barres.append(commun.boite(f"MENUISERIE_TRAVERSE_{z:.2f}", -d, d, 0.0, ep, z - s / 2, z + s / 2, col, mats["menuiserie"]))
    ap = cab["detail"]["appui"]  # appui sous la vitre, de part et d'autre de la porte
    for x0, x1 in ((-af.demi_int(af.sol), jambage_g - s / 2), (jambage_d + s / 2, af.demi_int(af.sol))):
        barres.append(commun.boite(f"APPUI_{x0:.2f}", x0, x1, -ap["profondeur"], 0.0, af.sol - ap["epaisseur"], af.sol + 0.005, col, mats["menuiserie"]))
    commun.fusionner("CABANE_MENUISERIES", barres)

    # Plan chaud derrière la porte, au-delà du débattement du vantail (0,95 m) ; le code ne l'affiche que porte ouverte.
    yp = ep + p["largeur"] + 0.08
    plan = [(px0, yp, af.sol), (px1, yp, af.sol), (px1, yp, af.sol + p["hauteur"]), (px0, yp, af.sol + p["hauteur"])]
    commun.objet("PORTE_INTERIEUR", plan, [(0, 1, 2, 3)], col, mats["porte_int"], (p["x"], yp, af.sol)).hide_render = True

    # Plan imposteur : la vitre vue de loin dans le site (image de l'intérieur, étape L). Juste derrière le verre.
    yi = ep + 0.02
    imp = commun.objet("FENETRE_IMPOSTEUR", [(x, yi, z) for x, z in contour], [tuple(range(len(contour)))], col, mats["imposteur"], (0.0, yi, af.sol))
    uv = imp.data.uv_layers.new(name="UVMap")
    largeur, hauteur = 2 * af.demi_int(af.sol), sommet_int - af.sol
    for boucle in imp.data.loops:
        co = imp.data.vertices[boucle.vertex_index].co
        uv.data[boucle.index].uv = ((co.x + largeur / 2) / largeur, co.z / hauteur)
    imp.hide_render = True

    # Liserés de lumière (clin d'œil à A6) : sous la porte, de chaque côté du vantail, au pied de la vitre.
    e, fil = p["epaisseur"], 0.006
    traits = [
        commun.boite("JOINT_SEUIL", px0, px1, ym - e / 2, ym + e / 2, af.sol - fil, af.sol, col, mats["joints"]),
        commun.boite("JOINT_PORTE_G", px0 - fil, px0, ym - e / 2, ym + e / 2, af.sol, af.sol + p["hauteur"], col, mats["joints"]),
        commun.boite("JOINT_PORTE_D", px1, px1 + fil, ym - e / 2, ym + e / 2, af.sol, af.sol + p["hauteur"], col, mats["joints"]),
        commun.boite("JOINT_VITRE_G", -af.demi_int(af.sol) + s, jambage_g - s / 2, ym - 0.004, ym + 0.004, af.sol, af.sol + fil, col, mats["joints"]),
        commun.boite("JOINT_VITRE_D", jambage_d + s / 2, af.demi_int(af.sol) - s, ym - 0.004, ym + 0.004, af.sol, af.sol + fil, col, mats["joints"]),
    ]
    commun.fusionner("JOINTS", traits)


def porte(af: commun.AFrame, cab: dict, col, mats: dict) -> bpy.types.Object:
    """PORTE : âme pleine, planches rainurées côté dehors (-Y), pentures et poignée en métal noir.

    L'origine reste sur l'axe de la charnière (gauche), au ras du plancher : le site la fait pivoter autour de Z.
    """
    p, d = cab["porte"], cab["detail"]["porte"]
    px0, px1 = p["x"] - p["largeur"] / 2, p["x"] + p["largeur"] / 2
    ym, e = cab["epaisseurFacade"] / 2, p["epaisseur"]
    dehors, r = ym - e / 2, d["profondeurRainure"]
    z0, z1 = af.sol, af.sol + p["hauteur"]
    pieces = [commun.boite("PORTE", px0, px1, dehors + r, ym + e / 2, z0, z1, col, mats["bois"], origine=(px0, ym, z0))]
    w = p["largeur"] / d["planches"]
    for k in range(d["planches"]):
        pieces.append(commun.boite(f"PORTE_PLANCHE_{k}", px0 + k * w + d["jeu"] / 2, px0 + (k + 1) * w - d["jeu"] / 2, dehors, dehors + r, z0, z1, col, mats["bois"]))
    pe = d["pentures"]
    for z in pe["z"]:
        pieces.append(commun.boite(f"PENTURE_{z}", px0 + 0.01, px0 + pe["longueur"], dehors - 0.006, dehors, z0 + z - pe["hauteur"] / 2, z0 + z + pe["hauteur"] / 2, col, mats["metal"]))
    po = d["poignee"]
    xp = px1 - po["retrait"]
    za, zb = z0 + po["z"][0], z0 + po["z"][1]
    pieces.append(commun.boite("POIGNEE", xp - 0.009, xp + 0.009, dehors - 0.048, dehors - 0.03, za, zb, col, mats["metal"]))
    for z in (za, zb - 0.018):
        pieces.append(commun.boite(f"POIGNEE_PATTE_{z:.2f}", xp - 0.008, xp + 0.008, dehors - 0.03, dehors, z, z + 0.018, col, mats["metal"]))
    pieces.append(commun.boite("PLATINE", xp - 0.025, xp + 0.025, dehors - 0.005, dehors, zb + 0.02, zb + 0.14, col, mats["metal"]))
    return commun.fusionner("PORTE", pieces)


def perron_et_marches(cab: dict, col, mats: dict) -> None:
    """Perron en planches parallèles à la façade, bandeau de rive, marche en planches ; neige hors de l'abri."""
    pe, m, d = cab["perron"], cab["marches"], cab["detail"]["perron"]
    sol, ep = cab["sol"], d["epaisseurPlanche"]
    pieces = [commun.boite("PERRON", pe["x0"] + 0.1, pe["x1"] - 0.1, pe["y0"] + 0.1, 0.0, SOUS_SOL, sol - ep, col, mats["bois"])]
    y = 0.0
    while y > pe["y0"] + 1e-6:
        y_bas = max(pe["y0"], y - d["planche"])
        pieces.append(commun.boite(f"PERRON_PLANCHE_{y:.2f}", pe["x0"], pe["x1"], y_bas, y - d["jeu"], sol - ep, sol, col, mats["bois"]))
        y -= d["planche"] + d["jeu"]
    pieces.append(commun.boite("PERRON_BANDEAU", pe["x0"], pe["x1"], pe["y0"] - 0.03, pe["y0"], sol - pe["epaisseur"] - 0.12, sol - 0.005, col, mats["bois"]))
    commun.fusionner("PERRON", pieces)
    # Marche : la première est noyée dans la neige tassée ; la seconde est une planche épaisse sur son coffre.
    y0 = pe["y0"] - 0.03
    marche = [commun.boite("MARCHES", m["x0"] + 0.03, m["x1"] - 0.03, y0 - m["giron"] + 0.03, y0, SOUS_SOL, m["hauteur"] - ep, col, mats["bois"])]
    marche.append(commun.boite("MARCHE_PLANCHE", m["x0"], m["x1"], y0 - m["giron"], y0, m["hauteur"] - ep, m["hauteur"], col, mats["bois"]))
    commun.fusionner("MARCHES", marche)
    # Neige : sur le perron hors de l'abri du débord, sauf le passage piétiné ; aux deux bouts de la marche.
    abri = -cab["debordAvant"]
    gauche, droite = d["passage"]
    coussins = [
        coussin("NEIGE_PERRON_G", pe["x0"] - 0.02, gauche, pe["y0"] - 0.02, abri + 0.02, sol, d["neige"], col, mats["neige"], 1, 16),
        coussin("NEIGE_PERRON_D", droite, pe["x1"] + 0.02, pe["y0"] - 0.02, abri + 0.02, sol, d["neige"], col, mats["neige"], 2, 16),
        coussin("NEIGE_MARCHE_G", m["x0"] - 0.02, m["x0"] + 0.28, y0 - m["giron"] - 0.02, y0 + 0.01, m["hauteur"], d["neige"] * 0.7, col, mats["neige"], 3, 10),
        coussin("NEIGE_MARCHE_D", m["x1"] - 0.24, m["x1"] + 0.02, y0 - m["giron"] - 0.02, y0 + 0.01, m["hauteur"], d["neige"] * 0.7, col, mats["neige"], 4, 10),
    ]
    commun.fusionner("NEIGE_PERRON", coussins)


# ---------------------------------------------------------------- cheminée et lanterne

def cheminee(af: commun.AFrame, cab: dict, col, mats: dict) -> None:
    """Souche en pierre, couronnement, conduit et chapeau en métal noir, neige sur le couronnement et congère amont."""
    ch, d = cab["cheminee"], cab["detail"]["cheminee"]
    x0, x1, y0, y1, h = ch["x0"], ch["x1"], ch["y0"], ch["y1"], ch["sommet"]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    base = af.z_dessous_toit(x1) - 0.2
    k = d["debordCouronnement"]
    souche = [commun.boite("CHEMINEE_EXT", x0, x1, y0, y1, base, h, col, mats["pierre"])]
    souche.append(commun.boite("CHEMINEE_COURONNEMENT", x0 - k, x1 + k, y0 - k, y1 + k, h, h + d["couronnement"], col, mats["pierre"]))
    commun.fusionner("CHEMINEE_EXT", souche)
    co, ca = d["conduit"], d["chapeau"]
    haut = h + d["couronnement"]
    metal = [commun.cylindre("CHEMINEE_CONDUIT", (cx, cy), co["rayon"], haut - 0.02, haut + co["hauteur"], col, mats["metal"], 12)]
    metal.append(commun.cylindre("CHEMINEE_CHAPEAU", (cx, cy), ca["rayon"], haut + co["hauteur"] + ca["jour"], haut + co["hauteur"] + ca["jour"] + ca["epaisseur"], col, mats["metal"], 12))
    for a in range(3):  # pattes du chapeau
        th = 2 * math.pi * a / 3
        px, py = cx + co["rayon"] * 0.8 * math.cos(th), cy + co["rayon"] * 0.8 * math.sin(th)
        metal.append(commun.boite(f"CHEMINEE_PATTE_{a}", px - 0.006, px + 0.006, py - 0.006, py + 0.006, haut + co["hauteur"] - 0.01, haut + co["hauteur"] + ca["jour"], col, mats["metal"]))
    commun.fusionner("CHEMINEE_CONDUIT", metal)
    neige = [coussin("NEIGE_CHEMINEE", x0 - k - 0.01, x1 + k + 0.01, y0 - k - 0.01, y1 + k + 0.01, haut, d["neige"], col, mats["neige"], 5, 8)]
    neige.append(commun.cylindre("NEIGE_CHAPEAU", (cx, cy), ca["rayon"] * 0.95, haut + co["hauteur"] + ca["jour"] + ca["epaisseur"], haut + co["hauteur"] + ca["jour"] + ca["epaisseur"] + 0.04, col, mats["neige"], 12))
    # Congère côté amont (vers le faîtage) : la neige qui glisse s'arrête contre la souche
    ca_ = d["congereAmont"]
    xa = x0 - ca_["longueur"]
    profil = [(xa, (af.demi_ext - xa) * af.tan - 0.05), (x0 + 0.02, (af.demi_ext - x0) * af.tan - 0.05),
              (x0 + 0.02, dessus_neige(af, cab, x0) + ca_["surplus"]), (xa, dessus_neige(af, cab, xa) - 0.03)]
    neige.append(commun.prisme_y("NEIGE_CONGERE_CHEMINEE", profil, y0 - 0.06, y1 + 0.06, col, mats["neige"]))
    commun.fusionner("NEIGE_CHEMINEE", neige)


def lanterne(cab: dict, col, mats: dict) -> None:
    """Lantern_01 (Poly Haven, CC0) réduite, en métal noir, verre ambre ; potence au jambage droit de la porte."""
    la = cab["detail"]["lanterne"]
    objets = commun.importer_gltf(commun.chemin("blender", "source", "polyhaven", "Lantern_01", "Lantern_01_1k.gltf"))
    maillages = [o for o in objets if o.type == "MESH"]
    commun.nettoyer_import(maillages)
    bpy.context.view_layer.update()
    corps = next(o for o in maillages if "glass" not in o.name.lower())
    verre = next(o for o in maillages if "glass" in o.name.lower())
    for o, cible in ((corps, la["triangles"]), (verre, la["trianglesVerre"])):
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
        o.data.transform(o.matrix_basis)  # transformations appliquées : l'objet repart de l'identité
        o.matrix_basis.identity()
        commun.reduire(o, cible)
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    corps.data.materials.clear()
    corps.data.materials.append(mats["lanterne"])
    verre.data.materials.clear()
    verre.data.materials.append(mats["verre_lanterne"])
    for o in objets:
        if o not in (corps, verre):
            bpy.data.objects.remove(o, do_unlink=True)
    obj = commun.fusionner("LANTERNE", [corps, verre])
    zs = [v.co.z for v in obj.data.vertices]
    echelle = la["hauteur"] / (max(zs) - min(zs))
    ax, ay, az = la["accroche"]
    obj.data.transform(Matrix.Scale(echelle, 4))
    haut = max(v.co.z for v in obj.data.vertices)
    obj.location = (ax, ay, az - haut)  # le haut de l'anneau touche la potence
    # Potence en L : platine sur la face avant du jambage droit, bras vers l'avant (-Y), puis vers la lanterne (+X)
    jc = cab["porte"]["x"] + cab["porte"]["largeur"] / 2 + cab["sectionMenuiserie"] / 2
    potence = [commun.boite("LANTERNE_PLATINE", jc - 0.03, jc + 0.03, -0.008, 0.0, az - 0.07, az + 0.05, col, mats["metal"])]
    potence.append(commun.boite("LANTERNE_BRAS", jc - 0.01, jc + 0.01, ay - 0.01, -0.008, az, az + 0.02, col, mats["metal"]))
    potence.append(commun.boite("LANTERNE_POTENCE", jc - 0.01, ax + 0.01, ay - 0.01, ay + 0.01, az, az + 0.02, col, mats["metal"]))
    commun.fusionner("LANTERNE_POTENCE", potence)


def main() -> dict:
    c = commun.cotes()
    af = commun.AFrame(c)
    cab = c["cabane"]
    sc = bpy.data.scenes["EXTERIEUR"]
    col = commun.collection(sc, "CABANE")
    commun.vider(col)
    mats = materiaux(c)
    toit(af, cab, col, mats)
    neige_toit(af, cab, col, mats["neige"])
    stalactites(af, cab, col, mats["glace"])
    pignon_et_socle(af, cab, col, mats["bois"])
    facade(af, cab, col, mats)
    porte(af, cab, col, mats)
    perron_et_marches(cab, col, mats)
    cheminee(af, cab, col, mats)
    lanterne(cab, col, mats)
    return {"objets": sorted(o.name for o in col.objects), "triangles": commun.triangles(col.objects)}


if __name__ == "__main__":
    __result__ = main()
