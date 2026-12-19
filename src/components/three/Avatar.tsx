'use client'
// Avatars animés. Intérieur : assis (sitIdle) face au visiteur, assis au clavier (typing, chaise tournée vers le
// bureau) ou debout près de la porte (wave, option A du contact) ; la pose suit le chapitre, en coupe franche comme la
// caméra. Extérieur : l'avatar en manteau respire (idle) au départ du chemin. Avec les boucles en pause, il se fige.
import { useFrame } from '@react-three/fiber'
import { useEffect, useRef } from 'react'
import * as THREE from 'three'

import { cameraDuChapitre, type Pose } from '@/lib/chapters'
import { portfolioStore } from '@/lib/store'
import type { AvatarCharge, SceneInterieure } from '@/lib/three/scenes'

import ancres from '../../../blender/anchors.json'
import decalages from '../../../blender/avatar-offsets.json'

const DT_MAX = 1 / 30 // au retour d'un onglet caché, l'animation reprend sans sauter
const CLIP_DE_LA_POSE: Record<Pose, string> = { assis: 'sitIdle', frappe: 'typing', debout: 'wave' }
const DECALAGES = decalages.assise.decalage_racine_depuis_ANCHOR_SEAT.threejs as Record<string, number[]>
const PIVOT_FRAPPE_DEG = ancres.ancres.ANCHOR_SEAT.proprietes.rotation_frappe_deg
const AXE_Y = new THREE.Vector3(0, 1, 0)

/** Mélangeur qui avance avec le canvas, sauf boucles en pause. */
function useMelangeur(avatar: AvatarCharge): React.RefObject<THREE.AnimationMixer | null> {
  const melangeur = useRef<THREE.AnimationMixer | null>(null)
  useEffect(() => {
    const m = new THREE.AnimationMixer(avatar.racine)
    melangeur.current = m
    return () => {
      m.stopAllAction()
      m.uncacheRoot(avatar.racine)
      melangeur.current = null
    }
  }, [avatar])
  useFrame((_, delta) => {
    melangeur.current?.update(portfolioStore.getState().boucles ? Math.min(delta, DT_MAX) : 0)
  })
  return melangeur
}

function jouer(m: THREE.AnimationMixer, avatar: AvatarCharge, nom: string): void {
  const clip = avatar.clips.find((c) => c.name === nom)
  if (!clip) throw new Error(`clip ${nom} absent`)
  m.stopAllAction()
  m.clipAction(clip).reset().play()
}

export function AvatarInterieur({ scene }: { scene: SceneInterieure }) {
  const melangeur = useMelangeur(scene.avatar)

  useEffect(() => {
    const poser = (pose: Pose) => {
      const m = melangeur.current
      if (!m) return
      const clip = CLIP_DE_LA_POSE[pose]
      const racine = scene.avatar.racine
      if (pose === 'debout') {
        scene.contact.add(racine) // racine au sol sur l'ancre : il regarde la caméra du contact
        racine.position.set(0, 0, 0)
      } else {
        scene.siege.add(racine)
        racine.position.fromArray(DECALAGES[clip] ?? [0, 0, 0])
      }
      // au clavier, la chaise pivote vers le bureau
      const angle = THREE.MathUtils.degToRad(pose === 'frappe' ? PIVOT_FRAPPE_DEG : 0)
      scene.pivot.quaternion.copy(scene.pivotDepart).multiply(new THREE.Quaternion().setFromAxisAngle(AXE_Y, angle))
      jouer(m, scene.avatar, clip)
    }
    const poseCourante = (e: ReturnType<typeof portfolioStore.getState>) => cameraDuChapitre(e.chapitre, e.progression).pose
    poser(poseCourante(portfolioStore.getState()))
    return portfolioStore.subscribe(poseCourante, poser)
  }, [scene, melangeur])

  return null
}

export function AvatarManteau({ avatar }: { avatar: AvatarCharge }) {
  const melangeur = useMelangeur(avatar)
  useEffect(() => {
    if (melangeur.current) jouer(melangeur.current, avatar, 'idle')
  }, [avatar, melangeur])
  return null
}
