import { describe, expect, it } from 'vitest'

import { clamp, courbeBezier, lerp, progressionSection, remap } from './scroll'

describe('clamp, lerp, remap', () => {
  it('borne une valeur', () => {
    expect(clamp(-1, 0, 1)).toBe(0)
    expect(clamp(2, 0, 1)).toBe(1)
    expect(clamp(0.4, 0, 1)).toBe(0.4)
  })
  it('interpole', () => {
    expect(lerp(10, 20, 0.25)).toBe(12.5)
  })
  it('remappe et borne par défaut', () => {
    expect(remap(5, 0, 10, 100, 200)).toBe(150)
    expect(remap(-5, 0, 10, 100, 200)).toBe(100)
    expect(remap(-5, 0, 10, 100, 200, false)).toBe(50)
  })
  it('ne divise jamais par zéro', () => {
    expect(remap(3, 2, 2, 0, 1)).toBe(1)
    expect(remap(1, 2, 2, 0, 1)).toBe(0)
  })
})

describe('courbeBezier', () => {
  const outExpo = courbeBezier(0.16, 1, 0.3, 1)
  it('part de 0 et finit à 1', () => {
    expect(outExpo(0)).toBe(0)
    expect(outExpo(1)).toBe(1)
  })
  it('monte vite au début (ease-out)', () => {
    expect(outExpo(0.2)).toBeGreaterThan(0.6)
  })
  it('est croissante', () => {
    let avant = 0
    for (let x = 0.01; x <= 1; x += 0.01) {
      const y = outExpo(x)
      expect(y).toBeGreaterThanOrEqual(avant - 1e-9)
      avant = y
    }
  })
  it('linéaire si les points sont sur la diagonale', () => {
    expect(courbeBezier(0.25, 0.25, 0.75, 0.75)(0.37)).toBeCloseTo(0.37, 5)
  })
})

describe('progressionSection', () => {
  it('vaut 0 quand le haut de la section touche le haut de l\'écran, 1 quand son bas touche le bas', () => {
    // section de 2 000 px qui commence à 1 000 px, écran de 800 px
    expect(progressionSection(1000, 1000, 2000, 800)).toBe(0)
    expect(progressionSection(2200, 1000, 2000, 800)).toBe(1)
    expect(progressionSection(1600, 1000, 2000, 800)).toBe(0.5)
  })
  it('est bornée', () => {
    expect(progressionSection(0, 1000, 2000, 800)).toBe(0)
    expect(progressionSection(9000, 1000, 2000, 800)).toBe(1)
  })
  it('une section plus courte que l\'écran est complète dès son arrivée', () => {
    expect(progressionSection(500, 500, 600, 800)).toBe(1)
  })
})
