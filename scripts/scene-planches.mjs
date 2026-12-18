// Phase 03 · Planches de l'arrêt 1 (blockout) à partir des rendus de scripts/scene/rendus_blockout.py.
// - chaque rendu PNG (making-of/phase-03/blockout/brut/, hors Git) devient un WebP dans making-of/phase-03/blockout/ ;
// - les deux vues de dessus sont annotées (chemin, ancres, caméras et leur champ, cotes) depuis reperes-blockout.json ;
// - trois planches : caméras bureau (1440 × 900), caméras mobiles (390 × 844, rendues en 2×), silhouettes de nuit.
// Usage : node scripts/scene-planches.mjs
import { readFile, readdir, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import sharp from 'sharp'

const DOSSIER = 'making-of/phase-03/blockout'
const BRUT = join(DOSSIER, 'brut')
const NUIT = '#0E0F11', MIST = '#9A9C9F', SNOW = '#EDEDEA', AMBRE = '#F2A33A'
const r1 = (n) => Math.round(n * 10) / 10

const reperes = JSON.parse(await readFile(join(DOSSIER, 'reperes-blockout.json'), 'utf8'))
const cotes = JSON.parse(await readFile('blender/scene-cotes.json', 'utf8'))
const rendus = JSON.parse(await readFile(join(BRUT, 'rendus.json'), 'utf8'))

/** Projette un point du monde (Blender, vu de dessus) dans l'image orthographique. */
function projection({ centre, echelle_m, pixels }) {
  return ([x, y]) => [r1(((x - centre[0]) / echelle_m + 0.5) * pixels), r1(((centre[1] - y) / echelle_m + 0.5) * pixels)]
}

const texte = (x, y, t, { taille = 22, couleur = SNOW, ancre = 'start' } = {}) =>
  `<text x="${x}" y="${y}" font-family="Consolas, monospace" font-size="${taille}" fill="${couleur}" text-anchor="${ancre}" stroke="${NUIT}" stroke-width="4" paint-order="stroke">${t}</text>`

/** Cône de vision horizontal d'une caméra (capteur de 36 mm de large). */
function cone(P, cam, longueur, couleur) {
  const [px, py] = cam.position, [tx, ty] = cam.cible
  const ang = Math.atan2(ty - py, tx - px), demi = Math.atan(18 / cam.focale_mm)
  const a = [px + longueur * Math.cos(ang - demi), py + longueur * Math.sin(ang - demi)]
  const b = [px + longueur * Math.cos(ang + demi), py + longueur * Math.sin(ang + demi)]
  return `<polygon points="${[cam.position, a, b].map((p) => P(p).join(',')).join(' ')}" fill="${couleur}" fill-opacity="0.08" stroke="${couleur}" stroke-opacity="0.7" stroke-width="2" stroke-dasharray="8 6"/>`
}

function annoterTerrain(vue) {
  const P = projection(vue)
  const s = []
  const chemin = reperes.chemin.points.map((p) => P(p).join(',')).join(' ')
  s.push(`<polyline points="${chemin}" fill="none" stroke="${SNOW}" stroke-width="4" stroke-dasharray="10 6"/>`)
  const [dx, dy] = P(reperes.chemin.points[0])
  s.push(texte(dx - 10, dy + 34, `PATH_AVATAR · ${String(reperes.chemin.longueur_m).replace('.', ',')} m · ${String(reperes.chemin.duree_s).replace('.', ',')} s à 1,223 m/s`, { ancre: 'middle' }))
  const [cx, cy] = P([0, 0])
  const pxm = vue.pixels / vue.echelle_m
  s.push(`<circle cx="${cx}" cy="${cy}" r="${r1(60 * pxm)}" fill="none" stroke="${MIST}" stroke-width="2" stroke-dasharray="4 8"/>`)
  s.push(texte(cx, cy - 60 * pxm + 30, 'anneau 1 à 60 m (anneaux 2 et 3 à 85 et 120 m, hors cadre)', { couleur: MIST, ancre: 'middle' }))
  const v = (cotes.decor.ouvertureVallee.angle * Math.PI) / 180
  s.push(`<line x1="${cx}" y1="${cy}" x2="${r1(cx + Math.cos(v) * 52 * pxm)}" y2="${r1(cy - Math.sin(v) * 52 * pxm)}" stroke="${MIST}" stroke-width="2" marker-end="url(#fl)"/>`)
  s.push(texte(r1(cx + Math.cos(v) * 40 * pxm) + 12, r1(cy - Math.sin(v) * 40 * pxm), 'ouverture de la vallée', { couleur: MIST }))
  for (const [nom, cam] of Object.entries(reperes.cameras)) {
    if (!['ANCHOR_CAM_GENESE', 'ANCHOR_CAM_LARGE', 'ANCHOR_CAM_ARRIVEE'].includes(nom)) continue
    s.push(cone(P, cam, Math.hypot(cam.cible[0] - cam.position[0], cam.cible[1] - cam.position[1]) + 8, SNOW))
    const [x, y] = P(cam.position)
    s.push(`<circle cx="${x}" cy="${y}" r="7" fill="${SNOW}"/>`, texte(x + 12, y + 8, nom.replace('ANCHOR_CAM_', 'CAM_')))
  }
  s.push(`<circle cx="${cx}" cy="${cy}" r="6" fill="${AMBRE}"/>`, texte(cx + 12, cy - 12, 'cabane', { couleur: AMBRE }))
  return s
}

function annoterCabane(vue) {
  const P = projection(vue)
  const pxm = vue.pixels / vue.echelle_m
  const c = cotes.cabane, it = cotes.interieur
  const rect = (x0, y0, x1, y1, style) => {
    const [a, b] = [P([x0, y1]), P([x1, y0])]
    return `<rect x="${a[0]}" y="${a[1]}" width="${r1(b[0] - a[0])}" height="${r1(b[1] - a[1])}" ${style}/>`
  }
  const s = [rect(-c.largeur / 2, -c.debordAvant, c.largeur / 2, c.profondeur + c.debordArriere, `fill="none" stroke="${MIST}" stroke-width="2" stroke-dasharray="10 8"`)]
  s.push(texte(...P([c.largeur / 2, c.profondeur + c.debordArriere]).map((v, i) => (i ? v - 10 : v)), 'emprise du toit 6,0 × 6,9 m', { couleur: MIST, ancre: 'end' }))
  const etiquettes = [
    ['BUREAU', [-0.575, 3.75], 'bureau 1,6 × 0,75'], ['ANCHOR_SEAT', [it.siege.x, it.siege.y], 'chaise · ANCHOR_SEAT'],
    ['ECRAN', [-0.79, 2.55], 'écran 32″'], ['BIBLIO', [-0.85, 5.3], 'bibliothèque'], ['CHEMINEE', [1.1, 4.85], 'cheminée'],
    ['SKIS', [1.35, 0.25], 'skis'], ['PORTE', [-1.0, -0.15], 'PORTE'],
    ['PERRON', [-0.7, -0.95], 'perron · 1 marche visible'],
  ]
  for (const [, p, t] of etiquettes) {
    const [x, y] = P(p)
    s.push(`<circle cx="${x}" cy="${y}" r="5" fill="${SNOW}"/>`, texte(x + 10, y - 8, t, { taille: 20 }))
  }
  {
    const [x, y] = P(reperes.ancres.ANCHOR_COAT.position)
    s.push(`<circle cx="${x}" cy="${y}" r="5" fill="${SNOW}"/>`, texte(x - 14, y - 34, 'ANCHOR_COAT', { taille: 18, ancre: 'end' }))
  }
  const trajet = Array.from({ length: 4 }, (_, i) => reperes.ancres[`ANCHOR_WALK_DESK_${i + 1}`].position)
  s.push(`<polyline points="${trajet.map((p) => P(p).join(',')).join(' ')}" fill="none" stroke="${SNOW}" stroke-width="2" stroke-dasharray="3 7"/>`)
  trajet.forEach((p, i) => {
    const [x, y] = P(p)
    s.push(`<circle cx="${x}" cy="${y}" r="4" fill="${SNOW}"/>`, texte(x - 10, y + 24, `W${i + 1}`, { taille: 18, ancre: 'end' }))
  })
  // Étiquettes des caméras décalées une à une : les quatre caméras sont serrées près de la vitre.
  const decalages = { ACCUEIL: [0, 48, 'middle'], CONTACT: [-16, 34, 'end'], APROPOS: [16, 6, 'start'], COMPETENCES: [16, 6, 'start'] }
  for (const nom of ['ANCHOR_CAM_ACCUEIL', 'ANCHOR_CAM_APROPOS', 'ANCHOR_CAM_COMPETENCES', 'ANCHOR_CAM_CONTACT']) {
    const cam = reperes.cameras[nom]
    const cle = nom.replace('ANCHOR_CAM_', '')
    s.push(cone(P, cam, Math.hypot(cam.cible[0] - cam.position[0], cam.cible[1] - cam.position[1]) + 0.6, cle === 'ACCUEIL' ? AMBRE : SNOW))
    const [x, y] = P(cam.position)
    const [dx, dy, ancre] = decalages[cle]
    s.push(`<circle cx="${x}" cy="${y}" r="6" fill="${SNOW}"/>`, texte(x + dx, y + dy, `CAM_${cle} ${cam.focale_mm} mm`, { taille: 18, ancre }))
  }
  const [g, d] = [P([-c.largeur / 2, -c.debordAvant - 0.5]), P([c.largeur / 2, -c.debordAvant - 0.5])]
  s.push(`<line x1="${g[0]}" y1="${g[1]}" x2="${d[0]}" y2="${d[1]}" stroke="${MIST}" stroke-width="2"/>`, texte(r1((g[0] + d[0]) / 2), g[1] + 28, '6,0 m au sol · plancher intérieur 5,0 m', { couleur: MIST, ancre: 'middle' }))
  s.push(texte(20, 40, `coupe à 2,40 m · ${r1(pxm)} px par mètre`, { couleur: MIST }))
  return s
}

async function annoter(nom, fabrique, vue) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${vue.pixels}" height="${vue.pixels}"><defs><marker id="fl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="${MIST}"/></marker></defs>${fabrique(vue).join('')}</svg>`
  await sharp(join(BRUT, nom + '.png')).composite([{ input: Buffer.from(svg) }]).webp({ quality: 86 }).toFile(join(DOSSIER, nom + '-cotee.webp'))
}

async function planche(noms, sortie, largeur, hauteur, colonnes, titre) {
  const bandeau = 40
  const tuiles = await Promise.all(noms.map(async (n) => {
    const image = await sharp(join(BRUT, n + '.png')).resize(largeur, hauteur, { fit: 'contain', background: NUIT }).png().toBuffer()
    const legende = Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${largeur}" height="${bandeau}"><rect width="100%" height="100%" fill="${NUIT}"/>${texte(10, 27, n, { taille: 20, couleur: MIST })}</svg>`)
    return sharp({ create: { width: largeur, height: hauteur + bandeau, channels: 3, background: NUIT } }).composite([{ input: legende, top: 0, left: 0 }, { input: image, top: bandeau, left: 0 }]).png().toBuffer()
  }))
  const lignes = Math.ceil(noms.length / colonnes)
  const haut = 60
  const tete = Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${colonnes * largeur}" height="${haut}">${texte(12, 40, titre, { taille: 26 })}</svg>`)
  await sharp({ create: { width: colonnes * largeur, height: haut + lignes * (hauteur + bandeau), channels: 3, background: NUIT } })
    .composite([{ input: tete, top: 0, left: 0 }, ...tuiles.map((b, i) => ({ input: b, left: (i % colonnes) * largeur, top: haut + Math.floor(i / colonnes) * (hauteur + bandeau) }))])
    .webp({ quality: 84 }).toFile(join(DOSSIER, sortie))
}

const fichiers = (await readdir(BRUT)).filter((f) => f.endsWith('.png'))
for (const f of fichiers) await sharp(join(BRUT, f)).webp({ quality: 86 }).toFile(join(DOSSIER, f.replace('.png', '.webp')))
const vues = Object.fromEntries(rendus.vues_dessus.map((v) => [v.nom, v]))
await annoter('dessus-terrain', annoterTerrain, vues.DESSUS_TERRAIN)
await annoter('dessus-cabane', annoterCabane, vues.DESSUS_CABANE)
const cameras = ['genese', 'large', 'arrivee', 'accueil', 'apropos', 'competences', 'contact']
await planche(cameras.map((c) => 'argile-' + c), 'planche-bureau.webp', 720, 450, 2, 'Phase 03 · blockout gris · caméras bureau (1440 × 900)')
await planche(cameras.map((c) => `argile-${c}-mobile`), 'planche-mobile.webp', 300, 650, 7, 'Phase 03 · blockout gris · caméras mobiles (390 × 844)')
await planche(['nuit-genese', 'nuit-large', 'nuit-arrivee', 'nuit-accueil'], 'planche-nuit.webp', 720, 450, 2, 'Phase 03 · silhouettes de nuit tombée (brouillard exp², ciel, lumières provisoires)')
console.log(`${fichiers.length} rendus en WebP, 2 vues cotées, 3 planches`)
