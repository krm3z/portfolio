// Phase 03 · étape K : captures de la visionneuse (dev/scene-viewer.html) sur le GPU, et mesure de la sphère de contrôle.
// - Nuit tombée : chaque caméra d'ancre, à 1440 × 900 (version bureau) et à 390 × 844 (version mobile).
// - Grand plan au jour et à l'heure bleue ; genèse (filaire et points) ; sphère cuite et sphère du code.
// - window.mesurerSphere() : écarts de luminance entre la sphère cuite et la sphère du code.
// Sortie : making-of/phase-03/etape-k/visionneuse/*.webp, mesures.json et ../sphere.json.
// Usage : node scripts/scene-visionneuse-captures.mjs   (après node scripts/scene-optimiser.mjs)
//         MESURE_SEULE=1 node scripts/scene-visionneuse-captures.mjs   (la sphère seulement)
//         CAPTURES_PLANS=competences,arrivee CAPTURES_SORTIE=making-of/phase-03/etape-l/apres node scripts/...
//           (étape L : quelques plans seulement, dans un autre dossier, sans la mesure de la sphère ;
//            CAPTURES_REQUETE=modeles=mobile ajoute des paramètres à l'adresse de la visionneuse, ici la variante
//            mobile des scènes ; CAPTURES_ECRANS=mobile ne fait que les captures à 390 × 844)
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

import { chromium } from 'playwright'
import sharp from 'sharp'

import { erreur, journal } from './lib/journal.mjs'
import { RACINE } from './lib/scene-glb.mjs'
import { demarrerServeur } from './lib/serveur.mjs'

const DOSSIER = join(RACINE, 'making-of', 'phase-03', 'etape-k')
const SORTIE = process.env.CAPTURES_SORTIE ? join(RACINE, process.env.CAPTURES_SORTIE) : join(DOSSIER, 'visionneuse')
const FILTRE = process.env.CAPTURES_PLANS?.split(',') // préfixes de noms de plans ; absent : tous les plans
const FILTRE_ECRANS = process.env.CAPTURES_ECRANS?.split(',') // bureau, mobile ; absent : les deux
const REQUETE_EN_PLUS = Object.fromEntries(new URLSearchParams(process.env.CAPTURES_REQUETE ?? ''))
const ARGS = ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--force-color-profile=srgb']
const ECRANS = { bureau: { width: 1440, height: 900, echelle: 1 }, mobile: { width: 390, height: 844, echelle: 2 } }
const ancres = JSON.parse(readFileSync(join(RACINE, 'blender', 'anchors.json'), 'utf8')).ancres
const cameras = Object.keys(ancres).filter((n) => ancres[n].camera)

// Pose de l'avatar par caméra : il tape pendant les compétences (chaise tournée vers le bureau), il fait coucou debout
// pour le contact (clip de ANCHOR_CONTACT), il est assis ailleurs
function posture(nom) {
  if (nom.startsWith('ANCHOR_CAM_COMPETENCES')) return { clip: 'typing', pivot: ancres.ANCHOR_SEAT.proprietes.rotation_frappe_deg }
  if (nom.startsWith('ANCHOR_CAM_CONTACT')) return { clip: ancres.ANCHOR_CONTACT.proprietes.clip }
  return {}
}

// Une capture par caméra d'ancre, de nuit, au format de son cadrage (les *_MOBILE à 390 × 844)
const PLANS = cameras.map((nom) => ({
  nom: nom.replace('ANCHOR_CAM_', '').toLowerCase().replace('_mobile', ''),
  ecran: nom.endsWith('_MOBILE') ? 'mobile' : 'bureau',
  requete: { camera: nom, t: 2, ...posture(nom) },
}))
PLANS.push(
  { nom: 'large-jour', ecran: 'bureau', requete: { camera: 'ANCHOR_CAM_LARGE', t: 0 } },
  { nom: 'large-heure-bleue', ecran: 'bureau', requete: { camera: 'ANCHOR_CAM_LARGE', t: 1 } },
  { nom: 'genese-filaire', ecran: 'bureau', requete: { camera: 'ANCHOR_CAM_GENESE', t: 0, genese: 1 } },
  { nom: 'arrivee-chemin', ecran: 'bureau', requete: { camera: 'ANCHOR_CAM_ARRIVEE', t: 2, chemin: 1 } },
  { nom: 'sphere-cuite', ecran: 'bureau', requete: { camera: 'SPHERE', t: 2, sphere: 'cuite' } },
  { nom: 'sphere-code', ecran: 'bureau', requete: { camera: 'SPHERE', t: 2, sphere: 'code' } },
)

async function main() {
  mkdirSync(SORTIE, { recursive: true })
  const serveur = await demarrerServeur(RACINE, 4323)
  const navigateur = await chromium.launch({ headless: false, args: ARGS }).catch(() => chromium.launch({ args: ARGS }))
  const mesures = {}
  try {
    for (const [nomEcran, ecran] of Object.entries(ECRANS).filter(([n]) => !FILTRE_ECRANS || FILTRE_ECRANS.includes(n))) {
      const contexte = await navigateur.newContext({ viewport: { width: ecran.width, height: ecran.height }, deviceScaleFactor: ecran.echelle })
      const page = await contexte.newPage()
      const erreurs = []
      page.on('pageerror', (e) => erreurs.push(e.message))
      page.on('console', (m) => { if (m.type() === 'error') erreurs.push(m.text()) })
      // MESURE_SEULE=1 : la sphère seulement, sans les captures
      const choisis = PLANS.filter((p) => p.ecran === nomEcran && !process.env.MESURE_SEULE && (!FILTRE || FILTRE.some((f) => p.nom.startsWith(f))))
      for (const plan of choisis) {
        const requete = new URLSearchParams({ capture: '1', ...plan.requete, ...REQUETE_EN_PLUS })
        await page.goto(`${serveur.url}dev/scene-viewer.html?${requete}`)
        await page.waitForFunction(() => document.body.dataset.pret === '1', null, { timeout: 90000 })
        await page.waitForTimeout(1500) // la mesure d'images/s se stabilise
        const nom = `${plan.nom}-${nomEcran}`
        await sharp(await page.screenshot({ type: 'png' })).webp({ quality: 88 }).toFile(join(SORTIE, `${nom}.webp`))
        mesures[nom] = await page.evaluate(() => Object.fromEntries(['appels', 'triangles', 'textures', 'ips'].map((id) => [id, document.getElementById(id).textContent])))
        journal(nom, JSON.stringify(mesures[nom]))
      }
      if (nomEcran === 'bureau' && !FILTRE) {
        if (process.env.MESURE_SEULE) {
          await page.goto(`${serveur.url}dev/scene-viewer.html?capture=1&camera=SPHERE`)
          await page.waitForFunction(() => document.body.dataset.pret === '1', null, { timeout: 90000 })
        }
        const sphere = await page.evaluate(() => window.mesurerSphere())
        writeFileSync(join(DOSSIER, 'sphere.json'), `${JSON.stringify(sphere, null, 2)}\n`)
        journal('sphère', JSON.stringify(sphere))
      }
      if (erreurs.length) throw new Error(`erreurs dans la page (${nomEcran}) : ${erreurs.join(' | ')}`)
      await contexte.close()
    }
  } finally {
    await navigateur.close()
    await serveur.fermer()
  }
  writeFileSync(join(SORTIE, 'mesures.json'), `${JSON.stringify(mesures, null, 2)}\n`)
}

main().catch((e) => {
  erreur(e)
  process.exit(1)
})
