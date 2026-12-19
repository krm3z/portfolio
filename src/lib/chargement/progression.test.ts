import { describe, expect, it } from 'vitest'

import { avancerAffichage, dureeMinimale, progressionReelle } from './progression'

describe('progressionReelle', () => {
  it('90 % pour les octets, 10 % pour les étapes', () => {
    expect(progressionReelle({ octets: 0, octetsTotaux: 100, etapes: 0, etapesTotales: 4 })).toBe(0)
    expect(progressionReelle({ octets: 100, octetsTotaux: 100, etapes: 0, etapesTotales: 4 })).toBeCloseTo(0.9)
    expect(progressionReelle({ octets: 100, octetsTotaux: 100, etapes: 4, etapesTotales: 4 })).toBe(1)
  })
  it('sans octets à charger (sans WebGL), seules les étapes comptent', () => {
    expect(progressionReelle({ octets: 0, octetsTotaux: 0, etapes: 1, etapesTotales: 2 })).toBe(0.5)
  })
  it('est bornée même si un fichier dépasse sa taille annoncée', () => {
    expect(progressionReelle({ octets: 150, octetsTotaux: 100, etapes: 4, etapesTotales: 4 })).toBe(1)
  })
})

describe('avancerAffichage', () => {
  it('ne recule jamais', () => {
    expect(avancerAffichage(0.5, 0.2, 16)).toBe(0.5)
  })
  it('ne recule pas avec un pas de temps négatif (horodatage de la première image antérieur au départ)', () => {
    expect(avancerAffichage(0, 0.5, -8)).toBe(0)
    expect(avancerAffichage(0.3, 0.5, -16)).toBe(0.3)
  })
  it('rattrape la cible en douceur sans la dépasser', () => {
    const a = avancerAffichage(0, 1, 16)
    expect(a).toBeGreaterThan(0)
    expect(a).toBeLessThan(1)
    let v = 0
    for (let i = 0; i < 400; i++) v = avancerAffichage(v, 0.8, 16)
    expect(v).toBeLessThanOrEqual(0.8)
    expect(v).toBeGreaterThan(0.79)
  })
  it('ne dépend pas de la fréquence d\'images', () => {
    let a = 0
    for (let i = 0; i < 60; i++) a = avancerAffichage(a, 1, 1000 / 60)
    let b = 0
    for (let i = 0; i < 120; i++) b = avancerAffichage(b, 1, 1000 / 120)
    expect(a).toBeCloseTo(b, 2)
  })
})

describe('dureeMinimale', () => {
  it('1,2 s, ou 0,6 s pour une visite de moins de 24 h', () => {
    expect(dureeMinimale(false)).toBe(1200)
    expect(dureeMinimale(true)).toBe(600)
  })
})
