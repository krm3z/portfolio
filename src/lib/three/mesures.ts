// Mesures du rendu (panneau de perf en développement, captures) : écrites par le canvas, lues par le panneau.
// Budgets (CLAUDE.md, section G) : moins de 150 appels de dessin, moins de 150 Mo de textures.
import * as THREE from 'three'

export interface Mesures {
  ips: number
  /** appels de dessin de toute l'image (scène, lueur, post-traitement) */
  appels: number
  /** appels de dessin de la scène seule */
  appelsScene: number
  triangles: number
  textures: number
  geometries: number
  /** estimation de la mémoire des textures chargées, en Mio */
  memoireTexturesMio: number
}

export const mesures: Mesures = {
  ips: 0, appels: 0, appelsScene: 0, triangles: 0, textures: 0, geometries: 0, memoireTexturesMio: 0,
}

const MIO = 1024 * 1024

/** Octets d'une texture sur le GPU : niveaux compressés tels quels, sinon RGBA 8 bits avec ses mipmaps (× 4/3). */
function octetsTexture(t: THREE.Texture): number {
  if (t instanceof THREE.CompressedTexture) {
    return (t.mipmaps ?? []).reduce((s, m: { data?: ArrayBufferView }) => s + (m.data?.byteLength ?? 0), 0)
  }
  const image = t.image as { width?: number; height?: number } | null
  const surface = (image?.width ?? 0) * (image?.height ?? 0)
  return surface * 4 * (t.generateMipmaps ? 4 / 3 : 1)
}

/** Mémoire des textures de la scène (chaque texture comptée une fois), en Mio. */
export function memoireTextures(scene: THREE.Object3D): number {
  const vues = new Set<THREE.Texture>()
  scene.traverse((o) => {
    if (!(o instanceof THREE.Mesh)) return
    for (const m of [o.material].flat() as THREE.Material[]) {
      for (const v of Object.values(m)) if (v instanceof THREE.Texture) vues.add(v)
    }
  })
  let octets = 0
  for (const t of vues) octets += octetsTexture(t)
  return Math.round((octets / MIO) * 10) / 10
}
