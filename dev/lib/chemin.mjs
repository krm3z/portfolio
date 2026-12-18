// Chemin de l'avatar (PATH_AVATAR) : une polyligne de points [x, y, z], parcourue à vitesse constante.
// Le même calcul existe en Python (scripts/scene/chemin.py) ; un test croisé compare les deux.

/** Vitesse de walk, en m/s (blender/avatar-offsets.json → marche.vitesse_m_s) : les pieds ne glissent pas. */
export const VITESSE_MARCHE = 1.223

const distance = (a, b) => Math.hypot(...a.map((v, i) => v - b[i]))
const interpoler = (a, b, u) => a.map((v, i) => v + (b[i] - v) * u)

/** Longueur totale de la polyligne. */
export function longueur(points) {
  let total = 0
  for (let i = 1; i < points.length; i++) total += distance(points[i - 1], points[i])
  return total
}

/** Position et tangente (unitaire) à une distance donnée depuis le début, bornée aux extrémités. */
export function pointA(points, d) {
  if (d <= 0) return { position: [...points[0]], tangente: direction(points[0], points[1]) }
  let parcouru = 0
  for (let i = 1; i < points.length; i++) {
    const segment = distance(points[i - 1], points[i])
    if (parcouru + segment >= d && segment > 0) {
      return { position: interpoler(points[i - 1], points[i], (d - parcouru) / segment), tangente: direction(points[i - 1], points[i]) }
    }
    parcouru += segment
  }
  const n = points.length
  return { position: [...points[n - 1]], tangente: direction(points[n - 2], points[n - 1]) }
}

function direction(a, b) {
  const d = distance(a, b)
  return b.map((v, i) => (v - a[i]) / d)
}

/** Points espacés d'un pas constant le long du chemin ; le pas est ajusté pour tomber juste sur le dernier point. */
export function reechantillonner(points, pas) {
  const total = longueur(points)
  const n = Math.max(1, Math.round(total / pas))
  return Array.from({ length: n + 1 }, (_, k) => (k === n ? [...points.at(-1)] : pointA(points, (total * k) / n).position))
}

/** Durée de marche en secondes pour une longueur donnée. */
export const dureeMarche = (metres, vitesse = VITESSE_MARCHE) => metres / vitesse
