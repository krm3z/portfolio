// Flammes et braises de la cheminée, rejouées dans un shader.
//
// glTF ne porte pas les nœuds de Blender qui font le feu (bruit, attribut CHALEUR, Layer Weight, mélange avec le
// transparent) : l'exporteur en tire une émission blanche × 3 opaque, que le tone mapping brûle en blanc. export.py
// écrit les réglages de mobilier.matiere_feu et matiere_braises dans les extras des matières (userData dans three.js) ;
// ce module refait les mêmes calculs. three.js est passé en paramètre : le module se teste sans lui (Vitest).

import { remplacerUneFois } from './shader.mjs'

const CLES_FEU = ['bruit_echelle', 'bruit_detail', 'etirement', 'couverture_min', 'couverture_max', 'bruit_amplitude',
  'opacite', 'teinte_puissance', 'force_base', 'force_puissance', 'ambre', 'clair', 'force']
const CLES_BRAISES = ['bruit_echelle', 'bruit_detail', 'fissures_min', 'fissures_max', 'base', 'rugosite', 'ambre', 'force']

/** Vérifie les extras d'une matière : toutes les clés présentes, sinon une erreur qui dit laquelle manque. */
function verifier(extras, cles, nom) {
  if (!extras || typeof extras !== 'object') throw new Error(`${nom} : extras absents (relancer scripts/scene/export.py)`)
  const manquantes = cles.filter((c) => extras[c] === undefined)
  if (manquantes.length > 0) throw new Error(`${nom} : extras incomplets, il manque ${manquantes.join(', ')}`)
  return extras
}

export const reglagesFeu = (extras) => verifier(extras, CLES_FEU, 'EMI_FEU')
export const reglagesBraises = (extras) => verifier(extras, CLES_BRAISES, 'EMI_BRAISES')

/** Coordonnées de Blender (z vers le haut) depuis celles de three.js (y vers le haut). */
const AXES_BLENDER = 'vec3( p.x, -p.z, p.y )'

// Bruit de gradient 3D et fBm, au plus près du Noise Texture de Blender (Detail d → d + 1 octaves, rugosité 0,5,
// lacunarité 2, normalisé dans [0, 1] autour de 0,5). Le motif n'est pas celui de Blender, sa texture l'est.
export const BRUIT_GLSL = /* glsl */ `
vec3 hashGradient( vec3 p ) {
  p = vec3( dot( p, vec3( 127.1, 311.7, 74.7 ) ), dot( p, vec3( 269.5, 183.3, 246.1 ) ), dot( p, vec3( 113.5, 271.9, 124.6 ) ) );
  return -1.0 + 2.0 * fract( sin( p ) * 43758.5453123 );
}
float coin( vec3 i, vec3 f, vec3 d ) { return dot( hashGradient( i + d ), f - d ); }
float bruitGradient( vec3 p ) {
  vec3 i = floor( p );
  vec3 f = fract( p );
  vec3 u = f * f * f * ( f * ( f * 6.0 - 15.0 ) + 10.0 );
  return mix(
    mix( mix( coin( i, f, vec3( 0, 0, 0 ) ), coin( i, f, vec3( 1, 0, 0 ) ), u.x ),
         mix( coin( i, f, vec3( 0, 1, 0 ) ), coin( i, f, vec3( 1, 1, 0 ) ), u.x ), u.y ),
    mix( mix( coin( i, f, vec3( 0, 0, 1 ) ), coin( i, f, vec3( 1, 0, 1 ) ), u.x ),
         mix( coin( i, f, vec3( 0, 1, 1 ) ), coin( i, f, vec3( 1, 1, 1 ) ), u.x ), u.y ), u.z );
}
float fbm( vec3 p, float detail ) {
  float somme = 0.0, amplitude = 1.0, total = 0.0;
  for ( int i = 0; i < 8; i++ ) {
    if ( float( i ) > detail ) break;
    somme += bruitGradient( p ) * amplitude;
    total += amplitude;
    amplitude *= 0.5;
    p *= 2.0;
  }
  return 0.5 + 0.5 * somme / total;
}
`

const FEU_SOMMETS = /* glsl */ `
varying float vChaleur;
varying vec3 vMonde;
varying vec3 vNormaleVue;
varying vec3 vVersCamera;
void main() {
  vChaleur = color.r; // CHALEUR : 1 à la base de la flamme, 0 à la pointe (COLOR_0, scene-optimiser.mjs)
  vec4 monde = modelMatrix * vec4( position, 1.0 );
  vMonde = monde.xyz;
  vec4 vue = viewMatrix * monde;
  vNormaleVue = normalMatrix * normal;
  vVersCamera = -vue.xyz;
  gl_Position = projectionMatrix * vue;
}
`

// Même calcul que mobilier.matiere_feu : couverture (corps de la flamme, bord rongé par le bruit) × face vue de
// face (Layer Weight, Blend 0,5) × opacité ; teinte ambre → ambre éclairci au cœur ; force plus forte à la base.
// Mélange avec le transparent de Blender = fondu alpha classique.
const FEU_FRAGMENTS = /* glsl */ `
uniform vec3 uAmbre;
uniform vec3 uClair;
uniform vec3 uEtirement;
uniform float uForce;
uniform float uEchelle;
uniform float uDetail;
uniform float uCouvertureMin;
uniform float uCouvertureMax;
uniform float uAmplitude;
uniform float uOpacite;
uniform float uTeintePuissance;
uniform float uForceBase;
uniform float uForcePuissance;
varying float vChaleur;
varying vec3 vMonde;
varying vec3 vNormaleVue;
varying vec3 vVersCamera;
${BRUIT_GLSL}
void main() {
  float h = clamp( vChaleur, 0.0, 1.0 );
  vec3 p = vMonde;
  float bruit = fbm( ${AXES_BLENDER} * uEtirement * uEchelle, uDetail );
  float couverture = smoothstep( uCouvertureMin, uCouvertureMax, h + ( bruit - 0.5 ) * uAmplitude );
  float deFace = abs( dot( normalize( vNormaleVue ), normalize( vVersCamera ) ) );
  vec3 teinte = mix( uAmbre, uClair, pow( h, uTeintePuissance ) );
  float force = ( uForceBase + ( 1.0 - uForceBase ) * pow( h, uForcePuissance ) ) * uForce;
  gl_FragColor = vec4( teinte * force, couverture * deFace * uOpacite );
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`

const lineaire = (THREE, rgb) => new THREE.Color().setRGB(rgb[0], rgb[1], rgb[2], THREE.LinearSRGBColorSpace)

/** Matière des flammes : remplace l'émission blanche opaque de l'export. */
export function creerMatiereFeu(THREE, ancienne) {
  const r = reglagesFeu(ancienne.userData.feu)
  const valeur = (v) => ({ value: v })
  return new THREE.ShaderMaterial({
    name: ancienne.name,
    userData: { lueur: true }, // source de lumière : le bloom sélectif de la visionneuse la garde (lueur.mjs)
    uniforms: {
      uAmbre: valeur(lineaire(THREE, r.ambre)), uClair: valeur(lineaire(THREE, r.clair)),
      uEtirement: valeur(new THREE.Vector3(...r.etirement)), uForce: valeur(r.force), uEchelle: valeur(r.bruit_echelle),
      uDetail: valeur(r.bruit_detail), uCouvertureMin: valeur(r.couverture_min), uCouvertureMax: valeur(r.couverture_max),
      uAmplitude: valeur(r.bruit_amplitude), uOpacite: valeur(r.opacite), uTeintePuissance: valeur(r.teinte_puissance),
      uForceBase: valeur(r.force_base), uForcePuissance: valeur(r.force_puissance),
    },
    vertexShader: FEU_SOMMETS,
    fragmentShader: FEU_FRAGMENTS,
    vertexColors: true,
    transparent: true,
    depthWrite: false, // les langues se voient les unes à travers les autres, comme dans Blender
    side: THREE.DoubleSide,
  })
}

/** Braises : charbon sombre et mat, fissures qui rougeoient (bruit seuillé), éclairé par les lumières du site. */
export function adapterBraises(THREE, mat) {
  const r = reglagesBraises(mat.userData.braises)
  mat.color = new THREE.Color(r.base)
  mat.roughness = r.rugosite
  mat.metalness = 0
  const uniformes = {
    uAmbre: { value: lineaire(THREE, r.ambre) }, uForce: { value: r.force }, uEchelle: { value: r.bruit_echelle },
    uDetail: { value: r.bruit_detail }, uFissuresMin: { value: r.fissures_min }, uFissuresMax: { value: r.fissures_max },
  }
  mat.customProgramCacheKey = () => 'braises'
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, uniformes)
    shader.vertexShader = remplacerUneFois(shader.vertexShader, '#include <common>', '#include <common>\nvarying vec3 vMondeBraises;')
    shader.vertexShader = remplacerUneFois(shader.vertexShader, '#include <project_vertex>',
      '#include <project_vertex>\nvMondeBraises = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;')
    shader.fragmentShader = remplacerUneFois(shader.fragmentShader, '#include <common>', `#include <common>
uniform vec3 uAmbre;
uniform float uForce;
uniform float uEchelle;
uniform float uDetail;
uniform float uFissuresMin;
uniform float uFissuresMax;
varying vec3 vMondeBraises;
${BRUIT_GLSL}`)
    shader.fragmentShader = remplacerUneFois(shader.fragmentShader, '#include <emissivemap_fragment>', `#include <emissivemap_fragment>
{
  vec3 p = vMondeBraises;
  float fissures = clamp( ( fbm( ${AXES_BLENDER} * uEchelle, uDetail ) - uFissuresMin ) / ( uFissuresMax - uFissuresMin ), 0.0, 1.0 );
  totalEmissiveRadiance = uAmbre * uForce * fissures;
}`)
  }
}
