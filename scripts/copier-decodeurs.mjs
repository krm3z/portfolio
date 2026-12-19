// Copie les décodeurs 3D de three.js dans public/ (lancé par « npm install », script postinstall).
// - public/basis/ : transcodeur KTX2 (basis_transcoder.js + .wasm), utilisé par les textures UASTC des scènes ;
// - public/draco/ : décodeur Draco. Aucun modèle actuel n'est compressé en Draco : il est configuré mais jamais
//   téléchargé (three ne le charge qu'à la première géométrie Draco).
// Servis par le site lui-même : la CSP n'autorise aucun CDN. Les deux dossiers sont hors Git (refaits ici).
//
// public/basis/ktx2-worker.js : le worker du transcodeur, écrit ici comme three.js l'assemble (constantes, transcodeur,
// corps de KTX2Loader.BasisWorker). three.js le crée depuis un blob, qui hérite de la CSP de la page ; or le transcodeur
// (embind) appelle new Function. Servi comme vrai fichier, le worker reçoit sa propre CSP (next.config.ts), la seule
// qui permette 'unsafe-eval' : le reste du site garde une CSP stricte.
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

import { erreur, journal } from './lib/journal.mjs'

const RACINE = join(dirname(fileURLToPath(import.meta.url)), '..')
const LIBS = join(RACINE, 'node_modules', 'three', 'examples', 'jsm', 'libs')
const COPIES = [
  { de: join(LIBS, 'basis'), vers: join(RACINE, 'public', 'basis'), fichiers: /\.(js|wasm)$/ },
  { de: join(LIBS, 'draco', 'gltf'), vers: join(RACINE, 'public', 'draco'), fichiers: /\.(js|wasm)$/ },
]

for (const { de, vers, fichiers } of COPIES) {
  if (!existsSync(de)) {
    // three n'est pas encore installé (installation partielle) : on ne bloque pas l'installation.
    erreur(`décodeurs : ${de} introuvable, copie ignorée`)
    continue
  }
  mkdirSync(vers, { recursive: true })
  const liste = readdirSync(de).filter((f) => fichiers.test(f))
  for (const f of liste) copyFileSync(join(de, f), join(vers, f))
  journal(`décodeurs : ${liste.length} fichiers copiés dans ${vers.replace(RACINE, '.')}`)
}

async function ecrireWorkerKtx2() {
  const transcodeur = join(LIBS, 'basis', 'basis_transcoder.js')
  if (!existsSync(transcodeur)) return
  const { KTX2Loader } = await import('three/examples/jsm/loaders/KTX2Loader.js')
  const fn = KTX2Loader.BasisWorker.toString()
  const corps = [
    '/* worker KTX2 de three.js, écrit par scripts/copier-decodeurs.mjs (ne pas modifier) */',
    '/* constants */',
    'let _EngineFormat = ' + JSON.stringify(KTX2Loader.EngineFormat),
    'let _EngineType = ' + JSON.stringify(KTX2Loader.EngineType),
    'let _TranscoderFormat = ' + JSON.stringify(KTX2Loader.TranscoderFormat),
    'let _BasisFormat = ' + JSON.stringify(KTX2Loader.BasisFormat),
    '/* basis_transcoder.js */',
    readFileSync(transcodeur, 'utf8'),
    '/* worker */',
    fn.substring(fn.indexOf('{') + 1, fn.lastIndexOf('}')),
  ].join('\n')
  writeFileSync(join(RACINE, 'public', 'basis', 'ktx2-worker.js'), corps)
  journal('décodeurs : worker KTX2 écrit dans ./public/basis/ktx2-worker.js')
}

await ecrireWorkerKtx2().catch((e) => erreur(`décodeurs : worker KTX2 non écrit (${e.message})`))
