"""Rendus de fin d'étape H (intérieur détaillé), en vraie lumière Cycles ; le fichier n'est pas modifié.

  blender.exe --background blender/scene.blend --python scripts/scene/rendus_h.py [-- nom1 nom2 ...]

ACCUEIL, À PROPOS, COMPÉTENCES et CONTACT A, chacun à 1 440 × 900 et en mobile (390 × 844 rendu en 2×).
Mêmes réglages que l'arrêt 2 (rendus_arret2.py : ciel de nuit, compositeur, poses de l'avatar), pour comparer.
Sortie : making-of/phase-03/etape-h/brut/*.png et rendus.json (position du visage en pixels).
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import commun  # noqa: E402
import rendus_arret2 as ra  # noqa: E402
import rendus_blockout as rb  # noqa: E402

rb.SORTIE = commun.chemin("making-of", "phase-03", "etape-h", "brut")
ra.ECHANTILLONS = int(os.environ.get("RENDUS_ECHANTILLONS", "192"))

# nom du rendu → (scène, caméra, taille, pose) ; CONTACT A : debout près de la porte, il fait coucou
ra.VUES = {
    "h-accueil": ("INTERIEUR", "CAM_ACCUEIL", rb.BUREAU, "assis"),
    "h-accueil-mobile": ("INTERIEUR", "CAM_ACCUEIL_MOBILE", rb.MOBILE, "assis"),
    "h-apropos": ("INTERIEUR", "CAM_APROPOS", rb.BUREAU, "assis"),
    "h-apropos-mobile": ("INTERIEUR", "CAM_APROPOS_MOBILE", rb.MOBILE, "assis"),
    "h-competences": ("INTERIEUR", "CAM_COMPETENCES", rb.BUREAU, "frappe"),
    "h-competences-mobile": ("INTERIEUR", "CAM_COMPETENCES_MOBILE", rb.MOBILE, "frappe"),
    "h-contact": ("INTERIEUR", "CAM_CONTACT", rb.BUREAU, "debout"),
    "h-contact-mobile": ("INTERIEUR", "CAM_CONTACT_MOBILE", rb.MOBILE, "debout"),
}


if __name__ == "__main__":
    print("RESULTAT " + json.dumps(ra.main(), ensure_ascii=False))
