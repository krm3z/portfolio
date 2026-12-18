// Phase 03 · fin de l'étape H : rendus Cycles de l'intérieur détaillé (brut/ → WebP), planches de l'arrêt,
// aperçu de l'atlas et mesure des traînées sur la vitre (avant / après).
// Entrées : making-of/phase-03/etape-h/brut/*.png et rendus.json (scripts/scene/rendus_h.py), brut/exterieur/
// (scripts/scene/rendus_g.py, sortie redirigée), blender/bake/cuisson-interieur-8.png, etape-g/g-facade.webp (avant).
// Usage : node scripts/scene-planche-etape-h.mjs
import { readFileSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

import sharp from 'sharp'

import { erreur, journal } from './lib/journal.mjs'
import { planche, tuile } from './lib/planche.mjs'

const RACINE = join(dirname(fileURLToPath(import.meta.url)), '..')
const DOSSIER = join(RACINE, 'making-of', 'phase-03', 'etape-h')
const BRUT = join(DOSSIER, 'brut')
const ATLAS = join(RACINE, 'blender', 'bake', 'cuisson-interieur-8.png')
const FACADE_AVANT = join(RACINE, 'making-of', 'phase-03', 'etape-g', 'g-facade.webp')
// Vitre du gros plan de la façade (1 440 × 900), au-dessus de l'avatar : planches du doublage et chevrons vus à travers
const VITRE = { left: 430, top: 40, width: 580, height: 330 }
// Traînées : écart-type du détail fin (luminance moins son flou gaussien de rayon 4 px), en niveaux sur 255, mesuré
// sur un carreau de vitre seul (sans montants ni mur, qui dominaient la mesure sur la zone VITRE)
const CARREAU = { left: 830, top: 330, width: 150, height: 290 }
const FLOU_TRAINEES = 4

const TITRES = {
  'h-accueil': 'ACCUEIL · 1440 × 900',
  'h-apropos': 'À PROPOS · 1440 × 900',
  'h-competences': 'COMPÉTENCES · 1440 × 900',
  'h-contact': 'CONTACT A · 1440 × 900',
  'h-accueil-mobile': 'ACCUEIL mobile',
  'h-apropos-mobile': 'À PROPOS mobile',
  'h-competences-mobile': 'COMPÉTENCES mobile',
  'h-contact-mobile': 'CONTACT A mobile',
  'g-facade': 'Façade et perron · après H',
  'g-arrivee': 'ARRIVÉE · après H',
  'g-arrivee-mobile': 'ARRIVÉE mobile · après H',
}

async function versWebp(source, cible) {
  await sharp(source).webp({ quality: 90 }).toFile(cible)
}

/** Écart-type du détail fin de la luminance dans une zone (les rayures de la vitre s'y voient). */
async function trainees(fichier, zone) {
  const base = sharp(fichier).extract(zone).greyscale()
  const net = await base.clone().raw().toBuffer()
  const flou = await base.clone().blur(FLOU_TRAINEES).raw().toBuffer()
  let somme = 0
  for (let i = 0; i < net.length; i++) somme += (net[i] - flou[i]) ** 2
  return +Math.sqrt(somme / net.length).toFixed(2)
}

async function main() {
  const rendus = JSON.parse(readFileSync(join(BRUT, 'rendus.json'), 'utf8'))
  const exterieurs = JSON.parse(readFileSync(join(BRUT, 'exterieur', 'rendus.json'), 'utf8'))
  for (const nom of Object.keys(rendus)) await versWebp(join(BRUT, `${nom}.png`), join(DOSSIER, `${nom}.webp`))
  for (const nom of Object.keys(exterieurs)) await versWebp(join(BRUT, 'exterieur', `${nom}.png`), join(DOSSIER, `${nom}.webp`))

  const T = (nom, h) => tuile(join(DOSSIER, `${nom}.webp`), h, TITRES[nom])
  const interieur = join(DOSSIER, 'planche-interieur.webp')
  await planche([
    await T('h-accueil', 450), await T('h-apropos', 450),
    await T('h-competences', 450), await T('h-contact', 450),
    await T('h-accueil-mobile', 520), await T('h-apropos-mobile', 520), await T('h-competences-mobile', 520), await T('h-contact-mobile', 520),
  ], interieur, 1460)

  // Vitre : même cadrage avant (fin de G) et après H, niveaux étirés × 3 pour voir les rayures
  const avant = join(BRUT, 'vitre-avant.png') // intermédiaires (hors Git)
  const apres = join(BRUT, 'vitre-apres.png')
  await sharp(FACADE_AVANT).extract(VITRE).linear(3, 0).png().toFile(avant)
  await sharp(join(DOSSIER, 'g-facade.webp')).extract(VITRE).linear(3, 0).png().toFile(apres)
  const mesure = { zone: CARREAU, flou_px: FLOU_TRAINEES, avant: await trainees(FACADE_AVANT, CARREAU), apres: await trainees(join(DOSSIER, 'g-facade.webp'), CARREAU) }
  const exterieur = join(DOSSIER, 'planche-exterieur.webp')
  await planche([
    await T('g-facade', 450), await T('g-arrivee', 450),
    await tuile(avant, 330, `Vitre avant (fin de G) · niveaux × 3 · traînées ${mesure.avant}`),
    await tuile(apres, 330, `Vitre après H · niveaux × 3 · traînées ${mesure.apres}`),
    await T('g-arrivee-mobile', 520),
  ], exterieur, 1460)

  // Aperçu de l'atlas (l'original est hors Git) : réduit à 1 024 px, niveaux étirés × 2,2 pour voir les noirs
  await sharp(ATLAS).resize(1024, 1024).linear(2.2, 0).webp({ quality: 88 }).toFile(join(DOSSIER, 'atlas-apercu.webp'))
  writeFileSync(join(DOSSIER, 'trainees.json'), `${JSON.stringify(mesure, null, 2)}\n`)
  journal(`planches : ${interieur} · ${exterieur} ; traînées avant ${mesure.avant} → après ${mesure.apres}`)
}

main().catch((e) => {
  erreur(e)
  process.exit(1)
})
