'use client'
// Chargement des scènes, l'une après l'autre : celle du premier plan d'abord (l'extérieur, ou l'intérieur après un
// lien profond comme /#projets), puis l'autre en arrière-plan. Chaque scène est préparée (matières, ancres), montée,
// puis le GPU est préparé (shaders, textures) avant qu'on la montre. La première prête débloque « Entrer ».
import { useThree } from '@react-three/fiber'
import { useEffect, useState } from 'react'

import { signalerEchec3d } from '@/lib/echec-3d'
import { portfolioStore } from '@/lib/store'
import { installerLumieres, retirerLumieres } from '@/lib/three/eclairage'
import { memoireTextures, mesures } from '@/lib/three/mesures'
import { creerMonde, type Monde } from '@/lib/three/monde'
import {
  chargerExterieur,
  chargerInterieur,
  liberer,
  type NomScene,
  preparerExterieur,
  preparerGpu,
  preparerInterieur,
  type SceneExterieure,
  type SceneInterieure,
  type ScenesPretes,
} from '@/lib/three/scenes'

import { CameraRig } from './CameraRig'
import { Effects } from './Effects'
import { Exterior } from './Exterior'
import { Interior } from './Interior'

function usePreparationGpu(
  quoi: NomScene,
  montee: boolean,
  monde: Monde,
  setPretes: React.Dispatch<React.SetStateAction<ScenesPretes>>,
): void {
  const gl = useThree((s) => s.gl)
  const scene = useThree((s) => s.scene)
  const camera = useThree((s) => s.camera)
  useEffect(() => {
    if (!montee) return
    let annule = false
    preparerGpu(gl, scene, camera, monde, quoi)
      .then(() => {
        if (annule) return
        setPretes((p) => ({ ...p, [quoi]: true }))
        mesures.memoireTexturesMio = memoireTextures(scene)
        mesures.textures = gl.info.memory.textures
        mesures.geometries = gl.info.memory.geometries
        const { chargement, definirChargement } = portfolioStore.getState()
        definirChargement({ scenePrete: true, scenes: { ...chargement.scenes, [quoi]: true } })
      })
      .catch((erreur: unknown) => {
        if (!annule) signalerEchec3d(erreur)
      })
    return () => {
      annule = true
    }
  }, [quoi, montee, monde, setPretes, gl, scene, camera])
}

export function Scene() {
  const gl = useThree((s) => s.gl)
  const scene = useThree((s) => s.scene)
  const [monde] = useState(creerMonde)
  const [exterieur, setExterieur] = useState<SceneExterieure | null>(null)
  const [interieur, setInterieur] = useState<SceneInterieure | null>(null)
  const [pretes, setPretes] = useState<ScenesPretes>({ exterieur: false, interieur: false })

  // Lumières, ciel et brouillard, une fois.
  useEffect(() => {
    installerLumieres(monde, scene)
    return () => retirerLumieres(monde, scene)
  }, [monde, scene])

  // Téléchargement et préparation, dans l'ordre du premier plan.
  useEffect(() => {
    let annule = false
    const { variante } = portfolioStore.getState()
    const lienProfond = document.documentElement.hasAttribute('data-lien-profond')
    const ordre: NomScene[] = lienProfond ? ['interieur', 'exterieur'] : ['exterieur', 'interieur']
    void (async () => {
      for (const quoi of ordre) {
        if (quoi === 'exterieur') {
          const brut = await chargerExterieur(gl, variante)
          if (annule) return
          setExterieur(preparerExterieur(brut, monde))
        } else {
          const brut = await chargerInterieur(gl, variante)
          if (annule) return
          setInterieur(preparerInterieur(brut, monde))
        }
      }
    })().catch((erreur: unknown) => {
      if (!annule) signalerEchec3d(erreur)
    })
    return () => {
      annule = true
    }
  }, [gl, monde])

  // Une scène montée : shaders et textures envoyés au GPU, puis elle peut être montrée. Une préparation par scène :
  // la seconde ne retarde pas la première (qui débloque « Entrer »).
  usePreparationGpu('exterieur', exterieur !== null, monde, setPretes)
  usePreparationGpu('interieur', interieur !== null, monde, setPretes)

  // Démontage : mémoire du GPU rendue.
  useEffect(() => () => { if (exterieur) liberer(exterieur.racine) }, [exterieur])
  useEffect(() => () => { if (interieur) liberer(interieur.racine) }, [interieur])

  return (
    <>
      {exterieur && <Exterior scene={exterieur} />}
      {interieur && <Interior scene={interieur} />}
      <CameraRig monde={monde} pretes={pretes} />
      <Effects monde={monde} />
    </>
  )
}
