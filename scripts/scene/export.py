"""Export du site (étape J) ; scene.blend n'est pas enregistré (les matières sont remplacées en mémoire seulement) :

  blender.exe --background blender/scene.blend --python scripts/scene/export.py

Sorties brutes (hors Git), optimisées ensuite par scripts/scene-optimiser.mjs :
- blender/export/exterior.glb : cabane, terrain, décor (rochers et sapins en doubles liés : un maillage par modèle),
  genèse (CABANE_FILAIRE en lignes, CABANE_POINTS en points), PATH_AVATAR (lignes) et ancres de l'extérieur.
- blender/export/interior.glb : pièce cuite (atlas, sommets, émissifs), chaise éclairée par le site et ancres de
  l'intérieur ; ANCHOR_SEAT reste l'enfant de CHAISE_PIVOT (le siège tourne avec la chaise). La façade vue de
  l'intérieur (vitre, menuiseries, porte) vient de exterior.glb.
- blender/export/sphere-controle.glb : la sphère de contrôle cuite, pour la visionneuse seulement (pas dans le site).
- blender/anchors.json (dans Git) : chaque ancre en coordonnées Blender et glTF, caméras (focale, champs de vision,
  mise au point), chemin de l'avatar (points glTF, longueur, durée).

Matières de l'extérieur : les arbres de nœuds de Blender (mélanges, masques, bruits) ne passent pas dans le glTF.
Chaque matière est réécrite en Principled simple : photo grise (déjà à l'albédo de la nuit tombée, voir
scripts/scene-textures.mjs), carte de normales, rugosité fixe. Ce que le site recalcule est noté en extras :
albédo de la nuit, masque de neige des sapins et des montagnes (COLOR_0), neige sur le dessus des rochers. La texture
de données du terrain est ajoutée par scene-optimiser.mjs (emplacement d'occlusion, TEXCOORD_1).
"""

import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Quaternion, Vector

sys.path.insert(0, os.path.dirname(__file__))
import commun  # noqa: E402
import cuisson  # noqa: E402
import materiaux  # noqa: E402
import materiaux_exterieur  # noqa: E402
import mobilier  # noqa: E402

SORTIE = commun.chemin("blender", "export")
FICHIER_ANCRES = commun.chemin("blender", "anchors.json")
COLLECTIONS_EXT = ("CABANE", "TERRAIN", "DECOR", "GENESE", "ANCRES_EXT")
COLLECTIONS_INT = ("PIECE", "MOBILIER", "ANCRES_INT")
EMISSIFS_INT = ["ECRAN_DALLE", "LAMPE_ABAT_JOUR", "FEU", "BRAISES"]
ECLAIRES_INT = ["CHAISE_BASE", "CHAISE_PIVOT", "PLAN_OMBRE_CHAISE"]
CADRAGE = {"bureau": (1440, 900), "mobile": (390, 844)}  # rapports largeur / hauteur des captures (règle de travail 3)
TUILE_NEIGE_TERRAIN = 3.0  # m : la carte de normales de la neige se répète tous les 3 m sur le terrain
YEUX_AU_DESSUS_DE_L_ASSISE = 0.76  # m : yeux de l'avatar assis au-dessus du dessus de l'assise (pose sitIdle, à 2 cm près)


# ---------------------------------------------------------------- matières de l'extérieur

def principled_glb(nom: str) -> tuple:
    """Vide la matière et rend (arbre, BSDF) : Principled seul relié à la sortie."""
    mat = bpy.data.materials[nom]
    nt = mat.node_tree
    nt.nodes.clear()
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
    return nt, bsdf


def photo(nt, bsdf, image_couleur, prefixe: str, normale: float, echelle: float | None = None) -> None:
    """Couleur (si donnée) et carte de normales sur UVMap ; `echelle` répète les deux (KHR_texture_transform)."""
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UVMap"
    vecteur = uv.outputs["UV"]
    if echelle is not None:
        mapping = nt.nodes.new("ShaderNodeMapping")
        mapping.inputs["Scale"].default_value = (echelle, echelle, 1.0)
        nt.links.new(vecteur, mapping.inputs["Vector"])
        vecteur = mapping.outputs["Vector"]
    if image_couleur is not None:
        couleur = nt.nodes.new("ShaderNodeTexImage")
        couleur.image = image_couleur
        nt.links.new(vecteur, couleur.inputs["Vector"])
        nt.links.new(couleur.outputs["Color"], bsdf.inputs["Base Color"])
    carte = nt.nodes.new("ShaderNodeTexImage")
    carte.image = commun.image(f"{prefixe}-normale.jpg", donnees=True)
    relief = nt.nodes.new("ShaderNodeNormalMap")
    relief.inputs["Strength"].default_value = normale
    relief.uv_map = "UVMap"
    nt.links.new(vecteur, carte.inputs["Vector"])
    nt.links.new(carte.outputs["Color"], relief.inputs["Color"])
    nt.links.new(relief.outputs["Normal"], bsdf.inputs["Normal"])


def neige_adoucie(contraste: float) -> bpy.types.Image:
    """neige-couleur.jpg avec `contraste` de son écart à la moyenne (comme MAT_NEIGE dans Blender), en PNG."""
    source = commun.image("neige-couleur.jpg")
    l, h = source.size
    px = np.empty(l * h * 4, dtype=np.float32)
    source.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    moyenne = px[:, :3].mean(axis=0)
    px[:, :3] = moyenne + contraste * (px[:, :3] - moyenne)
    img = bpy.data.images.get("neige-couleur-douce") or bpy.data.images.new("neige-couleur-douce", l, h, alpha=False)
    img.pixels.foreach_set(px.ravel())
    dossier = os.path.join(SORTIE, "textures")
    os.makedirs(dossier, exist_ok=True)
    img.filepath_raw = os.path.join(dossier, "neige-couleur-douce.png")
    img.file_format = "PNG"
    img.save()
    return img


def matieres_exterieur(c: dict) -> dict:
    """Réécrit les matières de l'extérieur pour le glTF. Renvoie {matière: résumé} pour le rapport."""
    m = c["materiaux"]
    faites = {}
    # Photos grises : (préfixe, rugosité moyenne, force de la normale, métal) ; la rugosité moyenne remplace la
    # carte (dans Blender, la carte est ramenée dans [rugosité min ; 1])
    photos = {nom: (p, (r + 1) / 2, n, 0.0) for nom, (p, _, r, n) in materiaux.TEXTUREES.items()
              if nom in ("MAT_BOIS_EXTERIEUR", "MAT_PIERRE", "MAT_NEIGE")}
    photos |= {nom: (p, (r + 1) / 2, n, metal) for nom, (p, r, n, metal) in materiaux_exterieur.MODELES.items()}
    for nom, (prefixe, rugosite, normale, metal) in photos.items():
        nt, bsdf = principled_glb(nom)
        image = (neige_adoucie(materiaux_exterieur.CONTRASTE_NEIGE["MAT_NEIGE"]) if nom == "MAT_NEIGE"
                 else commun.image(f"{prefixe}-couleur.jpg"))
        photo(nt, bsdf, image, prefixe, normale)
        bsdf.inputs["Roughness"].default_value = rugosite
        bsdf.inputs["Metallic"].default_value = metal
        mat = bpy.data.materials[nom]
        mat["albedo_nuit"] = m.get(nom, m["MAT_ROCHE"] if nom.startswith(("MAT_ROCHER", "MAT_BLOC")) else None) or "photo"
        if nom.startswith(("MAT_ROCHER", "MAT_BLOC")):
            mat["neige_dessus_cos"] = materiaux_exterieur.NEIGE_SUR_ROCHERS  # neige sur les faces qui montent à plus de ~52°
            mat["albedo_neige"] = m["MAT_NEIGE"]
        faites[nom] = f"photo {prefixe}, rugosité {rugosite:.2f}"
    # Terrain : albédo de la neige, normales de la neige répétées tous les 3 m ; données ajoutées par l'optimiseur
    nt, bsdf = principled_glb("MAT_TERRAIN")
    bsdf.inputs["Base Color"].default_value = commun.lineaire(m["MAT_NEIGE"])
    bsdf.inputs["Roughness"].default_value = 0.95
    photo(nt, bsdf, None, "neige", 0.22, 1 / TUILE_NEIGE_TERRAIN)
    terrain = bpy.data.materials["MAT_TERRAIN"]
    terrain["albedo_nuit"], terrain["albedo_roche"] = m["MAT_NEIGE"], m["MAT_ROCHE"]
    terrain["donnees"] = "occlusion (TEXCOORD_1) : R occlusion, G roche, B chemin tassé, A variation"
    faites["MAT_TERRAIN"] = "neige unie + normales (3 m) + texture de données"
    # Sapins et montagnes : COLOR_0 = masque de neige (0 sombre, 1 neige), recoloré par le site
    for nom, sombre in (("MAT_SAPIN", m["MAT_SAPIN"]), ("MAT_MONTAGNES", m["MAT_ROCHE"])):
        _, bsdf = principled_glb(nom)
        bsdf.inputs["Base Color"].default_value = commun.lineaire(m["MAT_NEIGE"])
        bsdf.inputs["Roughness"].default_value = 0.95
        mat = bpy.data.materials[nom]
        mat["albedo_sombre"], mat["albedo_neige"], mat["couleur_sommets"] = sombre, m["MAT_NEIGE"], "COLOR_0 = masque de neige"
        faites[nom] = "masque de neige en COLOR_0"
    # Vitre : ambre émissif vu de dehors (le site la rend claire vue de dedans). Dans Cycles, l'Alpha de la vitre
    # (0,18) mélange toute la matière, émission comprise, avec du transparent : l'émission propre de la vitre vaut
    # force de la face extérieure × alpha. Le reste de la fenêtre, c'est l'intérieur vu à travers ; le site le
    # remplacera par une image floue (étape L). Avec l'émission × 5 de ambiance.json, la vitre opaque du glTF sortait
    # crème dans la visionneuse.
    alpha = next(n for n in bpy.data.materials["MAT_VITRE"].node_tree.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled").inputs["Alpha"].default_value
    force = c["eclairage"]["vitre"]["emissionFace"] * alpha
    nt, bsdf = principled_glb("MAT_VITRE")
    bsdf.inputs["Base Color"].default_value = commun.lineaire(m["MAT_VITRE"])
    bsdf.inputs["Roughness"].default_value = 0.04
    bsdf.inputs["Emission Color"].default_value = commun.lineaire(m["EMI_AMBRE"])
    bsdf.inputs["Emission Strength"].default_value = force
    faites["MAT_VITRE"] = f"ambre émissif {force:.2f} (face extérieure {c['eclairage']['vitre']['emissionFace']} × alpha {alpha:.2f})"
    return faites


def neige_rasante() -> str:
    """LUM_LUNE_RASANTE n'éclaire que la neige du toit et de la cheminée (liaison de lumière de Blender). three.js n'a
    pas de liaison : ces objets reçoivent une copie de MAT_NEIGE, MAT_NEIGE_RASANTE, à laquelle le site ajoute cette
    lumière dans le shader (réglages dans anchors.json → eclairage)."""
    lumiere = bpy.data.objects["LUM_LUNE_RASANTE"]
    recepteurs = list(lumiere.light_linking.receiver_collection.all_objects)
    base = bpy.data.materials["MAT_NEIGE"]
    mat = base.copy()
    mat.name = "MAT_NEIGE_RASANTE"
    mat["lune_rasante"] = "LUM_LUNE_RASANTE (anchors.json → eclairage.lumieres) : à ajouter dans le shader"
    for o in recepteurs:
        if o.data.users > 1:
            raise RuntimeError(f"{o.name} partage son maillage : la copie de matière toucherait d'autres objets")
        for slot in o.material_slots:
            if slot.material == base:
                slot.material = mat
    return ", ".join(sorted(o.name for o in recepteurs))


def couleurs_de_sommets_exterieur(objets: list) -> None:
    """COLOR_0 seulement là où il sert (masque NEIGE) : MASQUE du terrain et couleurs des scans retirés."""
    for o in objets:
        if o.type != "MESH":
            continue
        attrs = o.data.color_attributes
        for a in [a for a in attrs if a.name != "NEIGE"]:
            attrs.remove(a)
        if "NEIGE" in attrs:
            attrs.active_color = attrs["NEIGE"]


# ---------------------------------------------------------------- matières de l'intérieur (cuites)

def remplacer(noms: list, mat: bpy.types.Material, garder_uv: str | None) -> None:
    """Une seule matière par objet ; garder_uv devient la seule couche d'UV (None : aucune)."""
    for nom in noms:
        me = bpy.data.objects[nom].data
        for couche in [c for c in me.uv_layers if c.name != garder_uv]:
            me.uv_layers.remove(couche)
        me.materials.clear()
        me.materials.append(mat)


def matieres_interieur() -> None:
    remplacer(cuisson.OBJETS_ATLAS, bpy.data.materials["MAT_CUISSON_INTERIEUR"], "UV_CUISSON")
    remplacer(cuisson.OBJETS_DETAIL, bpy.data.materials["MAT_CUISSON_DETAIL"], "UV_CUISSON")  # pierre (étape L2)
    remplacer(cuisson.OBJETS_SOMMETS, bpy.data.materials["MAT_CUISSON_SOMMETS"], None)
    for nom in cuisson.OBJETS_SOMMETS:
        couleurs = bpy.data.objects[nom].data.color_attributes
        couleurs.active_color = couleurs["CUISSON"]
    remplacer([cuisson.SPHERE["nom"]], bpy.data.materials["MAT_CUISSON_SPHERE"], "UVMap")


def extras_feu(c: dict) -> dict:
    """Flammes et braises : glTF ne porte pas leurs nœuds (bruit, attribut CHALEUR, Layer Weight). L'exporteur en fait une
    émission blanche × 3 opaque (EMI_FEU) et une lueur uniforme (EMI_BRAISES). On écrit leurs réglages dans les extras
    (userData dans three.js) ; le site rejoue les nœuds de mobilier.matiere_feu et matiere_braises dans un shader."""
    m, e = c["materiaux"], c["eclairage"]
    ambre = [round(v, 5) for v in commun.lineaire(m["EMI_AMBRE"])[:3]]
    clair = [round(v, 5) for v in commun.melange_lineaire(m["EMI_AMBRE"], "#EDEDEA", 0.5)[:3]]
    feu = {**mobilier.FLAMMES, "ambre": ambre, "clair": clair, "force": float(e["flammes"])}
    braises = {**mobilier.BRAISES, "ambre": ambre, "force": float(e["braises"])}
    bpy.data.materials["EMI_FEU"]["feu"] = feu  # CHALEUR : COLOR_1 à l'export, remis en COLOR_0 par scene-optimiser.mjs
    bpy.data.materials["EMI_BRAISES"]["braises"] = braises
    return {"EMI_FEU": feu, "EMI_BRAISES": braises}


# ---------------------------------------------------------------- export

def exporter(sc: bpy.types.Scene, objets: list, fichier: str) -> dict:
    vl = sc.view_layers[0]
    vl.update()
    for o in vl.objects:
        if o is not None:
            o.select_set(False, view_layer=vl)
    for o in objets:
        o.hide_set(False, view_layer=vl)
        o.hide_viewport = False
        o.select_set(True, view_layer=vl)
    actif = next(o for o in objets if o.type == "MESH")
    vl.objects.active = actif
    chemin_glb = os.path.join(SORTIE, fichier)
    with bpy.context.temp_override(scene=sc, view_layer=vl, active_object=actif, selected_objects=objets):
        bpy.ops.export_scene.gltf(filepath=chemin_glb, export_format="GLB", use_selection=True, use_active_scene=True,
                                  export_yup=True, export_apply=True, export_texcoords=True, export_normals=True,
                                  export_vertex_color="ACTIVE", export_materials="EXPORT", export_image_format="AUTO",
                                  use_mesh_edges=True, use_mesh_vertices=True,
                                  export_cameras=False, export_lights=False, export_extras=True, export_animations=False,
                                  export_skins=False, export_morph=False)
    return {"fichier": os.path.relpath(chemin_glb, commun.RACINE).replace("\\", "/"), "octets": os.path.getsize(chemin_glb),
            "objets": len(objets), "triangles": commun.triangles(objets)}


def objets_de(noms_collections, exclus=()) -> list:
    vus, liste = set(), []
    for nom in noms_collections:
        for o in bpy.data.collections[nom].all_objects:
            if o.name not in vus and o.name not in exclus and o.type in ("MESH", "EMPTY"):
                vus.add(o.name)
                liste.append(o)
    return liste


# ---------------------------------------------------------------- ancres

def arrondi(v, n: int = 6):
    """Arrondit un nombre ou chaque nombre d'une liste."""
    if isinstance(v, (int, float)):
        return round(float(v), n)
    return [round(float(x), n) for x in v]


def position_gltf(p) -> list:
    """(x, y, z) de Blender = (x, z, -y) en glTF (dev/lib/repere.mjs → positionVersGltf)."""
    return arrondi((p[0], p[2], -p[1]))


def quaternion_gltf(q: Quaternion) -> dict:
    """Même conversion que dev/lib/repere.mjs → quaternionVersGltf ; ordre {x, y, z, w} de three.js."""
    return {k: round(float(v), 6) for k, v in (("x", q.x), ("y", q.z), ("z", -q.y), ("w", q.w))}


def quaternion_camera_gltf(q: Quaternion) -> dict:
    """Caméra three.js qui voit ce que voit l'Empty (dev/lib/repere.mjs → quaternionCameraGltf) : -90° autour de X."""
    g = quaternion_gltf(q)
    qg = Quaternion((g["w"], g["x"], g["y"], g["z"])) @ Quaternion((math.sqrt(0.5), -math.sqrt(0.5), 0.0, 0.0))
    return {k: round(float(v), 6) for k, v in (("x", qg.x), ("y", qg.y), ("z", qg.z), ("w", qg.w))}


def proprietes(o: bpy.types.Object) -> dict:
    sortie = {}
    for k in o.keys():
        if k.startswith("_"):
            continue
        v = o[k]
        sortie[k] = v.to_list() if hasattr(v, "to_list") else v
    return sortie


def ancre(o: bpy.types.Object, fichier: str) -> dict:
    loc, rot, _ = o.matrix_world.decompose()
    a = {"fichier": fichier, "blender": {"position": arrondi(loc), "quaternion_wxyz": arrondi(rot)},
         "gltf": {"position": position_gltf(loc), "quaternion": quaternion_gltf(rot)}, "proprietes": proprietes(o)}
    if o.parent is not None:  # ANCHOR_SEAT : position aussi par rapport à la chaise, qui pivote
        local = o.parent.matrix_world.inverted() @ o.matrix_world
        lp, lr, _ = local.decompose()
        a["parent"] = o.parent.name
        a["local_gltf"] = {"position": position_gltf(lp), "quaternion": quaternion_gltf(lr)}
    if o.get("role") == "camera":
        _, rot, _ = o.matrix_world.decompose()
        focale, capteur = float(o["focale_mm"]), float(o["capteur_mm"])
        fov_h = 2 * math.atan(capteur / 2 / focale)
        largeur, hauteur = CADRAGE[o["variante"]]
        fov_v = 2 * math.atan(math.tan(fov_h / 2) * hauteur / largeur)
        cible = list(o["cible"])
        a["camera"] = {"quaternion_three": quaternion_camera_gltf(rot), "cible_gltf": position_gltf(cible),
                       "focale_mm": focale, "fov_horizontal_deg": round(math.degrees(fov_h), 3),
                       "fov_vertical_deg": round(math.degrees(fov_v), 3), "cadrage": f"{largeur}×{hauteur}",
                       "mise_au_point_m": round((Vector(cible) - loc).length, 3)}
    return a


def lumiere(o: bpy.types.Object) -> dict:
    """Une lumière de Blender et sa traduction pour three.js (même échelle que la cuisson, voir eclairage())."""
    l, m = o.data, o.matrix_world
    couleur = arrondi(list(l.color), 4)
    regard = (m.to_3x3() @ Vector((0, 0, -1))).normalized()
    sortie = {"type": l.type, "collection": o.users_collection[0].name,
              "blender": {"energie": arrondi(l.energy, 4), "unite": "W/m²" if l.type == "SUN" else "W", "couleur_lineaire": couleur,
                          "position": arrondi(list(m.translation), 4), "regard": arrondi(list(regard), 4)}}
    three = {"couleur_lineaire": couleur, "position": position_gltf(m.translation), "regard": position_gltf(regard)}
    if l.type == "SUN":
        three |= {"classe": "DirectionalLight", "intensite": arrondi(l.energy, 5)}
    elif l.type == "POINT":
        sortie["blender"]["rayon"] = arrondi(l.shadow_soft_size, 4)
        three |= {"classe": "PointLight", "intensite": arrondi(l.energy / (4 * math.pi), 5), "decroissance": 2}
    elif l.type == "AREA":
        echelle = m.to_scale()
        largeur = l.size * echelle.x
        hauteur = (l.size_y if l.shape in ("RECTANGLE", "ELLIPSE") else l.size) * echelle.y
        sortie["blender"]["taille"] = arrondi([largeur, hauteur], 4)
        three |= {"classe": "RectAreaLight", "intensite": arrondi(l.energy / (math.pi * largeur * hauteur), 5),
                  "largeur": arrondi(largeur, 4), "hauteur": arrondi(hauteur, 4), "quaternion": quaternion_camera_gltf(m.to_quaternion())}
    else:
        raise RuntimeError(f"{o.name} : lumière {l.type} non prévue")
    if o.light_linking.receiver_collection:
        sortie["recepteurs"] = sorted(x.name for x in o.light_linking.receiver_collection.all_objects)
    sortie["three"] = three
    return sortie


def transparente(mat) -> bool:
    """Matière que la lumière traverse dans Cycles (vitre, verre de la lanterne)."""
    if mat is None or not mat.use_nodes:
        return False
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    return bsdf is not None and bsdf.inputs["Transmission Weight"].default_value > 0.5


def visibilite(sc: bpy.types.Scene, o: bpy.types.Object, cible: Vector) -> float:
    """Part visible, depuis `cible`, d'une lumière ponctuelle de Cycles : depuis Blender 4, c'est une sphère qui émet de
    toute sa surface (rayon = shadow_soft_size). On vise des points répartis sur son disque apparent ; les surfaces
    transparentes (vitre, verre) laissent passer. three.js n'a pas d'ombres à l'intérieur : le site multiplie la lumière
    par cette part (étape K : LUM_LAMPE est sur l'axe de la tige de la lampe, qui en cache une bande)."""
    dg = sc.view_layers[0].depsgraph
    centre, rayon = o.matrix_world.translation, max(o.data.shadow_soft_size, 1e-4)
    axe = (centre - cible).normalized()
    u = axe.orthogonal().normalized()
    v = axe.cross(u)
    vus = total = 0
    for i in range(24):
        for j in range(24):
            a, b = (i + 0.5) / 24 * 2 - 1, (j + 0.5) / 24 * 2 - 1
            if a * a + b * b > 1:
                continue
            point = centre + (u * a + v * b) * rayon
            d = point - cible
            total += 1
            touche, _, _, indice, obj, _ = sc.ray_cast(dg, cible, d.normalized(), distance=d.length - 1e-3)
            if touche:
                ev = obj.evaluated_get(dg)
                mat = ev.material_slots[ev.data.polygons[indice].material_index].material if ev.material_slots else None
                if not transparente(mat):
                    continue
            vus += 1
    return round(100 * vus / total, 1)


def visibilites(sc: bpy.types.Scene, o: bpy.types.Object) -> dict:
    """Part visible d'une lumière ponctuelle de l'intérieur depuis la sphère de contrôle et depuis la tête de l'avatar
    assis (ANCHOR_SEAT + hauteur des yeux assis)."""
    tete = bpy.data.objects["ANCHOR_SEAT"].matrix_world.translation + Vector((0, 0, YEUX_AU_DESSUS_DE_L_ASSISE))
    sphere = bpy.data.objects[cuisson.SPHERE["nom"]]
    # comme pendant la cuisson : avatar de test, chaise et sphère ne portent pas d'ombre
    mobiles = [x for x in bpy.data.collections["AVATAR_TEST"].all_objects] + [bpy.data.objects[n] for n in ("CHAISE_PIVOT", "CHAISE_BASE")] + [sphere]
    etats = [(x, x.hide_viewport) for x in mobiles]
    for x in mobiles:
        x.hide_viewport = True
    sc.view_layers[0].update()
    sortie = {"sphere_pct": visibilite(sc, o, sphere.matrix_world.translation), "tete_assise_pct": visibilite(sc, o, tete)}
    for x, cache in etats:
        x.hide_viewport = cache
    sc.view_layers[0].update()
    return sortie


def eclairage() -> dict:
    """Toutes les lumières des deux scènes, et le monde (couleur du fond de la cuisson)."""
    lumieres = {}
    for sc in (bpy.data.scenes["INTERIEUR"], bpy.data.scenes["EXTERIEUR"]):
        for o in sc.objects:
            if o.type == "LIGHT" and not o.hide_render and o.name not in lumieres:
                lumieres[o.name] = lumiere(o)
                if o.data.type == "POINT" and sc.name == "INTERIEUR":
                    lumieres[o.name]["visibilite"] = visibilites(sc, o)
    monde = bpy.data.scenes["INTERIEUR"].world
    fond = next(n for n in monde.node_tree.nodes if n.type == "BACKGROUND")
    return {"note": ("conversion de l'exporteur glTF de Blender en mode COMPAT (io_scene_gltf2/blender/exp/lights.py) : "
                     "soleil W/m² → même nombre (DirectionalLight) ; point W → W/(4π) (PointLight, intensité par stéradian, "
                     "décroissance 2) ; zone (absente du glTF) : W → W/(π × aire), luminance d'un émetteur lambertien d'une "
                     "face (RectAreaLight). Même échelle que la cuisson : sans tone mapping, une surface éclairée par le "
                     "code vaut la radiance de Cycles ; les textures cuites y sont ramenées par multiplier_dans_le_site. "
                     "visibilite : part de la sphère émettrice (lumière ponctuelle de Cycles, rayon blender.rayon) vue "
                     "depuis la sphère de contrôle et depuis la tête de l'avatar assis ; faute d'ombres, le site multiplie "
                     "l'intensité par tete_assise_pct."),
            "lumieres": dict(sorted(lumieres.items())),
            "monde": {"nom": monde.name, "couleur_lineaire": arrondi(list(fond.inputs["Color"].default_value)[:3], 4),
                      "force": arrondi(fond.inputs["Strength"].default_value, 4)}}


def controler_cameras(infos: dict, c: dict) -> None:
    """Chaque ancre de caméra est à la position de scene-cotes.json (1 mm) : garde-fou contre des matrices périmées."""
    for nom, cam in c["cameras"].items():
        ecart = math.dist(infos["ancres"][nom]["blender"]["position"], cam["position"])
        if ecart > 0.001:
            raise RuntimeError(f"{nom} : {ecart * 1000:.1f} mm de la position de scene-cotes.json (matrice du monde périmée ?)")


def chemin_avatar() -> dict:
    p = bpy.data.objects["PATH_AVATAR"]
    points = [p.matrix_world @ v.co for v in p.data.vertices]
    return {"nom": "PATH_AVATAR", "fichier": "exterior.glb", "points_gltf": [position_gltf(q) for q in points],
            "longueur_m": p["longueur_m"], "pas_m": p["pas_m"], "vitesse_m_s": p["vitesse_m_s"], "duree_s": p["duree_s"]}


def ancres(ext: list, inte: list) -> dict:
    sortie = {"note": "généré par scripts/scene/export.py ; vérifié par scripts/scene-verifier.mjs",
              "repere": "glTF / three.js : Y vers le haut ; (x, y, z) de Blender = (x, z, -y) ; quaternions {x, y, z, w}",
              "camera": "quaternion_three : la caméra three.js (regard -Z, haut +Y) qui voit ce que voit l'ancre",
              "ancres": {}}
    for liste, fichier in ((ext, "exterior.glb"), (inte, "interior.glb")):
        for o in sorted((o for o in liste if o.name.startswith("ANCHOR_")), key=lambda o: o.name):
            sortie["ancres"][o.name] = ancre(o, fichier)
    sortie["chemin"] = chemin_avatar()
    sortie["eclairage"] = eclairage()
    return sortie


# ---------------------------------------------------------------- principal

def main() -> dict:
    os.makedirs(SORTIE, exist_ok=True)
    c = commun.cotes()
    # En arrière-plan, matrix_world des objets d'une scène qui n'est pas la scène active n'est pas recalculé : les
    # ancres de l'intérieur se lisaient toutes en (0, 0, 0). On évalue les deux scènes avant de lire quoi que ce soit.
    for nom in ("EXTERIEUR", "INTERIEUR"):
        bpy.data.scenes[nom].view_layers[0].update()
    ext = objets_de(COLLECTIONS_EXT)
    sphere = bpy.data.objects[cuisson.SPHERE["nom"]]
    inte = objets_de(COLLECTIONS_INT, exclus={sphere.name})
    manquants = [n for n in cuisson.OBJETS_ATLAS + cuisson.OBJETS_DETAIL + cuisson.OBJETS_SOMMETS + EMISSIFS_INT + ECLAIRES_INT if n not in {o.name for o in inte}]
    if manquants:
        raise RuntimeError(f"objets de l'intérieur absents des collections exportées : {manquants}")
    if cuisson.UV_DONNEES not in bpy.data.objects["TERRAIN"].data.uv_layers:
        raise RuntimeError("TERRAIN sans couche UV_DONNEES : lancer d'abord la cuisson du terrain (cuisson_terrain.py)")
    infos_ancres = ancres(ext, inte)  # avant tout changement : positions du fichier tel qu'il est
    controler_cameras(infos_ancres, c)
    resume_ext = matieres_exterieur(c)
    resume_ext["MAT_NEIGE_RASANTE"] = f"copie de MAT_NEIGE pour {neige_rasante()} (lune rasante)"
    couleurs_de_sommets_exterieur(ext)
    matieres_interieur()
    feu = extras_feu(c)
    for o in [bpy.data.objects[n] for n in ECLAIRES_INT] + [sphere]:
        o.hide_render = False
    infos = {"exterieur": exporter(bpy.data.scenes["EXTERIEUR"], ext, "exterior.glb"),
             "interieur": exporter(bpy.data.scenes["INTERIEUR"], inte, "interior.glb"),
             "sphere": exporter(bpy.data.scenes["INTERIEUR"], [sphere], "sphere-controle.glb"),
             "matieres_exterieur": resume_ext, "feu": feu, "ancres": len(infos_ancres["ancres"])}
    with open(FICHIER_ANCRES, "w", encoding="utf-8", newline="\n") as f:
        json.dump(infos_ancres, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with open(os.path.join(SORTIE, "export.json"), "w", encoding="utf-8") as f:
        json.dump(infos, f, ensure_ascii=False, indent=2)
    return infos


if __name__ == "__main__":
    print("RESULTAT " + json.dumps(main(), ensure_ascii=False))
