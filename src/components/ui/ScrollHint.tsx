'use client'
// Indice de scroll : « DÉFILER » en Geist Mono 11 px et un trait de 40 px parcouru par un segment ambre.
// Visible pendant l'entrée (en bas à gauche, comme la référence A5). Le segment est une boucle : arrêté par le
// bouton pause et dès le départ en mouvement réduit (règle des boucles, phase 01).
// Sur la 3D : texte night sur le brouillard clair du début, puis snow avec un voile bas à l'heure bleue (lib/surface).
import { useEffect, useRef } from 'react'

import { portfolioStore, usePortfolio } from '@/lib/store'
import { surfaceDuMicroTexte, voileDuMicroTexte } from '@/lib/surface'

export function ScrollHint({ texte }: { texte: string }) {
  const surface = usePortfolio(surfaceDuMicroTexte)
  const voile = useRef<HTMLDivElement>(null)

  // L'opacité du voile suit le défilement : écrite dans le DOM, sans rendu React.
  useEffect(() => {
    const ecrire = (v: number) => { if (voile.current) voile.current.style.opacity = String(v) }
    ecrire(voileDuMicroTexte(portfolioStore.getState()))
    return portfolioStore.subscribe(voileDuMicroTexte, ecrire)
  }, [])

  return (
    <>
      <div ref={voile} className="voile-entree" aria-hidden="true" />
      <div className="indice-scroll" data-surface={surface === 'clair' ? 'clair' : undefined} aria-hidden="true">
        <span className="indice-scroll__texte">{texte}</span>
        <span className="indice-scroll__trait">
          <span className="indice-scroll__segment" />
        </span>
      </div>
    </>
  )
}
