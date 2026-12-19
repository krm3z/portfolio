// Sons du site (prompt 04, § 10) : conversion des sources CC0 (audio-sources/, hors Git) vers public/audio/,
// en mp3 et en ogg, 300 Ko maximum chacun, volume normalisé. Sources, auteurs et licences : making-of/credits.md.
//   node scripts/sons.mjs        (ffmpeg doit être dans le PATH)
// Boucles : sonie ramenée à -26 LUFS (ambiance discrète, le mélange par chapitre règle le reste), mono sauf le vent.
// Sons ponctuels : crête ramenée à un niveau fixe (une mesure de sonie n'est pas fiable sur moins d'une seconde).
import { spawnSync } from 'node:child_process'
import { existsSync, mkdirSync, statSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

import { erreur, journal } from './lib/journal.mjs'

const RACINE = join(dirname(fileURLToPath(import.meta.url)), '..')
const SOURCES = join(RACINE, 'audio-sources')
const SORTIE = join(RACINE, 'public', 'audio')
const TAILLE_MAX_OCTETS = 300 * 1024
const SONIE_BOUCLES_LUFS = -26
// Fondus aux bords d'une boucle qui n'a pas été pensée pour boucler (clavier) : pas de clic au raccord.
const FONDU_RACCORD_S = 0.03

/** Un son : sa source, le traitement de volume et le débit. */
const SONS = [
  { nom: 'vent', source: 'oga-wind-whoosh-loop/wind woosh loop.ogg', boucle: true, canaux: 2, debit: '96k' },
  { nom: 'feu', source: 'oga-fireplace-sound-loop/fire.wav', boucle: true, canaux: 1, debit: '64k' },
  { nom: 'clavier', source: 'oga-keyboard-soundpack-1/extrait/human_vel-005.wav', boucle: true, canaux: 1, debit: '64k', fondus: true },
  { nom: 'porte', source: 'kenney-rpg-audio/extrait/doorOpen_2.ogg', boucle: false, crete: -6, canaux: 1, debit: '96k' },
  // « très doux » : crête basse
  { nom: 'clic', source: 'kenney-interface-sounds/extrait/tick_001.ogg', boucle: false, crete: -20, canaux: 1, debit: '96k' },
]

function ffmpeg(args) {
  const r = spawnSync('ffmpeg', ['-hide_banner', '-nostdin', ...args], { encoding: 'utf8' })
  if (r.error) throw new Error(`ffmpeg introuvable : ${r.error.message}`)
  if (r.status !== 0) throw new Error(`ffmpeg a échoué : ${r.stderr.split('\n').slice(-4).join(' ')}`)
  return r.stderr
}

function duree(fichier) {
  const r = spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', fichier], { encoding: 'utf8' })
  return Number.parseFloat(r.stdout)
}

/** Crête actuelle (dBFS) d'un fichier, lue par le filtre volumedetect. */
function crete(fichier) {
  const sortie = ffmpeg(['-i', fichier, '-af', 'volumedetect', '-f', 'null', '-'])
  const m = sortie.match(/max_volume:\s*(-?[\d.]+) dB/)
  if (!m) throw new Error(`crête illisible : ${fichier}`)
  return Number.parseFloat(m[1])
}

/** Chaîne de filtres d'un son : volume, puis fondus de raccord si besoin. */
function filtres(son, source) {
  const chaine = son.boucle
    ? [`loudnorm=I=${SONIE_BOUCLES_LUFS}:TP=-3:LRA=11`]
    : [`volume=${(son.crete - crete(source)).toFixed(2)}dB`]
  if (son.fondus) {
    const fin = duree(source) - FONDU_RACCORD_S
    chaine.push(`afade=t=in:d=${FONDU_RACCORD_S}`, `afade=t=out:st=${fin.toFixed(3)}:d=${FONDU_RACCORD_S}`)
  }
  return chaine.join(',')
}

function convertir(son) {
  const source = join(SOURCES, son.source)
  if (!existsSync(source)) throw new Error(`source absente : audio-sources/${son.source} (voir making-of/credits.md)`)
  const af = filtres(son, source)
  const tailles = {}
  for (const [ext, codec] of [['mp3', 'libmp3lame'], ['ogg', 'libvorbis']]) {
    const cible = join(SORTIE, `${son.nom}.${ext}`)
    // 44,1 kHz : loudnorm suréchantillonne en interne, on revient à une fréquence standard.
    ffmpeg(['-y', '-i', source, '-af', af, '-ar', '44100', '-ac', String(son.canaux), '-c:a', codec, '-b:a', son.debit, '-map_metadata', '-1', cible])
    tailles[ext] = statSync(cible).size
  }
  return tailles
}

function principal() {
  mkdirSync(SORTIE, { recursive: true })
  let trop = false
  for (const son of SONS) {
    const t = convertir(son)
    const ok = t.mp3 <= TAILLE_MAX_OCTETS && t.ogg <= TAILLE_MAX_OCTETS
    trop ||= !ok
    journal(`${ok ? 'ok ' : 'TROP'} ${son.nom.padEnd(8)} mp3 ${(t.mp3 / 1024).toFixed(0).padStart(4)} Kio · ogg ${(t.ogg / 1024).toFixed(0).padStart(4)} Kio`)
  }
  if (trop) throw new Error('un son dépasse 300 Ko')
}

try {
  principal()
} catch (e) {
  erreur(e.message)
  process.exit(1)
}
