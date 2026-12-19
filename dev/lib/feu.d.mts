// Déclarations de feu.mjs pour le site (phase 04) : le module ne change pas.
import type * as THREE from 'three'

export const BRUIT_GLSL: string
export function reglagesFeu(extras: unknown): Record<string, unknown>
export function reglagesBraises(extras: unknown): Record<string, unknown>
export function creerMatiereFeu(three: typeof THREE, ancienne: THREE.Material): THREE.ShaderMaterial
export function adapterBraises(three: typeof THREE, mat: THREE.MeshStandardMaterial): void
