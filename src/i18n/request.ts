// Textes d'interface de la requête : content/<langue>/ui.json, passés par la typographie française.
import { hasLocale } from 'next-intl'
import { getRequestConfig } from 'next-intl/server'

import { textesInterface } from '@/lib/content'

import { routing } from './routing'

export default getRequestConfig(async ({ requestLocale }) => {
  const demandee = await requestLocale
  const locale = hasLocale(routing.locales, demandee) ? demandee : routing.defaultLocale
  return { locale, messages: textesInterface(locale) }
})
