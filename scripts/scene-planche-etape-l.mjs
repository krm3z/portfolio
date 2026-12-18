// Phase 03 · étapes L et L2 : planches avant / après.
// L : fin de l'étape K (making-of/phase-03/etape-k/visionneuse/) contre la fin de l'étape L (etape-l/final/), plus la
//     sphère de contrôle cuite avant et après la réparation des bords d'îlots (etape-l/c/).
// L2 : le site validé après L (etape-l2/avant/) contre le test de réalisme (etape-l2/apres/, ?modeles=test-l2), images
//      entières et détails agrandis (rochers, sapin, neige ; pierre, âtre, bibliothèque), et la version mobile du test
//      (etape-l2/apres-mobile/, ?modeles=test-l2-mobile : textures réduites) à 390 × 844.
// Sorties : making-of/phase-03/etape-l/planche-avant-apres.webp, planche-sphere.webp ;
//           making-of/phase-03/etape-l2/planche-arrivee.webp, planche-accueil.webp.
// Usage : node scripts/scene-planche-etape-l.mjs (après scripts/scene-visionneuse-captures.mjs)
import { rm } from 'node:fs/promises'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

import sharp from 'sharp'

import { erreur, journal } from './lib/journal.mjs'
import { planche, rangees, tuile } from './lib/planche.mjs'

const RACINE = join(dirname(fileURLToPath(import.meta.url)), '..')
const PHASE = join(RACINE, 'making-of', 'phase-03')
const HAUTEUR_BUREAU = 450
const HAUTEUR_DETAIL = 420
const LARGEUR_MAX = 2400
// Sphère dans les captures de 1 440 × 900 : même cadre que la planche de l'étape K
const CADRE_SPHERE = { left: 420, top: 150, width: 600, height: 600 }
// Détails agrandis, en pixels des captures de 1 440 × 900 ; une rangée de la planche par tableau
const DETAILS = {
  arrivee: [
    [['rochers', 'affleurements de roche', { left: 0, top: 100, width: 600, height: 260 }]],
    [['sapin', 'sapins à droite de la cabane', { left: 1130, top: 100, width: 280, height: 300 }],
      ['neige', 'neige du premier plan', { left: 200, top: 500, width: 700, height: 400 }]],
  ],
  accueil: [
    [['pierre', 'pierre de la cheminée et tablette', { left: 1000, top: 0, width: 440, height: 420 }],
      ['atre', 'âtre éclairé par le feu', { left: 1000, top: 640, width: 440, height: 260 }]],
    [['bibliotheque', 'bibliothèque', { left: 0, top: 0, width: 600, height: 420 }]],
  ],
}

const temporaires = []

/** Recadrage d'une capture dans un PNG temporaire (effacé à la fin). */
async function recadrer(fichier, cadre, nom) {
  const sortie = join(PHASE, `.${nom}.png`)
  await sharp(fichier).extract(cadre).png().toFile(sortie)
  temporaires.push(sortie)
  return sortie
}

async function plancheL() {
  const avant = (nom) => join(PHASE, 'etape-k', 'visionneuse', `${nom}.webp`)
  const apres = (nom) => join(PHASE, 'etape-l', 'final', `${nom}.webp`)
  const lignes = []
  for (const [vue, titre] of [['competences', 'COMPÉTENCES'], ['accueil', 'ACCUEIL'], ['arrivee', 'ARRIVÉE']]) {
    lignes.push([await tuile(avant(`${vue}-bureau`), HAUTEUR_BUREAU, `${titre} · fin de K`),
      await tuile(apres(`${vue}-bureau`), HAUTEUR_BUREAU, `${titre} · fin de L`)])
  }
  const mobiles = []
  for (const [vue, titre] of [['competences', 'COMPÉTENCES'], ['arrivee', 'ARRIVÉE']]) {
    mobiles.push(await tuile(avant(`${vue}-mobile`), 2 * HAUTEUR_BUREAU, `${titre} mobile · K`))
    mobiles.push(await tuile(apres(`${vue}-mobile`), 2 * HAUTEUR_BUREAU, 'L'))
  }
  await rangees([...lignes, mobiles], join(PHASE, 'etape-l', 'planche-avant-apres.webp'))
  await planche([
    await tuile(await recadrer(avant('sphere-cuite-bureau'), CADRE_SPHERE, 'sphere-k'), 600, 'SPHÈRE CUITE · fin de K (bords d’îlots sombres)'),
    await tuile(await recadrer(join(PHASE, 'etape-l', 'c', 'sphere-cuite-bureau.webp'), CADRE_SPHERE, 'sphere-l'), 600, 'SPHÈRE CUITE · L (bords réparés)'),
  ], join(PHASE, 'etape-l', 'planche-sphere.webp'), LARGEUR_MAX)
}

async function plancheL2(vue, titre) {
  const capture = (etat, nom) => join(PHASE, 'etape-l2', etat, `${nom}.webp`)
  const lignes = [[
    await tuile(capture('avant', `${vue}-bureau`), HAUTEUR_BUREAU, `${titre} · site validé (après L)`),
    await tuile(capture('apres', `${vue}-bureau`), HAUTEUR_BUREAU, `${titre} · test L2`),
  ]]
  for (const rangee of DETAILS[vue]) {
    const ligne = []
    for (const [nom, legende, cadre] of rangee) {
      for (const etat of ['avant', 'apres']) {
        const fichier = await recadrer(capture(etat, `${vue}-bureau`), cadre, `${vue}-${nom}-${etat}`)
        ligne.push(await tuile(fichier, HAUTEUR_DETAIL, `${legende} · ${etat === 'avant' ? 'validé' : 'test L2'}`))
      }
    }
    lignes.push(ligne)
  }
  lignes.push([
    await tuile(capture('avant', `${vue}-mobile`), 2 * HAUTEUR_BUREAU, `${titre} mobile · validé`),
    await tuile(capture('apres', `${vue}-mobile`), 2 * HAUTEUR_BUREAU, 'test L2'),
    await tuile(capture('apres-mobile', `${vue}-mobile`), 2 * HAUTEUR_BUREAU, 'test L2, version mobile'),
  ])
  await rangees(lignes, join(PHASE, 'etape-l2', `planche-${vue}.webp`))
}

async function main() {
  try {
    await plancheL()
    await plancheL2('arrivee', 'ARRIVÉE')
    await plancheL2('accueil', 'ACCUEIL')
    journal('planches : etape-l/planche-avant-apres.webp, planche-sphere.webp ; etape-l2/planche-arrivee.webp, planche-accueil.webp')
  } finally {
    await Promise.all(temporaires.map((f) => rm(f, { force: true })))
  }
}

main().catch((e) => {
  erreur(e)
  process.exitCode = 1 // une erreur ne doit pas passer pour une réussite
})
