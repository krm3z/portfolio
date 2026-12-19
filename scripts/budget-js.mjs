// Budget JavaScript (CLAUDE.md, section G) : JS initial hors three.js < 250 Ko gzip, three.js chargé après le loader.
//   npm run build && npm run budget:js
// Sert le build de production (.next), lit chaque page : les scripts de son HTML forment le JS initial. Chaque fichier
// est compressé en gzip (niveau 9) pour la mesure. Échec si le budget est dépassé, si un script initial contient
// three.js (WebGLRenderer), ou si les pages /dev répondent en production.
import { spawn } from 'node:child_process'
import { existsSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { gzipSync } from 'node:zlib'

import { erreur, journal } from './lib/journal.mjs'

const RACINE = join(dirname(fileURLToPath(import.meta.url)), '..')
const PORT = 3300
const BUDGET_KO = 250 // Ko = 1 000 octets
const PAGES = ['/', '/en', '/projets', '/projets/nasa-data-pipeline', '/making-of']
const PAGES_DEV = ['/dev/scene', '/dev/avatar']

function demarrer() {
  const next = join(RACINE, 'node_modules', 'next', 'dist', 'bin', 'next')
  const serveur = spawn(process.execPath, [next, 'start', '-p', String(PORT)], { cwd: RACINE, stdio: 'ignore' })
  return serveur
}

async function attendreServeur(url) {
  for (let i = 0; i < 100; i++) {
    try {
      await fetch(url)
      return
    } catch {
      await new Promise((r) => setTimeout(r, 300))
    }
  }
  throw new Error(`serveur injoignable : ${url}`)
}

/**
 * Scripts du HTML d'une page (src des balises <script>), sans doublon. Les scripts noModule (polyfills de Next pour
 * les très vieux navigateurs) sont exclus : les navigateurs modernes ne les téléchargent pas.
 */
function scriptsDuHtml(html) {
  const balises = [...html.matchAll(/<script[^>]*>/g)].map((m) => m[0]).filter((b) => !/\snomodule/i.test(b))
  return [...new Set(balises.map((b) => b.match(/src="([^"]+)"/)?.[1]).filter(Boolean))]
}

async function mesurer(base, chemin, cache) {
  const html = await (await fetch(base + chemin)).text()
  let total = 0
  const trois = []
  for (const src of scriptsDuHtml(html)) {
    if (!cache.has(src)) {
      const code = Buffer.from(await (await fetch(new URL(src, base))).arrayBuffer())
      cache.set(src, { gzip: gzipSync(code, { level: 9 }).length, three: code.includes('WebGLRenderer') })
    }
    const f = cache.get(src)
    total += f.gzip
    if (f.three) trois.push(src)
  }
  return { total, trois, nb: scriptsDuHtml(html).length }
}

async function principal() {
  if (!existsSync(join(RACINE, '.next', 'BUILD_ID'))) throw new Error('pas de build : lancer « npm run build » d’abord')
  const base = `http://localhost:${PORT}`
  const serveur = demarrer()
  let echec = false
  try {
    await attendreServeur(base)
    const cache = new Map()
    for (const chemin of PAGES) {
      const { total, trois, nb } = await mesurer(base, chemin, cache)
      const ko = total / 1000
      const ok = ko < BUDGET_KO && trois.length === 0
      echec ||= !ok
      journal(`${ok ? 'ok ' : 'ÉCHEC'} ${chemin.padEnd(30)} ${nb} scripts, ${ko.toFixed(1)} Ko gzip${trois.length ? ` · three.js dans ${trois.join(', ')}` : ''}`)
    }
    for (const chemin of PAGES_DEV) {
      const statut = (await fetch(base + chemin)).status
      echec ||= statut !== 404
      journal(`${statut === 404 ? 'ok ' : 'ÉCHEC'} ${chemin.padEnd(30)} statut ${statut} (introuvable en production)`)
    }
  } finally {
    serveur.kill()
  }
  if (echec) throw new Error(`budget JS : échec (limite ${BUDGET_KO} Ko gzip, three.js hors du JS initial)`)
  journal(`budget JS : respecté (moins de ${BUDGET_KO} Ko gzip par page, three.js chargé après)`)
}

principal().catch((e) => {
  erreur(e.message)
  process.exit(1)
})
