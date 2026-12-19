// Layout de chaque langue : document, polices, interface globale et scène 3D persistante.
// La scène vit ici (et non dans la page) pour rester montée entre l'accueil et /projets ; elle ne démarre que
// sur l'accueil. Tout le texte est rendu côté serveur : sans JS ni WebGL, le site reste complet.
import '@/styles/globals.css'

import { GeistMono } from 'geist/font/mono'
import type { Metadata } from 'next'
import { notFound } from 'next/navigation'
import { hasLocale, NextIntlClientProvider } from 'next-intl'
import { getTranslations, setRequestLocale } from 'next-intl/server'

import { InterfaceGlobale } from '@/components/ui/InterfaceGlobale'
import { SceneHote } from '@/components/systeme/SceneHote'
import { Sondes } from '@/components/systeme/Sondes'
import { Grain } from '@/components/ui/Grain'
import { SkipLink } from '@/components/ui/SkipLink'
import { routing } from '@/i18n/routing'
import { CHAPITRES } from '@/lib/chapters'
import { getContenu } from '@/lib/content'
import { generalSans } from '@/styles/general-sans'

// Avant le premier affichage : JS présent, lien profond (#projets saute le loader), mouvement réduit.
// Script en ligne (autorisé par la CSP sans nonce, choix noté dans next.config.ts), posé dans <head> pour s'exécuter
// avant la lecture du <body>. Avec <Script strategy="beforeInteractive">, Next l'exécutait juste avant l'hydratation
// (vers 110 ms) : la page était d'abord mise en page « sans JS » (entrée de 100svh), puis l'entrée passait à 600vh
// et poussait l'accueil (CLS de 1 mesuré par Lighthouse, avant le premier affichage).
const SCRIPT_INITIAL = `(function(){var d=document.documentElement;d.classList.add('js');
var c=${JSON.stringify(CHAPITRES.filter((c) => c !== 'entree'))};var h=location.hash.slice(1);
if(c.indexOf(h)>=0)d.setAttribute('data-lien-profond',h);
try{if(matchMedia('(prefers-reduced-motion: reduce)').matches)d.setAttribute('data-mouvement','reduit')}catch(e){}})();`

export function generateStaticParams() {
  return routing.locales.map((locale) => ({ locale }))
}

export async function generateMetadata({ params }: LayoutProps<'/[locale]'>): Promise<Metadata> {
  const { locale } = await params
  if (!hasLocale(routing.locales, locale)) return {}
  const t = await getTranslations({ locale, namespace: 'meta' })
  // Les prévisualisations Vercel ne doivent pas être indexées (la version publique arrive en phase 11).
  const indexable = process.env.VERCEL_ENV === 'production'
  // Base des URL absolues (hreflang) : domaine de production du projet Vercel, ou localhost hors Vercel.
  // Domaine définitif en phase 11.
  const hote = process.env.VERCEL_PROJECT_PRODUCTION_URL
  return {
    metadataBase: new URL(hote ? `https://${hote}` : `http://localhost:${process.env.PORT ?? 3000}`),
    title: t('titreSite'),
    description: t('descriptionSite'),
    robots: indexable ? undefined : { index: false, follow: false },
  }
}

export default async function LayoutLangue({ children, params }: LayoutProps<'/[locale]'>) {
  const { locale } = await params
  if (!hasLocale(routing.locales, locale)) notFound()
  setRequestLocale(locale)
  const { identite } = getContenu(locale)
  const t = await getTranslations('navigation')

  return (
    <html lang={locale} className={`${generalSans.variable} ${GeistMono.variable}`} suppressHydrationWarning>
      <head>
        {/* Texte constant écrit ici (aucune donnée extérieure) : dangerouslySetInnerHTML sans risque d'injection */}
        <script id="etat-initial" dangerouslySetInnerHTML={{ __html: SCRIPT_INITIAL }} />
      </head>
      <body>
        {/* Sans JS : pas de loader (rien ne le ferait avancer), le contenu s'affiche directement */}
        <noscript>
          <style>{'.loader{display:none!important}'}</style>
        </noscript>
        <NextIntlClientProvider>
          <SkipLink texte={t('allerAuContenu')} />
          <Sondes />
          <SceneHote />
          <InterfaceGlobale email={identite.email} liens={identite.liens} nom={identite.nom} />
          {children}
          <Grain />
        </NextIntlClientProvider>
      </body>
    </html>
  )
}
