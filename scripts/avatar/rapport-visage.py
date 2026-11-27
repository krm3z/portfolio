"""Phase 02 · planche « photos de Kerem / avatar » avec le rapport hauteur / largeur du visage (hors Blender).

Entrées : references/photos/prepared/*.png (photos préparées) et les rendus de
scripts/avatar/blender/rendus.py (rendus_face_a_face) dans making-of/phase-02/brut/etape-d/face-a-face-v5/.
Sortie : making-of/phase-02/brut/etape-d/face-a-face-v5/planche-rapport.png. Elle montre les photos :
elle reste hors de Git (décision de la phase 00).

Mesure, sur la vue de face (même cadrage pour la photo et le rendu, rendu orthographique) :
- hauteur : de la racine des cheveux, au milieu du front, au bas du menton ;
- largeur : le visage à son plus large sous les oreilles (silhouette, lue ligne par ligne).
La racine des cheveux et le bas du menton se relèvent à l'œil sur des agrandissements quadrillés
(scratchpad regle.py) ; pour le rendu, le menton se lit sur un rendu en argile unie, sans la barbe
peinte, dont le bord bas trompe la lecture. La largeur se calcule toute seule.

Usage (depuis la racine) : .venv/Scripts/python scripts/avatar/rapport-visage.py
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

RACINE = Path(__file__).resolve().parents[2]
PHOTOS = RACINE / "references" / "photos" / "prepared"
DOSSIER = RACINE / "making-of" / "phase-02" / "brut" / "etape-d" / "face-a-face-v5"
FOND = (217, 217, 217)  # #D9D9D9, le fond des photos préparées
AMBRE = (242, 163, 58)
TUILE = 520
MARGE = 8

# Repères relevés à l'œil (pixels de l'image 1024 × 1024), le 15/11/2026
RELEVES = {
    "photo": {"racine": 150, "menton": 597, "lignes_largeur": (440, 520)},
    "rendu": {"racine": 149, "menton": 577, "lignes_largeur": (430, 480)},
}
# Avant les corrections (version B validée) : même racine ; le bas du menton est remonté de la descente
# mesurée sur le modèle (10,4 mm, soit 19 px à cette échelle) ; largeur relevée sur l'ancien rendu.
AVANT = {"hauteur": 577 - 19 - 150, "largeur": 298}


def police(taille: int) -> ImageFont.ImageFont:
    try:
        return ImageFont.truetype("C:/Windows/Fonts/consola.ttf", taille)
    except OSError:
        return ImageFont.load_default(size=taille)


def ouvrir(chemin: Path) -> tuple[Image.Image, np.ndarray]:
    """Image sur fond #D9D9D9 et masque du sujet (tout ce qui n'est pas le fond)."""
    img = Image.open(chemin).convert("RGBA")
    if img.getextrema()[3][0] < 255:  # rendu à fond transparent
        sujet = np.asarray(img)[..., 3] >= 128
        img = Image.alpha_composite(Image.new("RGBA", img.size, FOND + (255,)), img)
    else:
        sujet = np.abs(np.asarray(img)[..., :3].astype(int) - FOND).sum(axis=2) > 12
    return img.convert("RGB"), sujet


def largeur_max(sujet: np.ndarray, lignes: tuple) -> tuple[int, int, int]:
    """Ligne où le sujet est le plus large entre deux lignes (sous les oreilles) : (y, gauche, droite)."""
    meilleure = (0, 0, 0)
    for y in range(lignes[0], lignes[1] + 1):
        x = np.flatnonzero(sujet[y])
        if x.size and x.max() - x.min() > meilleure[2] - meilleure[1]:
            meilleure = (y, int(x.min()), int(x.max()))
    return meilleure


def annoter(img: Image.Image, sujet: np.ndarray, releve: dict) -> tuple[Image.Image, float]:
    y, g, d = largeur_max(sujet, releve["lignes_largeur"])
    hauteur, largeur = releve["menton"] - releve["racine"], d - g
    dessin = ImageDraw.Draw(img)
    for z in (releve["racine"], releve["menton"]):
        dessin.line([(g - 30, z), (d + 30, z)], fill=AMBRE, width=3)
    dessin.line([(g, y), (d, y)], fill=AMBRE, width=3)
    dessin.line([(d + 45, releve["racine"]), (d + 45, releve["menton"])], fill=AMBRE, width=3)
    return img, hauteur / largeur


def main() -> None:
    lignes = [("01-visage-face", "face"), ("03-visage-trois-quarts-cote-droit", "trois quarts"),
              ("05-visage-profil-cote-droit", "profil")]
    entete = 64
    planche = Image.new("RGB", (2 * TUILE + 3 * MARGE, entete + len(lignes) * (TUILE + 30 + MARGE)), (14, 15, 17))
    dessin = ImageDraw.Draw(planche)
    rapports = {}
    for i, (nom, titre) in enumerate(lignes):
        y0 = entete + i * (TUILE + 30 + MARGE)
        for j, (source, chemin) in enumerate((("photo", PHOTOS / f"{nom}.png"), ("rendu", DOSSIER / f"avatar-{nom}.png"))):
            img, sujet = ouvrir(chemin)
            if i == 0:
                img, rapports[source] = annoter(img, sujet, RELEVES[source])
            x0 = MARGE + j * (TUILE + MARGE)
            legende = f"{titre} · {'photo' if source == 'photo' else 'avatar'}"
            if i == 0:
                legende += f" · hauteur / largeur {rapports[source]:.2f}".replace(".", ",")
            dessin.text((x0, y0 + 6), legende, fill=(237, 237, 234), font=police(16))
            planche.paste(img.resize((TUILE, TUILE), Image.LANCZOS), (x0, y0 + 30))
    avant = AVANT["hauteur"] / AVANT["largeur"]
    resume = (f"Rapport hauteur / largeur du visage : photo {rapports['photo']:.2f} · avatar avant "
              f"{avant:.2f} · avatar maintenant {rapports['rendu']:.2f}").replace(".", ",")
    dessin.text((MARGE, 12), resume, fill=(237, 237, 234), font=police(18))
    dessin.text((MARGE, 38), "Hauteur : racine des cheveux → bas du menton. Largeur : le plus large sous les oreilles.",
                fill=(154, 156, 159), font=police(14))
    planche.save(DOSSIER / "planche-rapport.png")
    print(DOSSIER / "planche-rapport.png", planche.size, {k: round(v, 3) for k, v in rapports.items()}, round(avant, 3))


if __name__ == "__main__":
    main()
