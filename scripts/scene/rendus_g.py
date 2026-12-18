"""Rendus de fin d'étape G (extérieur détaillé), en Cycles ; le fichier n'est pas modifié.

  blender.exe --background blender/scene.blend --python scripts/scene/rendus_g.py [-- nom1 nom2 ...]

GENESE, ARRIVEE (bureau et mobile) et un gros plan de la façade et du perron (caméra de rendu CAM_FACADE,
scene-cotes.json → camerasRendu). Ciel et brouillard : ciel.py. Sortie : making-of/phase-03/etape-g/brut/*.png.
"""

import json
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
import ciel  # noqa: E402
import commun  # noqa: E402
import rendus_arret2 as ra  # noqa: E402
import rendus_blockout as rb  # noqa: E402

rb.SORTIE = commun.chemin("making-of", "phase-03", "etape-g", "brut")
ra.ECHANTILLONS = 192

# nom du rendu → (caméra, taille)
VUES = {
    "g-genese": ("CAM_GENESE", rb.BUREAU),
    "g-arrivee": ("CAM_ARRIVEE", rb.BUREAU),
    "g-arrivee-mobile": ("CAM_ARRIVEE_MOBILE", rb.MOBILE),
    "g-facade": ("CAM_FACADE", rb.BUREAU),
}


def camera_rendu(sc: bpy.types.Scene, nom: str, reglage: dict) -> None:
    """Caméra provisoire (non enregistrée) pour un rendu fixe qui n'est pas une ancre du site."""
    donnees = bpy.data.cameras.new(nom)
    donnees.lens = reglage["focale"]
    donnees.sensor_fit, donnees.sensor_width = "HORIZONTAL", 36.0
    donnees.clip_start, donnees.clip_end = 0.05, 2000.0
    cam = bpy.data.objects.new(nom, donnees)
    cam.location = Vector(reglage["position"])
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector(reglage["cible"]) - cam.location).normalized().to_track_quat("-Z", "Y")
    sc.collection.objects.link(cam)


def main() -> dict:
    os.makedirs(rb.SORTIE, exist_ok=True)
    demandes = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(VUES)
    c = commun.cotes()
    nuit = rb.ambiance_nuit()
    ra.preparer()
    sc = bpy.data.scenes["EXTERIEUR"]
    ciel.monde(nuit, c["ciel"])
    ciel.compositeur(sc, nuit, c["ciel"])
    camera_rendu(sc, "CAM_FACADE", c["camerasRendu"]["CAM_FACADE"])
    rb.poser_avatar(frappe=False)  # assis à son bureau, vu à travers la vitre
    infos = {}
    for nom in demandes:
        camera, taille = VUES[nom]
        rb.rendre(sc, camera, taille, nom)
        infos[nom] = {"camera": camera, "taille": list(taille), "echantillons": ra.ECHANTILLONS}
    with open(os.path.join(rb.SORTIE, "rendus.json"), "w", encoding="utf-8") as f:
        json.dump(infos, f, ensure_ascii=False, indent=2)
    return infos


if __name__ == "__main__":
    print("RESULTAT " + json.dumps(main(), ensure_ascii=False))
