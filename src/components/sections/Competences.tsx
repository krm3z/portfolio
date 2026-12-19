// Compétences (référence B4 adaptée, phase 07) : groupes, compétences et preuves. L'avatar tape à son bureau.
import { getTranslations } from 'next-intl/server'

import type { Competences as TypeCompetences, Projet } from '@schema'

import { Chapitre } from './Chapitre'
import { Preuves } from './Preuves'

export async function Competences({ competences, projets }: { competences: TypeCompetences; projets: Projet[] }) {
  const t = await getTranslations()
  const textes = { prouveDans: t('competences.prouveDans'), makingOf: t('competences.preuveMakingOf'), parcours: t('competences.preuveParcours') }
  return (
    <Chapitre id="competences" etiquette={t('chapitres.competences')}>
      <div className="bloc bloc--droite">
        <h2 className="titre-section">{t('competences.titre')}</h2>
        {competences.map((groupe) => (
          <div key={groupe.id} className="groupe">
            <h3 className="etiquette groupe__titre">{groupe.titre}</h3>
            <ul className="groupe__liste">
              {groupe.competences.map((c) => (
                <li key={c.id} className="groupe__ligne">
                  <span>{c.libelle}</span>
                  <Preuves preuves={c.preuves} projets={projets} textes={textes} />
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>
    </Chapitre>
  )
}
