// Phase 03 · Textures de travail de scene.blend (réponse 8 au plan : grises, 1K, dans blender/textures/scene/).
// - Poly Haven 2K (blender/source/polyhaven/, hors Git) → 1K : couleur passée en gris et ramenée à l'albédo moyen
//   de sa matière (prompt 5.4 et ambiance.json → nuit tombée), rugosité en gris, normale gardée (données).
// - Dashboard NASA de Kerem (blender/source/nasa/missions.png) → écran 16:9 en ambre monochrome, façon « mode sombre » :
//   le fond blanc devient la nuit, les marques deviennent de l'ambre (DA : l'ambre ne vient que des sources de lumière).
// Usage : node scripts/scene-textures.mjs
import { mkdir, readdir, readFile } from 'node:fs/promises'
import { join } from 'node:path'
import sharp from 'sharp'

import { journal } from './lib/journal.mjs'

const SOURCE = 'blender/source/polyhaven'
const SORTIE = 'blender/textures/scene'
const TAILLE = 1024
const cotes = JSON.parse(await readFile('blender/scene-cotes.json', 'utf8'))
const m = cotes.materiaux

const lin = (c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4)
const srgb = (c) => (c <= 0.0031308 ? c * 12.92 : 1.055 * c ** (1 / 2.4) - 0.055)
const luminance = (hex) => {
  const [r, g, b] = [1, 3, 5].map((i) => lin(parseInt(hex.slice(i, i + 2), 16) / 255))
  return 0.2126 * r + 0.7152 * g + 0.0722 * b
}

// Jeu Poly Haven → matière et albédo cible (moyenne linéaire)
const JEUX = {
  american_walnut_veneer: ['noyer', m.MAT_NOYER],
  herringbone_parquet: ['parquet', m.MAT_PARQUET],
  brown_leather: ['cuir', m.MAT_CUIR],
  wood_planks_grey: ['planches', m.MAT_PLANCHES],
  stacked_stone_wall: ['pierre', m.MAT_PIERRE],
  weathered_planks: ['bois-exterieur', m.MAT_BOIS_EXTERIEUR],
  snow_02: ['neige', m.MAT_NEIGE],
  snow_field_aerial: ['neige-loin', m.MAT_NEIGE],
  aerial_rocks_02: ['roche', m.MAT_ROCHE],
}

// Modèles Poly Haven (glTF 1K, étape G) → matière et albédo cible ; la rugosité est le canal vert de la carte ARM
const MODELES = {
  rock_07: ['rocher-07', m.MAT_ROCHE],
  rock_09: ['rocher-09', m.MAT_ROCHE],
  boulder_01: ['bloc-01', m.MAT_ROCHE],
  Lantern_01: ['lanterne', m.MAT_METAL_NOIR, 'Lantern_01_brass'],
}

/** Couleur → gris de même contraste, moyenne linéaire ramenée à `cible`. */
async function gris(fichier, cible) {
  const { data, info } = await sharp(fichier).resize(TAILLE, TAILLE).removeAlpha().raw().toBuffer({ resolveWithObject: true })
  const n = info.width * info.height
  const l = new Float32Array(n)
  let somme = 0
  for (let i = 0; i < n; i++) {
    const v = 0.2126 * lin(data[3 * i] / 255) + 0.7152 * lin(data[3 * i + 1] / 255) + 0.0722 * lin(data[3 * i + 2] / 255)
    l[i] = v
    somme += v
  }
  const k = cible / (somme / n)
  const sortie = Buffer.alloc(n)
  for (let i = 0; i < n; i++) sortie[i] = Math.round(Math.min(1, srgb(l[i] * k)) * 255)
  return { image: sharp(sortie, { raw: { width: info.width, height: info.height, channels: 1 } }), facteur: k }
}

async function ecranAmbre() {
  // 16:9 comme la dalle (0,71 × 0,40 m) ; le dashboard tient dans le cadre, fond de nuit autour
  const [L, H] = [1024, 576]
  const ambre = [0xf2, 0xa3, 0x3a].map((c) => lin(c / 255))
  const nuit = [0x0e, 0x0f, 0x11].map((c) => lin(c / 255))
  const { data, info } = await sharp('blender/source/nasa/missions.png').resize(L - 64, H - 48, { fit: 'contain', background: '#ffffff' })
    .extend({ top: 24, bottom: 24, left: 32, right: 32, background: '#ffffff' }).removeAlpha().raw().toBuffer({ resolveWithObject: true })
  const n = info.width * info.height
  const sortie = Buffer.alloc(n * 3)
  for (let i = 0; i < n; i++) {
    const l = 0.2126 * lin(data[3 * i] / 255) + 0.7152 * lin(data[3 * i + 1] / 255) + 0.0722 * lin(data[3 * i + 2] / 255)
    const v = Math.min(1, Math.max(0, 1 - l)) ** 0.8 // inversé : le blanc devient la nuit, l'encre devient la lumière
    for (let c = 0; c < 3; c++) sortie[3 * i + c] = Math.round(srgb(nuit[c] + (ambre[c] - nuit[c]) * v) * 255)
  }
  await sharp(sortie, { raw: { width: info.width, height: info.height, channels: 3 } }).png().toFile(join(SORTIE, 'ecran-missions-ambre.png'))
}

await mkdir(SORTIE, { recursive: true })
const bilan = []
for (const [jeu, [nom, hex]] of Object.entries(JEUX)) {
  const fichier = (carte) => join(SOURCE, jeu, `${jeu}_${carte}_2k.jpg`)
  // La carte de couleur s'appelle diff, albedo ou col selon le jeu Poly Haven
  const couleur = (await readdir(join(SOURCE, jeu))).find((f) => /_(diff|albedo|col)_2k\.jpg$/.test(f))
  if (!couleur) throw new Error(`${jeu} : pas de carte de couleur`)
  const { image, facteur } = await gris(join(SOURCE, jeu, couleur), luminance(hex))
  await image.jpeg({ quality: 88 }).toFile(join(SORTIE, `${nom}-couleur.jpg`))
  await sharp(fichier('rough')).resize(TAILLE, TAILLE).grayscale().jpeg({ quality: 88 }).toFile(join(SORTIE, `${nom}-rugosite.jpg`))
  await sharp(fichier('nor_gl')).resize(TAILLE, TAILLE).jpeg({ quality: 92 }).toFile(join(SORTIE, `${nom}-normale.jpg`))
  bilan.push(`${nom} : albédo ${hex}, facteur ${facteur.toFixed(2)}`)
}
for (const [modele, [nom, hex, prefixe = modele]] of Object.entries(MODELES)) {
  const carte = (c) => join(SOURCE, modele, 'textures', `${prefixe}_${c}_1k.jpg`)
  const { image, facteur } = await gris(carte('diff'), luminance(hex))
  await image.jpeg({ quality: 88 }).toFile(join(SORTIE, `${nom}-couleur.jpg`))
  await sharp(carte('arm')).resize(TAILLE, TAILLE).extractChannel('green').jpeg({ quality: 88 }).toFile(join(SORTIE, `${nom}-rugosite.jpg`))
  await sharp(carte('nor_gl')).resize(TAILLE, TAILLE).jpeg({ quality: 92 }).toFile(join(SORTIE, `${nom}-normale.jpg`))
  bilan.push(`${nom} : albédo ${hex}, facteur ${facteur.toFixed(2)}`)
}
await ecranAmbre()
journal(bilan.join('\n') + '\nécran : ecran-missions-ambre.png')
