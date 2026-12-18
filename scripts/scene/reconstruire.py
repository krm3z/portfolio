"""Rejoue des scripts de construction sur blender/scene.blend, puis enregistre. Sans fenêtre :

  blender.exe --background blender/scene.blend --python scripts/scene/reconstruire.py -- terrain decor ancres avatar_test

Chaque nom est un script de scripts/scene/ ; ils s'exécutent dans l'ordre donné. Le résultat de chacun est imprimé
sur une ligne « RESULTAT <script> <json> » pour être lu par la console.
"""

import json
import os
import runpy
import sys

import bpy

DOSSIER = os.path.dirname(__file__)


def main() -> None:
    noms = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for nom in noms:
        for module in ("commun", "chemin", "materiaux_exterieur", "mobilier"):
            sys.modules.pop(module, None)
        resultat = runpy.run_path(os.path.join(DOSSIER, nom + ".py"), run_name="__main__").get("__result__")
        print(f"RESULTAT {nom} {json.dumps(resultat, ensure_ascii=False, default=str)}")
    bpy.ops.wm.save_mainfile()


if __name__ == "__main__":
    main()
