// Ancres de caméra de blender/anchors.json (phase 03), lues telles quelles.
import ancres from '../../blender/anchors.json'

// Capteur de 36 mm sur la largeur de l'image (sensor_fit HORIZONTAL), variantes mobiles comprises.
const DEMI_CAPTEUR_MM = 18

/** Angle vertical (degrés) pour three.js : celui d'un capteur de 36 mm en largeur, quel que soit le format. */
export function fovVertical(focaleMm: number, aspect: number): number {
  return (2 * Math.atan(DEMI_CAPTEUR_MM / focaleMm / aspect) * 180) / Math.PI
}

export interface AncreCamera {
  nom: string
  /** position glTF / three.js */
  position: [number, number, number]
  cible: [number, number, number]
  focale: number
}

interface AncreBrute {
  gltf: { position: number[] }
  camera?: { cible_gltf: number[]; focale_mm: number }
}

const TABLE = ancres.ancres as unknown as Record<string, AncreBrute>

/** Ancre de caméra ; la variante _MOBILE quand on le demande et qu'elle existe. */
export function ancreCamera(nom: string, mobile: boolean): AncreCamera {
  const choisi = mobile && TABLE[`${nom}_MOBILE`] ? `${nom}_MOBILE` : nom
  const a = TABLE[choisi]
  if (!a?.camera) throw new Error(`ancre de caméra inconnue : ${nom}`)
  const [px = 0, py = 0, pz = 0] = a.gltf.position
  const [cx = 0, cy = 0, cz = 0] = a.camera.cible_gltf
  return { nom: choisi, position: [px, py, pz], cible: [cx, cy, cz], focale: a.camera.focale_mm }
}
