// Accueil : loader, puis les huit chapitres dans l'ordre de CLAUDE.md (section E). Tout le texte est rendu ici,
// côté serveur ; la 3D (canvas fixe, dans le layout) et le défilement s'y ajoutent côté client.
import type { Metadata } from 'next'
import { setRequestLocale } from 'next-intl/server'

import { Accueil } from '@/components/sections/Accueil'
import { APropos } from '@/components/sections/APropos'
import { Competences } from '@/components/sections/Competences'
import { Contact } from '@/components/sections/Contact'
import { Entree } from '@/components/sections/Entree'
import { Loader } from '@/components/sections/Loader'
import { Parcours } from '@/components/sections/Parcours'
import { Projets } from '@/components/sections/Projets'
import { Stack } from '@/components/sections/Stack'
import { ScrollChapitres } from '@/components/systeme/ScrollChapitres'
import { ScrollHint } from '@/components/ui/ScrollHint'
import { langueDe } from '@/i18n/routing'
import { alternatesPour } from '@/lib/adresses'
import { getContenu } from '@/lib/content'

export async function generateMetadata({ params }: PageProps<'/[locale]'>): Promise<Metadata> {
  return { alternates: alternatesPour(langueDe((await params).locale), '') }
}

export default async function PageAccueil({ params }: PageProps<'/[locale]'>) {
  const langue = langueDe((await params).locale)
  setRequestLocale(langue)
  const { identite, projets, parcours, competences, stack, ui } = getContenu(langue)
  const defiler = (ui.navigation as Record<string, string>).defiler ?? ''

  return (
    <>
      <Loader />
      <ScrollChapitres />
      <main id="contenu" tabIndex={-1} className="chapitres">
        <Entree />
        <Accueil identite={identite} />
        <APropos identite={identite} />
        <Competences competences={competences} projets={projets} />
        <Parcours parcours={parcours} />
        <Projets projets={projets} />
        <Stack stack={stack} projets={projets} />
        <Contact identite={identite} />
      </main>
      <ScrollHint texte={defiler} />
    </>
  )
}
