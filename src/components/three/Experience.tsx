'use client'
// Scène 3D persistante : un seul canvas fixe derrière le DOM (CLAUDE.md, section E), chargé par import dynamique.
// - rendu à la demande du ticker de GSAP (frameloop « never ») : Lenis, ScrollTrigger et la 3D avancent dans la même
//   image ; rien n'est rendu sous le loader, dans un onglet caché ou hors de l'accueil ;
// - antialias coupé sur le renderer (SMAA dans le post-traitement), tone mapping AgX, densité de pixels plafonnée
//   (1,75 sur ordinateur, 1,5 sur mobile) et baissée par PerformanceMonitor si les images par seconde chutent.
import { PerformanceMonitor } from '@react-three/drei'
import { Canvas, useThree } from '@react-three/fiber'
import { gsap } from 'gsap'
import { useEffect, useRef } from 'react'
import * as THREE from 'three'
import { RectAreaLightUniformsLib } from 'three/addons/lights/RectAreaLightUniformsLib.js'

import { dprMax, type Palier } from '@/lib/quality'
import { portfolioStore, usePortfolio } from '@/lib/store'
import { libererChargeurs } from '@/lib/three/chargeurs'
import { mesures } from '@/lib/three/mesures'

import { PanneauPerf } from './PanneauPerf'
import { Scene } from './Scene'

const PALIERS: readonly Palier[] = ['bas', 'moyen', 'haut']
const AVEC_PANNEAU =
  process.env.NODE_ENV === 'development' ||
  (process.env.NEXT_PUBLIC_OUTILS_CAPTURE === '1' &&
    typeof window !== 'undefined' &&
    new URLSearchParams(window.location.search).has('perf'))

/** Avance le canvas au rythme du ticker de GSAP, quand la scène est à l'écran. */
function Horloge({ actif }: { actif: boolean }) {
  const advance = useThree((s) => s.advance)
  const actifRef = useRef(actif)
  useEffect(() => {
    actifRef.current = actif
  }, [actif])
  useEffect(() => {
    let images = 0
    let depuis = performance.now()
    const tic = (temps: number) => {
      if (document.hidden || !actifRef.current || portfolioStore.getState().etape === 'loader') return
      advance(temps)
      images += 1
      const maintenant = performance.now()
      if (maintenant - depuis >= 1000) {
        mesures.ips = Math.round((images * 1000) / (maintenant - depuis))
        images = 0
        depuis = maintenant
      }
    }
    gsap.ticker.add(tic)
    return () => gsap.ticker.remove(tic)
  }, [advance])
  return null
}

function changerPalier(sens: 1 | -1): void {
  const { qualite, definir } = portfolioStore.getState()
  const i = Math.min(PALIERS.length - 1, Math.max(0, PALIERS.indexOf(qualite) + sens))
  const suivant = PALIERS[i]
  if (suivant && suivant !== qualite) definir({ qualite: suivant })
}

interface PropsExperience {
  actif: boolean
  /** objets en plus dans le canvas (visionneuse /dev/scene : contrôles de caméra libre) */
  children?: React.ReactNode
}

export default function Experience({ actif, children }: PropsExperience) {
  const variante = usePortfolio((e) => e.variante)
  const palier = usePortfolio((e) => e.qualite)

  useEffect(() => {
    // builds de capture : mesures du rendu lisibles par scripts/capture.ts
    if (process.env.NEXT_PUBLIC_OUTILS_CAPTURE === '1') Object.assign(window, { __mesures: mesures })
    return () => libererChargeurs()
  }, [])

  return (
    <>
      <Canvas
        frameloop="never"
        dpr={[1, dprMax(variante, palier)]}
        gl={{ antialias: false, stencil: false, powerPreference: 'high-performance', toneMapping: THREE.AgXToneMapping }}
        camera={{ fov: 40, near: 0.03, far: 1200 }}
        onCreated={({ gl }) => {
          RectAreaLightUniformsLib.init()
          gl.info.autoReset = false // on compte les appels de toute l'image (scène, lueur, post-traitement)
        }}
      >
        <Horloge actif={actif} />
        <PerformanceMonitor
          bounds={(frequence) => (variante === 'mobile' ? [30, 55] : frequence > 90 ? [50, 90] : [50, 60])}
          flipflops={3}
          onDecline={() => changerPalier(-1)}
          onIncline={() => changerPalier(1)}
          onFallback={() => portfolioStore.getState().definir({ qualite: 'bas' })}
        />
        <Scene />
        {children}
      </Canvas>
      {AVEC_PANNEAU && <PanneauPerf />}
    </>
  )
}
