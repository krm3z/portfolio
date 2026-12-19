// Bouton et lien-bouton de la DA : principal (pilule ambre, texte night) ou secondaire (contour fin).
import type { AnchorHTMLAttributes, ButtonHTMLAttributes, ReactNode } from 'react'

type Variante = 'principal' | 'secondaire'

interface Commun {
  variante?: Variante
  children: ReactNode
  /** icône après le texte (flèche qui glisse de 4 px au survol) */
  icone?: ReactNode
}

export function Button({ variante = 'principal', children, icone, className = '', ...reste }: Commun & ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button type="button" className={`bouton bouton--${variante} ${className}`} {...reste}>
      <span>{children}</span>
      {icone ? <span className="bouton__icone" aria-hidden="true">{icone}</span> : null}
    </button>
  )
}

export function ButtonLink({ variante = 'principal', children, icone, className = '', ...reste }: Commun & AnchorHTMLAttributes<HTMLAnchorElement>) {
  return (
    <a className={`bouton bouton--${variante} ${className}`} {...reste}>
      <span>{children}</span>
      {icone ? <span className="bouton__icone" aria-hidden="true">{icone}</span> : null}
    </a>
  )
}
