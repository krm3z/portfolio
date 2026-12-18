"""Outils communs aux scripts de la phase 03 (scène Blender : extérieur et intérieur).

Chaque script se lance de deux façons :
- dans le Blender ouvert, par le serveur MCP : exec(compile(open(f).read(), f, "exec"), {"__name__": "__main__", "__file__": f}) ;
- sans fenêtre : blender.exe --background blender/scene.blend --python scripts/scene/<script>.py

Toutes les cotes viennent de blender/scene-cotes.json (repère Blender : X à droite, Y en profondeur, Z en haut ;
origine au pied de la façade, au centre, au sol). Rien n'est saisi à la main dans les scripts.
"""

import json
import math
import os

import bmesh
import bpy
from mathutils import Vector

RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def chemin(*parties):
    """Chemin absolu dans le dépôt."""
    return os.path.join(RACINE, *parties)


def cotes():
    """Lit blender/scene-cotes.json."""
    with open(chemin("blender", "scene-cotes.json"), encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- géométrie de l'A-frame

class AFrame:
    """Les mesures dérivées de la cabane, calculées une fois depuis les cotes."""

    def __init__(self, c):
        cab = c["cabane"]
        self.largeur = cab["largeur"]
        self.faitage = cab["faitage"]
        self.demi_ext = self.largeur / 2
        self.tan = self.faitage / self.demi_ext  # pente du pan (66,8°)
        self.sin = self.faitage / math.hypot(self.faitage, self.demi_ext)
        self.demi_int0 = self.demi_ext - cab["epaisseurToit"] / self.sin  # dessous du toit, au niveau Z = 0
        self.doublage = cab["epaisseurDoublage"] / self.sin  # épaisseur horizontale du doublage intérieur
        self.sol = cab["sol"]
        self.fond = cab["profondeur"] - cab["epaisseurFond"]

    def demi_int(self, z):
        """Demi-largeur au dessous du toit (face extérieure du doublage) à la hauteur z."""
        return self.demi_int0 - z / self.tan

    def demi_doublage(self, z):
        """Demi-largeur à la face visible du doublage intérieur, à la hauteur z."""
        return self.demi_int0 - self.doublage - z / self.tan

    def z_dessous_toit(self, x):
        return (self.demi_int0 - abs(x)) * self.tan

    def z_dessus_toit(self, x):
        return (self.demi_ext - abs(x)) * self.tan


# ---------------------------------------------------------------- scènes et collections

def scene(nom):
    s = bpy.data.scenes.get(nom) or bpy.data.scenes.new(nom)
    s.unit_settings.system = "METRIC"
    s.unit_settings.scale_length = 1.0
    return s


def collection(sc, nom, parent=None):
    """Collection nommée, rattachée une seule fois à son parent (la scène par défaut)."""
    col = bpy.data.collections.get(nom) or bpy.data.collections.new(nom)
    mere = parent if parent is not None else sc.collection
    if col.name not in mere.children:
        mere.children.link(col)
    return col


def vider(col):
    """Supprime les objets d'une collection (et leurs données orphelines) pour pouvoir relancer un script."""
    for obj in list(col.objects):
        donnees = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        if donnees is None or donnees.users:
            continue
        for bloc in (bpy.data.meshes, bpy.data.cameras, bpy.data.lights, bpy.data.curves):
            if donnees.name in bloc and bloc[donnees.name] == donnees:
                bloc.remove(donnees)
                break


# ---------------------------------------------------------------- matières

def lineaire(hexa):
    """'#RRGGBB' sRGB → (r, g, b, 1) linéaire, ce qu'attendent les couleurs des nœuds."""
    def canal(i):
        c = int(hexa[i:i + 2], 16) / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (canal(1), canal(3), canal(5), 1.0)


def _principled(mat):
    """Principled de la matière ; recréé seul s'il a disparu (EMI_FEU est réécrit par materiaux.py)."""
    p = next((n for n in mat.node_tree.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"), None)
    if p is None:
        mat.node_tree.nodes.clear()
        sortie = mat.node_tree.nodes.new("ShaderNodeOutputMaterial")
        p = mat.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
        mat.node_tree.links.new(p.outputs["BSDF"], sortie.inputs["Surface"])
        mat.surface_render_method = "DITHERED"
    return p


def melange_lineaire(hexa_a: str, hexa_b: str, t: float) -> tuple:
    """Mélange de deux couleurs sRGB, fait en linéaire ; renvoie (r, g, b, 1) linéaire."""
    a, b = lineaire(hexa_a), lineaire(hexa_b)
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3)) + (1.0,)


def cycles(sc, echantillons: int) -> None:
    """Cycles sur la carte graphique (OptiX, sinon CUDA, sinon processeur), débruitage OptiX/OIDN."""
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for genre in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = genre
            prefs.get_devices()
            if any(d.type == genre for d in prefs.devices):
                for d in prefs.devices:
                    d.use = d.type == genre
                sc.cycles.device = "GPU"
                break
        except TypeError:
            continue
    else:
        sc.cycles.device = "CPU"
    sc.render.engine = "CYCLES"
    sc.cycles.samples = echantillons
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6


def materiau(nom, hexa, rugosite=0.85, metal=0.0):
    """Matière grise mate (MAT_*). Réutilisée et mise à jour si elle existe."""
    mat = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    p = _principled(mat)
    p.inputs["Base Color"].default_value = lineaire(hexa)
    p.inputs["Roughness"].default_value = rugosite
    p.inputs["Metallic"].default_value = metal
    mat.diffuse_color = lineaire(hexa)
    return mat


def emissif(nom, hexa, force):
    """Matière émissive ambre (EMI_*) : base sombre, émission de la couleur donnée."""
    mat = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    p = _principled(mat)
    p.inputs["Base Color"].default_value = (0.02, 0.02, 0.02, 1.0)
    p.inputs["Emission Color"].default_value = lineaire(hexa)
    p.inputs["Emission Strength"].default_value = force
    mat.diffuse_color = lineaire(hexa)
    return mat


def vitre(nom, hexa):
    """Vitre : transmission presque totale, légère réflexion (rendus Blender ; dans le site, matière du code)."""
    mat = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    p = _principled(mat)
    p.inputs["Base Color"].default_value = lineaire(hexa)
    p.inputs["Roughness"].default_value = 0.04
    p.inputs["Transmission Weight"].default_value = 1.0
    p.inputs["Alpha"].default_value = 0.18
    mat.surface_render_method = "DITHERED"
    mat.diffuse_color = (*lineaire(hexa)[:3], 0.2)
    return mat


# ---------------------------------------------------------------- maillages

def objet(nom, sommets, faces, col, mat=None, origine=(0.0, 0.0, 0.0), aretes=()):
    """Objet maillé à partir de sommets en coordonnées du monde ; l'origine de l'objet est placée à `origine`."""
    o = Vector(origine)
    me = bpy.data.meshes.new(nom)
    me.from_pydata([tuple(Vector(s) - o) for s in sommets], list(aretes), list(faces))
    me.validate()
    me.update()
    obj = bpy.data.objects.new(nom, me)
    obj.location = o
    col.objects.link(obj)
    if mat is not None:
        me.materials.append(mat)
    return obj


def boite(nom, x0, x1, y0, y1, z0, z1, col, mat=None, origine=None):
    """Pavé aligné sur les axes. Origine au centre du pavé, sauf si `origine` est donnée (pivot)."""
    s = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    return objet(nom, s, f, col, mat, origine if origine is not None else centre)


def prisme_y(nom, profil_xz, y0, y1, col, mat=None, origine=None):
    """Polygone du plan XZ (sens trigonométrique vu depuis -Y) extrudé de y0 à y1."""
    # Vu depuis -Y, le repère (X à droite, Z en haut) est direct : un profil trigonométrique a sa normale vers -Y.
    n = len(profil_xz)
    s = [(x, y0, z) for x, z in profil_xz] + [(x, y1, z) for x, z in profil_xz]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    faces += [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    if origine is None:
        xs, zs = [p[0] for p in profil_xz], [p[1] for p in profil_xz]
        origine = ((min(xs) + max(xs)) / 2, (y0 + y1) / 2, (min(zs) + max(zs)) / 2)
    return objet(nom, s, faces, col, mat, origine)


def prisme_x(nom, profil_yz, x0, x1, col, mat=None, origine=None):
    """Polygone du plan YZ (sens trigonométrique vu depuis +X) extrudé de x0 à x1."""
    n = len(profil_yz)
    s = [(x0, y, z) for y, z in profil_yz] + [(x1, y, z) for y, z in profil_yz]
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    if origine is None:
        ys, zs = [p[0] for p in profil_yz], [p[1] for p in profil_yz]
        origine = ((x0 + x1) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2)
    return objet(nom, s, faces, col, mat, origine)


def cylindre(nom, centre, rayon, z0, z1, col, mat=None, segments=24, origine=None):
    cx, cy = centre
    bas = [(cx + rayon * math.cos(2 * math.pi * k / segments), cy + rayon * math.sin(2 * math.pi * k / segments), z0) for k in range(segments)]
    haut = [(x, y, z1) for x, y, _ in bas]
    faces = [tuple(range(segments - 1, -1, -1)), tuple(range(segments, 2 * segments))]
    faces += [(k, (k + 1) % segments, segments + (k + 1) % segments, segments + k) for k in range(segments)]
    return objet(nom, bas + haut, faces, col, mat, origine if origine is not None else (cx, cy, (z0 + z1) / 2))


def fusionner(nom, objets):
    """Fusionne des objets maillés en un seul (moins d'objets et d'appels de dessin), matières comprises.

    Le premier objet garde sa place et son origine ; les autres sont ramenés dans son repère.
    Sans opérateur : ne dépend pas de la scène active (utile pour la scène INTERIEUR).
    """
    if not objets:
        return None
    cible = objets[0]
    # matrix_basis et non matrix_world : celui-ci n'est recalculé qu'à la mise à jour de la scène,
    # il vaut encore l'identité pour un objet créé dans le même script (objets fusionnés : jamais de parent).
    inverse = cible.matrix_basis.inverted()
    bm = bmesh.new()
    mats = []
    for o in objets:
        copie = o.data.copy()
        copie.transform(inverse @ o.matrix_basis)
        correspondance = []
        for m in o.data.materials:
            if m not in mats:
                mats.append(m)
            correspondance.append(mats.index(m))
        for poly in copie.polygons:
            poly.material_index = correspondance[poly.material_index] if correspondance else 0
        bm.from_mesh(copie)
        bpy.data.meshes.remove(copie)
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    anciens = [o.data for o in objets]
    cible.data = me
    for o in objets[1:]:
        bpy.data.objects.remove(o, do_unlink=True)
    for donnees in anciens:
        if donnees.users == 0:
            bpy.data.meshes.remove(donnees)
    cible.name = nom
    return cible


def uv_boite(obj, taille: float, nom: str = "UVMap") -> None:
    """UV projetées face par face sur l'axe dominant de la normale, à l'échelle du monde (1 unité UV = `taille` m).

    Suffisant pour des meubles en pavés et des pans plans : la texture garde la même densité partout.
    """
    me = obj.data
    couche = me.uv_layers.get(nom) or me.uv_layers.new(name=nom)
    echelle = obj.matrix_basis.to_scale()
    for poly in me.polygons:
        n = poly.normal
        axe = max(range(3), key=lambda i: abs(n[i]))
        u_axe, v_axe = [(1, 2), (0, 2), (0, 1)][axe]
        for boucle in poly.loop_indices:
            co = me.vertices[me.loops[boucle].vertex_index].co
            couche.data[boucle].uv = (co[u_axe] * echelle[u_axe] / taille, co[v_axe] * echelle[v_axe] / taille)


# ---------------------------------------------------------------- modèles importés (étape G)

def importer_gltf(chemin: str) -> list:
    """Importe un glTF et renvoie les objets créés (ils arrivent dans la collection active, à ranger ensuite)."""
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=chemin)
    return [o for o in bpy.data.objects if o not in avant]


def reduire(obj: bpy.types.Object, triangles: int, graphe=None) -> None:
    """Décimation (Collapse) appliquée sans opérateur : on remplace les données par le maillage évalué.

    graphe : le depsgraph de la scène qui contient l'objet (par défaut celui du contexte).
    """
    # Les modèles scannés arrivent coupés le long des coutures d'UV (sommets en double) : sans fusion, la
    # décimation bute sur ces bords ouverts. Les UV restent par coin de face, elles ne sont pas perdues.
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(obj.data)
    bm.free()
    actuels = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    mod = obj.modifiers.new("REDUIRE", "DECIMATE")
    mod.ratio = min(1.0, triangles / max(actuels, 1))
    graphe = graphe or bpy.context.evaluated_depsgraph_get()
    graphe.update()
    eval_ = obj.evaluated_get(graphe)
    me = bpy.data.meshes.new_from_object(eval_)
    obj.modifiers.remove(mod)
    ancien = obj.data
    obj.data = me
    if ancien.users == 0:
        bpy.data.meshes.remove(ancien)


def nettoyer_import(objets: list) -> None:
    """Retire les matières et images apportées par l'import (on pose nos matières grises) : scene.blend reste léger."""
    for obj in objets:
        for slot in obj.material_slots:
            m = slot.material
            if m is None:
                continue
            images = [n.image for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeTexImage" and n.image] if m.node_tree else []
            slot.material = None
            if m.users == 0:
                bpy.data.materials.remove(m)
            for im in images:
                if im.users == 0:
                    bpy.data.images.remove(im)


def image(nom_fichier: str, donnees: bool = False) -> bpy.types.Image:
    """Image de blender/textures/scene/, liée en chemin relatif ; `donnees` : pas de conversion de couleur."""
    chemin_abs = chemin("blender", "textures", "scene", nom_fichier)
    img = bpy.data.images.get(nom_fichier) or bpy.data.images.load(chemin_abs, check_existing=True)
    img.filepath = "//textures/scene/" + nom_fichier
    img.colorspace_settings.name = "Non-Color" if donnees else "sRGB"
    return img


def triangles(objets) -> int:
    """Nombre de triangles des objets maillés (après triangulation)."""
    total = 0
    for o in objets:
        if o.type == "MESH":
            o.data.calc_loop_triangles()
            total += len(o.data.loop_triangles)
    return total


# ---------------------------------------------------------------- ancres

def ancre(nom, position, col, regard=None, taille=0.25, proprietes=None, parent=None):
    """Empty ANCHOR_* ; `regard` (x, y) ou (x, y, z) oriente son -Y local, son +Z local reste en haut."""
    obj = bpy.data.objects.get(nom)
    if obj is None:
        obj = bpy.data.objects.new(nom, None)
        col.objects.link(obj)
    obj.empty_display_type = "ARROWS"
    obj.empty_display_size = taille
    obj.location = Vector(position)
    obj.rotation_mode = "QUATERNION"
    if regard is not None:
        v = Vector((*regard, 0.0)) if len(regard) == 2 else Vector(regard)
        obj.rotation_quaternion = v.normalized().to_track_quat("-Y", "Z")
    for cle, valeur in (proprietes or {}).items():
        obj[cle] = valeur
    if parent is not None:
        # La position donnée reste celle du monde : on annule la transformation du parent (sans parent lui-même).
        # matrix_basis et non matrix_world, qui n'est pas encore recalculé pour des objets créés dans le même script.
        obj.parent = parent
        obj.matrix_parent_inverse = parent.matrix_basis.inverted()
    return obj


def ancre_camera(nom, position, cible, focale, col, col_cameras):
    """Empty ANCHOR_CAM_* orienté comme une caméra Blender, et sa caméra de rendu CAM_* en enfant (non exportée)."""
    vise = Vector(cible) - Vector(position)
    obj = ancre(nom, position, col, taille=0.35, proprietes={
        "role": "camera",
        "focale_mm": float(focale),
        "capteur_mm": 36.0,
        "cible": [float(v) for v in cible],
        "variante": "mobile" if nom.endswith("_MOBILE") else "bureau",
    })
    obj.empty_display_type = "CONE"
    obj.rotation_quaternion = vise.normalized().to_track_quat("-Z", "Y")
    nom_cam = "CAM_" + nom.removeprefix("ANCHOR_CAM_")
    donnees = bpy.data.cameras.get(nom_cam) or bpy.data.cameras.new(nom_cam)
    donnees.lens = float(focale)
    donnees.sensor_fit = "HORIZONTAL"
    donnees.sensor_width = 36.0
    donnees.clip_start = 0.05
    donnees.clip_end = 2000.0
    cam = bpy.data.objects.get(nom_cam) or bpy.data.objects.new(nom_cam, donnees)
    if cam.name not in col_cameras.objects:
        col_cameras.objects.link(cam)
    cam.parent = obj
    cam.matrix_parent_inverse.identity()
    cam.location = (0.0, 0.0, 0.0)
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
    return obj


def lancer(main):
    """Exécute main() et renvoie son résultat (le serveur MCP lit __result__)."""
    return main()
