"""Fixture du test croisé du chemin : le calcul Python (chemin.py) sur les points de contrôle de PATH_AVATAR.

Lancer avec `py scripts/scene/fixture_chemin.py` (sans Blender) ; écrit dev/lib/fixtures/chemin-python.json, que
dev/lib/chemin.test.mjs compare au calcul JavaScript (même longueur, mêmes points à 1e-9 m près).
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import chemin  # noqa: E402

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main() -> None:
    with open(os.path.join(RACINE, "blender", "scene-cotes.json"), encoding="utf-8") as f:
        ch = json.load(f)["terrain"]["chemin"]
    # Points 3D (z fictif, variable) : le test couvre aussi la troisième coordonnée
    courbe = [[x, y, 0.05 * i] for i, (x, y) in enumerate(chemin.catmull_rom(ch["points"]))]
    sortie = chemin.reechantillonner(courbe, ch["pasEchantillon"])
    fixture = {"note": "généré par scripts/scene/fixture_chemin.py", "pas": ch["pasEchantillon"], "entree": courbe,
               "longueur": chemin.longueur(courbe), "sortie": sortie, "duree_s": chemin.duree_marche(chemin.longueur(sortie))}
    with open(os.path.join(RACINE, "dev", "lib", "fixtures", "chemin-python.json"), "w", encoding="utf-8") as f:
        json.dump(fixture, f)
        f.write("\n")
    print(f"{len(courbe)} points en entrée, {len(sortie)} en sortie, {fixture['longueur']:.3f} m")


if __name__ == "__main__":
    main()
