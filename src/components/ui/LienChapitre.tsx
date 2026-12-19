'use client'
// Lien vers un chapitre : défilement doux sur l'accueil (même courbe et même durée que la navigation), lien profond
// (/#projets) depuis les autres pages. Utilisé par la barre du haut, le menu mobile et les preuves du parcours.
import { Link, usePathname } from '@/i18n/navigation'
import type { Chapitre } from '@/lib/chapters'
import { allerAuChapitre } from '@/lib/defilement'

interface Props {
  id: Chapitre
  children: React.ReactNode
  className?: string
  /** chapitre affiché en ce moment : aria-current sur le lien lui-même */
  actuel?: boolean
  /** appelé après le clic (fermer le menu mobile) */
  apres?: () => void
}

export function LienChapitre({ id, children, className, actuel = false, apres }: Props) {
  const surAccueil = usePathname() === '/'
  const courant = actuel ? 'location' : undefined
  if (!surAccueil) {
    return <Link className={className} href={{ pathname: '/', hash: id }} aria-current={courant} onClick={apres}>{children}</Link>
  }
  return (
    <a
      className={className}
      href={`#${id}`}
      aria-current={courant}
      onClick={(e) => {
        e.preventDefault()
        allerAuChapitre(id)
        history.replaceState(null, '', `#${id}`)
        apres?.()
      }}
    >
      {children}
    </a>
  )
}
