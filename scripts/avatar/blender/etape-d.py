"""Phase 02 · étape D (D1 à D7) : de l'essai généré au modèle propre en argile (exécuté DANS Blender).

Depuis le serveur MCP de Blender :
    exec(open(r"C:/dev/portfolio/scripts/avatar/blender/etape-d.py", encoding="utf-8").read())

Ordre : preparer_source() → decimer() → uv_et_bakes() → (scripts/avatar/texture-grise.py, hors
Blender) → appliquer_argile(). Les fonctions de mesure et d'import viennent de essais.py.
Les GLB de blender/source/ font foi : la collection SRC (1,5 million de faces) n'est pas
enregistrée dans avatar.blend, le script la réimporte en 2 s.
"""

import math
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

exec(open(r"C:/dev/portfolio/scripts/avatar/blender/essais.py", encoding="utf-8").read())

BAKE = RACINE / "blender" / "bake"  # bakes intermédiaires (hors Git)
TEXTURES = RACINE / "blender" / "textures"  # textures finales (dans Git)
CIBLES_TRIANGLES = {"avatar": (22000, 28000), "manteau": (3000, 5000)}


def collection(nom: str):
    """Renvoie la collection, créée et rattachée à la scène si besoin."""
    col = bpy.data.collections.get(nom)
    if col is None:
        col = bpy.data.collections.new(nom)
        bpy.context.scene.collection.children.link(col)
    return col


def ranger(obj, nom_collection: str) -> None:
    for col in list(obj.users_collection):
        col.objects.unlink(obj)
    collection(nom_collection).objects.link(obj)


def activer(obj) -> None:
    bpy.ops.object.mode_set(mode="OBJECT") if bpy.context.object and bpy.context.object.mode != "OBJECT" else None
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def preparer_source(essai: str, nom: str, hauteur: float, personnage: bool):
    """D1-D2 : import dans SRC, échelle, pieds à Z = 0 (avatar), face vers -Y, transformations appliquées."""
    obj = importer(essai)
    normaliser(obj, hauteur, personnage)
    activer(obj)
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.name = f"SRC_{nom}"
    ranger(obj, "SRC")
    return obj


def copie_propre(src, nom: str, collection_nom: str):
    """D3 : copie de travail, sommets doublés soudés (0,1 mm), normales recalculées.

    Les UV sont stockées par coin de face : la soudure ne les abîme pas.
    """
    obj = src.copy()
    obj.data = src.data.copy()
    obj.name = nom
    collection(collection_nom).objects.link(obj)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    avant = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.materials.clear()
    return obj, avant - len(obj.data.vertices)


def groupe_tete(obj, z_cou: float) -> None:
    """Groupe de sommets protégé : toute la tête (au-dessus du cou), poids 1."""
    co = np.empty(len(obj.data.vertices) * 3)
    obj.data.vertices.foreach_get("co", co)
    indices = np.flatnonzero(co.reshape(-1, 3)[:, 2] > z_cou).tolist()
    groupe = obj.vertex_groups.new(name="TETE_PROTEGEE")
    groupe.add(indices, 1.0, "REPLACE")


def triangles(obj) -> int:
    obj.data.calc_loop_triangles()
    return len(obj.data.loop_triangles)


def reduire(obj, cible: int, groupe_protege: str | None = None) -> int:
    """Une passe de décimation par fusion d'arêtes (quadrique) vers la cible.

    Dans Blender, un sommet de poids 1 se décime librement et un sommet de poids 0 est protégé :
    on inverse donc le groupe pour protéger la tête (poids 1 dans TETE_PROTEGEE).
    """
    activer(obj)
    for _ in range(4):
        actuel = triangles(obj)
        if abs(actuel - cible) / cible < 0.05:
            break
        mod = obj.modifiers.new("DECIMATION", "DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = min(1.0, cible / actuel)
        mod.use_collapse_triangulate = True
        if groupe_protege:
            mod.vertex_group = groupe_protege
            mod.invert_vertex_group = True
            mod.vertex_group_factor = 1.0
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return triangles(obj)


def decimer(obj, premiere_passe: int, cible: int, groupe_protege: str) -> int:
    """D4 en deux passes : réduction uniforme, puis réduction du corps seul, tête protégée.

    Une seule passe avec protection gèle la tête à sa densité d'origine ; deux passes donnent
    une répartition prévisible (la tête garde sa part de la première passe).
    """
    reduire(obj, premiere_passe)
    n = reduire(obj, cible, groupe_protege)
    activer(obj)
    bpy.ops.object.shade_smooth()
    if "NORMALES" not in obj.modifiers:
        wn = obj.modifiers.new("NORMALES", "WEIGHTED_NORMAL")
        wn.keep_sharp = True
    return n


def repartition(obj, z_cou: float) -> dict:
    """Triangles au-dessus et au-dessous du cou, et hauteur du modèle (contrôle de la décimation)."""
    co = np.empty(len(obj.data.vertices) * 3)
    obj.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    obj.data.calc_loop_triangles()
    tri = np.empty(len(obj.data.loop_triangles) * 3, dtype=np.int64)
    obj.data.loop_triangles.foreach_get("vertices", tri)
    z_tri = co[tri.reshape(-1, 3)][:, :, 2].mean(axis=1)
    return {"triangles": int(z_tri.size), "tete": int((z_tri > z_cou).sum()), "hauteur_m": round(float(np.ptp(co[:, 2])), 4)}


def image_bake(nom: str, cote: int, donnees: bool):
    img = bpy.data.images.get(nom) or bpy.data.images.new(nom, cote, cote, alpha=False, float_buffer=False)
    img.colorspace_settings.name = "Non-Color" if donnees else "sRGB"
    return img


def materiau_bake(obj, img):
    """Matériau provisoire avec un nœud image actif : c'est là que Cycles écrit le bake."""
    mat = bpy.data.materials.new(f"BAKE_{obj.name}")
    mat.use_nodes = True
    noeud = mat.node_tree.nodes.new("ShaderNodeTexImage")
    noeud.image = img
    mat.node_tree.nodes.active = noeud
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return mat, noeud


def uv_smart(obj, marge: float = 0.01) -> None:
    activer(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=marge)
    bpy.ops.object.mode_set(mode="OBJECT")


def uv_tete_prioritaire(obj, z_cou: float, facteur: float = 2.5, marge: float = 0.004) -> dict:
    """Nouvelles UV (Smart UV Project) en deux projections, tête puis corps, puis la tête agrandie.

    Une seule projection donne au visage une toute petite place dans la texture de 1024 px :
    les sourcils et les yeux s'y perdent. Ici, la densité des îles est d'abord égalisée, puis
    les îles de la tête sont agrandies (facteur 2,5 en largeur, environ 6 en surface) avant le
    rangement : le visage reçoit plusieurs fois plus de pixels.
    """
    activer(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bm = bmesh.from_edit_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    tete = [f.calc_center_median().z > z_cou for f in bm.faces]
    for groupe in (True, False):  # deux projections séparées : aucune île ne passe le cou
        for f, est_tete in zip(bm.faces, tete):
            f.select_set(est_tete == groupe)
        bmesh.update_edit_mesh(obj.data)
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=marge)
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bm = bmesh.from_edit_mesh(obj.data)
    couche = bm.loops.layers.uv.active
    for f, est_tete in zip(bm.faces, tete):
        if est_tete:
            for boucle in f.loops:
                boucle[couche].uv = (boucle[couche].uv - Vector((0.5, 0.5))) * facteur + Vector((0.5, 0.5))
    bmesh.update_edit_mesh(obj.data)
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin=marge)
    # Part de la texture occupée par la tête (aire UV), pour le journal
    bm = bmesh.from_edit_mesh(obj.data)
    couche = bm.loops.layers.uv.active

    def aire(f):
        uv = [boucle[couche].uv for boucle in f.loops]
        return abs(sum(uv[i].x * uv[i - 1].y - uv[i - 1].x * uv[i].y for i in range(len(uv)))) / 2

    aires = [aire(f) for f in bm.faces]
    part_tete = sum(a for a, t in zip(aires, tete) if t) / max(sum(aires), 1e-9)
    bpy.ops.object.mode_set(mode="OBJECT")
    return {"part_tete_pct": round(100 * part_tete, 1), "faces_tete": sum(tete)}


def groupe_importance(obj, centres: list, rayon: float = 0.016, fondu: float = 0.012,
                      nom: str = "uv_importance") -> None:
    """Groupe de sommets pour le dépliage : poids 1 près des centres donnés (les yeux), 0 ailleurs.

    Le dépliage « Minimum Stretch » donne plus de place dans la texture aux sommets de poids fort.
    """
    ancien = obj.vertex_groups.get(nom)
    if ancien:
        obj.vertex_groups.remove(ancien)
    groupe = obj.vertex_groups.new(name=nom)
    points = [Vector(c) for c in centres]
    for v in obj.data.vertices:
        distance = min((v.co - p).length for p in points)
        groupe.add([v.index], 1.0 - min(max((distance - rayon) / fondu, 0.0), 1.0), "REPLACE")


def uv_visage_continu(obj, z_cou: float, z_menton: float, y_avant: float = -0.035, facteur_tete: float = 2.5,
                      facteur_visage: float = 1.3, marge: float = 0.002, z_haut: float | None = None,
                      yeux: list | None = None) -> dict:
    """Nouvelles UV : le visage d'un seul tenant, le reste de la tête et le corps en Smart UV Project.

    Remplace uv_tete_prioritaire() : sur le visage, Smart UV Project faisait des dizaines de petites
    îles (yeux, nez, bouche) éparpillées dans la texture, et chaque bord d'île laissait un éclat clair
    à la cuisson. Tout ce qui est devant les tempes (y < y_avant), du dessous du menton au front,
    est donc déplié d'un seul tenant, puis la tête est agrandie, le visage un peu plus encore.
    La couture du bas passe sous le menton, invisible de face.

    Dépliage « Minimum Stretch » : il répartit la texture de façon égale sur le visage (la méthode
    Angle Based serrait le centre : 1 mm par texel sur les yeux, 2 mm au pire). Avec `yeux` (centres
    des deux yeux), les yeux reçoivent en plus une part plus grande : 0,5 mm par texel.
    `marge` : écart entre deux îles, en part de la texture (0,002 = 2 px à 1024).
    """
    if yeux:
        groupe_importance(obj, yeux)  # en mode objet : un groupe ne se remplit pas en mode édition
    activer(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bm = bmesh.from_edit_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    centres = [f.calc_center_median() for f in bm.faces]
    # z_haut : le visage s'arrête au-dessus des sourcils. Avec toute la chevelure de devant, le dépliage
    # écrasait l'île par endroits (1,7 mm par texel en médiane, d'où des bords de cheveux en escalier).
    plafond = z_haut if z_haut is not None else float("inf")
    visage = [z_menton - 0.005 < c.z < plafond and c.y < y_avant for c in centres]
    tete = [v or c.z > z_cou for v, c in zip(visage, centres)]
    reste_tete = [t and not v for t, v in zip(tete, visage)]
    for nom, masque in (("visage", visage), ("reste_tete", reste_tete), ("corps", [not t for t in tete])):
        for f, m in zip(bm.faces, masque):
            f.select_set(m)
        bmesh.update_edit_mesh(obj.data)
        if nom == "visage":
            bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", margin=marge, iterations=30, use_weights=bool(yeux),
                              weight_group="uv_importance", weight_factor=1.0)
        else:  # deux projections séparées : aucune île ne passe le cou
            bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=marge)
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bm = bmesh.from_edit_mesh(obj.data)
    couche = bm.loops.layers.uv.active
    for f, t, v in zip(bm.faces, tete, visage):
        if t:
            k = facteur_tete * (facteur_visage if v else 1.0)
            for boucle in f.loops:
                boucle[couche].uv = (boucle[couche].uv - Vector((0.5, 0.5))) * k + Vector((0.5, 0.5))
    bmesh.update_edit_mesh(obj.data)
    # Marge « FRACTION » : l'écart est exactement `marge`. Avec la méthode par défaut (« SCALED »), il
    # dépendait de l'échelle des îles : les 700 petites îles des cheveux et des mains se rangeaient
    # très loin les unes des autres et 26 % seulement de la texture servait (45 % maintenant).
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=marge)
    # Parts de la texture (aire UV) : tête et visage, pour le journal
    bm = bmesh.from_edit_mesh(obj.data)
    couche = bm.loops.layers.uv.active

    def aire(f):
        uv = [boucle[couche].uv for boucle in f.loops]
        return abs(sum(uv[i].x * uv[i - 1].y - uv[i - 1].x * uv[i].y for i in range(len(uv)))) / 2

    aires = [aire(f) for f in bm.faces]
    total = max(sum(aires), 1e-9)
    bpy.ops.object.mode_set(mode="OBJECT")
    if yeux:  # le groupe n'a servi qu'au dépliage : il ne part pas dans l'export
        obj.vertex_groups.remove(obj.vertex_groups["uv_importance"])
    return {"texture_utilisee_pct": round(100 * total, 1),
            "part_tete_pct": round(100 * sum(a for a, t in zip(aires, tete) if t) / total, 1),
            "part_visage_pct": round(100 * sum(a for a, v in zip(aires, visage) if v) / total, 1),
            "faces_tete": sum(tete), "faces_visage": sum(visage)}


def regler_cycles(echantillons: int) -> None:
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"  # sans toucher aux préférences de Kerem (choix de la carte graphique)
    sc.cycles.samples = echantillons
    sc.render.bake.margin = 16
    sc.render.bake.use_clear = True


def bake_couleur(src, bas, cote: int, nom: str, extrusion: float = 0.008, portee: float = 0.02) -> Path:
    """Couleur de l'essai généré, transférée sur les nouvelles UV (sans lumière : passe couleur seule).

    Rayons courts (départ à 8 mm, portée 2 cm) : plus longs, ils tombent sur la paupière ou le
    fond de l'orbite au lieu de l'œil, d'où des taches sombres aux coins des yeux.
    """
    regler_cycles(16)  # 16 échantillons : les bords nets (cheveux, sourcils) sont adoucis au lieu de faire des marches
    img = image_bake(f"{nom}_couleur", cote, donnees=False)
    materiau_bake(bas, img)
    bpy.ops.object.select_all(action="DESELECT")
    # Une source, ou plusieurs (corps et tête greffée) : le rayon prend la surface la plus proche.
    for source in (src if isinstance(src, (list, tuple)) else [src]):
        source.hide_set(False)
        source.hide_render = False
        source.select_set(True)
    bas.select_set(True)
    bpy.context.view_layer.objects.active = bas
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, use_selected_to_active=True,
                        cage_extrusion=extrusion, max_ray_distance=portee, margin=16)
    return enregistrer(img, BAKE / f"{nom}-couleur.png")


def bake_position(bas, cote: int, nom: str) -> tuple[Path, list]:
    """Position de chaque texel (x, y, z ramenés entre 0 et 1) : sert à repérer les zones par hauteur."""
    regler_cycles(1)
    co = np.empty(len(bas.data.vertices) * 3)
    bas.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    mini, maxi = co.min(axis=0), co.max(axis=0)
    # Image en flottant : en 8 bits, la hauteur n'est connue qu'à 7 mm près, trop peu pour peindre
    # un iris ou une moustache d'après la position des texels.
    img = bpy.data.images.get(f"{nom}_position_f") or bpy.data.images.new(
        f"{nom}_position_f", cote, cote, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    mat, noeud_img = materiau_bake(bas, img)
    arbre = mat.node_tree
    geo = arbre.nodes.new("ShaderNodeNewGeometry")
    # (position - mini) / (maxi - mini) : deux nœuds de calcul vectoriel
    moins = arbre.nodes.new("ShaderNodeVectorMath")
    moins.operation = "SUBTRACT"
    moins.inputs[1].default_value = mini.tolist()
    divise = arbre.nodes.new("ShaderNodeVectorMath")
    divise.operation = "DIVIDE"
    divise.inputs[1].default_value = (maxi - mini).tolist()
    emission = arbre.nodes.new("ShaderNodeEmission")
    sortie = arbre.nodes["Material Output"]
    arbre.links.new(geo.outputs["Position"], moins.inputs[0])
    arbre.links.new(moins.outputs["Vector"], divise.inputs[0])
    arbre.links.new(divise.outputs["Vector"], emission.inputs["Color"])
    arbre.links.new(emission.outputs["Emission"], sortie.inputs["Surface"])
    arbre.nodes.active = noeud_img
    activer(bas)
    bpy.ops.object.bake(type="EMIT", use_selected_to_active=False, margin=16)
    px = np.empty(cote * cote * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    # Lignes retournées : Blender range les pixels de bas en haut, les PNG de haut en bas.
    np.save(BAKE / f"{nom}-position.npy", px.reshape(cote, cote, 4)[::-1, :, :3].copy())
    return enregistrer(img, BAKE / f"{nom}-position.png"), [mini.tolist(), maxi.tolist()]


def bake_ao(bas, cote: int, nom: str, distance: float = 0.1, echantillons: int = 128) -> Path:
    """D6 : occlusion ambiante du modèle décimé (Cycles, 128 échantillons, 0,1 m)."""
    regler_cycles(echantillons)
    bpy.context.scene.world.light_settings.distance = distance
    img = image_bake(f"{nom}_ao", cote, donnees=True)
    materiau_bake(bas, img)
    activer(bas)
    bpy.ops.object.bake(type="AO", use_selected_to_active=False, margin=16)
    return enregistrer(img, BAKE / f"{nom}-ao.png")


def enregistrer(img, chemin: Path) -> Path:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    img.filepath_raw = str(chemin)
    img.file_format = "PNG"
    img.save()
    return chemin


def appliquer_argile(obj, nom_mat: str, couleur: Path, rugosite: Path | None, rugosite_fixe: float,
                     speculaire: float = 0.3):
    """D7 : Principled BSDF, couleur = texture grise avec l'AO, rugosité (texture ou valeur), spéculaire 0,3."""
    mat = bpy.data.materials.get(nom_mat) or bpy.data.materials.new(nom_mat)
    mat.use_nodes = True
    arbre = mat.node_tree
    arbre.nodes.clear()
    bsdf = arbre.nodes.new("ShaderNodeBsdfPrincipled")
    sortie = arbre.nodes.new("ShaderNodeOutputMaterial")
    arbre.links.new(bsdf.outputs["BSDF"], sortie.inputs["Surface"])
    tex = arbre.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(couleur), check_existing=True)
    tex.image.colorspace_settings.name = "sRGB"
    arbre.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if rugosite:
        tex_r = arbre.nodes.new("ShaderNodeTexImage")
        tex_r.image = bpy.data.images.load(str(rugosite), check_existing=True)
        tex_r.image.colorspace_settings.name = "Non-Color"
        arbre.links.new(tex_r.outputs["Color"], bsdf.inputs["Roughness"])
    else:
        bsdf.inputs["Roughness"].default_value = rugosite_fixe
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Specular IOR Level"].default_value = speculaire
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return mat
