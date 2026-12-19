import { describe, expect, it, vi } from 'vitest'

import { creerMagasin } from './store'

describe('magasin du portfolio', () => {
  it('commence au loader, son coupé', () => {
    const m = creerMagasin()
    expect(m.getState()).toMatchObject({ etape: 'loader', entered: false, son: false, chapitre: 'entree' })
  })
  it('fusionne le chargement sans perdre les autres champs', () => {
    const m = creerMagasin()
    m.getState().definirChargement({ reelle: 0.4 })
    m.getState().definirChargement({ affichee: 0.3 })
    expect(m.getState().chargement).toMatchObject({ reelle: 0.4, affichee: 0.3, termine: false })
  })
  it('ne notifie pas les abonnés quand le chapitre ne change pas', () => {
    const m = creerMagasin()
    const abonne = vi.fn()
    m.subscribe((e) => e.chapitre, abonne)
    m.getState().definirChapitre('entree', 0, 0)
    expect(abonne).not.toHaveBeenCalled()
    m.getState().definirChapitre('accueil', 0, 0.2)
    expect(abonne).toHaveBeenCalledWith('accueil', 'entree')
  })
})
