// Phase 03 · étapes J et N : vérifie les GLB du site contre blender/anchors.json, pour les deux variantes
// (ordinateur : public/models/ ; mobile : public/models/mobile/).
//
// - Chaque ancre existe dans son GLB (exterior.glb ou interior.glb), à 1 mm près et à 0,1° près,
//   avec le même parent (ANCHOR_SEAT reste l'enfant de CHAISE_PIVOT, qui pivote).
// - Les valeurs glTF de anchors.json sont bien celles de dev/lib/repere.mjs appliqué aux valeurs Blender, et chaque
//   caméra three.js regarde vers sa cible.
// - PATH_AVATAR : lignes dans exterior.glb, mêmes points à 1 mm près, même longueur (dev/lib/chemin.mjs) et durée.
// - Genèse : CABANE_FILAIRE en lignes, CABANE_POINTS en points, avec les nombres attendus.
// Sortie : making-of/phase-03/verification.json ; code de sortie 1 s'il y a un écart (tous listés).
// Usage : node scripts/scene-verifier.mjs
import { readFileSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

import { MathUtils } from '@gltf-transform/core'

import { dureeMarche, longueur } from '../dev/lib/chemin.mjs'
import { positionVersGltf, quaternionCameraGltf, quaternionVersGltf } from '../dev/lib/repere.mjs'
import { erreur, journal } from './lib/journal.mjs'
import { lecteur, RACINE } from './lib/scene-glb.mjs'

const TOLERANCE_M = 0.001
const TOLERANCE_DEG = 0.1
const MODE = { POINTS: 0, LINES: 1 }
const ancres = JSON.parse(readFileSync(join(RACINE, 'blender', 'anchors.json'), 'utf8'))
const VARIANTES = { ordinateur: join('public', 'models'), mobile: join('public', 'models', 'mobile') }
const cotes = JSON.parse(readFileSync(join(RACINE, 'blender', 'scene-cotes.json'), 'utf8'))

const ecarts = []
let variante = '' // variante en cours de vérification, en tête de chaque écart
const verifier = (condition, message) => {
  if (!condition) ecarts.push(`${variante} · ${message}`)
  return condition
}
const distance = (a, b) => Math.hypot(...a.map((v, i) => v - b[i]))
/**
 * Angle entre deux rotations (quaternions {x, y, z, w} ou [x, y, z, w]), en degrés. Pour des quaternions unitaires,
 * |p − q| = 2 sin(θ/4) (au signe près : q et −q sont la même rotation). Plus stable que acos(p · q) près de 0°.
 */
function angleDeg(a, b) {
  const [p, q] = [a, b].map((v) => (Array.isArray(v) ? v : [v.x, v.y, v.z, v.w]))
  const d = Math.min(distance(p, q), Math.hypot(...p.map((v, i) => v + q[i])))
  return (4 * Math.asin(Math.min(1, d / 2)) * 180) / Math.PI
}
/** Applique un quaternion {x, y, z, w} à un vecteur. */
function tourner(q, [vx, vy, vz]) {
  const { x, y, z, w } = q
  const [tx, ty, tz] = [2 * (y * vz - z * vy), 2 * (z * vx - x * vz), 2 * (x * vy - y * vx)]
  return [vx + w * tx + (y * tz - z * ty), vy + w * ty + (z * tx - x * tz), vz + w * tz + (x * ty - y * tx)]
}
const normaliser = (v) => v.map((c) => c / Math.hypot(...v))

/** Position et rotation du monde d'un nœud. */
function mondeDe(node) {
  const t = [0, 0, 0]
  const r = [0, 0, 0, 1]
  const s = [1, 1, 1]
  MathUtils.decompose(node.getWorldMatrix(), t, r, s)
  return { position: t, quaternion: r }
}

/** Points (monde) d'une primitive de lignes ou de points. */
function pointsMonde(node, prim) {
  const pos = prim.getAttribute('POSITION')
  const m = node.getWorldMatrix()
  const points = []
  for (let i = 0; i < pos.getCount(); i++) {
    const [x, y, z] = pos.getElement(i, [])
    points.push([0, 1, 2].map((k) => m[k] * x + m[4 + k] * y + m[8 + k] * z + m[12 + k]))
  }
  return points
}

function verifierFormules(nom, a) {
  const [w, x, y, z] = a.blender.quaternion_wxyz
  verifier(distance(positionVersGltf(a.blender.position), a.gltf.position) < 1e-6, `${nom} : position glTF ≠ repere.mjs`)
  verifier(angleDeg(quaternionVersGltf({ x, y, z, w }), a.gltf.quaternion) < 1e-3, `${nom} : quaternion glTF ≠ repere.mjs`)
  if (!a.camera) return
  verifier(angleDeg(quaternionCameraGltf(a.gltf.quaternion), a.camera.quaternion_three) < 1e-3, `${nom} : quaternion de caméra ≠ repere.mjs`)
  const regard = tourner(a.camera.quaternion_three, [0, 0, -1])
  const vise = normaliser(a.camera.cible_gltf.map((v, i) => v - a.gltf.position[i]))
  const ecart = (Math.acos(Math.min(1, regard.reduce((s, v, i) => s + v * vise[i], 0))) * 180) / Math.PI
  verifier(ecart < TOLERANCE_DEG, `${nom} : la caméra three.js ne regarde pas sa cible (${ecart.toFixed(3)}°)`)
}

/** Ancres, chemin et genèse d'une variante. */
async function verifierVariante(io, dossier) {
  const docs = {}
  for (const f of ['exterior.glb', 'interior.glb']) docs[f] = await io.read(join(RACINE, dossier, f))
  const noeud = (fichier, nom) => docs[fichier].getRoot().listNodes().find((n) => n.getName() === nom)

  const resultats = { ancres: {}, chemin: null, genese: null }
  for (const [nom, a] of Object.entries(ancres.ancres)) {
    verifierFormules(nom, a)
    const n = noeud(a.fichier, nom)
    if (!verifier(n, `${nom} absent de ${a.fichier}`)) continue
    const monde = mondeDe(n)
    const dp = distance(monde.position, a.gltf.position)
    const da = angleDeg(monde.quaternion, a.gltf.quaternion)
    verifier(dp <= TOLERANCE_M, `${nom} : ${(dp * 1000).toFixed(2)} mm d'écart dans ${a.fichier}`)
    verifier(da <= TOLERANCE_DEG, `${nom} : ${da.toFixed(3)}° d'écart dans ${a.fichier}`)
    if (a.parent) verifier(n.getParentNode()?.getName() === a.parent, `${nom} : parent ${n.getParentNode()?.getName()} au lieu de ${a.parent}`)
    resultats.ancres[nom] = { fichier: a.fichier, ecart_mm: Math.round(dp * 10000) / 10, ecart_deg: Math.round(da * 1000) / 1000 }
  }

  // Chemin de l'avatar
  const ch = ancres.chemin
  const path = noeud('exterior.glb', ch.nom)
  const lignes = path?.getMesh()?.listPrimitives().find((p) => p.getMode() === MODE.LINES)
  if (verifier(lignes, 'PATH_AVATAR absent de exterior.glb ou sans lignes')) {
    const points = pointsMonde(path, lignes)
    // meshopt peut réordonner les sommets : on compare chaque point attendu au plus proche des points du GLB
    const pire = Math.max(...ch.points_gltf.map((p) => Math.min(...points.map((q) => distance(p, q)))))
    const l = longueur(ch.points_gltf)
    verifier(points.length === ch.points_gltf.length, `PATH_AVATAR : ${points.length} points au lieu de ${ch.points_gltf.length}`)
    verifier(pire <= TOLERANCE_M, `PATH_AVATAR : un point à ${(pire * 1000).toFixed(2)} mm`)
    verifier(Math.abs(l - ch.longueur_m) < 0.01, `PATH_AVATAR : longueur ${l.toFixed(3)} m au lieu de ${ch.longueur_m}`)
    verifier(Math.abs(dureeMarche(l) - ch.duree_s) < 0.05, `PATH_AVATAR : durée ${dureeMarche(l).toFixed(2)} s au lieu de ${ch.duree_s}`)
    resultats.chemin = { points: points.length, pire_ecart_mm: Math.round(pire * 10000) / 10, longueur_m: Math.round(l * 1000) / 1000, duree_s: Math.round(dureeMarche(l) * 100) / 100 }
  }

  // Genèse
  const g = cotes.genese
  const filaire = noeud('exterior.glb', 'CABANE_FILAIRE')?.getMesh()?.listPrimitives()[0]
  const nuage = noeud('exterior.glb', 'CABANE_POINTS')?.getMesh()?.listPrimitives()[0]
  if (verifier(filaire && nuage, 'genèse absente de exterior.glb')) {
    const aretes = (filaire.getIndices()?.getCount() ?? filaire.getAttribute('POSITION').getCount()) / 2
    verifier(filaire.getMode() === MODE.LINES, 'CABANE_FILAIRE n’est pas en lignes')
    verifier(nuage.getMode() === MODE.POINTS, 'CABANE_POINTS n’est pas en points')
    verifier(nuage.getAttribute('POSITION').getCount() === g.points, `CABANE_POINTS : ${nuage.getAttribute('POSITION').getCount()} points au lieu de ${g.points}`)
    verifier(Math.abs(aretes - g.aretesCible) / g.aretesCible < 0.15, `CABANE_FILAIRE : ${aretes} arêtes, loin des ${g.aretesCible} visées`)
    resultats.genese = { aretes, points: nuage.getAttribute('POSITION').getCount() }
  }
  return resultats
}

async function main() {
  const io = await lecteur()
  const resultats = {}
  for (const [nom, dossier] of Object.entries(VARIANTES)) {
    variante = nom
    const r = await verifierVariante(io, dossier)
    resultats[nom] = { dossier: dossier.replaceAll('\\', '/'), ...r }
    const pire = Math.max(...Object.values(r.ancres).map((a) => a.ecart_mm))
    journal(`${nom} : ${Object.keys(r.ancres).length} ancres vérifiées (pire écart ${pire} mm) · chemin ${JSON.stringify(r.chemin)} · genèse ${JSON.stringify(r.genese)}`)
  }
  resultats.ecarts = ecarts
  writeFileSync(join(RACINE, 'making-of', 'phase-03', 'verification.json'), `${JSON.stringify(resultats, null, 2)}\n`)
  if (ecarts.length) {
    for (const e of ecarts) erreur(`ÉCART ${e}`)
    process.exitCode = 1
  } else journal('aucun écart')
}

await main()
