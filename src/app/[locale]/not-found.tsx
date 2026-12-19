// Page 404 traduite.
import { getTranslations } from 'next-intl/server'

import { Link } from '@/i18n/navigation'

export default async function Introuvable() {
  const t = await getTranslations('erreur404')
  return (
    <main id="contenu" tabIndex={-1} className="page-simple">
      <h1 className="page-simple__titre">{t('titre')}</h1>
      <p>{t('texte')}</p>
      <Link className="bouton bouton--secondaire" href="/">{t('retour')}</Link>
    </main>
  )
}
