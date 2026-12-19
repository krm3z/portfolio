'use client'
// Barre du haut (64 px), trois modes :
// - masquée pendant le loader ;
// - minimale pendant l'entrée (référence A5) : micro-texte à gauche, région, progression, « Passer l'intro » à droite ;
// - complète ensuite : monogramme, email au centre (copie au clic), chapitres, langue, pause, son.
// Le nom, le métier et la recherche restent lisibles dès l'entrée (règle d'or).
import { ArrowDown } from 'lucide-react'
import { useTranslations } from 'next-intl'
import { useEffect, useRef } from 'react'

import { usePathname } from '@/i18n/navigation'
import { CHAPITRES_NAVIGATION } from '@/lib/chapters'
import { copierTexte } from '@/lib/email'
import { portfolioStore, usePortfolio } from '@/lib/store'
import { surfaceDuMicroTexte } from '@/lib/surface'
import { annoncer } from '@/lib/toast'

import { LangToggle } from './LangToggle'
import { LienChapitre } from './LienChapitre'
import { MenuMobile } from './MenuMobile'
import { PauseToggle } from './PauseToggle'
import { SoundToggle } from './SoundToggle'

type Mode = 'masquee' | 'minimale' | 'complete'

function useMode(): Mode {
  const surAccueil = usePathname() === '/'
  const etape = usePortfolio((e) => e.etape)
  const entree = usePortfolio((e) => e.chapitre === 'entree')
  if (!surAccueil) return 'complete'
  if (etape !== 'site') return 'masquee'
  return entree ? 'minimale' : 'complete'
}


/** « ENTRÉE 37 % » : mis à jour directement dans le DOM pendant le défilement, sans rendu React. */
function ProgressionEntree() {
  const t = useTranslations('entree')
  const ref = useRef<HTMLSpanElement>(null)
  useEffect(() => {
    const ecrire = (p: number) => { if (ref.current) ref.current.textContent = t('progression', { n: Math.round(p * 100) }) }
    ecrire(portfolioStore.getState().progression)
    return portfolioStore.subscribe((e) => (e.chapitre === 'entree' ? e.progression : 1), ecrire)
  }, [t])
  return <span ref={ref} className="mono" aria-hidden="true">{t('progression', { n: 0 })}</span>
}

export function TopBar({ email }: { email: string }) {
  const t = useTranslations()
  const mode = useMode()
  const chapitre = usePortfolio((e) => e.chapitre)
  // début de l'entrée en 3D : brouillard clair derrière le micro-texte, qui passe en night (rendu à chaque bascule seulement)
  const surface = usePortfolio(surfaceDuMicroTexte)
  const adresse = useRef<HTMLSpanElement>(null)

  return (
    <header
      className="barre"
      data-mode={mode}
      data-surface={mode === 'minimale' && surface === 'clair' ? 'clair' : undefined}
      inert={mode === 'masquee'}
    >
      {mode === 'minimale' ? (
        <>
          <div className="barre__micro etiquette">
            <span>{t('entree.microTexte.ligne1')}</span>
            <span className="barre__micro-nom">{t('entree.microTexte.ligne2')}</span>
            <span>{t('entree.microTexte.ligne3')}</span>
          </div>
          <div className="barre__droite etiquette">
            <span>{t('entree.region')}</span>
            <ProgressionEntree />
            <LienChapitre id="accueil" className="barre__passer">
              {t('entree.passerIntro')} <ArrowDown width={14} height={14} strokeWidth={1.5} aria-hidden="true" />
            </LienChapitre>
            <PauseToggle />
            <SoundToggle />
            <LangToggle />
          </div>
        </>
      ) : (
        <>
          <LienChapitre id="accueil" className="barre__monogramme">
            <span aria-hidden="true">{t('navigation.monogramme')}</span>
            <span className="lecteur-seul">{t('navigation.accueil')}</span>
          </LienChapitre>
          <button
            type="button"
            className="barre__email mono"
            aria-label={`${t('contact.copierEmail')} : ${email}`}
            onClick={async () => annoncer((await copierTexte(email, adresse.current)) ? t('contact.emailCopie') : t('contact.copieImpossible'))}
          >
            <span ref={adresse}>{email}</span>
          </button>
          <nav className="barre__nav" aria-label={t('navigation.chapitres')}>
            <ul>
              {CHAPITRES_NAVIGATION.map((id) => {
                const actif = chapitre === id
                return (
                  <li key={id}>
                    <LienChapitre id={id} actuel={actif} className={actif ? 'barre__lien barre__lien--actif' : 'barre__lien'}>
                      {actif ? <span className="barre__point" aria-hidden="true" /> : null}
                      <span>{t(`navigation.${id}`)}</span>
                    </LienChapitre>
                  </li>
                )
              })}
            </ul>
          </nav>
          <div className="barre__outils">
            <LangToggle />
            <PauseToggle />
            <SoundToggle />
            <MenuMobile>
              {(fermer) => (
                <ul className="menu-mobile__liste">
                  {CHAPITRES_NAVIGATION.map((id) => (
                    <li key={id}>
                      <LienChapitre id={id} className="menu-mobile__lien" apres={fermer}>
                        {t(`navigation.${id}`)}
                      </LienChapitre>
                    </li>
                  ))}
                </ul>
              )}
            </MenuMobile>
          </div>
        </>
      )}
    </header>
  )
}
