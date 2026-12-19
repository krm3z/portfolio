'use client'
// Interface commune à toutes les pages : barre du haut, rail social, curseur, toast.
import { useTranslations } from 'next-intl'

import { usePathname } from '@/i18n/navigation'
import { usePortfolio } from '@/lib/store'

import { Cursor } from './Cursor'
import { SocialRail } from './SocialRail'
import { Toast } from './Toast'
import { TopBar } from './TopBar'

interface Props {
  email: string
  nom: string
  liens: { github: string; linkedin: string }
}

export function InterfaceGlobale({ email, liens }: Props) {
  const t = useTranslations()
  const surAccueil = usePathname() === '/'
  // Rail social : à partir de l'accueil (pas pendant le loader ni l'entrée) ; masqué sur mobile par le CSS.
  const railVisible = usePortfolio((e) => !surAccueil || (e.etape === 'site' && e.chapitre !== 'entree'))
  return (
    <>
      <TopBar email={email} />
      <div className="rail-hote" data-visible={railVisible ? 'oui' : 'non'} inert={!railVisible}>
        <SocialRail
          liens={liens}
          email={email}
          textes={{ github: 'GitHub', linkedin: 'LinkedIn', email: t('contact.email'), nouvelOnglet: t('liensExternes.nouvelOnglet'), libelle: t('contact.reseaux') }}
        />
      </div>
      <Cursor />
      <Toast />
    </>
  )
}
