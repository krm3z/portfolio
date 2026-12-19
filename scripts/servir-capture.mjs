// Sert le build de capture (.next-capture : window.__portfolio, ?loader=42) pour les tests Playwright (webServer de
// playwright.config.ts). Le construit d'abord s'il manque, ou si E2E_BUILD=1 ; écrit sans syntaxe propre à bash.
import { spawn, spawnSync } from 'node:child_process'
import { existsSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const RACINE = join(dirname(fileURLToPath(import.meta.url)), '..')
const NEXT = join(RACINE, 'node_modules', 'next', 'dist', 'bin', 'next')
const port = process.argv[2] ?? '3200'
const env = { ...process.env, NEXT_PUBLIC_OUTILS_CAPTURE: '1', NEXT_DIST_DIR: '.next-capture' }

if (process.env.E2E_BUILD === '1' || !existsSync(join(RACINE, '.next-capture', 'BUILD_ID'))) {
  const build = spawnSync(process.execPath, [NEXT, 'build'], { cwd: RACINE, env, stdio: 'inherit' })
  if (build.status !== 0) process.exit(build.status ?? 1)
}

const serveur = spawn(process.execPath, [NEXT, 'start', '-p', port], { cwd: RACINE, env, stdio: 'inherit' })
for (const signal of ['SIGINT', 'SIGTERM']) process.on(signal, () => serveur.kill(signal))
serveur.on('exit', (code) => process.exit(code ?? 0))
