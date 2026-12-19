'use client'
// Bouton « FR / EN » : même page dans l'autre langue, en gardant le chapitre en cours (#projets…).
// Les deux langues ont chacune leur document (<html lang>) : le changement recharge la page.
import { useLocale, useTranslations } from 'next-intl'

import { getPathname, usePathname } from '@/i18n/navigation'
import { portfolioStore } from '@/lib/store'

export function LangToggle({ sombre = false }: { sombre?: boolean }) {
  const t = useTranslations('navigation')
  const langue = useLocale()
  const chemin = usePathname()
  const autre = langue === 'fr' ? 'en' : 'fr'
  const adresse = getPathname({ href: chemin, locale: autre })
  const ancre = () => {
    const { chapitre, etape } = portfolioStore.getState()
    if (chemin !== '/') return window.location.hash
    return etape === 'site' && chapitre !== 'entree' ? `#${chapitre}` : ''
  }
  return (
    <a
      className={sombre ? 'bouton-texte bouton-texte--sombre' : 'bouton-texte'}
      href={adresse}
      hrefLang={autre}
      // le nom lu commence par le texte visible (WCAG 2.5.3) : « FR / EN · Voir le site en anglais »
      aria-label={`${t('changerLangue')} · ${t('changerLangueLabel')}`}
      onClick={(e) => {
        e.preventDefault()
        window.location.assign(adresse + ancre())
      }}
    >
      {t('changerLangue')}
    </a>
  )
}
