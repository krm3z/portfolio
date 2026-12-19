// Clés des textes d'interface vérifiées par TypeScript : t('loader.entrer') existe, t('loader.entre') ne compile pas.
import type ui from '../../content/fr/ui.json'

import type { routing } from './routing'

declare module 'next-intl' {
  interface AppConfig {
    Locale: (typeof routing.locales)[number]
    Messages: typeof ui
  }
}
