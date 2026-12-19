// Chargement et préparation des deux scènes, puis ce que la caméra montre (une scène à la fois, ses lumières).
// - extérieur : exterior.glb (variante ordinateur ou mobile) + avatar en manteau posé sur ANCHOR_PATH_START ;
// - intérieur : interior.glb + avatar (assis sur ANCHOR_SEAT, debout sur ANCHOR_CONTACT) + manteau sur ANCHOR_COAT.
import * as THREE from 'three'
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js'

import { fichier } from '../chargement/ensembles'
import { dossierScenes, type Variante } from '../quality'
import { chargerModele } from './chargeurs'
import { montrerLumieres } from './eclairage'
import { adapterExterieur, adapterInterieur, basculerGenese, marquerChemise, preparerAvatar } from './matieres'
import type { Monde } from './monde'

export type NomScene = 'exterieur' | 'interieur'
export type ScenesPretes = Record<NomScene, boolean>

export interface AvatarCharge {
  racine: THREE.Object3D
  clips: THREE.AnimationClip[]
}

export interface SceneExterieure {
  racine: THREE.Object3D
  avatar: AvatarCharge
}

export interface SceneInterieure {
  racine: THREE.Object3D
  avatar: AvatarCharge
  /** siège (assis), ancre du contact (debout) et pivot de la chaise avec sa rotation de départ */
  siege: THREE.Object3D
  contact: THREE.Object3D
  pivot: THREE.Object3D
  pivotDepart: THREE.Quaternion
}

function objet(racine: THREE.Object3D, nom: string, fichierGlb: string): THREE.Object3D {
  const o = racine.getObjectByName(nom)
  if (!o) throw new Error(`${nom} absent de ${fichierGlb}`)
  return o
}

/** Téléchargements et décodage de l'extérieur (sans rien modifier : la préparation vient après). */
export function chargerExterieur(renderer: THREE.WebGLRenderer, variante: Variante): Promise<[GLTF, GLTF]> {
  return Promise.all([
    chargerModele(renderer, fichier(`${dossierScenes(variante)}exterior.glb`)),
    chargerModele(renderer, fichier('/models/avatar-coat.glb')),
  ])
}

export function chargerInterieur(renderer: THREE.WebGLRenderer, variante: Variante): Promise<[GLTF, GLTF, GLTF]> {
  return Promise.all([
    chargerModele(renderer, fichier(`${dossierScenes(variante)}interior.glb`)),
    chargerModele(renderer, fichier('/models/avatar.glb')),
    chargerModele(renderer, fichier('/models/coat.glb')),
  ])
}

export function preparerExterieur([ext, manteau]: [GLTF, GLTF], monde: Monde): SceneExterieure {
  adapterExterieur(ext.scene, monde)
  preparerAvatar(manteau.scene)
  // Phase 04 : l'avatar attend au départ du chemin ; la marche (walk, 1,22 m/s) arrive en phase 05.
  objet(ext.scene, 'ANCHOR_PATH_START', 'exterior.glb').add(manteau.scene)
  ext.scene.visible = false // cachée tant que le GPU n'est pas prêt (preparerGpu)
  monde.racines.exterieur = ext.scene
  return { racine: ext.scene, avatar: { racine: manteau.scene, clips: manteau.animations } }
}

export function preparerInterieur([int, avatar, manteau]: [GLTF, GLTF, GLTF], monde: Monde): SceneInterieure {
  adapterInterieur(int.scene)
  marquerChemise(avatar.scene)
  preparerAvatar(avatar.scene)
  // origine de coat.glb : le bout du crochet
  objet(int.scene, 'ANCHOR_COAT', 'interior.glb').add(manteau.scene)
  const pivot = objet(int.scene, 'CHAISE_PIVOT', 'interior.glb')
  int.scene.visible = false // cachée tant que le GPU n'est pas prêt (preparerGpu)
  monde.racines.interieur = int.scene
  return {
    racine: int.scene,
    avatar: { racine: avatar.scene, clips: avatar.animations },
    siege: objet(int.scene, 'ANCHOR_SEAT', 'interior.glb'),
    contact: objet(int.scene, 'ANCHOR_CONTACT', 'interior.glb'),
    pivot,
    pivotDepart: pivot.quaternion.clone(),
  }
}

/** Montre une scène (si elle est prête) et ses lumières ; l'autre est cachée. */
export function montrerScene(monde: Monde, quoi: NomScene, genese: boolean, pretes: ScenesPretes): void {
  const { exterieur, interieur } = monde.racines
  // L'extérieur reste visible depuis l'intérieur, comme dans la visionneuse : la façade vitrée, ses montants et la
  // montagne derrière la vitre sont dans exterior.glb. Seules ses lumières s'éteignent (montrerLumieres).
  if (exterieur) {
    exterieur.visible = pretes.exterieur
    basculerGenese(exterieur, genese && quoi === 'exterieur')
  }
  if (interieur) interieur.visible = quoi === 'interieur' && pretes.interieur
  montrerLumieres(monde, quoi === 'interieur')
}

function texturesDe(racine: THREE.Object3D): Set<THREE.Texture> {
  const textures = new Set<THREE.Texture>()
  racine.traverse((o) => {
    if (!(o instanceof THREE.Mesh)) return
    for (const m of [o.material].flat() as THREE.Material[]) {
      for (const v of Object.values(m)) if (v instanceof THREE.Texture) textures.add(v)
    }
  })
  return textures
}

/**
 * Prépare le GPU avant de montrer une scène (sous le loader pour la première) : shaders compilés avec les lumières de
 * cette scène (le nombre de lumières fait partie du programme), genèse comprise pour l'extérieur, textures envoyées.
 * Sans cela, la première image de chaque plan saccaderait.
 */
export async function preparerGpu(
  renderer: THREE.WebGLRenderer,
  scene: THREE.Scene,
  camera: THREE.Camera,
  monde: Monde,
  quoi: NomScene,
): Promise<void> {
  const racine = monde.racines[quoi]
  if (!racine) return
  // Visibilités du moment, rendues aussitôt après : l'image suivante montre toujours le plan en cours.
  const sauvegarde: Array<[THREE.Object3D, boolean]> = []
  for (const r of [monde.racines.exterieur, monde.racines.interieur]) r?.traverse((o) => sauvegarde.push([o, o.visible]))
  for (const l of [...monde.lumieres.interieur, ...monde.lumieres.exterieur]) sauvegarde.push([l, l.visible])
  const toutes = { exterieur: true, interieur: true }
  const compilations: Promise<unknown>[] = []
  // Chaque configuration de lumières où cette scène est visible : l'extérieur (avec et sans genèse) et l'intérieur,
  // où l'extérieur reste visible derrière la vitre.
  const configurations: Array<[NomScene, boolean]> =
    quoi === 'exterieur' ? [['exterieur', false], ['exterieur', true], ['interieur', false]] : [['interieur', false]]
  for (const [vue, genese] of configurations) {
    montrerScene(monde, vue, genese, toutes)
    // compileAsync relève les objets et les lumières visibles tout de suite : la visibilité peut changer ensuite
    compilations.push(renderer.compileAsync(scene, camera))
  }
  for (const [o, visible] of sauvegarde) o.visible = visible
  for (const t of texturesDe(racine)) renderer.initTexture(t)
  await Promise.all(compilations)
}

/** Libère géométries, matières, textures et squelettes d'un arbre (démontage du canvas). */
export function liberer(racine: THREE.Object3D): void {
  racine.traverse((o) => {
    if (o instanceof THREE.SkinnedMesh) o.skeleton.dispose()
    if (!(o instanceof THREE.Mesh || o instanceof THREE.Line || o instanceof THREE.Points)) return
    o.geometry.dispose()
    for (const m of [o.material].flat() as THREE.Material[]) {
      for (const v of Object.values(m)) if (v instanceof THREE.Texture) v.dispose()
      m.dispose()
    }
  })
}
