'use client'
// Curseur personnalisé : point ambre de 10 px qui suit la souris avec un léger retard, anneau de 36 px sur ce qui
// est cliquable. Jamais au doigt (pointeur grossier) ; en mouvement réduit, il suit sans retard (prompt phase 04).
// Le curseur du système reste visible. Position écrite directement dans le style : aucun rendu React.
import { useEffect, useRef } from 'react'

import { portfolioStore } from '@/lib/store'

// Part de l'écart rattrapée par image à 60 i/s (motion.json → curseur), convertie en temps réel.
const LISSAGE_60 = 0.22
const CLIQUABLE = 'a, button, summary, label, select, [role="button"], [data-curseur]'

// Pas de temps du suivi : plafonné après un onglet en arrière-plan ; 16 ms (60 i/s) à la première image.
const DT_MAX_MS = 64
const DT_DEFAUT_MS = 16

export function Cursor() {
  const ref = useRef<HTMLDivElement>(null)
  useEffect(() => {
    const el = ref.current
    const precis = window.matchMedia('(hover: hover) and (pointer: fine)')
    if (!el || !precis.matches) return
    const racine = document.documentElement
    const cible = { x: -100, y: -100 }
    const position = { x: -100, y: -100 }
    let image = 0
    let avant = 0

    const pas = (t: number) => {
      const dt = avant ? Math.min(DT_MAX_MS, t - avant) : DT_DEFAUT_MS
      avant = t
      const reduit = portfolioStore.getState().mouvementReduit
      const k = reduit ? 1 : 1 - (1 - LISSAGE_60) ** (dt / (1000 / 60))
      position.x += (cible.x - position.x) * k
      position.y += (cible.y - position.y) * k
      el.style.transform = `translate3d(${position.x}px, ${position.y}px, 0)`
      if (Math.hypot(cible.x - position.x, cible.y - position.y) > 0.3) image = requestAnimationFrame(pas)
      else { image = 0; avant = 0 }
    }
    const surMouvement = (e: PointerEvent) => {
      const actif = e.pointerType === 'mouse'
      racine.classList.toggle('curseur-actif', actif)
      if (!actif) return
      cible.x = e.clientX
      cible.y = e.clientY
      if (!image) image = requestAnimationFrame(pas)
    }
    const surSurvol = (e: PointerEvent) => {
      const cliquable = e.target instanceof Element && e.target.closest(CLIQUABLE)
      el.classList.toggle('sur-lien', Boolean(cliquable))
    }
    const surSortie = () => racine.classList.remove('curseur-actif')

    window.addEventListener('pointermove', surMouvement, { passive: true })
    document.addEventListener('pointerover', surSurvol)
    racine.addEventListener('mouseleave', surSortie)
    return () => {
      window.removeEventListener('pointermove', surMouvement)
      document.removeEventListener('pointerover', surSurvol)
      racine.removeEventListener('mouseleave', surSortie)
      cancelAnimationFrame(image)
      racine.classList.remove('curseur-actif')
    }
  }, [])
  return <div ref={ref} className="curseur" aria-hidden="true" />
}
