'use client'
// Panneau de perf (développement, ou ?perf=1 dans un build de capture) : images par seconde, appels de dessin,
// triangles, textures et leur mémoire, palier de qualité. Mis à jour une fois par seconde, sans rendu React.
import { useEffect, useRef } from 'react'
import { createPortal } from 'react-dom'

import { portfolioStore } from '@/lib/store'
import { mesures } from '@/lib/three/mesures'

export function PanneauPerf() {
  const sortie = useRef<HTMLPreElement>(null)
  useEffect(() => {
    const id = window.setInterval(() => {
      const e = portfolioStore.getState()
      const lignes = [
        `${mesures.ips} i/s · palier ${e.qualite} · ${e.variante}`,
        `appels ${mesures.appelsScene} scène · ${mesures.appels} en tout (< 150)`,
        `triangles ${mesures.triangles.toLocaleString('fr-FR')}`,
        `textures ${mesures.textures} · ${mesures.memoireTexturesMio} Mio (< 150)`,
        `géométries ${mesures.geometries}`,
      ]
      if (sortie.current) sortie.current.textContent = lignes.join('\n')
      ;(window as unknown as { __perf?: unknown }).__perf = { ...mesures, palier: e.qualite, variante: e.variante }
    }, 1000)
    return () => window.clearInterval(id)
  }, [])
  // Dans le body : le conteneur du canvas est sous le DOM (et flouté en arrière-plan).
  return createPortal(<pre ref={sortie} className="panneau-perf" aria-hidden="true" />, document.body)
}
