// Phase 03 · Planche unique des corrections de l'arrêt 1 (réponse de Kerem : prompts/03-reponses-arret1.md).
// Lit making-of/phase-03/corrections-arret1/brut/ (rendus de scripts/scene/rendus_corrections.py), écrit
// making-of/phase-03/corrections-arret1/planche-corrections.webp. Usage : node scripts/scene-planche-corrections.mjs
import { readFile } from 'node:fs/promises'
import { join } from 'node:path'
import sharp from 'sharp'

const DOSSIER = 'making-of/phase-03/corrections-arret1'
const BRUT = join(DOSSIER, 'brut')
const NUIT = '#0E0F11', MIST = '#9A9C9F', SNOW = '#EDEDEA', AMBRE = '#F2A33A'
const rendus = JSON.parse(await readFile(join(BRUT, 'rendus.json'), 'utf8'))

const texte = (x, y, t, { taille = 20, couleur = SNOW, ancre = 'start' } = {}) =>
  `<text x="${x}" y="${y}" font-family="Consolas, monospace" font-size="${taille}" fill="${couleur}" text-anchor="${ancre}" stroke="${NUIT}" stroke-width="4" paint-order="stroke">${t}</text>`
const svg = (l, h, contenu) => Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${l}" height="${h}">${contenu}</svg>`)

/** Vue de dessus : les amas de rochers numérotés (le premier est celui du pied du sommet). */
async function dessusAnnote() {
  const { centre, echelle_m, pixels } = rendus.vue_dessus
  const P = ([x, y]) => [((x - centre[0]) / echelle_m + 0.5) * pixels, ((centre[1] - y) / echelle_m + 0.5) * pixels]
  const marques = rendus.amas_rochers.map((a, i) => {
    const [x, y] = P(a)
    const nom = i === 0 ? 'amas 1 · pied du sommet' : `amas ${i + 1}`
    return `<circle cx="${x}" cy="${y}" r="${(5 / echelle_m) * pixels}" fill="none" stroke="${AMBRE}" stroke-width="4"/>${texte(x + 70, y + 8, nom, { taille: 34, couleur: AMBRE })}`
  })
  const [cx, cy] = P([0, 0])
  marques.push(`<circle cx="${cx}" cy="${cy}" r="8" fill="${SNOW}"/>`, texte(cx + 14, cy - 12, 'cabane', { taille: 34 }))
  return sharp(join(BRUT, 'dessus-terrain.png')).composite([{ input: svg(pixels, pixels, marques.join('')) }]).png().toBuffer()
}

/** Une tuile : image redimensionnée et légende au-dessus. */
async function tuile(source, largeur, hauteur, legende) {
  const image = await sharp(source).resize(largeur, hauteur, { fit: 'contain', background: NUIT }).png().toBuffer()
  return { largeur, hauteur: hauteur + 34, buffer: await sharp({ create: { width: largeur, height: hauteur + 34, channels: 3, background: NUIT } })
    .composite([{ input: svg(largeur, 34, texte(8, 24, legende, { taille: 18, couleur: MIST })), top: 0, left: 0 }, { input: image, top: 34, left: 0 }]).png().toBuffer() }
}

const B = (n) => join(BRUT, n + '.png')
const H = 405, L = 648, LM = 188 // 1440 × 900 réduit ; 390 × 844 réduit à la même hauteur
const o = rendus.noms_options
const lignes = [
  ['1 · Contact : deux options (avatar debout, clip wave)', [
    await tuile(B('contact-a'), L, H, `A · ${o.A}`), await tuile(B('contact-a-mobile'), LM, H, 'A · mobile'),
    await tuile(B('contact-b'), L, H, `B · ${o.B}`), await tuile(B('contact-b-mobile'), LM, H, 'B · mobile'),
  ]],
  ['2 et 3 · Compétences (40 % libres à droite) · Arrivée mobile (cabane entière)', [
    await tuile(B('competences'), L, H, 'CAM_COMPETENCES'), await tuile(B('arrivee-mobile'), LM, H, 'CAM_ARRIVEE_MOBILE'),
  ]],
  ['4 · Rochers en amas, congère au pied des pans', [
    await tuile(B('genese'), L, H, 'CAM_GENESE'), await tuile(B('pied-du-pan'), L, H, 'pied du pan droit : congère'),
    await tuile(await dessusAnnote(), H, H, 'vue de dessus : 5 amas + 5 isolés'),
  ]],
  ['4 · Rochers dans le plan large', [await tuile(B('large'), L, H, 'CAM_LARGE')]],
]

const largeurTotale = Math.max(...lignes.map(([, t]) => t.reduce((s, x) => s + x.largeur + 12, 0)))
const titreH = 64, sectionH = 44
let y = titreH
const calques = [{ input: svg(largeurTotale, titreH, texte(14, 44, 'Phase 03 · corrections de l’arrêt 1 (argile)', { taille: 28 })), top: 0, left: 0 }]
for (const [titre, tuiles] of lignes) {
  calques.push({ input: svg(largeurTotale, sectionH, texte(14, 32, titre, { taille: 22 })), top: y, left: 0 })
  y += sectionH
  let x = 0
  for (const t of tuiles) {
    calques.push({ input: t.buffer, top: y, left: x })
    x += t.largeur + 12
  }
  y += Math.max(...tuiles.map((t) => t.hauteur)) + 16
}
await sharp({ create: { width: largeurTotale, height: y, channels: 3, background: NUIT } }).composite(calques).webp({ quality: 86 }).toFile(join(DOSSIER, 'planche-corrections.webp'))
console.log(`planche : ${largeurTotale} × ${y}`)
