"""Avatar assis à ANCHOR_SEAT, manteau à ANCHOR_COAT, et contrôle mesuré de l'assise (blender-motion-state-inspection).

On importe exactement ce que le site charge (public/models/avatar.glb et coat.glb) dans la collection AVATAR_TEST
de la scène INTERIEUR ; cette collection n'est jamais exportée. Mesures écrites dans
making-of/phase-03/blockout/mesures-assise.json : pieds, assise, bureau, clavier, accoudoirs, image par image.
"""

import json
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
import commun  # noqa: E402

TOLERANCE = 0.01  # 1 cm : en dessous, un contact ; au-dessus, une traversée visible


def importer(fichier: str, col) -> list:
    """Importe un .glb dans la collection donnée de la scène INTERIEUR et renvoie les objets créés."""
    inte = bpy.data.scenes["INTERIEUR"]
    couche = inte.view_layers[0]
    couche.active_layer_collection = next(lc for lc in couche.layer_collection.children if lc.collection == col)
    avant = set(bpy.data.objects)
    fenetres = bpy.context.window_manager.windows
    if fenetres:  # Blender ouvert (serveur MCP) : la fenêtre passe un instant sur la scène INTERIEUR
        fenetre = fenetres[0]
        ancienne = fenetre.scene
        fenetre.scene = inte
        with bpy.context.temp_override(window=fenetre, scene=inte, view_layer=couche):
            bpy.ops.import_scene.gltf(filepath=fichier)
        fenetre.scene = ancienne
    else:  # blender.exe --background : pas de fenêtre, la scène et la couche suffisent
        with bpy.context.temp_override(scene=inte, view_layer=couche):
            bpy.ops.import_scene.gltf(filepath=fichier)
    return [o for o in bpy.data.objects if o not in avant]


def nettoyer(objets: list) -> list:
    """Retire les aides de l'import glTF (forme d'os « Icosphere », sans parent ni déformation)."""
    gardes = []
    for o in objets:
        if o.type == "MESH" and o.parent is None and not any(m.type == "ARMATURE" for m in o.modifiers) and o.name.startswith("Icosphere"):
            bpy.data.objects.remove(o, do_unlink=True)
        else:
            gardes.append(o)
    return gardes


def racine(objets: list) -> bpy.types.Object:
    """L'objet de tête : l'armature si elle existe (avatar), sinon le seul objet sans parent (manteau)."""
    tetes = [o for o in objets if o.parent is None or o.parent not in objets]
    return next((o for o in tetes if o.type == "ARMATURE"), tetes[0])


def jouer(armature: bpy.types.Object, clip: str) -> bpy.types.Action:
    """Met le clip en action active et coupe les pistes NLA éventuelles de l'import."""
    ad = armature.animation_data or armature.animation_data_create()
    for piste in ad.nla_tracks:
        piste.mute = True
    action = next(a for a in bpy.data.actions if a.name == clip or a.name.startswith(clip + "_") or a.name.endswith("_" + clip) or a.name.split("|")[-1] == clip)
    ad.action = action
    if getattr(action, "slots", None) and len(action.slots):
        ad.action_slot = action.slots[0]
    return action


def sommets_monde(objets: list, depsgraph) -> list:
    points = []
    for o in objets:
        if o.type != "MESH":
            continue
        ev = o.evaluated_get(depsgraph)
        me = ev.to_mesh()
        mw = ev.matrix_world
        points.extend(mw @ v.co for v in me.vertices)
        ev.to_mesh_clear()
    return points


def dans(p: Vector, boite: tuple) -> bool:
    x0, x1, y0, y1, z0, z1 = boite
    return x0 <= p.x <= x1 and y0 <= p.y <= y1 and z0 <= p.z <= z1


def boite_objet(nom: str) -> tuple:
    o = bpy.data.objects[nom]
    coins = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return (min(c.x for c in coins), max(c.x for c in coins), min(c.y for c in coins), max(c.y for c in coins), min(c.z for c in coins), max(c.z for c in coins))


def mesurer(nom_clip: str, objets: list, images: list, it: dict, cles: dict) -> dict:
    """Pire cas sur les images données. Assise, accoudoirs et dossier sont testés dans le repère de la chaise
    (origine au pied, sur le plancher : le dessus de l'assise est à z = assise), le reste dans le monde."""
    inte = bpy.data.scenes["INTERIEUR"]
    couche = inte.view_layers[0]
    pivot = bpy.data.objects["CHAISE_PIVOT"]
    ch = it["chaise"]
    lx, ly, za = ch["assiseLargeur"] / 2, ch["assiseProfondeur"] / 2, it["assise"]
    accoudoirs = [(c * (lx + 0.02) - 0.035, c * (lx + 0.02) + 0.035, -ly + 0.03, ly, za, za + ch["accoudoirs"]) for c in (-1, 1)]
    dossier = (-lx - 0.02, lx + 0.02, ly, ly + 0.1, za, za + ch["dossierHauteur"])  # comme interieur.py
    bureau, clavier = cles["bureau"], cles["clavier"]
    pire = {"pieds_min_z": math.inf, "assise_enfoncement_max": 0.0, "sommets_dans_accoudoirs": 0, "sommets_dans_dossier": 0,
            "dossier_enfoncement_max": 0.0, "sommets_dans_plateau": 0, "jeu_sous_plateau_min": math.inf, "doigts_au_dessus_clavier_min": math.inf}
    for f in images:
        inte.frame_set(f)
        couche.update()
        inverse = pivot.matrix_world.inverted()
        for p in sommets_monde(objets, couche.depsgraph):
            pire["pieds_min_z"] = min(pire["pieds_min_z"], p.z)
            q = inverse @ p
            if abs(q.x) < lx - 0.03 and abs(q.y) < ly - 0.03 and za - 0.08 < q.z < za:
                pire["assise_enfoncement_max"] = max(pire["assise_enfoncement_max"], za - q.z)
            if any(dans(q, a) for a in accoudoirs):
                pire["sommets_dans_accoudoirs"] += 1
            if dans(q, dossier):
                pire["sommets_dans_dossier"] += 1
                pire["dossier_enfoncement_max"] = max(pire["dossier_enfoncement_max"], q.y - dossier[2])
            if dans(p, bureau):
                pire["sommets_dans_plateau"] += 1
            elif bureau[0] <= p.x <= bureau[1] and bureau[2] <= p.y <= bureau[3] and p.z < bureau[4]:
                pire["jeu_sous_plateau_min"] = min(pire["jeu_sous_plateau_min"], bureau[4] - p.z)
            if clavier[0] - 0.03 <= p.x <= clavier[1] + 0.03 and clavier[2] - 0.03 <= p.y <= clavier[3] + 0.03 and clavier[5] - 0.05 < p.z < clavier[5] + 0.25:
                pire["doigts_au_dessus_clavier_min"] = min(pire["doigts_au_dessus_clavier_min"], p.z - clavier[5])
    pire["pieds_sous_le_plancher"] = round(max(0.0, cles["sol"] - pire["pieds_min_z"]), 4)
    propre = {k: (None if v == math.inf else round(v, 4) if isinstance(v, float) else v) for k, v in pire.items()}
    return {"clip": nom_clip, "images": images, **propre}


def main() -> dict:
    c = commun.cotes()
    af = commun.AFrame(c)
    it = c["interieur"]
    inte = bpy.data.scenes["INTERIEUR"]
    col = commun.collection(inte, "AVATAR_TEST")
    commun.vider(col)
    # Matières, images et actions de l'import précédent, devenues orphelines : sans cette purge, chaque passage
    # ajoutait une copie empaquetée des textures de l'avatar dans scene.blend.
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)

    avatar = nettoyer(importer(commun.chemin("public", "models", "avatar.glb"), col))
    manteau = nettoyer(importer(commun.chemin("public", "models", "coat.glb"), col))
    seat, coat = bpy.data.objects["ANCHOR_SEAT"], bpy.data.objects["ANCHOR_COAT"]
    with open(commun.chemin("blender", "avatar-offsets.json"), encoding="utf-8") as f:
        decalages = json.load(f)["assise"]["decalage_racine_depuis_ANCHOR_SEAT"]["blender"]

    r_av = racine(avatar)
    r_av.parent = seat
    r_av.matrix_parent_inverse.identity()
    r_av.location = decalages["sitIdle"]
    r_av.rotation_mode = "QUATERNION"
    r_av.rotation_quaternion = (1, 0, 0, 0)
    r_ma = racine(manteau)
    r_ma.parent = coat
    r_ma.matrix_parent_inverse.identity()
    r_ma.location = (0, 0, 0)
    r_ma.rotation_mode = "QUATERNION"
    r_ma.rotation_quaternion = (1, 0, 0, 0)

    armature = next(o for o in avatar if o.type == "ARMATURE")
    pivot = bpy.data.objects["CHAISE_PIVOT"]
    sol = af.sol
    # Plateau seul (pas les pieds) : calculé depuis les cotes, comme dans interieur.py
    b, s = it["bureau"], it["siege"]
    x1 = s["x"] - it["bordBureauDevantAssise"]
    y0 = s["y"] + b["decalageY"]
    plateau = sol + it["plateau"]
    cles = {"bureau": (x1 - b["profondeur"], x1, y0, y0 + b["longueur"], plateau - b["epaisseurPlateau"], plateau), "clavier": boite_objet("CLAVIER"), "sol": sol}
    resultats = {}
    assise_z = sol + it["assise"]

    def plage(action: bpy.types.Action, pas: int) -> list:
        return list(range(int(action.frame_range[0]), int(action.frame_range[1]) + 1, pas))

    # 1. sitIdle, chaise face à la vitre (pose de l'accueil)
    pivot.rotation_euler = (0, 0, 0)
    resultats["sitIdle"] = mesurer("sitIdle", avatar, plage(jouer(armature, "sitIdle"), 12), it, cles)
    # 2. typing, chaise tournée de -90° vers le bureau
    pivot.rotation_euler = (0, 0, math.radians(it["rotationChaiseFrappe"]))
    r_av.location = decalages["typing"]
    resultats["typing"] = mesurer("typing", avatar, plage(jouer(armature, "typing"), 20), it, cles)
    # 3. standToSit, chaise face à la vitre, départ à W4 (0,37 m devant l'assise)
    pivot.rotation_euler = (0, 0, 0)
    r_av.location = decalages["standToSit"]
    resultats["standToSit"] = mesurer("standToSit", avatar, plage(jouer(armature, "standToSit"), 6), it, cles)

    # Pose laissée pour les rendus du blockout : sitIdle, face à la vitre
    r_av.location = decalages["sitIdle"]
    jouer(armature, "sitIdle")
    inte.frame_set(1)
    resultats["references"] = {"plancher_z": sol, "assise_z": assise_z, "dessus_clavier_z": round(cles["clavier"][5], 4), "dessous_plateau_z": round(cles["bureau"][4], 4),
                               "tolerance_m": TOLERANCE, "objets_avatar": sorted(o.name for o in avatar), "objets_manteau": sorted(o.name for o in manteau)}
    sortie = commun.chemin("making-of", "phase-03", "blockout", "mesures-assise.json")
    os.makedirs(os.path.dirname(sortie), exist_ok=True)
    with open(sortie, "w", encoding="utf-8") as f:
        json.dump(resultats, f, ensure_ascii=False, indent=2)
    return resultats


if __name__ == "__main__":
    __result__ = main()
