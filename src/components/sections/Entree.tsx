// Entrée cinématique (phase 05). En phase 04 : la hauteur de scroll et la scène extérieure en trois plans fixes.
// Le nom, le métier et la recherche restent lisibles pendant l'entrée grâce à la barre minimale (règle d'or).
import { getTranslations } from 'next-intl/server'

import { Chapitre } from './Chapitre'

export async function Entree() {
  const t = await getTranslations('chapitres')
  return (
    <Chapitre id="entree" etiquette={t('entree')}>
      <h2 className="lecteur-seul">{t('entree')}</h2>
    </Chapitre>
  )
}
