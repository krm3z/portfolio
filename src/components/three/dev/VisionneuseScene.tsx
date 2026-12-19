'use client'
// Visionneuse des scènes (portage R3F de dev/scene-viewer.html) : la vraie scène du site (Experience), pilotée à la
// main. Un bouton par chapitre, la progression de l'entrée, une caméra libre (OrbitControls), les mesures du rendu.
// ?modeles=mobile charge la variante mobile, comme la visionneuse de la phase 03.
import { OrbitControls } from '@react-three/drei'
import { useThree } from '@react-three/fiber'
import { useEffect, useState } from 'react'
import * as THREE from 'three'

import Experience from '@/components/three/Experience'
import { CHAPITRES, type Chapitre } from '@/lib/chapters'
import { portfolioStore, usePortfolio } from '@/lib/store'

/** Contrôles libres, visés 5 m devant la caméra du plan en cours (le plan d'ancre reprend la main au changement). */
function CameraLibre() {
  const camera = useThree((s) => s.camera)
  const [cible] = useState(() => camera.getWorldDirection(new THREE.Vector3()).multiplyScalar(5).add(camera.position))
  return <OrbitControls makeDefault target={cible} enableDamping />
}

export function VisionneuseScene() {
  const chapitre = usePortfolio((e) => e.chapitre)
  const progression = usePortfolio((e) => e.progression)
  const pret = usePortfolio((e) => e.chargement.scenes)
  const [libre, setLibre] = useState(false)

  // Store réglé à la main : pas de loader ni de scroll ici.
  useEffect(() => {
    const mobile = new URLSearchParams(location.search).get('modeles') === 'mobile'
    portfolioStore.getState().definir({ webgl: true, mouvementReduit: false, etape: 'site', variante: mobile ? 'mobile' : 'ordinateur' })
    portfolioStore.getState().definirChapitre('entree', 0, 0)
  }, [])

  const choisir = (c: Chapitre, p = 0) => portfolioStore.getState().definirChapitre(c, p, 0)

  return (
    <div className="dev-visionneuse">
      <div className="dev-visionneuse__toile">
        <Experience actif>{libre && <CameraLibre key={`${chapitre}-${Math.floor(progression * 3)}`} />}</Experience>
      </div>
      <aside className="dev-visionneuse__panneau" aria-label="Réglages de la visionneuse">
        <h1>Scène</h1>
        <p>
          Extérieur {pret.exterieur ? 'prêt' : 'en cours'} · intérieur {pret.interieur ? 'prêt' : 'en cours'}
        </p>
        <div className="dev-visionneuse__rangee">
          {CHAPITRES.map((c) => (
            <button key={c} type="button" aria-pressed={c === chapitre} onClick={() => choisir(c)}>
              {c}
            </button>
          ))}
        </div>
        <label>
          Progression de l’entrée : {Math.round(progression * 100)} %
          <input
            type="range"
            min={0}
            max={100}
            value={Math.round(progression * 100)}
            disabled={chapitre !== 'entree'}
            onChange={(e) => choisir('entree', Number(e.target.value) / 100)}
          />
        </label>
        <label>
          <input type="checkbox" checked={libre} onChange={(e) => setLibre(e.target.checked)} /> Caméra libre
        </label>
        <p>Mesures du rendu : panneau en bas à droite (mode développement).</p>
      </aside>
    </div>
  )
}
