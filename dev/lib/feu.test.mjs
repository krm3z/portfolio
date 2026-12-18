import { describe, expect, it } from 'vitest'
import { BRUIT_GLSL, reglagesBraises, reglagesFeu } from './feu.mjs'

const FEU = {
  bruit_echelle: 18, bruit_detail: 4, etirement: [1.6, 1.6, 0.45], couverture_min: 0.12, couverture_max: 0.7,
  bruit_amplitude: 1.1, opacite: 0.7, teinte_puissance: 3, force_base: 0.12, force_puissance: 1.3,
  ambre: [0.888, 0.366, 0.042], clair: [0.867, 0.607, 0.433], force: 3,
}

describe('réglages du feu (extras de export.py)', () => {
  it('rend les extras complets tels quels', () => {
    expect(reglagesFeu(FEU)).toBe(FEU)
  })

  it('nomme la clé manquante', () => {
    const { opacite, ...sansOpacite } = FEU
    expect(() => reglagesFeu(sansOpacite)).toThrow(/EMI_FEU.*opacite/)
  })

  it('refuse une matière sans extras (export ancien)', () => {
    expect(() => reglagesFeu(undefined)).toThrow(/relancer scripts\/scene\/export.py/)
    expect(() => reglagesBraises({ force: 2 })).toThrow(/EMI_BRAISES.*bruit_echelle/)
  })

  it('le bruit GLSL définit fbm, utilisée par les deux shaders', () => {
    expect(BRUIT_GLSL).toMatch(/float fbm\( vec3 p, float detail \)/)
  })
})
