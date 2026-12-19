// Qualité et variante des modèles (ajout 1 du prompt de la phase 04).
// Variante mobile si (écran tactile ET largeur ≤ 820 px) OU palier de qualité bas OU mémoire ≤ 4 Go.

export type Variante = 'ordinateur' | 'mobile'
export type Palier = 'haut' | 'moyen' | 'bas'
/** Valeurs de ?modeles= en développement (« desktop » pour la variante ordinateur, comme dans le prompt). */
export type Forcage = 'mobile' | 'desktop'

const LARGEUR_MOBILE = 820
const MEMOIRE_MOBILE_GO = 4

export interface Appareil {
  tactile: boolean
  largeur: number
  /** navigator.deviceMemory (Chrome seulement) ; null si inconnue */
  memoireGo: number | null
  palier: Palier
  forcage: Forcage | null
}

export function choisirVariante({ tactile, largeur, memoireGo, palier, forcage }: Appareil): Variante {
  if (forcage) return forcage === 'mobile' ? 'mobile' : 'ordinateur'
  if (tactile && largeur <= LARGEUR_MOBILE) return 'mobile'
  if (palier === 'bas') return 'mobile'
  if (memoireGo !== null && memoireGo <= MEMOIRE_MOBILE_GO) return 'mobile'
  return 'ordinateur'
}

/** ?modeles=mobile|desktop, lu en développement seulement (en production, le choix reste automatique). */
export function lireForcage(recherche: string, enDev: boolean): Forcage | null {
  if (!enDev) return null
  const valeur = new URLSearchParams(recherche).get('modeles')
  return valeur === 'mobile' || valeur === 'desktop' ? valeur : null
}

/** Densité de pixels maximale du canvas (prompt § 7) ; le palier moyen descend à 1,25, le bas à 1. */
export function dprMax(variante: Variante, palier: Palier): number {
  if (palier === 'bas') return 1
  if (palier === 'moyen') return 1.25
  return variante === 'mobile' ? 1.5 : 1.75
}

/** Dossier des scènes d'une variante (les avatars sont communs, dans /models/). */
export function dossierScenes(variante: Variante): string {
  return variante === 'mobile' ? '/models/mobile/' : '/models/'
}
