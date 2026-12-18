// Tests de l'interpolation d'ambiance : jour (t = 0) → heure bleue (t = 1) → nuit tombée (t = 2).
import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { etatAmbiance, hexVersLineaire, lineaireVersHex } from './ambiance.mjs'

const ambiance = JSON.parse(readFileSync(new URL('../../design/ambiance.json', import.meta.url), 'utf8'))
const etats = [ambiance.jour, ambiance.candidates['heure-bleue'], ambiance.choisi.valeurs]

describe('couleurs', () => {
  it('revient exactement à la couleur de départ après un aller-retour sRGB ↔ linéaire', () => {
    for (let n = 0; n < 256; n++) {
      const hex = '#' + n.toString(16).padStart(2, '0').toUpperCase().repeat(3)
      expect(lineaireVersHex(hexVersLineaire(hex))).toBe(hex)
    }
    expect(lineaireVersHex(hexVersLineaire('#F2A33A'))).toBe('#F2A33A')
  })
})

describe('états', () => {
  it('rend exactement les trois états à t = 0, 1 et 2', () => {
    etats.forEach((etat, t) => expect(etatAmbiance(ambiance, t)).toEqual(etat))
  })

  it('borne t entre 0 et 2', () => {
    expect(etatAmbiance(ambiance, -3)).toEqual(etats[0])
    expect(etatAmbiance(ambiance, 9)).toEqual(etats[2])
  })

  it('interpole la densité du brouillard et recalcule la visibilité à 95 %', () => {
    const milieu = etatAmbiance(ambiance, 0.5)
    expect(milieu.brouillard.densite).toBeCloseTo((0.062 + 0.018) / 2, 12)
    expect(milieu.brouillard.visibilite95).toBeCloseTo(1.7308 / 0.04, 1)
  })

  it('mélange les couleurs en linéaire, entre les deux extrêmes', () => {
    const [a, b] = [hexVersLineaire(etats[1].ciel.haut), hexVersLineaire(etats[2].ciel.haut)]
    const m = hexVersLineaire(etatAmbiance(ambiance, 1.5).ciel.haut)
    m.forEach((v, i) => {
      expect(v).toBeCloseTo((a[i] + b[i]) / 2, 2)
    })
  })

  it('fait apparaître les bandes de brume depuis une opacité nulle', () => {
    const quart = etatAmbiance(ambiance, 0.5).bandesBrume
    expect(quart).toHaveLength(1)
    expect(quart[0].hauteur).toBe(0.62)
    expect(quart[0].opacite).toBeCloseTo(0.175, 12)
    const troisQuarts = etatAmbiance(ambiance, 1.5).bandesBrume
    expect(troisQuarts).toHaveLength(2)
    expect(troisQuarts[1].opacite).toBeCloseTo(0.2, 12)
  })

  it('interpole les lumières et l’intensité de la fenêtre', () => {
    const e = etatAmbiance(ambiance, 1.5)
    expect(e.lumieres.interieure.intensite).toBeCloseTo(160, 9)
    expect(e.fenetre.intensiteEmissive).toBeCloseTo(4, 9)
    expect(e.toneMapping).toBe('AgX')
  })
})
