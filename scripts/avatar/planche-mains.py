"""Phase 02 · planche de contrôle des mains (hors Blender).

Entrées : les rendus de scripts/avatar/blender (main gauche et droite de chaque avatar : face, profil,
paume ; vues en pied) dans making-of/phase-02/brut/etape-d/mains-v8/, et la photo du corps de face.
Sorties :
- making-of/phase-02/v8-mains.webp : les rendus seuls (dans Git) ;
- making-of/phase-02/brut/etape-d/mains-v8/planche-photo.png : la même grille à côté de la photo du corps
  de face et de l'avatar en pied. Elle montre une photo : elle reste hors de Git (décision de la phase 00).

Usage (depuis la racine) : .venv/Scripts/python scripts/avatar/planche-mains.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RACINE = Path(__file__).resolve().parents[2]
DOSSIER = RACINE / "making-of" / "phase-02" / "brut" / "etape-d" / "mains-v8"
PHOTO = RACINE / "references" / "photos" / "07-corps-face.jpg"
SORTIE = RACINE / "making-of" / "phase-02" / "v8-mains.webp"
FOND = (14, 15, 17)        # --night
TEXTE = (154, 156, 159)    # --mist
TUILE, MARGE, BANDE = 400, 8, 26
AVATARS = ("interieur", "exterieur")
COTES = ("gauche", "droite")
VUES = ("face", "profil", "paume")


def police(taille: int) -> ImageFont.ImageFont:
    try:
        return ImageFont.truetype("C:/Windows/Fonts/consola.ttf", taille)
    except OSError:
        return ImageFont.load_default(size=taille)


def grille() -> Image.Image:
    """4 lignes (intérieur et extérieur, main gauche puis droite) × 3 vues, une étiquette par vignette."""
    largeur = len(VUES) * (TUILE + MARGE) + MARGE
    hauteur = len(AVATARS) * len(COTES) * (BANDE + TUILE + MARGE) + MARGE
    toile = Image.new("RGB", (largeur, hauteur), FOND)
    dessin = ImageDraw.Draw(toile)
    f = police(15)
    ligne = 0
    for avatar in AVATARS:
        for cote in COTES:
            y = MARGE + ligne * (BANDE + TUILE + MARGE)
            for k, vue in enumerate(VUES):
                x = MARGE + k * (TUILE + MARGE)
                dessin.text((x, y + 5), f"{avatar} · main {cote} · {vue}", fill=TEXTE, font=f)
                rendu = Image.open(DOSSIER / f"{avatar}-{cote}-{vue}.png").convert("RGB")
                toile.paste(rendu.resize((TUILE, TUILE), Image.LANCZOS), (x, y + BANDE))
            ligne += 1
    return toile


def colonne(image: Image.Image, hauteur: int, titre: str) -> Image.Image:
    """Une image à la hauteur de la grille, avec son titre."""
    h = hauteur - 2 * MARGE - BANDE
    l = round(image.width * h / image.height)
    toile = Image.new("RGB", (l + MARGE, hauteur), FOND)
    ImageDraw.Draw(toile).text((0, MARGE + 5), titre, fill=TEXTE, font=police(15))
    toile.paste(image.resize((l, h), Image.LANCZOS), (0, MARGE + BANDE))
    return toile


def main() -> None:
    g = grille()
    g.save(SORTIE, quality=88)
    photo = colonne(Image.open(PHOTO).convert("RGB"), g.height, "photo · corps de face")
    pied = colonne(Image.open(DOSSIER / "interieur-en-pied.png").convert("RGB"), g.height, "intérieur · en pied")
    planche = Image.new("RGB", (MARGE + photo.width + pied.width + g.width, g.height), FOND)
    planche.paste(photo, (MARGE, 0))
    planche.paste(pied, (MARGE + photo.width, 0))
    planche.paste(g, (MARGE + photo.width + pied.width, 0))
    planche.save(DOSSIER / "planche-photo.png")
    print(SORTIE.relative_to(RACINE), g.size, "·", (DOSSIER / "planche-photo.png").relative_to(RACINE), planche.size)


if __name__ == "__main__":
    main()
