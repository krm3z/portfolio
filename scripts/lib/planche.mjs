// Planches du making-of : tuiles titrées (bandeau mono sur fond night) posées en lignes, sortie WebP.
// Utilisé par les scripts scripts/scene-planche-*.mjs.
import sharp from 'sharp'

// Une image réduite à « hauteur », avec un bandeau de titre de 30 px au-dessus.
export async function tuile(fichier, hauteur, titre) {
  const image = sharp(fichier)
  const { width, height } = await image.metadata()
  const largeur = Math.round((width * hauteur) / height)
  const texte = Buffer.from(`<svg width="${largeur}" height="30" xmlns="http://www.w3.org/2000/svg"><rect width="100%" height="100%" fill="#0E0F11"/><text x="8" y="20" font-family="Consolas, monospace" font-size="15" fill="#EDEDEA">${titre}</text></svg>`)
  const corps = await image.resize(largeur, hauteur).png().toBuffer()
  return { largeur, hauteur: hauteur + 30, png: await sharp({ create: { width: largeur, height: hauteur + 30, channels: 3, background: '#0E0F11' } }).composite([{ input: texte, top: 0, left: 0 }, { input: corps, top: 30, left: 0 }]).png().toBuffer() }
}

export async function planche(tuiles, fichier, largeurMax) {
  let x = 0
  let y = 0
  let ligne = 0
  let largeur = 0
  const placees = []
  for (const t of tuiles) {
    if (x + t.largeur > largeurMax) { x = 0; y += ligne + 12; ligne = 0 }
    placees.push({ input: t.png, left: x, top: y })
    largeur = Math.max(largeur, x + t.largeur)
    x += t.largeur + 12
    ligne = Math.max(ligne, t.hauteur)
  }
  await sharp({ create: { width: largeur, height: y + ligne, channels: 3, background: '#16171A' } }).composite(placees).webp({ quality: 86 }).toFile(fichier)
}

const ECART = 12

/** Tuiles posées en rangées imposées (un tableau par rangée) : pas de rangée à moitié vide. Sortie WebP. */
export async function rangees(lignes, fichier) {
  const largeur = Math.max(...lignes.map((l) => l.reduce((somme, t) => somme + t.largeur, 0) + ECART * (l.length - 1)))
  const placees = []
  let y = 0
  for (const ligne of lignes) {
    let x = 0
    for (const t of ligne) {
      placees.push({ input: t.png, left: x, top: y })
      x += t.largeur + ECART
    }
    y += Math.max(...ligne.map((t) => t.hauteur)) + ECART
  }
  await sharp({ create: { width: largeur, height: y - ECART, channels: 3, background: '#16171A' } }).composite(placees).webp({ quality: 86 }).toFile(fichier)
}
