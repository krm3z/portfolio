'use client'
// Visionneuse de l'avatar (portage R3F de dev/avatar-viewer.html, phase 02) : les trois modèles, un bouton par clip,
// le suivi de la souris (cou 40 %, tête 60 %, dev/lib/suivi-tete.mjs), mêmes lumières et même exposition.
import { OrbitControls } from '@react-three/drei'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { useEffect, useRef, useState } from 'react'
import * as THREE from 'three'
import { RectAreaLightUniformsLib } from 'three/addons/lights/RectAreaLightUniformsLib.js'

import { amortir, anglesVises, decalageLocal, repartir, rotationAvatar } from '@visionneuse/suivi-tete.mjs'
import { fichier } from '@/lib/chargement/ensembles'
import { chargerModele } from '@/lib/three/chargeurs'
import { preparerAvatar } from '@/lib/three/matieres'
import { LUMIERES_AVATAR as L } from '@/lib/three/visionneuse-avatar'

const MODELES = {
  avatar: { chemin: '/models/avatar.glb', titre: 'Intérieur' },
  'avatar-coat': { chemin: '/models/avatar-coat.glb', titre: 'Manteau porté' },
  coat: { chemin: '/models/coat.glb', titre: 'Manteau seul' },
} as const
type NomModele = keyof typeof MODELES

const EXPOSITION = 0.85 // ambiance retenue (design/ambiance.json)
const FONDU = 0.3 // s, passage d'un clip à l'autre

interface Charge {
  racine: THREE.Group
  melangeur: THREE.AnimationMixer
  actions: Record<string, THREE.AnimationAction>
  cou?: THREE.Object3D
  tete?: THREE.Object3D
}

/** Lumières de la visionneuse de la phase 02 (valeurs dans lib/three/visionneuse-avatar). */
function Lumieres() {
  const lisere = useRef<THREE.RectAreaLight>(null)
  useEffect(() => lisere.current?.lookAt(...L.lisere.vise), [])
  return (
    <>
      <hemisphereLight args={[L.hemisphere.ciel, L.hemisphere.sol, L.hemisphere.intensite]} />
      <directionalLight color={L.principale.couleur} intensity={L.principale.intensite} position={L.principale.position} />
      <directionalLight color={L.debouchage.couleur} intensity={L.debouchage.intensite} position={L.debouchage.position} />
      <rectAreaLight
        ref={lisere}
        args={[L.lisere.couleur, L.lisere.intensite, L.lisere.largeur, L.lisere.hauteur]}
        position={L.lisere.position}
      />
    </>
  )
}

/** Modèle chargé, clip en cours et suivi de la tête, appliqué après le mélange puis retiré après le rendu. */
function Modele({ charge, clip, suivi }: { charge: Charge; clip: string | null; suivi: boolean }) {
  const angles = useRef({ lacet: 0, tangage: 0 })
  const avantSuivi = useRef<Array<[THREE.Object3D, THREE.Quaternion]>>([])

  useEffect(() => {
    const action = clip ? charge.actions[clip] : undefined
    if (!action) return
    action.reset().fadeIn(FONDU).play()
    return () => { action.fadeOut(FONDU) }
  }, [charge, clip])

  useFrame(({ pointer }, delta) => {
    const dt = Math.min(delta, 1 / 30)
    charge.melangeur.update(dt)
    const vise = suivi ? anglesVises(pointer.x, pointer.y) : { lacet: 0, tangage: 0 }
    angles.current = { lacet: amortir(angles.current.lacet, vise.lacet, dt), tangage: amortir(angles.current.tangage, vise.tangage, dt) }
    const { cou, tete } = charge
    if (!cou?.parent || !tete?.parent) return
    const parts = repartir(angles.current)
    const avatarInverse = charge.racine.getWorldQuaternion(new THREE.Quaternion()).invert()
    for (const [os, part] of [[cou, parts.cou], [tete, parts.tete]] as const) {
      os.parent?.updateWorldMatrix(true, false)
      const parent = avatarInverse.clone().multiply(os.parent?.getWorldQuaternion(new THREE.Quaternion()) ?? new THREE.Quaternion())
      const d = decalageLocal(parent.toArray(), rotationAvatar(part))
      avantSuivi.current.push([os, os.quaternion.clone()])
      os.quaternion.premultiply(new THREE.Quaternion().fromArray(d))
      os.updateWorldMatrix(false, true)
    }
  })

  // Rendu, puis le cou et la tête reprennent la pose du clip (le suivi ne s'accumule pas d'une image à l'autre).
  useFrame(({ gl, scene, camera }) => {
    gl.render(scene, camera)
    for (const [os, q] of avantSuivi.current) os.quaternion.copy(q)
    avantSuivi.current = []
  }, 1)

  return <primitive object={charge.racine} />
}

/** Charge un modèle avec les chargeurs du site (meshopt, textures webp). */
function useModele(nom: NomModele): Charge | null {
  const gl = useThree((s) => s.gl)
  const [charge, setCharge] = useState<Charge | null>(null)
  useEffect(() => {
    let annule = false
    chargerModele(gl, fichier(MODELES[nom].chemin)).then((gltf) => {
      if (annule) return
      const racine = gltf.scene
      preparerAvatar(racine)
      const melangeur = new THREE.AnimationMixer(racine)
      const actions = Object.fromEntries(gltf.animations.map((c) => [c.name, melangeur.clipAction(c)]))
      setCharge({ racine, melangeur, actions, cou: racine.getObjectByName('Neck'), tete: racine.getObjectByName('Head') })
    }).catch((e: unknown) => console.error('visionneuse : modèle non chargé', e))
    return () => { annule = true }
  }, [gl, nom])
  return charge
}

function Contenu({ nom, clip, suivi, surClips }: { nom: NomModele; clip: string | null; suivi: boolean; surClips: (noms: string[]) => void }) {
  const charge = useModele(nom)
  useEffect(() => { if (charge) surClips(Object.keys(charge.actions)) }, [charge, surClips])
  return charge ? <Modele key={nom} charge={charge} clip={clip} suivi={suivi} /> : null
}

export function VisionneuseAvatar() {
  const [nom, setNom] = useState<NomModele>('avatar')
  const [clips, setClips] = useState<string[]>([])
  const [clip, setClip] = useState<string | null>('idle')
  const [suivi, setSuivi] = useState(false)

  return (
    <div className="dev-visionneuse">
      <div className="dev-visionneuse__toile">
        <Canvas
          dpr={[1, 2]}
          gl={{ antialias: true, toneMapping: THREE.AgXToneMapping, toneMappingExposure: EXPOSITION }}
          camera={{ fov: 30, near: 0.05, far: 50, position: [0, 1.1, 4] }}
          onCreated={({ scene }) => {
            RectAreaLightUniformsLib.init()
            scene.background = new THREE.Color(L.fond)
          }}
        >
          <Lumieres />
          <Contenu nom={nom} clip={clip} suivi={suivi} surClips={setClips} />
          <OrbitControls makeDefault target={[0, 0.95, 0]} enableDamping />
        </Canvas>
      </div>
      <aside className="dev-visionneuse__panneau" aria-label="Réglages de la visionneuse">
        <h1>Avatar</h1>
        <div className="dev-visionneuse__rangee">
          {(Object.keys(MODELES) as NomModele[]).map((m) => (
            <button key={m} type="button" aria-pressed={m === nom} onClick={() => { setNom(m); setClip('idle') }}>
              {MODELES[m].titre}
            </button>
          ))}
        </div>
        <div className="dev-visionneuse__rangee">
          {clips.length ? clips.map((c) => (
            <button key={c} type="button" aria-pressed={c === clip} onClick={() => setClip(c)}>{c}</button>
          )) : <span>Modèle statique</span>}
        </div>
        <label>
          <input type="checkbox" checked={suivi} onChange={(e) => setSuivi(e.target.checked)} /> Suivi de la souris
        </label>
      </aside>
    </div>
  )
}
