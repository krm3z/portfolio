import { describe, expect, it } from 'vitest'

import { choisirVariante, dprMax, lireForcage } from './quality'

const ordi = { tactile: false, largeur: 1440, memoireGo: 8, palier: 'haut' as const, forcage: null }

describe('choisirVariante (ajout 1 du prompt)', () => {
  it('ordinateur par défaut', () => {
    expect(choisirVariante(ordi)).toBe('ordinateur')
  })
  it('mobile si tactile ET largeur ≤ 820 px', () => {
    expect(choisirVariante({ ...ordi, tactile: true, largeur: 820 })).toBe('mobile')
    expect(choisirVariante({ ...ordi, tactile: true, largeur: 1024 })).toBe('ordinateur')
    expect(choisirVariante({ ...ordi, tactile: false, largeur: 400 })).toBe('ordinateur')
  })
  it('mobile si palier bas ou mémoire ≤ 4 Go', () => {
    expect(choisirVariante({ ...ordi, palier: 'bas' })).toBe('mobile')
    expect(choisirVariante({ ...ordi, memoireGo: 4 })).toBe('mobile')
    expect(choisirVariante({ ...ordi, memoireGo: 8 })).toBe('ordinateur')
  })
  it('mémoire inconnue (Safari, Firefox) : ne décide rien à elle seule', () => {
    expect(choisirVariante({ ...ordi, memoireGo: null })).toBe('ordinateur')
  })
  it('le forçage ?modeles= l\'emporte', () => {
    expect(choisirVariante({ ...ordi, forcage: 'mobile' })).toBe('mobile')
    expect(choisirVariante({ ...ordi, tactile: true, largeur: 390, forcage: 'desktop' })).toBe('ordinateur')
  })
})

describe('lireForcage', () => {
  it('lit ?modeles= en développement seulement', () => {
    expect(lireForcage('?modeles=mobile', true)).toBe('mobile')
    expect(lireForcage('?modeles=desktop', true)).toBe('desktop')
    expect(lireForcage('?modeles=autre', true)).toBeNull()
    expect(lireForcage('?modeles=mobile', false)).toBeNull()
  })
})

describe('dprMax', () => {
  it('1,75 sur ordinateur, 1,5 sur mobile, 1 au palier bas', () => {
    expect(dprMax('ordinateur', 'haut')).toBe(1.75)
    expect(dprMax('mobile', 'haut')).toBe(1.5)
    expect(dprMax('ordinateur', 'bas')).toBe(1)
  })
  it('1,25 au palier moyen (PerformanceMonitor a vu baisser les images par seconde)', () => {
    expect(dprMax('ordinateur', 'moyen')).toBe(1.25)
    expect(dprMax('mobile', 'moyen')).toBe(1.25)
  })
})
