// Fonctions pures du scroll : bornes, interpolations, courbes et progression d'un chapitre.
// Utilisées par le DOM (ScrollTrigger) et par la 3D : un seul calcul, testé (src/lib/scroll.test.ts).

/** Borne une valeur entre min et max. */
export function clamp(valeur: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, valeur))
}

/** Interpolation linéaire de a vers b (t entre 0 et 1). */
export function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * t
}

/** Ramène valeur de [deA, aA] vers [deB, aB] ; bornée par défaut. Une plage vide renvoie l'une des bornes. */
export function remap(valeur: number, deA: number, aA: number, deB: number, aB: number, borner = true): number {
  if (aA === deA) return valeur >= aA ? aB : deB
  const t = (valeur - deA) / (aA - deA)
  return lerp(deB, aB, borner ? clamp(t, 0, 1) : t)
}

/**
 * Courbe de Bézier cubique CSS (cubic-bezier(x1, y1, x2, y2)) en fonction x → y.
 * Sert à reproduire en JS les courbes de motion.json (ease-out-expo : 0.16, 1, 0.3, 1).
 */
export function courbeBezier(x1: number, y1: number, x2: number, y2: number): (x: number) => number {
  const coord = (t: number, p1: number, p2: number): number => 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3
  const derivee = (t: number, p1: number, p2: number): number => 3 * (1 - t) ** 2 * p1 + 6 * (1 - t) * t * (p2 - p1) + 3 * t ** 2 * (1 - p2)
  return (x: number): number => {
    if (x <= 0) return 0
    if (x >= 1) return 1
    // Newton puis dichotomie : t tel que X(t) = x
    let t = x
    for (let i = 0; i < 8; i++) {
      const pente = derivee(t, x1, x2)
      if (Math.abs(pente) < 1e-6) break
      t -= (coord(t, x1, x2) - x) / pente
    }
    if (t < 0 || t > 1 || Math.abs(coord(t, x1, x2) - x) > 1e-6) {
      let [bas, haut] = [0, 1]
      t = x
      for (let i = 0; i < 40; i++) {
        if (coord(t, x1, x2) < x) bas = t
        else haut = t
        t = (bas + haut) / 2
      }
    }
    return coord(t, y1, y2)
  }
}

/**
 * Progression d'un chapitre (0 à 1) : 0 quand son haut atteint le haut de l'écran, 1 quand son bas atteint le bas.
 * @param defilement position du scroll (px)
 * @param debut haut de la section dans la page (px)
 * @param hauteur hauteur de la section (px)
 * @param ecran hauteur de l'écran (px)
 */
export function progressionSection(defilement: number, debut: number, hauteur: number, ecran: number): number {
  return remap(defilement, debut, debut + Math.max(0, hauteur - ecran), 0, 1)
}
