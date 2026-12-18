// Visionneuse des scènes (phase 03 · étape K). Charge les deux GLB du site (public/models), l'avatar assis et le
// manteau, et les règle comme le site le fera :
// - extérieur éclairé par le code (design/ambiance.json, interpolée jour → heure bleue → nuit tombée) et recoloré
//   par shader (texture de données du terrain, masque de neige des sapins et des montagnes, neige sur les rochers) ;
// - intérieur cuit (non éclairé) ; chaise, avatar et manteau éclairés par les lumières de la cuisson
//   (blender/anchors.json → eclairage), plus un remplissage uniforme mesuré sur la sphère de contrôle.
// Paramètres d'URL : scene=exterieur|interieur, camera=ANCHOR_CAM_…|SPHERE, t=0..2, pivot=degrés,
// clip=sitIdle|typing|wave (debout, contact), genese=1, chemin=1, sphere=cuite|code, capture=1,
// modeles=ordinateur|mobile (variante des scènes, ordinateur par défaut).
// window.mesurerSphere() : écarts entre la sphère cuite et la sphère du code (calculs dans lib/mesure-sphere.mjs).
import * as THREE from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
import { RectAreaLightUniformsLib } from 'three/addons/lights/RectAreaLightUniformsLib.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js'
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js'
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js'
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js'

import { etatAmbiance, hexVersLineaire } from './lib/ambiance.mjs'
import { adapterBraises, creerMatiereFeu } from './lib/feu.mjs'
import { avecRemplissage, ecarts, pixelsDeLaSphere, remplissage } from './lib/mesure-sphere.mjs'
import { retoucher } from './lib/shader.mjs'
import { creerLueur } from './lueur.mjs'
import { aDetailTerrain, matiereTerrainDetail } from './terrain-detail.mjs'

const CDN_BASIS = 'https://cdn.jsdelivr.net/npm/three@0.187.0/examples/jsm/libs/basis/'
const NOMS_AMBIANCE = ['Jour', 'Heure bleue', 'Nuit tombée']
const NUIT = 2
const DEMI_CAPTEUR_MM = 18 // capteur de 36 mm sur la largeur de l'image (sensor_fit HORIZONTAL, commun.py), mobile compris
const CLIPS = { sitIdle: 'Assis', typing: 'Frappe', wave: 'Coucou (debout)' }
const CLIP_DEBOUT = 'wave' // joué debout sur ANCHOR_CONTACT (option A du contact), les autres assis sur ANCHOR_SEAT
const IMAGE_COUCOU = 10 // captures : image 10 du coucou (main droite au plus haut), comme les rendus de l'étape H
const IMAGES_PAR_SECONDE = 30
const SPHERES = { aucune: 'Sans sphère', cuite: 'Sphère cuite', code: 'Sphère du code' }
const ALBEDO_SPHERE = 0.2158 // #808080 en linéaire
// Remplissage de l'intérieur (AmbientLight, intensité par canal, linéaire) : la lumière indirecte de la cuisson que
// les lumières directes du code n'apporteraient pas. Mesuré sur la sphère de contrôle à l'étape K
// (making-of/phase-03/etape-k/sphere.json) : 0. Les lumières du code, réduites à leur part visible, donnent déjà 4,7 %
// de plus que la cuisson (le code ajoute un reflet spéculaire que la cuisson n'a pas). À remesurer si la cuisson change.
const REMPLISSAGE_INTERIEUR = [0, 0, 0]
// Vue de mesure : 50 cm devant la sphère, côté visiteur, sans rien entre elles (glTF)
const VUE_SPHERE = { position: [-0.35, 1.25, -2.2], focale: 40 }

const parametres = new URLSearchParams(location.search)
const etat = {
  camera: parametres.get('camera') ?? 'ANCHOR_CAM_LARGE',
  t: Math.min(2, Math.max(0, Number(parametres.get('t') ?? NUIT))),
  pivot: Number(parametres.get('pivot') ?? 0),
  clip: Object.hasOwn(CLIPS, parametres.get('clip') ?? '') ? parametres.get('clip') : 'sitIdle',
  sphere: Object.hasOwn(SPHERES, parametres.get('sphere') ?? '') ? parametres.get('sphere') : 'aucune',
  genese: parametres.get('genese') === '1',
  chemin: parametres.get('chemin') === '1',
}
// Deux variantes des scènes (étape M ; le site choisira à l'exécution, en phase 05) : ordinateur par défaut
// (public/models/), mobile avec ?modeles=mobile (public/models/mobile/ : mêmes maillages, textures plus petites).
// L'avatar et le manteau sont les mêmes pour les deux.
const DOSSIERS_SCENES = { ordinateur: '../public/models/', mobile: '../public/models/mobile/' }
const VARIANTE = parametres.get('modeles') ?? 'ordinateur'
if (!Object.hasOwn(DOSSIERS_SCENES, VARIANTE)) throw new Error(`?modeles=${VARIANTE} : variante inconnue (ordinateur ou mobile)`)
const DOSSIER_SCENES = DOSSIERS_SCENES[VARIANTE]
if (parametres.has('capture')) document.body.classList.add('capture')

// ---------------------------------------------------------------- rendu

const canvas = document.getElementById('scene')
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true })
renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
renderer.toneMapping = THREE.AgXToneMapping
renderer.outputColorSpace = THREE.SRGBColorSpace
renderer.info.autoReset = false // on compte les appels de toute l'image (scène + post-traitement)
RectAreaLightUniformsLib.init()

const scene = new THREE.Scene()
const camera = new THREE.PerspectiveCamera(40, 1, 0.03, 1200)
const controles = new OrbitControls(camera, canvas)
controles.enableDamping = true
controles.listenToKeyEvents(canvas)

// Bloom sélectif (lueur.mjs) : seules les sources de lumière brillent ; son rendu s'ajoute après la scène
const lueur = creerLueur(renderer, scene, camera)
const bloom = lueur.bloom
const ATTENUATION_BLOOM = 2 / 3 // étape L : bloom photographique discret (voir appliquerAmbiance)
const composeur = new EffectComposer(renderer)
const passeScene = new RenderPass(scene, camera)
composeur.addPass(passeScene)
composeur.addPass(lueur.melange)
composeur.addPass(new OutputPass())
// appels et triangles de la scène seule (le rendu de la lueur et le post-traitement viennent en plus)
const stats = { appelsScene: 0, trianglesScene: 0 }
const rendreScene = passeScene.render.bind(passeScene)
passeScene.render = (...args) => {
  const [appels, triangles] = [renderer.info.render.calls, renderer.info.render.triangles]
  rendreScene(...args)
  stats.appelsScene = renderer.info.render.calls - appels
  stats.trianglesScene = renderer.info.render.triangles - triangles
}

const ktx2 = new KTX2Loader().setTranscoderPath(CDN_BASIS).detectSupport(renderer)
const chargeur = new GLTFLoader().setKTX2Loader(ktx2).setMeshoptDecoder(MeshoptDecoder)
const lin = (hex) => new THREE.Color().setRGB(...hexVersLineaire(hex), THREE.LinearSRGBColorSpace)
const sortie = (id, texte) => { document.getElementById(id).textContent = texte }

// Ciel : dégradé de l'horizon vers le haut, sans brouillard, toujours au fond
const uniformesCiel = { uHaut: { value: new THREE.Color() }, uHorizon: { value: new THREE.Color() } }
const ciel = new THREE.Mesh(new THREE.SphereGeometry(900, 32, 16), new THREE.ShaderMaterial({
  uniforms: uniformesCiel, side: THREE.BackSide, depthWrite: false, fog: false,
  vertexShader: `varying vec3 vDirection;
    void main() {
      vDirection = normalize( position );
      gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
      gl_Position.z = gl_Position.w; // au plan lointain
    }`,
  fragmentShader: `uniform vec3 uHaut; uniform vec3 uHorizon; varying vec3 vDirection;
    void main() {
      gl_FragColor = vec4( mix( uHorizon, uHaut, smoothstep( -0.02, 0.45, vDirection.y ) ), 1.0 );
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
}))
ciel.frustumCulled = false
ciel.renderOrder = -1
scene.add(ciel)

// ---------------------------------------------------------------- matières (comme le site)

// Uniformes partagés, mis à jour par l'ambiance
const u = {
  neige: { value: new THREE.Color() },
  roche: { value: new THREE.Color() },
  rasanteDirection: { value: new THREE.Vector3() }, // vers la lumière, repère de la caméra
  rasanteCouleur: { value: new THREE.Color() },
}
const teintes = [] // [matière, clé de l'ambiance (neige, roche, bois), albédo de nuit]
const emissifsExterieurs = [] // [matière, intensité de nuit] : suivent la fenêtre (ambiance → fenetre)

/** Retouche le fragment shader ; échoue si un morceau manque (lib/shader.mjs). */
function retoucherFragments(shader, retouches) {
  shader.fragmentShader = retoucher(shader.fragmentShader, retouches)
}

/** Terrain : neige ou roche (G), occlusion (R), chemin tassé 18 % plus sombre (B), variation ± 6 % (A). */
function matiereTerrain(mat) {
  mat.aoMapIntensity = 0 // l'occlusion touche toute la lumière : appliquée dans la couleur, plus bas
  mat.customProgramCacheKey = () => 'terrain'
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, { uNeige: u.neige, uRoche: u.roche })
    retoucherFragments(shader, [
      ['#include <common>', '#include <common>\nuniform vec3 uNeige;\nuniform vec3 uRoche;'],
      ['#include <map_fragment>', `#include <map_fragment>
        vec4 donnees = texture2D( aoMap, vAoMapUv );
        diffuseColor.rgb = mix( uNeige, uRoche, donnees.g ) * ( 0.94 + 0.12 * donnees.a ) * ( 1.0 - 0.18 * donnees.b )
          * mix( 1.0, donnees.r, 0.85 );`],
    ])
  }
}

/** Sapins et montagnes : COLOR_0 = masque de neige (0 sombre, 1 neige). */
function matiereMasqueNeige(mat) {
  const sombre = { value: lin(mat.userData.albedo_sombre) }
  mat.vertexColors = true
  mat.customProgramCacheKey = () => 'masque-neige'
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, { uNeige: u.neige, uSombre: sombre })
    retoucherFragments(shader, [
      ['#include <common>', '#include <common>\nuniform vec3 uNeige;\nuniform vec3 uSombre;'],
      ['#include <color_fragment>', 'diffuseColor.rgb = mix( uSombre, uNeige, vColor.r );'],
    ])
  }
}

/** Rochers : neige sur les faces qui montent (normale du monde, cos > neige_dessus_cos). */
function matiereRocher(mat) {
  const seuil = { value: mat.userData.neige_dessus_cos }
  mat.customProgramCacheKey = () => 'rocher'
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, { uNeige: u.neige, uCos: seuil })
    retoucherFragments(shader, [
      ['#include <common>', '#include <common>\nuniform vec3 uNeige;\nuniform float uCos;'],
      ['#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        float monte = normalize( ( vec4( normal, 0.0 ) * viewMatrix ).xyz ).y;
        diffuseColor.rgb = mix( diffuseColor.rgb, uNeige, smoothstep( uCos - 0.06, uCos + 0.06, monte ) );`],
    ])
  }
}

/** Neige du toit et de la cheminée : reçoit en plus LUM_LUNE_RASANTE (liaison de lumière de Blender). */
function matiereNeigeRasante(mat) {
  mat.customProgramCacheKey = () => 'neige-rasante'
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, { uRasanteDirection: u.rasanteDirection, uRasanteCouleur: u.rasanteCouleur })
    retoucherFragments(shader, [
      ['#include <common>', '#include <common>\nuniform vec3 uRasanteDirection;\nuniform vec3 uRasanteCouleur;'],
      ['#include <lights_fragment_end>', `#include <lights_fragment_end>
        reflectedLight.directDiffuse += uRasanteCouleur * saturate( dot( normal, uRasanteDirection ) )
          * BRDF_Lambert( material.diffuseColor );`],
    ])
  }
}

/** Vitre : ambre émissif vue de dehors (face avant) ; vue de dedans, verre presque transparent sans émission. */
// Dégradé vertical de la vitre vue de dehors (étape L) : dans Blender, le bas de la vitre montre la pièce éclairée et
// le haut le dessous sombre du toit (bandes de bas en haut : 1,50 · 0,94 · 0,70 · 0,69 · 0,67 fois la moyenne, rendu
// G à ARRIVÉE). L'émission est multipliée par DEGRADE_VITRE.bas au pied de la vitre et par .haut au-delà de .fin
// (fraction de sa hauteur) ; la moyenne, pondérée par la surface du triangle, reste à 1,05.
const DEGRADE_VITRE = { bas: 1.55, haut: 0.68, fin: 0.45 }
// en uniforme : window.visionneuse.degradeVitre permet de comparer avec et sans (1, 1, 1) dans la même page
const degradeVitre = { value: new THREE.Vector3(DEGRADE_VITRE.bas, DEGRADE_VITRE.haut, DEGRADE_VITRE.fin) }

function matiereVitre(mat, maille) {
  const boite = new THREE.Box3().setFromObject(maille) // la racine a ses matrices à jour (adapterExterieur)
  const hauteur = { value: new THREE.Vector2(boite.min.y, boite.max.y) }
  mat.side = THREE.DoubleSide
  mat.transparent = true
  // Une seule passe : sinon three.js dessine d'abord les faces arrière avec le sens des faces inversé
  // (FLIP_SIDED), gl_FrontFacing y vaut vrai, et la vitre vue de dedans reçoit l'ambre de la face avant.
  mat.forceSinglePass = true
  mat.customProgramCacheKey = () => 'vitre'
  // Vue de dehors, la vitre de Blender transmet la lumière (on y voit l'intérieur) ; le glTF n'a pas de
  // transmission : sa couleur de base ferait une surface grise mate éclairée par la lune. On la retire sur la face
  // extérieure : il reste l'émission ambre et le reflet.
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uHauteurVitre = hauteur
    shader.uniforms.uDegradeVitre = degradeVitre
    shader.vertexShader = retoucher(shader.vertexShader, [
      ['#include <common>', '#include <common>\nvarying float vHauteur;'],
      ['#include <begin_vertex>', '#include <begin_vertex>\nvHauteur = ( modelMatrix * vec4( transformed, 1.0 ) ).y;'],
    ])
    retoucherFragments(shader, [
      ['#include <common>', '#include <common>\nuniform vec2 uHauteurVitre;\nuniform vec3 uDegradeVitre;\nvarying float vHauteur;'],
      ['#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        float h = clamp( ( vHauteur - uHauteurVitre.x ) / ( uHauteurVitre.y - uHauteurVitre.x ), 0.0, 1.0 );
        totalEmissiveRadiance *= mix( uDegradeVitre.x, uDegradeVitre.y, smoothstep( 0.0, uDegradeVitre.z, h ) );
        if ( ! gl_FrontFacing ) { totalEmissiveRadiance = vec3( 0.0 ); diffuseColor.a = 0.12; }
        else diffuseColor.rgb = vec3( 0.0 );`],
    ])
  }
}

// Chemise (étape L) : plus claire que dans Blender ; on la baisse dans le code, avatar.glb ne change pas. Elle partage
// la texture de l'argile avec la peau : on la reconnaît à ses os (tronc et bras) et à ses texels clairs (chemise
// blanche, sRGB 210 à 230 ; peau 140 à 180, pantalon 47). La tête et le cou (blanc des yeux) ne sont jamais touchés.
const FACTEUR_CHEMISE = 0.86
const OS_CHEMISE = /(Hips|Spine|Shoulder|Arm)/ // ForeArm compris ; Hand, Neck et Head exclus
const SEUILS_CHEMISE = [0.47, 0.58] // luminance linéaire du texel : sRGB ≈ 182 (peau la plus claire) → 200

/** Attribut `chemise` (0 ou 1) par sommet : 1 si l'os qui pèse le plus sur lui est un os du tronc ou des bras. */
function marquerChemise(racine) {
  racine.traverse((o) => {
    if (!o.isSkinnedMesh) return
    const noms = o.skeleton.bones.map((b) => b.name)
    const [indices, poids] = [o.geometry.attributes.skinIndex, o.geometry.attributes.skinWeight]
    const chemise = new Float32Array(indices.count)
    for (let v = 0; v < indices.count; v++) {
      let fort = 0
      for (let k = 1; k < 4; k++) if (poids.getComponent(v, k) > poids.getComponent(v, fort)) fort = k
      const nom = noms[indices.getComponent(v, fort)] ?? ''
      chemise[v] = OS_CHEMISE.test(nom) && !/Hand/.test(nom) ? 1 : 0
    }
    o.geometry.setAttribute('chemise', new THREE.BufferAttribute(chemise, 1))
    o.material.customProgramCacheKey = () => 'avatar-chemise'
    o.material.onBeforeCompile = (shader) => {
      shader.vertexShader = retoucher(shader.vertexShader, [
        ['#include <common>', '#include <common>\nattribute float chemise;\nvarying float vChemise;'],
        ['#include <begin_vertex>', '#include <begin_vertex>\nvChemise = chemise;'],
      ])
      retoucherFragments(shader, [
        ['#include <common>', '#include <common>\nvarying float vChemise;'],
        ['#include <map_fragment>', `#include <map_fragment>
          float clair = smoothstep( ${SEUILS_CHEMISE[0].toFixed(2)}, ${SEUILS_CHEMISE[1].toFixed(2)}, dot( diffuseColor.rgb, vec3( 0.2126, 0.7152, 0.0722 ) ) );
          diffuseColor.rgb *= mix( 1.0, ${FACTEUR_CHEMISE.toFixed(2)}, vChemise * clair );`],
      ])
    }
  })
}

const MASQUES = new Set(['FENETRE_IMPOSTEUR', 'PORTE_INTERIEUR']) // cachés dans les rendus de Blender aussi
const GENESE = new Set(['CABANE_FILAIRE', 'CABANE_POINTS'])
const GENESE_LUMINEUX = 4 // blanc × 4 : au-dessus de la brume du jour (≈ 0,8 après exposition) une fois tone-mappé

function adapterExterieur(racine) {
  const faites = new Set()
  racine.updateMatrixWorld(true)
  racine.traverse((o) => {
    if (MASQUES.has(o.name)) o.visible = false
    if (o.isLineSegments || o.isPoints) {
      // Genèse (référence A1) : lignes et points blancs, lumineux, sur la brume claire du jour. Plus clairs que le
      // fond (couleur au-delà de 1 avant le tone mapping) et hors brouillard : la brume du jour cache tout au-delà
      // de 28 m. Pas de bloom : la DA le réserve à l'ambre.
      const blanc = lin('#EDEDEA').multiplyScalar(GENESE_LUMINEUX)
      o.material = o.isPoints
        ? new THREE.PointsMaterial({ color: blanc, size: 2, sizeAttenuation: false, fog: false })
        : new THREE.LineBasicMaterial({ color: blanc, transparent: true, opacity: 0.85, fog: false })
      return
    }
    if (!o.isMesh) return
    for (const mat of Array.isArray(o.material) ? o.material : [o.material]) {
      if (faites.has(mat)) continue
      faites.add(mat)
      const nom = mat.name
      if (nom === 'MAT_TERRAIN') aDetailTerrain(mat) ? matiereTerrainDetail(mat, u) : matiereTerrain(mat)
      else if (nom === 'MAT_SAPIN' || nom === 'MAT_MONTAGNES') matiereMasqueNeige(mat)
      else if (mat.userData.neige_dessus_cos) matiereRocher(mat)
      else if (nom === 'MAT_NEIGE_RASANTE') matiereNeigeRasante(mat)
      else if (nom === 'MAT_VITRE') matiereVitre(mat, o)
      const cle = nom.startsWith('MAT_NEIGE') ? 'neige' : nom === 'MAT_BOIS_EXTERIEUR' ? 'bois' : mat.userData.neige_dessus_cos || nom === 'MAT_PIERRE' ? 'roche' : null
      if (cle && mat.userData.albedo_nuit) teintes.push([mat, cle, mat.userData.albedo_nuit])
      if ((nom === 'MAT_VITRE' || nom === 'EMI_LANTERNE') && mat.emissiveIntensity > 0) emissifsExterieurs.push([mat, mat.emissiveIntensity])
    }
  })
}

/** Intérieur : flammes et braises rejouées dans un shader (lib/feu.mjs) ; le reste est cuit ou éclairé tel quel. */
function adapterInterieur(racine) {
  let feu = false
  racine.traverse((o) => {
    if (!o.isMesh) return
    if (o.material.name === 'EMI_FEU') {
      o.material = creerMatiereFeu(THREE, o.material)
      feu = true
    } else if (o.material.name === 'EMI_BRAISES') adapterBraises(THREE, o.material)
  })
  if (!feu) throw new Error('EMI_FEU absente de interior.glb')
}

// ---------------------------------------------------------------- lumières

/** Lumière three.js depuis anchors.json → eclairage (valeurs déjà converties par scripts/scene/export.py). */
function creerLumiere(nom, desc) {
  const t = desc.three
  const couleur = new THREE.Color().setRGB(...t.couleur_lineaire, THREE.LinearSRGBColorSpace)
  let l
  if (t.classe === 'PointLight') l = new THREE.PointLight(couleur, t.intensite, 0, t.decroissance)
  else if (t.classe === 'RectAreaLight') {
    l = new THREE.RectAreaLight(couleur, t.intensite, t.largeur, t.hauteur)
    l.quaternion.set(t.quaternion.x, t.quaternion.y, t.quaternion.z, t.quaternion.w)
  } else throw new Error(`${nom} : ${t.classe} non prévue ici`)
  l.position.fromArray(t.position)
  l.name = nom
  // Sans ombres, une lumière ponctuelle de l'intérieur éclairerait à travers ce qui la cache dans Cycles (la tige de
  // la lampe cache 32 % de LUM_LAMPE vue de la tête) : on la multiplie par sa part visible depuis la tête de l'avatar
  l.userData.intensiteBrute = t.intensite
  l.userData.visibilite = desc.visibilite
  l.userData.intensiteNuit = t.intensite * ((desc.visibilite?.tete_assise_pct ?? 100) / 100)
  l.intensity = l.userData.intensiteNuit
  return l
}

const lumieres = { interieur: [], exterieur: [] }
const ambiante = new THREE.AmbientLight()
const hemisphere = new THREE.HemisphereLight()
const lune = new THREE.DirectionalLight()
const remplissageInterieur = new THREE.AmbientLight()
let regardLune = new THREE.Vector3(0, -1, 0)
let regardRasante = new THREE.Vector3(0, -1, 0)
let forceRasante = 0

function installerLumieres(eclairage) {
  for (const [nom, desc] of Object.entries(eclairage.lumieres)) {
    if (nom === 'LUM_LUNE') regardLune = new THREE.Vector3().fromArray(desc.three.regard)
    else if (nom === 'LUM_LUNE_RASANTE') {
      regardRasante = new THREE.Vector3().fromArray(desc.three.regard)
      forceRasante = desc.three.intensite
    } else {
      const l = creerLumiere(nom, desc)
      lumieres[desc.collection === 'ECLAIRAGE_INT' ? 'interieur' : 'exterieur'].push(l)
      scene.add(l)
    }
  }
  lune.position.copy(regardLune).multiplyScalar(-50) // vient de l'opposé de son regard ; cible à l'origine
  lumieres.exterieur.push(ambiante, hemisphere, lune)
  scene.add(ambiante, hemisphere, lune, remplissageInterieur)
  lumieres.interieur.push(remplissageInterieur)
  poserRemplissage(REMPLISSAGE_INTERIEUR)
}

/** Remplissage de l'intérieur : AmbientLight dont la couleur porte le rapport des canaux. */
function poserRemplissage([r, g, b]) {
  const max = Math.max(r, g, b)
  remplissageInterieur.intensity = max
  if (max > 0) remplissageInterieur.color.setRGB(r / max, g / max, b / max, THREE.LinearSRGBColorSpace)
}

// ---------------------------------------------------------------- état

let donnees = null
const modeles = {}

function appliquerAmbiance() {
  const a = etatAmbiance(donnees.ambiance, etat.t)
  const nuit = donnees.ambiance.choisi.valeurs
  uniformesCiel.uHaut.value.copy(lin(a.ciel.haut))
  uniformesCiel.uHorizon.value.copy(lin(a.ciel.horizon))
  scene.fog = new THREE.FogExp2(lin(a.brouillard.couleur), a.brouillard.densite)
  ambiante.color.copy(lin(a.lumieres.ambiante.couleur))
  ambiante.intensity = a.lumieres.ambiante.intensite
  hemisphere.color.copy(lin(a.lumieres.hemisphere.ciel))
  hemisphere.groundColor.copy(lin(a.lumieres.hemisphere.sol))
  hemisphere.intensity = a.lumieres.hemisphere.intensite
  lune.color.copy(lin(a.lumieres.directionnelle.couleur))
  lune.intensity = a.lumieres.directionnelle.intensite
  // la lune rasante suit la directionnelle de l'ambiance (0,7 la nuit, réglage de l'étape H)
  u.rasanteCouleur.value.copy(lin(a.lumieres.directionnelle.couleur))
    .multiplyScalar((forceRasante * a.lumieres.directionnelle.intensite) / nuit.lumieres.directionnelle.intensite)
  u.neige.value.copy(lin(a.neige.albedo))
  u.roche.value.copy(lin(a.roche.albedo))
  for (const [mat, cle, albedoNuit] of teintes) {
    const [c, n] = [hexVersLineaire(a[cle].albedo), hexVersLineaire(albedoNuit)]
    mat.color.setRGB(c[0] / n[0], c[1] / n[1], c[2] / n[2], THREE.LinearSRGBColorSpace)
  }
  // fenêtre, lanterne et lueur de la fenêtre s'allument avec la nuit ; l'intérieur, cuit de nuit, ne change pas
  const allumage = a.fenetre.intensiteEmissive / nuit.fenetre.intensiteEmissive
  for (const [mat, intensite] of emissifsExterieurs) mat.emissiveIntensity = intensite * allumage
  for (const l of lumieres.exterieur) if (l.userData.intensiteNuit !== undefined) l.intensity = l.userData.intensiteNuit * allumage
  renderer.toneMappingExposure = a.exposition
  // Étape L (décision du 16/12) : rayon et intensité du bloom réduits d'un tiers (halo de l'écran sur la tête et le
  // mur, centre de l'écran cramé sur mobile) ; la lueur de la fenêtre passe par le même bloom et baisse avec lui.
  // ambiance.json garde 1,2 et 0,65 jusqu'à la phase 05, qui y reportera ces valeurs.
  bloom.strength = a.post.bloom.intensite * ATTENUATION_BLOOM
  bloom.radius = a.post.bloom.rayon * ATTENUATION_BLOOM
  bloom.threshold = a.post.bloom.seuil
  sortie('nom-ambiance', etat.t % 1 === 0 ? NOMS_AMBIANCE[etat.t] : `${NOMS_AMBIANCE[Math.floor(etat.t)]} → ${NOMS_AMBIANCE[Math.ceil(etat.t)]}`)
}

function sceneCourante() {
  if (etat.camera === 'SPHERE') return 'interieur'
  return donnees.ancres.ancres[etat.camera]?.fichier === 'interior.glb' ? 'interieur' : 'exterieur'
}

function appliquerVisibilite() {
  const interieur = sceneCourante() === 'interieur'
  modeles.interieur.visible = interieur
  for (const l of lumieres.interieur) l.visible = interieur
  for (const l of lumieres.exterieur) l.visible = !interieur
  modeles.exterieur.traverse((o) => {
    if (o === modeles.exterieur) return
    if (GENESE.has(o.name)) o.visible = etat.genese
    else if (o.name === 'PATH_AVATAR') o.visible = etat.chemin
    else if (o.isMesh && !MASQUES.has(o.name)) o.visible = !etat.genese
  })
  modeles.sphereCuite.visible = etat.sphere === 'cuite'
  modeles.sphereCode.visible = etat.sphere === 'code'
  document.querySelectorAll('#scenes button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.valeur === sceneCourante())))
}

function vueCourante() {
  if (etat.camera === 'SPHERE') return { position: VUE_SPHERE.position, cible: modeles.sphereCode.position.toArray(), focale: VUE_SPHERE.focale }
  const a = donnees.ancres.ancres[etat.camera]
  return { position: a.gltf.position, cible: a.camera.cible_gltf, focale: a.camera.focale_mm }
}

function cadrer() {
  const v = vueCourante()
  const [largeur, hauteur] = [innerWidth, innerHeight]
  camera.aspect = largeur / hauteur
  // three.js règle l'angle vertical : celui que donne un capteur de 36 mm en largeur, quel que soit le format
  camera.fov = THREE.MathUtils.radToDeg(2 * Math.atan(DEMI_CAPTEUR_MM / v.focale / camera.aspect))
  camera.position.fromArray(v.position)
  controles.target.fromArray(v.cible)
  camera.updateProjectionMatrix()
  controles.update()
  renderer.setSize(largeur, hauteur, false)
  composeur.setSize(largeur, hauteur)
  lueur.setSize(largeur, hauteur)
}

function poserPivot() {
  const { pivot, q0 } = modeles.chaise
  pivot.quaternion.copy(q0).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), THREE.MathUtils.degToRad(etat.pivot)))
  sortie('angle-pivot', `${etat.pivot}°`)
}

function jouerClip() {
  const { avatar, melangeur, clips, decalages, siege, contact } = modeles.avatar
  melangeur.stopAllAction()
  const action = melangeur.clipAction(clips.find((c) => c.name === etat.clip)).play()
  if (etat.clip === CLIP_DEBOUT) {
    contact.add(avatar) // racine au sol sur l'ancre, il regarde CAM_CONTACT
    avatar.position.set(0, 0, 0)
    if (document.body.classList.contains('capture')) {
      action.time = IMAGE_COUCOU / IMAGES_PAR_SECONDE
      action.paused = true
    }
  } else {
    siege.add(avatar)
    avatar.position.fromArray(decalages[etat.clip])
  }
}

// ---------------------------------------------------------------- chargement

async function chargerJson(url) {
  const reponse = await fetch(url)
  if (!reponse.ok) throw new Error(`${url} : ${reponse.status}`)
  return reponse.json()
}

async function charger() {
  const [ancres, ambiance, decalages, ext, int, avatar, manteau, sphere] = await Promise.all([
    chargerJson('../blender/anchors.json'), chargerJson('../design/ambiance.json'), chargerJson('../blender/avatar-offsets.json'),
    chargeur.loadAsync(`${DOSSIER_SCENES}exterior.glb`), chargeur.loadAsync(`${DOSSIER_SCENES}interior.glb`),
    chargeur.loadAsync('../public/models/avatar.glb'), chargeur.loadAsync('../public/models/coat.glb'),
    chargeur.loadAsync('./tranche/sphere-controle.glb'),
  ])
  donnees = { ancres, ambiance }
  adapterExterieur(ext.scene)
  adapterInterieur(int.scene)
  modeles.exterieur = ext.scene
  modeles.interieur = int.scene
  scene.add(ext.scene, int.scene)

  // Avatar assis : enfant de ANCHOR_SEAT (lui-même enfant de CHAISE_PIVOT), décalé de sa racine selon le clip ;
  // debout pour le coucou : enfant de ANCHOR_CONTACT (jouerClip)
  const siege = int.scene.getObjectByName('ANCHOR_SEAT')
  const pivot = int.scene.getObjectByName('CHAISE_PIVOT')
  if (!siege || !pivot) throw new Error('ANCHOR_SEAT ou CHAISE_PIVOT absent de interior.glb')
  const contact = int.scene.getObjectByName('ANCHOR_CONTACT')
  if (!contact) throw new Error('ANCHOR_CONTACT absent de interior.glb')
  modeles.chaise = { pivot, q0: pivot.quaternion.clone() }
  marquerChemise(avatar.scene)
  modeles.avatar = { avatar: avatar.scene, melangeur: new THREE.AnimationMixer(avatar.scene), clips: avatar.animations,
    decalages: decalages.assise.decalage_racine_depuis_ANCHOR_SEAT.threejs, siege, contact }
  int.scene.getObjectByName('ANCHOR_COAT').add(manteau.scene) // origine de coat.glb : le bout du crochet

  // Sphère de contrôle : la cuite (non éclairée) et la même éclairée par le code, au même endroit
  modeles.sphereCuite = sphere.scene
  const centre = new THREE.Vector3()
  sphere.scene.updateMatrixWorld(true)
  sphere.scene.getObjectByProperty('isMesh', true).getWorldPosition(centre)
  modeles.sphereCode = new THREE.Mesh(new THREE.SphereGeometry(0.06, 64, 32),
    new THREE.MeshStandardMaterial({ color: lin('#808080'), roughness: 1, metalness: 0 }))
  modeles.sphereCode.position.copy(centre)
  int.scene.add(sphere.scene, modeles.sphereCode)

  installerLumieres(ancres.eclairage)
  if (etat.camera !== 'SPHERE' && !ancres.ancres[etat.camera]?.camera) etat.camera = 'ANCHOR_CAM_LARGE'
}

// ---------------------------------------------------------------- mesure de la sphère

/** Rend la scène dans une cible flottante (radiance linéaire, sans tone mapping) et rend ses pixels. */
function rendreFlottant(cible, scn, cam) {
  renderer.setRenderTarget(cible)
  renderer.clear()
  renderer.render(scn, cam)
  renderer.setRenderTarget(null)
  const pixels = new Float32Array(cible.width * cible.height * 4)
  renderer.readRenderTargetPixels(cible, 0, 0, cible.width, cible.height, pixels)
  return pixels
}

/** Masque de la sphère, en tenant compte de ce qui la cacherait (profondeur de la scène). */
function masqueSphere(cible, cam) {
  const noir = new THREE.MeshBasicMaterial({ color: 0x000000 })
  const blanc = new THREE.Mesh(modeles.sphereCode.geometry, new THREE.MeshBasicMaterial({ color: 0xffffff }))
  blanc.matrixAutoUpdate = false
  blanc.matrix.copy(modeles.sphereCode.matrixWorld)
  const sceneMasque = new THREE.Scene().add(blanc)
  scene.overrideMaterial = noir
  renderer.setRenderTarget(cible)
  renderer.clear()
  renderer.render(scene, cam)
  scene.overrideMaterial = null
  renderer.autoClear = false
  renderer.render(sceneMasque, cam)
  renderer.autoClear = true
  renderer.setRenderTarget(null)
  const pixels = new Float32Array(cible.width * cible.height * 4)
  renderer.readRenderTargetPixels(cible, 0, 0, cible.width, cible.height, pixels)
  return pixels
}

/** Part visible des lumières ponctuelles de l'intérieur : 'brute' (aucune ombre), 'sphere' ou 'tete' (anchors.json). */
function poserVisibilite(mode) {
  for (const l of lumieres.interieur) {
    if (!l.userData.visibilite) continue
    const part = mode === 'brute' ? 100 : mode === 'sphere' ? l.userData.visibilite.sphere_pct : l.userData.visibilite.tete_assise_pct
    l.intensity = (l.userData.intensiteBrute * part) / 100
  }
}

async function mesurerSphere() {
  const avant = { ...etat }
  Object.assign(etat, { camera: 'SPHERE', t: NUIT, genese: false, chemin: false })
  appliquerAmbiance()
  const taille = 512
  const cible = new THREE.WebGLRenderTarget(taille, taille, { type: THREE.FloatType })
  const cam = new THREE.PerspectiveCamera(THREE.MathUtils.radToDeg(2 * Math.atan(DEMI_CAPTEUR_MM / VUE_SPHERE.focale)), 1, 0.02, 50)
  cam.position.fromArray(VUE_SPHERE.position)
  cam.lookAt(modeles.sphereCode.position)
  cam.updateMatrixWorld()
  const rendreAvec = (sphere, visibilite, rgb) => {
    etat.sphere = sphere
    poserVisibilite(visibilite)
    poserRemplissage(rgb)
    appliquerVisibilite()
    scene.updateMatrixWorld(true)
    return rendreFlottant(cible, scene, cam)
  }
  const zero = [0, 0, 0]
  const cuite = rendreAvec('cuite', 'brute', zero)
  const brute = rendreAvec('code', 'brute', zero)
  const visible = rendreAvec('code', 'sphere', zero)
  modeles.sphereCuite.visible = false
  modeles.sphereCode.visible = false
  const masque = masqueSphere(cible, cam)
  const pixelsVisibles = pixelsDeLaSphere(cuite, visible, masque)
  const k = remplissage(pixelsVisibles, ALBEDO_SPHERE)
  // contrôle : le remplissage posé pour de vrai doit donner le même écart que le calcul
  const rendu = pixelsDeLaSphere(cuite, rendreAvec('code', 'sphere', k), masque)
  cible.dispose()
  Object.assign(etat, avant)
  poserVisibilite('tete')
  poserRemplissage(REMPLISSAGE_INTERIEUR)
  appliquerAmbiance()
  appliquerVisibilite()
  return {
    lumieres_converties_sans_ombre: ecarts(pixelsDeLaSphere(cuite, brute, masque)),
    lumieres_avec_part_visible_depuis_la_sphere: ecarts(pixelsVisibles),
    remplissage_ambiant: k.map((v) => Math.round(v * 10000) / 10000),
    plus_remplissage_calcule: ecarts(avecRemplissage(pixelsVisibles, k, ALBEDO_SPHERE)),
    plus_remplissage_rendu: ecarts(rendu),
    remplissage_en_place: REMPLISSAGE_INTERIEUR,
  }
}
window.mesurerSphere = mesurerSphere
// pour l'inspection depuis la console du navigateur (outil de développement, pas de rôle dans le site)
window.visionneuse = { scene, camera, modeles, etat, appliquerVisibilite, bloom, degradeVitre }

// ---------------------------------------------------------------- interface

function boutons(conteneur, valeurs, libelle, actuelle, quandChoisi) {
  const el = document.getElementById(conteneur)
  el.replaceChildren(...valeurs.map((v) => {
    const b = document.createElement('button')
    b.type = 'button'
    b.dataset.valeur = v
    b.textContent = libelle(v)
    b.setAttribute('aria-pressed', String(v === actuelle()))
    b.addEventListener('click', () => {
      quandChoisi(v)
      el.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', String(x.dataset.valeur === actuelle())))
    })
    return b
  }))
}

function choisirCamera(nom) {
  etat.camera = nom
  document.getElementById('camera').value = nom
  appliquerVisibilite()
  cadrer()
}

function construireInterface() {
  const cameras = Object.entries(donnees.ancres.ancres).filter(([, a]) => a.camera)
  const select = document.getElementById('camera')
  for (const [libelle, fichier] of [['Extérieur', 'exterior.glb'], ['Intérieur', 'interior.glb']]) {
    const groupe = document.createElement('optgroup')
    groupe.label = libelle
    for (const [nom] of cameras.filter(([, a]) => a.fichier === fichier)) groupe.append(new Option(nom.replace('ANCHOR_CAM_', ''), nom))
    if (fichier === 'interior.glb') groupe.append(new Option('SPHÈRE DE CONTRÔLE (mesure)', 'SPHERE'))
    select.append(groupe)
  }
  select.value = etat.camera
  select.addEventListener('change', () => choisirCamera(select.value))
  boutons('scenes', ['exterieur', 'interieur'], (v) => (v === 'exterieur' ? 'Extérieur' : 'Intérieur'), sceneCourante,
    (v) => choisirCamera(v === 'exterieur' ? 'ANCHOR_CAM_LARGE' : 'ANCHOR_CAM_ACCUEIL'))
  const nuit = document.getElementById('nuit')
  nuit.value = String(etat.t)
  nuit.addEventListener('input', () => { etat.t = Number(nuit.value); appliquerAmbiance() })
  const pivot = document.getElementById('pivot')
  pivot.value = String(etat.pivot)
  pivot.addEventListener('input', () => { etat.pivot = Number(pivot.value); poserPivot() })
  const frappe = donnees.ancres.ancres.ANCHOR_SEAT.proprietes.rotation_frappe_deg
  boutons('clips', Object.keys(CLIPS), (v) => CLIPS[v], () => etat.clip, (v) => {
    etat.clip = v
    etat.pivot = v === 'typing' ? frappe : 0 // l'avatar se tourne vers le bureau pour taper
    pivot.value = String(etat.pivot)
    poserPivot()
    jouerClip()
  })
  boutons('spheres', Object.keys(SPHERES), (v) => SPHERES[v], () => etat.sphere, (v) => { etat.sphere = v; appliquerVisibilite() })
  for (const id of ['genese', 'chemin']) {
    const caseACocher = document.getElementById(id)
    caseACocher.checked = etat[id]
    caseACocher.addEventListener('change', () => { etat[id] = caseACocher.checked; appliquerVisibilite() })
  }
}

async function demarrer() {
  await charger()
  construireInterface()
  appliquerAmbiance()
  appliquerVisibilite()
  poserPivot()
  jouerClip()
  cadrer()
  addEventListener('resize', cadrer)

  const horloge = new THREE.Clock()
  let images = 0
  let debut = performance.now()
  renderer.setAnimationLoop(() => {
    modeles.avatar.melangeur.update(horloge.getDelta())
    controles.update()
    ciel.position.copy(camera.position)
    // direction vers la lune rasante, dans le repère de la caméra (le shader travaille dans ce repère)
    u.rasanteDirection.value.copy(regardRasante).negate().transformDirection(camera.matrixWorldInverse)
    renderer.info.reset()
    lueur.rendre()
    composeur.render()
    images++
    const maintenant = performance.now()
    if (maintenant - debut > 1000) {
      sortie('ips', String(Math.round((images * 1000) / (maintenant - debut))))
      sortie('appels', `${stats.appelsScene} scène · ${renderer.info.render.calls} avec lueur et post-traitement`)
      sortie('triangles', stats.trianglesScene.toLocaleString('fr-FR'))
      sortie('textures', String(renderer.info.memory.textures))
      images = 0
      debut = maintenant
      document.body.dataset.pret = '1' // pour les captures : au moins une seconde de rendu
    }
  })
  sortie('etat', 'Prêt · glisser pour tourner, molette pour zoomer, flèches du clavier')
}

demarrer().catch((e) => {
  sortie('etat', `Erreur : ${e.message}`)
  throw e
})
