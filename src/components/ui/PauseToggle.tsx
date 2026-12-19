'use client'
// Bouton pause des boucles décoratives (défilement du loader, indice de scroll, point « En cours »),
// à côté du son (décision de la phase 01). En mouvement réduit, elles sont arrêtées dès le départ.
import { Pause, Play } from 'lucide-react'
import { useTranslations } from 'next-intl'

import { CLE_BOUCLES, ecrirePreference, stockageLocal } from '@/lib/preferences'
import { portfolioStore, usePortfolio } from '@/lib/store'

export function PauseToggle({ sombre = false }: { sombre?: boolean }) {
  const t = useTranslations('boucles')
  const enMarche = usePortfolio((e) => e.boucles)
  const basculer = () => {
    const suivant = !portfolioStore.getState().boucles
    portfolioStore.getState().definir({ boucles: suivant })
    ecrirePreference(stockageLocal(), CLE_BOUCLES, suivant ? '1' : '0')
  }
  const Icone = enMarche ? Pause : Play
  return (
    <button
      type="button"
      className={sombre ? 'bouton-icone bouton-icone--sombre' : 'bouton-icone'}
      aria-pressed={!enMarche}
      // libellé fixe : « en pause » est dit par aria-pressed
      aria-label={t('pause')}
      onClick={basculer}
    >
      <Icone width={16} height={16} strokeWidth={1.5} aria-hidden="true" />
    </button>
  )
}
