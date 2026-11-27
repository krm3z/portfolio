// Visionneuse de test de l'avatar (phase 02, étape G) : three.js pur, chargé par l'importmap de
// avatar-viewer.html (version épinglée). Un bouton par clip, suivi de la souris (cou 40 %, tête 60 %),
// images par seconde, triangles, appels de dessin et nom du moteur WebGL (un rendu logiciel se voit).
//
// Mode capture, reproductible : ?capture=1&modele=avatar&clip=idle&t=1.5&angle=45
//   t      : instant du clip en secondes (absent : le clip joue, pour les vidéos)
//   angle  : position de la caméra autour de l'avatar, en degrés (0 = de face)
//   regard : suivi de la souris fixé sur un point (x, y de -1 à 1), pour vérifier le suivi
//   buste  : caméra resserrée sur la tête et les épaules
// Quand l'image est prête, window.__visionneuse.pret vaut true.

import * as THREE from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
import { RectAreaLightUniformsLib } from 'three/addons/lights/RectAreaLightUniformsLib.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'

import { amortir, anglesVises, decalageLocal, repartir, rotationAvatar } from './lib/suivi-tete.mjs'

const MODELES = {
  avatar: { fichier: '../public/models/avatar.glb', titre: 'Intérieur' },
  'avatar-coat': { fichier: '../public/models/avatar-coat.glb', titre: 'Manteau porté' },
  coat: { fichier: '../public/models/coat.glb', titre: 'Manteau seul' },
}
const NIGHT = '#0E0F11'
const AMBRE = '#F2A33A'
const EXPOSITION = 0.85 // ambiance retenue (design/ambiance.json)
const FONDU = 0.3 // s, passage d'un clip à l'autre

const params = new URLSearchParams(location.search)
const capture = params.has('capture')
const reduit = matchMedia('(prefers-reduced-motion: reduce)').matches
if (capture) document.body.classList.add('capture')

const canvas = document.getElementById('scene')
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: capture })
renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
renderer.toneMapping = THREE.AgXToneMapping
renderer.toneMappingExposure = EXPOSITION
renderer.outputColorSpace = THREE.SRGBColorSpace

const scene = new THREE.Scene()
scene.background = new THREE.Color(NIGHT)
const camera = new THREE.PerspectiveCamera(30, 1, 0.05, 50)
const CIBLE_AVATAR = new THREE.Vector3(0, 0.95, 0) // poitrine d'un avatar debout
const DISTANCE_AVATAR = 4.0
const cible = CIBLE_AVATAR.clone()
const controles = new OrbitControls(camera, canvas)
controles.target.copy(cible)
controles.enableDamping = !reduit
controles.enabled = !capture

// Lumières : hémisphérique faible, principale douce devant à gauche, rectangle ambre derrière à gauche (liseré)
RectAreaLightUniformsLib.init()
scene.add(new THREE.HemisphereLight('#EDEDEA', '#16171A', 0.8))
const principale = new THREE.DirectionalLight('#FFFFFF', 3.0)
principale.position.set(-2.2, 3.0, 3.0)
scene.add(principale)
const debouchage = new THREE.DirectionalLight('#FFFFFF', 0.6)
debouchage.position.set(3.0, 1.6, 2.2)
scene.add(debouchage)
// Intensité 3 : à 9, vu de dos, tout le dos virait à l'orange (règle de l'ambre : 5 % au plus)
const lisere = new THREE.RectAreaLight(AMBRE, 3, 0.3, 1.4)
lisere.position.set(-1.2, 1.9, -1.6)
lisere.lookAt(0, 1.1, 0)
scene.add(lisere)

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
const horloge = new THREE.Timer() // Timer plutôt que Clock (skill threejs-animation) ; dans le cœur de three.js (vérifié sur la 0.187.0)
const etat = {
  racine: null, mixer: null, actions: {}, actif: null, os: {}, triangles: 0,
  suivi: false, pointeur: null, angles: { lacet: 0, tangage: 0 }, lecture: !reduit,
  generation: 0, avantSuivi: [],
}
window.__visionneuse = { pret: false, erreur: null }

const $ = (id) => document.getElementById(id)
const annoncer = (texte) => { $('etat').textContent = texte }

function placerCamera(angleDeg, distance = DISTANCE_AVATAR) {
  const a = THREE.MathUtils.degToRad(angleDeg)
  camera.position.set(cible.x + Math.sin(a) * distance, cible.y + 0.15, cible.z + Math.cos(a) * distance)
  camera.lookAt(cible)
  controles.target.copy(cible)
  controles.update()
}

/**
 * Cadrage au chargement, en gardant l'angle de la caméra. Avatars : cible fixe à hauteur de poitrine.
 * Manteau seul : son origine est au bout du crochet (pour ANCHOR_COAT), il pend donc sous l'origine ;
 * on vise le centre de sa boîte, à une distance qui le fait tenir en hauteur et en largeur (marge 30 %).
 */
function cadrer(racine, statique) {
  if (params.has('buste')) return
  redimensionner() // proportions réelles de l'écran avant le calcul (la boucle n'a peut-être pas encore tourné)
  const azimut = THREE.MathUtils.radToDeg(Math.atan2(camera.position.x - cible.x, camera.position.z - cible.z))
  if (!statique) {
    cible.copy(CIBLE_AVATAR)
    placerCamera(azimut, DISTANCE_AVATAR)
    return
  }
  const boite = new THREE.Box3().setFromObject(racine)
  boite.getCenter(cible)
  const taille = boite.getSize(new THREE.Vector3())
  const demiHauteur = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2))
  const distance = 1.3 * Math.max(taille.y / 2 / demiHauteur, Math.max(taille.x, taille.z) / 2 / (demiHauteur * camera.aspect))
  placerCamera(azimut, distance)
}

function liberer(objet) {
  objet.traverse((o) => {
    o.skeleton?.dispose() // texture des os
    o.geometry?.dispose()
    for (const m of [o.material].flat().filter(Boolean)) {
      for (const v of Object.values(m)) if (v?.isTexture) v.dispose()
      m.dispose()
    }
  })
}

function compterTriangles(objet) {
  let n = 0
  objet.traverse((o) => {
    if (o.isMesh) n += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3
  })
  return n
}

/** Nombre fini lu dans l'adresse ; sinon erreur (un NaN se propagerait à la caméra sans rien dire). */
function nombre(cle, defaut) {
  const v = params.has(cle) ? Number(params.get(cle)) : defaut
  if (!Number.isFinite(v)) throw new Error(`paramètre ${cle} invalide : ${params.get(cle)}`)
  return v
}

function vider() {
  if (!etat.racine) return
  scene.remove(etat.racine)
  etat.mixer?.stopAllAction()
  etat.mixer?.uncacheRoot(etat.racine)
  liberer(etat.racine)
  Object.assign(etat, { racine: null, mixer: null, actions: {}, actif: null, os: {}, avantSuivi: [] })
}

async function chargerModele(nom) {
  const generation = ++etat.generation // deux clics rapides : seul le dernier chargement compte
  annoncer(`Chargement : ${MODELES[nom].titre}…`)
  vider()
  const gltf = await loader.loadAsync(MODELES[nom].fichier)
  if (generation !== etat.generation) {
    liberer(gltf.scene)
    return
  }
  const racine = gltf.scene
  racine.traverse((o) => {
    if (o.isSkinnedMesh) o.frustumCulled = false // la sphère de la pose de repos ne suit pas l'animation
    if (o.isMesh && o.material?.transparent) o.material.depthWrite = false // verres des lunettes
  })
  scene.add(racine)
  cadrer(racine, gltf.animations.length === 0)
  etat.racine = racine
  etat.triangles = compterTriangles(racine)
  etat.mixer = new THREE.AnimationMixer(racine)
  etat.actions = Object.fromEntries(gltf.animations.map((clip) => [clip.name, etat.mixer.clipAction(clip)]))
  etat.os = { cou: racine.getObjectByName('Neck'), tete: racine.getObjectByName('Head') }
  etat.actif = null
  boutonsModele(nom)
  boutonsClips()
  await renderer.compileAsync(scene, camera)
  if (generation !== etat.generation) return
  const demande = params.get('clip')
  if (demande && Object.keys(etat.actions).length && !etat.actions[demande]) throw new Error(`clip inconnu : ${demande}`)
  const premier = demande ?? (etat.actions.idle ? 'idle' : Object.keys(etat.actions)[0])
  if (premier) jouer(premier, 0)
  $('triangles').textContent = etat.triangles.toLocaleString('fr-FR')
  annoncer(`${MODELES[nom].titre} : ${gltf.animations.length} clip(s)`)
}

function jouer(nom, fondu = FONDU) {
  const suivante = etat.actions[nom]
  if (!suivante || suivante === etat.actif) return
  suivante.reset().play()
  if (etat.actif) etat.actif.crossFadeTo(suivante, fondu, false)
  etat.actif = suivante
  for (const b of $('clips').children) b.setAttribute('aria-pressed', String(b.dataset.clip === nom))
}

function bouton(texte, surClic, donnees = {}) {
  const b = document.createElement('button')
  b.type = 'button'
  b.textContent = texte
  b.setAttribute('aria-pressed', 'false')
  Object.assign(b.dataset, donnees)
  b.addEventListener('click', surClic)
  return b
}

function boutonsModele(actif) {
  if (!$('modeles').children.length) {
    $('modeles').replaceChildren(...Object.entries(MODELES).map(([nom, m]) =>
      bouton(m.titre, () => chargerModele(nom).catch(signalerErreur), { modele: nom })))
  }
  // Boutons gardés d'un chargement à l'autre : le focus clavier reste sur celui qu'on vient d'activer
  for (const b of $('modeles').children) b.setAttribute('aria-pressed', String(b.dataset.modele === actif))
}

function boutonsClips() {
  const noms = Object.keys(etat.actions)
  $('clips').replaceChildren(...(noms.length
    ? noms.map((n) => bouton(n, () => jouer(n), { clip: n }))
    : [Object.assign(document.createElement('span'), { textContent: 'Modèle statique' })]))
}

/** Suivi de la souris : appliqué après le mélange des clips, dans le repère de chaque os. */
function suivre(dt) {
  const vise = etat.suivi && etat.pointeur ? anglesVises(etat.pointeur.x, etat.pointeur.y) : { lacet: 0, tangage: 0 }
  etat.angles.lacet = amortir(etat.angles.lacet, vise.lacet, dt)
  etat.angles.tangage = amortir(etat.angles.tangage, vise.tangage, dt)
  const { cou, tete } = etat.os
  if (!cou || !tete || (Math.abs(etat.angles.lacet) < 0.01 && Math.abs(etat.angles.tangage) < 0.01)) return
  const parts = repartir(etat.angles)
  const avatarInverse = etat.racine.getWorldQuaternion(new THREE.Quaternion()).invert()
  for (const [os, part] of [[cou, parts.cou], [tete, parts.tete]]) {
    os.parent.updateWorldMatrix(true, false)
    const parent = avatarInverse.clone().multiply(os.parent.getWorldQuaternion(new THREE.Quaternion()))
    const d = decalageLocal(parent.toArray(), rotationAvatar(part))
    etat.avantSuivi.push([os, os.quaternion.clone()])
    os.quaternion.premultiply(new THREE.Quaternion().fromArray(d))
    os.updateWorldMatrix(false, true)
  }
}

function redimensionner() {
  const { clientWidth: l, clientHeight: h } = canvas
  if (canvas.width !== Math.floor(l * renderer.getPixelRatio()) || canvas.height !== Math.floor(h * renderer.getPixelRatio())) {
    renderer.setSize(l, h, false)
    camera.aspect = l / h
    camera.updateProjectionMatrix()
  }
}

const mesure = { images: 0, depuis: performance.now() }
function boucle(temps) {
  horloge.update(temps)
  const dt = Math.min(horloge.getDelta(), 1 / 30)
  redimensionner()
  // En pause, le mélange est refait à l'instant courant (update 0) : sinon le suivi s'ajouterait image après image
  if (etat.mixer) etat.mixer.update(etat.lecture && !params.has('t') ? dt : 0)
  if (etat.racine) suivre(dt)
  controles.update()
  renderer.render(scene, camera)
  // Le cou et la tête reprennent la pose du clip : un clip sans piste pour eux (waveSeated) ne cumule rien
  for (const [os, q] of etat.avantSuivi) os.quaternion.copy(q)
  etat.avantSuivi = []
  mesure.images += 1
  if (temps - mesure.depuis >= 1000) {
    $('fps').textContent = String(Math.round((mesure.images * 1000) / (temps - mesure.depuis)))
    $('appels').textContent = String(renderer.info.render.calls)
    mesure.images = 0
    mesure.depuis = temps
  }
}

function moteurWebGL() {
  const gl = renderer.getContext()
  const info = gl.getExtension('WEBGL_debug_renderer_info')
  return info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER)
}

function signalerErreur(e) {
  window.__visionneuse.erreur = String(e?.message ?? e)
  annoncer(`Erreur : ${window.__visionneuse.erreur}`)
}

canvas.addEventListener('pointermove', (e) => {
  if (e.pointerType !== 'mouse') return // rien au tactile
  const r = canvas.getBoundingClientRect()
  etat.pointeur = { x: ((e.clientX - r.left) / r.width) * 2 - 1, y: -(((e.clientY - r.top) / r.height) * 2 - 1) }
})
canvas.addEventListener('pointerleave', () => { etat.pointeur = null }) // retour au centre
$('suivi').addEventListener('change', (e) => { etat.suivi = e.target.checked })
// Libellé fixe « Pause » et aria-pressed : enfoncé = en pause (un libellé changeant contredirait l'état annoncé)
$('lecture').addEventListener('click', (e) => {
  etat.lecture = !etat.lecture
  e.currentTarget.setAttribute('aria-pressed', String(!etat.lecture))
})
$('lecture').setAttribute('aria-pressed', String(!etat.lecture))
controles.listenToKeyEvents(canvas) // flèches du clavier quand la scène a le focus
$('moteur').textContent = moteurWebGL()
window.__visionneuse.moteur = moteurWebGL()

async function demarrer() {
  if (params.has('buste')) cible.set(0, 1.5, 0)
  placerCamera(nombre('angle', 20), params.has('buste') ? 1.6 : DISTANCE_AVATAR)
  await chargerModele(MODELES[params.get('modele')] ? params.get('modele') : 'avatar')
  if (params.has('t') && etat.actif) {
    etat.actif.time = nombre('t', 0)
    etat.mixer.update(0)
  }
  if (params.has('regard')) { // capture du suivi : regard fixé, sans amorti (ex. regard=1,0.6)
    const [x, y] = params.get('regard').split(',').map(Number)
    if (![x, y].every(Number.isFinite)) throw new Error(`paramètre regard invalide : ${params.get('regard')}`)
    etat.suivi = true
    etat.pointeur = { x, y }
    etat.angles = anglesVises(x, y)
  }
  renderer.setAnimationLoop(boucle)
  requestAnimationFrame(() => requestAnimationFrame(() => {
    Object.assign(window.__visionneuse, { pret: true, triangles: etat.triangles, clips: Object.keys(etat.actions) })
  }))
}

demarrer().catch(signalerErreur)
