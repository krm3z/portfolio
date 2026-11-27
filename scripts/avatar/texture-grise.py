"""Phase 02 · D5 et D6 : texture grise par zones, avec l'occlusion ambiante (hors Blender).

Entrées (blender/bake/, hors Git), cuites par scripts/avatar/blender/etape-d.py :
  <nom>-couleur.png (couleur de l'essai généré), <nom>-position.npy et .json (position de chaque
  texel, en flottant ; le .json porte aussi la coupe du cou et les repères du visage),
  <nom>-ao.png (occlusion ambiante).
Sorties : blender/textures/<nom>-argile-<cote>.png (couleur finale), <nom>-rugosite-512.png (avatar),
  making-of/phase-02/brut/etape-d/<nom>-zones.png (carte des zones, contrôle) et un relevé des
  valeurs par zone, mesurées avant l'AO.

Pourquoi des zones et pas une simple courbe : la texture générée contient de la lumière cuite,
et le pantalon, les chaussures, la ceinture et les cheveux sont tous sombres. On repère chaque
zone par sa couleur ET sa position, puis on la ramène à la valeur cible du brief.

Depuis la greffe de la tête (13/11/2026) : la tête est tout ce qui se trouve au-dessus de la coupe
du cou ; les iris, la moustache et la barbe sont peints d'après la position des texels, parce que
la génération les rend trop clairs.

Usage : .venv/Scripts/python scripts/avatar/texture-grise.py avatar   (ou : avatar-coat, manteau)
"""

import json
import logging
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

journal = logging.getLogger("texture-grise")

RACINE = Path(__file__).resolve().parents[2]
BAKE = RACINE / "blender" / "bake"
TEXTURES = RACINE / "blender" / "textures"
CONTROLE = RACINE / "making-of" / "phase-02" / "brut" / "etape-d"

# Valeurs cibles du brief (sRGB), section 3 du prompt de la phase 02, et bois de design/ambiance.json
CIBLES = {
    "peau": (201, 198, 192),       # #C9C6C0
    "chemise": (228, 227, 223),    # #E4E3DF
    "pantalon": (46, 47, 50),      # #2E2F32
    "cheveux": (43, 44, 47),       # #2B2C2F (cheveux, sourcils, barbe)
    "chaussures": (30, 31, 33),    # #1E1F21 (chaussures et ceinture)
    "ceinture": (30, 31, 33),
    "iris": (26, 27, 29),          # #1A1B1D
    "manteau": (58, 59, 62),       # #3A3B3E
    "doublure": (42, 43, 46),      # doublure du manteau : un cran sous le manteau (pas de cible dans le brief)
    "bois": (87, 83, 78),          # #57534E, bois désaturé de design/ambiance.json (cintre)
    "crochet": (169, 171, 174),    # #A9ABAE, gris clair du métal du brief (crochet du cintre)
    "boucle": (169, 171, 174),     # #A9ABAE : boucle de la ceinture, même métal que les lunettes
}
# Kerem (12/11 puis 15/11/2026) : peau foncée par crans de 8 niveaux sous #C9C6C0 pour qu'elle se détache de la
# chemise (#E4E3DF) au rendu ; les deux blancs se confondaient sous la lumière du studio.
CRAN_PEAU = 16  # deux crans (Kerem, 15/11/2026) : à un cran, le visage se fondait encore dans le col
CIBLES["peau"] = tuple(v - CRAN_PEAU for v in CIBLES["peau"])
DETAIL = {"peau": 0.15, "chemise": 0.30, "pantalon": 0.30, "chaussures": 0.15, "ceinture": 0.10,
          "manteau": 0.30, "doublure": 0.20, "bois": 0.20, "crochet": 0.10, "boucle": 0.10}
RUGOSITE = {"chemise": 0.45, "boucle": 0.40}  # le reste : 0,6 (argile mate)
RUGOSITE_CHEVEUX = 0.85  # cheveux et sourcils mats : à 0,6, leurs reflets les faisaient paraître châtains
COULEURS_CONTROLE = {"peau": (230, 170, 140), "chemise": (240, 240, 240), "pantalon": (40, 60, 120),
                     "cheveux": (120, 70, 30), "chaussures": (200, 40, 40), "ceinture": (240, 200, 40),
                     "tete": (250, 130, 200), "manteau": (90, 90, 90), "doublure": (40, 40, 40),
                     "bois": (160, 110, 60), "crochet": (60, 200, 220), "boucle": (200, 200, 255)}

# Visage peint (Kerem, 13/11/2026) : gris plus foncé, flou doux, style argile
RAYON_IRIS = 0.0064      # m : l'iris touche les deux paupières (ouverture de 12 mm), sans blanc dessus ni dessous
IRIS_PLUS_HAUT = 0.0003  # m : la paupière du haut couvre à peine le sommet de l'iris
BLANC_OEIL = 20          # niveaux au-dessus de la peau : le blanc de l'œil reste clair quand la peau fonce
CILS = 0.0012            # m : épaisseur du trait de cils, sous la paupière du haut
# Moustache et barbe (Kerem, 15/11/2026) : fines, claires, clairsemées, bords doux, aspect de poils
# légers. À 0,64 et 0,43, la moustache faisait une bande peinte et la barbe un masque gris.
FORCE_MOUSTACHE = 0.58   # part du gris des poils au plus fort (0,45 : presque invisible, Kerem le 26/11/2026)
EPAISSEUR_MOUSTACHE = 0.0045  # m au milieu, plus fine vers les pointes
FORCE_BARBE = 0.20       # ombre légère sur les joues, la mâchoire et le menton
POILS_TRAVERS, POILS_LONG = 0.0006, 0.0025  # m : grain de la moustache (en travers, le long des poils)
GRAIN_BARBE = 0.0007     # m : grain de la barbe
# Lèvres (Kerem, 15/11/2026) : un peu plus foncées que la peau
LEVRE_HAUT, LEVRE_BAS = 16, 12  # niveaux sous la peau (la lèvre du haut est dans l'ombre du nez)
COINS_BAS = 0.0010       # m : les coins de la bouche descendent (comme dans blender/formes.py)
# Coupe (Kerem, 15/11/2026) : côtés courts mais foncés, dégradé plus bas, rien sur les oreilles
COURT = 52               # luminance des cheveux courts (côtés, nuque) ; la masse des cheveux est à 44
# Le filtre se règle en mètres sur le modèle, pas en pixels : la finesse de la texture change
# d'une zone à l'autre (0,5 mm par texel sur les yeux et le visage, 1,1 sur le crâne).
VOISINAGE_CONTRASTE = 0.017  # m : rayon du voisinage pour le contraste local (barbe)
SEUIL_LAINE = 47         # luminance : au-dessus, laine du manteau ; au-dessous, pantalon (avatar en manteau)


def charger(nom: str) -> dict:
    couleur = np.asarray(Image.open(BAKE / f"{nom}-couleur.png").convert("RGB")).astype(np.float32)
    flottant = BAKE / f"{nom}-position.npy"
    if flottant.exists():  # positions exactes ; le PNG en 8 bits ne donne la hauteur qu'à 7 mm près
        pos = np.load(flottant).astype(np.float32)
    else:
        pos = np.asarray(Image.open(BAKE / f"{nom}-position.png").convert("RGB")).astype(np.float32) / 255
    ao = np.asarray(Image.open(BAKE / f"{nom}-ao.png").convert("L")).astype(np.float32) / 255
    bornes = json.loads((BAKE / f"{nom}-position.json").read_text(encoding="utf-8"))
    mini, maxi = np.array(bornes["mini_m"]), np.array(bornes["maxi_m"])
    utile = pos.max(axis=2) > 0  # texels couverts par une île d'UV (et leur marge de cuisson)
    # Texels sans couleur (le rayon de cuisson n'a rien touché) : ils prennent la couleur du voisin le
    # plus proche, sinon ils restent noirs et font des triangles sombres (col de l'avatar en manteau).
    manque = utile & (couleur.sum(axis=2) == 0)
    if manque.any():
        _, (iy, ix) = ndimage.distance_transform_edt(~(utile & ~manque), return_indices=True)
        couleur[manque] = couleur[iy[manque], ix[manque]]
    return {"couleur": couleur, "xyz": mini + pos * (maxi - mini), "ao": ao, "utile": utile,
            "toit": bornes.get("toit"), "reperes": bornes.get("reperes"), "visage": bornes.get("visage")}


def luma(c: np.ndarray) -> np.ndarray:
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def est_peau(c: np.ndarray) -> np.ndarray:
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    return (r > g) & (g > b) & (r - b > 22) & (luma(c) > 70)


def lisse(a: float, b: float, v: np.ndarray) -> np.ndarray:
    """Passage doux de 0 (v ≤ a) à 1 (v ≥ b)."""
    t = np.clip((v - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def taille_texel(xyz: np.ndarray, masque: np.ndarray) -> float:
    """Taille médiane d'un texel sur le modèle (m), dans le masque : distance entre deux texels voisins."""
    pas = np.linalg.norm(xyz[:, 1:] - xyz[:, :-1], axis=2)
    voisins = masque[:, 1:] & masque[:, :-1] & (pas < 0.01)  # au-delà de 1 cm : deux îles différentes
    return float(np.median(pas[voisins])) if voisins.any() else 0.0017


def voisins(requete: np.ndarray, source: np.ndarray, rayon: float) -> np.ndarray:
    """Nombre de points `source` à moins de `rayon` (m, en 3D) de chaque point `requete`."""
    if len(source) == 0 or len(requete) == 0:
        return np.zeros(len(requete), dtype=np.int64)
    return cKDTree(source).query_ball_point(requete, rayon, return_length=True)


def dans_le_visage(d: dict) -> np.ndarray:
    """Distance (m) de chaque texel au bord de l'île d'UV du visage ; négative en dehors.

    L'île du visage est dépliée d'un seul tenant : devant les tempes, du dessous du menton au haut
    du front (bornes écrites par la cuisson). Un filtre calculé dans la texture n'a de sens que là :
    ailleurs, deux texels voisins viennent souvent de deux endroits différents de la tête. Le
    contraste local, appliqué à toute la tête, faisait des marches le long des coutures (le bord de
    cheveux en escalier derrière l'oreille).
    """
    y_avant, z_bas, z_haut = d["visage"]
    y, z = d["xyz"][..., 1], d["xyz"][..., 2]
    return np.minimum(np.minimum(y_avant - y, z - z_bas), z_haut - z)


def zones_avatar(d: dict) -> np.ndarray:
    """Une étiquette par texel : peau, chemise, pantalon, chaussures, ceinture ou tête."""
    c, xyz, utile = d["couleur"], d["xyz"], d["utile"]
    L = luma(c)
    x, y, z = xyz[..., 0], xyz[..., 1], xyz[..., 2]
    ecart = c.max(axis=2) - c.min(axis=2)
    peau = est_peau(c)
    clair = (L > 150) & (ecart < 32)
    sombre = L < 95
    zones = np.full(L.shape, "", dtype=object)
    # Bas de la chemise : fin du blanc au niveau du torse ; la ceinture est la bande sombre juste dessous.
    torse = utile & clair & (np.abs(x) < 0.2) & (z > 0.6) & (z < 1.3)
    bas_chemise = float(np.percentile(z[torse], 1))
    zones[utile & clair] = "chemise"
    zones[utile & peau] = "peau"
    zones[utile & sombre & (z < bas_chemise)] = "pantalon"
    zones[utile & sombre & (z >= bas_chemise - 0.045) & (z <= bas_chemise + 0.01) & (np.abs(x) < 0.25)] = "ceinture"
    zones[utile & sombre & (z < 0.075)] = "chaussures"
    if d.get("toit"):
        # Tête greffée : tout ce qui est au-dessus de la coupe du cou. La coupe passe 4 mm au-dessus
        # du col : aucun texel de chemise n'est pris, même si la peau de la tête est très claire.
        ys, zs = zip(*d["toit"])
        tete = utile & (z > np.interp(y, ys, zs) - 0.002)
    else:
        # Avant la greffe : au-dessus du cou, et dessous du menton côté visage, sauf le col blanc.
        tete = utile & ((z > 1.485) | ((z > 1.44) & (y < -0.035))) & ~(clair & (z < 1.52))
    zones[tete] = "tete"
    # Texels douteux : sans étiquette (ombres de la chemise, creux entre les doigts) ou sombres au-dessus
    # de la ceinture (plis du col, rayons de cuisson perdus). Ils prennent l'étiquette la plus fréquente
    # autour d'eux, à 1,5 cm en 3D. Avant, un texel sombre devenait du pantalon : taches dans le col.
    douteux = utile & ~tete & ((zones == "") | ((zones == "pantalon") & (z > bas_chemise + 0.01)))
    surs = {zone: xyz[(zones == zone) & ~douteux] for zone in ("chemise", "peau", "pantalon")}
    comptes = np.stack([voisins(xyz[douteux], points, 0.015) for points in surs.values()])
    choix = np.array(list(surs), dtype=object)[comptes.argmax(axis=0)]
    isoles = comptes.sum(axis=0) == 0  # aucun voisin sûr : la règle d'avant
    choix[isoles] = np.where(sombre[douteux][isoles], "pantalon", "peau")
    zones[douteux] = choix
    return boucle_de_ceinture(zones, xyz, utile)


def boucle_de_ceinture(zones: np.ndarray, xyz: np.ndarray, utile: np.ndarray) -> np.ndarray:
    """Boucle de la ceinture : texels « peau » au milieu de la ceinture, devant. Ils deviennent du métal.

    Gris clair dans la texture générée, la boucle passait pour de la peau (beige au rendu).
    """
    ceinture = zones == "ceinture"
    if not ceinture.any():
        return zones
    x, y, z = xyz[..., 0], xyz[..., 1], xyz[..., 2]
    z_ceinture = float(np.median(z[ceinture]))
    zones[utile & (zones == "peau") & (np.abs(x) < 0.07) & (y < 0) & (np.abs(z - z_ceinture) < 0.03)] = "boucle"
    return zones


def contraste_local(L: np.ndarray, masque: np.ndarray, sigma: float = 10.0, gain: float = 2.5) -> np.ndarray:
    """Renforce ce qui est plus sombre que son voisinage, à l'intérieur du masque.

    Dans la texture générée, la barbe est presque absente, alors qu'elle est marquée sur les photos
    et les vues stylisées. On multiplie l'écart à la moyenne locale (flou de 10 px, calculé dans
    les îles seulement) avant la courbe. Seul le côté sombre est renforcé : renforcer aussi le
    côté clair dessinait un liseré blanc sous les sourcils et autour de la bouche.
    """
    poids = ndimage.gaussian_filter(masque.astype(np.float32), sigma)
    moyenne = ndimage.gaussian_filter(L * masque, sigma) / np.maximum(poids, 1e-4)
    ecart = L - moyenne
    return np.where(masque, moyenne + np.where(ecart < 0, gain, 1.0) * ecart, L)


def niveaux_tete(d: dict, tete: np.ndarray) -> tuple[float, float]:
    """Luminance de la peau et des cheveux dans la texture générée (elles changent d'un essai à l'autre)."""
    L, xyz, rep = luma(d["couleur"]), d["xyz"], d.get("reperes")
    if not rep:
        l_peau = float(np.median(L[tete & est_peau(d["couleur"])]))
        return l_peau, 0.2 * l_peau
    x, y, z = xyz[..., 0], xyz[..., 1], xyz[..., 2]
    z_yeux = (rep["oeil"]["gauche"][2] + rep["oeil"]["droite"][2]) / 2
    joues = tete & (np.abs(x) < 0.05) & (z > rep["bouche_z"]) & (z < z_yeux - 0.008) & (y < rep["bout_nez"][1] + 0.05)
    crane = tete & (z > z_yeux + 0.085)
    return float(np.median(L[joues])), float(np.median(L[crane]))


def courbe_tete(L: np.ndarray, l_peau: float, l_poils: float) -> np.ndarray:
    """Tête : une seule courbe continue, de l'iris aux poils puis à la peau.

    Elle se lit en proportion de la peau du visage (q = L / L_peau) et s'accroche à la luminance
    mesurée des cheveux : cheveux et sourcils retombent sur #2B2C2F, la peau sur sa cible, et le
    dégradé des tempes reste continu entre les deux.
    """
    q = L / max(l_peau, 1.0)
    qp = l_poils / max(l_peau, 1.0)
    iris, poils, cible_peau = (luma(np.array(CIBLES[k], dtype=np.float32)) for k in ("iris", "cheveux", "peau"))
    qs = [0.0, 0.5 * qp, qp, (qp + 1) / 2, 1.00, 1.30, 3.0]
    # Au-dessus de la peau, reflets peints dans la texture générée (arcade, nez) : à peine gardés,
    # sinon ils dessinent un arc blanc au-dessus des sourcils.
    valeurs = [iris, iris + 5, poils, 115.0, cible_peau, cible_peau + 7, cible_peau + 10]
    return np.interp(q, qs, valeurs)


def plus_grand_morceau(masque: np.ndarray) -> np.ndarray:
    """Le plus grand morceau d'un seul tenant du masque, trous bouchés (reflets pris pour de la peau)."""
    etiquettes, nombre = ndimage.label(masque)
    if nombre == 0:
        return masque
    tailles = ndimage.sum(masque, etiquettes, range(1, nombre + 1))
    return ndimage.binary_fill_holes(etiquettes == 1 + int(np.argmax(tailles)))


def bord(x: np.ndarray, z: np.ndarray, masque: np.ndarray, centile: float, pas: float = 0.0005) -> np.ndarray:
    """Pour chaque texel, hauteur du bord du masque à sa verticale (tranches de 0,5 mm en x).

    centile 98 : bord du haut ; centile 2 : bord du bas.
    """
    xs, zs = x[masque], z[masque]
    limites = np.arange(xs.min(), xs.max() + pas, pas)
    rang = np.clip(np.digitize(xs, limites) - 1, 0, len(limites) - 1)
    tranches = np.unique(rang)
    hauteurs = np.array([np.percentile(zs[rang == k], centile) for k in tranches])
    hauteurs = ndimage.gaussian_filter1d(hauteurs, 2.0, mode="nearest")  # bord lissé sur 1 mm
    return np.interp(x, limites[tranches] + pas / 2, hauteurs)


def peindre_visage(v: np.ndarray, d: dict, tete: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Iris recentrés et foncés, moustache et barbe de quelques jours, d'après la position des texels.

    Renvoie aussi le masque des deux yeux (entre les paupières) : l'AO y est allégée ensuite.
    """
    rep = d["reperes"]
    yeux = np.zeros(tete.shape, dtype=bool)
    x, y, z = d["xyz"][..., 0], d["xyz"][..., 1], d["xyz"][..., 2]
    peau = est_peau(d["couleur"])
    iris_v, poils_v, peau_v = (luma(np.array(CIBLES[k], dtype=np.float32)) for k in ("iris", "cheveux", "peau"))
    devant = tete & (y < rep["bout_nez"][1] + 0.075)
    # 1) Yeux : tout ce qui se trouve entre les deux paupières est repeint. Dans la texture générée,
    #    les iris regardent de côté, pas du même angle, et une bande sombre (ombre et cils) couvre le
    #    tiers haut de l'œil : c'est elle qui donnait l'air endormi. On pose le blanc partout, l'iris
    #    à la même place des deux côtés, puis un trait de cils fin sous la paupière du haut.
    for cote, signe in (("gauche", 1.0), ("droite", -1.0)):
        cx, _, cz, largeur, hauteur = rep["oeil"][cote]
        entre_paupieres = (devant & ~peau & (np.abs(x - cx) < 0.56 * largeur)
                           & (z > cz - 0.62 * hauteur) & (z < cz + 0.5 * hauteur + 0.004))
        morceau = plus_grand_morceau(entre_paupieres)
        if not morceau.any():
            continue
        # L'ouverture : tout ce qui se trouve entre le bord du haut et le bord du bas de ce morceau,
        # même les reflets et l'ombre rougeâtre que le test de couleur prend pour de la peau.
        haut = bord(x, z, morceau, 98)
        ouverture = (devant & (x >= x[morceau].min()) & (x <= x[morceau].max())
                     & (z <= haut) & (z >= bord(x, z, morceau, 2)))
        yeux |= ouverture
        v = np.where(ouverture, peau_v + BLANC_OEIL, v)
        ix, iz = rep["iris_peint"][cote] if "iris_peint" in rep else (cx, cz)  # positions symétriques
        a = (1 - lisse(RAYON_IRIS - 0.0005, RAYON_IRIS + 0.0005, np.hypot(x - ix, z - iz - IRIS_PLUS_HAUT))) * ouverture
        v = v * (1 - a) + iris_v * a
        # Trait de cils : plus épais vers l'extérieur de l'œil, comme un vrai bord de paupière
        vers_exterieur = np.clip(signe * (x - cx) / largeur + 0.5, 0.0, 1.0)
        epaisseur = CILS * (0.75 + 0.5 * vers_exterieur)
        a = (1 - lisse(epaisseur - 0.0004, epaisseur + 0.0004, haut - z)) * ouverture
        v = v * (1 - a) + poils_v * a
    # 2) Lèvres un peu plus foncées que la peau, puis 3) moustache et barbe légères. L'AO est allégée
    #    sur les yeux et sous le nez (le creux au-dessus de la lèvre faisait un Y sombre).
    v = peindre_levres(v, d, tete)
    v, sous_nez = peindre_poils(v, d, tete)
    return v, yeux | sous_nez


def forme_bouche(rep: dict, x: np.ndarray) -> tuple:
    """Hauteur (z) de la ligne entre les lèvres, du bord de la lèvre du haut et du bord de celle du bas.

    La lèvre du haut a son point le plus avancé sur son bord : de là, l'arc (deux bosses à 5,5 mm
    du milieu, un petit creux au milieu) redescend vers les coins. La lèvre du bas fait un U ; sa
    hauteur au milieu vaut deux fois l'écart entre la ligne et son point le plus avancé.
    """
    ax = np.abs(x)
    z_m, z_h, z_b = rep["bouche"][0], rep["levre_haut"][0], rep["levre_bas"][0]
    r = np.clip(ax / (rep.get("demi_bouche") or 0.031), 0.0, 1.0)
    ligne = z_m - COINS_BAS * r ** 2
    arc = 0.0009 * np.exp(-0.5 * ((ax - 0.0055) / 0.0018) ** 2) - 0.0006 * np.exp(-0.5 * (ax / 0.0016) ** 2)
    h_haut = max(z_h - z_m, 0.004)
    haut = ligne + 0.001 + (h_haut - 0.001) * (1 - r ** 2) ** 0.6 + arc * (1 - r ** 2)
    h_bas = max(2 * (z_m - z_b), 0.006)
    bas = ligne - 0.0008 - (h_bas - 0.0008) * (1 - r ** 2) ** 0.5
    return ligne, haut, bas


def peindre_levres(v: np.ndarray, d: dict, tete: np.ndarray) -> np.ndarray:
    """Lèvres un peu plus foncées que la peau, bords doux, et un trait fin entre les deux (bouche fermée)."""
    rep = d["reperes"]
    x, y, z = d["xyz"][..., 0], d["xyz"][..., 1], d["xyz"][..., 2]
    peau_v = luma(np.array(CIBLES["peau"], dtype=np.float32))
    ligne, haut, bas = forme_bouche(rep, x)
    demi = rep.get("demi_bouche") or 0.031
    pres = tete & (y < rep["bouche"][1] + 0.02)
    cote = (1 - lisse(demi - 0.002, demi + 0.001, np.abs(x))) * pres
    levre_haut = lisse(ligne - 0.0003, ligne + 0.0003, z) * (1 - lisse(haut - 0.0006, haut + 0.0006, z)) * cote
    levre_bas = lisse(bas - 0.0006, bas + 0.0006, z) * (1 - lisse(ligne - 0.0003, ligne + 0.0003, z)) * cote
    v = v * (1 - levre_haut) + (peau_v - LEVRE_HAUT) * levre_haut
    v = v * (1 - levre_bas) + (peau_v - LEVRE_BAS) * levre_bas
    return v - 30 * np.exp(-0.5 * ((z - ligne) / 0.0005) ** 2) * cote


def grain(x: np.ndarray, z: np.ndarray, travers: float, long: float, angle: float, graine: int) -> np.ndarray:
    """Grain de poils, de 0 à 1 : des traits courts au hasard, inclinés de `angle` (rad) depuis la
    verticale vers l'extérieur du visage. Calculé d'après la position des texels sur le modèle :
    le grain a la même taille partout, quelle que soit la finesse de la texture. Les deux côtés du
    visage ont chacun leur tirage (pas d'effet miroir)."""
    sortie = np.zeros(x.shape, dtype=np.float32)
    for k, cote in enumerate((x >= 0, x < 0)):
        if not cote.any():
            continue
        ax, zz = np.abs(x[cote]), z[cote]
        u = ax * np.cos(angle) + zz * np.sin(angle)   # en travers des poils
        w = ax * np.sin(angle) - zz * np.cos(angle)   # le long des poils
        iu, iw = (u - u.min()) / travers, (w - w.min()) / long
        tirage = np.random.default_rng(graine + k).random((int(iu.max()) + 2, int(iw.max()) + 2)).astype(np.float32)
        sortie[cote] = ndimage.map_coordinates(tirage, [iu, iw], order=1)
    return sortie


def peindre_poils(v: np.ndarray, d: dict, tete: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Moustache fine et clairsemée, barbe de quelques jours en ombre légère, d'après la position des texels.

    Renvoie aussi le masque du dessous du nez, où l'AO sera allégée.
    """
    rep = d["reperes"]
    x, y, z = d["xyz"][..., 0], d["xyz"][..., 1], d["xyz"][..., 2]
    ax = np.abs(x)
    poils_v = luma(np.array(CIBLES["cheveux"], dtype=np.float32))
    ligne, haut, bas = forme_bouche(rep, x)
    demi = rep.get("demi_bouche") or 0.031
    devant = tete & (y < rep["bout_nez"][1] + 0.075)
    zone = devant & (z > rep["dessous_menton"][0] - 0.03) & (z < rep["base_nez"][0] + 0.005)
    # Sous le nez, la texture générée garde l'ombre de son propre éclairage : la peau y reprend sa
    # valeur avant la moustache (les narines, plus haut, restent sombres).
    peau_v = luma(np.array(CIBLES["peau"], dtype=np.float32))
    z_nez = rep["base_nez"][0]
    philtrum = (1 - lisse(0.012, 0.018, ax)) * lisse(haut - 0.001, haut + 0.001, z) * (1 - lisse(z_nez - 0.002, z_nez, z))
    columelle = (1 - lisse(0.003, 0.0045, ax)) * lisse(z_nez - 0.004, z_nez - 0.002, z) * (1 - lisse(z_nez + 0.003, z_nez + 0.005, z))
    sous_nez = np.maximum(philtrum, columelle) * devant  # entre les narines, la peau aussi ; les narines restent sombres
    v = v + sous_nez * (np.maximum(v, peau_v - 22) - v)
    # Moustache : posée juste au-dessus de la lèvre, plus fine vers les pointes, qui descendent un peu
    # au-delà des coins de la bouche ; un peu moins dense au milieu (sous le nez)
    large = demi + 0.004
    r = np.clip(ax / large, 0.0, 1.0)
    coin = rep["bouche"][0] - COINS_BAS
    bas_m = np.where(ax <= demi, haut + 0.0005, coin + 0.0015 - 0.002 * (ax - demi) / (large - demi))
    plafond = np.minimum(bas_m + EPAISSEUR_MOUSTACHE * (1 - 0.55 * r ** 2), rep["base_nez"][0] - 0.0015)
    bande = (lisse(bas_m - 0.0004, bas_m + 0.0008, z) * (1 - lisse(plafond - 0.0012, plafond + 0.0003, z))
             * (1 - lisse(large - 0.002, large + 0.001, ax)) * (1 - 0.6 * np.exp(-0.5 * (x / 0.0025) ** 2)))
    moustache = np.zeros(v.shape, dtype=np.float32)
    moustache[zone] = FORCE_MOUSTACHE * bande[zone] * (0.4 + 0.6 * grain(x[zone], z[zone], POILS_TRAVERS, POILS_LONG, 0.35, 7))
    # Barbe : sous une ligne qui monte de la bouche vers l'oreille, jusqu'au bord de la mâchoire ;
    # légère sur les joues, un peu plus marquée sur la mâchoire et le menton, jamais sur les lèvres
    ligne_barbe = rep["bouche_z"] - 0.003 + 0.33 * np.maximum(0.0, ax - (demi - 0.004))
    sous_ligne = 0.4 * lisse(-0.004, 0.006, ligne_barbe - z) + 0.6 * lisse(0.004, 0.030, ligne_barbe - z)
    machoire = rep["dessous_menton"][0] + 0.030 * (ax / 0.075) ** 2  # le bord de la mâchoire remonte vers l'oreille
    sur_machoire = lisse(machoire - 0.014, machoire - 0.002, z)      # la barbe s'efface dessous, sur le cou
    avant_oreille = 1 - lisse(rep["oreille_y_avant"] - 0.024, rep["oreille_y_avant"] - 0.010, y)
    hors_levres = 1 - (1 - lisse(demi + 0.001, demi + 0.004, ax)) * lisse(bas - 0.002, bas, z) * (1 - lisse(haut, haut + 0.002, z))
    region = sous_ligne * sur_machoire * avant_oreille * hors_levres * tete
    barbe = np.zeros(v.shape, dtype=np.float32)
    garde = region > 0.001
    barbe[garde] = FORCE_BARBE * region[garde] * (0.4 + 0.6 * grain(x[garde], z[garde], GRAIN_BARBE, GRAIN_BARBE, 0.0, 11))
    # Jamais sur les poils déjà sombres. Bords doux par construction (fondus de 1 à 3 cm) : pas de
    # flou dans la texture, qui déborderait sur les îles voisines.
    a = np.maximum(barbe, moustache) * lisse(95.0, 125.0, v)
    return v * (1 - a) + poils_v * a, sous_nez > 0.3


def peindre_degrade(v: np.ndarray, d: dict, tete: np.ndarray) -> np.ndarray:
    """Côtés et nuque : cheveux courts mais foncés, dégradé plus bas, peau seulement autour de l'oreille.

    Dans la texture générée, le dégradé commence au haut des oreilles : la peau se voit sur les
    tempes et derrière l'oreille. Ici, les cheveux courts (gris COURT) descendent devant l'oreille
    jusqu'à sa moitié (favori), et derrière elle jusqu'à 1,6 cm sous son bas, avec un fondu vers la
    nuque. Le bord avant des cheveux remonte en avançant (tempe). L'oreille et un contour de 3 mm
    restent en peau. Ce qui est déjà plus foncé (la masse des cheveux) ne change pas.
    """
    rep = d["reperes"]
    x, y, z = d["xyz"][..., 0], d["xyz"][..., 1], d["xyz"][..., 2]
    y_av = rep["oreille_y_avant"]
    y_o0, y_o1 = rep.get("oreille_y") or (y_av, y_av + 0.03)
    z_ob, z_oh = rep["oreille_z"]
    z_om = (z_ob + z_oh) / 2
    bord_avant = np.interp(z, [z_om - 0.006, z_oh + 0.006, z_oh + 0.05], [y_av - 0.012, y_av - 0.030, y_av - 0.055])
    bas = np.interp(y, [y_av - 0.012, y_av + 0.004, y_o1 + 0.012, y_o1 + 0.030], [z_om - 0.004, z_om - 0.004, z_ob + 0.002, z_ob - 0.008])
    fondu = np.interp(y, [y_av, y_o1 + 0.030], [0.008, 0.034])
    cheveux = lisse(bord_avant - 0.004, bord_avant + 0.006, y) * lisse(bas - fondu, bas, z)
    ovale = np.hypot((y - (y_o0 + y_o1) / 2) / ((y_o1 - y_o0) / 2 + 0.003), (z - z_om) / ((z_oh - z_ob) / 2 + 0.003))
    oreille = (1 - lisse(1.0, 1.15, ovale)) * lisse(0.045, 0.06, np.abs(x))
    w = cheveux * (1 - oreille) * tete
    # Grain de cheveux courts : sans lui, les côtés faisaient un aplat gris, comme un casque
    garde = w > 0.001
    w[garde] *= 0.7 + 0.3 * grain(x[garde], z[garde], GRAIN_BARBE, GRAIN_BARBE, 0.0, 23)
    return np.minimum(v, v * (1 - w) + COURT * w)


def sans_eclats(v: np.ndarray, d: dict, tete: np.ndarray, voisins_3d: int = 24) -> np.ndarray:
    """Cheveux : un texel clair isolé dans les cheveux sombres prend la valeur médiane de ses voisins.

    Au bord des îles d'UV, la cuisson attrape parfois la peau : sur l'avatar en manteau (texture de
    512 px), cela faisait des éclats clairs dans les cheveux. Les voisins sont pris en 3D (les
    24 texels les plus proches sur le modèle), pas dans l'image. La lisière des cheveux, où peau et
    cheveux se mêlent, ne bouge pas : il faut une majorité de voisins sombres.
    """
    rep = d["reperes"]
    xyz, z = d["xyz"], d["xyz"][..., 2]
    cheveux = tete & (z > rep["oreille_z"][0])
    points = xyz[cheveux]
    valeurs = v[cheveux]
    _, proches = cKDTree(points).query(points, k=voisins_3d)
    mediane = np.median(valeurs[proches], axis=1)
    eclat = (mediane < 70) & (valeurs > mediane + 30)
    sortie = v.copy()
    sortie[cheveux] = np.where(eclat, mediane, valeurs)
    return sortie


def gris(d: dict, zones: np.ndarray) -> tuple[np.ndarray, dict, np.ndarray, np.ndarray]:
    """Couleur cible par zone + un peu du détail d'origine (plis).

    Renvoie aussi le relevé par zone, le masque des yeux et la part de poils de chaque texel (de 0 à
    1 : cheveux, sourcils, barbe), qui sert à la rugosité.
    """
    L = luma(d["couleur"])
    sortie = np.zeros(d["couleur"].shape, dtype=np.float32)
    releve = {}
    yeux = np.zeros(L.shape, dtype=bool)
    poils = np.zeros(L.shape, dtype=np.float32)
    for zone in set(zones[zones != ""].tolist()):
        m = zones == zone
        if zone == "tete":
            l_peau, l_poils = niveaux_tete(d, m)
            if d.get("visage"):
                # Contraste local (détails du visage) : sur l'île du visage seulement, avec un fondu
                # de 8 mm à son bord, et jamais plus sombre que les cheveux : pas de marche aux tempes.
                # Pas sous le nez : la moustache et la barbe y sont peintes, et le renfort changeait
                # l'ombre du nez de la texture générée en tache noire.
                dedans = dans_le_visage(d)
                visage = m & (dedans > 0.003)
                voisinage = VOISINAGE_CONTRASTE / taille_texel(d["xyz"], visage)  # en texels
                renforce = np.maximum(contraste_local(L, visage, sigma=voisinage), np.minimum(L, l_poils))
                z_nez = d["reperes"]["base_nez"][0]
                force = lisse(0.003, 0.011, dedans) * visage * lisse(z_nez - 0.004, z_nez + 0.004, d["xyz"][..., 2])
                v = courbe_tete(L + force * (renforce - L), l_peau, l_poils)
            else:
                v = courbe_tete(contraste_local(L, m), l_peau, l_poils)
            if d.get("reperes"):
                v, yeux = peindre_visage(v, d, m)
                v = peindre_degrade(v, d, m)
                v = sans_eclats(v, d, m)
            # Teinte : gris froid des cheveux (#2B2C2F) sur les poils, gris légèrement chaud de la peau
            # ailleurs. Avec la teinte de la peau partout, les cheveux viraient au châtain.
            peau, cheveux = (np.array(CIBLES[k], dtype=np.float32) for k in ("peau", "cheveux"))
            poils_v = luma(cheveux)
            part = (1 - lisse(poils_v + 6, poils_v + 60, v)) * ~yeux
            teinte = (1 - part[m])[:, None] * (peau - luma(peau)) + part[m][:, None] * (cheveux - poils_v)
            sortie[m] = v[m][:, None] + teinte
            poils[m] = part[m]
            releve["tete"] = {"luminance_peau_source": round(l_peau, 1), "luminance_poils_source": round(l_poils, 1),
                              "texels": int(m.sum()), "texel_mm": round(1000 * taille_texel(d["xyz"], m), 2)}
            continue
        cible = np.array(CIBLES[zone], dtype=np.float32)
        delta = DETAIL[zone] * (L[m] - np.median(L[m]))
        sortie[m] = cible[None, :] + delta[:, None]
        releve[zone] = {"cible": round(float(luma(cible)), 1), "mesure": round(float(luma(sortie[m]).mean()), 1),
                        "texels": int(m.sum())}
    return np.clip(sortie, 0, 255), releve, yeux, poils


def adoucir_et_border(img: np.ndarray, utile: np.ndarray, sigma: float = 1.0) -> np.ndarray:
    """Flou de 1 px à l'intérieur des îles, puis bords prolongés (chaque texel vide prend la couleur
    de l'île la plus proche) : pas de liseré noir aux coutures, même avec les mipmaps."""
    poids = ndimage.gaussian_filter(utile.astype(np.float32), sigma)
    flou = np.stack([ndimage.gaussian_filter(img[..., k] * utile, sigma) for k in range(3)], axis=-1)
    flou = np.where(utile[..., None], flou / np.maximum(poids, 1e-4)[..., None], 0)
    _, (iy, ix) = ndimage.distance_transform_edt(~utile, return_indices=True)
    return flou[iy, ix]


FORCE_AO = 0.75       # AO adoucie, pour ne jamais boucher les creux
FORCE_AO_YEUX = 0.25  # entre les paupières (l'ombre de la paupière refaisait un regard endormi) et sous le nez


def sans_griffures(ao: np.ndarray, tete: np.ndarray) -> np.ndarray:
    """AO de la tête sans ses traits noirs isolés.

    La décimation laisse quelques triangles repliés, cuits en traits noirs d'un texel de large (une
    griffure sous l'œil). Sur la tête, un texel bien plus sombre que son voisinage reprend la médiane.
    Le corps n'est pas touché : entre les doigts, un trait sombre d'un texel est une vraie ombre.
    """
    voisinage = ndimage.median_filter(ao, size=7)
    return np.where(tete & (ao < voisinage - 0.12), voisinage, ao)


def avec_ao(img_srgb: np.ndarray, ao: np.ndarray, yeux: np.ndarray) -> np.ndarray:
    """AO multipliée en espace linéaire, adoucie partout et presque effacée sur les yeux."""
    sur_les_yeux = ndimage.gaussian_filter(yeux.astype(np.float32), 1.5)
    force = FORCE_AO + (FORCE_AO_YEUX - FORCE_AO) * sur_les_yeux
    lin = (img_srgb / 255) ** 2.2
    lin *= (1 - force * (1 - ao))[..., None]
    return np.clip(255 * lin ** (1 / 2.2), 0, 255)


def carte_controle(zones: np.ndarray, chemin: Path) -> None:
    img = np.zeros(zones.shape + (3,), dtype=np.uint8)
    for zone, couleur in COULEURS_CONTROLE.items():
        img[zones == zone] = couleur
    chemin.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(img).save(chemin)


def rugosite(zones: np.ndarray, poils: np.ndarray, utile: np.ndarray, cote: int, chemin: Path) -> None:
    """Rugosité : argile mate (0,6), chemise un peu plus lisse, cheveux et sourcils plus mats."""
    r = np.full(zones.shape, 0.6, dtype=np.float32)
    for zone, valeur in RUGOSITE.items():
        r[zones == zone] = valeur
    r += (RUGOSITE_CHEVEUX - r) * poils
    r = adoucir_et_border(np.repeat(r[..., None] * 255, 3, axis=-1), utile)[..., 0]
    Image.fromarray(r.astype(np.uint8), "L").resize((cote, cote), Image.LANCZOS).save(chemin)


def main(nom: str) -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    d = charger(nom)
    choix = {"avatar": zones_avatar, "avatar-coat": zones_exterieur, "manteau": zones_manteau}
    zones = choix[nom](d)
    carte_controle(zones, CONTROLE / f"{nom}-zones.png")
    base, releve, yeux, poils = gris(d, zones)
    base = adoucir_et_border(base, d["utile"])
    final = avec_ao(base, sans_griffures(d["ao"], zones == "tete"), yeux)
    cote = d["couleur"].shape[0]
    TEXTURES.mkdir(parents=True, exist_ok=True)
    Image.fromarray(final.astype(np.uint8)).save(TEXTURES / f"{nom}-argile-{cote}.png")
    if nom in ("avatar", "avatar-coat"):  # les deux avatars : cheveux mats, chemise plus lisse
        rugosite(zones, poils, d["utile"], 512, TEXTURES / f"{nom}-rugosite-512.png")
    (CONTROLE / f"{nom}-releve-zones.json").write_text(json.dumps(releve, indent=2, ensure_ascii=False), encoding="utf-8")
    for zone, v in sorted(releve.items()):
        if "cible" not in v:
            journal.info("%-10s peau source %5.1f  poils source %5.1f", zone, v["luminance_peau_source"], v["luminance_poils_source"])
            continue
        ecart = v["mesure"] - v["cible"]
        journal.info("%-10s cible %5.1f  mesure %5.1f  écart %+5.1f  %s", zone, v["cible"], v["mesure"], ecart,
                     "ok" if abs(ecart) <= 4 else "HORS TOLÉRANCE")


def zones_exterieur(d: dict) -> np.ndarray:
    """Avatar en manteau : tête, peau, chemise, manteau, pantalon, ceinture, chaussures.

    La laine du manteau et le pantalon sont tous deux sombres : dans la texture générée, la laine
    a une luminance de 55 à 80 et le pantalon de 20 à 41. Sous l'ourlet, tout est pantalon ;
    au-dessus, le pantalon ne se voit que devant, dans l'ouverture du manteau.
    """
    c, xyz, utile = d["couleur"], d["xyz"], d["utile"]
    L = luma(c)
    x, y, z = xyz[..., 0], xyz[..., 1], xyz[..., 2]
    clair = (L > 150) & (c.max(axis=2) - c.min(axis=2) < 32)
    peau = est_peau(c)
    tissu = utile & ~clair & ~peau
    laine = tissu & (L > 60) & (L < 90) & (z > 0.2)
    ourlet = float(np.percentile(z[laine], 2))  # bas du manteau
    torse = utile & clair & (np.abs(x) < 0.2) & (z > 0.6) & (z < 1.3)
    bas_chemise = float(np.percentile(z[torse], 1))
    sombre = L <= SEUIL_LAINE
    ouverture = (np.abs(x) < 0.11) & (y < 0.0) & (z < bas_chemise + 0.01)
    zones = np.full(L.shape, "", dtype=object)
    zones[utile & clair] = "chemise"
    zones[utile & peau] = "peau"
    zones[tissu] = "manteau"
    zones[tissu & (z < ourlet - 0.01)] = "pantalon"
    zones[tissu & sombre & ouverture & (z >= ourlet - 0.01)] = "pantalon"
    zones[tissu & sombre & ouverture & (z >= bas_chemise - 0.045)] = "ceinture"
    zones[tissu & (z < 0.075)] = "chaussures"
    ys, zs = zip(*d["toit"])
    tete = utile & (z > np.interp(y, ys, zs) - 0.002)
    zones[tete] = "tete"
    # Ombres de la chemise : un texel sombre du haut du corps entouré surtout de chemise (à 2,5 cm en 3D)
    # est de la chemise, pas du manteau. Sans cela, un pli du col faisait un triangle sombre.
    douteux = tissu & ~tete & (z > bas_chemise)
    autour_chemise = voisins(xyz[douteux], xyz[zones == "chemise"], 0.025)
    autour_tissu = voisins(xyz[douteux], xyz[tissu & ~tete], 0.025)
    choix = zones[douteux]
    choix[autour_chemise > 1.5 * autour_tissu] = "chemise"
    zones[douteux] = choix
    return boucle_de_ceinture(zones, xyz, utile)


def zones_manteau(d: dict) -> np.ndarray:
    """Manteau sur cintre : crochet (en haut, clair), cintre (bois brun), doublure (sombre), laine."""
    c, xyz, utile = d["couleur"], d["xyz"], d["utile"]
    r, b = c[..., 0], c[..., 2]
    L = luma(c)
    x, z = xyz[..., 0], xyz[..., 2]
    haut = float(z[utile].max())
    zones = np.full(L.shape, "", dtype=object)
    zones[utile] = "manteau"
    # Doublure : sombre ET au centre (vue par l'ouverture du manteau). Sans la limite en x, les plis
    # sombres des manches passaient pour de la doublure et faisaient des taches.
    zones[utile & (L < np.percentile(L[utile], 20)) & (np.abs(x) < 0.16)] = "doublure"
    zones[utile & (r - b > 18) & (z > haut - 0.25)] = "bois"
    zones[utile & (z > haut - 0.06) & (L > 120)] = "crochet"
    return zones


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "avatar")
