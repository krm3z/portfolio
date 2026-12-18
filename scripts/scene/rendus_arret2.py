"""Rendus de l'arrêt 2 : vraie lumière de la nuit tombée, en Cycles (le fichier n'est pas modifié).

  blender.exe --background blender/scene.blend --python scripts/scene/rendus_arret2.py [-- nom1 nom2 ...]

Sortie : making-of/phase-03/arret2/brut/*.png et rendus.json (avec, pour chaque vue intérieure, la position du
visage en pixels : scripts/scene-arret2.mjs y mesure la luminance pour vérifier qu'il est lisible).
"""

import json
import math
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
import commun  # noqa: E402
import rendus_blockout as rb  # noqa: E402
import eclairage  # noqa: E402
import rendus_corrections as rc  # noqa: E402

rb.SORTIE = commun.chemin("making-of", "phase-03", "arret2", "brut")
ECHANTILLONS = 160

# nom du rendu → (scène, caméra, taille, pose)
VUES = {
    "nuit-accueil": ("INTERIEUR", "CAM_ACCUEIL", rb.BUREAU, "assis"),
    "nuit-accueil-mobile": ("INTERIEUR", "CAM_ACCUEIL_MOBILE", rb.MOBILE, "assis"),
    "nuit-apropos": ("INTERIEUR", "CAM_APROPOS", rb.BUREAU, "assis"),
    "nuit-competences": ("INTERIEUR", "CAM_COMPETENCES", rb.BUREAU, "frappe"),
    "nuit-arrivee": ("EXTERIEUR", "CAM_ARRIVEE", rb.BUREAU, "assis"),
    "nuit-arrivee-mobile": ("EXTERIEUR", "CAM_ARRIVEE_MOBILE", rb.MOBILE, "assis"),
    "nuit-genese": ("EXTERIEUR", "CAM_GENESE", rb.BUREAU, "assis"),
    "nuit-contact": ("INTERIEUR", "CAM_CONTACT", rb.BUREAU, "debout"),
    "nuit-contact-mobile": ("INTERIEUR", "CAM_CONTACT_MOBILE", rb.MOBILE, "debout"),
}


def tete() -> Vector:
    """Centre du visage : tête de l'os Head, 8 cm plus haut (entre les yeux et la bouche)."""
    rig = bpy.data.objects["RIG_interieur"]
    os_tete = next(b for b in rig.pose.bones if b.name.split(":")[-1] == "Head")
    return rig.matrix_world @ os_tete.head + Vector((0.0, 0.0, 0.08))


def visage_en_pixels(sc: bpy.types.Scene, camera: str) -> list:
    bpy.context.view_layer.update()
    sc.view_layers[0].update()
    co = world_to_camera_view(sc, bpy.data.objects[camera], tete())
    return [round(co.x * sc.render.resolution_x), round((1 - co.y) * sc.render.resolution_y)]


def ciel_par_elevation(sc: bpy.types.Scene, camera: str, haut_deg: float = 30.0) -> None:
    """Le dégradé du ciel suit la hauteur angulaire (horizon à 0°, haut du ciel à haut_deg), pas la hauteur dans
    l'image : sinon le ciel est déjà sombre au-dessus des crêtes et les montagnes ressortent en clair."""
    cam = bpy.data.objects[camera]
    coins = cam.data.view_frame(scene=sc)
    haut = sorted(coins, key=lambda v: v.y)[2:]
    bas = sorted(coins, key=lambda v: v.y)[:2]
    milieu_haut, milieu_bas = (haut[0] + haut[1]) / 2, (bas[0] + bas[1]) / 2
    rot = cam.matrix_world.to_3x3()

    def elevation(y: float) -> float:
        d = rot @ (milieu_bas + (milieu_haut - milieu_bas) * y)
        return math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))

    echantillons = [(-3 + i * 0.01, elevation(-3 + i * 0.01)) for i in range(701)]

    def y_pour(cible: float) -> float:
        for (y0, e0), (y1, e1) in zip(echantillons, echantillons[1:]):
            if e0 <= cible <= e1:
                return y0 + (y1 - y0) * (cible - e0) / (e1 - e0)
        return 4.0
    plage = next(n for n in sc.compositing_node_group.nodes if n.bl_idname == "ShaderNodeMapRange")
    plage.inputs["From Min"].default_value = y_pour(0.0)
    plage.inputs["From Max"].default_value = y_pour(haut_deg)


def preparer() -> None:
    nuit = rb.ambiance_nuit()
    ciel = eclairage.monde_nuit(nuit)
    for sc in bpy.data.scenes:
        sc.world = ciel
        sc.view_layers[0].material_override = None
        rb.compositeur_nuit(sc, nuit)
        commun.cycles(sc, ECHANTILLONS)
        sc.cycles.film_transparent_glass = False
    bpy.data.objects["FENETRE"].hide_render = False


def poser(pose: str, c: dict) -> None:
    rig = bpy.data.objects["RIG_interieur"]
    if pose == "debout":
        a = c["ancresInterieur"]["ANCHOR_CONTACT"]
        cible = (a["x"] + a["regard"][0], a["y"] + a["regard"][1])
        rc.avatar_debout(rig, (a["x"], a["y"], a["z"]), cible)
    else:
        rb.poser_avatar(frappe=(pose == "frappe"))


def main() -> dict:
    os.makedirs(rb.SORTIE, exist_ok=True)
    demandes = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(VUES)
    c = commun.cotes()
    preparer()
    infos = {}
    # Les poses assises d'abord : « debout » détache l'avatar de la chaise
    for nom in sorted(demandes, key=lambda n: VUES[n][3] == "debout"):
        scene, camera, taille, pose = VUES[nom]
        sc = bpy.data.scenes[scene]
        poser(pose, c)
        sc.render.resolution_x, sc.render.resolution_y = taille
        ciel_par_elevation(sc, camera)
        rb.rendre(sc, camera, taille, nom)
        infos[nom] = {"camera": camera, "taille": list(taille), "visage_px": visage_en_pixels(sc, camera) if scene == "INTERIEUR" else None}
    with open(os.path.join(rb.SORTIE, "rendus.json"), "w", encoding="utf-8") as f:
        json.dump(infos, f, ensure_ascii=False, indent=2)
    return infos


if __name__ == "__main__":
    print("RESULTAT " + json.dumps(main(), ensure_ascii=False))
