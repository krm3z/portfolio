// Ce que les scènes partagent : uniformes des matières, teintes et émissifs suivis par l'ambiance, lumières, ciel et
// brouillard. Repris de dev/scene-viewer.mjs (phase 03) pour que le site rende comme la visionneuse validée.
import * as THREE from 'three'
import type { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js'

import { hexVersLineaire } from '@visionneuse/ambiance.mjs'

/** Couleur linéaire depuis un hex sRGB (même conversion que la visionneuse). */
export function lineaire(hex: string): THREE.Color {
  const [r, g, b] = hexVersLineaire(hex)
  return new THREE.Color().setRGB(r, g, b, THREE.LinearSRGBColorSpace)
}

export type CleTeinte = 'neige' | 'roche' | 'bois'

export interface Monde {
  /** uniformes partagés par les shaders du terrain, des rochers et de la neige du toit */
  uniformes: {
    neige: THREE.IUniform<THREE.Color>
    roche: THREE.IUniform<THREE.Color>
    rasanteDirection: THREE.IUniform<THREE.Vector3>
    rasanteCouleur: THREE.IUniform<THREE.Color>
  }
  /** matière, clé de l'ambiance, albédo de nuit (la teinte suit la tombée de la nuit) */
  teintes: Array<[THREE.MeshStandardMaterial, CleTeinte, string]>
  /** matière émissive de l'extérieur et son intensité de nuit (fenêtre, lanterne) */
  emissifsExterieurs: Array<[THREE.MeshStandardMaterial, number]>
  lumieres: { interieur: THREE.Light[]; exterieur: THREE.Light[] }
  ambiante: THREE.AmbientLight
  hemisphere: THREE.HemisphereLight
  lune: THREE.DirectionalLight
  /** direction vers laquelle regarde la lune rasante (glTF) et sa force de nuit */
  rasante: { regard: THREE.Vector3; force: number }
  ciel: THREE.Mesh<THREE.SphereGeometry, THREE.ShaderMaterial>
  brouillard: THREE.FogExp2
  /** racines des deux scènes, une fois chargées */
  racines: { exterieur: THREE.Object3D | null; interieur: THREE.Object3D | null }
  /** ambiance appliquée (0 jour, 1 heure bleue, 2 nuit tombée) ; NaN avant la première */
  t: number
  /** bloom de la lueur (Effects), réglé par l'ambiance */
  bloom: UnrealBloomPass | null
}

/** Ciel : dégradé de l'horizon vers le haut, sans brouillard, toujours au fond (plan lointain). */
function creerCiel(): Monde['ciel'] {
  const ciel = new THREE.Mesh(
    new THREE.SphereGeometry(900, 32, 16),
    new THREE.ShaderMaterial({
      uniforms: { uHaut: { value: new THREE.Color() }, uHorizon: { value: new THREE.Color() } },
      side: THREE.BackSide,
      depthWrite: false,
      fog: false,
      vertexShader: /* glsl */ `varying vec3 vDirection;
        void main() {
          vDirection = normalize( position );
          gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
          gl_Position.z = gl_Position.w;
        }`,
      fragmentShader: /* glsl */ `uniform vec3 uHaut; uniform vec3 uHorizon; varying vec3 vDirection;
        void main() {
          gl_FragColor = vec4( mix( uHorizon, uHaut, smoothstep( -0.02, 0.45, vDirection.y ) ), 1.0 );
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`,
    }),
  )
  ciel.name = 'CIEL'
  ciel.frustumCulled = false
  ciel.renderOrder = -1
  return ciel
}

export function creerMonde(): Monde {
  return {
    uniformes: {
      neige: { value: new THREE.Color() },
      roche: { value: new THREE.Color() },
      rasanteDirection: { value: new THREE.Vector3() },
      rasanteCouleur: { value: new THREE.Color() },
    },
    teintes: [],
    emissifsExterieurs: [],
    lumieres: { interieur: [], exterieur: [] },
    ambiante: new THREE.AmbientLight(),
    hemisphere: new THREE.HemisphereLight(),
    lune: new THREE.DirectionalLight(),
    rasante: { regard: new THREE.Vector3(0, -1, 0), force: 0 },
    ciel: creerCiel(),
    brouillard: new THREE.FogExp2(0x000000, 0),
    racines: { exterieur: null, interieur: null },
    t: Number.NaN,
    bloom: null,
  }
}
