// Chargeurs de modèles, créés une seule fois pour le renderer du site (skill threejs-loaders) :
// - KTX2 (textures des scènes, worker du transcodeur dans /basis/), meshopt (toutes les géométries), Draco (/draco/, configuré
//   mais jamais téléchargé : aucun modèle ne l'utilise) ;
// - les octets viennent de telecharger() : le loader a déjà compté leur progression, la scène ne les recharge pas.
import * as THREE from 'three'
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js'
import { type GLTF, GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'

import { fichier, type Fichier } from '../chargement/ensembles'
import { telecharger } from '../chargement/telechargement'

export interface Chargeurs {
  gltf: GLTFLoader
  ktx2: KTX2Loader
  draco: DRACOLoader
}

let chargeurs: Chargeurs | null = null

/**
 * KTX2Loader dont les workers viennent de /basis/ktx2-worker.js (écrit par scripts/copier-decodeurs.mjs) au lieu d'un
 * blob : servi par le site, le worker reçoit sa propre CSP (next.config.ts) ; la page garde la sienne, sans
 * 'unsafe-eval'. Le reste de KTX2Loader ne change pas. Le .wasm vient de telecharger() (compté par le loader).
 */
class KTX2LoaderSite extends KTX2Loader {
  override init(): Promise<void> {
    if (!this.transcoderPending) {
      const worker = fichier('/basis/ktx2-worker.js').url
      this.transcoderPending = telecharger(fichier('/basis/basis_transcoder.wasm').url).then((binaire) => {
        this.transcoderBinary = binaire
        this.workerPool.setWorkerCreator(() => {
          const w = new Worker(worker)
          const copie = binaire.slice(0)
          w.postMessage({ type: 'init', config: this.workerConfig, transcoderBinary: copie }, [copie])
          return w
        })
      }).catch((erreur: unknown) => {
        this.transcoderPending = null // un nouvel essai reste possible
        throw erreur
      })
    }
    return this.transcoderPending
  }
}

/** Chargeurs partagés ; à appeler une fois que le renderer existe (detectSupport lit ses extensions). */
export function chargeursPour(renderer: THREE.WebGLRenderer): Chargeurs {
  if (chargeurs) return chargeurs
  const ktx2 = new KTX2LoaderSite().detectSupport(renderer)
  const draco = new DRACOLoader().setDecoderPath('/draco/')
  const gltf = new GLTFLoader().setKTX2Loader(ktx2).setMeshoptDecoder(MeshoptDecoder).setDRACOLoader(draco)
  chargeurs = { gltf, ktx2, draco }
  return chargeurs
}

/** Télécharge (ou reprend du cache mémoire) un modèle, puis le décode. */
export async function chargerModele(renderer: THREE.WebGLRenderer, f: Fichier): Promise<GLTF> {
  const octets = await telecharger(f.url)
  return chargeursPour(renderer).gltf.parseAsync(octets, '/models/')
}

/** Libère les chargeurs (démontage du canvas : travailleurs du transcodeur et du décodeur). */
export function libererChargeurs(): void {
  chargeurs?.ktx2.dispose()
  chargeurs?.draco.dispose()
  chargeurs = null
}
