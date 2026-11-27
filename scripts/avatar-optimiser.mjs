// Phase 02 · F7 : optimisation des modèles de l'avatar avec gltf-transform, commande par commande.
//
// Entrées : blender/export/avatar.glb, avatar-coat.glb, coat.glb (export F6, hors Git).
// Sorties : public/models/*.glb et le tableau des budgets making-of/phase-02/budgets.md.
//
// Une commande à la fois plutôt que `optimize` : `optimize` simplifie le maillage, fusionne et aplatit
// les nœuds, ce qui casserait le rig (plan, section 4). Ordre : weld avant meshopt, meshopt en dernier.
// Textures : couleur en WebP qualité 80, rugosité en WebP sans perte (une perte abîmerait les données).
//
// Usage (depuis la racine) : node scripts/avatar-optimiser.mjs

import { execFileSync } from 'node:child_process'
import { copyFileSync, mkdirSync, rmSync, statSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { MeshoptDecoder } from 'meshoptimizer'

import { erreur, journal } from './lib/journal.mjs'

const RACINE = join(dirname(fileURLToPath(import.meta.url)), '..')
const CLI = join(RACINE, 'node_modules', '@gltf-transform', 'cli', 'bin', 'cli.js')
const ENTREE = join(RACINE, 'blender', 'export')
const TRAVAIL = join(ENTREE, 'optimisation')
const SORTIE = join(RACINE, 'public', 'models')
const RAPPORT = join(RACINE, 'making-of', 'phase-02', 'budgets.md')

// Budgets de la section 1 du prompt (Ko) ; taille maximale des textures (F7)
const MODELES = [
  { nom: 'avatar', texture: 1024, budgetKo: 3 * 1024 },
  { nom: 'avatar-coat', texture: 512, budgetKo: 1.5 * 1024 },
  { nom: 'coat', texture: 512, budgetKo: 300 },
]

function etapes(texture) {
  return [
    ['weld'],
    ['resample'],
    ['prune'],
    ['dedup'],
    ['resize', '--width', String(texture), '--height', String(texture)],
    ['webp', '--slots', 'baseColorTexture', '--quality', '80'],
    ['webp', '--slots', 'metallicRoughnessTexture', '--lossless', 'true'],
    ['meshopt', '--level', 'medium'],
  ]
}

function gltfTransform(args) {
  return execFileSync(process.execPath, [CLI, ...args], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] })
}

/** Les commandes l'une après l'autre ; chaque étape écrit un fichier intermédiaire. */
function optimiser({ nom, texture }) {
  let courant = join(ENTREE, `${nom}.glb`)
  etapes(texture).forEach((args, i) => {
    const suivant = join(TRAVAIL, `${nom}-${String(i + 1).padStart(2, '0')}-${args[0]}.glb`)
    gltfTransform([args[0], courant, suivant, ...args.slice(1)])
    courant = suivant
  })
  const final = join(SORTIE, `${nom}.glb`)
  copyFileSync(courant, final)
  return final
}

/**
 * Messages du validateur Khronos (commande validate, format CSV : code, message, gravité, pointeur).
 * La gravité est l'avant-dernière colonne (0 erreur, 1 avertissement, 2 information, 3 conseil) ; le
 * message peut contenir des virgules, d'où la lecture depuis la fin de la ligne.
 */
function valider(chemin) {
  const sortie = gltfTransform(['validate', chemin, '--format', 'csv'])
  const lignes = sortie.trim().split('\n').slice(1).filter(Boolean)
  const erreurs = lignes.filter((l) => l.split(',').at(-2)?.trim() === '0')
  return { lignes, erreurs }
}

/** Triangles, os, clips et durées, textures, poids : le tableau demandé en F7. */
async function mesurer(chemin) {
  await MeshoptDecoder.ready
  const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder })
  const doc = await io.read(chemin)
  const racine = doc.getRoot()
  let triangles = 0
  for (const mesh of racine.listMeshes()) {
    for (const prim of mesh.listPrimitives()) {
      const indices = prim.getIndices()
      triangles += (indices ? indices.getCount() : prim.getAttribute('POSITION').getCount()) / 3
    }
  }
  const os = racine.listSkins().reduce((n, skin) => Math.max(n, skin.listJoints().length), 0)
  const clips = racine.listAnimations().map((a) => {
    const fin = Math.max(0, ...a.listSamplers().map((s) => s.getInput()?.getMax([])[0] ?? 0))
    return { nom: a.getName(), duree: Math.round(fin * 100) / 100 }
  })
  const textures = racine.listTextures().map((t) => {
    const taille = t.getSize() ?? [0, 0]
    return { type: t.getMimeType(), taille: `${taille[0]} × ${taille[1]}`, ko: Math.round((t.getImage()?.byteLength ?? 0) / 102.4) / 10 }
  })
  return { triangles, os, clips, textures, ko: Math.round(statSync(chemin).size / 102.4) / 10 }
}

function tableau(resultats) {
  const lignes = [
    '# Phase 02 · budgets des modèles (F7)',
    '',
    `Mesuré le ${new Date().toISOString().slice(0, 10)} par \`scripts/avatar-optimiser.mjs\` (gltf-transform 4.5.1). Validation Khronos : voir la colonne « validate ».`,
    '',
    '| Modèle | Poids | Budget | Triangles | Os | Clips (durée) | Textures | validate |',
    '|---|---|---|---|---|---|---|---|',
  ]
  for (const r of resultats) {
    const clips = r.mesure.clips.map((c) => `${c.nom} ${String(c.duree).replace('.', ',')} s`).join(' · ') || 'aucun (statique)'
    const textures = r.mesure.textures.map((t) => `${t.type.replace('image/', '')} ${t.taille} (${String(t.ko).replace('.', ',')} Ko)`).join(' · ')
    const ok = r.mesure.ko <= r.budgetKo ? 'tenu' : 'DÉPASSÉ'
    lignes.push(
      `| ${r.nom}.glb | ${String(r.mesure.ko).replace('.', ',')} Ko | ${r.budgetKo} Ko (${ok}) | ${r.mesure.triangles} | ${r.mesure.os || '—'} | ${clips} | ${textures} | ${r.validation.erreurs.length} erreur(s), ${r.validation.lignes.length} message(s) |`,
    )
  }
  return `${lignes.join('\n')}\n`
}

async function main() {
  rmSync(TRAVAIL, { recursive: true, force: true })
  mkdirSync(TRAVAIL, { recursive: true })
  mkdirSync(SORTIE, { recursive: true })
  const resultats = []
  const echecs = []
  for (const modele of MODELES) {
    try {
      const avant = await mesurer(join(ENTREE, `${modele.nom}.glb`))
      const final = optimiser(modele)
      const mesure = await mesurer(final)
      const validation = valider(final)
      resultats.push({ ...modele, avant, mesure, validation })
      journal(`${modele.nom}.glb : ${avant.ko} Ko → ${mesure.ko} Ko (budget ${modele.budgetKo} Ko), ${mesure.triangles} triangles, ${mesure.clips.length} clips, validate : ${validation.erreurs.length} erreur(s)`)
    } catch (e) { // un modèle en échec n'empêche pas le rapport des autres
      echecs.push(modele.nom)
      erreur(`${modele.nom}.glb : ${e.message.split('\n')[0]}`)
    }
  }
  writeFileSync(RAPPORT, tableau(resultats))
  writeFileSync(join(TRAVAIL, 'mesures.json'), `${JSON.stringify(resultats, null, 2)}\n`)
  const depasses = [...echecs, ...resultats.filter((r) => r.mesure.ko > r.budgetKo || r.validation.erreurs.length).map((r) => r.nom)]
  if (depasses.length) {
    erreur(`À reprendre : ${depasses.join(', ')}`)
    process.exitCode = 1
  }
}

main().catch((e) => {
  erreur(e.stack ?? String(e))
  process.exitCode = 1
})
