'use client'
// Caméra : coupe franche sur l'ancre du chapitre (phase 04 ; la phase 05 en fera un plan continu pendant l'entrée).
// Écran en portrait : variante _MOBILE de l'ancre. Le même abonnement règle la scène montrée (extérieur, genèse ou
// intérieur) et l'ambiance (la nuit tombe pendant l'entrée ; nuit tombée ensuite).
import { useFrame, useThree } from '@react-three/fiber'
import { useEffect } from 'react'
import type * as THREE from 'three'
import { shallow } from 'zustand/shallow'

import { ancreCamera } from '@/lib/anchors'
import { ambianceDeLEntree, cameraDuChapitre } from '@/lib/chapters'
import { portfolioStore } from '@/lib/store'
import { cadrer } from '@/lib/three/camera'
import { appliquerAmbiance } from '@/lib/three/eclairage'
import type { Monde } from '@/lib/three/monde'
import { montrerScene, type ScenesPretes } from '@/lib/three/scenes'

const NUIT_TOMBEE = 2

interface Props {
  monde: Monde
  pretes: ScenesPretes
}

export function CameraRig({ monde, pretes }: Props) {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera
  const gl = useThree((s) => s.gl)
  const largeur = useThree((s) => s.size.width)
  const hauteur = useThree((s) => s.size.height)

  useEffect(() => {
    const aspect = largeur / Math.max(1, hauteur)
    let dernierPlan = ''
    const appliquer = () => {
      const e = portfolioStore.getState()
      const plan = cameraDuChapitre(e.chapitre, e.progression)
      if (plan.ancre !== dernierPlan) {
        dernierPlan = plan.ancre
        cadrer(camera, ancreCamera(plan.ancre, aspect < 1), aspect)
        montrerScene(monde, plan.scene, plan.ancre === 'ANCHOR_CAM_GENESE', pretes)
      }
      const t = e.chapitre === 'entree' ? ambianceDeLEntree(e.progression) : NUIT_TOMBEE
      if (t !== monde.t) appliquerAmbiance(monde, t, gl, monde.bloom)
    }
    appliquer()
    return portfolioStore.subscribe((e) => [e.chapitre, e.progression] as const, appliquer, { equalityFn: shallow })
  }, [camera, gl, monde, pretes, largeur, hauteur])

  useFrame(() => {
    monde.ciel.position.copy(camera.position)
    // direction vers la lune rasante, dans le repère de la caméra (le shader de la neige du toit travaille dans ce repère)
    monde.uniformes.rasanteDirection.value.copy(monde.rasante.regard).negate().transformDirection(camera.matrixWorldInverse)
  })

  return null
}
