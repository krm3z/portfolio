// Déclarations de terrain-detail.mjs pour le site (phase 04) : le module ne change pas.
import type * as THREE from 'three'

export function aDetailTerrain(mat: THREE.MeshStandardMaterial): boolean
export function matiereTerrainDetail(
  mat: THREE.MeshStandardMaterial,
  communs: { neige: THREE.IUniform<THREE.Color>; roche: THREE.IUniform<THREE.Color> },
): void
