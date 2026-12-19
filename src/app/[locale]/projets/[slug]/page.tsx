// Page d'un projet (phase 09). Squelette : question, contexte, part de Kerem, résultats, outils, ce qu'il en retient.
// Générée en statique pour chaque projet qui a une page (pas « energie », annoncé « Prochainement »).
import type { Metadata } from 'next'
import { notFound } from 'next/navigation'
import { ArrowLeft, ArrowUpRight } from 'lucide-react'
import { getTranslations, setRequestLocale } from 'next-intl/server'

import { StatusTag } from '@/components/ui/StatusTag'
import { Link } from '@/i18n/navigation'
import { routing, langueDe } from '@/i18n/routing'
import { alternatesPour } from '@/lib/adresses'
import { getContenu } from '@/lib/content'

export const dynamicParams = false


export function generateStaticParams() {
  return routing.locales.flatMap((locale) =>
    getContenu(locale).projets.filter((p) => p.aUnePage).map((p) => ({ locale, slug: p.slug })),
  )
}

export async function generateMetadata({ params }: PageProps<'/[locale]/projets/[slug]'>): Promise<Metadata> {
  const { locale, slug } = await params
  const langue = langueDe(locale)
  const projet = getContenu(langue).projets.find((p) => p.slug === slug)
  return projet ? { title: projet.titre, description: projet.question, alternates: alternatesPour(langue, `/projets/${slug}`) } : {}
}

export default async function PageProjet({ params }: PageProps<'/[locale]/projets/[slug]'>) {
  const { locale, slug } = await params
  const langue = langueDe(locale)
  setRequestLocale(langue)
  const t = await getTranslations()
  const projet = getContenu(langue).projets.find((p) => p.slug === slug && p.aUnePage)
  if (!projet) notFound()
  const { recit } = projet
  const estSite = projet.lien.url !== null && !projet.lien.url.includes('github.com')
  return (
    <main id="contenu" tabIndex={-1} className="page-simple">
      <Link className="bouton bouton--secondaire" href="/projets">
        <span className="bouton__icone" aria-hidden="true"><ArrowLeft width={16} height={16} strokeWidth={1.5} /></span>
        <span>{t('pageProjet.tousLesProjets')}</span>
      </Link>
      <p className="carte__numero mono">{projet.numero}</p>
      <h1 className="page-simple__titre">{projet.titre}</h1>
      <StatusTag statut={projet.statut} libelle={t(`projets.statuts.${projet.statut}`)} />
      <h2 className="etiquette">{t('pageProjet.question')}</h2>
      <p>{projet.question}</p>
      {recit.contexte ? (<><h2 className="etiquette">{t('pageProjet.contexte')}</h2><p>{recit.contexte}</p></>) : null}
      <h2 className="etiquette">{t('pageProjet.maPart')}</h2>
      <p>{recit.maPart ?? projet.maPart}</p>
      {recit.demarche ? (<><h2 className="etiquette">{t('pageProjet.demarche')}</h2><p>{recit.demarche}</p></>) : null}
      {projet.resultats.length > 0 ? (
        <>
          <h2 className="etiquette">{t('pageProjet.resultats')}</h2>
          <ul>{projet.resultats.map((r) => <li key={r}>{r}</li>)}</ul>
        </>
      ) : null}
      <h2 className="etiquette">{t('pageProjet.outils')}</h2>
      <p className="mono">{projet.outils.join(' · ')}</p>
      {recit.retenu ? (
        <>
          <h2 className="etiquette">{recit.retenuProvisoire ? t('pageProjet.retenuProvisoire') : t('pageProjet.retenu')}</h2>
          <p>{recit.retenu}</p>
        </>
      ) : null}
      {projet.lien.url ? (
        <a className="bouton bouton--principal" href={projet.lien.url} target="_blank" rel="noopener noreferrer">
          <span>{estSite ? t('pageProjet.voirLeSite') : t('pageProjet.voirLeDepot')}</span>
          <span className="bouton__icone" aria-hidden="true"><ArrowUpRight width={16} height={16} strokeWidth={1.5} /></span>
          <span className="lecteur-seul"> {t('liensExternes.nouvelOnglet')}</span>
        </a>
      ) : null}
    </main>
  )
}
