// Projets en vedette (référence B6 adaptée, phase 09) : rangée horizontale épinglée en zigzag.
import { ArrowRight } from 'lucide-react'
import { getTranslations } from 'next-intl/server'

import type { Projet } from '@schema'

import { Link } from '@/i18n/navigation'

import { StatusTag } from '../ui/StatusTag'
import { Chapitre } from './Chapitre'

export async function Projets({ projets }: { projets: Projet[] }) {
  const t = await getTranslations()
  const vedettes = projets.filter((p) => p.vedette)
  return (
    <Chapitre id="projets" etiquette={t('chapitres.projets')}>
      <div className="bloc">
        <h2 className="titre-section">{t('projets.titre')}</h2>
        <ol className="cartes">
          {vedettes.map((p) => (
            <li key={p.slug} className="carte">
              <span className="carte__numero mono">{p.numero}</span>
              <h3 className="carte__titre">
                <Link href={`/projets/${p.slug}`}>{p.titre}</Link>
              </h3>
              <p className="etiquette carte__categorie">{p.categories.map((c) => t(`projets.categories.${c}`)).join(' · ')}</p>
              <StatusTag statut={p.statut} libelle={t(`projets.statuts.${p.statut}`)} />
              <p className="carte__question">{p.question}</p>
              <p className="etiquette carte__outils-titre">{t('projets.outilsEtFonctions')}</p>
              <p className="carte__outils mono">{p.outils.join(' · ')}</p>
            </li>
          ))}
        </ol>
        <div className="voir-plus">
          <p className="voir-plus__titre">{t('projets.envieDeVoirPlus')}</p>
          <p>{t('projets.phraseVoirPlus')}</p>
          <Link className="bouton bouton--principal" href="/projets">
            <span>{t('projets.voirTous')}</span>
            <span className="bouton__icone" aria-hidden="true"><ArrowRight width={16} height={16} strokeWidth={1.5} /></span>
          </Link>
        </div>
      </div>
    </Chapitre>
  )
}
