"""Phase 02 · F8 : poster de l'avatar sur fond --night, en WebP, avec la part d'ambre mesurée (hors Blender).

Entrée : making-of/phase-02/brut/etape-f/poster-transparent.png (scripts/avatar/blender/poster.py).
Sortie : public/images/avatar-poster.webp (1600 × 1000). Cible : moins de 200 Ko (skill image) et
moins de 5 % d'ambre (règle de l'ambre, mesurée comme en phase 01 : teinte de #F2A33A, saturée, lumineuse).

Usage (depuis la racine) : .venv/Scripts/python scripts/avatar/poster.py
"""

import colorsys
from pathlib import Path

import numpy as np
from PIL import Image

RACINE = Path(__file__).resolve().parents[2]
ENTREE = RACINE / "making-of" / "phase-02" / "brut" / "etape-f" / "poster-transparent.png"
SORTIE = RACINE / "public" / "images" / "avatar-poster.webp"
NIGHT = (14, 15, 17)          # #0E0F11
TEINTE_AMBRE = colorsys.rgb_to_hsv(0xF2 / 255, 0xA3 / 255, 0x3A / 255)[0]  # 0,095 (34°)
QUALITE = 82


def part_ambre(rgb: np.ndarray) -> float:
    """Pixels de la teinte de l'ambre (± 12°), saturés (> 0,35) et lumineux (> 0,25)."""
    x = rgb.reshape(-1, 3).astype(np.float32) / 255
    mx, mn = x.max(axis=1), x.min(axis=1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = x[:, 0], x[:, 1], x[:, 2]
    d = np.maximum(mx - mn, 1e-6)
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6
    proche = np.abs(((h - TEINTE_AMBRE + 0.5) % 1.0) - 0.5) < 12 / 360
    return float((proche & (sat > 0.35) & (mx > 0.25)).mean())


def main() -> None:
    rendu = Image.open(ENTREE).convert("RGBA")
    fond = Image.new("RGBA", rendu.size, NIGHT + (255,))
    image = Image.alpha_composite(fond, rendu).convert("RGB")
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    image.save(SORTIE, "WEBP", quality=QUALITE, method=6)
    ambre = part_ambre(np.asarray(image))
    print(f"{SORTIE.relative_to(RACINE)} : {image.size[0]} × {image.size[1]}, {SORTIE.stat().st_size / 1024:.1f} Ko, ambre {ambre * 100:.2f} %")


if __name__ == "__main__":
    main()
