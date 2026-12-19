// Manifeste des fichiers chargés par le site, écrit avant chaque build (prebuild, predev) :
// - poids exacts des modèles et du transcodeur KTX2 : le loader calcule une progression réelle en octets, même
//   quand le serveur compresse et n'annonce pas de taille ;
// - empreinte (8 caractères du SHA-256) : les adresses deviennent /models/exterior.glb?v=…, ce qui permet un cache
//   permanent sans jamais servir un ancien modèle ;
// - sons présents dans public/audio (un son pas encore fourni est ignoré par le site).
// Sortie : src/lib/chargement/manifeste.json (dans Git, refait à chaque build).
import { createHash } from 'node:crypto'
import { existsSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

import { journal } from './lib/journal.mjs'

const RACINE = join(dirname(fileURLToPath(import.meta.url)), '..')
const PUBLIC = join(RACINE, 'public')
const SORTIE = join(RACINE, 'src', 'lib', 'chargement', 'manifeste.json')

const MODELES = [
  'models/exterior.glb', 'models/interior.glb', 'models/avatar.glb', 'models/avatar-coat.glb', 'models/coat.glb',
  'models/mobile/exterior.glb', 'models/mobile/interior.glb',
]
// le worker KTX2 contient le transcodeur JS (scripts/copier-decodeurs.mjs) ; le .wasm lui est envoyé à part
const DECODEURS = ['basis/ktx2-worker.js', 'basis/basis_transcoder.wasm']

function decrire(chemin) {
  const fichier = join(PUBLIC, chemin)
  if (!existsSync(fichier)) return null
  const octets = statSync(fichier).size
  const sha8 = createHash('sha256').update(readFileSync(fichier)).digest('hex').slice(0, 8)
  return { url: `/${chemin}`, octets, sha8 }
}

const fichiers = {}
for (const chemin of [...MODELES, ...DECODEURS]) {
  const d = decrire(chemin)
  if (d) fichiers[`/${chemin}`] = d
  else journal(`manifeste : ${chemin} absent`)
}

const dossierAudio = join(PUBLIC, 'audio')
const sons = existsSync(dossierAudio)
  ? [...new Set(readdirSync(dossierAudio).filter((f) => /\.(mp3|ogg)$/.test(f)).map((f) => f.replace(/\.(mp3|ogg)$/, '')))]
    .filter((nom) => existsSync(join(dossierAudio, `${nom}.mp3`)) && existsSync(join(dossierAudio, `${nom}.ogg`)))
    .sort()
  : []

const manifeste = { note: 'généré par scripts/manifeste-modeles.mjs : ne pas modifier à la main', fichiers, sons }
const texte = JSON.stringify(manifeste, null, 2) + '\n'
if (!existsSync(SORTIE) || readFileSync(SORTIE, 'utf8') !== texte) writeFileSync(SORTIE, texte)
journal(`manifeste : ${Object.keys(fichiers).length} fichiers, ${sons.length} sons`)
