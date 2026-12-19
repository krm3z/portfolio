// À propos (référence B3 adaptée, phase 06) : paragraphe et chiffres clés.
import { getTranslations } from 'next-intl/server'

import type { Identite } from '@schema'

import { Chapitre } from './Chapitre'

export async function APropos({ identite }: { identite: Identite }) {
  const t = await getTranslations()
  return (
    <Chapitre id="apropos" etiquette={t('chapitres.apropos')}>
      <div className="bloc bloc--droite">
        <h2 className="etiquette bloc__surtitre">{t('apropos.titre')}</h2>
        <p className="bloc__texte">{identite.apropos}</p>
        <dl className="chiffres">
          {identite.chiffresCles.map((c) => (
            <div key={c.libelle} className="chiffres__ligne">
              <dt className="chiffres__libelle">{c.libelle}</dt>
              <dd className="chiffres__valeur mono">{c.valeur}</dd>
            </div>
          ))}
        </dl>
      </div>
    </Chapitre>
  )
}
