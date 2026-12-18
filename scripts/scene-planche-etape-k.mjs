// Phase 03 · fin de l'étape K : planches des captures de la visionneuse (extérieur, intérieur, sphère de contrôle),
// et la même caméra rendue par Blender (rendus validés des étapes G et H) à côté de la visionneuse.
// Entrées : making-of/phase-03/etape-k/visionneuse/*.webp et sphere.json (scripts/scene-visionneuse-captures.mjs) ;
// making-of/phase-03/etape-h/*.webp (rendus Blender).
// Sorties : making-of/phase-03/etape-k/planche-exterieur.webp, planche-interieur.webp, planche-sphere.webp,
// planche-blender-visionneuse.webp.
// Usage : node scripts/scene-planche-etape-k.mjs
import { readFileSync } from 'node:fs'
import { rm } from 'node:fs/promises'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

import sharp from 'sharp'

import { erreur, journal } from './lib/journal.mjs'
import { planche, tuile } from './lib/planche.mjs'

const RACINE = join(dirname(fileURLToPath(import.meta.url)), '..')
const DOSSIER = join(RACINE, 'making-of', 'phase-03', 'etape-k')
const CAPTURES = join(DOSSIER, 'visionneuse')
const HAUTEUR_BUREAU = 450
const LARGEUR_MAX = 2400
// Sphère dans les captures de 1 440 × 900 : carré centré sur elle (cadrage VUE_SPHERE de la visionneuse)
const CADRE_SPHERE = { left: 420, top: 150, width: 600, height: 600 }

const RENDUS = join(RACINE, 'making-of', 'phase-03', 'etape-h')
const capture = (nom) => join(CAPTURES, `${nom}.webp`)
const pct = (v) => `${v >= 0 ? '+' : ''}${(100 * v).toFixed(1).replace('.', ',')} %`

async function tuiles(liste) {
  return Promise.all(liste.map(([nom, titre, mobile]) => tuile(capture(nom), mobile ? 2 * HAUTEUR_BUREAU : HAUTEUR_BUREAU, titre)))
}

async function planchesScenes() {
  await planche(await tuiles([
    ['large-bureau', 'LARGE · nuit tombée · 1440 × 900'], ['arrivee-bureau', 'ARRIVÉE · nuit tombée'],
    ['genese-bureau', 'GENÈSE · nuit tombée'], ['genese-filaire-bureau', 'GENÈSE · filaire et points (jour)'],
    ['large-jour-bureau', 'LARGE · jour'], ['large-heure-bleue-bureau', 'LARGE · heure bleue'],
    ['arrivee-chemin-bureau', 'ARRIVÉE · chemin de l’avatar'],
    ['large-mobile', 'LARGE · 390 × 844', true], ['arrivee-mobile', 'ARRIVÉE · mobile', true], ['genese-mobile', 'GENÈSE · mobile', true],
  ]), join(DOSSIER, 'planche-exterieur.webp'), LARGEUR_MAX)
  await planche(await tuiles([
    ['accueil-bureau', 'ACCUEIL · nuit tombée · 1440 × 900'], ['apropos-bureau', 'À PROPOS'],
    ['competences-bureau', 'COMPÉTENCES · frappe, chaise à -90°'], ['contact-bureau', 'CONTACT'],
    ['accueil-mobile', 'ACCUEIL · 390 × 844', true], ['apropos-mobile', 'À PROPOS · mobile', true],
    ['competences-mobile', 'COMPÉTENCES · mobile', true], ['contact-mobile', 'CONTACT · mobile', true],
  ]), join(DOSSIER, 'planche-interieur.webp'), LARGEUR_MAX)
}

/** Rendu Blender validé, puis la visionneuse, pour chaque caméra (bureau puis mobile). */
async function plancheBlenderVisionneuse() {
  const paires = [['g-arrivee', 'arrivee', 'ARRIVÉE'], ['h-accueil', 'accueil', 'ACCUEIL'], ['h-competences', 'competences', 'COMPÉTENCES'], ['h-contact', 'contact', 'CONTACT']]
  const liste = []
  for (const [rendu, vue, titre] of paires) {
    liste.push(await tuile(join(RENDUS, `${rendu}.webp`), HAUTEUR_BUREAU, `${titre} · Blender (rendu validé)`))
    liste.push(await tuile(capture(`${vue}-bureau`), HAUTEUR_BUREAU, `${titre} · visionneuse`))
  }
  for (const [rendu, vue, titre] of paires) {
    liste.push(await tuile(join(RENDUS, `${rendu}-mobile.webp`), 2 * HAUTEUR_BUREAU, `${titre} mobile · Blender`))
    liste.push(await tuile(capture(`${vue}-mobile`), 2 * HAUTEUR_BUREAU, 'visionneuse'))
  }
  await planche(liste, join(DOSSIER, 'planche-blender-visionneuse.webp'), LARGEUR_MAX)
}

async function plancheSphere() {
  const mesure = JSON.parse(readFileSync(join(DOSSIER, 'sphere.json'), 'utf8'))
  const visible = mesure.lumieres_avec_part_visible_depuis_la_sphere
  const brute = mesure.lumieres_converties_sans_ombre
  const fichiers = []
  for (const nom of ['sphere-cuite-bureau', 'sphere-code-bureau']) {
    const sortie = join(DOSSIER, `.${nom}.png`) // recadrage temporaire, effacé à la fin
    await sharp(capture(nom)).extract(CADRE_SPHERE).png().toFile(sortie)
    fichiers.push(sortie)
  }
  await planche([
    await tuile(fichiers[0], 600, 'SPHÈRE CUITE (Cycles, 8 bits)'),
    await tuile(fichiers[1], 600, `SPHÈRE DU CODE · ${pct(visible.sphere.ecart)} (sans tenir compte des ombres : ${pct(brute.sphere.ecart)})`),
  ], join(DOSSIER, 'planche-sphere.webp'), LARGEUR_MAX)
  return fichiers
}

async function main() {
  await planchesScenes()
  await plancheBlenderVisionneuse()
  const temporaires = await plancheSphere()
  await Promise.all(temporaires.map((f) => rm(f)))
  journal('planches : planche-exterieur.webp, planche-interieur.webp, planche-sphere.webp, planche-blender-visionneuse.webp')
}

main().catch(erreur)
