// Cadrage sur une ancre de caméra de Blender : position, visée et angle vertical d'un capteur de 36 mm en largeur.
import type * as THREE from 'three'

import { type AncreCamera, fovVertical } from '../anchors'

export function cadrer(camera: THREE.PerspectiveCamera, ancre: AncreCamera, aspect: number): void {
  camera.position.fromArray(ancre.position)
  camera.lookAt(...ancre.cible)
  camera.aspect = aspect
  camera.fov = fovVertical(ancre.focale, aspect)
  camera.updateProjectionMatrix()
  camera.updateMatrixWorld()
}
