'use client'
// Démarre le défilement par chapitres sur l'accueil (Lenis + ScrollTrigger, ou natif en mouvement réduit).
// Dans les builds de capture seulement (NEXT_PUBLIC_OUTILS_CAPTURE=1) : window.__portfolio pour les scripts.
import { useEffect } from 'react'

import type { Chapitre } from '@/lib/chapters'
import { allerALaProgression, allerAuChapitre, demarrerDefilement } from '@/lib/defilement'
import { portfolioStore } from '@/lib/store'

declare global {
  interface Window {
    __portfolio?: {
      goTo: (id: Chapitre, immediat?: boolean) => void
      progression: (id: Chapitre, p: number) => void
      etat: typeof portfolioStore.getState
    }
  }
}

export function ScrollChapitres() {
  useEffect(() => {
    const reduit = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    const arreter = demarrerDefilement(reduit)
    if (process.env.NEXT_PUBLIC_OUTILS_CAPTURE === '1') {
      window.__portfolio = {
        goTo: (id, immediat = true) => allerAuChapitre(id, immediat),
        progression: allerALaProgression,
        etat: portfolioStore.getState,
      }
    }
    return () => {
      arreter()
      delete window.__portfolio
    }
  }, [])
  return null
}
