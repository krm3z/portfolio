// Making-of (phase 10). Squelette : titre et sous-titre.
import type { Metadata } from 'next'
import { getTranslations, setRequestLocale } from 'next-intl/server'

import { langueDe } from '@/i18n/routing'
import { alternatesPour } from '@/lib/adresses'


export async function generateMetadata({ params }: PageProps<'/[locale]/making-of'>): Promise<Metadata> {
  const langue = langueDe((await params).locale)
  const t = await getTranslations({ locale: langue, namespace: 'makingOf' })
  return { title: t('titre'), description: t('sousTitre'), alternates: alternatesPour(langue, '/making-of') }
}

export default async function PageMakingOf({ params }: PageProps<'/[locale]/making-of'>) {
  setRequestLocale(langueDe((await params).locale))
  const t = await getTranslations('makingOf')
  return (
    <main id="contenu" tabIndex={-1} className="page-simple">
      <h1 className="page-simple__titre">{t('titre')}</h1>
      <p className="page-simple__sous-titre">{t('sousTitre')}</p>
    </main>
  )
}
