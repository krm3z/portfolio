'use client'
// Menu des chapitres sous 1 024 px (la navigation complète tient dans la barre au-dessus) : bouton qui ouvre un
// panneau. Échap ou un lien le ferme ; le focus revient au bouton.
import { Menu, X } from 'lucide-react'
import { useTranslations } from 'next-intl'
import { useCallback, useEffect, useId, useRef, useState, type ReactNode } from 'react'

export function MenuMobile({ children }: { children: (fermer: () => void) => ReactNode }) {
  const t = useTranslations('navigation')
  const [ouvert, setOuvert] = useState(false)
  const bouton = useRef<HTMLButtonElement>(null)
  const panneau = useRef<HTMLDivElement>(null)
  const id = useId()

  useEffect(() => {
    if (!ouvert) return
    panneau.current?.querySelector<HTMLElement>('a, button')?.focus()
    const surTouche = (e: KeyboardEvent) => {
      if (e.key !== 'Escape') return
      setOuvert(false)
      bouton.current?.focus()
    }
    window.addEventListener('keydown', surTouche)
    return () => window.removeEventListener('keydown', surTouche)
  }, [ouvert])

  // Fermeture par un lien du panneau : le focus, qui était dans le panneau caché, revient au bouton.
  const etaitOuvert = useRef(false)
  useEffect(() => {
    if (ouvert) {
      etaitOuvert.current = true
      return
    }
    if (!etaitOuvert.current) return
    etaitOuvert.current = false
    const actif = document.activeElement
    if (!actif || actif === document.body || panneau.current?.contains(actif)) bouton.current?.focus({ preventScroll: true })
  }, [ouvert])
  const fermer = useCallback(() => setOuvert(false), [])

  const Icone = ouvert ? X : Menu
  return (
    <div className="menu-mobile">
      <button
        ref={bouton}
        type="button"
        className="bouton-icone"
        aria-expanded={ouvert}
        aria-controls={id}
        aria-label={ouvert ? t('fermerMenu') : t('ouvrirMenu')}
        onClick={() => setOuvert((o) => !o)}
      >
        <Icone width={18} height={18} strokeWidth={1.5} aria-hidden="true" />
      </button>
      <div ref={panneau} id={id} className="menu-mobile__panneau" hidden={!ouvert}>
        {children(fermer)}
      </div>
    </div>
  )
}
