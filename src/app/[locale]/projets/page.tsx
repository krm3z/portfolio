// Tous les projets (référence B9 adaptée, filtres en phase 09). Squelette : la liste complète, rendue côté serveur.
import type { Metadata } from 'next'
import { ArrowLeft } from 'lucide-react'
import { getTranslations, setRequestLocale } from 'next-intl/server'

import { StatusTag } from '@/components/ui/StatusTag'
import { Link } from '@/i18n/navigation'
import { langueDe } from '@/i18n/routing'
import { alternatesPour } from '@/lib/adresses'
import { getContenu } from '@/lib/content'


export async function generateMetadata({ params }: PageProps<'/[locale]/projets'>): Promise<Metadata> {
  const langue = langueDe((await params).locale)
  const t = await getTranslations({ locale: langue, namespace: 'pageProjets' })
  return { title: t('titre'), description: t('sousTitre'), alternates: alternatesPour(langue, '/projets') }
}

export default async function PageProjets({ params }: PageProps<'/[locale]/projets'>) {
  const langue = langueDe((await params).locale)
  setRequestLocale(langue)
  const t = await getTranslations()
  const { projets } = getContenu(langue)
  return (
    <main id="contenu" tabIndex={-1} className="page-simple">
      <Link className="bouton bouton--secondaire" href="/">
        <span className="bouton__icone" aria-hidden="true"><ArrowLeft width={16} height={16} strokeWidth={1.5} /></span>
        <span>{t('pageProjets.retourAccueil')}</span>
      </Link>
      <h1 className="page-simple__titre">{t('pageProjets.titre')}</h1>
      <p className="page-simple__sous-titre">{t('pageProjets.sousTitre')}</p>
      <ol className="cartes cartes--grille">
        {projets.map((p) => (
          <li key={p.slug} className="carte">
            <span className="carte__numero mono">{p.numero}</span>
            <h2 className="carte__titre">{p.aUnePage ? <Link href={`/projets/${p.slug}`}>{p.titre}</Link> : p.titre}</h2>
            <p className="etiquette carte__categorie">{p.categories.map((c) => t(`projets.categories.${c}`)).join(' · ')}</p>
            <StatusTag statut={p.statut} libelle={t(`projets.statuts.${p.statut}`)} />
            <p className="carte__question">{p.description}</p>
            {p.outils.length > 0 ? <p className="carte__outils mono">{p.outils.join(' · ')}</p> : null}
          </li>
        ))}
      </ol>
    </main>
  )
}
