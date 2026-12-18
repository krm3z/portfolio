"""Prépare blender/scene.blend : scènes EXTERIEUR et INTERIEUR, collections, réglages de rendu communs.

Sans effet destructif sur un fichier déjà préparé : les collections existantes sont gardées.
La scène par défaut de Blender (« Scene », cube, caméra, lampe) est supprimée si elle traîne.
"""

import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import commun  # noqa: E402

COLLECTIONS = {
    "EXTERIEUR": ["CABANE", "TERRAIN", "DECOR", "GENESE", "ANCRES_EXT", "CAMERAS_EXT", "ECLAIRAGE_EXT"],
    "INTERIEUR": ["PIECE", "MOBILIER", "ANCRES_INT", "CAMERAS_INT", "ECLAIRAGE_INT", "AVATAR_TEST"],
}


def regler_rendu(sc: bpy.types.Scene) -> None:
    """Réglages communs : Eevee, AgX, exposition de la DA (0,85 dans three.js = -0,23 EV)."""
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 1440, 900
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = -0.23
    sc.render.fps = 30


def main() -> dict:
    scenes = {nom: commun.scene(nom) for nom in COLLECTIONS}
    for w in bpy.context.window_manager.windows:
        w.scene = scenes["EXTERIEUR"]
    defaut = bpy.data.scenes.get("Scene")
    if defaut is not None and defaut.name not in COLLECTIONS:
        for obj in list(defaut.collection.all_objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.scenes.remove(defaut)
    for nom, cols in COLLECTIONS.items():
        for c in cols:
            commun.collection(scenes[nom], c)
        regler_rendu(scenes[nom])
    # Chaque scène montre l'autre en contexte (même origine) ; ces collections ne sont jamais exportées.
    ext, inte = scenes["EXTERIEUR"], scenes["INTERIEUR"]
    ctx_int = commun.collection(ext, "CONTEXTE_INTERIEUR")
    for c in ("PIECE", "MOBILIER", "ECLAIRAGE_INT", "AVATAR_TEST"):
        if c not in ctx_int.children:
            ctx_int.children.link(bpy.data.collections[c])
    ctx_ext = commun.collection(inte, "CONTEXTE_EXTERIEUR")
    for c in ("CABANE", "TERRAIN", "DECOR"):
        if c not in ctx_ext.children:
            ctx_ext.children.link(bpy.data.collections[c])
    for orpheline in [c for c in bpy.data.collections if c.users == 0]:
        bpy.data.collections.remove(orpheline)
    fichier = commun.chemin("blender", "scene.blend")
    bpy.ops.wm.save_as_mainfile(filepath=fichier, relative_remap=True)
    return {"fichier": fichier, "scenes": [s.name for s in bpy.data.scenes]}


if __name__ == "__main__":
    __result__ = main()
