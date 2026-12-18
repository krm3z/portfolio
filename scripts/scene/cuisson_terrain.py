"""Texture de données du terrain seule (sans recuire l'intérieur) : met à jour blender/bake/cuisson.json.

Lancer par reconstruire.py (qui enregistre scene.blend : la couche UV_DONNEES du terrain doit y rester pour l'export).
"""

import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import cuisson  # noqa: E402


def main() -> dict:
    os.makedirs(cuisson.DOSSIER, exist_ok=True)
    infos = cuisson.donnees_terrain(bpy.data.scenes["EXTERIEUR"])
    fichier = os.path.join(cuisson.DOSSIER, "cuisson.json")
    tout = {}
    if os.path.exists(fichier):
        with open(fichier, encoding="utf-8") as f:
            tout = json.load(f)
    tout["donnees_terrain"] = infos
    with open(fichier, "w", encoding="utf-8") as f:
        json.dump(tout, f, ensure_ascii=False, indent=2)
    return infos


if __name__ == "__main__":
    __result__ = main()
