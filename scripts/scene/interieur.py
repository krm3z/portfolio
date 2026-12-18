"""Intérieur de l'A-frame (scène INTERIEUR, collections PIECE et MOBILIER).

Étape H : la pièce (plancher, doublage, pignon, charpente) est ici ; le mobilier fini est dans mobilier.py.

Mobilier assis validé en phase 02 (blender/avatar-offsets.json → assise.mobilier_valide) : assise 0,315,
plateau 0,655, dessus du clavier 0,705, bord du bureau à 0,45 m devant le centre de l'assise, clavier à 0,117 m du bord.
Objets animés par le site, séparés et pivotés : CHAISE_PIVOT (axe du pied), ECRAN_DALLE, FEU (flammes), BRAISES.
La PORTE est dans cabane.py.
Les hauteurs sont absolues (sol à Z = 0, plancher à 0,36).
"""

import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import commun  # noqa: E402
import mobilier  # noqa: E402


def materiaux(m: dict, e: dict) -> dict:
    ambre = m["EMI_AMBRE"]
    return {
        "planches": commun.materiau("MAT_PLANCHES", m["MAT_PLANCHES"], 0.85),
        "parquet": commun.materiau("MAT_PARQUET", m["MAT_PARQUET"], 0.6),
        "noyer": commun.materiau("MAT_NOYER", m["MAT_NOYER"], 0.45),
        "cuir": commun.materiau("MAT_CUIR", m["MAT_CUIR"], 0.55),
        "pierre": commun.materiau("MAT_PIERRE", m["MAT_PIERRE"], 0.9),
        "tapis": commun.materiau("MAT_TAPIS", m["MAT_TAPIS"], 1.0),
        "laiton": commun.materiau("MAT_LAITON", m["MAT_LAITON"], 0.35, 1.0),
        "noir": commun.materiau("MAT_METAL_NOIR", m["MAT_METAL_NOIR"], 0.5),
        "livres": [commun.materiau(f"MAT_LIVRES_{i + 1}", h, 0.8) for i, h in enumerate(m["MAT_LIVRES"])],
        "ceramique": commun.materiau("MAT_CERAMIQUE", m["MAT_CERAMIQUE"], 0.35),
        "suie": commun.materiau("MAT_SUIE", m["MAT_SUIE"], 1.0),
        "bois": commun.materiau("MAT_BUCHE", m["MAT_BUCHE"], 0.95),  # bûches : écorce de bois-exterieur, assombrie (charbonnée)
        "sapin": bpy.data.materials.get("MAT_SAPIN") or commun.materiau("MAT_SAPIN", m["MAT_SAPIN"], 0.9),
        "toile": commun.materiau("MAT_TOILE", m["MAT_LIVRES"][3], 0.9),  # image posée par materiaux.py
        "ombre": commun.materiau("MAT_OMBRE_CHAISE", "#000000", 1.0),
        # Sources : seules surfaces en ambre (DA)
        "ecran": commun.emissif("EMI_ECRAN", m["EMI_ECRAN"], 2.0),
        "lampe": commun.emissif("EMI_LAMPE", ambre, e["abatJour"]),  # dedans de l'abat-jour
        "abatJour": commun.emissif("EMI_ABAT_JOUR", ambre, e["abatJourVerre"]),  # dehors : verre à peine lumineux
        "feu": commun.emissif("EMI_FEU", ambre, e["flammes"]),
        "braises": commun.emissif("EMI_BRAISES", ambre, e["braises"]),
    }


def piece(af: commun.AFrame, cab: dict, col, mats: dict) -> None:
    """Plancher, doublage sous les pans, pignon arrière, entraits et chevrons apparents."""
    bas = af.sol - 0.06
    commun.boite("PLANCHER", -af.demi_doublage(bas), af.demi_doublage(bas), cab["epaisseurFacade"], af.fond, bas, af.sol, col, mats["parquet"])
    apex_ext, apex_int = af.demi_int0 * af.tan, (af.demi_int0 - af.doublage) * af.tan
    droit = [(af.demi_int(bas), bas), (0.0, apex_ext), (0.0, apex_int), (af.demi_doublage(bas), bas)]
    gauche = [(-x, z) for x, z in reversed(droit)]
    pans = [commun.prisme_y("DOUBLAGE_D", droit, cab["epaisseurFacade"], af.fond, col, mats["planches"]),
            commun.prisme_y("DOUBLAGE_G", gauche, cab["epaisseurFacade"], af.fond, col, mats["planches"])]
    commun.fusionner("DOUBLAGE", pans)
    triangle = [(-af.demi_doublage(bas), bas), (af.demi_doublage(bas), bas), (0.0, apex_int)]
    commun.prisme_y("PIGNON_INT", triangle, af.fond - 0.03, af.fond, col, mats["planches"])

    poutres = []
    z = cab["entrait"]
    d = af.demi_doublage(z + 0.1)
    for y in (0.7, 1.9, 3.1, 4.3, 5.5):
        poutres.append(commun.boite(f"ENTRAIT_{y:.1f}", -d, d, y - 0.06, y + 0.06, z - 0.1, z + 0.1, col, mats["planches"]))
    larg, prof = cab["chevrons"]["section"]
    retrait = prof / af.sin  # 16 cm perpendiculaires au pan, comptés à l'horizontale
    y = cab["epaisseurFacade"] + 0.3
    while y < af.fond - 0.2:
        for cote in (1, -1):
            bande = [(af.demi_doublage(af.sol), af.sol), (0.0, apex_int), (0.0, apex_int - retrait * af.tan), (af.demi_doublage(af.sol) - retrait, af.sol)]
            if cote < 0:
                bande = [(-x, zz) for x, zz in reversed(bande)]
            poutres.append(commun.prisme_y(f"CHEVRON_{y:.2f}_{cote}", bande, y - larg / 2, y + larg / 2, col, mats["planches"]))
        y += cab["chevrons"]["pas"]
    commun.fusionner("POUTRES", poutres)


def main() -> dict:
    c = commun.cotes()
    af = commun.AFrame(c)
    it = c["interieur"]
    sc = bpy.data.scenes["INTERIEUR"]
    col_piece = commun.collection(sc, "PIECE")
    col_mobilier = commun.collection(sc, "MOBILIER")
    for nom in ("ANCHOR_SEAT",):  # enfant de CHAISE_PIVOT : supprimé avec lui, recréé par ancres.py
        if nom in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[nom], do_unlink=True)
    commun.vider(col_piece)
    commun.vider(col_mobilier)
    mats = materiaux(c["materiaux"], c["eclairage"])
    piece(af, c["cabane"], col_piece, mats)
    reperes = mobilier.bureau(it, af.sol, col_mobilier, mats)
    mobilier.chaise(it, af.sol, col_mobilier, mats)
    reperes.update(mobilier.mur_du_fond(af, it, af.sol, col_mobilier, mats))
    mobilier.entree(it, af.sol, col_mobilier, mats)
    mobilier.plan_ombre(it, af.sol, col_mobilier, mats["ombre"])
    sc["reperes_interieur"] = {k: list(v) for k, v in reperes.items()}
    return {
        "piece_triangles": commun.triangles(col_piece.objects),
        "mobilier_triangles": commun.triangles(col_mobilier.objects),
        "objets": len(col_piece.objects) + len(col_mobilier.objects),
        "reperes": {k: [round(x, 3) for x in v] for k, v in reperes.items()},
    }


if __name__ == "__main__":
    __result__ = main()
