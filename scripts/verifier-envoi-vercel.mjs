// Liste ce que la CLI Vercel enverrait avec .vercelignore (mêmes règles, syntaxe gitignore), et échoue si un
// fichier privé en fait partie (photos de Kerem, sources Blender, prompts, sons d'origine, secrets).
//   node scripts/verifier-envoi-vercel.mjs
import { readdirSync, readFileSync, statSync } from 'node:fs'
import { dirname, join, relative } from 'node:path'
import { fileURLToPath } from 'node:url'

import ignore from 'ignore'

import { erreur, journal } from './lib/journal.mjs'

const RACINE = join(dirname(fileURLToPath(import.meta.url)), '..')
// node_modules et .git ne sont jamais envoyés par la CLI ; .next est reconstruit sur Vercel.
const TOUJOURS_EXCLUS = ['node_modules', '.git', '.next', '.next-capture', '.vercel']
const INTERDITS = [/^references\//, /^blender\/(?!anchors\.json$|avatar-offsets\.json$)/, /^prompts\//, /^making-of\//, /^audio-sources\//, /^\.env/, /^\.venv\//, /^\.claude\//, /general-sans/]

const regles = ignore().add(readFileSync(join(RACINE, '.vercelignore'), 'utf8'))

function parcourir(dossier) {
  return readdirSync(dossier, { withFileTypes: true }).flatMap((e) => {
    const chemin = join(dossier, e.name)
    const rel = relative(RACINE, chemin).replaceAll('\\', '/')
    if (TOUJOURS_EXCLUS.includes(rel)) return []
    if (e.isDirectory()) return regles.ignores(`${rel}/`) ? [] : parcourir(chemin)
    return regles.ignores(rel) ? [] : [rel]
  })
}

const envoyes = parcourir(RACINE)
const fautifs = envoyes.filter((f) => INTERDITS.some((r) => r.test(f)))
const parDossier = {}
let total = 0
for (const f of envoyes) {
  const taille = statSync(join(RACINE, f)).size
  total += taille
  const tete = f.includes('/') ? f.split('/')[0] : '(racine)'
  parDossier[tete] = (parDossier[tete] ?? 0) + taille
}
for (const [d, t] of Object.entries(parDossier).sort((a, b) => b[1] - a[1])) journal(`${d.padEnd(12)} ${(t / 1048576).toFixed(2)} Mio`)
journal(`${envoyes.length} fichiers, ${(total / 1048576).toFixed(2)} Mio`)
if (fautifs.length) {
  erreur(`fichiers privés dans l'envoi : ${fautifs.slice(0, 10).join(', ')}`)
  process.exit(1)
}
journal('aucun fichier privé dans l’envoi')
