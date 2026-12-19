// Ensembles de fichiers à charger (ajout 2 du prompt) :
// - bloquant (avant « Entrer ») : exterior.glb, avatar-coat.glb et le transcodeur KTX2 ; polices et images critiques
//   comptent comme étapes ;
// - arrière-plan (après « Entrer » possible) : interior.glb, avatar.glb, coat.glb.
// Sans WebGL ou en mouvement réduit, aucun modèle : le site montre les images fixes rendues dans Blender.
import type { Variante } from '../quality'
import { dossierScenes } from '../quality'

import manifeste from './manifeste.json'

export interface Fichier {
  /** adresse versionnée (?v=empreinte) */
  url: string
  octets: number
}

const FICHIERS = manifeste.fichiers as Record<string, { url: string; octets: number; sha8: string }>

/** Fichier du manifeste, avec son adresse versionnée. */
export function fichier(chemin: string): Fichier {
  const f = FICHIERS[chemin]
  if (!f) throw new Error(`${chemin} absent du manifeste (scripts/manifeste-modeles.mjs)`)
  return { url: `${f.url}?v=${f.sha8}`, octets: f.octets }
}

export interface Ensembles {
  bloquant: Fichier[]
  arrierePlan: Fichier[]
}

export function ensembles(variante: Variante, avec3d: boolean): Ensembles {
  if (!avec3d) return { bloquant: [], arrierePlan: [] }
  const scenes = dossierScenes(variante)
  return {
    bloquant: [
      fichier(`${scenes}exterior.glb`),
      fichier('/models/avatar-coat.glb'),
      fichier('/basis/ktx2-worker.js'),
      fichier('/basis/basis_transcoder.wasm'),
    ],
    arrierePlan: [fichier(`${scenes}interior.glb`), fichier('/models/avatar.glb'), fichier('/models/coat.glb')],
  }
}

/** Total en octets d'une liste de fichiers. */
export function totalOctets(liste: readonly Fichier[]): number {
  return liste.reduce((s, f) => s + f.octets, 0)
}

export const SONS_DISPONIBLES = manifeste.sons as readonly string[]
