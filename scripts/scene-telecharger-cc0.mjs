// Phase 03 · Téléchargement des assets CC0 de Poly Haven validés par Kerem (prompts/03-reponses-plan.md, réponse 4).
// Chaque asset va dans son propre dossier, hors Git : blender/source/polyhaven/<id>/.
// Pour chaque fichier : contrôle MD5 donné par l'API de Poly Haven, puis empreinte SHA-256 pour sources.json.
// Usage : node scripts/scene-telecharger-cc0.mjs  (rejouable : un fichier déjà présent et intact n'est pas retéléchargé)
import { createHash } from 'node:crypto'
import { mkdir, readFile, writeFile, stat } from 'node:fs/promises'
import { dirname, join, resolve } from 'node:path'

const RACINE = resolve('blender/source/polyhaven')
const API = 'https://api.polyhaven.com'
const ENTETES = { 'User-Agent': 'portfolio-asset-fetch/1.0' }

// Textures : couleur, normale (convention OpenGL, celle du glTF) et rugosité, en JPG 2K.
const TEXTURES = [
  ['snow_field_aerial', 'neige du terrain, vue de loin'],
  ['snow_02', 'neige de près : chemin, perron, toit'],
  ['aerial_rocks_02', 'roche du terrain (pentes de plus de 38°)'],
  ['weathered_planks', 'toit, perron, porte'],
  ['wood_planks_grey', 'planches intérieures sous les pans'],
  ['herringbone_parquet', 'parquet en chevrons'],
  ['stacked_stone_wall', 'cheminée intérieure et extérieure'],
  ['american_walnut_veneer', 'bureau en noyer'],
  ['brown_leather', 'chaise en cuir'],
]
const CARTES = ['Diffuse', 'nor_gl', 'Rough']
// Modèles : glTF 1K (le .gltf, son .bin et ses textures).
const MODELES = [
  ['Lantern_01', 'lanterne de la porte'],
  ['rock_07', 'rocher, variante 1'],
  ['rock_09', 'rocher, variante 2'],
  ['boulder_01', 'rocher, variante 3'],
  ['book_encyclopedia_set_01', 'livres de la bibliothèque'],
  ['ceramic_vase_02', 'vase de la branche de sapin'],
]

async function json(url) {
  const reponse = await fetch(url, { headers: ENTETES })
  if (!reponse.ok) throw new Error(`${url} : HTTP ${reponse.status}`)
  return reponse.json()
}

const empreinte = (algo, octets) => createHash(algo).update(octets).digest('hex')

async function dejaLa(chemin, md5) {
  try {
    await stat(chemin)
    return empreinte('md5', await readFile(chemin)) === md5
  } catch {
    return false
  }
}

/** Télécharge un fichier, vérifie son MD5 et renvoie sa fiche (chemin relatif, taille, SHA-256). */
async function telecharger({ url, md5, size }, destination) {
  if (!(await dejaLa(destination, md5))) {
    const reponse = await fetch(url, { headers: ENTETES })
    if (!reponse.ok) throw new Error(`${url} : HTTP ${reponse.status}`)
    const octets = Buffer.from(await reponse.arrayBuffer())
    if (empreinte('md5', octets) !== md5) throw new Error(`${url} : MD5 différent de celui de l'API`)
    if (octets.length !== size) throw new Error(`${url} : taille ${octets.length} au lieu de ${size}`)
    await mkdir(dirname(destination), { recursive: true })
    await writeFile(destination, octets)
  }
  const octets = await readFile(destination)
  return { fichier: destination.replace(resolve('.') + '\\', '').replaceAll('\\', '/'), url, taille_octets: octets.length, sha256: empreinte('sha256', octets) }
}

async function infos(id) {
  const info = await json(`${API}/info/${id}`)
  return { nom: info.name, auteurs: Object.keys(info.authors ?? {}), page: `https://polyhaven.com/a/${id}` }
}

async function main() {
  const manifeste = []
  for (const [id, usage] of TEXTURES) {
    const fichiers = await json(`${API}/files/${id}`)
    const sortie = []
    for (const carte of CARTES) {
      const entree = fichiers[carte]?.['2k']?.jpg
      if (!entree) throw new Error(`${id} : pas de ${carte} 2K en JPG`)
      sortie.push(await telecharger(entree, join(RACINE, id, entree.url.split('/').pop())))
    }
    manifeste.push({ id, type: 'texture', resolution: '2K JPG', usage, ...(await infos(id)), licence: 'CC0 1.0', fichiers: sortie })
    console.log(`texture ${id} : ${sortie.length} fichiers`)
  }
  for (const [id, usage] of MODELES) {
    const fichiers = await json(`${API}/files/${id}`)
    const gltf = fichiers.gltf?.['1k']?.gltf
    if (!gltf) throw new Error(`${id} : pas de glTF 1K`)
    const dossier = join(RACINE, id)
    const sortie = [await telecharger(gltf, join(dossier, gltf.url.split('/').pop()))]
    for (const [relatif, entree] of Object.entries(gltf.include ?? {})) {
      // Le chemin relatif vient de l'API : on refuse toute sortie du dossier de l'asset.
      const cible = resolve(dossier, relatif)
      if (!cible.startsWith(dossier)) throw new Error(`${id} : chemin refusé ${relatif}`)
      sortie.push(await telecharger(entree, cible))
    }
    manifeste.push({ id, type: 'modele', resolution: 'glTF 1K', usage, ...(await infos(id)), licence: 'CC0 1.0', fichiers: sortie })
    console.log(`modèle ${id} : ${sortie.length} fichiers`)
  }
  const total = manifeste.flatMap((a) => a.fichiers).reduce((s, f) => s + f.taille_octets, 0)
  const sortie = {
    source: 'Poly Haven, https://polyhaven.com (API https://api.polyhaven.com)',
    licence: 'CC0 1.0 pour tous les assets (https://polyhaven.com/license)',
    telecharge_le: new Date().toISOString().slice(0, 10),
    accord: 'prompts/03-reponses-plan.md, réponse 4',
    total_octets: total,
    assets: manifeste,
  }
  await writeFile(join(RACINE, 'manifeste.json'), JSON.stringify(sortie, null, 2) + '\n')
  console.log(`total : ${(total / 1e6).toFixed(1)} Mo, manifeste : blender/source/polyhaven/manifeste.json`)
}

main().catch((erreur) => {
  console.error(erreur.message)
  process.exitCode = 1
})
