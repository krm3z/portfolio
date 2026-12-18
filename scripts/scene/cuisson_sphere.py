"""Sphère de contrôle seule (sans recuire l'intérieur) : met à jour blender/bake/cuisson.json → sphere_controle.

Lancer par reconstruire.py (qui enregistre scene.blend : la sphère et sa matière cuite y sont refaites).
"""

import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import cuisson  # noqa: E402


def main() -> dict:
    os.makedirs(cuisson.DOSSIER, exist_ok=True)
    infos = cuisson.sphere_8bits(cuisson.sphere_controle(bpy.data.scenes["INTERIEUR"]))
    fichier = os.path.join(cuisson.DOSSIER, "cuisson.json")
    with open(fichier, encoding="utf-8") as f:
        tout = json.load(f)
    tout["sphere_controle"] = infos
    with open(fichier, "w", encoding="utf-8") as f:
        json.dump(tout, f, ensure_ascii=False, indent=2)
    return infos


if __name__ == "__main__":
    __result__ = main()
