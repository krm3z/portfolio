// Stack (référence B7 adaptée, phase 10) : outils par niveau, avec des niveaux honnêtes.
import { getTranslations } from 'next-intl/server'

import type { Projet, Stack as TypeStack } from '@schema'

import { LevelMeter } from '../ui/LevelMeter'
import { Chapitre } from './Chapitre'
import { Preuves } from './Preuves'

export async function Stack({ stack, projets }: { stack: TypeStack; projets: Projet[] }) {
  const t = await getTranslations()
  const textes = { prouveDans: t('stack.utiliseDans'), makingOf: t('competences.preuveMakingOf'), parcours: t('competences.preuveParcours') }
  return (
    <Chapitre id="stack" etiquette={t('chapitres.stack')}>
      <div className="bloc">
        <h2 className="titre-section">{t('stack.titre')}</h2>
        {stack.niveaux.map((n) => (
          <div key={n.id} className="groupe">
            <h3 className="etiquette groupe__titre">{n.libelle}</h3>
            <ul className="tuiles">
              {stack.outils.filter((o) => o.niveau === n.id).map((o) => (
                <li key={o.id} className="tuile">
                  <span className="tuile__nom">{o.nom}</span>
                  {o.detail ? <span className="tuile__detail">{o.detail}</span> : null}
                  <LevelMeter segments={n.segments} libelle={t('stack.niveauLabel', { niveau: n.libelle })} />
                  <Preuves preuves={o.preuves} projets={projets} textes={textes} />
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>
    </Chapitre>
  )
}
