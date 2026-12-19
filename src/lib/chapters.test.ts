import { describe, expect, it } from 'vitest'

import { CHAPITRES, cameraDuChapitre, chapitreDepuisHash, hauteurDuChapitre } from './chapters'

describe('chapitres', () => {
  it('suivent l\'ordre de CLAUDE.md (section E), loader à part', () => {
    expect(CHAPITRES).toEqual(['entree', 'accueil', 'apropos', 'competences', 'parcours', 'projets', 'stack', 'contact'])
  })
  it('ont les hauteurs du prompt', () => {
    expect(hauteurDuChapitre('entree', false)).toBe('600vh')
    expect(hauteurDuChapitre('entree', true)).toBe('450vh')
    expect(hauteurDuChapitre('competences', false)).toBe('220vh')
    expect(hauteurDuChapitre('parcours', false)).toBeNull()
  })
  it('lisent un lien profond', () => {
    expect(chapitreDepuisHash('#projets')).toBe('projets')
    expect(chapitreDepuisHash('projets')).toBe('projets')
    expect(chapitreDepuisHash('#inconnu')).toBeNull()
    expect(chapitreDepuisHash('#loader')).toBeNull()
    expect(chapitreDepuisHash('')).toBeNull()
  })
})

describe('caméra par chapitre', () => {
  it('coupe l\'entrée en trois plans', () => {
    expect(cameraDuChapitre('entree', 0.1).ancre).toBe('ANCHOR_CAM_GENESE')
    expect(cameraDuChapitre('entree', 0.5).ancre).toBe('ANCHOR_CAM_LARGE')
    expect(cameraDuChapitre('entree', 0.9).ancre).toBe('ANCHOR_CAM_ARRIVEE')
  })
  it('garde la caméra des compétences en arrière-plan pour parcours, projets et stack', () => {
    for (const c of ['parcours', 'projets', 'stack'] as const) {
      expect(cameraDuChapitre(c, 0)).toMatchObject({ ancre: 'ANCHOR_CAM_COMPETENCES', plan: 'arriere', pose: 'frappe' })
    }
  })
  it('tourne l\'avatar vers son bureau pour les compétences, debout au contact', () => {
    expect(cameraDuChapitre('competences', 0).pose).toBe('frappe')
    expect(cameraDuChapitre('accueil', 0).pose).toBe('assis')
    expect(cameraDuChapitre('contact', 0)).toMatchObject({ ancre: 'ANCHOR_CAM_CONTACT', pose: 'debout', plan: 'avant' })
  })
})
