// Tombée de la nuit : un seul nombre t pilote l'ambiance de la scène.
// t = 0 : jour (design/ambiance.json → jour) · t = 1 : heure bleue (candidates.heure-bleue) · t = 2 : nuit tombée (choisi.valeurs).
// Les nombres sont interpolés linéairement, les couleurs en linéaire (comme three.js les mélange), puis réécrites en hex sRGB.

const HEX = /^#[0-9a-f]{6}$/i
// FogExp2 : part de brouillard = 1 − exp(−(densité × distance)²) ; 95 % de brouillard à 1,7308 / densité.
const FACTEUR_VISIBILITE_95 = 1.7308

export const srgbVersLineaire = (c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4)
export const lineaireVersSrgb = (c) => (c <= 0.0031308 ? c * 12.92 : 1.055 * c ** (1 / 2.4) - 0.055)

/** '#RRGGBB' → [r, g, b] linéaires entre 0 et 1. */
export function hexVersLineaire(hex) {
  return [1, 3, 5].map((i) => srgbVersLineaire(parseInt(hex.slice(i, i + 2), 16) / 255))
}

/** [r, g, b] linéaires → '#RRGGBB' (majuscules, comme ambiance.json). */
export function lineaireVersHex(rgb) {
  const octet = (c) => Math.round(Math.min(1, Math.max(0, lineaireVersSrgb(c))) * 255)
  return '#' + rgb.map((c) => octet(c).toString(16).padStart(2, '0')).join('').toUpperCase()
}

const melangerCouleurs = (a, b, u) => lineaireVersHex(hexVersLineaire(a).map((v, i) => v + (hexVersLineaire(b)[i] - v) * u))

/** Complète une liste de bandes de brume avec les bandes de l'autre liste, à opacité nulle. */
function completer(liste, autre) {
  return autre.map((bande, i) => liste[i] ?? { ...bande, opacite: 0 })
}

/** Mélange deux valeurs de même forme : nombres, couleurs, listes, objets ; le reste bascule à mi-chemin. */
function melanger(a, b, u) {
  if (a === undefined) return structuredClone(b)
  if (b === undefined) return structuredClone(a)
  if (typeof a === 'number' && typeof b === 'number') return a + (b - a) * u
  if (typeof a === 'string' && typeof b === 'string' && HEX.test(a) && HEX.test(b)) return melangerCouleurs(a, b, u)
  if (Array.isArray(a) && Array.isArray(b)) {
    const n = Math.max(a.length, b.length)
    const [pa, pb] = [completer(a, n === a.length ? a : b), completer(b, n === b.length ? b : a)]
    return pa.map((v, i) => melanger(v, pb[i], u))
  }
  if (a && b && typeof a === 'object' && typeof b === 'object') {
    const cles = new Set([...Object.keys(a), ...Object.keys(b)])
    return Object.fromEntries([...cles].map((k) => [k, melanger(a[k], b[k], u)]))
  }
  return structuredClone(u < 0.5 ? a : b)
}

/**
 * État de l'ambiance pour t entre 0 et 2 (borné). Aux valeurs entières, rend exactement l'état de ambiance.json.
 * @param {object} ambiance contenu de design/ambiance.json
 * @param {number} t 0 = jour, 1 = heure bleue, 2 = nuit tombée
 */
export function etatAmbiance(ambiance, t) {
  const etats = [ambiance.jour, ambiance.candidates['heure-bleue'], ambiance.choisi.valeurs]
  const borne = Math.min(2, Math.max(0, t))
  if (Number.isInteger(borne)) return structuredClone(etats[borne])
  const i = Math.floor(borne)
  const etat = melanger(etats[i], etats[i + 1], borne - i)
  etat.brouillard.visibilite95 = Math.round((FACTEUR_VISIBILITE_95 / etat.brouillard.densite) * 10) / 10
  return etat
}
