// Déclarations de lueur.mjs pour le site (phase 04) : le module ne change pas.
import type * as THREE from 'three'
import type { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js'
import type { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js'

export function estSourceDeLumiere(m: THREE.Material): boolean
export interface Lueur {
  bloom: UnrealBloomPass
  melange: ShaderPass
  rendre: () => void
  setSize: (largeur: number, hauteur: number) => void
}
export function creerLueur(renderer: THREE.WebGLRenderer, scene: THREE.Scene, camera: THREE.Camera): Lueur
