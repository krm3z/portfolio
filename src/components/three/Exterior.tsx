'use client'
// Extérieur (exterior.glb, variante ordinateur ou mobile) : montagne, cabane, genèse en fil de fer, avatar en manteau.
// Matières et ancres préparées avant le montage (src/lib/three/scenes.ts) ; ici, la scène entre dans le graphe.
import type { SceneExterieure } from '@/lib/three/scenes'

import { AvatarManteau } from './Avatar'

export function Exterior({ scene }: { scene: SceneExterieure }) {
  return (
    <>
      <primitive object={scene.racine} />
      <AvatarManteau avatar={scene.avatar} />
    </>
  )
}
