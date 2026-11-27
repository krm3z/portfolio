"""Phase 02 · D10 : lunettes et montre, modélisées à part (exécuté DANS Blender).

Depuis le serveur MCP de Blender, après etape-d.py :
    exec(open(r"C:/dev/portfolio/scripts/avatar/blender/accessoires.py", encoding="utf-8").read())
    avatar = bpy.data.objects["AVATAR_interieur"]
    reperes = reperes_visage(avatar, bpy.data.images["avatar-argile-1024.png"])
    lunettes = creer_lunettes(reperes, "complet")   # 1 500 triangles au plus (avatar.glb)
    simples = creer_lunettes(reperes, "simple")     # 500 triangles au plus (avatar-coat.glb)
    montre = creer_montre(poignet_gauche(avatar))

Les repères viennent du maillage (nez, sourcils, oreilles) et de la texture grise (iris, oreilles :
la peau claire tranche sur les cheveux). Les proportions de la monture viennent de la photo de face
de Kerem (01) : tout est exprimé en fraction de l'écart entre les pupilles, puis appliqué à l'avatar.
Les lunettes et la montre ne vont pas dans l'export Mixamo : on les attache après le rig
(lunettes à l'os de la tête, montre à l'avant-bras gauche).
"""

import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector

# Couleurs du brief (sRGB), converties en linéaire pour le Principled BSDF
COULEURS = {"cercle": "#2A2B2E", "metal": "#A9ABAE", "bracelet": "#2A2B2E"}

# Repérage sur la texture grise (valeurs de 0 à 1)
SEUIL_IRIS = 0.125  # l'iris (#1A1B1D) est le plus sombre de la face ; les sourcils (#2B2C2F) restent au-dessus
SEUIL_PEAU = 0.55  # l'oreille est claire (peau #C9C6C0), les cheveux autour sont sombres

# Proportions relevées sur la photo de face (01), en fraction de l'écart entre les pupilles (EP)
LARGEUR_VERRE = 0.89      # largeur d'un verre
HAUTEUR_VERRE = 0.67      # hauteur d'un verre (rapport hauteur / largeur : 0,75)
ECART_VERRES = 0.29       # écart entre les deux verres, en haut (pont)
HAUT_AU_DESSUS = 0.176    # haut du verre au-dessus de la pupille
TENON = 0.10              # tenon : la monture dépasse du verre vers l'extérieur
DEMI_BARRE = 0.52         # demi-longueur de la barre du double pont
PLAQUETTES_SOUS = 0.196   # plaquettes sous la pupille

# Montre (proportions d'une montre classique de 38 mm, à l'échelle des mains de l'avatar)
SECTEURS = 20              # côtés du bracelet autour du poignet
LARGEUR_BRACELET = 0.018   # m
EPAISSEUR_BRACELET = 0.0018
JEU_BRACELET = 0.0012      # écart avec la peau
DECALAGE_BRACELET = 0.005  # m, centre du bracelet sous le bord de la manche
RAYON_BOITIER = 0.0185
EPAISSEUR_BOITIER = 0.008

# Forme et pose
BISEAU = math.radians(8)  # bord intérieur du verre incliné vers l'extérieur en bas (il suit le nez)
GALBE = math.radians(7)   # les verres tournent vers l'arrière sur les côtés (galbe de face)
JEU = 0.003               # m, écart minimal entre les verres et la peau (sourcils, joues, côtés du nez)


def lineaire(hexa: str) -> tuple:
    c = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c) + (1.0,)


def materiau(nom: str, couleur: str, metal: float, rugosite: float, alpha: float = 1.0, speculaire: float = 0.5):
    mat = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = lineaire(couleur)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rugosite
    bsdf.inputs["Alpha"].default_value = alpha
    bsdf.inputs["Specular IOR Level"].default_value = speculaire
    if alpha < 1.0:
        mat.surface_render_method = "BLENDED"  # transparence légère, sans réfraction (trop coûteuse sur le web)
    return mat


def sommets(obj) -> np.ndarray:
    co = np.empty(len(obj.data.vertices) * 3)
    obj.data.vertices.foreach_get("co", co)
    m = np.array(obj.matrix_world)
    return co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]


# ---------- repères ----------

def echantillons_surface(obj, image, z_min: float, finesse: int = 6) -> tuple[np.ndarray, np.ndarray]:
    """Points répartis sur chaque triangle au-dessus de z_min, et valeur de la texture en chacun.

    Les sommets seuls sont trop espacés (environ 5 mm) pour viser un iris : on interpole
    positions et UV à l'intérieur des triangles (coordonnées barycentriques).
    """
    me = obj.data
    me.calc_loop_triangles()
    nt = len(me.loop_triangles)
    tri_v = np.empty(nt * 3, dtype=np.int32)
    me.loop_triangles.foreach_get("vertices", tri_v)
    tri_l = np.empty(nt * 3, dtype=np.int32)
    me.loop_triangles.foreach_get("loops", tri_l)
    tri_v, tri_l = tri_v.reshape(-1, 3), tri_l.reshape(-1, 3)
    co = sommets(obj)
    uv = np.empty(len(me.loops) * 2)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    garde = co[tri_v].mean(axis=1)[:, 2] > z_min
    n = finesse
    bary = np.array([(i / n, j / n, 1 - (i + j) / n) for i in range(n + 1) for j in range(n + 1 - i)])
    pts = np.einsum("kb,tbc->tkc", bary, co[tri_v[garde]]).reshape(-1, 3)
    uvs = np.einsum("kb,tbc->tkc", bary, uv[tri_l[garde]]).reshape(-1, 2)
    largeur, hauteur = image.size
    px = np.empty(largeur * hauteur * 4, dtype=np.float32)
    image.pixels.foreach_get(px)  # valeurs stockées, sans gestion des couleurs (sRGB de 0 à 1)
    px = px.reshape(hauteur, largeur, 4)
    i = np.clip((uvs[:, 1] * hauteur).astype(int), 0, hauteur - 1)
    j = np.clip((uvs[:, 0] * largeur).astype(int), 0, largeur - 1)
    return pts, px[i, j, :3].mean(axis=1)


def oreille(p: np.ndarray, val: np.ndarray, signe: int, pupille: np.ndarray) -> dict:
    """Point d'appui de la branche (en haut de l'oreille, contre le crâne) et arrière de l'oreille.

    L'oreille est la zone de peau claire sur le côté de la tête, derrière les yeux.
    """
    y0, z0 = pupille[1], pupille[2]
    cote = (signe * p[:, 0] > 0.05) & (p[:, 1] > y0 + 0.08) & (p[:, 1] < y0 + 0.17)
    peau = cote & (val > SEUIL_PEAU) & (p[:, 2] > z0 - 0.07) & (p[:, 2] < z0 + 0.03)
    if peau.sum() < 50:
        raise ValueError(f"oreille introuvable côté {signe:+d} ({int(peau.sum())} échantillons)")
    z_haut = float(np.percentile(p[peau, 2], 97))
    y_haut = float(np.median(p[peau & (p[:, 2] > z_haut - 0.006), 1]))
    # Le haut de l'oreille est un peu plus haut que la peau claire (ombre, cheveux). En montant
    # tranche par tranche, la largeur de la tête passe par un creux : c'est le sillon entre le haut
    # de l'oreille et le crâne, là où la branche se pose.
    tranche = cote & (np.abs(p[:, 1] - y_haut) < 0.006)
    largeurs = []
    for z in np.arange(z_haut - 0.004, z_haut + 0.025, 0.001):
        bande = tranche & (np.abs(p[:, 2] - z) < 0.001)
        if bande.any():
            largeurs.append((float((signe * p[bande, 0]).max()), float(z)))
    x_crane, z_sillon = min(largeurs)
    # Bord arrière du haut de l'oreille : la branche ne redescend qu'une fois passée derrière
    y_arriere = float(np.percentile(p[peau & (p[:, 2] > z_haut - 0.015), 1], 98))
    # 3 mm au-dessus du sillon : la branche passe au-dessus du haut de l'oreille, qui remonte vers l'avant
    return {"appui": np.array([signe * (x_crane + 0.0012), y_haut, z_sillon + 0.003]), "y_arriere": y_arriere}


def reperes_visage(obj, image) -> dict:
    """Pupilles, bout du nez, oreilles et surface de la face : ce qu'il faut pour poser les lunettes."""
    h = float(sommets(obj)[:, 2].max())
    p, val = echantillons_surface(obj, image, 0.82 * h)
    axe = p[(np.abs(p[:, 0]) < 0.01) & (p[:, 2] < 0.95 * h)]
    bout = axe[np.argmin(axe[:, 1])]  # le personnage regarde -Y : le bout du nez a le plus petit y
    face = p[:, 1] < bout[1] + 0.07
    pupilles = {}
    for nom, signe in (("gauche", 1), ("droite", -1)):  # gauche = côté gauche du personnage (+X)
        m = (face & (val < SEUIL_IRIS) & (signe * p[:, 0] > 0.02) & (signe * p[:, 0] < 0.065)
             & (p[:, 2] > bout[2] + 0.025) & (p[:, 2] < bout[2] + 0.058))
        if m.sum() < 30:
            raise ValueError(f"iris {nom} introuvable ({int(m.sum())} échantillons sombres)")
        pupilles[nom] = np.median(p[m], axis=0)
    oreilles = {nom: oreille(p, val, signe, pupilles[nom]) for nom, signe in (("gauche", 1), ("droite", -1))}
    return {"surface": p[face], "tete": p, "pupilles": pupilles, "bout_nez": bout, "oreilles": oreilles}


def hors_de_la_tete(r: dict, points: list, signe: int, jeu: float = 0.001) -> list:
    """Écarte vers l'extérieur les points d'une branche qui passerait dans la tête (ou l'oreille).

    Chaque segment est échantillonné tous les 2 mm ; on compare sa position x à la peau la plus
    extérieure au même endroit (y, z). Le premier point (charnière, sur la monture) ne bouge pas.
    """
    s = r["tete"]
    s = s[signe * s[:, 0] > 0.03]
    pts = [np.array(p, dtype=float) for p in points]
    for _ in range(3):
        decalages = [0.0] * len(pts)
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            n = max(2, int(np.linalg.norm(b - a) / 0.002))
            for t in np.linspace(0.0, 1.0, n):
                q = a + t * (b - a)
                pres = (np.abs(s[:, 1] - q[1]) < 0.0015) & (np.abs(s[:, 2] - q[2]) < 0.0015)
                if not pres.any():
                    continue
                manque = float((signe * s[pres, 0]).max()) + jeu - signe * q[0]
                if manque > 0:
                    decalages[i] = max(decalages[i], manque)
                    decalages[i + 1] = max(decalages[i + 1], manque)
        decalages[0] = 0.0
        if max(decalages) <= 0:
            break
        pts = [p + np.array([signe * d, 0.0, 0.0]) for p, d in zip(pts, decalages)]
    return [tuple(float(v) for v in p) for p in pts]


# ---------- lunettes : géométrie ----------

def contour_arrondi(coins: list, rayons: list, points_par_coin: int) -> list:
    """Polygone (x, z) aux coins arrondis : chaque coin devient un arc tangent à ses deux côtés."""
    pts = []
    n = len(coins)
    for k in range(n):
        c = np.array(coins[k], dtype=float)
        u = np.array(coins[k - 1], dtype=float) - c
        v = np.array(coins[(k + 1) % n], dtype=float) - c
        u, v = u / np.linalg.norm(u), v / np.linalg.norm(v)
        angle = math.acos(float(np.clip(u @ v, -1.0, 1.0)))
        r = rayons[k]
        bissectrice = (u + v) / np.linalg.norm(u + v)
        centre = c + bissectrice * r / math.sin(angle / 2)
        t1 = c + u * r / math.tan(angle / 2)
        t2 = c + v * r / math.tan(angle / 2)
        a1 = math.atan2(t1[1] - centre[1], t1[0] - centre[0])
        a2 = math.atan2(t2[1] - centre[1], t2[0] - centre[0])
        delta = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi  # arc le plus court
        for i in range(points_par_coin + 1):
            a = a1 + delta * i / points_par_coin
            pts.append((float(centre[0] + r * math.cos(a)), float(centre[1] + r * math.sin(a))))
    return pts


def contour_verre(m: dict, signe: int, points_par_coin: int) -> list:
    """Contour (x, z) d'un verre : rectangle aux coins arrondis, bord intérieur biseauté le long du nez."""
    xi = m["x_centre"] + signe * m["x_int"]
    xe = m["x_centre"] + signe * m["x_ext"]
    coins = [(xi, m["haut"]), (xe, m["haut"]), (xe, m["bas"]), (xi + signe * m["biseau"], m["bas"])]
    h = m["hauteur"]
    return contour_arrondi(coins, [0.16 * h, 0.16 * h, 0.36 * h, 0.30 * h], points_par_coin)


def pres_du_contour(pts: np.ndarray, contour: list, marge: float) -> np.ndarray:
    """Points (x, z) dans le contour, ou à moins de `marge` de son bord (le cercle a une épaisseur)."""
    poly = np.array(contour)
    a, b = poly, np.roll(poly, -1, axis=0)
    dedans = np.zeros(len(pts), dtype=bool)
    proche = np.zeros(len(pts), dtype=bool)
    for (xa, za), (xb, zb) in zip(a, b):
        croise = ((za > pts[:, 1]) != (zb > pts[:, 1])) & (pts[:, 0] < (xb - xa) * (pts[:, 1] - za) / (zb - za + 1e-12) + xa)
        dedans ^= croise
        ab = np.array([xb - xa, zb - za])
        t = np.clip(((pts - [xa, za]) @ ab) / max(float(ab @ ab), 1e-12), 0.0, 1.0)
        proche |= np.linalg.norm(pts - ([xa, za] + np.outer(t, ab)), axis=1) < marge
    return dedans | proche


def plan_monture(r: dict) -> dict:
    """Dimensions et position de la monture, calculées sur le visage de l'avatar."""
    pg, pd = r["pupilles"]["gauche"], r["pupilles"]["droite"]
    ep = float(pg[0] - pd[0])  # écart entre les pupilles
    x_centre = float(pg[0] + pd[0]) / 2
    z_pupille = float(pg[2] + pd[2]) / 2
    m = {"ep": ep, "x_centre": x_centre, "z_pupille": z_pupille,
         "largeur": LARGEUR_VERRE * ep, "hauteur": HAUTEUR_VERRE * ep,
         "x_int": ECART_VERRES * ep / 2, "haut": z_pupille + HAUT_AU_DESSUS * ep}
    m["bas"] = m["haut"] - m["hauteur"]
    m["x_ext"] = m["x_int"] + m["largeur"]
    m["biseau"] = m["hauteur"] * math.tan(BISEAU)
    # Avancée des verres : assez loin pour ne toucher ni les sourcils, ni les joues, ni le côté du nez.
    # On teste chaque point de peau situé derrière un verre (contour réel, coins arrondis compris).
    s = r["surface"]
    xz = s[:, [0, 2]]
    derriere = np.zeros(len(s), dtype=bool)
    for signe in (1, -1):
        derriere |= pres_du_contour(xz, contour_verre(m, signe, 8), 0.002)
    marge = s[derriere, 1] - np.maximum(0.0, np.abs(s[derriere, 0] - x_centre) - m["x_int"]) * math.tan(GALBE)
    k = int(np.argmin(marge))
    m["y0"] = float(marge[k]) - JEU
    m["contrainte"] = [round(float(v), 4) for v in s[derriere][k]]
    return m


def y_verre(m: dict, x: float) -> float:
    """Profondeur du verre à l'abscisse x (galbe : le côté extérieur recule)."""
    return m["y0"] + max(0.0, abs(x - m["x_centre"]) - m["x_int"]) * math.tan(GALBE)


def surface_y(r: dict, x: float, z: float, rayon: float = 0.002) -> float:
    """Avant de la peau au point (x, z) vu de face (plus petit y)."""
    s = r["surface"]
    pres = (np.abs(s[:, 0] - x) < rayon) & (np.abs(s[:, 2] - z) < rayon)
    return float(s[pres, 1].min()) if pres.any() else math.inf


def courbe(nom: str, points: list, rayon: float, cotes: int, ferme: bool, mat):
    """Fil fin le long d'une polyligne 3D (courbe avec épaisseur, convertie ensuite en maillage)."""
    c = bpy.data.curves.new(nom, "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = rayon
    c.bevel_resolution = max(0, (cotes - 4) // 2)  # 4 côtés à la résolution 0, puis 2 de plus par cran
    c.use_fill_caps = not ferme
    sp = c.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for pt, (x, y, z) in zip(sp.points, points):
        pt.co = (x, y, z, 1.0)
    sp.use_cyclic_u = ferme
    obj = bpy.data.objects.new(nom, c)
    bpy.context.scene.collection.objects.link(obj)
    c.materials.append(mat)
    return obj


def plaque(nom: str, points: list, mat):
    """Verre : plaque plane remplie suivant le contour."""
    me = bpy.data.meshes.new(nom)
    bm = bmesh.new()
    face = bm.faces.new([bm.verts.new(p) for p in points])
    bmesh.ops.triangulate(bm, faces=[face])
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(obj)
    me.materials.append(mat)
    return obj


def creer_lunettes(r: dict, detail: str = "complet"):
    """Monture rectangulaire fine en métal, double pont, plaquettes, branches fines.

    Cercles foncés ; pont, barre, tenons et branches en métal clair ; verres presque transparents.
    """
    complet = detail == "complet"
    m_cercle = materiau("MAT_LUNETTES_CERCLES", COULEURS["cercle"], 0.6, 0.35)
    m_metal = materiau("MAT_METAL_CLAIR", COULEURS["metal"], 0.6, 0.35)
    # Verre : opacité 0,1 et petit reflet. Un verre blanc à 10 % pose un voile clair qui efface
    # les iris ; teinté du gris des cercles, il reste aussi discret sans les éteindre. Avec le reflet
    # par défaut, la grande lumière du studio couvrait tout le verre.
    m_verre = materiau("MAT_VERRE", COULEURS["cercle"], 0.0, 0.12, alpha=0.1, speculaire=0.12)
    m = plan_monture(r)
    xc, ep = m["x_centre"], m["ep"]
    # Mêmes coins arrondis dans les deux versions (Kerem, 15/11/2026 : à 2 points par coin, les verres de
    # la version simple paraissaient octogonaux). La version simple économise sur la section des fils.
    pc = 4
    cotes = 6 if complet else 4
    pieces = []
    for signe, cote in ((1, "G"), (-1, "D")):  # G = côté gauche du personnage (+X)
        xe = xc + signe * m["x_ext"]
        pts = [(x, y_verre(m, x), z) for x, z in contour_verre(m, signe, pc)]
        pieces.append(courbe(f"CERCLE_{cote}", pts, 0.0011, cotes, True, m_cercle))
        pieces.append(plaque(f"VERRE_{cote}", [(x, y + 0.0002, z) for x, y, z in pts], m_verre))
        # Tenon et branche : du bord extérieur, à hauteur de pupille, jusqu'au haut de l'oreille,
        # puis la branche descend derrière l'oreille
        z_tenon = m["z_pupille"] + 0.01 * ep
        y_tenon = y_verre(m, xe)
        x_charniere = xe + signe * TENON * ep
        oreille_d = r["oreilles"]["gauche" if signe > 0 else "droite"]
        ap, y_dos = oreille_d["appui"], oreille_d["y_arriere"]
        x_appui = signe * max(abs(ap[0]), abs(x_charniere) + 0.002)
        # Droite jusqu'au haut de l'oreille, puis à plat jusque derrière elle, puis vers le bas
        branche = [(xe - signe * 0.001, y_tenon, z_tenon),
                   (x_charniere, y_tenon + 0.006, z_tenon),
                   (x_appui, ap[1], ap[2]),
                   (x_appui - signe * 0.001, y_dos + 0.003, ap[2] - 0.004),
                   (x_appui - signe * 0.004, y_dos + 0.008, ap[2] - 0.022),
                   (x_appui - signe * 0.006, y_dos + 0.010, ap[2] - 0.036)]
        if not complet:
            branche = branche[:5]
        branche = branche[:2] + hors_de_la_tete(r, branche[1:], signe)[1:]
        pieces.append(courbe(f"BRANCHE_{cote}", branche, 0.0010, cotes, False, m_metal))
        if complet:
            # Plaquette posée contre le côté du nez, reliée au cercle par un petit bras
            z_p = m["z_pupille"] - PLAQUETTES_SOUS * ep
            x_p = xc + signe * m["x_int"]
            while abs(x_p - xc) > 0.004 and surface_y(r, x_p, z_p) > y_verre(m, x_p) + 0.007:
                x_p -= signe * 0.0005  # on rapproche la plaquette du nez jusqu'à toucher sa surface
            y_p = surface_y(r, x_p, z_p) - 0.0012
            bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=4, radius=0.0035,
                                                 location=(x_p + signe * 0.0012, y_p, z_p))
            pad = bpy.context.object
            pad.name = f"PLAQUETTE_{cote}"
            pad.scale = (0.6, 0.35, 1.25)
            pad.rotation_euler = (0.0, 0.0, -signe * math.radians(135))  # face plate contre le nez
            pad.data.materials.append(m_metal)
            pieces.append(pad)
            x_bras = xc + signe * (m["x_int"] + 0.0015)
            pieces.append(courbe(f"BRAS_{cote}", [(x_p + signe * 0.0012, y_p - 0.001, z_p + 0.002),
                                                  (x_bras, y_verre(m, x_bras) + 0.001, z_p + 0.008)],
                                 0.0005, 4, False, m_metal))
    # Double pont : pont bas en arc au-dessus du nez, barre droite plus haut
    z_pont = m["haut"] - 0.19 * m["hauteur"]
    y_pont = min(m["y0"] - 0.001, surface_y(r, xc, z_pont + 0.004) - 0.004)
    pont = [(xc - m["x_int"] - 0.001, m["y0"], z_pont), (xc - 0.4 * m["x_int"], y_pont, z_pont + 0.003),
            (xc + 0.4 * m["x_int"], y_pont, z_pont + 0.003), (xc + m["x_int"] + 0.001, m["y0"], z_pont)]
    pieces.append(courbe("PONT", pont, 0.0010, cotes, False, m_metal))
    z_barre = m["haut"] + 0.0012
    xb = DEMI_BARRE * ep
    y_barre = min(m["y0"] - 0.001, surface_y(r, xc, z_barre) - 0.004)
    barre = [(xc - xb, y_verre(m, xc - xb), z_barre), (xc, y_barre, z_barre), (xc + xb, y_verre(m, xc + xb), z_barre)]
    pieces.append(courbe("BARRE", barre, 0.0009, cotes, False, m_metal))
    obj = assembler(pieces, "LUNETTES" if complet else "LUNETTES_500", "LUNETTES")
    obj.visible_shadow = False  # les fils fins dessinaient des ombres en craquelures sur le visage
    obj["plan_monture"] = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in m.items()}
    return obj


def assembler(pieces: list, nom: str, collection: str, lisser: bool = True):
    """Convertit les courbes en maillages et réunit les pièces en un seul objet."""
    bpy.ops.object.select_all(action="DESELECT")
    for p in pieces:
        p.select_set(True)
    bpy.context.view_layer.objects.active = pieces[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    obj = bpy.context.object
    obj.name = nom
    if lisser:
        bpy.ops.object.shade_smooth()
    col = bpy.data.collections.get(collection) or bpy.data.collections.new(collection)
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def triangles(obj) -> int:
    obj.data.calc_loop_triangles()
    return len(obj.data.loop_triangles)


# ---------- montre ----------

def poignet_gauche(obj, carte_zones) -> dict:
    """Poignet gauche (+X), juste sous le poignet de la chemise.

    La manche ample couvre le poignet jusqu'à la main : la montre se pose là où la peau commence.
    On lit la carte des zones (peau ou chemise) le long de l'axe de l'avant-bras (analyse en
    composantes principales), puis on relève la section de la peau sur la largeur du bracelet,
    secteur par secteur : le bracelet suit la forme réelle du poignet sans jamais la traverser.
    """
    h = float(sommets(obj)[:, 2].max())
    p, val = echantillons_surface(obj, carte_zones, 0.34 * h, finesse=3)
    bras = (p[:, 0] > 0.32) & (p[:, 2] < 0.62 * h)
    # Carte des zones : peau (230, 170, 140) vaut 0,71 ; chemise (240, 240, 240) 0,94 ; texels vides 0
    p, peau = p[bras], (val[bras] > 0.6) & (val[bras] < 0.82)
    centre = p.mean(axis=0)
    _, _, v = np.linalg.svd(p - centre, full_matrices=False)
    axe = v[0] if v[0][2] < 0 else -v[0]  # orienté vers la main (vers le bas)
    t = (p - centre) @ axe
    t_peau = None
    for t0 in np.arange(float(t.min()), float(t.max()), 0.002):
        tranche = np.abs(t - t0) < 0.002
        if tranche.sum() > 40 and peau[tranche].mean() > 0.7:
            t_peau = float(t0)
            break
    if t_peau is None:
        raise ValueError("bord de la manche introuvable sur le bras gauche")
    # Repère du poignet : « dessus » = côté extérieur (dos de la main, paume tournée vers la cuisse)
    dehors = np.array([1.0, 0.0, 0.3])
    dessus = dehors - axe * (dehors @ axe)
    dessus /= np.linalg.norm(dessus)
    travers = np.cross(axe, dessus)
    # Le bracelet chevauche le bord de la manche (centre 5 mm sous le bord) : plus bas, la section
    # prendrait la base du pouce et le bracelet flotterait comme un jonc.
    bande = peau & (t > t_peau) & (t < t_peau + 0.010)
    q = p[bande]
    c = q.mean(axis=0) + axe * (t_peau + DECALAGE_BRACELET - float(((q - centre) @ axe).mean()))
    rel = (q - c) - np.outer((q - c) @ axe, axe)
    angles = np.arctan2(rel @ travers, rel @ dessus)
    rayons = np.linalg.norm(rel, axis=1)
    secteur = ((angles + np.pi) / (2 * np.pi) * SECTEURS).astype(int) % SECTEURS
    r = np.array([rayons[secteur == k].max() if (secteur == k).any() else np.nan for k in range(SECTEURS)])
    if np.isnan(r).all():
        raise ValueError("section du poignet vide")
    k_ok = np.flatnonzero(~np.isnan(r))
    r = np.interp(np.arange(SECTEURS), k_ok, r[k_ok], period=SECTEURS)  # secteurs vides : voisins
    return {"centre": c.tolist(), "axe": axe.tolist(), "dessus": dessus.tolist(), "travers": travers.tolist(),
            "rayons": r.tolist(), "bord_manche": (centre + t_peau * axe).tolist()}


def creer_montre(p: dict):
    """Bracelet qui suit la section du poignet, boîtier rond sur le dessus ; environ 220 triangles."""
    m_bracelet = materiau("MAT_MONTRE_BRACELET", COULEURS["bracelet"], 0.0, 0.6)
    m_metal = materiau("MAT_METAL_CLAIR", COULEURS["metal"], 0.6, 0.35)
    axe, dessus, travers = (Vector(p[k]) for k in ("axe", "dessus", "travers"))
    centre = Vector(p["centre"])
    me = bpy.data.meshes.new("MONTRE_BRACELET")
    bm = bmesh.new()
    anneaux = []
    for decalage in (-LARGEUR_BRACELET / 2, LARGEUR_BRACELET / 2):
        for epaisseur in (0.0, EPAISSEUR_BRACELET):  # intérieur puis extérieur
            anneau = []
            for k, rk in enumerate(p["rayons"]):
                a = -math.pi + (k + 0.5) * 2 * math.pi / SECTEURS
                rayon = rk + JEU_BRACELET + epaisseur
                pos = centre + axe * decalage + (dessus * math.cos(a) + travers * math.sin(a)) * rayon
                anneau.append(bm.verts.new(pos))
            anneaux.append(anneau)
    int_a, ext_a, int_b, ext_b = anneaux
    n = SECTEURS
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((ext_a[k], ext_a[j], ext_b[j], ext_b[k])).smooth = True  # dessus du bracelet
        bm.faces.new((int_a[j], int_a[k], int_b[k], int_b[j])).smooth = True  # contre la peau
        bm.faces.new((int_a[k], int_a[j], ext_a[j], ext_a[k]))  # tranche côté coude (plate)
        bm.faces.new((ext_b[k], ext_b[j], int_b[j], int_b[k]))  # tranche côté main (plate)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    bracelet = bpy.data.objects.new("MONTRE_BRACELET", me)
    bpy.context.scene.collection.objects.link(bracelet)
    me.materials.append(m_bracelet)
    # Boîtier : posé sur le bracelet, face vers l'extérieur du poignet
    r_dessus = (p["rayons"][SECTEURS // 2 - 1] + p["rayons"][SECTEURS // 2]) / 2  # secteurs autour de l'angle 0
    pos = centre + dessus * (r_dessus + JEU_BRACELET + EPAISSEUR_BRACELET + EPAISSEUR_BOITIER / 2)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=RAYON_BOITIER, depth=EPAISSEUR_BOITIER, location=pos)
    boitier = bpy.context.object
    boitier.name = "MONTRE_BOITIER"
    boitier.rotation_mode = "QUATERNION"
    boitier.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(dessus)
    boitier.data.materials.append(m_metal)
    for face in boitier.data.polygons:  # dessus et fond plats, tour lisse : un boîtier, pas un galet
        face.use_smooth = abs(face.normal.z) < 0.9
    montre = assembler([bracelet, boitier], "MONTRE", "MONTRE", lisser=False)
    montre.visible_shadow = True
    return montre
