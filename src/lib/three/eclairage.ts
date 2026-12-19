// Lumières des scènes (blender/anchors.json → eclairage, converties par scripts/scene/export.py) et ambiance
// (design/ambiance.json, interpolée jour → heure bleue → nuit tombée). Calculs repris de dev/scene-viewer.mjs.
import * as THREE from 'three'

import ambiance from '@design/ambiance.json'
import { etatAmbiance, hexVersLineaire } from '@visionneuse/ambiance.mjs'
import type { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js'

import ancres from '../../../blender/anchors.json'
import { lineaire, type Monde } from './monde'

interface LumiereBrute {
  collection: string
  visibilite?: { tete_assise_pct?: number }
  three: {
    classe: string
    couleur_lineaire: [number, number, number]
    intensite: number
    position: [number, number, number]
    decroissance?: number
    largeur?: number
    hauteur?: number
    quaternion?: { x: number; y: number; z: number; w: number }
    regard?: [number, number, number]
  }
}

const LUMIERES = ancres.eclairage.lumieres as unknown as Record<string, LumiereBrute>
const NUIT = ambiance.choisi.valeurs
// Bloom photographique discret (phase 03, étape L, décision du 16/12) : intensité et rayon réduits d'un tiers ;
// la lueur de la fenêtre passe par le même bloom et baisse avec lui. ambiance.json garde 1,2 et 0,65 jusqu'à la
// phase 05, qui y reportera ces valeurs.
export const ATTENUATION_BLOOM = 2 / 3

/**
 * Lumière three.js depuis anchors.json. Sans ombres, une lumière de l'intérieur éclairerait à travers ce qui la cache
 * dans Cycles (la tige de la lampe cache 32 % de LUM_LAMPE vue de la tête) : on la multiplie par sa part visible
 * depuis la tête de l'avatar assis. Ce calcul laisse 4,7 % de plus que la cuisson (mesure de la sphère, phase 03).
 */
function creerLumiere(nom: string, desc: LumiereBrute): THREE.Light {
  const t = desc.three
  const couleur = new THREE.Color().setRGB(...t.couleur_lineaire, THREE.LinearSRGBColorSpace)
  let l: THREE.Light
  if (t.classe === 'PointLight') l = new THREE.PointLight(couleur, t.intensite, 0, t.decroissance ?? 2)
  else if (t.classe === 'RectAreaLight' && t.quaternion) {
    l = new THREE.RectAreaLight(couleur, t.intensite, t.largeur, t.hauteur)
    l.quaternion.set(t.quaternion.x, t.quaternion.y, t.quaternion.z, t.quaternion.w)
  } else throw new Error(`${nom} : ${t.classe} non prévue ici`)
  l.position.fromArray(t.position)
  l.name = nom
  l.userData.intensiteNuit = t.intensite * ((desc.visibilite?.tete_assise_pct ?? 100) / 100)
  l.intensity = l.userData.intensiteNuit
  return l
}

/** Crée les lumières de anchors.json et les ajoute à la scène ; la lune et la lune rasante suivent l'ambiance. */
export function installerLumieres(monde: Monde, scene: THREE.Scene): void {
  for (const [nom, desc] of Object.entries(LUMIERES)) {
    if (nom === 'LUM_LUNE' && desc.three.regard) {
      // vient de l'opposé de son regard ; cible à l'origine
      monde.lune.position.fromArray(desc.three.regard).multiplyScalar(-50)
    } else if (nom === 'LUM_LUNE_RASANTE' && desc.three.regard) {
      monde.rasante.regard.fromArray(desc.three.regard)
      monde.rasante.force = desc.three.intensite
    } else {
      const l = creerLumiere(nom, desc)
      monde.lumieres[desc.collection === 'ECLAIRAGE_INT' ? 'interieur' : 'exterieur'].push(l)
      scene.add(l)
    }
  }
  monde.lumieres.exterieur.push(monde.ambiante, monde.hemisphere, monde.lune)
  scene.add(monde.ambiante, monde.hemisphere, monde.lune, monde.ciel)
  scene.fog = monde.brouillard
}

/** Retire ce qu'installerLumieres a posé (démontage du canvas). */
export function retirerLumieres(monde: Monde, scene: THREE.Scene): void {
  scene.remove(monde.ciel, ...monde.lumieres.interieur, ...monde.lumieres.exterieur)
  monde.lumieres.interieur.length = 0
  monde.lumieres.exterieur.length = 0
  scene.fog = null
}

/**
 * Ambiance au temps t (0 jour, 1 heure bleue, 2 nuit tombée). La fenêtre, la lanterne et la lueur de la fenêtre
 * s'allument avec la nuit ; l'intérieur, cuit de nuit, ne change pas.
 */
export function appliquerAmbiance(
  monde: Monde,
  t: number,
  renderer: THREE.WebGLRenderer,
  bloom: UnrealBloomPass | null,
): void {
  const a = etatAmbiance(ambiance, t)
  const u = monde.uniformes
  monde.t = t
  monde.ciel.material.uniforms.uHaut?.value.copy(lineaire(a.ciel.haut))
  monde.ciel.material.uniforms.uHorizon?.value.copy(lineaire(a.ciel.horizon))
  monde.brouillard.color.copy(lineaire(a.brouillard.couleur))
  monde.brouillard.density = a.brouillard.densite
  monde.ambiante.color.copy(lineaire(a.lumieres.ambiante.couleur))
  monde.ambiante.intensity = a.lumieres.ambiante.intensite
  monde.hemisphere.color.copy(lineaire(a.lumieres.hemisphere.ciel))
  monde.hemisphere.groundColor.copy(lineaire(a.lumieres.hemisphere.sol))
  monde.hemisphere.intensity = a.lumieres.hemisphere.intensite
  monde.lune.color.copy(lineaire(a.lumieres.directionnelle.couleur))
  monde.lune.intensity = a.lumieres.directionnelle.intensite
  // la lune rasante suit la directionnelle de l'ambiance (0,7 la nuit)
  u.rasanteCouleur.value
    .copy(lineaire(a.lumieres.directionnelle.couleur))
    .multiplyScalar((monde.rasante.force * a.lumieres.directionnelle.intensite) / NUIT.lumieres.directionnelle.intensite)
  u.neige.value.copy(lineaire(a.neige.albedo))
  u.roche.value.copy(lineaire(a.roche.albedo))
  for (const [mat, cle, albedoNuit] of monde.teintes) {
    const [c, n] = [hexVersLineaire(a[cle].albedo), hexVersLineaire(albedoNuit)]
    mat.color.setRGB(c[0] / n[0], c[1] / n[1], c[2] / n[2], THREE.LinearSRGBColorSpace)
  }
  const allumage = a.fenetre.intensiteEmissive / NUIT.fenetre.intensiteEmissive
  for (const [mat, intensite] of monde.emissifsExterieurs) mat.emissiveIntensity = intensite * allumage
  for (const l of monde.lumieres.exterieur) {
    if (typeof l.userData.intensiteNuit === 'number') l.intensity = l.userData.intensiteNuit * allumage
  }
  renderer.toneMappingExposure = a.exposition
  if (bloom) {
    bloom.strength = a.post.bloom.intensite * ATTENUATION_BLOOM
    bloom.radius = a.post.bloom.rayon * ATTENUATION_BLOOM
    bloom.threshold = a.post.bloom.seuil
  }
}

/** Lumières de l'intérieur ou de l'extérieur, selon la scène montrée. */
export function montrerLumieres(monde: Monde, interieur: boolean): void {
  for (const l of monde.lumieres.interieur) l.visible = interieur
  for (const l of monde.lumieres.exterieur) l.visible = !interieur
}
