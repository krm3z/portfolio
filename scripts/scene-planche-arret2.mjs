// Phase 03 · arrêt 2 : rendus Cycles (brut/ → WebP), mesure du visage, planche de l'arrêt 2.
// Entrées : making-of/phase-03/arret2/brut/*.png et rendus.json (scripts/scene/rendus_arret2.py),
//           comparaison-formats.webp et visionneuse/*.webp (scripts de la tranche de l'étape F, remplacés à l'étape J).
// Visage : luminance relative moyenne (WCAG) d'une fenêtre de 4 % de la hauteur autour du centre du visage,
//          comparée à celle de l'image entière et au mur juste à côté.
// Usage : node scripts/scene-planche-arret2.mjs
import { readFileSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

import sharp from 'sharp'

import { erreur, journal } from './lib/journal.mjs'
import { planche, tuile } from './lib/planche.mjs'

const RACINE = join(dirname(fileURLToPath(import.meta.url)), '..')
const DOSSIER = join(RACINE, 'making-of', 'phase-03', 'arret2')
const lin = (c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4)

async function luminance(fichier, zone) {
  const { data, info } = await sharp(fichier).extract(zone).removeAlpha().raw().toBuffer({ resolveWithObject: true })
  let somme = 0
  for (let i = 0; i < info.width * info.height; i++) {
    somme += 0.2126 * lin(data[3 * i] / 255) + 0.7152 * lin(data[3 * i + 1] / 255) + 0.0722 * lin(data[3 * i + 2] / 255)
  }
  return somme / (info.width * info.height)
}

async function mesurerVisages(rendus) {
  const mesures = {}
  for (const [nom, r] of Object.entries(rendus)) {
    if (!r.visage_px) continue
    const [L, H] = r.taille
    const c = Math.round(H * 0.04)
    const fichier = join(DOSSIER, 'brut', `${nom}.png`)
    const visage = await luminance(fichier, { left: r.visage_px[0] - c, top: r.visage_px[1] - c, width: 2 * c, height: 2 * c })
    const image = await luminance(fichier, { left: 0, top: 0, width: L, height: H })
    mesures[nom] = { visage: +visage.toFixed(4), image: +image.toFixed(4), rapport_visage_image: +(visage / image).toFixed(2) }
  }
  return mesures
}

async function main() {
  const rendus = JSON.parse(readFileSync(join(DOSSIER, 'brut', 'rendus.json'), 'utf8'))
  for (const nom of Object.keys(rendus)) {
    await sharp(join(DOSSIER, 'brut', `${nom}.png`)).webp({ quality: 90 }).toFile(join(DOSSIER, `${nom}.webp`))
  }
  const visages = await mesurerVisages(rendus)
  writeFileSync(join(DOSSIER, 'visages.json'), JSON.stringify(visages, null, 2) + '\n')
  journal(JSON.stringify(visages))

  const T = (nom, h, titre) => tuile(join(DOSSIER, `${nom}.webp`), h, titre)
  await planche([
    await T('nuit-accueil', 450, 'ACCUEIL · nuit, lampe + écran'),
    await T('nuit-accueil-mobile', 450, 'ACCUEIL mobile'),
    await T('nuit-apropos', 450, 'À PROPOS'),
    await T('nuit-competences', 450, 'COMPÉTENCES · dashboard NASA ambre'),
    await T('nuit-contact', 450, 'CONTACT A'),
    await T('nuit-contact-mobile', 450, 'CONTACT A mobile (plus près)'),
    await T('nuit-arrivee', 450, 'ARRIVÉE · vitre ambre'),
    await T('nuit-arrivee-mobile', 450, 'ARRIVÉE mobile (+30 %)'),
    await T('nuit-genese', 450, 'GENÈSE · pied droit de la façade'),
  ], join(DOSSIER, 'planche-lumiere.webp'), 2400)
  const V = (nom, h, titre) => tuile(join(DOSSIER, 'visionneuse', `${nom}.webp`), h, titre)
  await planche([
    await tuile(join(DOSSIER, 'comparaison-formats.webp'), 300, 'Noirs de l’atlas, niveaux × 4'),
    await V('bureau-uastc-nuit-bureau', 360, 'Visionneuse · bureau UASTC'),
    await V('bureau-webp-nuit-bureau', 360, 'Visionneuse · bureau WebP'),
    await V('terrain-nuit-bureau', 360, 'Terrain · nuit'),
    await V('terrain-heure-bleue-bureau', 360, 'Terrain · heure bleue'),
    await V('terrain-jour-bureau', 360, 'Terrain · jour'),
    await V('bureau-uastc-nuit-mobile', 360, '390 × 844'),
  ], join(DOSSIER, 'planche-tranche.webp'), 2400)
}

main().catch((e) => {
  erreur(e)
  process.exit(1)
})
