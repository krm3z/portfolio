"""Phase 02 · étape A : contrôle et préparation des photos de Kerem.

Pour chaque photo de references/photos/ (jamais modifiée) :
- contrôle : netteté (variance du laplacien sur le sujet), exposition (luminance moyenne,
  pixels écrêtés), lumière uniforme (moitié gauche contre moitié droite du sujet), cadrage
  (sujet coupé par un bord) ;
- préparation : détourage rembg, exposition égalisée, fond gris clair #D9D9D9, carré de
  1024 px centré sur le sujet.
Sorties (hors Git) : references/photos/prepared/*.png, planche.png, controle.json.

Usage (depuis la racine) : .venv\\Scripts\\python scripts/avatar/preparer-photos.py
"""

import json
import logging
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
from scipy import ndimage

journal = logging.getLogger("preparer-photos")

RACINE = Path(__file__).resolve().parents[2]
PHOTOS = RACINE / "references" / "photos"
SORTIE = PHOTOS / "prepared"
FOND = (217, 217, 217)  # #D9D9D9
COTE = 1024
LUMINANCE_CIBLE = 140  # médiane de luminance visée sur le sujet

_session = None


def detourer(img: Image.Image) -> np.ndarray:
    """Masque du sujet (0 à 1) par rembg, modèle u2net_human_seg."""
    global _session
    from rembg import new_session, remove

    if _session is None:
        _session = new_session("u2net_human_seg")
    return np.asarray(remove(img, session=_session, only_mask=True)).astype(np.float32) / 255


def luminance(a: np.ndarray) -> np.ndarray:
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def controler(img: Image.Image, masque: np.ndarray) -> dict:
    """Mesures de qualité sur le sujet, à la même échelle pour toutes les photos (1024 px de haut)."""
    k = 1024 / img.size[1]
    petite = img.resize((round(img.size[0] * k), 1024), Image.LANCZOS)
    m = np.asarray(Image.fromarray((masque * 255).astype(np.uint8)).resize(petite.size)) > 128
    lum = luminance(np.asarray(petite).astype(np.float32))
    laplacien = ndimage.laplace(lum)
    sujet = lum[m]
    ys, xs = np.nonzero(m)
    milieu = (xs.min() + xs.max()) / 2
    gauche, droite = lum[m & (np.arange(m.shape[1])[None, :] < milieu)], lum[m & (np.arange(m.shape[1])[None, :] >= milieu)]
    bords = {"haut": ys.min() <= 2, "bas": ys.max() >= m.shape[0] - 3, "gauche": xs.min() <= 2, "droite": xs.max() >= m.shape[1] - 3}
    return {
        "nettete": round(float(laplacien[ndimage.binary_erosion(m, iterations=3)].var()), 1),
        "luminance_moyenne": round(float(sujet.mean()), 1),
        "ecretes_pct": round(100 * float(((sujet > 250) | (sujet < 5)).mean()), 2),
        "rapport_gauche_droite": round(float(max(gauche.mean(), droite.mean()) / max(1.0, min(gauche.mean(), droite.mean()))), 2),
        "sujet_coupe_par": [cote for cote, touche in bords.items() if touche],
    }


def preparer(img: Image.Image, masque: np.ndarray) -> Image.Image:
    """Sujet détouré, exposition égalisée, posé sur #D9D9D9, carré de 1024 px avec une marge."""
    a = np.asarray(img).astype(np.float32)
    sujet = masque > 0.5
    gain = LUMINANCE_CIBLE / max(1.0, float(np.median(luminance(a)[sujet])))
    a = np.clip(a * gain, 0, 255)
    alpha = masque[..., None]
    compo = a * alpha + np.array(FOND, dtype=np.float32) * (1 - alpha)
    ys, xs = np.nonzero(sujet)
    cote = int(max(ys.max() - ys.min(), xs.max() - xs.min()) * 1.08)
    cx, cy = (xs.min() + xs.max()) // 2, (ys.min() + ys.max()) // 2
    toile = Image.new("RGB", (cote, cote), FOND)
    toile.paste(Image.fromarray(compo.astype(np.uint8)), (cote // 2 - cx, cote // 2 - cy))
    return toile.resize((COTE, COTE), Image.LANCZOS)


def planche(preparees: list[tuple[str, Image.Image]], chemin: Path) -> None:
    cote, colonnes = 256, 4
    lignes = (len(preparees) + colonnes - 1) // colonnes
    feuille = Image.new("RGB", (colonnes * (cote + 8) + 8, lignes * (cote + 30) + 8), (14, 15, 17))
    dessin = ImageDraw.Draw(feuille)
    try:
        police = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 13)
    except OSError:
        police = ImageFont.load_default(size=13)
    for i, (nom, img) in enumerate(preparees):
        x, y = 8 + (i % colonnes) * (cote + 8), 8 + (i // colonnes) * (cote + 30)
        feuille.paste(img.resize((cote, cote), Image.LANCZOS), (x, y))
        dessin.text((x, y + cote + 6), nom, fill=(237, 237, 234), font=police)
    feuille.save(chemin)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    SORTIE.mkdir(parents=True, exist_ok=True)
    controles, preparees = {}, []
    for chemin in sorted(PHOTOS.glob("*.jpg")):
        img = ImageOps.exif_transpose(Image.open(chemin)).convert("RGB")  # respecte l'orientation du téléphone
        masque = detourer(img)
        controles[chemin.stem] = controler(img, masque)
        pret = preparer(img, masque)
        pret.save(SORTIE / f"{chemin.stem}.png")
        preparees.append((chemin.stem, pret))
    netteté_mediane = float(np.median([c["nettete"] for c in controles.values()]))
    for nom, c in controles.items():
        raisons = []
        if c["nettete"] < 0.5 * netteté_mediane:
            raisons.append("floue par rapport aux autres")
        if not 70 <= c["luminance_moyenne"] <= 200 or c["ecretes_pct"] > 5:
            raisons.append("exposition")
        if c["rapport_gauche_droite"] > 1.6:
            raisons.append("lumière inégale")
        if c["sujet_coupe_par"]:
            raisons.append("sujet coupé : " + ", ".join(c["sujet_coupe_par"]))
        c["a_refaire"] = raisons
        journal.info("%-38s netteté %7.1f · lum %5.1f · écrêtés %4.2f %% · G/D %4.2f · %s",
                     nom, c["nettete"], c["luminance_moyenne"], c["ecretes_pct"], c["rapport_gauche_droite"],
                     "; ".join(raisons) or "ok")
    (SORTIE / "controle.json").write_text(json.dumps(controles, indent=2, ensure_ascii=False), encoding="utf-8")
    planche(preparees, SORTIE / "planche.png")


if __name__ == "__main__":
    main()
