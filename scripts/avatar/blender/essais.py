"""Phase 02 · arrêt V1 : analyse et rendus des essais générés (script exécuté DANS Blender).

Depuis le serveur MCP de Blender :
    exec(open(r"C:/dev/portfolio/scripts/avatar/blender/essais.py", encoding="utf-8").read())
    resultat = analyser_essai("avatar-interieur-v1")

Chaque essai (1,5 million de faces) est importé seul, ramené à 1,75 m, mesuré, rendu,
puis supprimé : rien n'est enregistré dans un .blend.
Sorties : making-of/phase-02/brut/essais/<essai>/ (rendus PNG et analyse.json, hors Git).
"""

import json
import math
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

RACINE = Path(r"C:/dev/portfolio")
SOURCE = RACINE / "blender" / "source"
SORTIE = RACINE / "making-of" / "phase-02" / "brut" / "essais"
HAUTEUR_AVATAR = 1.75  # m, taille de Kerem
HAUTEUR_MANTEAU = 1.20  # m, provisoire (crochet compris) : l'échelle réelle se fixe en D2
FACE = Vector((0.0, -1.0, 0.0))  # convention du prompt : le personnage regarde vers -Y


# ---------- scène ----------

COLLECTIONS_DE_TRAVAIL = {"AVATAR", "MANTEAU", "LUNETTES", "MONTRE", "SRC"}  # scène de avatar.blend


def objets_de_travail() -> list:
    """Objets de la scène de travail : les analyses d'essais ne les suppriment jamais."""
    return [o for o in bpy.data.objects if any(c.name in COLLECTIONS_DE_TRAVAIL for c in o.users_collection)]


def vider_scene() -> None:
    """Supprime les objets d'essai (tout sauf la scène de travail) et purge les données orphelines.

    Au premier arrêt (V1), la scène était vide et tout partait. Depuis l'étape D, avatar.blend est
    ouvert pendant les analyses : on ne retire que ce que l'analyse a importé ou créé.
    """
    garder = set(objets_de_travail())
    for obj in [o for o in bpy.data.objects if o not in garder]:
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)


def cacher_travail() -> dict:
    """Cache la scène de travail au rendu ; renvoie les états à remettre avec montrer_travail()."""
    etats = {o: o.hide_render for o in objets_de_travail()}
    for o in etats:
        o.hide_render = True
    return etats


def montrer_travail(etats: dict) -> None:
    for o, etat in etats.items():
        o.hide_render = etat


LUMIERES_ETUDE = (  # nom, position pour une caméra de face, puissance (W), taille (m)
    ("CLE", (-2.2, -3.0, 2.8), 650, 2.5),
    ("REMPLISSAGE", (3.0, -2.2, 1.6), 220, 3.0),
    ("CONTRE", (-1.2, 3.2, 2.6), 450, 2.0),
)


def orienter_studio(azimut: float, cible=(0.0, 0.0, 1.0)) -> None:
    """Tourne les trois lumières avec la caméra : même éclairage à l'image sous chaque angle."""
    a = math.radians(azimut)
    for nom, (x, y, z), _, _ in LUMIERES_ETUDE:
        lum = bpy.data.objects[nom]
        lum.location = (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)
        regarder(lum, cible)


def preparer_studio() -> dict:
    """Studio gris neutre : trois lumières de surface, fond gris, AgX, Eevee."""
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 32
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = 0.0  # comme au premier arrêt ; rendus.py la baisse pour l'argile claire
    sc.render.film_transparent = False
    monde = bpy.data.worlds.get("ETUDE") or bpy.data.worlds.new("ETUDE")
    monde.use_nodes = True
    fond = monde.node_tree.nodes["Background"]
    fond.inputs[0].default_value = (0.30, 0.30, 0.30, 1.0)
    fond.inputs[1].default_value = 0.8
    sc.world = monde
    for nom, pos, energie, taille in LUMIERES_ETUDE:
        lum = bpy.data.lights.new(nom, "AREA")
        lum.energy, lum.size = energie, taille
        obj = bpy.data.objects.new(nom, lum)
        sc.collection.objects.link(obj)
        obj.location = pos
        regarder(obj, (0.0, 0.0, 1.0))
    cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    argile = bpy.data.materials.get("ARGILE_TEST") or bpy.data.materials.new("ARGILE_TEST")
    argile.use_nodes = True
    bsdf = argile.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.40, 0.40, 0.40, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.65
    return {"cam": cam, "argile": argile}


def regarder(obj, cible) -> None:
    """Oriente un objet (caméra, lumière) vers un point."""
    direction = Vector(cible) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def rendre(chemin: Path, largeur: int, hauteur: int) -> None:
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = largeur, hauteur
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = str(chemin)
    bpy.ops.render.render(write_still=True)


# ---------- import et mise à l'échelle ----------

def importer(nom: str):
    """Importe un GLB et renvoie l'objet maillage principal."""
    avant = set(bpy.data.objects)
    vl = bpy.context.view_layer
    vl.active_layer_collection = vl.layer_collection  # jamais dans une collection de travail
    bpy.ops.import_scene.gltf(filepath=str(SOURCE / f"{nom}.glb"))
    maillages = [o for o in bpy.data.objects if o not in avant and o.type == "MESH"]
    return max(maillages, key=lambda o: len(o.data.vertices))


def coords_monde(obj) -> np.ndarray:
    me = obj.data
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    m = np.array(obj.matrix_world)
    return co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]


def normaliser(obj, hauteur: float, personnage: bool) -> np.ndarray:
    """Pieds à Z = 0, centré en X et Y, hauteur imposée ; demi-tour si le personnage regarde +Y.

    Le sens du regard se lit sur les chaussures : la pointe dépasse plus loin de la cheville
    que le talon.
    """
    co = coords_monde(obj)
    zmin, zmax = co[:, 2].min(), co[:, 2].max()
    centre = np.array([(co[:, 0].min() + co[:, 0].max()) / 2, (co[:, 1].min() + co[:, 1].max()) / 2, zmin])
    s = hauteur / (zmax - zmin)
    rotation = Matrix.Identity(4)
    if personnage:
        h = zmax - zmin
        cheville = co[(co[:, 2] > zmin + 0.07 * h) & (co[:, 2] < zmin + 0.10 * h), 1].mean()
        pieds = co[co[:, 2] < zmin + 0.03 * h, 1]
        if (pieds.max() - cheville) > (cheville - pieds.min()):  # pointes vers +Y
            rotation = Matrix.Rotation(math.pi, 4, "Z")
            obj["demi_tour"] = True
    obj.matrix_world = rotation @ Matrix.Scale(s, 4) @ Matrix.Translation(-Vector(centre)) @ obj.matrix_world
    bpy.context.view_layer.update()
    return coords_monde(obj)


# ---------- mesures ----------

def topologie(obj) -> dict:
    """Maillage étanche ou non, et nombre de morceaux, une fois les sommets dédoublés soudés.

    Les GLB coupent les sommets le long des coutures d'UV : sans soudure, chaque île d'UV
    passerait pour un bord ouvert.
    """
    me = obj.data
    me.calc_loop_triangles()
    tri = np.empty(len(me.loop_triangles) * 3, dtype=np.int64)
    me.loop_triangles.foreach_get("vertices", tri)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    cle = np.round(co.reshape(-1, 3) * 1e5).astype(np.int64)
    _, inv = np.unique(cle, axis=0, return_inverse=True)
    t = inv.ravel()[tri.reshape(-1, 3)]
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    n = int(inv.max()) + 1
    aretes = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1)
    cles, compte = np.unique(aretes[:, 0] * n + aretes[:, 1], return_counts=True)
    paires = np.stack([cles // n, cles % n], axis=1)
    tailles = composantes(n, paires)
    return {
        "sommets": len(me.vertices), "triangles": len(me.loop_triangles), "sommets_soudes": n,
        "aretes_de_bord": int((compte == 1).sum()), "aretes_non_manifold": int((compte > 2).sum()),
        "morceaux": len(tailles), "plus_gros_morceau_pct": round(100 * tailles[0] / n, 2),
        "petits_morceaux_moins_0_5pct": int((tailles < 0.005 * n).sum()),
    }


def composantes(n: int, paires: np.ndarray) -> np.ndarray:
    """Tailles des morceaux connexes (union par minimum, puis saut de pointeurs), triées."""
    parent = np.arange(n)
    for _ in range(500):
        pa, pb = parent[paires[:, 0]], parent[paires[:, 1]]
        if np.array_equal(pa, pb):
            break
        bas = np.minimum(pa, pb)
        np.minimum.at(parent, pa, bas)
        np.minimum.at(parent, pb, bas)
        while True:
            suivant = parent[parent]
            if np.array_equal(suivant, parent):
                break
            parent = suivant
    _, tailles = np.unique(parent, return_counts=True)
    return np.sort(tailles)[::-1]


def segments_x(co: np.ndarray, z: float, ecart_min: float = 0.008) -> list:
    """Coupe horizontale fine à la hauteur z : plages occupées le long de X (vue de face)."""
    xs = np.sort(co[np.abs(co[:, 2] - z) < 0.003, 0])
    if xs.size == 0:
        return []
    coupures = np.flatnonzero(np.diff(xs) > ecart_min)
    debuts = np.concatenate([[xs[0]], xs[coupures + 1]])
    fins = np.concatenate([xs[coupures], [xs[-1]]])
    return list(zip(debuts.tolist(), fins.tolist()))


def bras(co: np.ndarray, h: float) -> dict:
    """Écart entre chaque bras et le torse, de la main jusqu'à l'aisselle.

    aisselle_z : plus haute coupe où le bras est encore détaché du torse.
    ecart_cm : espace bras-torse à mi-hauteur entre le coude et l'aisselle (environ 0,62 h).
    """
    res = {}
    for cote, signe in (("droit", -1), ("gauche", 1)):  # le personnage regarde -Y : son bras gauche est en +X
        aisselle, ecart_mi = None, None
        for z in np.arange(0.40 * h, 0.80 * h, 0.005):
            segs = segments_x(co, z)
            torse = [s for s in segs if s[0] <= 0.0 <= s[1]]
            if not torse:
                continue
            t0, t1 = torse[0]
            cote_segs = [s for s in segs if (s[1] < t0 if signe < 0 else s[0] > t1)]
            if cote_segs:
                aisselle = float(z)
                proche = max(cote_segs, key=lambda s: s[1]) if signe < 0 else min(cote_segs, key=lambda s: s[0])
                ecart = (t0 - proche[1]) if signe < 0 else (proche[0] - t1)
                if abs(z - 0.62 * h) < 0.003:
                    ecart_mi = round(100 * ecart, 1)
        res[cote] = {"aisselle_z_rel": None if aisselle is None else round(aisselle / h, 3), "ecart_cm_a_0_62h": ecart_mi}
    return res


def nez(co: np.ndarray, h: float) -> dict:
    """Profil du visage sur l'axe du corps : avancée du nez par rapport au front et à la lèvre.

    Le personnage regarde -Y : le point le plus en avant d'une coupe a le plus petit y.
    """
    axe = co[np.abs(co[:, 0]) < 0.012]
    profil = []
    for z in np.arange(0.84 * h, 0.99 * h, 0.002):
        tranche = axe[np.abs(axe[:, 2] - z) < 0.0015]
        if tranche.size:
            profil.append((float(z), float(tranche[:, 1].min())))
    profil = np.array(profil)
    # Fenêtre large (sous les yeux, au-dessus du menton) : le nez est le point le plus en avant.
    zone_nez = profil[(profil[:, 0] > 0.85 * h) & (profil[:, 0] < 0.95 * h)]
    bout = zone_nez[np.argmin(zone_nez[:, 1])]
    front = profil[(profil[:, 0] > 0.955 * h) & (profil[:, 0] < 0.975 * h), 1].min()
    levre = profil[(profil[:, 0] > bout[0] - 0.045) & (profil[:, 0] < bout[0] - 0.025), 1].min()
    return {
        "bout_z_rel": round(bout[0] / h, 4),
        "avancee_sur_front_cm": round(100 * (front - bout[1]), 2),
        "avancee_sur_levre_cm": round(100 * (levre - bout[1]), 2),
    }


def profil_visage(co: np.ndarray, h: float) -> np.ndarray:
    """Courbe du profil sur l'axe du corps (|x| < 1,2 cm) : (z, y le plus en avant) tous les 2 mm."""
    axe = co[np.abs(co[:, 0]) < 0.012]
    points = []
    for z in np.arange(0.80 * h, 0.99 * h, 0.002):
        tranche = axe[np.abs(axe[:, 2] - z) < 0.0015]
        if tranche.size:
            points.append((float(z), float(tranche[:, 1].min())))
    return np.array(points)


def taille_nez(co: np.ndarray, h: float) -> dict:
    """Taille du nez de profil, mesurée entre la racine du nez et la base du nez.

    racine (nasion) : point le plus en retrait entre le front et le bout du nez ;
    base (subnasale) : point le plus en retrait entre le bout du nez et la lèvre ;
    longueur : écart vertical racine-base ; avancée : distance du bout à la droite racine-base ;
    surface : aire du profil qui dépasse de cette droite (cm²).
    """
    p = profil_visage(co, h)
    zone = p[(p[:, 0] > 0.85 * h) & (p[:, 0] < 0.95 * h)]
    i_bout = int(np.argmin(zone[:, 1]))
    z_bout, y_bout = zone[i_bout]
    dessus = p[(p[:, 0] > z_bout) & (p[:, 0] < z_bout + 0.07)]
    racine = dessus[np.argmax(dessus[:, 1])]
    dessous = p[(p[:, 0] < z_bout) & (p[:, 0] > z_bout - 0.035)]
    base = dessous[np.argmax(dessous[:, 1])]
    entre = p[(p[:, 0] >= base[0]) & (p[:, 0] <= racine[0])]
    # Droite racine-base, puis avancée de chaque point du profil devant cette droite.
    pente = (racine[1] - base[1]) / (racine[0] - base[0])
    y_droite = base[1] + pente * (entre[:, 0] - base[0])
    devant = np.clip(y_droite - entre[:, 1], 0, None)
    return {
        "longueur_cm": round(100 * float(racine[0] - base[0]), 2),
        "avancee_cm": round(100 * float(devant.max()), 2),
        "surface_cm2": round(1e4 * float(np.trapezoid(devant, entre[:, 0])), 2),
    }


def reperes_tete(co: np.ndarray, h: float) -> dict:
    """Repères utiles pour une greffe de tête : cou (coupe la plus étroite), largeur de la tête."""
    largeurs = []
    for z in np.arange(0.78 * h, 0.87 * h, 0.003):
        tranche = co[np.abs(co[:, 2] - z) < 0.0015]
        centre = tranche[np.abs(tranche[:, 0]) < 0.12]  # écarte les épaules et le col large
        if centre.size:
            largeurs.append((float(z), float(np.ptp(centre[:, 0])), float(np.ptp(centre[:, 1]))))
    largeurs = np.array(largeurs)
    cou = largeurs[np.argmin(largeurs[:, 1])]
    tete = co[(co[:, 2] > 0.88 * h) & (co[:, 2] < 0.97 * h)]
    return {
        "cou_z_m": round(cou[0], 3), "cou_largeur_cm": round(100 * cou[1], 1), "cou_profondeur_cm": round(100 * cou[2], 1),
        "tete_largeur_cm": round(100 * float(np.ptp(tete[:, 0])), 1),
        "tete_profondeur_cm": round(100 * float(np.ptp(tete[:, 1])), 1),
    }


def mesurer_tete(nom: str) -> dict:
    """Import rapide d'un essai d'avatar : taille du nez et repères de tête et de cou."""
    vider_scene()
    obj = importer(nom)
    co = normaliser(obj, HAUTEUR_AVATAR, True)
    res = {"essai": nom, "nez": taille_nez(co, HAUTEUR_AVATAR), "tete": reperes_tete(co, HAUTEUR_AVATAR)}
    vider_scene()
    return res


def boite(co: np.ndarray, masque: np.ndarray):
    sel = co[masque]
    return sel.min(axis=0), sel.max(axis=0)


# ---------- rendus ----------

def vues_corps(cam, dossier: Path, hauteur: float, suffixe: str) -> None:
    """Face, trois quarts (côté gauche du personnage), profil gauche, dos ; caméra orthographique."""
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 1.14 * hauteur
    cam.data.clip_end = 100
    cible = Vector((0.0, 0.0, hauteur / 2))
    for nom, angle in (("face", 0), ("troisquarts", 45), ("profil", 90), ("dos", 180)):
        a = math.radians(angle)
        cam.location = cible + 6.0 * Vector((math.sin(a), -math.cos(a), 0.0))
        regarder(cam, cible)
        rendre(dossier / f"{nom}-{suffixe}.png", 800, 900)


DEMI_CHAMP_85MM = math.atan(18 / 85)  # demi-angle de vue d'un 85 mm (capteur de 36 mm)


def demi_largeur_torse(co: np.ndarray, h: float) -> float:
    """Plus grande demi-largeur du segment central (hanches, chemise) entre 40 % et 55 % de h."""
    largeur = 0.0
    for z in np.arange(0.40 * h, 0.55 * h, 0.01):
        torse = [s for s in segments_x(co, z) if s[0] <= 0.0 <= s[1]]
        if torse:
            largeur = max(largeur, -torse[0][0], torse[0][1])
    return largeur


def gros_plans(cam, co: np.ndarray, h: float, dossier: Path, suffixe: str) -> None:
    """Visage de face et de profil (des cheveux au menton), puis chaque main de face ; 85 mm."""
    cam.data.type = "PERSP"
    cam.data.lens = 85
    haut = float(co[:, 2].max())
    tete_min, tete_max = boite(co, co[:, 2] > haut - 0.12 * h)
    # La tête stylisée, cheveux compris, fait environ 0,19 h : on la cadre en entier avec une marge.
    centre = Vector((float(tete_min[0] + tete_max[0]) / 2, float(tete_min[1] + tete_max[1]) / 2, haut - 0.095 * h))
    d = 0.5 * 0.22 * h / math.tan(DEMI_CHAMP_85MM)
    for nom, direction in (("visage-face", Vector((0, -1, 0))), ("visage-profil", Vector((1, 0, 0)))):
        cam.location = centre + d * direction
        regarder(cam, centre)
        rendre(dossier / f"{nom}-{suffixe}.png", 700, 700)
    # Mains : tout ce qui dépasse du torse et des hanches, entre 36 % et 52 % de la hauteur.
    seuil = demi_largeur_torse(co, h) + 0.01
    for nom, signe in (("main-droite", -1), ("main-gauche", 1)):
        zone = (co[:, 2] > 0.36 * h) & (co[:, 2] < 0.52 * h) & (co[:, 0] * signe > seuil)
        if zone.sum() < 50:
            continue
        mmin, mmax = boite(co, zone)
        c = Vector([float(v) for v in (mmin + mmax) / 2])
        taille = float(max(mmax - mmin)) + 0.05
        cam.location = c + (0.5 * taille / math.tan(DEMI_CHAMP_85MM)) * Vector((0, -1, 0))
        regarder(cam, c)
        rendre(dossier / f"{nom}-{suffixe}.png", 600, 600)


def analyser_essai(nom: str) -> dict:
    """Importe, mesure, rend puis supprime un essai. Renvoie et enregistre l'analyse."""
    vider_scene()
    studio = preparer_studio()
    personnage = nom.startswith("avatar")
    obj = importer(nom)
    hauteur = HAUTEUR_AVATAR if personnage else HAUTEUR_MANTEAU
    co = normaliser(obj, hauteur, personnage)
    dossier = SORTIE / nom
    dossier.mkdir(parents=True, exist_ok=True)
    images = {img.name: list(img.size) for img in bpy.data.images if img.size[0] > 0}
    analyse = {"essai": nom, "topologie": topologie(obj), "textures": images,
               "dimensions_m": [round(v, 3) for v in (co.max(axis=0) - co.min(axis=0)).tolist()]}
    if personnage:
        analyse["bras"] = bras(co, hauteur)
        analyse["nez"] = nez(co, hauteur)
    analyse["demi_tour"] = bool(obj.get("demi_tour", False))
    if personnage:
        analyse["tete"] = {"nez": taille_nez(co, hauteur), "reperes": reperes_tete(co, hauteur)}
    vl = bpy.context.view_layer
    etats = cacher_travail()
    try:
        for suffixe, matiere in (("texture", None), ("argile", studio["argile"])):
            vl.material_override = matiere
            vues_corps(studio["cam"], dossier, hauteur, suffixe)
            if personnage:
                gros_plans(studio["cam"], co, hauteur, dossier, suffixe)
    finally:
        vl.material_override = None
        montrer_travail(etats)
    (dossier / "analyse.json").write_text(json.dumps(analyse, indent=2, ensure_ascii=False), encoding="utf-8")
    vider_scene()
    return analyse


# ---------- têtes seules (bustes générés après l'arrêt V2) ----------

HAUTEUR_TETE = 0.283    # m, du bas du menton au sommet des cheveux : la tête de l'intérieur v1
Y_CENTRE_TETE = -0.012  # m, milieu avant-arrière de la tête de l'intérieur v1
# Angles des photos du visage (azimut de la caméra ; -45 = trois quarts côté droit du personnage)
ANGLES_PHOTOS = (("01-visage-face", 0), ("03-visage-trois-quarts-cote-droit", -45),
                 ("04-visage-trois-quarts-cote-gauche", 45), ("05-visage-profil-cote-droit", -90),
                 ("06-visage-profil-cote-gauche", 90))


def normaliser_tete(obj, demi_tour: bool) -> tuple[np.ndarray, dict]:
    """Buste (tête et épaules) : même taille et même place que la tête d'un avatar de 1,75 m.

    Le sommet des cheveux va à Z = 1,75 m et le menton 28,3 cm plus bas : les mesures écrites pour
    un avatar entier (nez, cou, gros plans) s'appliquent alors telles quelles.
    Menton : en descendant le profil avant depuis le bout du nez, première hauteur où le profil
    recule de plus de 19 % de la hauteur de tête (on passe sous le menton, vers le cou).
    """
    if demi_tour:
        obj.matrix_world = Matrix.Rotation(math.pi, 4, "Z") @ obj.matrix_world
        bpy.context.view_layer.update()
    co = coords_monde(obj)
    zmax = float(co[:, 2].max())
    tete_h = 0.70 * (zmax - float(co[:, 2].min()))  # première estimation : la tête fait 70 % du buste
    for _ in range(2):  # la seconde passe repart de la hauteur mesurée
        crane = co[co[:, 2] > zmax - 0.5 * tete_h]
        xc = float(crane[:, 0].min() + crane[:, 0].max()) / 2
        axe = co[np.abs(co[:, 0] - xc) < 0.035 * tete_h]
        zone_nez = axe[(axe[:, 2] < zmax - 0.45 * tete_h) & (axe[:, 2] > zmax - 0.80 * tete_h)]
        bout = zone_nez[np.argmin(zone_nez[:, 1])]
        z_menton = None
        for z in np.arange(bout[2] - 0.10 * tete_h, zmax - 1.3 * tete_h, -0.004 * tete_h):
            tranche = axe[np.abs(axe[:, 2] - z) < 0.004 * tete_h]
            if tranche.size and tranche[:, 1].min() > bout[1] + 0.19 * tete_h:
                z_menton = float(z)
                break
        if z_menton is None:
            raise ValueError("menton introuvable sur le profil du buste")
        tete_h = zmax - z_menton
    tete = co[co[:, 2] > z_menton]
    centre = Vector((xc, float(tete[:, 1].min() + tete[:, 1].max()) / 2, zmax))
    s = HAUTEUR_TETE / tete_h
    cible = Vector((0.0, Y_CENTRE_TETE, HAUTEUR_AVATAR))
    obj.matrix_world = Matrix.Translation(cible) @ Matrix.Scale(s, 4) @ Matrix.Translation(-centre) @ obj.matrix_world
    bpy.context.view_layer.update()
    co = coords_monde(obj)
    bout_m = (np.array(bout) - np.array(centre)) * s + np.array(cible)
    return co, {"echelle": round(s, 4), "bout_nez_m": [round(float(v), 4) for v in bout_m],
                "menton_z_m": round(HAUTEUR_AVATAR - HAUTEUR_TETE, 4)}


def largeur_a(co: np.ndarray, z: float) -> float:
    """Largeur de la silhouette vue de face à la hauteur z (m)."""
    tranche = co[np.abs(co[:, 2] - z) < 0.002]
    return float(np.ptp(tranche[:, 0])) if tranche.size else 0.0


def vues_tete(cam, dossier: Path, suffixe: str) -> None:
    """Buste sous 4 angles (face, trois quarts gauche, profil gauche, dos) ; caméra orthographique."""
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 0.56
    cam.data.clip_end = 100
    cible = Vector((0.0, Y_CENTRE_TETE, HAUTEUR_AVATAR - 0.20))
    for nom, angle in (("face", 0), ("troisquarts", 45), ("profil", 90), ("dos", 180)):
        a = math.radians(angle)
        cam.location = cible + 6.0 * Vector((math.sin(a), -math.cos(a), 0.0))
        regarder(cam, cible)
        rendre(dossier / f"{nom}-{suffixe}.png", 700, 700)


def vues_photos(cam, dossier: Path, z_yeux: float) -> None:
    """Mêmes angles et même cadrage que les photos du visage (voir rendus.py), fond transparent."""
    sc = bpy.context.scene
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 0.548
    cible = Vector((0.0, -0.03, z_yeux - 0.107))
    try:
        for nom, angle in ANGLES_PHOTOS:
            a = math.radians(angle)
            orienter_studio(angle, cible=(0.0, 0.0, 1.55))
            cam.location = cible + 6.0 * Vector((math.sin(a), -math.cos(a), 0.0))
            regarder(cam, cible)
            sc.render.film_transparent = True
            sc.render.image_settings.color_mode = "RGBA"
            rendre(dossier / f"photo-{nom}.png", 1024, 1024)
    finally:
        sc.render.film_transparent = False
        sc.render.image_settings.color_mode = "RGB"
        orienter_studio(0)


def analyser_tete(nom: str, demi_tour: bool = False) -> dict:
    """Importe, mesure, rend puis supprime un essai de tête seule. Renvoie et enregistre l'analyse."""
    vider_scene()
    studio = preparer_studio()
    obj = importer(nom)
    co, pose = normaliser_tete(obj, demi_tour)
    h = HAUTEUR_AVATAR
    dossier = SORTIE / nom
    dossier.mkdir(parents=True, exist_ok=True)
    z_nez, z_menton = pose["bout_nez_m"][2], pose["menton_z_m"]
    z_bouche = z_nez - 0.36 * (z_nez - z_menton)  # la bouche est à 36 % du trajet nez → menton
    analyse = {
        "essai": nom, "topologie": topologie(obj), "pose": pose,
        "textures": {img.name: list(img.size) for img in bpy.data.images if img.size[0] > 0},
        "nez": taille_nez(co, h), "reperes": reperes_tete(co, h),
        "visage": {"nez_menton_cm": round(100 * (z_nez - z_menton), 2),
                   "largeur_machoire_cm": round(100 * largeur_a(co, z_bouche), 2),
                   "rapport_machoire_sur_nez_menton": round(largeur_a(co, z_bouche) / (z_nez - z_menton), 3)},
    }
    vl = bpy.context.view_layer
    etats = cacher_travail()
    try:
        for suffixe, matiere in (("texture", None), ("argile", studio["argile"])):
            vl.material_override = matiere
            vues_tete(studio["cam"], dossier, suffixe)
            gros_plans(studio["cam"], co, h, dossier, suffixe)
        vl.material_override = None
        vues_photos(studio["cam"], dossier, HAUTEUR_AVATAR - 0.535 * HAUTEUR_TETE)
    finally:
        vl.material_override = None
        montrer_travail(etats)
    (dossier / "analyse.json").write_text(json.dumps(analyse, indent=2, ensure_ascii=False), encoding="utf-8")
    vider_scene()
    return analyse
