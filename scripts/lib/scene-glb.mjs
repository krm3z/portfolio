// Outils communs aux scripts de la phase 03 qui lisent les GLB des scènes (optimiseur, vérificateur).
import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import validator from 'gltf-validator'
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer'

export const RACINE = join(dirname(fileURLToPath(import.meta.url)), '..', '..')
const CLI = join(RACINE, 'node_modules', '@gltf-transform', 'cli', 'bin', 'cli.js')

/** Lance la ligne de commande de gltf-transform (même version que la bibliothèque) ; rend sa sortie. */
export function gltfTransform(args) {
  return execFileSync(process.execPath, [CLI, ...args], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] })
}

/** Rapport de gltf-validator (le validateur de Khronos) : nombres d'erreurs et d'avertissements, premiers messages. */
export async function valider(chemin) {
  const rapport = await validator.validateBytes(new Uint8Array(readFileSync(chemin)), { maxIssues: 200 })
  const n = rapport.issues
  return { validateur: rapport.validatorVersion, erreurs: n.numErrors, avertissements: n.numWarnings, infos: n.numInfos,
    messages: n.messages.filter((m) => m.severity <= 1).map((m) => `${m.code} ${m.pointer ?? ''}`.trim()).slice(0, 12) }
}

/** Lecteur glTF avec toutes les extensions, meshopt compris. */
export async function lecteur() {
  await MeshoptDecoder.ready
  await MeshoptEncoder.ready
  return new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder })
}

const MODE_TRIANGLES = 4

/**
 * Triangles et appels de dessin d'un document : une primitive dessinée = un appel, même instanciée
 * (EXT_mesh_gpu_instancing) ; les triangles d'un maillage instancié comptent une fois par instance.
 * Lignes et points comptent comme appels, sans triangles.
 */
export function compter(doc) {
  let triangles = 0
  let appels = 0
  let lignes = 0
  for (const node of doc.getRoot().listNodes()) {
    const mesh = node.getMesh()
    if (!mesh) continue
    const instanciation = node.getExtension('EXT_mesh_gpu_instancing')
    const instances = instanciation ? (instanciation.listAttributes()[0]?.getCount() ?? 1) : 1
    for (const prim of mesh.listPrimitives()) {
      appels++
      if (prim.getMode() !== MODE_TRIANGLES) {
        lignes++
        continue
      }
      const n = prim.getIndices()?.getCount() ?? prim.getAttribute('POSITION').getCount()
      triangles += Math.round(n / 3) * instances
    }
  }
  return { triangles, appels, dont_lignes_et_points: lignes }
}

/** Textures : poids dans le fichier et mémoire GPU estimée (KTX2 UASTC : 1 octet par texel une fois transcodé). */
export function textures(doc) {
  return doc.getRoot().listTextures().map((t) => {
    const [l, h] = t.getSize() ?? [0, 0]
    const parTexel = t.getMimeType() === 'image/ktx2' ? 1 : 4
    return { nom: t.getName() || t.getURI(), format: t.getMimeType(), taille: `${l}×${h}`, octets: t.getImage().byteLength,
      gpu_octets: Math.round(l * h * parTexel * (4 / 3)) } // + 1/3 pour les mipmaps
  })
}

export const ko = (o) => `${Math.round(o / 1024).toLocaleString('fr-FR')} Ko`
export const mo = (o) => `${(o / 1024 / 1024).toLocaleString('fr-FR', { maximumFractionDigits: 2 })} Mo`
