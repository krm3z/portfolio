// Adresses de chaque page dans les deux langues : français sans préfixe, anglais sous /en (src/i18n/routing.ts).
// Sert aux balises hreflang et à l'adresse canonique de chaque page. Posées dans le layout, elles faisaient
// désigner l'accueil par toutes les pages, /projets compris.
import type { Metadata } from 'next'

import type { Langue } from '@/i18n/routing'

/** `chemin` : l'adresse française sans la racine ('' pour l'accueil, '/projets', '/projets/<slug>'...). */
export function alternatesPour(langue: Langue, chemin: string): NonNullable<Metadata['alternates']> {
  const fr = chemin === '' ? '/' : chemin
  const en = `/en${chemin}`
  return { canonical: langue === 'fr' ? fr : en, languages: { fr, en, 'x-default': fr } }
}
