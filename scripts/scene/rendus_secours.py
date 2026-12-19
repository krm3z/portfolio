"""Phase 04 · images de secours du site (sans WebGL, mouvement réduit), en Cycles ; scene.blend n'est pas modifié.

  blender.exe --background blender/scene.blend --python scripts/scene/rendus_secours.py [-- nom1 nom2 ...]

Mêmes réglages que les rendus validés de la phase 03 (rendus_arret2.py : ciel de nuit, compositeur, poses).
Deux formats : 1 920 × 1 080 (ordinateur) et 1 080 × 1 920 (mobile). Le site les affiche en `object-fit: cover` :
pour qu'un écran de 1 440 × 900 (ou 390 × 844) retrouve le cadrage validé, on élargit le champ horizontal du
rapport des proportions (la partie rognée sur les côtés est en plus, le centre reste identique).
La chemise n'est pas retouchée ici : le facteur 0,86 de la visionneuse ramène le rendu web vers Cycles, la référence.

Sortie : making-of/phase-04/secours/brut/*.png et rendus.json (hors Git), convertis par scripts/secours-webp.mjs.
"""

import json
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import commun  # noqa: E402
import rendus_arret2 as ra  # noqa: E402
import rendus_blockout as rb  # noqa: E402

rb.SORTIE = commun.chemin("making-of", "phase-04", "secours", "brut")
ra.ECHANTILLONS = int(os.environ.get("RENDUS_ECHANTILLONS", "192"))

ORDINATEUR, MOBILE = (1920, 1080), (1080, 1920)
# Proportions pour lesquelles chaque caméra a été cadrée en phase 03 (anchors.json → camera.cadrage)
CADRAGE_ORDINATEUR, CADRAGE_MOBILE = 1440 / 900, 390 / 844

# nom de l'image → (scène, caméra, taille, pose, cadrage d'origine)
VUES = {
    "entree-still": ("EXTERIEUR", "CAM_ARRIVEE", ORDINATEUR, "assis", CADRAGE_ORDINATEUR),
    "entree-still-mobile": ("EXTERIEUR", "CAM_ARRIVEE_MOBILE", MOBILE, "assis", CADRAGE_MOBILE),
    "accueil": ("INTERIEUR", "CAM_ACCUEIL", ORDINATEUR, "assis", CADRAGE_ORDINATEUR),
    "accueil-mobile": ("INTERIEUR", "CAM_ACCUEIL_MOBILE", MOBILE, "assis", CADRAGE_MOBILE),
    "apropos": ("INTERIEUR", "CAM_APROPOS", ORDINATEUR, "assis", CADRAGE_ORDINATEUR),
    "apropos-mobile": ("INTERIEUR", "CAM_APROPOS_MOBILE", MOBILE, "assis", CADRAGE_MOBILE),
    "competences": ("INTERIEUR", "CAM_COMPETENCES", ORDINATEUR, "frappe", CADRAGE_ORDINATEUR),
    "competences-mobile": ("INTERIEUR", "CAM_COMPETENCES_MOBILE", MOBILE, "frappe", CADRAGE_MOBILE),
    "contact": ("INTERIEUR", "CAM_CONTACT", ORDINATEUR, "debout", CADRAGE_ORDINATEUR),
    "contact-mobile": ("INTERIEUR", "CAM_CONTACT_MOBILE", MOBILE, "debout", CADRAGE_MOBILE),
}


def demi_tangente_horizontale(cam: bpy.types.Camera, proportions: float) -> float:
    """tan(champ horizontal / 2) de la caméra telle qu'elle a été cadrée (proportions largeur / hauteur)."""
    demi_capteur = cam.sensor_width / 2
    if cam.sensor_fit == "HORIZONTAL" or (cam.sensor_fit == "AUTO" and proportions >= 1):
        return demi_capteur / cam.lens
    capteur_v = cam.sensor_height if cam.sensor_fit == "VERTICAL" else cam.sensor_width
    return (capteur_v / 2) / cam.lens * proportions


def elargir(camera: str, cadrage: float, taille: tuple) -> dict:
    """Élargit le champ pour que `object-fit: cover` redonne le cadrage d'origine au centre de l'image."""
    cam = bpy.data.objects[camera].data
    avant = {"lens": cam.lens, "sensor_fit": cam.sensor_fit}
    proportions = taille[0] / taille[1]
    t = demi_tangente_horizontale(cam, cadrage)
    if proportions > cadrage:  # image plus large que le cadrage : les côtés seront rognés à l'affichage
        t *= proportions / cadrage
    cam.sensor_fit = "HORIZONTAL"
    cam.lens = (cam.sensor_width / 2) / t
    return {"focale_avant": avant["lens"], "focale_rendu": round(cam.lens, 4),
            "champ_h_deg": round(math.degrees(2 * math.atan(t)), 3)}


def main() -> dict:
    os.makedirs(rb.SORTIE, exist_ok=True)
    demandes = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(VUES)
    c = commun.cotes()
    ra.preparer()
    infos = {}
    # Les poses assises d'abord : « debout » détache l'avatar de la chaise
    for nom in sorted(demandes, key=lambda n: VUES[n][3] == "debout"):
        scene, camera, taille, pose, cadrage = VUES[nom]
        sc = bpy.data.scenes[scene]
        ra.poser(pose, c)
        sc.render.resolution_x, sc.render.resolution_y = taille
        champ = elargir(camera, cadrage, taille)
        ra.ciel_par_elevation(sc, camera)
        rb.rendre(sc, camera, taille, nom)
        infos[nom] = {"camera": camera, "taille": list(taille), "echantillons": ra.ECHANTILLONS, **champ}
    chemin_json = os.path.join(rb.SORTIE, "rendus.json")
    anciens = {}
    if os.path.exists(chemin_json):
        with open(chemin_json, encoding="utf-8") as f:
            anciens = json.load(f)
    with open(chemin_json, "w", encoding="utf-8") as f:
        json.dump({**anciens, **infos}, f, ensure_ascii=False, indent=2)
    return infos


if __name__ == "__main__":
    print("RESULTAT " + json.dumps(main(), ensure_ascii=False))
