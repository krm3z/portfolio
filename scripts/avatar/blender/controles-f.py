"""Phase 02 · contrôles F2 et F3 (exécuté DANS Blender, après etape-f.py).

Méthode du skill blender-motion-state-inspection : des faits mesurés image par image avant toute
capture. Positions du monde lues sur l'armature et sur le maillage évalué (modificateur Armature).

F2 : face vers -Y, pieds au sol, glissement des pieds, mains qui traversent le corps, boucle de walk,
     échelle des os (vérifiée à l'import : les courbes d'échelle valent toutes 1).
F3 : chaise de test (assise 0,48 m), bureau (plateau 0,75 m, clavier 0,76 m, à 0,30 m du bord) : le mobilier du brief,
     gardé pour refaire la comparaison. Le mobilier validé (27/11/2026) est dans avatar-offsets.json → assise.mobilier_valide ;
     décalage de la racine de chaque clip assis par rapport à ANCHOR_SEAT, jonctions des clips,
     doigts au-dessus des touches dans typing.
"""

import math

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OS_BRAS = ("Shoulder", "Arm", "ForeArm", "Hand")  # tout os dont le nom contient l'un de ces mots (doigts compris)
SEUIL_TRAVERSEE = 0.01   # m : une main plus profonde dans le corps est une traversée
ASSISE = 0.48            # m : hauteur de l'assise de la chaise de test
PLATEAU = 0.75           # m
CLAVIER_HAUT = 0.76      # m : dessus des touches
CLAVIER_DU_BORD = 0.30   # m : centre du clavier → bord du bureau côté avatar
RECUL_ASSISE = 0.05      # m : hanches 5 cm en arrière du centre de l'assise (vers le dossier)


def os_dominant(obj) -> np.ndarray:
    """Nom de l'os qui pèse le plus sur chaque sommet (pose de repos)."""
    noms = {g.index: g.name for g in obj.vertex_groups}
    res = []
    for v in obj.data.vertices:
        g = max(v.groups, key=lambda x: x.weight) if v.groups else None
        res.append(noms[g.group] if g else "")
    return np.array(res)


def est_bras(nom: str) -> bool:
    return any(m in nom for m in OS_BRAS)


def coords_evaluees(obj) -> np.ndarray:
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    ev.to_mesh_clear()
    m = np.array(obj.matrix_world)
    return co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]


def jouer(arm, action, image: float) -> None:
    arm.animation_data.action = action
    bpy.context.scene.frame_set(int(image), subframe=image - int(image))


def tete_os(arm, nom: str) -> np.ndarray:
    return np.array((arm.matrix_world @ arm.pose.bones[nom].head)[:])


def queue_os(arm, nom: str) -> np.ndarray:
    return np.array((arm.matrix_world @ arm.pose.bones[nom].tail)[:])


def triangles(obj) -> np.ndarray:
    me = obj.data
    me.calc_loop_triangles()
    t = np.empty(len(me.loop_triangles) * 3, dtype=np.int64)
    me.loop_triangles.foreach_get("vertices", t)
    return t.reshape(-1, 3)


DIRECTIONS = [Vector(d) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]


def dedans(arbre, normales_tri: np.ndarray, p: Vector) -> bool:
    """Point dans le corps : la majorité des 6 rayons touchent d'abord une face par l'intérieur.

    Le corps sans un bras a un trou à l'épaule ; un rayon qui sort par ce trou ne touche rien et
    compte « dehors ». Plus fiable que le signe de la normale la plus proche, faux près des trous."""
    votes = 0
    for d in DIRECTIONS:
        loc, _, i, _ = arbre.ray_cast(p, d)
        if loc is not None and float(np.dot(normales_tri[i], d[:])) > 0:
            votes += 1
    return votes >= 4


def mesurer_clip(arm, peau, action, pas_traversee: int = 3) -> dict:
    """Mesures image par image d'un clip : sol, pieds, hanches, mains dans le corps.

    Chaque main est testée contre le corps privé de son propre bras (épaule, bras, avant-bras, main,
    doigts) ; l'autre bras compte : une main qui traverse l'autre avant-bras est une faute aussi."""
    dominant = os_dominant(peau)
    tri = triangles(peau)
    debut, fin = (int(x) for x in action.frame_range)
    images = list(range(debut, fin + 1))
    cotes = {}
    for c in ("Left", "Right"):
        propre = np.array([n.startswith(c) and est_bras(n) for n in dominant])
        cotes[c] = (tri[~propre[tri].any(axis=1)], np.flatnonzero(np.array([n.startswith(c + "Hand") for n in dominant]))[::4])
    z_min, pieds, hanches, traversees = [], [], [], []
    for k, f in enumerate(images):
        jouer(arm, action, f)
        co = coords_evaluees(peau)
        z_min.append(float(co[:, 2].min()))
        pieds.append([tete_os(arm, n) for n in ("LeftFoot", "RightFoot", "LeftToeBase", "RightToeBase")])
        hanches.append(tete_os(arm, "Hips"))
        if k % pas_traversee == 0:
            pire = 0.0
            for corps, echantillon in cotes.values():
                arbre = BVHTree.FromPolygons(co.tolist(), corps.tolist())
                a, b, c_ = co[corps[:, 0]], co[corps[:, 1]], co[corps[:, 2]]
                n = np.cross(b - a, c_ - a)
                n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
                for i in echantillon:
                    p = Vector(co[i])
                    if dedans(arbre, n, p):
                        pire = max(pire, arbre.find_nearest(p)[3])
            traversees.append((f, pire))
    return {"images": images, "z_min": np.array(z_min), "pieds": np.array(pieds), "hanches": np.array(hanches),
            "traversees": traversees}


def bilan_f2(arm, peau, action, est_marche: bool) -> dict:
    m = mesurer_clip(arm, peau, action)
    pieds = m["pieds"]  # images × 4 os × xyz
    res = {"sol_min_cm": round(float(m["z_min"].min()) * 100, 2), "sol_max_cm": round(float(m["z_min"].max()) * 100, 2)}
    pire = max(m["traversees"], key=lambda x: x[1])
    res["main_dans_le_corps_max_cm"] = round(pire[1] * 100, 2)
    res["image_pire"] = pire[0]
    res["images_traversee"] = sum(1 for _, d in m["traversees"] if d > SEUIL_TRAVERSEE)
    if est_marche:
        # Pied d'appui : le plus bas des deux ; sur place, il recule à la vitesse de la marche
        bas = np.where(pieds[:, 0, 2] < pieds[:, 1, 2], 0, 1)
        y = pieds[np.arange(len(bas)), bas, 1]
        vitesse = np.diff(y) * bpy.context.scene.render.fps
        appui = vitesse[np.abs(np.diff(bas)) == 0]
        res["vitesse_recul_pied_m_s"] = round(float(np.median(appui)), 3)
        res["boucle"] = ecart_boucle(arm, action)
    else:
        derive = np.linalg.norm(pieds[:, :, :2] - pieds[0, :, :2], axis=2).max()
        res["glissement_pieds_cm"] = round(float(derive) * 100, 2)
    res["hanches_deplacement_cm"] = round(float(np.linalg.norm(m["hanches"] - m["hanches"][0], axis=1).max()) * 100, 1)
    return res


def ecart_boucle(arm, action) -> dict:
    """Première et dernière image : rotation de chaque os (degrés) et position des hanches."""
    debut, fin = (int(x) for x in action.frame_range)
    poses = []
    for f in (debut, fin):
        jouer(arm, action, f)
        poses.append({pb.name: (pb.matrix_basis.to_quaternion(), pb.matrix_basis.to_translation()) for pb in arm.pose.bones})
    angle = max(math.degrees(poses[0][n][0].rotation_difference(poses[1][n][0]).angle) for n in poses[0])
    hanches = (poses[0]["Hips"][1] - poses[1]["Hips"][1]).length
    return {"rotation_max_deg": round(angle, 3), "hanches_mm": round(hanches * 1000, 2)}


def face_vers_moins_y(arm, peau) -> dict:
    """Pose de repos : orteils devant les chevilles et nez devant la tête, côté -Y."""
    arm.animation_data.action = None
    pieds = queue_os(arm, "LeftFoot")[1] - tete_os(arm, "LeftFoot")[1]
    co = coords_evaluees(peau)
    tete = co[co[:, 2] > co[:, 2].max() - 0.25]
    return {"pied_vers_y": round(float(pieds), 3), "visage_y_min": round(float(tete[:, 1].min()), 3),
            "arriere_tete_y_max": round(float(tete[:, 1].max()), 3), "ok": bool(pieds < 0 and abs(tete[:, 1].min()) > tete[:, 1].max())}


# ---------- F3 : assise ----------

def contact_assise(arm, peau, action, image: float) -> dict:
    """Dessous des cuisses (sommets des hanches et des cuisses), hanches et bouts des doigts à une image."""
    dominant = os_dominant(peau)
    cuisses = np.isin(dominant, ("Hips", "LeftUpLeg", "RightUpLeg"))
    jouer(arm, action, image)
    co = coords_evaluees(peau)
    c = co[cuisses]
    hanches = tete_os(arm, "Hips")
    # Contact avec l'assise : les sommets les plus bas des fesses et du haut des cuisses (près des hanches en y)
    pres = c[np.abs(c[:, 1] - hanches[1]) < 0.20]
    bouts = [queue_os(arm, f"{c_}Hand{d}3") for c_ in ("Left", "Right") for d in ("Index", "Middle", "Ring")
             if f"{c_}Hand{d}3" in arm.pose.bones]
    return {"dessous_cuisses_z": float(np.percentile(pres[:, 2], 1)), "hanches": hanches,
            "bouts_doigts": np.array(bouts) if bouts else None}


def traversee_bras(arm, peau, action, pas: int = 3) -> dict:
    """Avant-bras et mains dans le corps (le corps privé du bras testé), image par image.

    Le haut du bras touche toujours le torse à l'aisselle : seuls l'avant-bras et la main comptent."""
    dominant = os_dominant(peau)
    tri = triangles(peau)
    cotes = {}
    for c in ("Left", "Right"):
        propre = np.array([n.startswith(c) and est_bras(n) for n in dominant])
        testes = np.flatnonzero(np.array([n.startswith(c + "ForeArm") or n.startswith(c + "Hand") for n in dominant]))[::5]
        cotes[c] = (tri[~propre[tri].any(axis=1)], testes)
    debut, fin = (int(x) for x in action.frame_range)
    pires = []
    for f in range(debut, fin + 1, pas):
        jouer(arm, action, f)
        co = coords_evaluees(peau)
        pire = 0.0
        for corps, testes in cotes.values():
            arbre = BVHTree.FromPolygons(co.tolist(), corps.tolist())
            a, b, c_ = co[corps[:, 0]], co[corps[:, 1]], co[corps[:, 2]]
            n = np.cross(b - a, c_ - a)
            n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
            for i in testes:
                p = Vector(co[i])
                if dedans(arbre, n, p):
                    pire = max(pire, arbre.find_nearest(p)[3])
        pires.append((f, pire))
    pire = max(pires, key=lambda x: x[1])
    return {"max_cm": round(pire[1] * 100, 2), "image": pire[0],
            "images_au_dela_1cm": sum(1 for _, d in pires if d > SEUIL_TRAVERSEE), "images_testees": len(pires)}


def boite(nom: str, dims: tuple, centre: tuple, collection) -> object:
    me = bpy.data.meshes.new(nom)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * dims[0] + centre[0], v.co.y * dims[1] + centre[1], v.co.z * dims[2] + centre[2]))
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(nom, me)
    collection.objects.link(obj)
    return obj


def creer_mobilier(y_bureau_bord: float, assise: float = ASSISE, x_clavier: float = 0.0, plateau: float = PLATEAU,
                   clavier_haut: float = CLAVIER_HAUT, clavier_du_bord: float = CLAVIER_DU_BORD,
                   origine: tuple = (0.0, 0.0)) -> dict:
    """Chaise de test (ANCHOR_SEAT au centre du dessus de l'assise) et bureau avec clavier.

    L'avatar regarde -Y : le bureau est devant lui ; son bord proche est à y_bureau_bord du centre de
    l'assise. `origine` déplace tout l'ensemble (x, y) : l'avatar reste à l'origine pour l'export."""
    col = bpy.data.collections.get("TEST_ASSISE") or bpy.data.collections.new("TEST_ASSISE")
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    ox, oy = origine
    boite("CHAISE_TEST_assise", (0.46, 0.44, 0.04), (ox, oy, assise - 0.02), col)
    boite("CHAISE_TEST_dossier", (0.42, 0.03, 0.40), (ox, oy + 0.235, assise + 0.22), col)
    for sx in (-1, 1):
        for sy in (-1, 1):
            boite(f"CHAISE_TEST_pied_{sx:+d}{sy:+d}", (0.03, 0.03, assise - 0.04), (ox + 0.2 * sx, oy + 0.19 * sy, (assise - 0.04) / 2), col)
    profondeur = 0.60
    yc = oy + y_bureau_bord - profondeur / 2
    boite("BUREAU_TEST_plateau", (1.20, profondeur, 0.03), (ox, yc, plateau - 0.015), col)
    for sx in (-1, 1):
        boite(f"BUREAU_TEST_pied_{sx:+d}", (0.04, 0.55, plateau - 0.03), (ox + 0.56 * sx, yc, (plateau - 0.03) / 2), col)
    y_clavier = oy + y_bureau_bord - clavier_du_bord
    boite("BUREAU_TEST_clavier", (0.44, 0.14, clavier_haut - plateau), (ox + x_clavier, y_clavier, (plateau + clavier_haut) / 2), col)
    for nom, pos in (("ANCHOR_SEAT", (ox, oy, assise)), ("ANCHOR_KEYBOARD", (ox + x_clavier, y_clavier, clavier_haut))):
        e = bpy.data.objects.new(nom, None)
        e.empty_display_type = "PLAIN_AXES"
        e.empty_display_size = 0.08
        e.location = pos
        col.objects.link(e)
    return {"bord_bureau_y": round(oy + y_bureau_bord, 3), "clavier_y": round(y_clavier, 3)}


def analyser_assise(arm, peau, actions: dict) -> dict:
    """Position assise de chaque clip, sans décalage : contact des cuisses, hanches au début et à la fin."""
    res = {}
    for nom, action in actions.items():
        debut, fin = action.frame_range
        a = contact_assise(arm, peau, action, debut)
        b = contact_assise(arm, peau, action, fin)
        res[nom] = {"debut": {"cuisses_z": a["dessous_cuisses_z"], "hanches": a["hanches"]},
                    "fin": {"cuisses_z": b["dessous_cuisses_z"], "hanches": b["hanches"]}}
    return res


def doigts_typing(arm, action, decalage: np.ndarray, pas: int = 5) -> dict:
    """Bouts des doigts pendant typing (racine décalée) : hauteur minimale et centre au-dessus du clavier."""
    debut, fin = (int(x) for x in action.frame_range)
    bouts = []
    for f in range(debut, fin + 1, pas):
        jouer(arm, action, f)
        for c in ("Left", "Right"):
            for d in ("Index", "Middle", "Ring", "Pinky"):
                bouts.append(queue_os(arm, f"{c}Hand{d}3") + decalage)
    bouts = np.array(bouts)
    return {"z_min": float(bouts[:, 2].min()), "z_p5": float(np.percentile(bouts[:, 2], 5)), "z_mediane": float(np.median(bouts[:, 2])),
            "centre_xy": bouts[:, :2].mean(axis=0), "largeur": float(np.ptp(bouts[:, 0]))}
