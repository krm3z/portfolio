import { describe, expect, it } from 'vitest'

import { COURBES, DUREES, DUREE_TOAST_MS, LISSAGE_LENIS } from './motion'

describe('motion.ts lit design/motion.json', () => {
  it('courbe signature ease-out-expo', () => {
    expect(COURBES.outExpo).toEqual([0.16, 1, 0.3, 1])
    expect(COURBES.inOut).toEqual([0.65, 0, 0.35, 1])
  })
  it('durées de la DA', () => {
    expect(DUREES).toEqual({ micro: 200, interface: 450, apparition: 900 })
    expect(DUREE_TOAST_MS).toBe(2400)
    expect(LISSAGE_LENIS).toBe(0.08)
  })
})
