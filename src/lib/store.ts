// État partagé entre le DOM et la 3D (zustand, magasin « vanilla » : lisible hors de React).
// Règle : la 3D lit cet état par portfolioStore.getState() dans sa boucle d'image, ou s'y abonne ;
// elle ne déclenche jamais de rendu React à chaque image. Le DOM ne s'abonne qu'aux champs qui changent rarement.
import { useStore } from 'zustand'
import { subscribeWithSelector } from 'zustand/middleware'
import { createStore } from 'zustand/vanilla'

import type { Chapitre } from './chapters'
import type { Palier, Variante } from './quality'

/** Étape de la visite : le loader, puis le site (entrée et chapitres). */
export type Etape = 'loader' | 'sortie-loader' | 'site'

export interface EtatChargementStore {
  /** progression réelle de l'ensemble bloquant (0 à 1) */
  reelle: number
  /** valeur affichée dans la pilule (lissée, ne recule jamais) */
  affichee: number
  /** l'ensemble bloquant est là ET la durée minimale est passée : « Entrer » peut s'afficher */
  termine: boolean
  /** la scène est compilée sous le loader (false sans WebGL) */
  scenePrete: boolean
  /** chaque scène chargée et préparée sur le GPU (l'intérieur arrive après l'extérieur, en arrière-plan) */
  scenes: { exterieur: boolean; interieur: boolean }
  /** octets mesurés de l'ensemble bloquant (rapport de la phase) */
  octetsBloquants: number
  erreur: string | null
}

export interface EtatPortfolio {
  etape: Etape
  /** le visiteur a cliqué sur « Entrer » (ou est arrivé par un lien profond) */
  entered: boolean
  chapitre: Chapitre
  /** progression du chapitre courant, de 0 à 1 */
  progression: number
  /** progression de toute la page, de 0 à 1 */
  progressionGlobale: number
  chargement: EtatChargementStore
  son: boolean
  /** boucles décoratives en marche (bouton pause ; arrêtées dès le départ en mouvement réduit) */
  boucles: boolean
  langue: 'fr' | 'en'
  /** compétence choisie (phase 07) */
  competence: string | null
  qualite: Palier
  variante: Variante
  mouvementReduit: boolean
  /** null : pas encore testé */
  webgl: boolean | null
  tactile: boolean
}

export interface ActionsPortfolio {
  definir: (partiel: Partial<EtatPortfolio>) => void
  definirChargement: (partiel: Partial<EtatChargementStore>) => void
  /** chapitre et progression, écrits par le scroll ; ne notifie que si quelque chose change */
  definirChapitre: (chapitre: Chapitre, progression: number, globale: number) => void
}

export type MagasinPortfolio = EtatPortfolio & ActionsPortfolio

const ETAT_INITIAL: EtatPortfolio = {
  etape: 'loader',
  entered: false,
  chapitre: 'entree',
  progression: 0,
  progressionGlobale: 0,
  chargement: {
    reelle: 0,
    affichee: 0,
    termine: false,
    scenePrete: false,
    scenes: { exterieur: false, interieur: false },
    octetsBloquants: 0,
    erreur: null,
  },
  son: false,
  boucles: true,
  langue: 'fr',
  competence: null,
  qualite: 'haut',
  variante: 'ordinateur',
  mouvementReduit: false,
  webgl: null,
  tactile: false,
}

export function creerMagasin(initial: Partial<EtatPortfolio> = {}) {
  return createStore<MagasinPortfolio>()(
    subscribeWithSelector((set, get) => ({
      ...ETAT_INITIAL,
      ...initial,
      definir: (partiel) => set(partiel),
      definirChargement: (partiel) => set({ chargement: { ...get().chargement, ...partiel } }),
      definirChapitre: (chapitre, progression, globale) => {
        const e = get()
        if (e.chapitre === chapitre && e.progression === progression && e.progressionGlobale === globale) return
        set({ chapitre, progression, progressionGlobale: globale })
      },
    })),
  )
}

/** Le magasin unique du site (un seul onglet, un seul visiteur : pas besoin de fournisseur React). */
export const portfolioStore = creerMagasin()

/** Lecture depuis un composant : ne relance le rendu que si la valeur choisie change. */
export function usePortfolio<T>(selecteur: (e: MagasinPortfolio) => T): T {
  return useStore(portfolioStore, selecteur)
}
