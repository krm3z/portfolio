// Phase 02 · étape G : captures de la visionneuse de l'avatar (Playwright).
//
// - 8 angles (tous les 45°) pour avatar.glb et avatar-coat.glb, 4 pour coat.glb, à 1440 × 900 et
//   390 × 844 → making-of/phase-02/angles/ (WebP) et une planche par modèle ;
// - une vidéo de 10 s par clip (1280 × 800, webm) → making-of/phase-02/videos/ ;
// - images par seconde mesurées dans un navigateur affiché (carte graphique), nom du moteur WebGL ;
// - toute erreur de console, erreur de script ou requête échouée est relevée.
//
// Usage (depuis la racine) : node scripts/avatar-captures.mjs [--sans-videos]

import { execFileSync } from 'node:child_process'
import { existsSync, mkdirSync, readdirSync, renameSync, rmSync, writeFileSync } from 'node:fs'
import { homedir } from 'node:os'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

import { chromium } from 'playwright'
import sharp from 'sharp'

import { erreur, journal } from './lib/journal.mjs'
import { demarrerServeur } from './lib/serveur.mjs'

const RACINE = join(dirname(fileURLToPath(import.meta.url)), '..')
const PHASE = join(RACINE, 'making-of', 'phase-02')
const CAPTURES = join(PHASE, 'angles') // « captures/ » est ignoré par Git (règle de la phase 00)
const VIDEOS = join(PHASE, 'videos')
const FORMATS = [
  { nom: '1440', largeur: 1440, hauteur: 900 },
  { nom: '390', largeur: 390, hauteur: 844 },
]
const MODELES = {
  avatar: { angles: 8, clips: ['idle', 'wave', 'standToSit', 'sitIdle', 'typing', 'sitToType', 'typeToSit', 'walk', 'waveSeated'] },
  'avatar-coat': { angles: 8, clips: ['walk', 'idle'] },
  coat: { angles: 4, clips: [] },
}
const DUREE_VIDEO = 10_000
const ARGS = ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--force-color-profile=srgb']

function surveiller(page, nom, problemes) {
  page.on('console', (m) => { if (m.type() === 'error') problemes.push(`${nom} · console : ${m.text()}`) })
  page.on('pageerror', (e) => problemes.push(`${nom} · script : ${e.message}`))
  page.on('requestfailed', (r) => problemes.push(`${nom} · requête : ${r.url()} (${r.failure()?.errorText})`))
}

async function attendrePret(page) {
  await page.waitForFunction(() => window.__visionneuse?.pret || window.__visionneuse?.erreur, null, { timeout: 120_000 })
  const v = await page.evaluate(() => window.__visionneuse)
  if (v.erreur) throw new Error(v.erreur)
  return v
}

async function capturerAngles(navigateur, base, problemes) {
  mkdirSync(CAPTURES, { recursive: true })
  const fichiers = {}
  for (const [modele, { angles }] of Object.entries(MODELES)) {
    for (const format of FORMATS) {
      const contexte = await navigateur.newContext({ viewport: { width: format.largeur, height: format.hauteur }, deviceScaleFactor: 1 })
      try {
        const page = await contexte.newPage()
        surveiller(page, `${modele} ${format.nom}`, problemes)
        for (let k = 0; k < angles; k += 1) {
          const angle = (360 / angles) * k
          const clip = modele === 'coat' ? '' : '&clip=idle&t=1'
          await page.goto(`${base}dev/avatar-viewer.html?capture=1&modele=${modele}${clip}&angle=${angle}`)
          await attendrePret(page)
          const png = await page.screenshot({ type: 'png' })
          const chemin = join(CAPTURES, `${modele}-${String(angle).padStart(3, '0')}-${format.nom}.webp`)
          await sharp(png).webp({ quality: 82 }).toFile(chemin)
          ;(fichiers[`${modele}-${format.nom}`] ??= []).push(chemin)
        }
      } finally {
        await contexte.close()
      }
    }
  }
  return fichiers
}

/** Planche des angles d'un modèle (format ordinateur), pour la livraison. */
async function planche(fichiers, modele) {
  const liste = fichiers[`${modele}-1440`]
  const l = 480
  const h = 300
  const colonnes = 4
  const lignes = Math.ceil(liste.length / colonnes)
  const vignettes = await Promise.all(liste.map((f) => sharp(f).resize(l, h).toBuffer()))
  const sortie = join(PHASE, `v9-angles-${modele}.webp`)
  await sharp({ create: { width: l * colonnes, height: h * lignes, channels: 3, background: '#0E0F11' } })
    .composite(vignettes.map((input, i) => ({ input, left: (i % colonnes) * l, top: Math.floor(i / colonnes) * h })))
    .webp({ quality: 82 })
    .toFile(sortie)
  return sortie
}

/** Suivi de la souris : regard fixé au centre, en haut à droite, en bas à gauche (caméra en buste). */
async function capturerRegards(navigateur, base, problemes) {
  const regards = { centre: '0,0', 'haut-droite': '1,0.6', 'bas-gauche': '-1,-0.6' }
  const contexte = await navigateur.newContext({ viewport: { width: 960, height: 720 } })
  const vignettes = []
  try {
    const page = await contexte.newPage()
    surveiller(page, 'suivi', problemes)
    for (const [nom, regard] of Object.entries(regards)) {
      await page.goto(`${base}dev/avatar-viewer.html?capture=1&modele=avatar&clip=idle&t=1&angle=0&buste=1&regard=${regard}`)
      await attendrePret(page)
      vignettes.push({ nom, png: await page.screenshot({ type: 'png' }) })
    }
  } finally {
    await contexte.close()
  }
  const l = 480
  const h = 360
  const sortie = join(PHASE, 'v9-suivi-souris.webp')
  const images = await Promise.all(vignettes.map((v) => sharp(v.png).resize(l, h).toBuffer()))
  await sharp({ create: { width: l * images.length, height: h, channels: 3, background: '#0E0F11' } })
    .composite(images.map((input, i) => ({ input, left: i * l, top: 0 })))
    .webp({ quality: 82 })
    .toFile(sortie)
  return sortie
}

/** VP9 à qualité constante (crf 42) : la vidéo brute de Playwright pèse 10 fois plus. Sans ffmpeg : copie brute. */
function reencoder(source, cible) {
  const dossier = join(homedir(), 'AppData', 'Local', 'ms-playwright')
  const ffmpeg = existsSync(dossier)
    ? readdirSync(dossier).filter((d) => d.startsWith('ffmpeg')).map((d) => join(dossier, d, 'ffmpeg-win64.exe')).find(existsSync)
    : null
  if (!ffmpeg) {
    renameSync(source, cible)
    return
  }
  execFileSync(ffmpeg, ['-hide_banner', '-loglevel', 'error', '-y', '-i', source, '-c:v', 'libvpx-vp9', '-crf', '42', '-b:v', '0', '-an', '-row-mt', '1', cible])
}

async function filmerClips(navigateur, base, problemes) {
  rmSync(VIDEOS, { recursive: true, force: true })
  mkdirSync(VIDEOS, { recursive: true })
  const brut = join(VIDEOS, 'brut')
  const sorties = []
  for (const [modele, { clips }] of Object.entries(MODELES)) {
    for (const clip of clips) {
      const contexte = await navigateur.newContext({
        viewport: { width: 1280, height: 800 },
        recordVideo: { dir: brut, size: { width: 1280, height: 800 } },
      })
      let video
      try {
        const page = await contexte.newPage()
        surveiller(page, `${modele} ${clip} (vidéo)`, problemes)
        await page.goto(`${base}dev/avatar-viewer.html?capture=1&modele=${modele}&clip=${clip}&angle=35`)
        await attendrePret(page)
        await page.waitForTimeout(DUREE_VIDEO)
        video = page.video()
      } finally {
        await contexte.close()
      }
      const chemin = join(VIDEOS, `${modele}-${clip}.webm`)
      reencoder(await video.path(), chemin)
      sorties.push(chemin)
    }
  }
  rmSync(brut, { recursive: true, force: true })
  return sorties
}

/** Images par seconde dans un navigateur affiché, donc avec la carte graphique. */
async function mesurerFps(base, problemes) {
  // Navigateur affiché (carte graphique) ; sinon sans fenêtre, et le nom du moteur dit si le rendu est logiciel
  const navigateur = await chromium.launch({ headless: false, args: ARGS }).catch((e) => {
    erreur(`Navigateur affiché impossible (${e.message.split('\n')[0]}) : mesure sans fenêtre, voir le nom du moteur`)
    return chromium.launch({ args: ARGS })
  })
  const mesures = {}
  for (const modele of ['avatar', 'avatar-coat']) {
    const page = await navigateur.newPage({ viewport: { width: 1440, height: 900 } })
    surveiller(page, `${modele} (fps)`, problemes)
    await page.goto(`${base}dev/avatar-viewer.html?modele=${modele}&clip=walk`)
    await page.waitForFunction(() => window.__visionneuse?.pret, null, { timeout: 120_000 })
    await page.waitForTimeout(6000)
    mesures[modele] = await page.evaluate(() => ({
      fps: Number(document.getElementById('fps').textContent),
      triangles: document.getElementById('triangles').textContent,
      appels: Number(document.getElementById('appels').textContent),
      moteur: window.__visionneuse.moteur,
    }))
    await page.close()
  }
  await navigateur.close()
  return mesures
}

async function main() {
  const sansVideos = process.argv.includes('--sans-videos')
  const serveur = await demarrerServeur(RACINE, 4321)
  const problemes = []
  const navigateur = await chromium.launch({ args: ARGS })
  try {
    const fichiers = await capturerAngles(navigateur, serveur.url, problemes)
    const planches = [await planche(fichiers, 'avatar'), await planche(fichiers, 'avatar-coat'),
      await capturerRegards(navigateur, serveur.url, problemes)]
    const videos = sansVideos ? [] : await filmerClips(navigateur, serveur.url, problemes)
    const fps = await mesurerFps(serveur.url, problemes)
    const bilan = { captures: Object.values(fichiers).flat().length, planches, videos: videos.length, fps, problemes }
    mkdirSync(join(PHASE, 'brut'), { recursive: true }) // dossier hors Git : absent d'un clone neuf
    writeFileSync(join(PHASE, 'brut', 'captures-bilan.json'), `${JSON.stringify(bilan, null, 2)}\n`)
    journal(`Captures : ${bilan.captures} · vidéos : ${bilan.videos} · images/s : ${JSON.stringify(fps)}`)
    if (problemes.length) {
      erreur(`Problèmes relevés (${problemes.length}) :\n${problemes.join('\n')}`)
      process.exitCode = 1
    }
  } finally {
    await navigateur.close()
    await serveur.fermer()
  }
}

main().catch((e) => {
  erreur(e.stack ?? String(e))
  process.exitCode = 1
})
