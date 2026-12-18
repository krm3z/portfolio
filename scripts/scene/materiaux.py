"""Matières de la tranche finie (étape F) : gris texturés (MAT_*), sources ambre (EMI_*), contrôle de la DA.

- MAT_* : textures de travail grises de blender/textures/scene/ (scripts/scene-textures.mjs), UV projetées par face
  à l'échelle du monde ; métal 0, sauf le laiton de la lampe (1).
- EMI_* : l'ambre #F2A33A (l'écran : le dashboard NASA de Kerem en ambre monochrome ; la lampe ; le feu, en flamme
  qui s'efface vers le haut au lieu d'un carré opaque).
- Contrôle : aucune couleur de base saturée à plus de 8 % hors EMI_* (DA : ambre seulement sur les sources).
"""

import colorsys
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import commun  # noqa: E402
import materiaux_exterieur  # noqa: E402
import mobilier  # noqa: E402

# matière → (préfixe des textures, taille d'une tuile en mètres, rugosité de base, force de la normale)
TEXTUREES = {
    "MAT_NOYER": ("noyer", 1.2, 0.45, 0.4),
    "MAT_PARQUET": ("parquet", 1.6, 0.55, 0.5),
    "MAT_CUIR": ("cuir", 0.6, 0.5, 0.6),
    "MAT_PLANCHES": ("planches", 2.4, 0.85, 0.25),
    "MAT_PIERRE": ("pierre", 1.8, 0.9, 0.8),
    "MAT_BOIS_EXTERIEUR": ("bois-exterieur", 2.4, 0.85, 0.6),
    "MAT_NEIGE": ("neige", 3.0, 0.95, 0.4),
}


# Étape H : la photo des planches ne garde que cette part de son contraste. Le doublage du toit, vu de dehors à
# travers la vitre et éclairé de l'intérieur, faisait des « rayures » diagonales (mesure : 1,97 → voir etape-h.md).
CONTRASTE = {"MAT_PLANCHES": 0.3}


def adoucir(nom: str, hexa: str, contraste: float) -> None:
    """Rapproche la photo de sa couleur moyenne (l'albédo de la DA) : contraste 1 = photo, 0 = gris uni."""
    nt = bpy.data.materials[nom].node_tree
    bsdf = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
    photo = bsdf.inputs["Base Color"].links[0].from_socket
    nt.links.new(materiaux_exterieur._melange(nt, contraste, commun.lineaire(hexa), photo), bsdf.inputs["Base Color"])


def principled_texture(nom: str, prefixe: str, rugosite_min: float, normale: float, metal: float = 0.0) -> None:
    """Gris texturé ; la rugosité de la carte est ramenée dans [rugosite_min, 1] (matières mates de la DA)."""
    mat = bpy.data.materials[nom]
    nt = mat.node_tree
    nt.nodes.clear()
    sortie = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UVMap"  # jamais UV_CUISSON : la cuisson lit les textures sur les UV d'origine
    couleur = nt.nodes.new("ShaderNodeTexImage")
    couleur.image = commun.image(f"{prefixe}-couleur.jpg")
    rugosite = nt.nodes.new("ShaderNodeTexImage")
    rugosite.image = commun.image(f"{prefixe}-rugosite.jpg", donnees=True)
    carte = nt.nodes.new("ShaderNodeTexImage")
    carte.image = commun.image(f"{prefixe}-normale.jpg", donnees=True)
    relief = nt.nodes.new("ShaderNodeNormalMap")
    relief.inputs["Strength"].default_value = normale
    relief.uv_map = "UVMap"
    mate = nt.nodes.new("ShaderNodeMapRange")
    mate.inputs["To Min"].default_value = rugosite_min
    mate.inputs["To Max"].default_value = 1.0
    for tex in (couleur, rugosite, carte):
        nt.links.new(uv.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(couleur.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(rugosite.outputs["Color"], mate.inputs["Value"])
    nt.links.new(mate.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(carte.outputs["Color"], relief.inputs["Color"])
    nt.links.new(relief.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Metallic"].default_value = metal
    nt.links.new(bsdf.outputs["BSDF"], sortie.inputs["Surface"])


def tapis(hexa: str) -> None:
    """Laine : gris du prompt (#8F9092) avec une variation douce et un léger relief (procédural, cuit ensuite)."""
    mat = bpy.data.materials["MAT_TAPIS"]
    nt = mat.node_tree
    nt.nodes.clear()
    sortie, bsdf = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeBsdfPrincipled")
    bruit = nt.nodes.new("ShaderNodeTexNoise")
    bruit.inputs["Scale"].default_value = 60.0
    bruit.inputs["Detail"].default_value = 6.0
    rampe = nt.nodes.new("ShaderNodeMapRange")
    rampe.inputs["To Min"].default_value = 0.92
    rampe.inputs["To Max"].default_value = 1.06
    teinte = nt.nodes.new("ShaderNodeMix")
    teinte.data_type = "RGBA"
    teinte.blend_type = "MULTIPLY"
    teinte.inputs[0].default_value = 1.0
    teinte.inputs[6].default_value = commun.lineaire(hexa)
    bosse = nt.nodes.new("ShaderNodeBump")
    bosse.inputs["Strength"].default_value = 0.15
    nt.links.new(bruit.outputs["Fac"], rampe.inputs["Value"])
    nt.links.new(rampe.outputs["Result"], teinte.inputs[7])
    nt.links.new(teinte.outputs[2], bsdf.inputs["Base Color"])
    nt.links.new(bruit.outputs["Fac"], bosse.inputs["Height"])
    nt.links.new(bosse.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 1.0
    nt.links.new(bsdf.outputs["BSDF"], sortie.inputs["Surface"])


def ecran(force: float) -> None:
    """Dalle de l'écran : le dashboard NASA de Kerem, en ambre monochrome, lumineux, dalle mate.

    Étape H (arrêt 2 : « reflet blanc sur l'écran » dans CONTACT A) : rugosité 0,25 → 0,6 et reflet spéculaire
    réduit, comme une dalle antireflet ; l'abat-jour et la vitre ne s'y reflètent plus en tache claire."""
    mat = bpy.data.materials["EMI_ECRAN"]
    nt = mat.node_tree
    nt.nodes.clear()
    sortie, bsdf = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = commun.image("ecran-missions-ambre.png")
    bsdf.inputs["Base Color"].default_value = (0.01, 0.01, 0.01, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.6
    bsdf.inputs["Specular IOR Level"].default_value = 0.15
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = force
    nt.links.new(bsdf.outputs["BSDF"], sortie.inputs["Surface"])


def controle_da(c: dict) -> list:
    """Couleurs de base des MAT_* : saturation HSL ≤ 8 % (conventions de ambiance.json). Renvoie les écarts."""
    ecarts = []
    for nom, valeur in c["materiaux"].items():
        if not nom.startswith("MAT_"):
            continue
        for hexa in valeur if isinstance(valeur, list) else [valeur]:
            r, g, b = (int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5))
            _, _, s = colorsys.rgb_to_hls(r, g, b)
            if s > 0.08:
                ecarts.append((nom, hexa, round(s, 3)))
    return ecarts


def main() -> dict:
    c = commun.cotes()
    m = c["materiaux"]
    for nom, (prefixe, _, rugosite, normale) in TEXTUREES.items():
        if nom in bpy.data.materials:
            principled_texture(nom, prefixe, rugosite, normale)
    exterieur = materiaux_exterieur.appliquer(m, principled_texture)  # étape G : terrain, rochers, sapins, glace…
    tapis(m["MAT_TAPIS"])
    for nom, contraste in CONTRASTE.items():
        adoucir(nom, m[nom], contraste)
    ecran(3.0)
    e = c["eclairage"]
    ambre = commun.lineaire(m["EMI_AMBRE"])
    # Étape H : flammes en volume et braises (mobilier.py) ; abat-jour en deux matières
    mobilier.matiere_feu(bpy.data.materials["EMI_FEU"], ambre, commun.melange_lineaire(m["EMI_AMBRE"], "#EDEDEA", 0.5), e["flammes"])
    mobilier.matiere_buche(bpy.data.materials["MAT_BUCHE"], m["MAT_BUCHE"])
    mobilier.matiere_braises(bpy.data.materials["EMI_BRAISES"], ambre, e["braises"])
    mobilier.matiere_toile(bpy.data.materials["MAT_TOILE"], mobilier.image_graphique("cadre-graphique.png"))
    mobilier.matiere_ombre(bpy.data.materials["MAT_OMBRE_CHAISE"], mobilier.ombre_chaise("ombre-chaise.png"))
    commun.emissif("EMI_LAMPE", m["EMI_AMBRE"], e["abatJour"])
    commun.emissif("EMI_ABAT_JOUR", m["EMI_AMBRE"], e["abatJourVerre"])
    commun.emissif("EMI_JOINTS", m["EMI_AMBRE"], c["eclairage"]["joints"])  # allumés par le site pendant la genèse
    # UV de chaque objet maillé qui porte une matière texturée, à la taille de tuile de sa première matière texturée
    faits = 0
    for obj in bpy.data.objects:
        if obj.type != "MESH" or obj.name.startswith(("TERRAIN", "MONTAGNES")):
            continue
        tuiles = [TEXTUREES[s.material.name][1] for s in obj.material_slots if s.material and s.material.name in TEXTUREES]
        if tuiles:
            commun.uv_boite(obj, tuiles[0])
            faits += 1
    ecarts = controle_da(c)
    if ecarts:
        raise ValueError(f"matières hors DA (saturation > 8 %) : {ecarts}")
    return {"matieres_texturees": len(TEXTUREES), "exterieur": exterieur, "objets_avec_uv": faits, "controle_da": "aucune couleur de base saturée à plus de 8 %"}


if __name__ == "__main__":
    __result__ = main()
