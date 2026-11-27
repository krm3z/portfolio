"""Phase 02 · D8 : rendus de contrôle et face-à-face avec les photos (exécuté DANS Blender).

Depuis le serveur MCP de Blender :
    exec(open(r"C:/dev/portfolio/scripts/avatar/blender/rendus.py", encoding="utf-8").read())
    rendus_controle()                          # D8 : face, trois quarts, profil, dos → blender/renders/
    rendus_face_a_face(x_tete, z_yeux)         # angles des photos, fond transparent → brut/etape-d/

Le studio tourne avec la caméra : chaque vue reçoit le même éclairage à l'image
(clé à gauche, débouchage à droite, liseré ambre derrière à gauche).
"""

import math
from pathlib import Path

import bpy
from mathutils import Vector

RACINE = Path(r"C:/dev/portfolio")
RENDUS = RACINE / "blender" / "renders"
BRUT = RACINE / "making-of" / "phase-02" / "brut" / "etape-d"
FOND_GRIS = 0.30  # monde gris neutre (linéaire)
# Exposition : à 0, la peau (#C9C6C0, soit 201) sortait à 221 au front ; -0,35 la ramène vers 200.
EXPOSITION = -0.35

# Positions données pour une caméra de face (azimut 0, caméra en -Y) ; le personnage regarde -Y.
LUMIERES = (  # nom, position (m), puissance (W), taille (m), couleur linéaire
    ("CLE", (-2.2, -3.0, 2.8), 650, (2.5, 2.5), (1.0, 1.0, 1.0)),
    ("DEBOUCHAGE", (3.0, -2.2, 1.6), 220, (3.0, 3.0), (1.0, 1.0, 1.0)),
    # Liseré : plus derrière et plus fort qu'au premier essai (900 W, de côté), qui ne se voyait pas.
    ("LISERE_AMBRE", (-1.2, 1.6, 1.9), 2500, (0.35, 1.6), (0.888, 0.366, 0.042)),  # #F2A33A
)
# D8 : azimut de la caméra en degrés (0 = de face ; 90 = caméra en +X, côté gauche du personnage)
VUES_CONTROLE = (("face", 0), ("trois-quarts", 45), ("profil", 90), ("dos", 180))


def nettoyer_studio() -> None:
    """Supprime lumières et caméras : un seul jeu à la fois (sinon l'image se surexpose)."""
    for o in [o for o in bpy.data.objects if o.type in {"LIGHT", "CAMERA"}]:
        bpy.data.objects.remove(o, do_unlink=True)
    for donnees in (bpy.data.lights, bpy.data.cameras):
        for d in [d for d in donnees if d.users == 0]:
            donnees.remove(d)


def regarder(obj, cible) -> None:
    direction = Vector(cible) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def tourner(pos: tuple, azimut: float) -> tuple:
    a = math.radians(azimut)
    x, y, z = pos
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)


def studio(azimut: float, cible: tuple = (0.0, 0.0, 1.0), lisere: bool = True) -> None:
    """Studio gris (Eevee, AgX) tourné avec la caméra, liseré ambre en option."""
    nettoyer_studio()
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 64
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = EXPOSITION
    monde = bpy.data.worlds.get("ETUDE") or bpy.data.worlds.new("ETUDE")
    monde.use_nodes = True
    fond = monde.node_tree.nodes["Background"]
    fond.inputs[0].default_value = (FOND_GRIS, FOND_GRIS, FOND_GRIS, 1.0)
    fond.inputs[1].default_value = 0.8
    sc.world = monde
    for nom, pos, energie, (sx, sy), couleur in LUMIERES:
        if nom == "LISERE_AMBRE" and not lisere:
            continue
        lum = bpy.data.lights.new(nom, "AREA")
        lum.shape = "RECTANGLE"
        lum.size, lum.size_y = sx, sy
        lum.energy = energie
        lum.color = couleur
        obj = bpy.data.objects.new(nom, lum)
        sc.collection.objects.link(obj)
        obj.location = tourner(pos, azimut)
        regarder(obj, cible)


def camera(azimut: float, cible: tuple, distance: float, focale: float = 85.0, ortho: float | None = None):
    sc = bpy.context.scene
    cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM"))
    sc.collection.objects.link(cam)
    a = math.radians(azimut)
    cam.location = (cible[0] + math.sin(a) * distance, cible[1] - math.cos(a) * distance, cible[2])
    regarder(cam, cible)
    if ortho:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho
    else:
        cam.data.lens = focale
    cam.data.clip_end = 50.0
    sc.camera = cam
    return cam


def rendre(chemin: Path, largeur: int, hauteur: int, transparent: bool = False) -> Path:
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = largeur, hauteur
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = transparent
    reglages = sc.render.image_settings
    if chemin.suffix == ".webp":
        reglages.file_format = "WEBP"
        reglages.quality = 90
    else:
        reglages.file_format = "PNG"
        reglages.color_depth = "8"
    reglages.color_mode = "RGBA" if transparent else "RGB"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(chemin)
    bpy.ops.render.render(write_still=True)
    return chemin


def visibles(collections: tuple) -> None:
    """N'affiche au rendu que les collections demandées (SRC reste toujours caché)."""
    for col in bpy.data.collections:
        montre = col.name in collections
        for o in col.objects:
            o.hide_render = not montre


# ---------- D8 ----------

def rendus_controle(prefixe: str = "avatar-interieur", x_tete: float = 0.0, z_yeux: float = 1.587,
                    y_tete: float = -0.03, lisere: bool = True) -> list:
    """Corps entier sous 4 angles, puis portraits (face, trois quarts, profil), 1024 × 1024.

    lisere=False : lumière blanche seule, pour juger les couleurs. Le liseré ambre éclaire aussi le
    dessus des surfaces sombres (cheveux, chaussures) et les faisait paraître châtain ou marron.
    """
    sorties = []
    for nom, az in VUES_CONTROLE:
        studio(az, cible=(0.0, 0.0, 1.0), lisere=lisere)
        camera(az, (0.0, 0.0, 0.88), 4.9)
        sorties.append(rendre(RENDUS / f"{prefixe}-{nom}.webp", 1024, 1024))
    for nom, az in VUES_CONTROLE[:3]:
        studio(az, cible=(0.0, 0.0, 1.55), lisere=lisere)
        camera(az, (x_tete, y_tete, z_yeux - 0.02), 1.0)
        sorties.append(rendre(RENDUS / f"{prefixe}-portrait-{nom}.webp", 1024, 1024))
    return [str(s) for s in sorties]


def gros_plans_tete(dossier: Path, x_tete: float, z_yeux: float, azimuts=(0, 45, 90), y_tete: float = -0.03) -> list:
    """Contrôle des lunettes : tête en gros plan (visible sur 30 cm environ), sans liseré.

    La caméra vise le centre de la tête (y_tete), pas l'axe du corps : de profil, viser y = 0
    coupait le visage.
    """
    sorties = []
    for az in azimuts:
        studio(az, cible=(0.0, 0.0, 1.55), lisere=False)
        camera(az, (x_tete, y_tete, z_yeux), 0.72)
        sorties.append(rendre(dossier / f"tete-{az:+04d}.png", 900, 900))
    return [str(s) for s in sorties]


def zooms_controle(dossier: Path, z_yeux: float, suffixe: str = "") -> list:
    """Contrôle des corrections du visage : yeux, nuque (des deux côtés) et dessous du menton, de très près."""
    sorties = []
    studio(0, cible=(0.0, 0.0, 1.55), lisere=False)
    camera(0, (0.0, -0.09, z_yeux), 0.45)
    sorties.append(rendre(dossier / f"yeux{suffixe}.png", 1000, 460))
    for az in (150, -150):
        studio(az, cible=(0.0, 0.0, 1.55), lisere=False)
        camera(az, (0.0, 0.02, 1.52), 0.5)
        sorties.append(rendre(dossier / f"nuque{az:+04d}{suffixe}.png", 700, 600))
    studio(20, cible=(0.0, 0.0, 1.55), lisere=False)
    cam = camera(20, (0.0, -0.06, 1.47), 0.5)
    cam.location.z = 1.33  # vu d'en dessous
    regarder(cam, (0.0, -0.06, 1.47))
    sorties.append(rendre(dossier / f"menton{suffixe}.png", 700, 600))
    return [str(s) for s in sorties]


# ---------- face-à-face avec les photos ----------

# Angles des photos (azimut de la caméra) : 03 = trois quarts côté droit (caméra vers -X), etc.
VUES_PHOTOS = (
    ("01-visage-face", 0, "tete"), ("02-visage-face-sourire", 0, "tete"),
    ("03-visage-trois-quarts-cote-droit", -45, "tete"), ("04-visage-trois-quarts-cote-gauche", 45, "tete"),
    ("05-visage-profil-cote-droit", -90, "tete"), ("06-visage-profil-cote-gauche", 90, "tete"),
    ("07-corps-face", 0, "corps"), ("08-corps-dos", 180, "corps"),
    ("09-corps-profil-cote-gauche", 90, "corps"), ("10-corps-profil-cote-droit", -90, "corps"),
)


def rendus_face_a_face(x_tete: float, z_yeux: float, dossier: Path = BRUT / "face-a-face") -> list:
    """Avatar sous les angles des photos, fond transparent (le fond #D9D9D9 se pose au montage).

    Photos du visage : cadrage relevé sur la photo 01 (tête, cheveux compris, sur 52 % de la hauteur,
    yeux à 30 % du haut), caméra orthographique. Photos du corps : cadrées ensuite comme les photos
    préparées (boîte du sujet, marge de 8 %), dans scripts/avatar/face-a-face.py.
    """
    sorties = []
    for nom, az, cadre in VUES_PHOTOS:
        if cadre == "tete":
            studio(az, cible=(0.0, 0.0, 1.55), lisere=False)
            camera(az, (x_tete, -0.03, z_yeux - 0.107), 1.6, ortho=0.548)
        else:
            studio(az, cible=(0.0, 0.0, 1.0), lisere=False)
            camera(az, (0.0, 0.0, 0.875), 6.0, ortho=1.95)
        sorties.append(str(rendre(dossier / f"avatar-{nom}.png", 1024, 1024, transparent=True)))
    return sorties
