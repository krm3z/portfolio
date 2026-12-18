// Phase 03 · fin de l'étape G : rendus Cycles de l'extérieur détaillé (brut/ → WebP) et planche de l'arrêt.
// Entrées : making-of/phase-03/etape-g/brut/*.png et rendus.json (scripts/scene/rendus_g.py).
// Usage : node scripts/scene-planche-etape-g.mjs
import { readFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

import sharp from 'sharp'

import { erreur, journal } from './lib/journal.mjs'
import { planche, tuile } from './lib/planche.mjs'

const RACINE = join(dirname(fileURLToPath(import.meta.url)), '..')
const DOSSIER = join(RACINE, 'making-of', 'phase-03', 'etape-g')

const TITRES = {
  'g-genese': 'GENÈSE · 1440 × 900',
  'g-arrivee': 'ARRIVÉE · 1440 × 900',
  'g-arrivee-mobile': 'ARRIVÉE mobile',
  'g-facade': 'Façade et perron · gros plan (caméra de rendu)',
}

async function main() {
  const rendus = JSON.parse(readFileSync(join(DOSSIER, 'brut', 'rendus.json'), 'utf8'))
  for (const nom of Object.keys(rendus)) {
    await sharp(join(DOSSIER, 'brut', `${nom}.png`)).webp({ quality: 90 }).toFile(join(DOSSIER, `${nom}.webp`))
  }
  const T = (nom, h) => tuile(join(DOSSIER, `${nom}.webp`), h, TITRES[nom])
  const fichier = join(DOSSIER, 'planche-etape-g.webp')
  await planche([await T('g-genese', 560), await T('g-arrivee', 560), await T('g-facade', 560), await T('g-arrivee-mobile', 560)], fichier, 1820)
  journal(`planche : ${fichier}`)
}

main().catch((e) => {
  erreur(e)
  process.exit(1)
})
