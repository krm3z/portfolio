// Phase 03 · étape M : netteté des captures dans des zones fixes (mêmes zones que le rapport de l'étape L2).
// Netteté = moyenne du laplacien absolu (4 × pixel − ses quatre voisins) sur la luminance 8 bits de la zone : plus
// c'est haut, plus il y a de détail fin. On compare : le rendu de Blender (référence), le site validé après l'étape L,
// le test L2 et les modèles adoptés, ordinateur et mobile.
// Sortie : making-of/phase-03/etape-m/nettete.json (et le tableau dans la console).
// Usage : node scripts/scene-nettete.mjs (après les captures de etape-m/avant, apres et apres-mobile)
import { existsSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

import sharp from 'sharp'

import { erreur, journal } from './lib/journal.mjs'
import { RACINE } from './lib/scene-glb.mjs'

const PHASE = join(RACINE, 'making-of', 'phase-03')
const BUREAU = { width: 1440, height: 900 }
// Zones en pixels de 1 440 × 900 (ordinateur) ou en points de 390 × 844 (mobile, captures à l'échelle 2)
const ZONES = {
  bureau: {
    'ARRIVÉE, neige du premier plan': { vue: 'arrivee', cadre: { left: 200, top: 550, width: 700, height: 330 } },
    'ACCUEIL, pierre de la cheminée (haut)': { vue: 'accueil', cadre: { left: 1000, top: 0, width: 440, height: 120 } },
    'ACCUEIL, pierre de la cheminée (bas)': { vue: 'accueil', cadre: { left: 1080, top: 560, width: 360, height: 60 } },
    'ACCUEIL, âtre': { vue: 'accueil', cadre: { left: 1060, top: 790, width: 380, height: 40 } },
  },
  mobile: {
    'ARRIVÉE mobile, neige': { vue: 'arrivee', cadre: { left: 40, top: 560, width: 300, height: 250 } },
    'ACCUEIL mobile, pierre': { vue: 'accueil', cadre: { left: 215, top: 10, width: 170, height: 260 } },
  },
}
// Sources par écran : nom → fichier de la vue (null : pas de capture pour cette vue)
const SOURCES = {
  bureau: {
    blender: (vue) => join(PHASE, vue === 'arrivee' ? 'etape-g/g-arrivee.webp' : 'etape-h/h-accueil.webp'),
    valide: (vue) => join(PHASE, 'etape-m', 'avant', `${vue}-bureau.webp`),
    test_l2: (vue) => join(PHASE, 'etape-l2', 'apres', `${vue}-bureau.webp`),
    adopte: (vue) => join(PHASE, 'etape-m', 'apres', `${vue}-bureau.webp`),
  },
  mobile: {
    blender: (vue) => (vue === 'accueil' ? join(PHASE, 'etape-h', 'h-accueil-mobile.webp') : null),
    valide: (vue) => join(PHASE, 'etape-m', 'avant', `${vue}-mobile.webp`),
    test_l2_mobile: (vue) => join(PHASE, 'etape-l2', 'apres-mobile', `${vue}-mobile.webp`),
    adopte: (vue) => join(PHASE, 'etape-m', 'apres-mobile', `${vue}-mobile.webp`),
  },
}

/** Moyenne du laplacien absolu dans un cadre (image ramenée d'abord à la taille de référence). */
async function nettete(fichier, cadre, taille) {
  const tampon = await sharp(fichier).resize(taille.width, taille.height).png().toBuffer()
  const { data, info } = await sharp(tampon).extract(cadre).greyscale().raw().toBuffer({ resolveWithObject: true })
  const [W, H] = [info.width, info.height]
  let somme = 0
  for (let y = 1; y < H - 1; y++) {
    for (let x = 1; x < W - 1; x++) {
      const i = y * W + x
      somme += Math.abs(4 * data[i] - data[i - 1] - data[i + 1] - data[i - W] - data[i + W])
    }
  }
  return Math.round((somme / ((W - 2) * (H - 2))) * 100) / 100
}

async function main() {
  const resultats = {}
  for (const [ecran, zones] of Object.entries(ZONES)) {
    for (const [zone, { vue, cadre }] of Object.entries(zones)) {
      // mobile : captures à l'échelle 2 (780 × 1 688) ; cadres donnés en points, multipliés par 2
      const reference = ecran === 'bureau' ? BUREAU : await sharp(SOURCES.mobile.valide(vue)).metadata()
      const k = ecran === 'bureau' ? 1 : reference.width / 390
      const c = Object.fromEntries(Object.entries(cadre).map(([cle, v]) => [cle, Math.round(v * k)]))
      resultats[zone] = {}
      for (const [nom, source] of Object.entries(SOURCES[ecran])) {
        const fichier = source(vue)
        if (fichier && existsSync(fichier)) resultats[zone][nom] = await nettete(fichier, c, { width: reference.width, height: reference.height })
      }
      journal(`${zone} : ${Object.entries(resultats[zone]).map(([n, v]) => `${n} ${v}`).join(' · ')}`)
    }
  }
  writeFileSync(join(PHASE, 'etape-m', 'nettete.json'), `${JSON.stringify(resultats, null, 2)}\n`)
}

main().catch((e) => {
  erreur(e)
  process.exitCode = 1 // une erreur ne doit pas passer pour une réussite
})
