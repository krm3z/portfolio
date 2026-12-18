"""Rendus des corrections de l'arrêt 1 (réponse de Kerem : prompts/03-reponses-arret1.md). Argile, sans fenêtre :

  blender.exe --background blender/scene.blend --python scripts/scene/rendus_corrections.py

Le fichier n'est pas modifié. Sortie : making-of/phase-03/corrections-arret1/brut/*.png et rendus.json.
1. Contact, options A et B (scene-cotes.json → propositionsContact) : avatar debout, clip wave à l'image où la main
   droite est la plus haute ; bureau et mobile. Option B : porte ouverte.
2. CAM_COMPETENCES (bureau) et 3. CAM_ARRIVEE_MOBILE recadrées.
4. GENESE, LARGE, gros plan du pied du pan droit (congère) et vue de dessus (amas de rochers).
"""

import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(__file__))
import commun  # noqa: E402
import rendus_blockout as rb  # noqa: E402

rb.SORTIE = commun.chemin("making-of", "phase-03", "corrections-arret1", "brut")


def camera_temporaire(sc: bpy.types.Scene, nom: str, position, cible, focale: float) -> str:
    donnees = bpy.data.cameras.new(nom)
    donnees.lens = focale
    donnees.sensor_fit = "HORIZONTAL"
    donnees.sensor_width = 36.0
    donnees.clip_start = 0.05
    donnees.clip_end = 2000.0
    obj = bpy.data.objects.new(nom, donnees)
    obj.location = Vector(position)
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = (Vector(cible) - Vector(position)).to_track_quat("-Z", "Y")
    sc.collection.objects.link(obj)
    return nom


def image_coucou(rig: bpy.types.Object) -> int:
    """Image du clip wave où la main droite est la plus haute (le geste se lit sur une image fixe)."""
    rb.jouer("wave", 1)
    action = rig.animation_data.action
    inte = bpy.data.scenes["INTERIEUR"]
    meilleure, haut = 1, -math.inf
    for f in range(int(action.frame_range[0]), int(action.frame_range[1]) + 1):
        inte.frame_set(f)
        dg = inte.view_layers[0].depsgraph
        ev = rig.evaluated_get(dg)
        z = (ev.matrix_world @ ev.pose.bones["RightHand"].head).z
        if z > haut:
            meilleure, haut = f, z
    return meilleure


def avatar_debout(rig: bpy.types.Object, position, regard_vers) -> int:
    """Détache l'avatar de la chaise et le pose debout, tourné vers `regard_vers` (son -Y local regarde là)."""
    rig.parent = None
    direction = Vector((regard_vers[0] - position[0], regard_vers[1] - position[1], 0.0)).normalized()
    rig.matrix_world = Matrix.Translation(Vector(position)) @ direction.to_track_quat("-Y", "Z").to_matrix().to_4x4()
    image = image_coucou(rig)
    rb.jouer("wave", image)
    return image


def main() -> dict:
    os.makedirs(rb.SORTIE, exist_ok=True)
    c = commun.cotes()
    ext, inte = bpy.data.scenes["EXTERIEUR"], bpy.data.scenes["INTERIEUR"]
    fichiers = []
    rb.preparer_argile()

    # 2 et 3 : cadrages corrigés, avatar assis tel que dans le fichier
    rb.poser_avatar(frappe=True)
    fichiers.append(rb.rendre(inte, "CAM_COMPETENCES", rb.BUREAU, "competences"))
    rb.poser_avatar(frappe=False)
    fichiers.append(rb.rendre(ext, "CAM_ARRIVEE_MOBILE", rb.MOBILE, "arrivee-mobile"))

    # 4 : rochers et congère
    fichiers.append(rb.rendre(ext, "CAM_GENESE", rb.BUREAU, "genese"))
    fichiers.append(rb.rendre(ext, "CAM_LARGE", rb.BUREAU, "large"))
    pied = camera_temporaire(ext, "CAM_PIED_DU_PAN", (7.0, -4.8, 1.7), (3.0, 0.8, 0.5), 35)
    fichiers.append(rb.rendre(ext, pied, rb.BUREAU, "pied-du-pan"))
    vues = rb.cameras_dessus()
    ext.render.engine = "BLENDER_WORKBENCH"
    ext.display.shading.light = "FLAT"
    ext.display.shading.color_type = "MATERIAL"
    ext.display.shading.show_object_outline = True
    ext.view_layers[0].material_override = None
    fichiers.append(rb.rendre(ext, "DESSUS_TERRAIN", (1600, 1600), "dessus-terrain", 16))
    ext.render.engine = "BLENDER_EEVEE"
    ext.view_layers[0].material_override = rb.argile()

    # 1 : contact, options A et B, avatar debout qui fait coucou
    rig = bpy.data.objects["RIG_interieur"]
    images = {}
    for cle, option in c["propositionsContact"].items():
        if not isinstance(option, dict):
            continue
        av = option["avatar"]
        images[cle] = avatar_debout(rig, av["position"], av["regardVers"])
        porte = bpy.data.objects["PORTE"]
        porte.rotation_euler = (0.0, 0.0, math.radians(option["porte"]))
        sc = inte if cle == "A" else ext  # B est vu de dehors, depuis le perron
        for variante, taille in (("camera", rb.BUREAU), ("mobile", rb.MOBILE)):
            cam = option[variante]
            nom = camera_temporaire(sc, f"CAM_CONTACT_{cle}_{variante.upper()}", cam["position"], cam["cible"], cam["focale"])
            suffixe = "" if variante == "camera" else "-mobile"
            fichiers.append(rb.rendre(sc, nom, taille, f"contact-{cle.lower()}{suffixe}"))
        porte.rotation_euler = (0.0, 0.0, 0.0)

    amas = [[float(v) for v in a] for a in bpy.data.collections["DECOR"].get("amas_rochers", [])]
    infos = {"fichiers": [os.path.basename(f) for f in fichiers], "image_coucou": images, "amas_rochers": amas,
             "vue_dessus": {"centre": [0, 0], "echelle_m": 130.0, "pixels": 1600}, "noms_options": {k: v["nom"] for k, v in c["propositionsContact"].items() if isinstance(v, dict)}}
    with open(os.path.join(rb.SORTIE, "rendus.json"), "w", encoding="utf-8") as f:
        json.dump(infos, f, ensure_ascii=False, indent=2)
    return infos


if __name__ == "__main__":
    print("RESULTAT " + json.dumps(main(), ensure_ascii=False))
