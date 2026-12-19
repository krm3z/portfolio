// Enveloppe commune des chapitres : <section> repérée par son identifiant (DOM, store, caméra, captures),
// hauteur de scroll rendue côté serveur, image fixe de secours (sans WebGL ou en mouvement réduit).
import type { CSSProperties, ReactNode } from 'react'

import type { Chapitre as IdChapitre } from '@/lib/chapters'
import { hauteurDuChapitre } from '@/lib/chapters'

// Image de secours de chaque chapitre (rendus Cycles de la phase 04) ; parcours, projets et stack partagent la
// vue de l'accueil floutée et assombrie, comme la scène en arrière-plan.
const IMAGE_SECOURS: Record<IdChapitre, string> = {
  entree: 'entree-still',
  accueil: 'accueil',
  apropos: 'apropos',
  competences: 'competences',
  parcours: 'projets',
  projets: 'projets',
  stack: 'projets',
  contact: 'contact',
}

interface Props {
  id: IdChapitre
  /** titre lu par les lecteurs d'écran et la navigation, même quand le titre visible est décoratif */
  etiquette: string
  children: ReactNode
  className?: string
}

export function Chapitre({ id, etiquette, children, className = '' }: Props) {
  const ordi = hauteurDuChapitre(id, false)
  const mobile = hauteurDuChapitre(id, true)
  const style = (ordi ? { '--hauteur-ordi': ordi, '--hauteur-mobile': mobile } : undefined) as CSSProperties | undefined
  const image = IMAGE_SECOURS[id]
  return (
    <section id={id} data-chapitre={id} aria-label={etiquette} className={`chapitre chapitre--${id} ${className}`} style={style}>
      <picture className="chapitre__secours">
        <source media="(orientation: portrait)" srcSet={`/images/${image}-mobile.webp`} width={1080} height={1920} />
        <img src={`/images/${image}.webp`} alt="" width={1920} height={1080} loading="lazy" decoding="async" />
      </picture>
      <div className="chapitre__contenu">{children}</div>
    </section>
  )
}
