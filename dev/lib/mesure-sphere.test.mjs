import { describe, expect, it } from 'vitest'

import { avecRemplissage, ecartRelatif, ecarts, luminance, pixelsDeLaSphere, remplissage } from './mesure-sphere.mjs'

/** Image RGBA de n pixels, tous de la même couleur. */
const image = (n, [r, g, b]) => new Float32Array(Array.from({ length: n }, () => [r, g, b, 1]).flat())

describe('mesure de la sphère de contrôle', () => {
  it('ne garde que les pixels du masque', () => {
    const masque = new Float32Array([1, 1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 1])
    const pixels = pixelsDeLaSphere(image(3, [0.2, 0.2, 0.2]), image(3, [0.1, 0.1, 0.1]), masque)
    expect(pixels).toHaveLength(2)
  })

  it('donne un écart nul quand les deux sphères sont identiques', () => {
    const pixels = [{ cuite: [0.3, 0.2, 0.1], code: [0.3, 0.2, 0.1] }, { cuite: [0.05, 0.05, 0.05], code: [0.05, 0.05, 0.05] }]
    const e = ecarts(pixels)
    expect(e.sphere.ecart).toBeCloseTo(0, 12)
    expect(e.parPixel.p95).toBeCloseTo(0, 12)
  })

  it('sépare la moitié éclairée et la moitié dans l’ombre', () => {
    // côté éclairé : le code est 10 % plus sombre ; côté ombre : 50 % plus sombre
    const pixels = [
      { cuite: [1, 1, 1], code: [0.9, 0.9, 0.9] },
      { cuite: [1, 1, 1], code: [0.9, 0.9, 0.9] },
      { cuite: [0.1, 0.1, 0.1], code: [0.05, 0.05, 0.05] },
      { cuite: [0.1, 0.1, 0.1], code: [0.05, 0.05, 0.05] },
    ]
    const e = ecarts(pixels)
    expect(e.eclairee.ecart).toBeCloseTo(-0.1, 6)
    expect(e.ombre.ecart).toBeCloseTo(-0.5, 6)
    expect(e.sphere.ecart).toBeCloseTo(ecartRelatif(0.95 / 2, 1.1 / 2), 6)
  })

  it('trouve le remplissage qui comble un manque uniforme', () => {
    const albedo = 0.2158
    const manque = [0.02, 0.015, 0.01] // ce que la cuisson a en plus, partout
    const pixels = [0.1, 0.4, 0.8].map((v) => ({ cuite: [v + manque[0], v + manque[1], v + manque[2]], code: [v, v, v] }))
    const k = remplissage(pixels, albedo)
    expect(k.map((x) => (albedo * x) / Math.PI)).toEqual(manque.map((m) => expect.closeTo(m, 9)))
    expect(ecarts(avecRemplissage(pixels, k, albedo)).sphere.ecart).toBeCloseTo(0, 9)
  })

  it('refuse un masque vide', () => {
    expect(() => ecarts([])).toThrow(/masque vide/)
  })

  it('calcule la luminance Rec. 709', () => {
    expect(luminance(1, 1, 1)).toBeCloseTo(1, 12)
    expect(luminance(0, 1, 0)).toBeCloseTo(0.7152, 12)
  })
})
