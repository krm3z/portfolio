import { describe, expect, it } from 'vitest'

import { ancreCamera, fovVertical } from './anchors'

describe('fovVertical', () => {
  it('capteur de 36 mm en largeur : 35 mm à 1 440 × 900 donne 35,64° (anchors.json)', () => {
    expect(fovVertical(35, 1440 / 900)).toBeCloseTo(35.638, 2)
  })
  it('s\'élargit quand l\'écran se rétrécit', () => {
    expect(fovVertical(35, 390 / 844)).toBeGreaterThan(fovVertical(35, 1.6))
  })
})

describe('ancreCamera', () => {
  it('lit position, cible et focale de anchors.json', () => {
    const a = ancreCamera('ANCHOR_CAM_ARRIVEE', false)
    expect(a.position).toEqual([6, 3.5, 20])
    expect(a.cible).toEqual([-3, 1, 4])
    expect(a.focale).toBe(35)
  })
  it('prend la variante mobile quand elle existe', () => {
    expect(ancreCamera('ANCHOR_CAM_ARRIVEE', true).nom).toBe('ANCHOR_CAM_ARRIVEE_MOBILE')
    expect(ancreCamera('ANCHOR_CAM_ACCUEIL', true).nom).toBe('ANCHOR_CAM_ACCUEIL_MOBILE')
  })
  it('échoue clairement sur une ancre inconnue', () => {
    expect(() => ancreCamera('ANCHOR_CAM_XYZ', false)).toThrow(/ANCHOR_CAM_XYZ/)
  })
})
