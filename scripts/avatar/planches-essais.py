"""Phase 02 · arrêt V1 : planches de comparaison des essais générés (étape C).

Lit les rendus de scripts/avatar/blender/essais.py et les vues préparées, puis écrit :
- making-of/phase-02/brut/essais/<essai>-planche.png : rendus + vues stylisées + gros plans (hors Git) ;
- making-of/phase-02/essais/<essai>.webp : l'avatar seul, texturé et en argile (dans Git).

Usage (depuis la racine) : .venv/Scripts/python scripts/avatar/planches-essais.py [essai ...]
"""

import json
import logging
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

journal = logging.getLogger("planches-essais")

RACINE = Path(__file__).resolve().parents[2]
RENDUS = RACINE / "making-of" / "phase-02" / "brut" / "essais"
VUES = RACINE / "references" / "stylise-prepare"
STYLISE = RACINE / "references" / "stylise"
PUBLIC = RACINE / "making-of" / "phase-02" / "essais"
FOND = (14, 15, 17)
TEXTE = (237, 237, 234)
GRIS = (154, 156, 159)
COL = 360  # largeur d'une vignette du corps
ANGLES = ["face", "troisquarts", "profil", "dos"]


def police(taille: int) -> ImageFont.ImageFont:
    try:
        return ImageFont.truetype("C:/Windows/Fonts/consola.ttf", taille)
    except OSError:
        return ImageFont.load_default(size=taille)


def vignette(chemin: Path, largeur: int, hauteur: int) -> Image.Image:
    return Image.open(chemin).convert("RGB").resize((largeur, hauteur), Image.LANCZOS)


def tete_stylisee(chemin: Path, cote: int) -> Image.Image:
    """Carré centré sur la tête d'une vue préparée (cheveux et peau tranchent sur le fond)."""
    img = Image.open(chemin).convert("RGB")
    a = np.asarray(img).astype(np.int16)
    fond = np.median(a[:12].reshape(-1, 3), axis=0)
    hors_fond = np.abs(a - fond).max(axis=2) > 40
    lignes = np.flatnonzero(hors_fond.any(axis=1))
    haut, bas = lignes[0], lignes[-1]
    bande = hors_fond[haut:haut + int(0.17 * (bas - haut))]
    xs = np.flatnonzero(bande.any(axis=0))
    cx, taille = (xs[0] + xs[-1]) / 2, 0.22 * (bas - haut)
    cy = haut + 0.095 * (bas - haut)
    boite = (cx - taille / 2, cy - taille / 2, cx + taille / 2, cy + taille / 2)
    return img.crop(tuple(round(v) for v in boite)).resize((cote, cote), Image.LANCZOS)


def etiquette(dessin: ImageDraw.ImageDraw, xy: tuple, texte: str, taille: int = 15, couleur=TEXTE) -> None:
    dessin.text(xy, texte, fill=couleur, font=police(taille))


def resume(analyse: dict) -> str:
    topo = analyse["topologie"]
    etanche = "étanche" if topo["aretes_de_bord"] == 0 and topo["aretes_non_manifold"] == 0 else "NON étanche"
    texte = f"{topo['triangles']:,} triangles · {etanche} · {topo['morceaux']} morceau(x)".replace(",", " ")
    if "bras" in analyse:
        b = analyse["bras"]
        ecarts = [b[c]["ecart_cm_a_0_62h"] for c in ("droit", "gauche")]
        bras_txt = "bras soudés au-dessus de 1,04 m" if None in ecarts else f"écart bras-torse {ecarts[0]} / {ecarts[1]} cm"
        texte += f" · {bras_txt}"
    return texte


def planche_personnage(essai: str, jeu: str, analyse: dict) -> tuple[Image.Image, Image.Image]:
    """Planche complète (avec vues stylisées) et version publique (avatar seul)."""
    d = RENDUS / essai
    h_corps = round(COL * 900 / 800)
    gp = 240  # côté d'un gros plan
    largeur = 4 * COL + 5 * 10
    hauteur = 60 + 3 * (h_corps + 34) + gp + 50
    complete = Image.new("RGB", (largeur, hauteur), FOND)
    dessin = ImageDraw.Draw(complete)
    etiquette(dessin, (10, 10), essai, 20)
    etiquette(dessin, (10, 36), resume(analyse), 14, GRIS)
    refs = {"face": f"{jeu}-face.png", "profil": f"{jeu}-gauche.png", "dos": f"{jeu}-dos.png"}
    lignes = [("rendu texturé", "texture"), ("argile (forme seule)", "argile"), ("vue stylisée envoyée", None)]
    for i, (titre, suffixe) in enumerate(lignes):
        y = 60 + i * (h_corps + 34)
        etiquette(dessin, (10, y), titre, 14, GRIS)
        for j, angle in enumerate(ANGLES):
            x = 10 + j * (COL + 10)
            if suffixe:
                complete.paste(vignette(d / f"{angle}-{suffixe}.png", COL, h_corps), (x, y + 20))
            elif angle in refs:
                ref = vignette(VUES / refs[angle], COL, COL)
                complete.paste(ref, (x, y + 20 + (h_corps - COL) // 2))
            else:
                etiquette(dessin, (x + 10, y + 20 + h_corps // 2), "(pas de vue stylisée de trois quarts)", 13, GRIS)
    # Gros plans : visage stylisé, rendu, argile (face puis profil), puis les deux mains en argile
    y = 60 + 3 * (h_corps + 34)
    etiquette(dessin, (10, y), "visage de face · de profil · mains (argile)", 14, GRIS)
    vignettes = [
        tete_stylisee(VUES / f"{jeu}-face.png", gp), vignette(d / "visage-face-texture.png", gp, gp),
        vignette(d / "visage-face-argile.png", gp, gp), tete_stylisee(VUES / f"{jeu}-gauche.png", gp),
        vignette(d / "visage-profil-texture.png", gp, gp), vignette(d / "visage-profil-argile.png", gp, gp),
    ]
    for k, v in enumerate(vignettes):
        complete.paste(v, (10 + k * (gp + 4), y + 20))
    publique = complete.crop((0, 0, largeur, 60 + 2 * (h_corps + 34)))
    return complete, publique


def planche_manteau(essai: str, analyse: dict) -> tuple[Image.Image, Image.Image]:
    d = RENDUS / essai
    h_corps = round(COL * 900 / 800)
    largeur = 5 * COL + 6 * 10
    complete = Image.new("RGB", (largeur, 60 + 2 * (h_corps + 34)), FOND)
    dessin = ImageDraw.Draw(complete)
    etiquette(dessin, (10, 10), essai, 20)
    etiquette(dessin, (10, 36), resume(analyse), 14, GRIS)
    for i, (titre, suffixe) in enumerate((("rendu texturé", "texture"), ("argile (forme seule)", "argile"))):
        y = 60 + i * (h_corps + 34)
        etiquette(dessin, (10, y), titre, 14, GRIS)
        for j, angle in enumerate(ANGLES):
            complete.paste(vignette(d / f"{angle}-{suffixe}.png", COL, h_corps), (10 + j * (COL + 10), y + 20))
    ref = Image.open(STYLISE / "manteau.png").convert("RGB")
    ref = ref.resize((COL, round(COL * ref.size[1] / ref.size[0])), Image.LANCZOS)
    complete.paste(ref, (10 + 4 * (COL + 10), 80))
    etiquette(dessin, (10 + 4 * (COL + 10), 60), "image envoyée", 14, GRIS)
    publique = complete.crop((0, 0, 4 * (COL + 10) + 10, complete.size[1]))
    return complete, publique


def planche_visages() -> Image.Image:
    """Les quatre visages générés, de face et de profil, à côté des vues stylisées (hors Git)."""
    mesures = json.loads((RENDUS / "tetes-mesures.json").read_text(encoding="utf-8"))
    colonnes = [
        ("stylisé intérieur", "interieur", None), ("intérieur v1", None, "avatar-interieur-v1"),
        ("intérieur v2", None, "avatar-interieur-v2"), ("stylisé extérieur", "exterieur", None),
        ("extérieur v1", None, "avatar-exterieur-v1"), ("extérieur v2", None, "avatar-exterieur-v2"),
    ]
    lignes = [("face, texture", "visage-face-texture", "face"), ("face, argile", "visage-face-argile", "face"),
              ("profil, texture", "visage-profil-texture", "gauche"), ("profil, argile", "visage-profil-argile", "gauche")]
    t = 240
    feuille = Image.new("RGB", (6 * (t + 8) + 8, 50 + 4 * (t + 26) + 30), FOND)
    dessin = ImageDraw.Draw(feuille)
    for j, (titre, jeu, essai) in enumerate(colonnes):
        x = 8 + j * (t + 8)
        etiquette(dessin, (x, 10), titre, 15)
        if essai:
            nez = mesures[essai]["nez"]
            etiquette(dessin, (x, 30), f"nez {nez['surface_cm2']} cm², avance {nez['avancee_cm']} cm", 12, GRIS)
        for i, (_, rendu, vue) in enumerate(lignes):
            y = 50 + i * (t + 26)
            if j == 0:
                etiquette(dessin, (8, y + t + 4), lignes[i][0], 12, GRIS)
            if essai:
                feuille.paste(vignette(RENDUS / essai / f"{rendu}.png", t, t), (x, y))
            elif "argile" not in rendu:
                feuille.paste(tete_stylisee(VUES / f"{jeu}-{vue}.png", t), (x, y))
    return feuille


def planche_tete(essai: str, analyse: dict) -> tuple[Image.Image, Image.Image]:
    """Tête seule : rendus texturés et en argile, puis les bustes stylisés envoyés (hors Git)."""
    d = RENDUS / essai
    largeur = 4 * COL + 5 * 10
    complete = Image.new("RGB", (largeur, 60 + 3 * (COL + 34)), FOND)
    dessin = ImageDraw.Draw(complete)
    etiquette(dessin, (10, 10), essai, 20)
    nez = analyse["nez"]
    etiquette(dessin, (10, 36), resume(analyse) + f" · nez {nez['surface_cm2']} cm², avance {nez['avancee_cm']} cm", 14, GRIS)
    refs = {"face": "tete-face.png", "profil": "tete-gauche.png", "dos": "tete-dos.png"}
    lignes = [("rendu texturé", "texture"), ("argile (forme seule)", "argile"), ("buste stylisé envoyé", None)]
    for i, (titre, suffixe) in enumerate(lignes):
        y = 60 + i * (COL + 34)
        etiquette(dessin, (10, y), titre, 14, GRIS)
        for j, angle in enumerate(ANGLES):
            x = 10 + j * (COL + 10)
            if suffixe:
                complete.paste(vignette(d / f"{angle}-{suffixe}.png", COL, COL), (x, y + 20))
            elif angle in refs:
                complete.paste(vignette(VUES / refs[angle], COL, COL), (x, y + 20))
    publique = complete.crop((0, 0, largeur, 60 + 2 * (COL + 34)))
    return complete, publique


def sur_fond(rendu: Image.Image, fond: tuple = (217, 217, 217)) -> Image.Image:
    """Pose un rendu à fond transparent sur le gris #D9D9D9 des photos préparées."""
    toile = Image.new("RGBA", rendu.size, fond + (255,))
    return Image.alpha_composite(toile, rendu.convert("RGBA")).convert("RGB")


def planche_tetes_photos() -> Image.Image:
    """Photos de Kerem, tête actuelle (intérieur v1, argile) et nouvelles têtes, sous les mêmes angles.

    La planche montre les photos : elle reste dans brut/ (hors Git).
    """
    photos = RACINE / "references" / "photos" / "prepared"
    actuel = RACINE / "making-of" / "phase-02" / "brut" / "etape-d" / "face-a-face"
    angles = ["01-visage-face", "03-visage-trois-quarts-cote-droit", "04-visage-trois-quarts-cote-gauche",
              "05-visage-profil-cote-droit", "06-visage-profil-cote-gauche"]
    colonnes = [("photo", None), ("tête actuelle (intérieur v1)", actuel),
                ("tete-v1", RENDUS / "tete-v1"), ("tete-v2", RENDUS / "tete-v2")]
    t = 330
    feuille = Image.new("RGB", (len(colonnes) * (t + 8) + 8, 36 + len(angles) * (t + 8)), FOND)
    dessin = ImageDraw.Draw(feuille)
    for j, (titre, dossier) in enumerate(colonnes):
        x = 8 + j * (t + 8)
        etiquette(dessin, (x, 10), titre, 15)
        for i, angle in enumerate(angles):
            if dossier is None:
                img = Image.open(photos / f"{angle}.png").convert("RGB")
            elif dossier == actuel:
                img = sur_fond(Image.open(dossier / f"avatar-{angle}.png"))
            else:
                img = sur_fond(Image.open(dossier / f"photo-{angle}.png"))
            feuille.paste(img.resize((t, t), Image.LANCZOS), (x, 36 + i * (t + 8)))
    return feuille


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    PUBLIC.mkdir(parents=True, exist_ok=True)
    if (RENDUS / "tetes-mesures.json").exists() and not sys.argv[1:]:
        planche_visages().save(RENDUS / "visages-comparaison.png")
    # Sans argument : tous les essais. Avec des noms d'essais : seulement ceux-là (les vues préparées
    # de l'extérieur ont changé le 12/11 : on ne refait pas les planches des essais v1 et v2).
    choisis = sys.argv[1:]
    if all((RENDUS / t / "photo-01-visage-face.png").exists() for t in ("tete-v1", "tete-v2")):
        planche_tetes_photos().save(RENDUS / "tetes-photos.png")
    for dossier in sorted(p for p in RENDUS.iterdir() if p.is_dir()):
        essai = dossier.name
        if choisis and essai not in choisis:
            continue
        analyse = json.loads((dossier / "analyse.json").read_text(encoding="utf-8"))
        if essai.startswith("avatar"):
            jeu = "interieur" if "interieur" in essai else "exterieur"
            complete, publique = planche_personnage(essai, jeu, analyse)
        elif essai.startswith("tete"):
            complete, publique = planche_tete(essai, analyse)
        else:
            complete, publique = planche_manteau(essai, analyse)
        complete.save(RENDUS / f"{essai}-planche.png")
        publique.save(PUBLIC / f"{essai}.webp", quality=85)
        journal.info("%s : planche %s, version publique %s", essai, complete.size, publique.size)


if __name__ == "__main__":
    main()
