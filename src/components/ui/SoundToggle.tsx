'use client'
// Bouton son : égaliseur de 4 barres, aria-pressed. Le premier clic crée le contexte audio (geste du visiteur).
import { useTranslations } from 'next-intl'

import { ecrirePreference, CLE_SON, stockageLocal } from '@/lib/preferences'
import { moteurAudio } from '@/lib/son'
import { portfolioStore, usePortfolio } from '@/lib/store'

export function SoundToggle({ sombre = false }: { sombre?: boolean }) {
  const t = useTranslations('son')
  const actif = usePortfolio((e) => e.son)
  const basculer = () => {
    const moteur = moteurAudio()
    moteur.deverrouiller()
    const suivant = !portfolioStore.getState().son
    portfolioStore.getState().definir({ son: suivant })
    moteur.activer(suivant)
    ecrirePreference(stockageLocal(), CLE_SON, suivant ? '1' : '0')
  }
  return (
    <button
      type="button"
      className={sombre ? 'bouton-icone bouton-icone--sombre egaliseur' : 'bouton-icone egaliseur'}
      aria-pressed={actif}
      // libellé fixe : l'état (activé ou non) est dit par aria-pressed, pas par un second libellé
      aria-label={t('activer')}
      onClick={basculer}
    >
      {[0, 1, 2, 3].map((i) => <span key={i} className="egaliseur__barre" />)}
    </button>
  )
}
