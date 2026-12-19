'use client'
// Intérieur (interior.glb, lumière cuite dans Cycles) : bureau, cheminée, manteau sur le portemanteau, avatar.
import type { SceneInterieure } from '@/lib/three/scenes'

import { AvatarInterieur } from './Avatar'

export function Interior({ scene }: { scene: SceneInterieure }) {
  return (
    <>
      <primitive object={scene.racine} />
      <AvatarInterieur scene={scene} />
    </>
  )
}
