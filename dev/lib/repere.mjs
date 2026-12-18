// Passage du repère de Blender (Z vers le haut) au repère glTF / three.js (Y vers le haut).
// L'exporteur glTF de Blender fait la même conversion : (x, y, z) de Blender = (x, z, -y) en glTF.
// Les quaternions sont des objets { x, y, z, w } (ordre de three.js).

/** Position Blender → glTF. */
export const positionVersGltf = ([x, y, z]) => [x, z, -y]

/** Position glTF → Blender. */
export const positionVersBlender = ([x, y, z]) => [x, -z, y]

/** Rotation Blender → glTF : même changement d'axes que les positions (conjugaison par la conversion). */
export const quaternionVersGltf = ({ x, y, z, w }) => ({ x, y: z, z: -y, w })

/** Produit de deux quaternions (a puis b dans le repère local de a). */
function produit(a, b) {
  return {
    x: a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y,
    y: a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x,
    z: a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w,
    w: a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z,
  }
}

// -90° autour de X : la correction que l'exporteur glTF applique aux caméras.
const CORRECTION_CAMERA = { x: -Math.SQRT1_2, y: 0, z: 0, w: Math.SQRT1_2 }

/**
 * Une ancre de caméra est un Empty orienté comme une caméra Blender (regard sur -Z local, haut sur +Y local).
 * Converti tel quel, ce nœud regarde vers -Y dans glTF. Cette fonction rend le quaternion d'une caméra three.js
 * (regard sur -Z local, haut sur +Y local) qui voit exactement la même chose.
 */
export const quaternionCameraGltf = (qGltf) => produit(qGltf, CORRECTION_CAMERA)

/**
 * Cap d'un personnage dans three.js (rotation autour de Y) pour qu'il regarde dans la direction [dx, dz] du plan XZ.
 * L'avatar regarde +Z dans three.js (avatar-offsets.json) : cap 0 vers +Z, π/2 vers +X.
 */
export const capDepuisDirection = ([dx, dz]) => Math.atan2(dx, dz)
