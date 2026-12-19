import { describe, expect, it } from 'vitest'

import { BASCULE_TEXTE, surfaceDuMicroTexte, voileDuMicroTexte, type EtatSurface } from './surface'

const entree = (progression: number, autres: Partial<EtatSurface> = {}): EtatSurface => ({
  etape: 'site',
  chapitre: 'entree',
  progression,
  webgl: true,
  mouvementReduit: false,
  ...autres,
})

describe('surfaceDuMicroTexte', () => {
  it('passe le micro-texte en night sur le brouillard clair du début de l’entrée', () => {
    expect(surfaceDuMicroTexte(entree(0))).toBe('clair')
    expect(surfaceDuMicroTexte(entree(0.3))).toBe('clair')
  })

  it('repasse en snow à partir de l’heure bleue', () => {
    expect(surfaceDuMicroTexte(entree(0.5))).toBe('sombre')
    expect(surfaceDuMicroTexte(entree(1))).toBe('sombre')
  })

  it('bascule au seuil mesuré sur les pixels rendus (t = progression × 2,4 − 0,2)', () => {
    const pBascule = (BASCULE_TEXTE + 0.2) / 2.4
    expect(surfaceDuMicroTexte(entree(pBascule - 0.001))).toBe('clair')
    expect(surfaceDuMicroTexte(entree(pBascule + 0.001))).toBe('sombre')
  })

  it('reste sombre sans 3D, en mouvement réduit, hors de l’entrée ou sous le loader', () => {
    expect(surfaceDuMicroTexte(entree(0, { webgl: false }))).toBe('sombre')
    expect(surfaceDuMicroTexte(entree(0, { webgl: null }))).toBe('sombre')
    expect(surfaceDuMicroTexte(entree(0, { mouvementReduit: true }))).toBe('sombre')
    expect(surfaceDuMicroTexte(entree(0, { chapitre: 'accueil' }))).toBe('sombre')
    expect(surfaceDuMicroTexte(entree(0, { etape: 'loader' }))).toBe('sombre')
  })
})

describe('voileDuMicroTexte', () => {
  it('vaut 0 sous un texte night', () => {
    expect(voileDuMicroTexte(entree(0))).toBe(0)
    expect(voileDuMicroTexte(entree(0.3))).toBe(0)
  })

  it('atteint le voile de l’heure bleue (0,4, design/ambiance.json) à t = 1', () => {
    expect(voileDuMicroTexte(entree(0.5))).toBeCloseTo(0.4, 5)
  })

  it('s’efface jusqu’à la nuit tombée', () => {
    expect(voileDuMicroTexte(entree(0.6))).toBeGreaterThan(0)
    expect(voileDuMicroTexte(entree(0.6))).toBeLessThan(0.4)
    expect(voileDuMicroTexte(entree(1))).toBe(0)
  })

  it('vaut 0 hors de l’entrée en 3D', () => {
    expect(voileDuMicroTexte(entree(0.5, { chapitre: 'contact' }))).toBe(0)
    expect(voileDuMicroTexte(entree(0.5, { webgl: false }))).toBe(0)
  })
})
