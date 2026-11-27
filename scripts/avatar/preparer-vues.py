"""Phase 02 · préparation des vues envoyées à l'outil image vers 3D (étape C).

Ce que fait le script, sans jamais toucher references/stylise/ :
1. mesure chaque vue (haut du crâne, ceinture, bout des doigts, pieds, angle des bras) ;
2. ramène toutes les vues au même cadrage (1024 × 1024, même hauteur de personnage,
   pieds sur la même ligne, torse centré) dans references/stylise-prepare/ (hors Git) ;
3. fabrique la vue droite par miroir de la vue gauche (montre effacée pour l'extérieur) ;
4. écrit les mesures et une planche de contrôle dans making-of/phase-02/brut/ (hors Git).

Usage (depuis la racine) : .venv\\Scripts\\python scripts/avatar/preparer-vues.py
"""

import json
import sys
import logging
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

journal = logging.getLogger("preparer-vues")

RACINE = Path(__file__).resolve().parents[2]
SOURCE = RACINE / "references" / "stylise"
SORTIE = RACINE / "references" / "stylise-prepare"
BRUT = RACINE / "making-of" / "phase-02" / "brut"

TAILLE = 1024  # côté de l'image envoyée
HAUTEUR_CIBLE = 0.89  # hauteur du personnage / hauteur de l'image (valeur des images d'origine)
PIEDS_CIBLE = 0.965  # ligne des pieds, en fraction de la hauteur de l'image
VUES = ["face", "gauche", "dos"]
# Côté de l'image où se trouve le dos du personnage, pour les profils (vue gauche : nez à gauche).
DOS_A = {"gauche": "droite", "droite-miroir": "gauche"}

# Montre de exterieur-gauche.png (coordonnées de l'image d'origine 1438 px), effacée avant le miroir :
# on prolonge la manche du manteau en recopiant la laine située 34 px plus haut.
MONTRE_EXT_GAUCHE = (708, 766, 793, 802)  # x0, y0, x1, y1
DECALAGE_MANCHE = 34


def charger(jeu: str, vue: str) -> tuple[Image.Image, str]:
    """Charge une vue, quel que soit son format (.png ou .webp)."""
    for ext in (".png", ".webp", ".jpg"):
        chemin = SOURCE / f"{jeu}-{vue}{ext}"
        if chemin.exists():
            return Image.open(chemin).convert("RGB"), chemin.name
    raise FileNotFoundError(f"{jeu}-{vue} introuvable dans {SOURCE}")


def couleur_fond(img: Image.Image) -> np.ndarray:
    """Couleur du fond : médiane d'une bande de 12 px sur les quatre bords."""
    a = np.asarray(img)
    bords = np.concatenate([a[:12].reshape(-1, 3), a[-12:].reshape(-1, 3),
                            a[:, :12].reshape(-1, 3), a[:, -12:].reshape(-1, 3)])
    return np.median(bords, axis=0)


_session_rembg = None


def masque_personnage(img: Image.Image) -> np.ndarray:
    """Silhouette du personnage détourée par rembg (modèle u2net_human_seg).

    Un simple écart au fond ne suffit pas : la chemise blanche est trop proche du fond gris.
    Les trous sont bouchés ; l'espace entre un bras et le torse touche le fond extérieur,
    ce n'est pas un trou : il reste vide. On garde les grandes zones seulement.
    """
    global _session_rembg
    from rembg import new_session, remove  # import tardif : le modèle se charge une seule fois

    if _session_rembg is None:
        _session_rembg = new_session("u2net_human_seg")
    alpha = np.asarray(remove(img, session=_session_rembg, only_mask=True))
    m = ndimage.binary_fill_holes(alpha > 128)
    etiquettes, n = ndimage.label(m)
    if n == 0:
        raise ValueError("personnage introuvable")
    tailles = ndimage.sum(m, etiquettes, range(1, n + 1))
    garder = [i + 1 for i, t in enumerate(tailles) if t > 0.002 * m.size]
    return np.isin(etiquettes, garder)


def segments(ligne: np.ndarray) -> list[tuple[int, int]]:
    """Plages continues de True dans une ligne du masque : liste de (début, fin)."""
    d = np.diff(np.concatenate([[0], ligne.astype(np.int8), [0]]))
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1))


def mesurer(img: Image.Image, dos_a: str | None = None) -> dict:
    """Repères du personnage, en pixels de l'image et en fraction de sa hauteur.

    dos_a : None pour une vue de face ou de dos ; « droite » ou « gauche » pour un profil,
    selon le côté de l'image où se trouve le dos du personnage.
    """
    a = np.asarray(img).astype(np.int16)
    m = masque_personnage(img)
    lignes = np.flatnonzero(m.any(axis=1))
    haut = int(lignes[0])
    lum = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    # Bas : dernière ligne avec des pixels très sombres (chaussures), pour ignorer l'ombre au sol.
    sombre = (lum < 70) & m
    bas = int(np.flatnonzero(sombre.any(axis=1))[-1])
    h = bas - haut
    y_torse = haut + int(0.40 * h)
    seg = max(segments(m[y_torse]), key=lambda s: s[1] - s[0])
    if dos_a is None:
        # Face ou dos : la tête donne l'axe du corps, même si un bras touche le torse.
        ys, xs = np.nonzero(m[haut + int(0.02 * h):haut + int(0.10 * h)])
        centre = float(xs.mean())
        x_ceinture = centre
    else:
        # Profil : centre du segment du torse ; la ceinture ne se voit que devant le ventre,
        # car le bras qui pend la cache au milieu et à l'arrière.
        centre = (seg[0] + seg[1]) / 2
        largeur = seg[1] - seg[0]
        x_ceinture = seg[0] + 0.12 * largeur if dos_a == "droite" else seg[1] - 0.12 * largeur
    # Ceinture : première ligne sombre dans une bande de 31 px, entre 38 % et 62 % de la hauteur.
    ceinture = None
    for y in range(haut + int(0.38 * h), haut + int(0.62 * h)):
        bande = lum[y, int(x_ceinture) - 15:int(x_ceinture) + 16]
        if np.median(bande) < 70:
            ceinture = y
            break
    # Mains : peau (rouge > vert > bleu) hors du torse, entre 40 % et 80 % de la hauteur.
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    peau = m & (r > 95) & (r > g) & (g > b) & (r - b > 25)
    peau[: haut + int(0.40 * h)] = False
    peau[haut + int(0.80 * h):] = False
    etiq, n = ndimage.label(peau)
    mains = []
    if n:
        tailles = ndimage.sum(peau, etiq, range(1, n + 1))
        for i in np.argsort(tailles)[::-1][:2]:
            if tailles[i] < 0.0004 * peau.size:
                continue
            ys, xs = np.nonzero(etiq == i + 1)
            mains.append({"x": float(xs.mean()), "doigts": int(ys.max()), "haut": int(ys.min())})
    # Angle des bras (vues de face et de dos) : axe des segments de bras, de l'aisselle au poignet.
    angles = {}
    for cote, signe in (("gauche_image", -1), ("droite_image", 1)):
        main = next((mn for mn in mains if (mn["x"] - centre) * signe > 0), None)
        if main is None:
            continue
        xs_bras, ys_bras = [], []
        for y in range(haut + int(0.15 * h), main["haut"]):
            segs = segments(m[y])
            torse = [s for s in segs if s[0] <= centre <= s[1]]
            # Segments de ce côté du torse ; le bras est le plus large d'entre eux.
            cote_segs = [s for s in segs if s not in torse and ((s[0] + s[1]) / 2 - centre) * signe > 0]
            if torse and cote_segs:
                s = max(cote_segs, key=lambda seg: seg[1] - seg[0])
                xs_bras.append((s[0] + s[1]) / 2)
                ys_bras.append(y)
        if len(ys_bras) > 20:
            pente = np.polyfit(ys_bras, xs_bras, 1)[0]
            angles[cote] = round(float(np.degrees(np.arctan(abs(pente)))), 1)
    rel = lambda y: None if y is None else round((y - haut) / h, 4)
    return {
        "taille": list(img.size), "haut": haut, "bas": bas, "hauteur": h,
        "hauteur_rel_image": round(h / img.size[1], 4), "centre_torse": round(float(centre), 1),
        "ceinture": ceinture, "ceinture_rel": rel(ceinture),
        "doigts_rel": [rel(mn["doigts"]) for mn in sorted(mains, key=lambda mn: mn["x"])],
        "angle_bras_deg": angles,
    }


def cadrer(img: Image.Image, mes: dict) -> Image.Image:
    """Même cadrage pour toutes les vues : hauteur, ligne des pieds et torse centré identiques."""
    echelle = (HAUTEUR_CIBLE * TAILLE) / mes["hauteur"]
    w, h = img.size
    reduite = img.resize((round(w * echelle), round(h * echelle)), Image.LANCZOS)
    fond = tuple(int(v) for v in couleur_fond(img))
    toile = Image.new("RGB", (TAILLE, TAILLE), fond)
    dx = round(TAILLE / 2 - mes["centre_torse"] * echelle)
    dy = round(PIEDS_CIBLE * TAILLE - mes["bas"] * echelle)
    toile.paste(reduite, (dx, dy))
    return toile


def effacer_montre(img: Image.Image) -> Image.Image:
    """Prolonge la manche du manteau sur la montre (vue extérieure gauche, avant le miroir)."""
    x0, y0, x1, y1 = MONTRE_EXT_GAUCHE
    a = np.asarray(img).copy()
    a[y0:y1, x0:x1] = a[y0 - DECALAGE_MANCHE:y1 - DECALAGE_MANCHE, x0:x1]
    retouche = Image.fromarray(a)
    # Bords adoucis sur 2 px pour que le raccord ne se voie pas.
    masque = Image.new("L", img.size, 0)
    ImageDraw.Draw(masque).rectangle((x0 + 2, y0 + 2, x1 - 3, y1 - 3), fill=255)
    return Image.composite(retouche, img, masque.filter(ImageFilter.GaussianBlur(2)))


def police_lisible(taille: int) -> ImageFont.ImageFont:
    """Consolas (Windows) affiche les accents ; sinon la police intégrée de Pillow."""
    try:
        return ImageFont.truetype("C:/Windows/Fonts/consola.ttf", taille)
    except OSError:
        return ImageFont.load_default(size=taille)


def planche(jeux_vues: list[tuple[str, list[tuple[str, Image.Image]]]], mesures: dict, chemin: Path) -> None:
    """Planche de contrôle : vues cadrées côte à côte, lignes de repère mesurées sur chaque vue."""
    tuile = 360
    police = police_lisible(14)
    lignes = len(jeux_vues)
    feuille = Image.new("RGB", (4 * (tuile + 12) + 12, lignes * (tuile + 70) + 12), (14, 15, 17))
    dessin = ImageDraw.Draw(feuille)
    couleurs = {"haut": (242, 163, 58), "ceinture": (79, 195, 247), "doigts": (129, 199, 132), "bas": (242, 163, 58)}
    for i, (nom_jeu, vues) in enumerate(jeux_vues):
        for j, (nom, img) in enumerate(vues):
            x, y = 12 + j * (tuile + 12), 12 + i * (tuile + 70)
            feuille.paste(img.resize((tuile, tuile), Image.LANCZOS), (x, y))
            mes = mesures[f"{nom_jeu}-{nom}-prepare"]
            k = tuile / TAILLE
            reperes = [("haut", mes["haut"]), ("ceinture", mes["ceinture"]), ("bas", mes["bas"])]
            reperes += [("doigts", mes["haut"] + d * mes["hauteur"]) for d in mes["doigts_rel"] if d is not None]
            for cle, yy in reperes:
                if yy is None:
                    continue
                dessin.line([(x, y + yy * k), (x + tuile, y + yy * k)], fill=couleurs[cle], width=1)
            angles = " / ".join(f"{v}°" for v in mes["angle_bras_deg"].values()) or "profil"
            ceinture = mes["ceinture_rel"] if mes["ceinture_rel"] is not None else "cachée"
            dessin.text((x, y + tuile + 6), f"{nom_jeu} · {nom}", fill=(237, 237, 234), font=police)
            dessin.text((x, y + tuile + 26), f"ceinture {ceinture} · bras {angles}", fill=(154, 156, 159), font=police)
            doigts = ", ".join(str(d) for d in mes["doigts_rel"])
            dessin.text((x, y + tuile + 46), f"doigts {doigts}", fill=(154, 156, 159), font=police)
    feuille.save(chemin)


def visages(img_avant: Image.Image, img_apres: Image.Image, mes_avant: dict, mes_apres: dict, chemin: Path) -> None:
    """Visage avant (planche d'origine) et après retouche, au même cadrage."""
    def cadre(img: Image.Image, mes: dict) -> Image.Image:
        cote = 0.17 * mes["hauteur"]
        cx = mes["centre_torse"]
        boite = (cx - cote / 2, mes["haut"] - 0.01 * mes["hauteur"], cx + cote / 2, mes["haut"] + cote)
        return img.crop(tuple(round(v) for v in boite)).resize((420, 420), Image.LANCZOS)
    feuille = Image.new("RGB", (2 * 420 + 36, 420 + 50), (14, 15, 17))
    feuille.paste(cadre(img_avant, mes_avant), (12, 12))
    feuille.paste(cadre(img_apres, mes_apres), (24 + 420, 12))
    police = police_lisible(16)
    d = ImageDraw.Draw(feuille)
    d.text((12, 440), "avant : planche d'origine", fill=(237, 237, 234), font=police)
    d.text((24 + 420, 440), "après : vue de face retouchée", fill=(237, 237, 234), font=police)
    feuille.save(chemin)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    SORTIE.mkdir(parents=True, exist_ok=True)
    BRUT.mkdir(parents=True, exist_ok=True)
    mesures, jeux_vues = {}, []
    for jeu in ("interieur", "exterieur"):
        preparees = []
        for vue in VUES:
            img, nom_fichier = charger(jeu, vue)
            mes = mesurer(img, DOS_A.get(vue))
            mes["fichier"] = nom_fichier
            if jeu == "exterieur" and vue != "face":
                mes["ceinture"] = mes["ceinture_rel"] = None  # cachée par le manteau
            mesures[f"{jeu}-{vue}-source"] = mes
            pret = cadrer(img, mes)
            pret.save(SORTIE / f"{jeu}-{vue}.png")
            preparees.append((vue, pret))
            if vue == "gauche":
                base = effacer_montre(img) if jeu == "exterieur" else img
                miroir = cadrer(base, mes).transpose(Image.FLIP_LEFT_RIGHT)
                miroir.save(SORTIE / f"{jeu}-droite-miroir.png")
                preparees.append(("droite-miroir", miroir))
        # Ordre de la planche : face, gauche, dos, droite (miroir)
        ordre = {"face": 0, "gauche": 1, "dos": 2, "droite-miroir": 3}
        preparees.sort(key=lambda p: ordre[p[0]])
        for nom, img in preparees:
            mes = mesurer(img, DOS_A.get(nom))
            if jeu == "exterieur" and nom != "face":
                mes["ceinture"] = mes["ceinture_rel"] = None  # cachée par le manteau
            mesures[f"{jeu}-{nom}-prepare"] = mes
        jeux_vues.append((jeu, preparees))
    # Visage : face d'origine prise dans la planche (premier personnage), face retouchée
    planche_origine = Image.open(SOURCE / "interieur-planche.png").convert("RGB")
    # Le premier personnage occupe le premier gros quart de la planche (le second commence vers 33 %).
    premier = planche_origine.crop((0, 0, int(planche_origine.size[0] * 0.27), planche_origine.size[1]))
    face_apres, _ = charger("interieur", "face")
    visages(premier, face_apres, mesurer(premier), mesures["interieur-face-source"], BRUT / "visage-avant-apres.png")
    (BRUT / "vues-mesures.json").write_text(json.dumps(mesures, indent=2, ensure_ascii=False), encoding="utf-8")
    planche(jeux_vues, mesures, BRUT / "vues-controle.png")
    for cle, mes in mesures.items():
        journal.info(
            "%-28s h=%4d (%s) ceinture=%s doigts=%s bras=%s",
            cle, mes["hauteur"], mes["hauteur_rel_image"], mes["ceinture_rel"], mes["doigts_rel"], mes["angle_bras_deg"],
        )


# Vues extérieures retouchées (12/11/2026) : bras écartés sur la face et le dos, profil gauche d'origine.
# Les retouches sont arrivées dans stylise-prepare/ (2048 px) et `stylise/exterieur-face.png` a été
# remplacé par une autre image : on part des copies mises à l'abri dans brut/exterieur-retouches/.
RETOUCHES = BRUT / "exterieur-retouches"
SOURCES_EXTERIEUR_V3 = {
    "face": RETOUCHES / "stylise-prepare-exterieur-face-0911.png",
    "gauche": SOURCE / "exterieur-gauche.png",
    "dos": RETOUCHES / "stylise-prepare-exterieur-dos-0911.png",
}


def ecart_bras(img: Image.Image, mes: dict) -> dict:
    """Plus petit écart (en cm, pour 1,75 m) entre chaque bras et le torse, de l'aisselle à la main."""
    m = masque_personnage(img)
    h, centre = mes["hauteur"], mes["centre_torse"]
    ecarts = {}
    for cote, signe in (("gauche_image", -1), ("droite_image", 1)):
        mini = None
        for y in range(mes["haut"] + int(0.22 * h), mes["haut"] + int(0.48 * h)):
            segs = segments(m[y])
            torse = [s for s in segs if s[0] <= centre <= s[1]]
            bras = [s for s in segs if s not in torse and ((s[0] + s[1]) / 2 - centre) * signe > 0]
            if not torse or not bras:
                continue
            t, b = torse[0], min(bras, key=lambda s: abs((s[0] + s[1]) / 2 - centre))
            ecart = (b[0] - t[1]) if signe > 0 else (t[0] - b[1])
            mini = ecart if mini is None else min(mini, ecart)
        ecarts[cote] = None if mini is None else round(175 * mini / h, 1)
    return ecarts


def preparer_exterieur_v3() -> dict:
    """Cadrage des 3 vues extérieures retouchées, miroir droit, planche et mesures (bras, écarts)."""
    mesures, preparees = {}, []
    for vue in VUES:
        img = Image.open(SOURCES_EXTERIEUR_V3[vue]).convert("RGB")
        if vue == "gauche":
            img = effacer_montre(img)  # la montre est retirée partout : face et dos retouchés, profil ici
        mes = mesurer(img, DOS_A.get(vue))
        mes["fichier"] = str(SOURCES_EXTERIEUR_V3[vue].relative_to(RACINE))
        if vue != "face":
            mes["ceinture"] = mes["ceinture_rel"] = None  # cachée par le manteau
        mes["ecart_bras_cm"] = ecart_bras(img, mes) if vue != "gauche" else {}
        mesures[f"exterieur-{vue}-source"] = mes
        pret = cadrer(img, mes)
        pret.save(SORTIE / f"exterieur-{vue}.png")
        preparees.append((vue, pret))
        if vue == "gauche":
            miroir = pret.transpose(Image.FLIP_LEFT_RIGHT)
            miroir.save(SORTIE / "exterieur-droite-miroir.png")
            preparees.append(("droite-miroir", miroir))
    ordre = {"face": 0, "gauche": 1, "dos": 2, "droite-miroir": 3}
    preparees.sort(key=lambda p: ordre[p[0]])
    for nom, img in preparees:
        mes = mesurer(img, DOS_A.get(nom))
        if nom != "face":
            mes["ceinture"] = mes["ceinture_rel"] = None
        mesures[f"exterieur-{nom}-prepare"] = mes
    (BRUT / "vues-mesures-exterieur-v3.json").write_text(json.dumps(mesures, indent=2, ensure_ascii=False), encoding="utf-8")
    planche([("exterieur", preparees)], mesures, BRUT / "vues-controle-exterieur-v3.png")
    return mesures


# Tête seule (12/11/2026) : bustes générés par Kerem pour refaire le visage (arrêt V2).
SOURCES_TETE = {v: SOURCE / f"tete-{v}.jpg" for v in VUES}
# Repères relevés à la règle (pas de 50 puis 25 px) sur les images de 2048 px : sommet des cheveux
# (masque), sourcils, yeux, bas des oreilles, bas du menton. Identiques à moins de 1 % entre les vues.
REPERES_TETE = {"sourcils": 725, "yeux": 847, "bas des oreilles": 1140, "menton": 1452}


def preparer_tete() -> dict:
    """Bustes de la tête : une seule échelle et un seul décalage vertical pour les trois vues.

    Les trois images sortent de Gemini au même cadrage : on n'aligne rien vue par vue en hauteur,
    on réduit tout de la même façon (le plus haut buste occupe 89 % de l'image, comme les vues
    du corps) et on centre chaque buste sur sa largeur, comme le fait l'outil de génération.
    """
    imgs = {v: Image.open(p).convert("RGB") for v, p in SOURCES_TETE.items()}
    mesures, preparees = {}, []
    boites = {}
    for v, img in imgs.items():
        m = masque_personnage(img)
        lignes, colonnes = np.flatnonzero(m.any(axis=1)), np.flatnonzero(m.any(axis=0))
        boites[v] = (int(lignes[0]), int(lignes[-1]), int(colonnes[0]), int(colonnes[-1]))
    haut = min(b[0] for b in boites.values())
    hauteur = max(b[1] for b in boites.values()) - haut
    echelle = HAUTEUR_CIBLE * TAILLE / hauteur
    dy = round((1 - HAUTEUR_CIBLE) / 2 * TAILLE - haut * echelle)
    for v, img in imgs.items():
        h0, b0, g0, d0 = boites[v]
        dx = round(TAILLE / 2 - (g0 + d0) / 2 * echelle)
        reduite = img.resize((round(img.size[0] * echelle), round(img.size[1] * echelle)), Image.LANCZOS)
        toile = Image.new("RGB", (TAILLE, TAILLE), tuple(int(c) for c in couleur_fond(img)))
        toile.paste(reduite, (dx, dy))
        toile.save(SORTIE / f"tete-{v}.png")
        preparees.append((v, toile))
        mesures[v] = {"fichier": SOURCES_TETE[v].name, "taille": list(img.size), "sommet_px": h0, "bas_px": b0,
                      "largeur_px": d0 - g0, "sommet_prepare": round(dy + h0 * echelle)}
        if v == "gauche":
            miroir = toile.transpose(Image.FLIP_LEFT_RIGHT)
            miroir.save(SORTIE / "tete-droite-miroir.png")
            preparees.append(("droite-miroir", miroir))
    reperes = {nom: round(dy + y * echelle) for nom, y in REPERES_TETE.items()}
    mesures["commun"] = {"echelle": round(echelle, 4), "decalage_vertical": dy, "reperes_prepares_px": reperes}
    # Planche : les 4 vues, mêmes lignes de repère partout
    tuile, police = 360, police_lisible(14)
    feuille = Image.new("RGB", (4 * (tuile + 12) + 12, tuile + 40), (14, 15, 17))
    dessin = ImageDraw.Draw(feuille)
    ordre = {"face": 0, "gauche": 1, "dos": 2, "droite-miroir": 3}
    for j, (nom, img) in enumerate(sorted(preparees, key=lambda p: ordre[p[0]])):
        x = 12 + j * (tuile + 12)
        feuille.paste(img.resize((tuile, tuile), Image.LANCZOS), (x, 12))
        for y in reperes.values():
            dessin.line([(x, 12 + y * tuile / TAILLE), (x + tuile, 12 + y * tuile / TAILLE)], fill=(242, 163, 58), width=1)
        dessin.text((x, tuile + 18), f"tete · {nom}", fill=(237, 237, 234), font=police)
    feuille.save(BRUT / "vues-controle-tete.png")
    (BRUT / "vues-mesures-tete.json").write_text(json.dumps(mesures, indent=2, ensure_ascii=False), encoding="utf-8")
    return mesures


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "tete":
        print(json.dumps(preparer_tete(), indent=2, ensure_ascii=False))
    elif len(sys.argv) > 1 and sys.argv[1] == "exterieur-v3":
        for cle, valeur in preparer_exterieur_v3().items():
            print(cle, valeur["hauteur_rel_image"], valeur["ceinture_rel"], valeur["doigts_rel"],
                  valeur["angle_bras_deg"], valeur.get("ecart_bras_cm"))
    else:
        main()
