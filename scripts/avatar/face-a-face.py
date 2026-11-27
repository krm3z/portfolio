"""Phase 02 · face-à-face : photos de Kerem et avatar sous les mêmes angles (hors Blender).

Entrées : references/photos/prepared/*.png (photos préparées, étape A) et les rendus à fond transparent
de scripts/avatar/blender/rendus.py : making-of/phase-02/brut/etape-d/face-a-face/avatar-*.png
(version A) et, s'il existe, face-a-face-B/ (version B, bouche descendue).
Sortie : making-of/phase-02/brut/etape-d/face-a-face/planche.png. Elle montre les photos : elle reste
hors de Git (décision de la phase 00).

Usage (depuis la racine) : .venv/Scripts/python scripts/avatar/face-a-face.py
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

RACINE = Path(__file__).resolve().parents[2]
PHOTOS = RACINE / "references" / "photos" / "prepared"
DOSSIER = RACINE / "making-of" / "phase-02" / "brut" / "etape-d" / "face-a-face"
DOSSIER_B = DOSSIER.with_name("face-a-face-B")
FOND = (217, 217, 217)  # #D9D9D9, le fond des photos préparées
COTE = 1024
MARGE = 8
PHOTOS_CORPS = ("07-corps-face", "08-corps-dos", "09-corps-profil-cote-gauche", "10-corps-profil-cote-droit")


def sur_fond(rendu: Image.Image) -> Image.Image:
    fond = Image.new("RGBA", rendu.size, FOND + (255,))
    return Image.alpha_composite(fond, rendu.convert("RGBA")).convert("RGB")


def cadrer_comme_photo(rendu: Image.Image) -> Image.Image:
    """Même cadrage que preparer-photos.py : carré de 1,08 fois le sujet, centré sur sa boîte."""
    alpha = np.asarray(rendu.convert("RGBA"))[..., 3] > 128
    ys, xs = np.nonzero(alpha)
    cote = int(max(ys.max() - ys.min(), xs.max() - xs.min()) * 1.08)
    cx, cy = (xs.min() + xs.max()) // 2, (ys.min() + ys.max()) // 2
    toile = Image.new("RGBA", (cote, cote), (0, 0, 0, 0))
    toile.paste(rendu, (cote // 2 - cx, cote // 2 - cy))
    return toile.resize((COTE, COTE), Image.LANCZOS)


def police(taille: int) -> ImageFont.ImageFont:
    try:
        return ImageFont.truetype("C:/Windows/Fonts/consola.ttf", taille)
    except OSError:
        return ImageFont.load_default(size=taille)


def main() -> None:
    noms = sorted(p.stem.removeprefix("avatar-") for p in DOSSIER.glob("avatar-*.png"))
    visages = [n for n in noms if n not in PHOTOS_CORPS]
    corps = [n for n in noms if n in PHOTOS_CORPS]
    avec_b = DOSSIER_B.exists()
    colonnes = 3 if avec_b else 2      # photo, version A, version B
    t = 320                            # vignette d'un visage
    par_ligne = 2                      # deux photos par ligne
    largeur = par_ligne * (colonnes * (t + MARGE) + MARGE) + MARGE
    lignes = (len(visages) + par_ligne - 1) // par_ligne
    tc = (largeur - 2 * MARGE) // (2 * len(corps)) - MARGE if corps else 0  # vignette d'un corps
    hauteur = MARGE + lignes * (t + 26 + MARGE) + (tc + 26 + 2 * MARGE if corps else 0)
    planche = Image.new("RGB", (largeur, hauteur), (14, 15, 17))
    dessin = ImageDraw.Draw(planche)
    petit = police(14)
    for i, nom in enumerate(visages):
        x0 = MARGE + (i % par_ligne) * (colonnes * (t + MARGE) + MARGE)
        y0 = MARGE + (i // par_ligne) * (t + 26 + MARGE)
        dessin.text((x0, y0 + 4), nom + ("  ·  photo, A, B" if avec_b else "  ·  photo, avatar"), fill=(237, 237, 234), font=petit)
        images = [Image.open(PHOTOS / f"{nom}.png").convert("RGB"), sur_fond(Image.open(DOSSIER / f"avatar-{nom}.png"))]
        if avec_b:
            images.append(sur_fond(Image.open(DOSSIER_B / f"avatar-{nom}.png")))
        for k, img in enumerate(images):
            planche.paste(img.resize((t, t), Image.LANCZOS), (x0 + k * (t + MARGE), y0 + 26))
    y0 = MARGE + lignes * (t + 26 + MARGE) + MARGE
    for i, nom in enumerate(corps):
        x0 = MARGE + i * 2 * (tc + MARGE)
        dessin.text((x0, y0 + 4), nom, fill=(237, 237, 234), font=petit)
        photo = Image.open(PHOTOS / f"{nom}.png").convert("RGB")
        avatar = sur_fond(cadrer_comme_photo(Image.open(DOSSIER / f"avatar-{nom}.png").convert("RGBA")))
        planche.paste(photo.resize((tc, tc), Image.LANCZOS), (x0, y0 + 26))
        planche.paste(avatar.resize((tc, tc), Image.LANCZOS), (x0 + tc + MARGE, y0 + 26))
    planche.save(DOSSIER / "planche.png")
    print(DOSSIER / "planche.png", planche.size)


if __name__ == "__main__":
    main()
