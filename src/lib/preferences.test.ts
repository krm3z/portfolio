import { describe, expect, it } from 'vitest'

import { CLE_VISITE, estVisiteRecente, noterVisite } from './preferences'

function stockage(valeurs: Record<string, string> = {}): Storage {
  const m = new Map(Object.entries(valeurs))
  return {
    getItem: (k: string) => m.get(k) ?? null,
    setItem: (k: string, v: string) => void m.set(k, v),
    removeItem: (k: string) => void m.delete(k),
    clear: () => m.clear(),
    key: () => null,
    get length() { return m.size },
  }
}

const H = 3600 * 1000

describe('visite récente', () => {
  it('vraie pendant 24 h après une visite', () => {
    const s = stockage()
    noterVisite(s, 1000)
    expect(estVisiteRecente(s, 1000 + 23 * H)).toBe(true)
    expect(estVisiteRecente(s, 1000 + 25 * H)).toBe(false)
  })
  it('fausse sans visite ou avec une valeur illisible', () => {
    expect(estVisiteRecente(stockage(), 0)).toBe(false)
    expect(estVisiteRecente(stockage({ [CLE_VISITE]: 'abc' }), 0)).toBe(false)
  })
  it('ne plante pas si le stockage est interdit (navigation privée)', () => {
    const interdit = { ...stockage(), getItem: () => { throw new Error('SecurityError') }, setItem: () => { throw new Error('QuotaExceeded') } } as Storage
    expect(estVisiteRecente(interdit, 0)).toBe(false)
    expect(() => noterVisite(interdit, 0)).not.toThrow()
    expect(estVisiteRecente(null, 0)).toBe(false)
  })
})
