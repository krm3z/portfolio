// Parcours (référence B5 adaptée, phase 08) : du plus ancien au plus récent ; l'objectif en ambre.
import { getTranslations } from 'next-intl/server'

import type { Parcours as TypeParcours } from '@schema'

import { Chapitre } from './Chapitre'

export async function Parcours({ parcours }: { parcours: TypeParcours }) {
  const t = await getTranslations()
  return (
    <Chapitre id="parcours" etiquette={t('chapitres.parcours')}>
      <div className="bloc">
        <h2 className="titre-section">{t('parcours.titre')}</h2>
        <ol className="frise">
          {parcours.map((e) => (
            <li key={e.id} id={`parcours-${e.id}`} className={e.ambre ? 'frise__etape frise__etape--ambre' : 'frise__etape'}>
              <span className="etiquette frise__type">{t(`parcours.types.${e.type}`)}</span>
              <span className="frise__periode mono">{e.periode}</span>
              <span className="frise__titre">{e.titre}{e.organisation ? `, ${e.organisation}` : ''}</span>
              {e.detail ? <span className="frise__detail">{e.detail}</span> : null}
            </li>
          ))}
        </ol>
      </div>
    </Chapitre>
  )
}
