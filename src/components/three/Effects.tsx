'use client'
// Post-traitement du canvas (détail dans src/lib/three/post.ts). Priorité 1 : Fiber ne rend plus lui-même, le
// composeur s'en charge à chaque image.
import { useFrame, useThree } from '@react-three/fiber'
import { useEffect, useRef } from 'react'

import type { Monde } from '@/lib/three/monde'
import { creerPostTraitement, type PostTraitement } from '@/lib/three/post'

export function Effects({ monde }: { monde: Monde }) {
  const gl = useThree((s) => s.gl)
  const scene = useThree((s) => s.scene)
  const camera = useThree((s) => s.camera)
  const largeur = useThree((s) => s.size.width)
  const hauteur = useThree((s) => s.size.height)
  const dpr = useThree((s) => s.viewport.dpr)
  const post = useRef<PostTraitement | null>(null)

  // Recréé si la densité de pixels change (palier de qualité) : la lueur garde celle de sa création.
  useEffect(() => {
    const p = creerPostTraitement(gl, scene, camera, monde)
    post.current = p
    return () => {
      post.current = null
      p.liberer()
    }
  }, [gl, scene, camera, monde, dpr])

  // Redimensionnement : mêmes passes, nouvelles cibles de rendu (déclaré après la création : il s'exécute après elle).
  useEffect(() => {
    post.current?.setSize(largeur, hauteur, dpr)
  }, [largeur, hauteur, dpr, gl, scene, camera, monde])

  useFrame(() => post.current?.rendre(), 1)
  return null
}
