"""Phase 02 · F6 : export glTF binaire des deux avatars et du manteau (exécuté DANS Blender, sur avatar.blend).

Depuis le serveur MCP de Blender :
    exec(open(r"C:/dev/portfolio/scripts/avatar/blender/export-glb.py", encoding="utf-8").read())
    exporter_tout()

Sorties brutes dans blender/export/ (hors Git) ; scripts/avatar-optimiser.mjs les optimise ensuite vers
public/models/. Réglages du prompt (F6) : +Y en haut, modificateurs appliqués, skinning, un clip par
action (ici par piste NLA, voir etape-f.py), 30 images par seconde, animations optimisées, pas de morph.
"""

from pathlib import Path

import bpy
import numpy as np

RACINE = Path(r"C:/dev/portfolio")
EXPORT = RACINE / "blender" / "export"
AVATARS = {
    "avatar": {"objets": ("RIG_interieur", "AVATAR_interieur", "LUNETTES", "MONTRE")},
    "avatar-coat": {"objets": ("RIG_exterieur", "AVATAR_exterieur", "LUNETTES_500")},
}


def selectionner(noms: tuple) -> None:
    bpy.ops.object.mode_set(mode="OBJECT") if bpy.context.object and bpy.context.object.mode != "OBJECT" else None
    bpy.ops.object.select_all(action="DESELECT")
    for n in noms:
        o = bpy.data.objects[n]
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = bpy.data.objects[noms[0]]


def exporter_gltf(chemin: Path, animations: bool) -> None:
    bpy.ops.export_scene.gltf(
        filepath=str(chemin), export_format="GLB", use_selection=True,
        export_yup=True, export_apply=True, export_texcoords=True, export_normals=True, export_tangents=False,
        export_materials="EXPORT", export_image_format="AUTO", export_cameras=False, export_lights=False,
        export_extras=False, export_skins=animations, export_morph=False,
        export_animations=animations, export_animation_mode="NLA_TRACKS", export_force_sampling=True,
        export_frame_step=1, export_optimize_animation_size=True, export_anim_single_armature=True,
        export_reset_pose_bones=True)


def exporter_avatar(nom: str) -> dict:
    """Un avatar : armature, maillage, accessoires ; chaque piste NLA devient un clip."""
    objets = AVATARS[nom]["objets"]
    arm = bpy.data.objects[objets[0]]
    ad = arm.animation_data
    ad.action = None
    for piste in ad.nla_tracks:  # l'export prend chaque piste à part ; aucune n'est coupée
        piste.mute = False
    try:
        selectionner(objets)
        chemin = EXPORT / f"{nom}.glb"
        exporter_gltf(chemin, True)
    finally:
        for piste in ad.nla_tracks:
            piste.mute = True
    return {"fichier": str(chemin), "ko": round(chemin.stat().st_size / 1024, 1), "clips": [p.name for p in ad.nla_tracks]}


def crochet(obj) -> np.ndarray:
    """Point le plus haut du cintre (le bout du crochet)."""
    co = np.array([obj.matrix_world @ v.co for v in obj.data.vertices])
    return co[np.argmax(co[:, 2])]


def exporter_manteau() -> dict:
    """coat.glb : le manteau seul, statique, origine au bout du crochet (posé sur ANCHOR_COAT en phase 03)."""
    obj = bpy.data.objects["MANTEAU_cintre"]
    bout = crochet(obj)
    monde = obj.matrix_world.copy()
    from mathutils import Matrix, Vector
    local = monde.inverted() @ Vector(bout)
    obj.data.transform(Matrix.Translation(-local))  # origine au crochet (le maillage est déplacé pour de bon)
    obj.matrix_world = Matrix.Identity(4)
    try:
        selectionner(("MANTEAU_cintre",))
        chemin = EXPORT / "coat.glb"
        exporter_gltf(chemin, False)
    finally:
        obj.matrix_world = monde @ Matrix.Translation(local)  # même place, même rotation et échelle
    return {"fichier": str(chemin), "ko": round(chemin.stat().st_size / 1024, 1), "crochet": [round(float(x), 3) for x in bout]}


def exporter_tout() -> dict:
    EXPORT.mkdir(parents=True, exist_ok=True)
    res = {nom: exporter_avatar(nom) for nom in AVATARS}
    res["coat"] = exporter_manteau()
    return res
