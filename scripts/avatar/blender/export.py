"""Phase 02 · D9 : export des deux avatars pour Mixamo, puis contrôle par réimport (exécuté DANS Blender).

Depuis le serveur MCP de Blender :
    exec(open(r"C:/dev/portfolio/scripts/avatar/blender/export.py", encoding="utf-8").read())
    exporter_maillage_seul(bpy.data.objects["AVATAR_interieur"], EXPORT / "mixamo-interieur.fbx", "avatar_interieur")
    verifier_scene_vide(EXPORT / "mixamo-interieur.fbx", bpy.data.objects["AVATAR_interieur"])

Prompt (D9) : FBX, transformations appliquées, échelle 1.0, textures intégrées ; sans lunettes ni
montre (elles s'attachent à l'os de la tête et à l'avant-bras après le rig, en F1). Le personnage
regarde -Y dans Blender : avec les axes par défaut de l'export (avant -Z, haut Y), il regarde la
caméra dans Mixamo.
"""

from pathlib import Path

import bmesh
import bpy
import numpy as np

EXPORT = Path(r"C:/dev/portfolio/blender/export")  # hors Git : exports intermédiaires (décision 4 du plan)


def exporter_mixamo(obj, chemin: Path) -> dict:
    """Le seul maillage de l'avatar, avec sa texture grise intégrée au fichier."""
    if any(abs(v) > 1e-6 for v in (obj.location[:] + obj.rotation_euler[:])) or tuple(obj.scale) != (1.0, 1.0, 1.0):
        raise ValueError(f"{obj.name} : transformations non appliquées")
    bpy.ops.object.select_all(action="DESELECT")
    obj.hide_set(False)
    obj.hide_viewport = False
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    chemin.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.fbx(
        filepath=str(chemin), use_selection=True, object_types={"MESH"},
        global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE",
        axis_forward="-Z", axis_up="Y", use_mesh_modifiers=True, mesh_smooth_type="FACE",
        use_custom_props=False, add_leaf_bones=False, bake_anim=False,
        path_mode="COPY", embed_textures=True)
    return {"fichier": str(chemin), "mo": round(chemin.stat().st_size / 1e6, 2)}


def verifier_fbx(chemin: Path, source) -> dict:
    """Réimport dans la scène, comparaison avec la source, puis suppression de ce qui a été importé.

    Critère de fin de D9 : le fichier se réimporte proprement. Les sommets réimportés doivent tomber
    sur ceux de la source (même place, même orientation : le personnage regarde toujours -Y).
    """
    co_source = np.array([source.matrix_world @ v.co for v in source.data.vertices])
    avant = set(bpy.data.objects)
    images_avant = set(bpy.data.images)
    bpy.ops.import_scene.fbx(filepath=str(chemin), use_custom_normals=True)
    nouveaux = [o for o in bpy.data.objects if o not in avant]
    mesures = {}
    for o in nouveaux:
        if o.type != "MESH":
            continue
        co = np.array([o.matrix_world @ v.co for v in o.data.vertices])
        o.data.calc_loop_triangles()
        mesures[o.name] = {
            "triangles": len(o.data.loop_triangles), "hauteur_m": round(float(np.ptp(co[:, 2])), 4),
            "pieds_z_m": round(float(co[:, 2].min()), 4), "uv": len(o.data.uv_layers),
            "normales_perso": o.data.has_custom_normals,
            "images": sorted({n.image.name for m in o.data.materials if m and m.node_tree
                              for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}),
            "ecart_max_m": (round(float(np.abs(np.sort(co, axis=0) - np.sort(co_source, axis=0)).max()), 6)
                            if len(co) == len(co_source) else "nombre de sommets différent"),
            "bout_du_nez": _bout_du_nez(co).round(4).tolist(), "bout_du_nez_source": _bout_du_nez(co_source).round(4).tolist()}
    for o in nouveaux:
        bpy.data.objects.remove(o, do_unlink=True)
    for img in [i for i in bpy.data.images if i not in images_avant]:
        bpy.data.images.remove(img)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    return mesures


MOTS_SQUELETTE = ("LimbNode", "Skeleton", "Deformer", "Cluster", "BindPose", "Null")


def copie_maillage_seul(obj, nom: str):
    """Copie de l'avatar réduite à son maillage : modificateurs appliqués (normales comprises),
    sans groupe de sommets, sans clé de forme, sans propriété perso. Origine aux pieds (0, 0, 0)."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    me.name = nom
    bm = bmesh.new()
    bm.from_mesh(me)
    for couche in list(bm.verts.layers.deform):  # poids des anciens groupes de sommets
        bm.verts.layers.deform.remove(couche)
    bm.to_mesh(me)
    bm.free()
    copie = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(copie)
    if me.shape_keys:
        copie.shape_key_clear()
    return copie


def exporter_maillage_seul(obj, chemin: Path, nom: str) -> dict:
    """FBX pour l'Auto-Rigger de Mixamo : un seul objet maillage, rien d'autre (refus du 26/11/2026)."""
    copie = copie_maillage_seul(obj, nom)
    try:
        res = exporter_mixamo(copie, chemin)
        res["normales_perso"] = copie.data.has_custom_normals
    finally:
        me = copie.data
        bpy.data.objects.remove(copie, do_unlink=True)
        bpy.data.meshes.remove(me)
    octets = chemin.read_bytes()
    res["noeuds_squelette"] = {m: octets.count(m.encode()) for m in MOTS_SQUELETTE}
    return res


def exporter_obj_zip(obj, dossier: Path, nom: str) -> Path:
    """Secours : OBJ + MTL + textures dans un zip (Mixamo accepte .zip). Un OBJ ne peut pas porter de squelette."""
    import shutil
    import zipfile
    copie = copie_maillage_seul(obj, nom)
    travail = dossier / f"{nom}-obj"
    if travail.exists():
        shutil.rmtree(travail)
    travail.mkdir(parents=True)
    try:
        bpy.ops.object.select_all(action="DESELECT")
        copie.select_set(True)
        bpy.context.view_layer.objects.active = copie
        bpy.ops.wm.obj_export(filepath=str(travail / f"{nom}.obj"), export_selected_objects=True,
                              forward_axis="NEGATIVE_Z", up_axis="Y", global_scale=1.0, apply_modifiers=True,
                              export_uv=True, export_normals=True, export_materials=True, path_mode="COPY",
                              export_vertex_groups=False, export_triangulated_mesh=True)
    finally:
        me = copie.data
        bpy.data.objects.remove(copie, do_unlink=True)
        bpy.data.meshes.remove(me)
    archive = dossier / f"{nom}-obj.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for f in travail.iterdir():
            z.write(f, f.name)
    shutil.rmtree(travail)
    return archive


def exporter_nu(obj, dossier: Path, cle: str) -> dict:
    """Test du 26/11/2026 : maillage seul, sans matériau ni texture, en OBJ (sans .mtl) et en FBX.

    Mixamo refusait les fichiers texturés (FBX et OBJ zippé) avec le même message. Les UV ne
    changent pas : la texture se réapplique à l'étape F.
    """
    copie = copie_maillage_seul(obj, f"avatar_{cle}")
    copie.data.materials.clear()
    res = {}
    try:
        bpy.ops.object.select_all(action="DESELECT")
        copie.select_set(True)
        bpy.context.view_layer.objects.active = copie
        chemin_obj = dossier / f"mixamo-{cle}-nu.obj"
        bpy.ops.wm.obj_export(filepath=str(chemin_obj), export_selected_objects=True,
                              forward_axis="NEGATIVE_Z", up_axis="Y", global_scale=1.0, apply_modifiers=True,
                              export_uv=True, export_normals=True, export_materials=False,
                              export_vertex_groups=False, export_triangulated_mesh=True)
        chemin_fbx = dossier / f"mixamo-{cle}-nu.fbx"
        bpy.ops.export_scene.fbx(
            filepath=str(chemin_fbx), use_selection=True, object_types={"MESH"},
            global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
            axis_forward="-Z", axis_up="Y", use_mesh_modifiers=True, mesh_smooth_type="FACE",
            use_custom_props=False, add_leaf_bones=False, bake_anim=False,
            path_mode="AUTO", embed_textures=False)
        for chemin in (chemin_obj, chemin_fbx):
            res[chemin.name] = round(chemin.stat().st_size / 1e6, 2)
        res["mtl_present"] = chemin_obj.with_suffix(".mtl").exists()
        octets = chemin_fbx.read_bytes()
        res["fbx_mots"] = {m: octets.count(m.encode()) for m in MOTS_SQUELETTE + ("Material", "Texture", "Video")}
    finally:
        me = copie.data
        bpy.data.objects.remove(copie, do_unlink=True)
        bpy.data.meshes.remove(me)
    return res


def verifier_scene_vide(chemin: Path, source) -> dict:
    """Réimport dans une scène vide : liste de tout ce qui arrive (types d'objets, groupes de sommets,
    clés de forme, modificateurs), sommets comparés à la source, puis la scène est supprimée."""
    co_source = np.array([source.matrix_world @ v.co for v in source.data.vertices])
    fenetre = bpy.context.window
    ancienne = fenetre.scene
    vide = bpy.data.scenes.new("VERIF_IMPORT")
    fenetre.scene = vide
    images_avant = set(bpy.data.images)
    try:
        if chemin.suffix == ".fbx":
            bpy.ops.import_scene.fbx(filepath=str(chemin), use_custom_normals=True)
        else:
            bpy.ops.wm.obj_import(filepath=str(chemin), forward_axis="NEGATIVE_Z", up_axis="Y")
        objets = list(vide.objects)
        res = {"objets": [(o.name, o.type) for o in objets]}
        for o in objets:
            if o.type != "MESH":
                continue
            co = np.array([o.matrix_world @ v.co for v in o.data.vertices])
            o.data.calc_loop_triangles()
            res.update({"triangles": len(o.data.loop_triangles), "materiaux": len([m for m in o.data.materials if m]),
                        "uv": len(o.data.uv_layers), "normales_perso": o.data.has_custom_normals,
                        "groupes_de_sommets": len(o.vertex_groups), "cles_de_forme": bool(o.data.shape_keys),
                        "modificateurs": [m.type for m in o.modifiers], "parent": o.parent.name if o.parent else None,
                        "hauteur_m": round(float(np.ptp(co[:, 2])), 4), "pieds_z_m": round(float(co[:, 2].min()), 4),
                        "origine": [round(v, 4) for v in o.matrix_world.translation],
                        "bout_du_nez": _bout_du_nez(co).round(4).tolist(),
                        "ecart_max_m": (round(float(np.abs(np.sort(co, axis=0) - np.sort(co_source, axis=0)).max()), 5)
                                        if len(co) == len(co_source) else f"{len(co)} sommets contre {len(co_source)}")})
    finally:
        for o in list(vide.objects):
            donnees = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if donnees and donnees.users == 0 and isinstance(donnees, bpy.types.Mesh):
                bpy.data.meshes.remove(donnees)
        fenetre.scene = ancienne
        bpy.data.scenes.remove(vide)
        for img in [i for i in bpy.data.images if i not in images_avant]:
            bpy.data.images.remove(img)
        bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    return res


def _bout_du_nez(co: np.ndarray) -> np.ndarray:
    """Point le plus en avant (plus petit y) sur l'axe du visage, au-dessus de 1,5 m."""
    tete = co[(np.abs(co[:, 0]) < 0.01) & (co[:, 2] > 1.5)]
    return tete[np.argmin(tete[:, 1])]
