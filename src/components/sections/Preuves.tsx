// Liens d'une compétence ou d'un outil vers ce qui le prouve : un projet, le making-of ou une ligne du parcours.
import type { Preuve, Projet } from '@schema'

import { LienChapitre } from '@/components/ui/LienChapitre'
import { Link } from '@/i18n/navigation'

interface Props {
  preuves: Preuve[]
  projets: Projet[]
  textes: { prouveDans: string; makingOf: string; parcours: string }
}

export function Preuves({ preuves, projets, textes }: Props) {
  if (preuves.length === 0) return null
  return (
    <p className="preuves">
      <span className="preuves__libelle">{textes.prouveDans}</span>{' '}
      {preuves.map((p, i) => {
        const separateur = i > 0 ? ' · ' : ''
        if (p.type === 'projet') {
          const projet = projets.find((x) => x.slug === p.slug)
          if (!projet) return null
          return (
            <span key={p.slug}>
              {separateur}
              {projet.aUnePage ? <Link href={`/projets/${projet.slug}`}>{projet.titre}</Link> : projet.titre}
            </span>
          )
        }
        if (p.type === 'page') return <span key={p.href}>{separateur}<Link href={p.href}>{textes.makingOf}</Link></span>
        return <span key={p.id}>{separateur}<LienChapitre id="parcours">{textes.parcours}</LienChapitre></span>
      })}
    </p>
  )
}
