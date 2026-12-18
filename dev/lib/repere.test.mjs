// Tests du passage Blender (Z en haut) → glTF / three.js (Y en haut).
import { describe, expect, it } from 'vitest'
import { capDepuisDirection, positionVersBlender, positionVersGltf, quaternionCameraGltf, quaternionVersGltf } from './repere.mjs'

/** Tourne un vecteur par un quaternion {x, y, z, w} (formule v' = q v q*). */
function tourner(q, [vx, vy, vz]) {
  const { x, y, z, w } = q
  const ix = w * vx + y * vz - z * vy
  const iy = w * vy + z * vx - x * vz
  const iz = w * vz + x * vy - y * vx
  const iw = -x * vx - y * vy - z * vz
  return [ix * w + iw * -x + iy * -z - iz * -y, iy * w + iw * -y + iz * -x - ix * -z, iz * w + iw * -z + ix * -y - iy * -x]
}

const proche = (a, b) => a.forEach((v, i) => expect(v).toBeCloseTo(b[i], 9))

describe('positions', () => {
  it('convertit ANCHOR_SEAT de Blender en glTF', () => {
    expect(positionVersGltf([0.25, 3.0, 0.675])).toEqual([0.25, 0.675, -3.0])
  })

  it('revient au point de départ après un aller-retour', () => {
    const p = [-1.2, 4.5, 2.25]
    expect(positionVersBlender(positionVersGltf(p))).toEqual(p)
  })
})

describe('quaternions', () => {
  it('garde la rotation nulle', () => {
    expect(quaternionVersGltf({ x: 0, y: 0, z: 0, w: 1 })).toEqual({ x: 0, y: 0, z: -0, w: 1 })
  })

  it('tourne un vecteur de la même façon dans les deux repères', () => {
    const s = Math.sin(0.4), c = Math.cos(0.4)
    const qBlender = { x: 0.3 * s, y: -0.5 * s, z: Math.sqrt(1 - 0.34) * s, w: c }
    const v = [0.2, -1.0, 0.7]
    const attendu = positionVersGltf(tourner(qBlender, v))
    proche(tourner(quaternionVersGltf(qBlender), positionVersGltf(v)), attendu)
  })

  it('fait regarder -Y (l’avatar) vers +Z dans three.js', () => {
    proche(positionVersGltf([0, -1, 0]), [0, 0, 1])
  })

  it('oriente une caméra Blender comme une caméra three.js (regard -Z, haut +Y)', () => {
    // Caméra Blender sans rotation : elle regarde vers le bas (-Z de Blender), haut vers +Y de Blender.
    const q = quaternionCameraGltf(quaternionVersGltf({ x: 0, y: 0, z: 0, w: 1 }))
    proche(tourner(q, [0, 0, -1]), positionVersGltf([0, 0, -1]))
    proche(tourner(q, [0, 1, 0]), positionVersGltf([0, 1, 0]))
  })
})

describe('cap', () => {
  it('vaut 0 vers +Z et π/2 vers +X', () => {
    expect(capDepuisDirection([0, 1])).toBeCloseTo(0, 12)
    expect(capDepuisDirection([1, 0])).toBeCloseTo(Math.PI / 2, 12)
  })
})
