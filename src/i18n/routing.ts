// Langues du site : français par défaut (adresses sans préfixe), anglais sous /en.
// Pas de détection automatique de la langue du navigateur (choix validé par Kerem) : le visiteur choisit.
import { hasLocale } from 'next-intl'
import { defineRouting } from 'next-intl/routing'

export const routing = defineRouting({
  locales: ['fr', 'en'],
  defaultLocale: 'fr',
  localePrefix: 'as-needed',
  localeDetection: false,
})

export type Langue = (typeof routing.locales)[number]

/** Langue d'une adresse ; une valeur inconnue retombe sur le français (le layout renvoie déjà 404 dans ce cas). */
export function langueDe(locale: string): Langue {
  return hasLocale(routing.locales, locale) ? locale : routing.defaultLocale
}
