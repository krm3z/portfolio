"""Lumières réelles de la nuit tombée (étape F) : objets permanents de scene.blend, réglés depuis scene-cotes.json.

ECLAIRAGE_INT (lié aussi dans EXTERIEUR : ces lumières éclairent la neige devant la vitre) :
  LUM_LAMPE (sous l'abat-jour), LUM_ECRAN (rectangle de la dalle), LUM_FEU (foyer), LUM_LUNE_INT (clair de lune
  froid par la vitre, pour que la pièce ne soit pas toute orange).
ECLAIRAGE_EXT : LUM_LUNE (soleil froid et faible), LUM_LUEUR_FENETRE, LUM_LANTERNE (étape G), LUM_LUNE_RASANTE (étape H :
  lumière froide et neutre, rasante, liée aux seules neiges du toit et de la cheminée : le bord de la neige et le
  faîtage se lisent sans que la couleur de la neige change ; dans le site, un terme de lumière de la matière du toit).
Vitre (MAT_VITRE) : émission ambre sur la face extérieure seulement ; vue de dedans, elle reste claire.

Le visage n'a pas de lumière à lui : il reçoit la vraie lumière de la lampe (de trois quarts avant, elle est au bout
du bureau côté vitre) et de l'écran (de côté). C'est la priorité 1 de l'arrêt 2.
"""

import json
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
import commun  # noqa: E402


def poser(col, nom: str, genre: str, position, puissance: float, couleur, regard=None, **reglages) -> bpy.types.Object:
    """Crée (ou remplace) une lumière ; `regard` : direction de l'émission (axe -Z de la lumière)."""
    ancien = bpy.data.objects.get(nom)
    if ancien is not None:
        bpy.data.objects.remove(ancien, do_unlink=True)
    donnees = bpy.data.lights.get(nom) or bpy.data.lights.new(nom, genre)
    donnees.type = genre
    donnees.energy = puissance
    donnees.color = couleur[:3]
    for cle, valeur in reglages.items():
        setattr(donnees, cle, valeur)
    obj = bpy.data.objects.new(nom, donnees)
    obj.location = Vector(position)
    obj.visible_camera = False  # Cycles dessine sinon les lumières (sphères, rectangles) ; on ne voit que leurs effets
    # Ni à travers la vitre (rayons de transmission) : le rectangle de LUM_LUEUR_FENETRE y faisait une bande crème
    # (étape G, « mur blanc » au pied de la vitre). Les reflets brillants restent (glossy).
    obj.visible_transmission = False
    if regard is not None:
        obj.rotation_mode = "QUATERNION"
        obj.rotation_quaternion = Vector(regard).normalized().to_track_quat("-Z", "Y")
    col.objects.link(obj)
    return obj


def monde_nuit(nuit: dict) -> bpy.types.World:
    """Lumière d'ambiance équivalente à celle du site : ambiante + hémisphère de ambiance.json.

    three.js : radiance = albédo × intensité / π pour une lumière ambiante ; dans Blender, un fond uniforme de
    couleur C donne radiance = albédo × C. D'où C = couleur × intensité / π (sol et ciel de l'hémisphère moyennés).
    """
    lum = nuit["lumieres"]
    amb, hemi = lum["ambiante"], lum["hemisphere"]
    ciel, sol = commun.lineaire(hemi["ciel"]), commun.lineaire(hemi["sol"])
    a = commun.lineaire(amb["couleur"])
    couleur = tuple((a[i] * amb["intensite"] + (ciel[i] + sol[i]) / 2 * hemi["intensite"]) / math.pi for i in range(3)) + (1.0,)
    return monde("MONDE_NUIT", couleur)


def monde(nom: str, couleur: tuple) -> bpy.types.World:
    w = bpy.data.worlds.get(nom) or bpy.data.worlds.new(nom)
    fond = next(n for n in w.node_tree.nodes if n.bl_idname == "ShaderNodeBackground")
    fond.inputs["Color"].default_value = couleur
    fond.inputs["Strength"].default_value = 1.0
    w.light_settings.distance = 3.0  # portée de l'occlusion ambiante cuite (terrain)
    return w


def vitre_rayonnante(force: float, ambre: tuple) -> str:
    """Émission ambre de MAT_VITRE, seulement du côté extérieur (signe tiré de la normale de FENETRE)."""
    fenetre = bpy.data.objects["FENETRE"]
    normale_dehors = fenetre.data.polygons[0].normal.y < 0  # la façade regarde -Y
    mat = bpy.data.materials["MAT_VITRE"]
    nt = mat.node_tree
    for n in [n for n in nt.nodes if n.label == "vitre_rayonnante"]:
        nt.nodes.remove(n)
    p = commun._principled(mat)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    face = nt.nodes.new("ShaderNodeMath")
    face.operation = "SUBTRACT" if normale_dehors else "MULTIPLY"
    face.inputs[0].default_value = 1.0
    face.inputs[1].default_value = 1.0
    if normale_dehors:  # vue de dehors = face avant = Backfacing 0 → 1 - Backfacing
        nt.links.new(geo.outputs["Backfacing"], face.inputs[1])
    else:
        nt.links.new(geo.outputs["Backfacing"], face.inputs[0])
    force_n = nt.nodes.new("ShaderNodeMath")
    force_n.operation = "MULTIPLY"
    force_n.inputs[1].default_value = force
    nt.links.new(face.outputs[0], force_n.inputs[0])
    for n in (geo, face, force_n):
        n.label = "vitre_rayonnante"
    p.inputs["Emission Color"].default_value = ambre
    nt.links.new(force_n.outputs[0], p.inputs["Emission Strength"])
    return "face avant" if normale_dehors else "face arrière"


def main() -> dict:
    c = commun.cotes()
    e = c["eclairage"]
    with open(commun.chemin("design", "ambiance.json"), encoding="utf-8") as f:
        nuit = json.load(f)["choisi"]["valeurs"]
    ambre_pur = commun.lineaire(c["materiaux"]["EMI_AMBRE"])
    ambre = commun.melange_lineaire(c["materiaux"]["EMI_AMBRE"], "#EDEDEA", e["ambreAdouci"])
    rep = bpy.data.scenes["INTERIEUR"]["reperes_interieur"]
    interieur = bpy.data.collections["ECLAIRAGE_INT"]
    exterieur = bpy.data.collections["ECLAIRAGE_EXT"]
    for col in (interieur, exterieur):  # ancien éclairage provisoire du blockout, s'il traîne
        for o in list(col.objects):
            bpy.data.objects.remove(o, do_unlink=True)

    poser(interieur, "LUM_LAMPE", "POINT", rep["lampe"], e["lampe"]["puissance"], ambre, shadow_soft_size=e["lampe"]["rayon"])
    normale = Vector(rep["normale_ecran"]).normalized()
    poser(interieur, "LUM_ECRAN", "AREA", Vector(rep["centre_ecran"]) + normale * 0.01, e["ecran"]["puissance"], ambre, regard=normale,
          shape="RECTANGLE", size=c["interieur"]["ecran"]["largeur"], size_y=c["interieur"]["ecran"]["hauteur"])
    poser(interieur, "LUM_FEU", "POINT", rep["feu"], e["feu"]["puissance"], ambre, shadow_soft_size=e["feu"]["rayon"])
    li = e["luneInterieure"]
    poser(interieur, "LUM_LUNE_INT", "AREA", (0.0, 0.25, 2.0), li["puissance"], commun.lineaire(li["couleur"]), regard=(0, 1, -0.25),
          shape="RECTANGLE", size=li["taille"][0], size_y=li["taille"][1])
    # Étape H : un reste de clair de lune, très faible, sur la bibliothèque (à gauche dans ACCUEIL)
    fg = e["froidGauche"]
    poser(interieur, "LUM_FROID_GAUCHE", "AREA", fg["position"], fg["puissance"], commun.lineaire(fg["couleur"]),
          regard=Vector(fg["cible"]) - Vector(fg["position"]), shape="RECTANGLE", size=fg["taille"][0], size_y=fg["taille"][1])
    lu = e["lune"]
    poser(exterieur, "LUM_LUNE", "SUN", (0, 0, 50), lu["force"], commun.lineaire(nuit["lumieres"]["directionnelle"]["couleur"]), regard=lu["regard"], angle=0.05)
    lf = e["lueurFenetre"]
    poser(exterieur, "LUM_LUEUR_FENETRE", "AREA", lf["position"], lf["puissance"], ambre, regard=lf["regard"],
          shape="RECTANGLE", size=lf["taille"][0], size_y=lf["taille"][1])
    # Étape G : la lanterne éclaire la porte et le perron, depuis le centre de son verre
    la, lt = c["cabane"]["detail"]["lanterne"], e["lanterne"]
    centre = (la["accroche"][0], la["accroche"][1], la["accroche"][2] - la["hauteur"] * 0.42)
    poser(exterieur, "LUM_LANTERNE", "POINT", centre, lt["puissance"], ambre, shadow_soft_size=lt["rayon"])
    lr = e["luneRasante"]
    rasante = poser(exterieur, "LUM_LUNE_RASANTE", "SUN", (0, -10, 30), lr["force"], commun.lineaire(nuit["lumieres"]["directionnelle"]["couleur"]),
                    regard=lr["regard"], angle=0.03)
    recepteurs = bpy.data.collections.get("RECOIT_LUNE_RASANTE") or bpy.data.collections.new("RECOIT_LUNE_RASANTE")
    for o in list(recepteurs.objects):
        recepteurs.objects.unlink(o)
    for nom in lr["recepteurs"]:
        recepteurs.objects.link(bpy.data.objects[nom])
    rasante.light_linking.receiver_collection = recepteurs  # n'éclaire que ces objets (Cycles)
    ciel = monde_nuit(nuit)
    for sc in bpy.data.scenes:
        sc.world = ciel
    cote = vitre_rayonnante(e["vitre"]["emissionFace"], ambre_pur)
    return {"lumieres": [o.name for o in (*interieur.objects, *exterieur.objects)], "vitre": f"émission sur la {cote}", "ambre_porte_lineaire": [round(v, 4) for v in ambre[:3]]}


if __name__ == "__main__":
    __result__ = main()
