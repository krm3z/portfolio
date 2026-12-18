"""Cuisson complète de l'intérieur (étape H ; tranche de l'étape F), en Cycles, sans fenêtre (via reconstruire.py).

1. Un atlas de lumière (CUISSON_INTERIEUR, 2 048 px) pour les grandes surfaces : faces jamais vues retirées
   d'abord (dessous posés, dos contre les murs, plancher sous le tapis, pignon derrière la cheminée) ; densité de
   texels pondérée par objet (POIDS : le bureau, vu de près, en reçoit le plus ; le doublage sombre le moins) ;
   UV_CUISSON en Smart UV Project puis rangement (écart de 4 px entre îlots) ; cuisson Combined sans le brillant
   (il dépend du point de vue) en flottant ; débruitage OIDN dans le compositeur ; mise à l'échelle (le 99,9e
   centile passe à 1) ; 8 bits sRGB avec un tramage d'un demi-niveau contre les bandes dans les noirs.
   Étape L : Cycles assombrit les deux texels du bord de chaque îlot (coutures sombres) ; reparer_bords les refait depuis
   l'intérieur et remplit tout le fond de l'image (plus de noir qui déborde dans les mipmaps).
   Étape L2 (adoptée le 16/12/2026) : la pierre de la cheminée, l'âtre et la tablette ont leur propre atlas de 1 024 px
   (CUISSON_DETAIL, OBJETS_DETAIL), cuit de la même façon et à la même échelle de lumière que l'atlas principal (un
   seul facteur dans le site). Leur place libérée dans l'atlas principal remonte la densité des autres surfaces.
2. Les petits objets nombreux (livres, touches, tasse, portemanteau, chevrons…) : lumière cuite dans une couleur
   par coin de face (CUISSON), à la même échelle que l'atlas ; aucun texel.
   La chaise et l'avatar bougent : ils ne sont pas cuits (le site les éclaire en temps réel).
3. Sphère de contrôle (SPHERE_CONTROLE) cuite seule, comparée dans la visionneuse à la même sphère éclairée par le code.
4. Terrain entier → texture de données (DONNEES_TERRAIN, 2 048 px sur 120 m) lue sur sa couche UV_DONNEES (0..1 sur
   l'emprise du terrain) : R = occlusion ambiante (portée 3 m ; R comme l'occlusion du glTF), G = roche, B = chemin
   tassé (attribut MASQUE), A = variation fine. Linéaire, sans lumière : le code la recolore selon l'ambiance.
   (Jusqu'à l'étape J, cette cuisson lisait par erreur la couche UVMap du terrain, en mètres depuis l'étape G : toute
   l'image tombait sur le mètre carré sous le plancher, d'où une occlusion presque noire.)

Sorties hors Git dans blender/bake/ (elles se refont par ce script) ; facteurs dans blender/bake/cuisson.json.
"""

import json
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
import commun  # noqa: E402

DOSSIER = commun.chemin("blender", "bake")
# Les grandes surfaces vont dans l'atlas ; les petits objets nombreux (livres, touches, tasse, portemanteau…) sont
# cuits dans leurs sommets (couleur par coin de face) : leurs centaines de petits îlots, chacun entouré de son écart,
# laissaient plus de la moitié de l'atlas vide (mesures dans etape-h.md).
OBJETS_ATLAS = ["BUREAU", "CARNET", "PLANCHER", "TAPIS", "DOUBLAGE", "PIGNON_INT", "FOYER", "CADRE_TOILE", "BIBLIOTHEQUE"]
# Pierre vue de près à ACCUEIL : atlas à part (étape L2). Les poutres restent cuites par sommet : hors du cadre
# d'ACCUEIL, elles auraient pris à la pierre près d'un tiers de cet atlas pour 40 texels par mètre.
OBJETS_DETAIL = ["CHEMINEE_INT", "ATRE", "MANTEAU"]
POIDS_DETAIL = {"CHEMINEE_INT": 1.0, "ATRE": 1.2, "MANTEAU": 1.2}
TAILLE_DETAIL = 1024  # le test L2 en 2 048 px coûtait 1,6 Mo ; en 1 024 px, la pierre reste plus dense que l'atlas validé
# Chevrons et entraits aussi : longs et biais, leurs îlots en trapèze laissaient des vides ; on leur ajoute des rangées
# de sommets (PAS_SOMMETS) pour que la lumière cuite garde ses variations le long de la pente.
OBJETS_SOMMETS = ["CLAVIER", "SOURIS", "TASSE", "LAMPE", "ECRAN_SUPPORT", "LIVRES", "BRANCHE", "PORTEMANTEAU", "CADRE", "VASE",
                  "BUCHES", "PILE_BUCHES", "SKIS", "POUTRES"]
PAS_SOMMETS = 0.35  # m
# Un sommet à moins de 0,1 mm d'un plan de coupe est sur le plan : une cuisson rejouée retrouve les coupes déjà faites.
# Sans tolérance, chaque cuisson en ajoutait de nouvelles, presque confondues (poutres : 5 044 puis 8 448 sommets).
TOLERANCE_COUPE = 1e-4  # m
# Densité de texels relative (linéaire) : 1 = celle du plancher
POIDS = {"BUREAU": 2.6, "CARNET": 3.6, "TAPIS": 0.8, "DOUBLAGE": 0.45, "PIGNON_INT": 0.6, "CADRE_TOILE": 4.0}
SPHERE = {"nom": "SPHERE_CONTROLE", "rayon": 0.06, "albedo": "#808080", "taille": 256,
          "note": "sphère grise cuite seule, comparée dans la visionneuse à la même sphère éclairée par le code"}
# Un seul atlas de 2 048 px : deux atlas (coin bureau 1 024 px, pièce 2 048 px) remplissaient 58 % et 68 % de
# leur carré ; un seul en remplit 65 %, avec un appel de dessin et ~250 Ko de moins.
TAILLE_ATLAS = 2048
MARGE_PX = 8  # marge de cuisson (débord des îlots)
TYPE_MARGE = "EXTEND"  # remplissage de la marge (étape L : comparé à ADJACENT_FACES)
BORD_ERODE_PX = 2  # texels du bord des îlots refaits depuis l'intérieur (reparer_bords)
ECART_PX = 4  # écart entre îlots au rangement (6 px : 2 points de remplissage en moins)
# Rangement des îlots : variantes mesurées à l'étape H (formes AABB ou convexes ; rotation libre, par quarts ou sur le
# plus petit rectangle) ; celle-ci remplit le mieux (65 %) avec la plus forte densité sur le bureau
RANGEMENT = {"shape_method": "CONCAVE", "rotate_method": "AXIS_ALIGNED"}
ECHANTILLONS = int(os.environ.get("CUISSON_ECHANTILLONS", "1024"))
TAILLE_DONNEES = 2048  # 5,9 cm par texel sur les 120 m du terrain
UV_DONNEES = "UV_DONNEES"


def srgb(v: np.ndarray) -> np.ndarray:
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * np.power(np.maximum(v, 0.0), 1 / 2.4) - 0.055)


def image_flottante(nom: str, taille: int) -> bpy.types.Image:
    ancienne = bpy.data.images.get(nom)
    if ancienne is not None:
        bpy.data.images.remove(ancienne)
    img = bpy.data.images.new(nom, taille, taille, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Linear Rec.709"
    return img


def pixels(img: bpy.types.Image) -> np.ndarray:
    tab = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
    img.pixels.foreach_get(tab)
    return tab.reshape(img.size[1], img.size[0], 4)


def enregistrer_8bits(nom: str, rgb8: np.ndarray, espace: str) -> str:
    """Tableau uint8 (H, W, 3 ou 4) → PNG. Les pixels d'une image 8 bits sont écrits tels quels (pas de conversion)."""
    h, w, canaux = rgb8.shape
    ancienne = bpy.data.images.get(nom)
    if ancienne is not None:
        bpy.data.images.remove(ancienne)
    img = bpy.data.images.new(nom, w, h, alpha=canaux == 4, float_buffer=False)
    img.colorspace_settings.name = espace
    if canaux == 4:
        img.alpha_mode = "STRAIGHT"  # l'alpha est une donnée : les couleurs ne doivent pas être multipliées par lui
        rgba = rgb8.astype(np.float32) / 255.0
    else:
        rgba = np.concatenate([rgb8.astype(np.float32) / 255.0, np.ones((h, w, 1), np.float32)], axis=2)
    img.pixels.foreach_set(rgba.ravel())
    fichier = os.path.join(DOSSIER, nom.lower().replace("_", "-") + ".png")
    img.filepath_raw = fichier
    img.file_format = "PNG"
    img.save()
    # chemin relatif au .blend : « //bake/… » pour la cuisson du site, comme avant ; le test L2 cuit ailleurs (DOSSIER)
    img.filepath = "//" + os.path.relpath(fichier, os.path.dirname(bpy.data.filepath)).replace("\\", "/")
    return fichier


def debruiter(img: bpy.types.Image) -> np.ndarray:
    """OIDN (nœud Denoise du compositeur) sur une image flottante, par une scène temporaire rendue en Workbench."""
    sc = bpy.data.scenes.new("DEBRUITAGE")
    sc.render.resolution_x, sc.render.resolution_y = img.size
    sc.render.resolution_percentage = 100
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("CAM_DEBRUITAGE", bpy.data.cameras.new("CAM_DEBRUITAGE"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    g = bpy.data.node_groups.new("DEBRUITAGE", "CompositorNodeTree")
    g.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    source = g.nodes.new("CompositorNodeImage")
    source.image = img
    oidn = g.nodes.new("CompositorNodeDenoise")
    for nom, valeur in (("HDR", True), ("Prefilter", "Accurate"), ("Quality", "High")):
        if nom in oidn.inputs:
            try:
                oidn.inputs[nom].default_value = valeur
            except (TypeError, ValueError):
                pass
    sortie = g.nodes.new("NodeGroupOutput")
    g.links.new(source.outputs["Image"], oidn.inputs["Image"])
    g.links.new(oidn.outputs["Image"], sortie.inputs[0])
    sc.compositing_node_group = g
    sc.render.image_settings.file_format = "OPEN_EXR"
    sc.render.image_settings.color_depth = "32"
    fichier = os.path.join(DOSSIER, img.name.lower() + "-debruite.exr")
    sc.render.filepath = fichier
    bpy.ops.render.render(write_still=True, scene=sc.name)
    resultat = bpy.data.images.load(fichier, check_existing=False)
    tab = pixels(resultat)
    bpy.data.images.remove(resultat)
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.node_groups.remove(g)
    bpy.data.scenes.remove(sc)
    return tab


def couverture(objets, uv: str, taille: int) -> np.ndarray:
    """Texels dont le centre tombe dans un triangle des îlots UV (couche `uv`) : tableau booléen (ligne 0 en bas, comme
    les pixels de Blender)."""
    couvert = np.zeros((taille, taille), bool)
    for o in objets:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        couche = bm.loops.layers.uv[uv]
        for tri in bm.calc_loop_triangles():
            p = np.array([[lo[couche].uv.x * taille - 0.5, lo[couche].uv.y * taille - 0.5] for lo in tri])
            x0, y0 = np.maximum(np.floor(p.min(axis=0)).astype(int), 0)
            x1, y1 = np.minimum(np.ceil(p.max(axis=0)).astype(int), taille - 1)
            if x1 < x0 or y1 < y0:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
            (ax, ay), (bx, by), (cx, cy) = p
            aire = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(aire) < 1e-12:
                continue
            w0 = ((bx - gx) * (cy - gy) - (cx - gx) * (by - gy)) / aire
            w1 = ((cx - gx) * (ay - gy) - (ax - gx) * (cy - gy)) / aire
            dedans = (w0 >= -1e-6) & (w1 >= -1e-6) & (1 - w0 - w1 >= -1e-6)
            couvert[gy[dedans], gx[dedans]] = True
        bm.free()
    return couvert


def decaler(a: np.ndarray, dy: int, dx: int) -> np.ndarray:
    """Décale un tableau de (dy, dx) texels ; ce qui sort est perdu, ce qui entre vaut 0 (pas de bouclage)."""
    sortie = np.zeros_like(a)
    h, w = a.shape[:2]
    sortie[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = a[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
    return sortie


def reparer_bords(tab: np.ndarray, couvert: np.ndarray, erosion: int = BORD_ERODE_PX) -> np.ndarray:
    """Coutures sombres (étape L) : la cuisson de Cycles assombrit le bord des îlots (24 % sur la sphère de contrôle,
    avant comme après le débruitage, quel que soit le type de marge). On ne garde que les texels à plus de `erosion`
    texels du bord, puis on remplit tout le reste de l'image (bord, marge et fond) depuis l'intérieur, couche par couche
    (moyenne des voisins déjà remplis) : plus de bord sombre, et plus de fond noir qui déborde dans les mipmaps."""
    garde = couvert.copy()
    for _ in range(erosion):
        e = garde.copy()
        e[1:, :] &= garde[:-1, :]
        e[:-1, :] &= garde[1:, :]
        e[:, 1:] &= garde[:, :-1]
        e[:, :-1] &= garde[:, 1:]
        garde = e
    sortie = np.where(garde[..., None], tab, 0.0).astype(np.float32)
    rempli = garde.copy()
    while not rempli.all():
        somme = np.zeros_like(sortie)
        nombre = np.zeros(rempli.shape, np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            somme += decaler(sortie * rempli[..., None], dy, dx)
            nombre += decaler(rempli.astype(np.float32), dy, dx)
        neufs = ~rempli & (nombre > 0)
        if not neufs.any():
            sortie[~rempli] = sortie[rempli].mean(axis=0)
            break
        sortie[neufs] = somme[neufs] / nombre[neufs][:, None]
        rempli |= neufs
    return sortie


def cible(mat: bpy.types.Material, img: bpy.types.Image, uv: str) -> None:
    """Nœud image actif (cible de la cuisson) lu sur la couche d'UV `uv`."""
    nt = mat.node_tree
    for n in [n for n in nt.nodes if n.label in ("CIBLE_CUISSON", "UV_CIBLE")]:
        nt.nodes.remove(n)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.label = "CIBLE_CUISSON"
    tex.image = img
    carte = nt.nodes.new("ShaderNodeUVMap")
    carte.label = "UV_CIBLE"
    carte.uv_map = uv
    nt.links.new(carte.outputs["UV"], tex.inputs["Vector"])
    nt.nodes.active = tex


def retirer_cibles(objets) -> None:
    for mat in {s.material for o in objets for s in o.material_slots if s.material}:
        for n in [n for n in mat.node_tree.nodes if n.label in ("CIBLE_CUISSON", "UV_CIBLE")]:
            mat.node_tree.nodes.remove(n)


def cuire(sc: bpy.types.Scene, objets, genre: str, filtre: set, cible_cuisson: str = "IMAGE_TEXTURES") -> None:
    vl = sc.view_layers[0]
    vl.update()  # des lumières viennent d'être recréées : la liste de la couche de vue est à rafraîchir
    for o in vl.objects:
        if o is not None:
            o.select_set(False, view_layer=vl)
    for o in objets:
        o.select_set(True, view_layer=vl)
    vl.objects.active = objets[0]
    with bpy.context.temp_override(scene=sc, view_layer=vl, active_object=objets[0], object=objets[0],
                                   selected_objects=objets, selected_editable_objects=objets):
        bpy.ops.object.bake(type=genre, pass_filter=filtre, margin=MARGE_PX, margin_type=TYPE_MARGE, use_clear=True, target=cible_cuisson)


def elaguer(objets) -> dict:
    """Retire les faces qu'aucune caméra ne voit (moins de triangles, et des texels pour le reste) :
    dessous posés sur le sol ou le plateau, dos plaqués contre le pignon, dessus du doublage et des chevrons contre
    le toit, plancher hors du dessus et sous le tapis. Renvoie le nombre de faces retirées par objet."""
    c = commun.cotes()
    af, it = commun.AFrame(c), c["interieur"]
    sol, plateau = af.sol, af.sol + it["plateau"]
    mur = af.fond - 0.03  # face avant du pignon intérieur
    ta = it["tapis"]
    centre = Vector((0.0, (c["cabane"]["epaisseurFacade"] + af.fond) / 2, sol + 2.0))
    retirees = {}
    for o in objets:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        if o.name == "PIGNON_INT":  # découpe aux bords de la cheminée et de la bibliothèque, puis retrait des parts cachées
            bi, ch = it["bibliotheque"], it["cheminee"]
            for valeur, axe in ((ch["x0"] + 0.01, (1, 0, 0)), (ch["x1"] - 0.01, (1, 0, 0)), (bi["x0"] + 0.01, (1, 0, 0)),
                                (bi["x1"] - 0.01, (1, 0, 0)), (sol + bi["hauteur"] - 0.01, (0, 0, 1))):
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector(axe) * valeur, plane_no=axe)
        if o.name == "PLANCHER":  # on garde le dessus, percé sous le tapis (6 mm sous son bord arrondi)
            for valeur, axe in ((ta["x0"] + 0.006, (1, 0, 0)), (ta["x1"] - 0.006, (1, 0, 0)), (ta["y0"] + 0.006, (0, 1, 0)), (ta["y1"] - 0.006, (0, 1, 0))):
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector(axe) * valeur, plane_no=axe)
        caches = []
        for f in bm.faces:
            n, p = f.normal, f.calc_center_median()
            pose = n.z < -0.95 and any(abs(p.z - z) < 0.006 for z in (sol, plateau))
            plaque = n.y > 0.95 and p.y > mur - 0.005
            if o.name == "BUREAU":  # toutes les caméras de l'intérieur sont à plus de 1,4 m : le dessous ne se voit pas
                cache = n.z < -0.95
            elif o.name == "PLANCHER":
                cache = n.z < 0.9 or (ta["x0"] < p.x < ta["x1"] and ta["y0"] < p.y < ta["y1"])
            elif o.name in ("DOUBLAGE", "POUTRES"):
                contre_toit = abs(p.x) > af.demi_doublage(p.z) - 0.012 and n.x * p.x > 0.3 * abs(p.x)
                cache = contre_toit or (o.name == "DOUBLAGE" and n.dot(centre - p) <= 0)
            elif o.name == "TAPIS":  # tranches de 12 mm : invisibles depuis 1,4 m et plus, et longues de 2,5 m dans l'atlas
                cache = abs(n.z) < 0.5
            elif o.name in ("LIVRES", "CLAVIER"):  # dessous des livres (sur les tablettes, en pile) et des touches ;
                cache = n.z < -0.95 or (o.name == "LIVRES" and n.y > 0.95)  # dos des livres, tournés vers le fond
            elif o.name == "CHEMINEE_INT":
                cache = n.z > 0.3 and p.z > af.z_dessous_toit(p.x) - af.doublage * af.tan - 0.02
            else:
                cache = False
            if o.name == "PIGNON_INT" and n.y < -0.95:
                bi, ch = it["bibliotheque"], it["cheminee"]
                cache = ch["x0"] < p.x < ch["x1"] or (bi["x0"] < p.x < bi["x1"] and p.z < sol + bi["hauteur"])
            if pose or plaque or cache:
                caches.append(f)
        bmesh.ops.delete(bm, geom=caches, context="FACES")
        if o.name == "PLANCHER":  # les huit rectangles autour du tapis deviennent des îlots séparés (rangés dans les vides)
            bmesh.ops.split_edges(bm, edges=bm.edges[:])
        bm.transform(o.matrix_world.inverted())
        bm.to_mesh(o.data)
        bm.free()
        retirees[o.name] = len(caches)
    return retirees


def ponderer(objets, poids: dict) -> None:
    """Multiplie les UV_CUISSON de chaque objet par son poids : le rangement (scale) garde les tailles relatives."""
    for o in objets:
        k = poids.get(o.name, 1.0)
        if k == 1.0:
            continue
        couche = o.data.uv_layers["UV_CUISSON"]
        uv = np.empty(len(o.data.loops) * 2, np.float32)
        couche.data.foreach_get("uv", uv)
        couche.data.foreach_set("uv", uv * k)


def uv_cuisson(sc: bpy.types.Scene, objets, poids: dict | None = None, taille: int = 2048) -> dict:
    """UV_CUISSON (deuxième couche) : Smart UV Project, pondération (POIDS) puis rangement des îlots de tous les objets
    dans le même carré. UVMap reste la couche de rendu (textures des matières).

    (lightmap_uvpack a été essayé : il donnait presque tout le carré au plancher et superposait le reste.)
    """
    for o in objets:
        couches = o.data.uv_layers
        if "UVMap" not in couches:
            couches.new(name="UVMap")
        couches.active = couches.get("UV_CUISSON") or couches.new(name="UV_CUISSON")
    vl = sc.view_layers[0]
    vl.update()
    for o in vl.objects:
        if o is not None:
            o.select_set(False, view_layer=vl)
    for o in objets:
        o.select_set(True, view_layer=vl)
        for collection in (o.data.vertices, o.data.edges, o.data.polygons):  # tout sélectionné avant le mode édition
            collection.foreach_set("select", [True] * len(collection))
    vl.objects.active = objets[0]
    marge = ECART_PX / taille
    with bpy.context.temp_override(scene=sc, view_layer=vl, active_object=objets[0], object=objets[0],
                                   selected_objects=objets, selected_editable_objects=objets):
        bpy.ops.object.mode_set(mode="EDIT")
    if objets[0].mode != "EDIT":
        raise RuntimeError("UV_CUISSON : le mode édition n'a pas pu être ouvert")
    contexte = dict(scene=sc, view_layer=vl, active_object=objets[0], object=objets[0], edit_object=objets[0],
                    selected_objects=objets, selected_editable_objects=objets, objects_in_mode=objets)
    with bpy.context.temp_override(**contexte):
        bpy.ops.uv.smart_project(angle_limit=1.15192, island_margin=marge, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode="OBJECT")
    ponderer(objets, poids or {})  # en mode objet : les UV du maillage sont à jour
    with bpy.context.temp_override(**contexte):
        bpy.ops.object.mode_set(mode="EDIT")
    with bpy.context.temp_override(**contexte):
        # Îlots tournés sur leur plus petit rectangle, posés à l'horizontale ou à la verticale (en biais, les îlots
        # laissaient des vides entre eux)
        bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=marge, **RANGEMENT)
        bpy.ops.object.mode_set(mode="OBJECT")
    # Contrôle : surface d'UV occupée (doit rester sous 1) et aucun îlot hors du carré
    surface, hors = 0.0, 0
    for o in objets:
        me = o.data
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers["UV_CUISSON"].data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
        hors += int(((uv < -1e-4) | (uv > 1 + 1e-4)).any(axis=1).sum())
        for p in me.polygons:
            pts = uv[p.loop_start:p.loop_start + p.loop_total]
            surface += 0.5 * abs(float(np.dot(pts[:, 0], np.roll(pts[:, 1], -1)) - np.dot(pts[:, 1], np.roll(pts[:, 0], -1))))
        me.uv_layers.active = me.uv_layers["UVMap"]
        me.uv_layers["UVMap"].active_render = True
    if hors:
        raise ValueError(f"UV_CUISSON : {hors} coins d'UV hors du carré 0..1")
    return {"surface_uv_occupee": round(surface, 3), "texels_par_metre": densites(objets, taille)}


def densites(objets, taille: int) -> dict:
    """Texels par mètre (linéaire) de chaque objet : racine du rapport aire d'UV × taille² / aire réelle."""
    res = {}
    for o in objets:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        couche = bm.loops.layers.uv["UV_CUISSON"]
        reelle, uv = 0.0, 0.0
        for f in bm.faces:
            reelle += f.calc_area()
            pts = [boucle[couche].uv for boucle in f.loops]
            uv += 0.5 * abs(sum(pts[i].x * pts[i - 1].y - pts[i - 1].x * pts[i].y for i in range(len(pts))))
        bm.free()
        res[o.name] = round((uv * taille * taille / max(reelle, 1e-9)) ** 0.5)
    return res


def cacher_mobiles(caches_en_plus=()) -> list:
    """Avatar, manteau, chaise (et ce qu'on ajoute) : ni cuits ni porteurs d'ombre. Renvoie ceux qui ont été cachés."""
    mobiles = set(bpy.data.collections["AVATAR_TEST"].all_objects)
    mobiles |= {bpy.data.objects[n] for n in ("CHAISE_PIVOT", "CHAISE_BASE", *caches_en_plus) if n in bpy.data.objects}
    caches = [o for o in mobiles if not o.hide_render]
    for o in caches:
        o.hide_render = True
    return caches


def atlas(sc: bpy.types.Scene, nom: str, noms: list, poids: dict | None = None, echelle_imposee: float | None = None,
          taille: int = TAILLE_ATLAS) -> dict:
    """Un atlas de lumière : élagage, UV_CUISSON pondérées, cuisson, débruitage, 8 bits, matière non éclairée.
    `poids` remplace POIDS ; `echelle_imposee` remplace l'échelle propre de l'atlas (un second atlas cuit à la même
    échelle que le premier garde un seul facteur de lumière dans le site : étape L2)."""
    objets = [bpy.data.objects[n] for n in noms]
    retirees = elaguer(objets)
    uv = uv_cuisson(sc, objets, POIDS if poids is None else poids, taille)
    img = image_flottante(f"CUISSON_{nom}", taille)
    for mat in {s.material for o in objets for s in o.material_slots if s.material}:
        cible(mat, img, "UV_CUISSON")
    caches = cacher_mobiles((SPHERE["nom"],))
    commun.cycles(sc, ECHANTILLONS)
    sc.render.bake.use_selected_to_active = False
    # Cycles cuit le long de la couche d'UV ACTIVE (pas celle du nœud image) : UV_CUISSON le temps de la cuisson
    for o in objets:
        o.data.uv_layers.active = o.data.uv_layers["UV_CUISSON"]
    cuire(sc, objets, "COMBINED", {"DIRECT", "INDIRECT", "DIFFUSE", "TRANSMISSION", "EMIT"})
    for o in objets:
        o.data.uv_layers.active = o.data.uv_layers["UVMap"]
    for o in caches:
        o.hide_render = False
    retirer_cibles(objets)
    brut = pixels(img)[..., :3]
    lisse = debruiter(img)[..., :3]
    # Contrôle : la cuisson brute, à la même échelle, pour voir ce que le débruitage a changé
    diag = {"centiles_brut": [round(float(v), 5) for v in np.percentile(brut.max(axis=2), [1, 50, 90, 99.9])],
            "centiles_debruite": [round(float(v), 5) for v in np.percentile(lisse.max(axis=2), [1, 50, 90, 99.9])]}
    # Bords des îlots refaits depuis l'intérieur (coutures sombres, étape L) ; texels des îlots pour le centile
    utiles = couverture(objets, "UV_CUISSON", taille)
    lisse, brut = reparer_bords(lisse, utiles), reparer_bords(brut, utiles)
    centile = float(np.percentile(lisse.max(axis=2)[utiles], 99.9))
    echelle = 1.0 / max(centile, 1e-6) if echelle_imposee is None else echelle_imposee
    rng = np.random.default_rng(7)
    tramage = (rng.random(lisse.shape, dtype=np.float32) - rng.random(lisse.shape, dtype=np.float32)) * 0.5  # triangulaire ±½ niveau
    rgb8 = np.clip(np.round(srgb(np.clip(lisse * echelle, 0.0, 1.0)) * 255.0 + tramage), 0, 255).astype(np.uint8)
    # Lus et écrits dans le même sens (Blender part du bas) : pas de retournement
    fichier = enregistrer_8bits(f"CUISSON_{nom}_8", rgb8, "sRGB")
    enregistrer_8bits(f"CUISSON_{nom}_BRUT", np.clip(np.round(srgb(np.clip(brut * echelle, 0, 1)) * 255), 0, 255).astype(np.uint8), "sRGB")
    bpy.data.images.remove(img)  # l'image flottante n'a pas à rester dans scene.blend
    materiau_non_eclaire(f"MAT_CUISSON_{nom}", bpy.data.images[f"CUISSON_{nom}_8"], "UV_CUISSON")
    return {"fichier": os.path.relpath(fichier, commun.RACINE).replace("\\", "/"), "taille": taille, "echantillons": ECHANTILLONS,
            "faces_retirees": retirees, "triangles": commun.triangles(objets),
            "centile_999": round(centile, 4), "echelle_vers_8bits": round(echelle, 4), "multiplier_dans_le_site": round(1 / echelle, 4),
            "ecrete_pct": round(float((lisse.max(axis=2)[utiles] * echelle > 1).mean() * 100), 3),
            "bruit_retire_moyen": round(float(np.abs(brut - lisse)[utiles].mean()), 5), "objets": noms, **uv, **diag}


def rangees_de_sommets(obj: bpy.types.Object, pas: float) -> None:
    """Coupe l'objet par des plans horizontaux et verticaux tous les `pas` mètres (sommets pour la cuisson par sommet).
    Rejouable : les coupes déjà faites ne sont pas refaites (TOLERANCE_COUPE)."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    lo = [min(v.co[i] for v in bm.verts) for i in range(3)]
    hi = [max(v.co[i] for v in bm.verts) for i in range(3)]
    for i in (0, 2):  # x (entraits) et z (chevrons)
        axe = Vector([1.0 if j == i else 0.0 for j in range(3)])
        k = lo[i] + pas
        while k < hi[i]:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=TOLERANCE_COUPE, plane_co=axe * k, plane_no=axe)
            k += pas
    bm.transform(obj.matrix_world.inverted())
    bm.to_mesh(obj.data)
    bm.free()


def cuisson_sommets(sc: bpy.types.Scene, noms: list, echelle: float) -> dict:
    """Lumière cuite dans une couleur par coin de face (CUISSON, linéaire), à l'échelle de l'atlas : le site
    la multiplie par le même facteur. Pas de débruitage : chaque coin reçoit tous les échantillons."""
    objets = [bpy.data.objects[n] for n in noms]
    retirees = elaguer(objets)
    for o in objets:
        if o.name == "POUTRES":
            rangees_de_sommets(o, PAS_SOMMETS)
        couleurs = o.data.color_attributes
        attr = couleurs.get("CUISSON") or couleurs.new("CUISSON", "FLOAT_COLOR", "CORNER")
        couleurs.active_color = attr
    caches = cacher_mobiles((SPHERE["nom"],))
    commun.cycles(sc, ECHANTILLONS)
    cuire(sc, objets, "COMBINED", {"DIRECT", "INDIRECT", "DIFFUSE", "TRANSMISSION", "EMIT"}, cible_cuisson="VERTEX_COLORS")
    for o in caches:
        o.hide_render = False
    ecretes, total = 0, 0
    for o in objets:
        attr = o.data.color_attributes["CUISSON"]
        tab = np.empty(len(attr.data) * 4, np.float32)
        attr.data.foreach_get("color", tab)
        tab = tab.reshape(-1, 4)
        tab[:, :3] *= echelle
        ecretes += int((tab[:, :3].max(axis=1) > 1).sum())
        total += len(tab)
        tab[:, :3] = np.clip(tab[:, :3], 0.0, 1.0)
        attr.data.foreach_set("color", tab.ravel())
    mat = bpy.data.materials.get("MAT_CUISSON_SOMMETS") or bpy.data.materials.new("MAT_CUISSON_SOMMETS")
    nt = mat.node_tree
    nt.nodes.clear()
    attr_n = nt.nodes.new("ShaderNodeVertexColor")
    attr_n.layer_name = "CUISSON"
    nt.links.new(attr_n.outputs["Color"], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
    mat.use_fake_user = True
    return {"objets": noms, "triangles": commun.triangles(objets), "coins": total, "faces_retirees": retirees,
            "ecretes_pct": round(100 * ecretes / max(total, 1), 3), "echelle_vers_lineaire": round(echelle, 4)}


def sphere_controle(sc: bpy.types.Scene) -> dict:
    """Sphère grise (albédo SPHERE) cuite seule, posée sur le bureau entre la lampe et le clavier ; mise à l'échelle
    propre (sphere_8bits). Cachée dans les rendus et pendant la cuisson des atlas (pas d'ombre)."""
    c = commun.cotes()
    it, af = c["interieur"], commun.AFrame(c)
    x1 = it["siege"]["x"] - it["bordBureauDevantAssise"]
    y0 = it["siege"]["y"] + it["bureau"]["decalageY"]
    centre = (x1 - 0.3, y0 + 0.5, af.sol + it["plateau"] + SPHERE["rayon"])
    ancienne = bpy.data.objects.get(SPHERE["nom"])
    if ancienne is not None:
        bpy.data.meshes.remove(ancienne.data)
    me = bpy.data.meshes.new(SPHERE["nom"])
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=SPHERE["rayon"])
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(SPHERE["nom"], me)
    obj.location = centre
    bpy.data.collections["MOBILIER"].objects.link(obj)
    me.materials.append(commun.materiau("MAT_SPHERE_CONTROLE", SPHERE["albedo"], 1.0))
    me.uv_layers.new(name="UVMap")
    obj.hide_render = False
    caches = cacher_mobiles()
    vl = sc.view_layers[0]
    vl.update()
    for o in vl.objects:
        if o is not None:
            o.select_set(False, view_layer=vl)
    obj.select_set(True, view_layer=vl)
    vl.objects.active = obj
    contexte = dict(scene=sc, view_layer=vl, active_object=obj, object=obj, edit_object=obj, selected_objects=[obj],
                    selected_editable_objects=[obj], objects_in_mode=[obj])
    with bpy.context.temp_override(**contexte):
        bpy.ops.object.mode_set(mode="EDIT")
    with bpy.context.temp_override(**contexte):
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=1.15192, island_margin=0.02)
        bpy.ops.object.mode_set(mode="OBJECT")
    img = image_flottante("CUISSON_SPHERE", SPHERE["taille"])
    cible(me.materials[0], img, "UVMap")
    commun.cycles(sc, ECHANTILLONS)
    cuire(sc, [obj], "COMBINED", {"DIRECT", "INDIRECT", "DIFFUSE", "TRANSMISSION", "EMIT"})
    retirer_cibles([obj])
    for o in caches:
        o.hide_render = False
    obj.hide_render = True
    lisse = reparer_bords(debruiter(img)[..., :3], couverture([obj], "UVMap", SPHERE["taille"]))
    bpy.data.images.remove(img)
    return {"objet": SPHERE["nom"], "centre": [round(v, 3) for v in centre], "rayon": SPHERE["rayon"], "albedo": SPHERE["albedo"], "_lineaire": lisse}


def sphere_8bits(sphere: dict) -> dict:
    """La sphère à sa propre échelle, sans écrêtage : posée sous la lampe, elle reçoit jusqu'à 3 fois la lumière de la
    surface la plus claire de l'atlas ; à l'échelle de l'atlas, 43 % de ses texels étaient saturés (étape J) et la
    comparaison avec le code ne voulait plus rien dire. Son propre facteur (multiplier_dans_le_site) est dans cuisson.json."""
    lin = sphere.pop("_lineaire")
    # baseColorFactor du glTF ne dépasse pas 1 : au-delà d'une radiance de 1, quelques texels saturent (pourcentage noté)
    plafond = min(1.0, float(lin.max()))
    echelle = 1.0 / plafond
    rgb8 = np.clip(np.round(srgb(np.clip(lin * echelle, 0.0, 1.0)) * 255.0), 0, 255).astype(np.uint8)
    fichier = enregistrer_8bits("CUISSON_SPHERE_8", rgb8, "sRGB")
    materiau_non_eclaire("MAT_CUISSON_SPHERE", bpy.data.images["CUISSON_SPHERE_8"], "UVMap")
    return {**sphere, "fichier": os.path.relpath(fichier, commun.RACINE).replace("\\", "/"), "echelle_vers_8bits": round(echelle, 4),
            "multiplier_dans_le_site": round(plafond, 5), "radiance_max": round(float(lin.max()), 5),
            "ecrete_pct": round(float((lin.max(axis=-1) > plafond).mean() * 100), 3),
            "radiance_moyenne": round(float(lin.mean()), 5)}


def materiau_non_eclaire(nom: str, img: bpy.types.Image, uv: str) -> bpy.types.Material:
    """Couleur de l'image branchée directement sur la sortie : l'exporteur glTF en fait KHR_materials_unlit."""
    mat = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    nt = mat.node_tree
    nt.nodes.clear()
    carte = nt.nodes.new("ShaderNodeUVMap")
    carte.uv_map = uv
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(carte.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
    mat.use_fake_user = True  # aucun objet ne la porte dans scene.blend (l'export la pose) : sinon elle disparaît à l'enregistrement
    return mat


def uv_donnees(obj: bpy.types.Object) -> list:
    """Couche UV_DONNEES : (x, y) du monde ramenés à 0..1 sur l'emprise carrée du terrain. Renvoie [x0, x1, y0, y1].
    UVMap (en mètres, pour les tuiles des textures) reste la première couche : TEXCOORD_0 dans le glTF, UV_DONNEES
    devient TEXCOORD_1."""
    me = obj.data
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = (co.reshape(-1, 3) @ np.array(obj.matrix_world)[:3, :3].T) + np.array(obj.matrix_world.translation)
    x0, y0 = co[:, 0].min(), co[:, 1].min()
    cote = max(co[:, 0].max() - x0, co[:, 1].max() - y0)
    couche = me.uv_layers.get(UV_DONNEES) or me.uv_layers.new(name=UV_DONNEES)
    indices = np.zeros(len(me.loops), dtype=np.int64)
    me.loops.foreach_get("vertex_index", indices)
    uv = (co[indices][:, :2] - np.array([x0, y0])) / cote
    couche.data.foreach_set("uv", uv.ravel())
    return [round(float(v), 3) for v in (x0, x0 + cote, y0, y0 + cote)]


def emission_de(nom: str, branche) -> bpy.types.Material:
    """Matière temporaire : émission (force 1) de la valeur calculée par `branche(nt)`."""
    mat = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    nt = mat.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(branche(nt), em.inputs["Color"])
    nt.links.new(em.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
    return mat


def donnees_terrain(sc: bpy.types.Scene) -> dict:
    """Texture de données du terrain entier, cuite sur UV_DONNEES avec la cabane, les rochers et les sapins présents."""
    ancien = bpy.data.objects.get("TERRAIN_CARRE")  # carré d'essai de l'étape F : remplacé par le terrain entier
    if ancien is not None:
        bpy.data.meshes.remove(ancien.data)
    terrain = bpy.data.objects["TERRAIN"]
    me = terrain.data
    bornes = uv_donnees(terrain)
    actif = me.uv_layers.active.name
    me.uv_layers.active = me.uv_layers[UV_DONNEES]  # Cycles cuit le long de la couche UV active
    matieres = list(me.materials)

    def masque(canal: str):
        def branche(nt):
            a = nt.nodes.new("ShaderNodeAttribute")
            a.attribute_name = "MASQUE"
            sep = nt.nodes.new("ShaderNodeSeparateColor")
            nt.links.new(a.outputs["Color"], sep.inputs[0])
            return sep.outputs[canal]
        return branche

    def detail(nt):
        b = nt.nodes.new("ShaderNodeTexNoise")
        b.inputs["Scale"].default_value = 0.35  # coordonnées objet en mètres : taches de ~3 m
        b.inputs["Detail"].default_value = 6.0
        coords = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(coords.outputs["Object"], b.inputs["Vector"])
        return b.outputs["Fac"]

    couches = {}
    commun.cycles(sc, 256)
    temporaires = {"R": ("AO", None), "G": ("EMIT", emission_de("TMP_ROCHE", masque("Red"))),
                   "B": ("EMIT", emission_de("TMP_CHEMIN", masque("Green"))), "A": ("EMIT", emission_de("TMP_DETAIL", detail))}
    try:
        for canal, (genre, mat) in temporaires.items():
            img = image_flottante(f"DONNEES_{canal}", TAILLE_DONNEES)
            porteur = mat or bpy.data.materials.get("TMP_AO") or bpy.data.materials.new("TMP_AO")
            me.materials.clear()
            me.materials.append(porteur)
            cible(porteur, img, UV_DONNEES)
            cuire(sc, [terrain], genre, set())
            couches[canal] = pixels(img)[..., 0]
            bpy.data.images.remove(img)
    finally:  # le terrain retrouve sa matière et sa couche UV active, même si une cuisson échoue
        me.materials.clear()
        for m in matieres:
            me.materials.append(m)
        me.uv_layers.active = me.uv_layers[actif]
        for nom in ("TMP_ROCHE", "TMP_CHEMIN", "TMP_DETAIL", "TMP_AO"):
            if nom in bpy.data.materials:
                bpy.data.materials.remove(bpy.data.materials[nom])
    rgba = np.stack([couches[c] for c in "RGBA"], axis=2)
    rgba8 = np.clip(np.round(rgba * 255.0), 0, 255).astype(np.uint8)
    fichier = enregistrer_8bits("DONNEES_TERRAIN", rgba8, "Non-Color")
    return {"fichier": os.path.relpath(fichier, commun.RACINE).replace("\\", "/"), "taille": TAILLE_DONNEES, "uv": UV_DONNEES,
            "emprise_m": bornes, "canaux": {"R": "occlusion ambiante (portée 3 m)", "G": "roche (0 neige, 1 roche)",
                                            "B": "chemin tassé", "A": "variation fine (bruit, ~3 m)"},
            "moyennes": {c: round(float(couches[c].mean()), 3) for c in "RGBA"},
            "occlusion_p5": round(float(np.percentile(couches["R"], 5)), 3), "triangles": len(me.polygons)}


def main() -> dict:
    os.makedirs(DOSSIER, exist_ok=True)
    sc = bpy.data.scenes["INTERIEUR"]
    if os.environ.get("CUISSON_UV_SEUL") == "1":  # essai du rangement, sans cuire (scene.blend n'est pas à enregistrer)
        objets = [bpy.data.objects[n] for n in OBJETS_ATLAS]
        return {"faces_retirees": sum(elaguer(objets).values()), **uv_cuisson(sc, objets, POIDS, TAILLE_ATLAS)}
    sphere = sphere_controle(sc)  # d'abord : cachée ensuite, elle ne fait pas d'ombre dans l'atlas
    principal = atlas(sc, "INTERIEUR", OBJETS_ATLAS)
    echelle = principal["echelle_vers_8bits"]  # atlas de détail et sommets à la même échelle : un seul facteur dans le site
    detail = atlas(sc, "DETAIL", OBJETS_DETAIL, POIDS_DETAIL, echelle, TAILLE_DETAIL)
    infos = {"atlas": principal, "atlas_detail": detail, "sommets": cuisson_sommets(sc, OBJETS_SOMMETS, echelle),
             "sphere_controle": sphere_8bits(sphere)}
    # Texture de données du terrain : CUISSON_TERRAIN=0 la saute (on garde alors l'entrée de la cuisson précédente)
    fichier = os.path.join(DOSSIER, "cuisson.json")
    if os.environ.get("CUISSON_TERRAIN", "1") == "1":
        infos["donnees_terrain"] = donnees_terrain(bpy.data.scenes["EXTERIEUR"])
    elif os.path.exists(fichier):  # on garde l'entrée de la cuisson précédente
        with open(fichier, encoding="utf-8") as f:
            precedent = json.load(f).get("donnees_terrain")
        if precedent:
            infos["donnees_terrain"] = precedent
    with open(fichier, "w", encoding="utf-8") as f:
        json.dump(infos, f, ensure_ascii=False, indent=2)
    return infos


if __name__ == "__main__":
    __result__ = main()
