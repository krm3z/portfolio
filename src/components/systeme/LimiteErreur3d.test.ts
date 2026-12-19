import { afterEach, describe, expect, test, vi } from 'vitest'

import { portfolioStore } from '../../lib/store'
import { LimiteErreur3d } from './LimiteErreur3d'

describe("limite d'erreur de la scène 3D", () => {
  afterEach(() => vi.restoreAllMocks())

  test('une erreur de rendu retire la scène et passe le site aux images fixes', () => {
    vi.spyOn(console, 'warn').mockImplementation(() => {})
    portfolioStore.getState().definir({ webgl: true })

    expect(LimiteErreur3d.getDerivedStateFromError()).toEqual({ plantee: true })
    new LimiteErreur3d({ children: null }).componentDidCatch(new Error('shader invalide'))

    expect(portfolioStore.getState().webgl).toBe(false)
    expect(portfolioStore.getState().chargement.erreur).toBe('shader invalide')
  })
})
