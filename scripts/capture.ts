// Captures du site (règle de travail n° 3) : Playwright + Chromium, GPU activé comme en phase 03.
//
//   npm run capture -- --phase 04 [--points loader-0,accueil] [--viewports desktop,mobile] [--video]
//                      [--reduced-motion] [--no-webgl] [--build] [--url http://localhost:3000] [--label essai]
//                      [--sans-interface]   (la 3D seule, pour la comparer à la visionneuse de la phase 03)
//                      [--poids]            (poids téléchargé au premier chargement, cache vide : poids-<écran>.json)
//
// Sans --url, le script sert le build de capture (.next-capture, NEXT_PUBLIC_OUTILS_CAPTURE=1) sur le port 3100 ;
// --build le refait d'abord. Ce build expose window.__portfolio (aller à un chapitre) et ?loader=42 (pilule figée).
// Sorties : making-of/phase-XX/captures/<label>/<point>-<écran>[-reduit][-sans-webgl].png, erreurs.json, vidéos.
import { spawn, spawnSync, type ChildProcess } from 'node:child_process'
import { existsSync, mkdirSync, renameSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { parseArgs } from 'node:util'

import { chromium, type Browser, type BrowserContext, type Page } from 'playwright'

import { enMio, mesurerPoidsPage } from './lib/poids-page'

const RACINE = process.cwd()
const PORT = 3100
const ARGS_GPU = ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--force-color-profile=srgb']
const ARGS_SANS_WEBGL = ['--disable-webgl', '--disable-3d-apis']

const ECRANS = {
  desktop: { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1, isMobile: false, hasTouch: false },
  mobile: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
} as const
type NomEcran = keyof typeof ECRANS

// Points de capture : un état du loader, un chapitre (éventuellement à une progression), ou une page.
const POINTS_PAR_DEFAUT = [
  'loader-0', 'loader-42', 'loader-100', 'loader-survol', 'entree-0', 'entree-50', 'entree-90',
  'accueil', 'apropos', 'competences', 'parcours', 'projets', 'stack', 'contact', 'page-projets', 'page-projet',
]
const CHAPITRES = ['entree', 'accueil', 'apropos', 'competences', 'parcours', 'projets', 'stack', 'contact']

const { values: options } = parseArgs({
  options: {
    phase: { type: 'string', default: '04' },
    points: { type: 'string' },
    viewports: { type: 'string', default: 'desktop,mobile' },
    video: { type: 'boolean', default: false },
    'reduced-motion': { type: 'boolean', default: false },
    'no-webgl': { type: 'boolean', default: false },
    build: { type: 'boolean', default: false },
    url: { type: 'string' },
    label: { type: 'string', default: 'courant' },
    langue: { type: 'string', default: 'fr' },
    'sans-interface': { type: 'boolean', default: false },
    poids: { type: 'boolean', default: false },
  },
})

const reduit = options['reduced-motion']
const sansWebgl = options['no-webgl']
const suffixe = `${reduit ? '-reduit' : ''}${sansWebgl ? '-sans-webgl' : ''}`
const sortie = join(RACINE, 'making-of', `phase-${options.phase}`, 'captures', options.label)
const prefixeLangue = options.langue === 'en' ? '/en' : ''

function attendre(ms: number): Promise<void> {
  return new Promise((r) => setTimeout(r, ms))
}

/** Build de capture dans .next-capture (le build normal reste intact). */
function construire(): void {
  console.log('capture : build de capture…')
  const r = spawnSync(process.execPath, ['node_modules/next/dist/bin/next', 'build'], {
    cwd: RACINE,
    stdio: 'inherit',
    env: { ...process.env, NEXT_PUBLIC_OUTILS_CAPTURE: '1', NEXT_DIST_DIR: '.next-capture' },
  })
  if (r.status !== 0) throw new Error('build de capture en échec')
}

async function demarrerServeur(): Promise<{ url: string; arret: () => void }> {
  if (options.url) return { url: options.url.replace(/\/$/, ''), arret: () => undefined }
  if (options.build || !existsSync(join(RACINE, '.next-capture', 'BUILD_ID'))) construire()
  const serveur: ChildProcess = spawn(process.execPath, ['node_modules/next/dist/bin/next', 'start', '-p', String(PORT)], {
    cwd: RACINE,
    stdio: 'ignore',
    env: { ...process.env, NEXT_PUBLIC_OUTILS_CAPTURE: '1', NEXT_DIST_DIR: '.next-capture' },
  })
  const url = `http://localhost:${PORT}`
  for (let i = 0; i < 100; i++) {
    try {
      if ((await fetch(url)).ok) return { url, arret: () => serveur.kill() }
    } catch {
      // pas encore prêt
    }
    await attendre(200)
  }
  serveur.kill()
  throw new Error(`le serveur ne répond pas sur ${url}`)
}

/** La scène est prête (ou absente sans 3D) et deux images sont passées : l'écran est stable. */
/** Scène prête (ou absente) ; avec `interieur`, attend aussi l'intérieur, chargé en arrière-plan après l'extérieur. */
async function attendreStable(page: Page, interieur = false): Promise<void> {
  await page.waitForFunction((avecInterieur) => {
    const d = document.documentElement.dataset
    if (d['3d'] === 'non') return true
    const etat = (window as { __portfolio?: { etat: () => { chargement: { scenes: { interieur: boolean } } } } }).__portfolio?.etat()
    return d.scene === 'prete' && (!avecInterieur || etat?.chargement.scenes.interieur === true)
  }, interieur, { timeout: 90_000 })
  await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))))
  await attendre(reduit ? 400 : 1200)
}

async function entrer(page: Page): Promise<void> {
  const bouton = page.locator('.pilule__bouton')
  await bouton.waitFor({ state: 'visible', timeout: 90_000 })
  await bouton.click()
  await page.waitForFunction(() => document.documentElement.dataset.etape === 'site')
}

async function capturerPoint(page: Page, url: string, point: string, fichier: string): Promise<void> {
  if (point.startsWith('loader-')) {
    const etat = point.slice('loader-'.length)
    const valeur = etat === 'survol' ? '100' : etat
    await page.goto(`${url}${prefixeLangue}/?loader=${valeur}`)
    await page.locator('.loader').waitFor()
    await page.evaluate(() => document.fonts.ready)
    if (Number(valeur) >= 100) await page.locator('.pilule__bouton').waitFor({ state: 'visible' })
    if (etat === 'survol') await page.locator('.pilule__bouton').hover()
    await attendre(700)
  } else if (point.startsWith('dev-')) {
    // visionneuses de développement (/dev/scene, /dev/avatar), présentes dans le build de capture
    await page.goto(`${url}/dev/${point.slice('dev-'.length)}`)
    await page.locator('canvas').waitFor({ timeout: 60_000 })
    await page.waitForLoadState('networkidle')
    await attendre(3000)
  } else if (point.startsWith('page-')) {
    const chemin = point === 'page-projets' ? '/projets' : point === 'page-projet' ? '/projets/nasa-data-pipeline' : '/making-of'
    await page.goto(`${url}${prefixeLangue}${chemin}`)
    await page.evaluate(() => document.fonts.ready)
    await attendre(400)
  } else {
    const [chapitre = '', pourcent] = point.split('-')
    if (!CHAPITRES.includes(chapitre)) throw new Error(`point inconnu : ${point}`)
    // Même page pour tous les chapitres : on n'entre qu'une fois.
    if (!page.url().startsWith(`${url}${prefixeLangue}/`) || page.url().includes('loader=') || page.url().includes('/projets')) {
      await page.goto(`${url}${prefixeLangue}/`)
      await entrer(page)
    }
    await page.evaluate(([c, p]) => {
      const outils = window.__portfolio
      if (!outils) throw new Error('window.__portfolio absent : build de capture requis')
      if (p === undefined) outils.goTo(c as never, true)
      else outils.progression(c as never, Number(p) / 100)
    }, [chapitre, pourcent] as const)
    await attendreStable(page, chapitre !== 'entree')
  }
  // Le curseur personnalisé reste à la dernière position de la souris : caché, sauf pour les états de survol.
  if (!point.endsWith('survol')) await page.addStyleTag({ content: '.curseur{visibility:hidden!important}' })
  if (options['sans-interface']) {
    await page.addStyleTag({ content: 'body *{visibility:hidden!important}.scene,.scene *{visibility:visible!important}' })
  }
  await page.screenshot({ path: fichier })
}

async function videoParcours(navigateur: Browser, url: string, nomEcran: NomEcran): Promise<void> {
  const ecran = ECRANS[nomEcran]
  const contexte = await navigateur.newContext({ ...ecran, reducedMotion: reduit ? 'reduce' : 'no-preference', recordVideo: { dir: sortie, size: ecran.viewport } })
  const page = await contexte.newPage()
  await page.goto(`${url}${prefixeLangue}/`)
  await entrer(page)
  await attendreStable(page)
  // Défilement à la molette, comme un visiteur : environ 20 s pour tout le site.
  const total = await page.evaluate(() => document.documentElement.scrollHeight - innerHeight)
  const pas = 120
  for (let y = 0; y < total; y += pas) {
    await page.mouse.wheel(0, pas)
    await attendre(Math.max(8, 20_000 / (total / pas)))
  }
  await attendre(1500)
  const video = page.video()
  await contexte.close()
  const chemin = await video?.path()
  if (chemin) renameSync(chemin, join(sortie, `parcours-${nomEcran}${suffixe}.webm`))
}

async function principal(): Promise<void> {
  mkdirSync(sortie, { recursive: true })
  const points = options.points?.split(',').filter(Boolean) ?? POINTS_PAR_DEFAUT
  const ecrans = options.viewports.split(',').filter((e): e is NomEcran => e in ECRANS)
  const serveur = await demarrerServeur()
  const args = sansWebgl ? [...ARGS_GPU, ...ARGS_SANS_WEBGL] : ARGS_GPU
  // Fenêtre visible d'abord (vrai GPU sous Windows), sans tête sinon.
  const navigateur = await chromium.launch({ headless: false, args }).catch(() => chromium.launch({ args }))
  const erreurs: Record<string, string[]> = {}
  // Mesures du rendu à chaque point (appels de dessin, triangles, textures, images par seconde) : window.__mesures.
  const mesures: Record<string, unknown> = {}
  try {
    for (const nomEcran of ecrans) {
      const contexte: BrowserContext = await navigateur.newContext({ ...ECRANS[nomEcran], reducedMotion: reduit ? 'reduce' : 'no-preference' })
      const page = await contexte.newPage()
      const liste: string[] = (erreurs[`${nomEcran}${suffixe}`] = [])
      page.on('pageerror', (e) => liste.push(`pageerror : ${e.message}`))
      page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') liste.push(`${m.type()} : ${m.text()}`) })
      for (const point of points) {
        const fichier = join(sortie, `${point}-${nomEcran}${suffixe}.png`)
        await capturerPoint(page, serveur.url, point, fichier)
        mesures[`${point}-${nomEcran}`] = await page.evaluate(() => {
          const m = (window as { __mesures?: object }).__mesures
          return m ? { ...m } : null
        })
        console.log(`capture : ${fichier.replace(RACINE, '.')}`)
      }
      await contexte.close()
      if (options.video) await videoParcours(navigateur, serveur.url, nomEcran)
      if (options.poids) {
        const bilan = await mesurerPoidsPage(navigateur, `${serveur.url}${prefixeLangue}/`, ECRANS[nomEcran])
        writeFileSync(join(sortie, `poids-${nomEcran}.json`), JSON.stringify(bilan, null, 2) + '\n')
        const ligne = (t: Record<string, number>) => Object.entries(t).map(([k, v]) => `${k} ${enMio(v)}`).join(' · ')
        console.log(`poids ${nomEcran}, bloquant : ${ligne(bilan.bloquant)}`)
        console.log(`poids ${nomEcran}, avant l'accueil : ${ligne(bilan.avantAccueil)}`)
      }
    }
  } finally {
    await navigateur.close()
    serveur.arret()
    writeFileSync(join(sortie, `erreurs${suffixe}.json`), JSON.stringify(erreurs, null, 2) + '\n')
    writeFileSync(join(sortie, `mesures${suffixe}.json`), JSON.stringify(mesures, null, 2) + '\n')
  }
  const nb = Object.values(erreurs).flat().length
  console.log(nb ? `capture : ${nb} message(s) de console, voir erreurs${suffixe}.json` : 'capture : console propre')
}

principal().catch((e: unknown) => {
  console.error(e)
  process.exit(1)
})
