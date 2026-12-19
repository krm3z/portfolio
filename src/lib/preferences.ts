// Préférences gardées d'une visite à l'autre (localStorage). Le stockage peut être interdit
// (navigation privée, réglages) : chaque accès est protégé et une erreur vaut « pas de valeur ».

/** Clés versionnées : un changement de format change la clé, sans lire d'anciennes valeurs. */
export const CLE_VISITE = 'portfolio:v1:derniere-visite'
export const CLE_SON = 'portfolio:v1:son'
export const CLE_BOUCLES = 'portfolio:v1:boucles'

const JOUR_MS = 24 * 3600 * 1000

function lire(stockage: Storage | null, cle: string): string | null {
  try {
    return stockage?.getItem(cle) ?? null
  } catch {
    return null
  }
}

function ecrire(stockage: Storage | null, cle: string, valeur: string): void {
  try {
    stockage?.setItem(cle, valeur)
  } catch {
    // stockage plein ou interdit : la préférence ne sera simplement pas retenue
  }
}

/** Vrai si la dernière visite date de moins de 24 h. */
export function estVisiteRecente(stockage: Storage | null, maintenant: number): boolean {
  const valeur = Number(lire(stockage, CLE_VISITE))
  return Number.isFinite(valeur) && valeur > 0 && maintenant - valeur < JOUR_MS && maintenant >= valeur
}

export function noterVisite(stockage: Storage | null, maintenant: number): void {
  ecrire(stockage, CLE_VISITE, String(maintenant))
}

export function lirePreference(stockage: Storage | null, cle: string): string | null {
  return lire(stockage, cle)
}

export function ecrirePreference(stockage: Storage | null, cle: string, valeur: string): void {
  ecrire(stockage, cle, valeur)
}

/** localStorage s'il est accessible, sinon null (l'accès lui-même peut lever une erreur). */
export function stockageLocal(): Storage | null {
  try {
    return typeof window === 'undefined' ? null : window.localStorage
  } catch {
    return null
  }
}
