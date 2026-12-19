// Phase 04 · images de secours : rendus Cycles (brut/*.png) → public/images/*.webp, chacune sous 150 Ko.
// Entrées : making-of/phase-04/secours/brut/*.png et rendus.json (scripts/scene/rendus_secours.py).
// « projets » n'a pas de caméra : c'est la vue de l'accueil, floutée et assombrie (validé par Kerem, question 3) ;
// le site la reprend pour parcours et stack.
// Pour chaque image : la meilleure qualité WebP qui tient sous 150 Ko, puis la part d'ambre (règle des 5 %).
// Sorties : public/images/<vue>.webp et <vue>-mobile.webp, making-of/phase-04/secours/mesures.json et planche.webp.
// Usage : node scripts/secours-webp.mjs
import { mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

import sharp from 'sharp'

import { erreur, journal } from './lib/journal.mjs'
import { rangees, tuile } from './lib/planche.mjs'

const RACINE = join(dirname(fileURLToPath(import.meta.url)), '..')
const BRUT = join(RACINE, 'making-of', 'phase-04', 'secours', 'brut')
const DOSSIER = join(RACINE, 'making-of', 'phase-04', 'secours')
const IMAGES = join(RACINE, 'public', 'images')
const PLAFOND_OCTETS = 150 * 1024
const VUES = ['entree-still', 'accueil', 'apropos', 'competences', 'contact', 'projets']
// Projets : flou gaussien (rayon relatif à la largeur) et luminosité réduite, comme la scène en arrière-plan
const FLOU_PROJETS = 0.012
const LUMINOSITE_PROJETS = 0.5

/** Source d'une vue : le PNG rendu, ou, pour projets, l'accueil flouté et assombri. */
async function source(vue, suffixe) {
  if (vue !== 'projets') return sharp(join(BRUT, `${vue}${suffixe}.png`))
  const base = sharp(join(BRUT, `accueil${suffixe}.png`))
  const { width } = await base.metadata()
  const flou = await base.blur(Math.max(1, width * FLOU_PROJETS)).modulate({ brightness: LUMINOSITE_PROJETS }).png().toBuffer()
  return sharp(flou)
}

/** Meilleure qualité WebP sous le plafond (recherche dichotomique entre 40 et 95). */
async function encoder(image) {
  const png = await image.png().toBuffer()
  let [bas, haut, meilleur] = [40, 95, null]
  while (bas <= haut) {
    const q = Math.floor((bas + haut) / 2)
    const webp = await sharp(png).webp({ quality: q, effort: 6, smartSubsample: true }).toBuffer()
    if (webp.length <= PLAFOND_OCTETS) {
      meilleur = { q, webp }
      bas = q + 1
    } else {
      haut = q - 1
    }
  }
  if (!meilleur) throw new Error('impossible de passer sous 150 Ko, même en qualité 40')
  return meilleur
}

/** Part des pixels ambre : teinte 25 à 45°, saturation > 0,45 et valeur > 0,35 (ambre #F2A33A : 35°, 0,76, 0,95). */
async function partAmbre(fichier) {
  const { data, info } = await sharp(fichier).removeAlpha().raw().toBuffer({ resolveWithObject: true })
  let ambre = 0
  for (let i = 0; i < data.length; i += 3) {
    const [r, g, b] = [data[i] / 255, data[i + 1] / 255, data[i + 2] / 255]
    const max = Math.max(r, g, b)
    const ecart = max - Math.min(r, g, b)
    if (max < 0.35 || ecart / max < 0.45 || max !== r) continue
    const teinte = 60 * (((g - b) / ecart) % 6)
    if (teinte >= 25 && teinte <= 45) ambre++
  }
  return ambre / (info.width * info.height)
}

async function main() {
  mkdirSync(IMAGES, { recursive: true })
  const rendus = JSON.parse(readFileSync(join(BRUT, 'rendus.json'), 'utf8'))
  const mesures = {}
  for (const vue of VUES) {
    for (const suffixe of ['', '-mobile']) {
      const nom = `${vue}${suffixe}`
      const { q, webp } = await encoder(await source(vue, suffixe))
      const fichier = join(IMAGES, `${nom}.webp`)
      writeFileSync(fichier, webp)
      const { width, height } = await sharp(fichier).metadata()
      const rendu = rendus[vue === 'projets' ? `accueil${suffixe}` : nom]
      mesures[nom] = {
        taille: [width, height],
        octets: statSync(fichier).size,
        qualite: q,
        ambre_pct: +(100 * (await partAmbre(fichier))).toFixed(2),
        camera: rendu?.camera ?? null,
        focale_rendu: rendu?.focale_rendu ?? null,
      }
      journal(nom, `${(mesures[nom].octets / 1024).toFixed(1)} Ko`, `q${q}`, `ambre ${mesures[nom].ambre_pct} %`)
    }
  }
  writeFileSync(join(DOSSIER, 'mesures.json'), JSON.stringify(mesures, null, 2) + '\n')

  const T = (nom, h) => tuile(join(IMAGES, `${nom}.webp`), h, `${nom} · ${(mesures[nom].octets / 1024).toFixed(0)} Ko`)
  const ordinateur = await Promise.all(VUES.map((v) => T(v, 270)))
  const mobile = await Promise.all(VUES.map((v) => T(`${v}-mobile`, 420)))
  await rangees([ordinateur.slice(0, 3), ordinateur.slice(3), mobile], join(DOSSIER, 'planche.webp'))
  journal('planche :', join(DOSSIER, 'planche.webp'))
}

main().catch((e) => {
  erreur(e.stack ?? String(e))
  process.exit(1)
})
