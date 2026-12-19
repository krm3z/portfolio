'use client'
// Sondes de l'appareil, au premier affichage : WebGL 2, mouvement réduit, écran tactile, mémoire, variante des
// modèles. Elles remplissent le store, puis recopient l'état utile en attributs data-* sur <html> : le CSS
// réagit (barre, secours, flou de la scène) sans rendu React.
import { useEffect } from 'react'
import { shallow } from 'zustand/shallow'

import type { Chapitre } from '@/lib/chapters'
import { cameraDuChapitre } from '@/lib/chapters'
import { CLE_BOUCLES, lirePreference, stockageLocal } from '@/lib/preferences'
import { choisirVariante, lireForcage } from '@/lib/quality'
import { moteurAudio } from '@/lib/son'
import { portfolioStore } from '@/lib/store'

/** WebGL 2 disponible ? (three.js r187 ne fonctionne qu'en WebGL 2) */
function webgl2Disponible(): boolean {
  try {
    const canvas = document.createElement('canvas')
    const gl = canvas.getContext('webgl2', { failIfMajorPerformanceCaveat: false })
    gl?.getExtension('WEBGL_lose_context')?.loseContext()
    return Boolean(gl)
  } catch {
    return false
  }
}

function planDuChapitre(chapitre: Chapitre): 'avant' | 'arriere' {
  return cameraDuChapitre(chapitre, 0).plan
}

export function Sondes() {
  useEffect(() => {
    const racine = document.documentElement
    const reduit = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    const tactile = window.matchMedia('(pointer: coarse)').matches
    const memoire = (navigator as Navigator & { deviceMemory?: number }).deviceMemory ?? null
    const forcage = lireForcage(window.location.search, process.env.NODE_ENV !== 'production' || process.env.NEXT_PUBLIC_OUTILS_CAPTURE === '1')
    const variante = choisirVariante({ tactile, largeur: window.innerWidth, memoireGo: memoire, palier: 'haut', forcage })
    const boucles = reduit ? false : lirePreference(stockageLocal(), CLE_BOUCLES) !== '0'

    portfolioStore.getState().definir({
      mouvementReduit: reduit,
      tactile,
      variante,
      boucles,
      webgl: webgl2Disponible(),
      langue: racine.lang === 'en' ? 'en' : 'fr',
    })

    // État → attributs de <html> (lus par le CSS). Abonnement unique, appliqué tout de suite.
    const appliquer = () => {
      const e = portfolioStore.getState()
      racine.dataset.etape = e.etape
      racine.dataset.chapitre = e.chapitre
      racine.dataset.plan = planDuChapitre(e.chapitre)
      racine.dataset.boucles = e.boucles ? 'marche' : 'pause'
      racine.dataset.mouvement = e.mouvementReduit ? 'reduit' : 'normal'
      // 3D affichée seulement avec WebGL 2 et sans mouvement réduit ; sinon, images fixes par chapitre.
      racine.dataset['3d'] = e.webgl === null ? 'test' : e.webgl && !e.mouvementReduit ? 'oui' : 'non'
      racine.dataset.scene = e.chargement.scenePrete ? 'prete' : 'attente'
    }
    appliquer()
    // Les champs recopiés seulement : la progression du défilement change à chaque image, eux rarement.
    const desabonner = portfolioStore.subscribe(
      (e) => [e.etape, e.chapitre, e.boucles, e.mouvementReduit, e.webgl, e.chargement.scenePrete] as const,
      appliquer,
      { equalityFn: shallow },
    )
    // Mélange du son par chapitre (fondu de 1,5 s), sans effet tant que le son est coupé.
    const desabonnerSon = portfolioStore.subscribe((e) => e.chapitre, (c) => moteurAudio().chapitre(c))
    return () => {
      desabonner()
      desabonnerSon()
    }
  }, [])
  return null
}
