// General Sans (Fontshare, ITF Free Font License 2.0) : téléchargée au build, jamais dans Git (dépôt public).
// La licence (lue le 18/12/2026, section 01) permet l'auto-hébergement pour son propre site ; elle interdit de
// redistribuer, de sous-échantillonner ou de convertir les fichiers (section 02) : on garde le fichier officiel tel quel.
//
// Lancé avant « next dev » et « next build » (predev, prebuild). Il ne fait JAMAIS échouer le build :
// - fichier déjà présent → rien à faire (fonctionne hors ligne) ;
// - sinon téléchargement du zip officiel, vérification de la clause d'auto-hébergement dans License/FFL.txt,
//   extraction de GeneralSans-Variable.woff2 (une seule police variable couvre les graisses 400, 500 et 600) ;
// - en cas d'échec (hors ligne, serveur indisponible, licence changée) : police système et avertissement clair.
//
// Sortie : public/fonts/general-sans/GeneralSans-Variable.woff2 (hors Git) et src/styles/general-sans.ts (généré,
// hors Git) : un appel à next/font/local si le fichier existe, sinon un objet vide qui laisse la police système.
import { existsSync, mkdirSync, statSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { inflateRawSync } from 'node:zlib'

import { erreur, journal } from './lib/journal.mjs'

// Plafond de décompression d’un fichier du zip (police variable : environ 100 Ko ; licence : quelques Ko).
const TAILLE_MAX_FICHIER = 5 * 1024 * 1024
const RACINE = join(dirname(fileURLToPath(import.meta.url)), '..')
const DOSSIER = join(RACINE, 'public', 'fonts', 'general-sans')
const FICHIER = join(DOSSIER, 'GeneralSans-Variable.woff2')
const MODULE = join(RACINE, 'src', 'styles', 'general-sans.ts')
// POLICES_URL : seulement pour tester le repli (adresse injoignable)
const URL_ZIP = process.env.POLICES_URL ?? 'https://api.fontshare.com/v2/fonts/download/general-sans'
const DANS_LE_ZIP = 'GeneralSans_Complete/Fonts/WEB/fonts/GeneralSans-Variable.woff2'
const LICENCE = 'GeneralSans_Complete/License/FFL.txt'
// Phrase de la licence qui autorise l'auto-hébergement : si elle disparaît, on n'héberge plus rien.
const CLAUSE_AUTO_HEBERGEMENT = /self-host the Font Software on your own servers/i
const DELAI_MS = 20_000

/** Lit les entrées d'un zip (répertoire central) et renvoie le contenu décompressé de celles demandées. */
function lireZip(zip, noms) {
  const fin = zip.lastIndexOf(Buffer.from([0x50, 0x4b, 0x05, 0x06]))
  if (fin < 0) throw new Error('zip illisible (pas de répertoire central)')
  const total = zip.readUInt16LE(fin + 10)
  let p = zip.readUInt32LE(fin + 16)
  const trouves = {}
  for (let i = 0; i < total; i++) {
    const methode = zip.readUInt16LE(p + 10)
    const taille = zip.readUInt32LE(p + 20)
    const [lNom, lExtra, lComm] = [zip.readUInt16LE(p + 28), zip.readUInt16LE(p + 30), zip.readUInt16LE(p + 32)]
    const local = zip.readUInt32LE(p + 42)
    const nom = zip.toString('utf8', p + 46, p + 46 + lNom)
    if (noms.includes(nom)) {
      const debut = local + 30 + zip.readUInt16LE(local + 26) + zip.readUInt16LE(local + 28)
      const brut = zip.subarray(debut, debut + taille)
      trouves[nom] = methode === 0 ? Buffer.from(brut) : inflateRawSync(brut, { maxOutputLength: TAILLE_MAX_FICHIER })
    }
    p += 46 + lNom + lExtra + lComm
  }
  return trouves
}

async function telecharger() {
  const reponse = await fetch(URL_ZIP, { signal: AbortSignal.timeout(DELAI_MS), redirect: 'follow' })
  if (!reponse.ok) throw new Error(`Fontshare a répondu ${reponse.status}`)
  const zip = Buffer.from(await reponse.arrayBuffer())
  const contenu = lireZip(zip, [DANS_LE_ZIP, LICENCE])
  if (!contenu[LICENCE] || !CLAUSE_AUTO_HEBERGEMENT.test(contenu[LICENCE].toString('utf8'))) {
    throw new Error("la licence du zip n'autorise plus clairement l'auto-hébergement : rien n'est copié")
  }
  if (!contenu[DANS_LE_ZIP]) throw new Error(`${DANS_LE_ZIP} absent du zip`)
  mkdirSync(DOSSIER, { recursive: true })
  writeFileSync(FICHIER, contenu[DANS_LE_ZIP])
  // Texte de la licence gardé en local pour référence (hors Git, non servi)
  mkdirSync(join(RACINE, '.cache', 'fontshare'), { recursive: true })
  writeFileSync(join(RACINE, '.cache', 'fontshare', 'LICENCE-FFL.txt'), contenu[LICENCE])
}

const MODULE_POLICE = `// Généré par scripts/polices.mjs : ne pas modifier (hors Git).
// General Sans variable (graisses 200 à 700), fichier officiel de Fontshare, auto-hébergé (licence ITF FFL 2.0).
import localFont from 'next/font/local'

export const generalSans = localFont({
  src: '../../public/fonts/general-sans/GeneralSans-Variable.woff2',
  weight: '200 700',
  variable: '--font-general-sans',
  display: 'swap',
  preload: true,
  // Repli aux mêmes métriques qu'Arial ajustée : le texte géant du loader ne saute pas au chargement.
  adjustFontFallback: 'Arial',
  fallback: ['system-ui', 'Arial', 'sans-serif'],
})

export const generalSansDisponible = true
`

const MODULE_REPLI = `// Généré par scripts/polices.mjs : ne pas modifier (hors Git).
// General Sans n'a pas pu être téléchargée au build : le site utilise la police système (voir --font-sans).
export const generalSans = { variable: '', className: '', style: { fontFamily: 'system-ui, Arial, sans-serif' } }

export const generalSansDisponible = false
`

async function main() {
  const present = existsSync(FICHIER) && statSync(FICHIER).size > 10_000
  if (!present) {
    try {
      await telecharger()
      journal(`polices : General Sans téléchargée (${(statSync(FICHIER).size / 1024).toFixed(1)} Ko)`)
    } catch (e) {
      erreur('')
      erreur('⚠ polices : General Sans indisponible, repli sur la police système.')
      erreur(`  Raison : ${e instanceof Error ? e.message : String(e)}`)
      erreur('  Le build continue. Relancer « node scripts/polices.mjs » une fois en ligne.')
      erreur('')
    }
  }
  const disponible = existsSync(FICHIER) && statSync(FICHIER).size > 10_000
  mkdirSync(dirname(MODULE), { recursive: true })
  writeFileSync(MODULE, disponible ? MODULE_POLICE : MODULE_REPLI)
  if (disponible && present) journal('polices : General Sans déjà présente')
}

// Quoi qu'il arrive, code de sortie 0 : la police ne bloque jamais le build.
main().catch((e) => {
  erreur(`polices : erreur inattendue (${e instanceof Error ? e.message : String(e)}) ; repli sur la police système`)
  try {
    writeFileSync(MODULE, MODULE_REPLI)
  } catch {
    // impossible d'écrire le module de repli : le build signalera l'import manquant
  }
})
