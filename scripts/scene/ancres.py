"""Ancres ANCHOR_* et caméras de suggestion des deux scènes (avec leur variante _MOBILE, réponse 5).

À lancer après cabane.py, terrain.py (qui crée ANCHOR_PATH_START et PATH_AVATAR) et interieur.py.
Conventions (blender/scene-cotes.json → conventions) :
- ancres de personnage et de lumière : -Y local = regard (de l'avatar) ou direction (de la lumière), +Z local en haut ;
- ancres de caméra : regard sur -Z local, haut sur +Y local, focale en mm pour 36 mm de large.
"""

import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
import commun  # noqa: E402

EXTERIEURES = ("GENESE", "LARGE", "ARRIVEE")


def main() -> dict:
    c = commun.cotes()
    af = commun.AFrame(c)
    it = c["interieur"]
    ext, inte = bpy.data.scenes["EXTERIEUR"], bpy.data.scenes["INTERIEUR"]
    col_ext, cam_ext = commun.collection(ext, "ANCRES_EXT"), commun.collection(ext, "CAMERAS_EXT")
    col_int, cam_int = commun.collection(inte, "ANCRES_INT"), commun.collection(inte, "CAMERAS_INT")
    for col in (cam_ext, cam_int):
        commun.vider(col)
    for col in (col_ext, col_int):
        for obj in [o for o in col.objects if o.name.startswith("ANCHOR_") and o.name != "ANCHOR_PATH_START"]:
            bpy.data.objects.remove(obj, do_unlink=True)

    # Extérieur
    for nom, a in c["ancresExterieur"].items():
        if "x" in a:
            commun.ancre(nom, (a["x"], a["y"], a["z"]), col_ext, regard=a.get("regard"), proprietes={"note": a["note"]})

    # Intérieur
    reperes = {k: Vector(v) for k, v in inte["reperes_interieur"].items()}
    for nom, a in c["ancresInterieur"].items():
        if "x" in a:
            props = {k: v for k, v in a.items() if k in ("note", "couleur", "intensite", "clip")}
            commun.ancre(nom, (a["x"], a["y"], a["z"]), col_int, regard=a.get("regard"), proprietes=props)
    commun.ancre("ANCHOR_LIGHT_LAMPE", reperes["lampe"], col_int, proprietes={"note": "sous l'abat-jour de la lampe de banquier"})
    commun.ancre("ANCHOR_LIGHT_ECRAN", reperes["centre_ecran"], col_int, regard=reperes["normale_ecran"],
                 proprietes={"note": "centre de la dalle ; -Y local = direction de la lueur"})
    points = it["trajet"]
    for i, w in enumerate(points):
        if "regard" in w:
            regard = w["regard"]
        else:
            suivant = points[i + 1]
            regard = (suivant["x"] - w["x"], suivant["y"] - w["y"])
        commun.ancre(w["nom"], (w["x"], w["y"], af.sol), col_int, regard=regard, proprietes={"ordre": i + 1, **({"note": w["note"]} if "note" in w else {})})
    s = it["siege"]
    commun.ancre("ANCHOR_SEAT", (s["x"], s["y"], af.sol + it["assise"]), col_int, regard=(0, -1), parent=bpy.data.objects["CHAISE_PIVOT"],
                 proprietes={"note": "centre du dessus de l'assise ; avatar : décalages de racine dans avatar-offsets.json", "rotation_frappe_deg": it["rotationChaiseFrappe"]})

    # Caméras de suggestion
    for nom, cam in c["cameras"].items():
        exterieure = nom.removeprefix("ANCHOR_CAM_").removesuffix("_MOBILE") in EXTERIEURES
        commun.ancre_camera(nom, cam["position"], cam["cible"], cam["focale"], col_ext if exterieure else col_int, cam_ext if exterieure else cam_int)

    noms = sorted(o.name for col in (col_ext, col_int) for o in col.objects if o.name.startswith("ANCHOR_"))
    return {"ancres": len(noms), "noms": noms}


if __name__ == "__main__":
    __result__ = main()
