"""Phase 02 · corrections de forme de la tête, repères des poignets (exécuté DANS Blender).

Depuis le serveur MCP de Blender :
    exec(open(r"C:/dev/portfolio/scripts/avatar/blender/formes.py", encoding="utf-8").read())

Demandes de Kerem du 15/11/2026 (prompts/02-corrections-forme.md), comparées à ses photos : visage
plus long et un peu moins large en bas, bouche plus large aux lèvres plus pleines, nez qui avance,
arrière de la tête plus rond, mains un peu plus petites. Depuis le 26/11/2026, les mains générées
sont remplacées par de vraies mains (mains.py) : la réduction des mains est retirée, seuls les
repères des poignets restent ici.

Chaque correction est un champ de déplacement doux, calculé d'après les repères du visage
(reperes_tete_finale) et appliqué de la même façon au maillage greffé et à la source qui sert à
cuire la couleur : la texture est cuite sur la forme finale, sans étirement. Rien ne bouge au col,
là où la tête rejoint le corps.
"""

exec(open(r"C:/dev/portfolio/scripts/avatar/blender/greffe.py", encoding="utf-8").read())

# Bouche
LARGEUR_BOUCHE = 0.10       # les coins s'écartent de 10 % de la demi-largeur
COINS_BAS = 0.0010          # m : coins un peu plus bas (expression neutre)
LEVRE_BAS_AVANT = 0.0016    # m : lèvre inférieure plus pleine
LEVRE_HAUT_AVANT = 0.0009   # m
CREUX_PHILTRUM = 0.0005     # m : petit creux au milieu, entre le nez et la lèvre
# Nez
AVANCE_NEZ = 0.0025         # m, vu de profil
BOUT_ROND = 0.0006          # m : le bout gonfle un peu (arrondi, pas pointu)
# Visage : 5 % de la hauteur du visage, mesurée sur le rendu de face (22,9 cm de la racine des
# cheveux au bas du menton)
DESCENTE_MENTON = 0.0115    # m
RESSERRE_JOUES = 0.02       # part de la largeur retirée à hauteur du bout du nez…
RESSERRE_MACHOIRE = 0.045   # … et de la bouche jusqu'au menton (le centre du visage ne bouge pas)
# Arrière de la tête
VOLUME_ARRIERE = 0.004      # m


def lisse(a, b, v):
    """Passage doux de 0 (v = a) à 1 (v = b). a peut être plus grand que b (passage dans l'autre sens)."""
    t = np.clip((v - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def lire(obj) -> np.ndarray:
    co = np.empty(len(obj.data.vertices) * 3)
    obj.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def ecrire(obj, co: np.ndarray) -> None:
    obj.data.vertices.foreach_set("co", co.ravel())
    obj.data.update()


def z_des_yeux(rep: dict) -> float:
    return (rep["oeil"]["gauche"][2] + rep["oeil"]["droite"][2]) / 2


# ---------- bouche ----------

def modeler_bouche(obj, rep: dict, largeur: float = LARGEUR_BOUCHE) -> int:
    """Bouche plus large, lèvres plus pleines (surtout celle du bas), petit creux au-dessus, coins plus bas.

    La bouche garde sa hauteur par rapport au nez. Tous les déplacements sont calculés sur les
    positions de départ, puis appliqués d'un coup.
    """
    co = lire(obj)
    x, y, z = co[:, 0], co[:, 1], co[:, 2]
    ax = np.abs(x)
    z_m, y_m = rep["bouche"]                     # creux entre les lèvres, de profil
    z_h, z_b = rep["levre_haut"][0], rep["levre_bas"][0]
    z_s, z_n = rep["sillon"][0], rep["base_nez"][0]
    demi = rep.get("demi_bouche") or 0.029
    devant = 1 - lisse(y_m + 0.025, y_m + 0.040, y)
    # 1) Plus large : la zone de la bouche s'étire en x ; les coins s'écartent de `largeur` × demi
    bande = lisse(z_s - 0.008, z_s, z) * (1 - lisse(z_n - 0.006, z_n + 0.002, z))
    plateau = 1 - lisse(demi, demi + 0.015, ax)
    dx = x * largeur * plateau * bande * devant
    # 2) Coins un peu plus bas
    pres_ligne = np.exp(-0.5 * ((z - z_m) / 0.006) ** 2)
    dz = -COINS_BAS * np.clip(ax / demi, 0.0, 1.3) ** 2 * plateau * pres_ligne * devant
    # 3) Lèvres plus pleines : elles avancent, celle du bas un peu plus et descend un peu
    travers = np.clip(1 - (x / (1.05 * demi)) ** 2, 0.0, 1.0) ** 0.6
    bas = np.exp(-0.5 * ((z - (z_b - 0.001)) / 0.0035) ** 2) * travers * devant
    haut = np.exp(-0.5 * ((z - ((z_m + z_h) / 2 + 0.001)) / 0.003) ** 2) * travers * devant
    dy = -LEVRE_BAS_AVANT * bas - LEVRE_HAUT_AVANT * haut
    dz -= 0.0004 * bas
    # 4) Creux au milieu, entre le nez et la lèvre, bordé de deux petits reliefs (colonnes du philtrum)
    philtrum = lisse(z_h + 0.001, z_h + 0.004, z) * (1 - lisse(z_n - 0.003, z_n + 0.001, z)) * devant
    dy += CREUX_PHILTRUM * np.exp(-0.5 * (x / 0.0028) ** 2) * philtrum
    dy -= 0.5 * CREUX_PHILTRUM * np.exp(-0.5 * ((ax - 0.005) / 0.0015) ** 2) * philtrum
    deplacement = np.stack([dx, dy, dz], axis=1)
    ecrire(obj, co + deplacement)
    return int((np.abs(deplacement).max(axis=1) > 1e-4).sum())


# ---------- nez ----------

def normales_sommets(obj) -> np.ndarray:
    n = np.empty(len(obj.data.vertices) * 3)
    obj.data.vertex_normals.foreach_get("vector", n)
    return n.reshape(-1, 3)


def avancer_nez(obj, rep: dict, avance: float = AVANCE_NEZ, bout_rond: float = BOUT_ROND) -> int:
    """Le bas du nez avance d'un bloc (le bout garde sa forme), l'arête suit ; le bout s'arrondit un peu.

    Entre les yeux, rien ne bouge ; le déplacement monte jusqu'au-dessus du bout, puis s'efface
    sous la base du nez (la lèvre ne bouge pas) et sur les côtés (ailes du nez à moitié, joues pas).
    """
    co = lire(obj)
    x, y, z = co[:, 0], co[:, 1], co[:, 2]
    z_t, y_t = rep["bout_nez"]
    z_n = rep["base_nez"][0]
    monte = lisse(z_des_yeux(rep) - 0.004, z_t + 0.006, z)
    descend = lisse(z_n - 0.005, z_n + 0.001, z)
    travers = 1 - lisse(0.010, 0.026, np.abs(x))
    devant = 1 - lisse(y_t + 0.030, y_t + 0.045, y)
    poids = monte * descend * travers * devant
    gonfle = bout_rond * np.exp(-0.5 * (np.linalg.norm(co - [0.0, y_t, z_t], axis=1) / 0.006) ** 2) * devant
    nouveau = co + normales_sommets(obj) * gonfle[:, None]
    nouveau[:, 1] -= avance * poids
    ecrire(obj, nouveau)
    return int((poids > 0.01).sum())


# ---------- visage plus long, moins large en bas ----------

def allonger_visage(obj, rep: dict, toit: list, descente: float = DESCENTE_MENTON,
                    joues: float = RESSERRE_JOUES, machoire: float = RESSERRE_MACHOIRE) -> dict:
    """Le bas du visage s'étire vers le bas ; les joues et la mâchoire se resserrent un peu.

    Étirement vertical : nul sous les yeux, il monte jusqu'au bout du nez puis reste le même
    jusqu'au bas du menton, qui descend de `descente`. Le nez, la bouche et le menton gardent donc
    leurs proportions entre eux (celles de la version B). Sous le menton, le cou se tasse et rien ne
    bouge au col. L'effet s'efface vers les oreilles : l'angle de la mâchoire bouge à peine, la
    mâchoire s'allonge.
    Resserrement : seulement sur les côtés (le nez et le milieu de la bouche ne bougent pas), plus
    fort en bas : `joues` à hauteur du bout du nez, `machoire` de la bouche au menton. Les joues
    gardent leur rondeur : c'est un resserrement d'ensemble, pas un creux.
    """
    co = lire(obj)
    x, y, z = co[:, 0], co[:, 1], co[:, 2]
    z_a = z_des_yeux(rep) - 0.008           # sous la paupière du bas
    z_t = rep["bout_nez"][0]
    z_m = rep["bouche_z"]
    z_c = rep["dessous_menton"][0] - 0.015  # bas du menton vu de face
    y_o = rep["oreille_y_avant"]
    # Descente D(z) = intégrale de la vitesse d'étirement entre z et z_a
    grille = np.linspace(z_c, z_a, 2001)
    vitesse = lisse(z_a, z_t, grille)
    cumul = np.concatenate([[0.0], np.cumsum((vitesse[1:] + vitesse[:-1]) / 2 * np.diff(grille))])
    reste = cumul[-1] - cumul                # intégrale de t à z_a
    descente_z = descente * np.interp(z, grille, reste) / reste[0]  # sous z_c : toute la descente
    zt = hauteur_toit(toit, y)
    col = lisse(zt + 0.004, zt + 0.024, z)   # 0 au col : la couture avec le corps ne bouge pas
    avant = 1 - lisse(y_o - 0.035, y_o + 0.005, y)
    dz = -descente_z * col * avant
    part = np.interp(z, [z_c, z_m, z_t, z_a], [machoire, machoire, joues, 0.0])
    cotes = lisse(0.018, 0.045, np.abs(x))
    avant_2 = 1 - lisse(y_o - 0.015, y_o + 0.015, y)
    dx = -x * part * cotes * avant_2 * col
    co[:, 0] += dx
    co[:, 2] += dz
    ecrire(obj, co)
    return {"vitesse_max": round(descente / reste[0], 4), "descente_menton_mm": round(1000 * float(-dz.min()), 1),
            "resserrement_max_mm": round(1000 * float(np.abs(dx).max()), 1)}


# ---------- arrière de la tête ----------

def arrondir_arriere(obj, rep: dict, volume: float = VOLUME_ARRIERE) -> int:
    """Le bas de l'arrière de la tête recule un peu (de `volume`) : profil plus rond, plus de cheveux.

    Maximum entre le haut des oreilles et 3 cm au-dessus, effacé vers les côtés, vers le sommet et
    vers la nuque (le col ne bouge pas).
    """
    co = lire(obj)
    x, y, z = co[:, 0], co[:, 1], co[:, 2]
    z_o = rep["oreille_z"][1]                 # haut des oreilles
    arriere = (np.abs(x) < 0.02) & (z > z_o - 0.05) & (z < z_o + 0.10)
    y_c = (rep["bout_nez"][1] + float(y[arriere].max())) / 2  # milieu de la tête, d'avant en arrière
    poids = (lisse(0.02, 0.07, y) * lisse(z_o - 0.08, z_o - 0.035, z) * (1 - lisse(z_o + 0.03, z_o + 0.09, z))
             * (1 - lisse(0.045, 0.085, np.abs(x))))
    direction = np.stack([0.3 * x, y - y_c, 0.5 * (z - z_o)], axis=1)
    direction /= np.maximum(np.linalg.norm(direction, axis=1), 1e-9)[:, None]
    ecrire(obj, co + direction * (volume * poids)[:, None])
    return int((poids > 0.01).sum())


# ---------- mains ----------

def poignets(cuit_corps) -> list:
    """Repère de chaque poignet sur la source du corps : là où la peau de la main commence.

    Axe de l'avant-bras (analyse en composantes principales du bras), orienté vers la main ; le
    poignet est le début de la peau le long de cet axe (la manche s'arrête là).
    """
    co = coords_monde(cuit_corps)
    peau = est_peau_rvb(couleurs_sommets(cuit_corps))
    res = []
    for signe in (1, -1):
        bras = (signe * co[:, 0] > 0.30) & (co[:, 2] > 0.55) & (co[:, 2] < 1.20)
        centre = co[bras].mean(axis=0)
        _, _, v = np.linalg.svd(co[bras] - centre, full_matrices=False)
        axe = v[0] if v[0][2] < 0 else -v[0]
        t = (co - centre) @ axe
        main = bras & peau
        t0 = float(np.percentile(t[main], 2))
        bande = main & (t < t0 + 0.01)
        res.append({"signe": signe, "origine": centre.tolist(), "axe": axe.tolist(), "t0": t0,
                    "poignet": co[bande].mean(axis=0).tolist(), "sommets_peau": int(main.sum())})
    return res

