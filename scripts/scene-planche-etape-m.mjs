// Phase 03 · étape M : planches avant / après des modèles adoptés.
// Avant : le site validé après l'étape L (etape-m/avant/, capturé avant la reconstruction). Après : les modèles adoptés
// (etape-m/apres/ : variante ordinateur à 1 440 × 900 ; etape-m/apres-mobile/ : variante mobile à 390 × 844).
// Plus deux contrôles demandés par Kerem : la neige en 1 024 px contre le test L2 en 2 048 px (etape-l2/apres/), et la
// pierre de la cheminée (atlas de 1 024 px) contre le site validé.
// Sorties : making-of/phase-03/etape-m/planche-bureau.webp, planche-mobile.webp, planche-neige-pierre.webp.
// Usage : node scripts/scene-planche-etape-m.mjs (après les captures de la visionneuse)
import { rm } from 'node:fs/promises'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

import sharp from 'sharp'

import { erreur, journal } from './lib/journal.mjs'
import { rangees, tuile } from './lib/planche.mjs'

const RACINE = join(dirname(fileURLToPath(import.meta.url)), '..')
const PHASE = join(RACINE, 'making-of', 'phase-03')
const ETAPE = join(PHASE, 'etape-m')
const HAUTEUR_BUREAU = 450
const HAUTEUR_DETAIL = 400
const VUES = [['arrivee', 'ARRIVÉE'], ['accueil', 'ACCUEIL'], ['competences', 'COMPÉTENCES'], ['contact', 'CONTACT']]
// Cadres des contrôles, en pixels des captures de 1 440 × 900 (mêmes cadres que la planche de l'étape L2)
const NEIGE = { left: 200, top: 500, width: 700, height: 400 }
const PIERRE = { left: 1000, top: 0, width: 440, height: 420 }

const temporaires = []
const capture = (dossier, nom) => join(ETAPE, dossier, `${nom}.webp`)

/** Recadrage d'une capture dans un PNG temporaire (effacé à la fin). */
async function recadrer(fichier, cadre, nom) {
  const sortie = join(ETAPE, `.${nom}.png`)
  await sharp(fichier).extract(cadre).png().toFile(sortie)
  temporaires.push(sortie)
  return sortie
}

async function plancheBureau() {
  const lignes = []
  for (const [vue, titre] of VUES) {
    lignes.push([await tuile(capture('avant', `${vue}-bureau`), HAUTEUR_BUREAU, `${titre} · site validé (après L)`),
      await tuile(capture('apres', `${vue}-bureau`), HAUTEUR_BUREAU, `${titre} · modèles adoptés (ordinateur)`)])
  }
  await rangees(lignes, join(ETAPE, 'planche-bureau.webp'))
}

async function plancheMobile() {
  const lignes = [[], []]
  for (const [i, [vue, titre]] of VUES.entries()) {
    lignes[i < 2 ? 0 : 1].push(await tuile(capture('avant', `${vue}-mobile`), 2 * HAUTEUR_BUREAU, `${titre} · validé`),
      await tuile(capture('apres-mobile', `${vue}-mobile`), 2 * HAUTEUR_BUREAU, 'variante mobile'))
  }
  await rangees(lignes, join(ETAPE, 'planche-mobile.webp'))
}

async function plancheControles() {
  const neige = [
    ['validé (sans détail)', capture('avant', 'arrivee-bureau')],
    ['test L2, neige 2 048 px', join(PHASE, 'etape-l2', 'apres', 'arrivee-bureau.webp')],
    ['adopté, neige 1 024 px', capture('apres', 'arrivee-bureau')],
  ]
  const pierre = [
    ['validé, atlas 2 048 px partagé', capture('avant', 'accueil-bureau')],
    ['adopté, atlas de la pierre 1 024 px', capture('apres', 'accueil-bureau')],
  ]
  const ligneNeige = []
  for (const [i, [legende, fichier]] of neige.entries()) {
    ligneNeige.push(await tuile(await recadrer(fichier, NEIGE, `neige-${i}`), HAUTEUR_DETAIL, `neige ARRIVÉE · ${legende}`))
  }
  const lignePierre = []
  for (const [i, [legende, fichier]] of pierre.entries()) {
    lignePierre.push(await tuile(await recadrer(fichier, PIERRE, `pierre-${i}`), HAUTEUR_DETAIL, `pierre ACCUEIL · ${legende}`))
  }
  await rangees([ligneNeige, lignePierre], join(ETAPE, 'planche-neige-pierre.webp'))
}

async function main() {
  try {
    await plancheBureau()
    await plancheMobile()
    await plancheControles()
    journal('planches : etape-m/planche-bureau.webp, planche-mobile.webp, planche-neige-pierre.webp')
  } finally {
    await Promise.all(temporaires.map((f) => rm(f, { force: true })))
  }
}

main().catch((e) => {
  erreur(e)
  process.exitCode = 1 // une erreur ne doit pas passer pour une réussite
})
