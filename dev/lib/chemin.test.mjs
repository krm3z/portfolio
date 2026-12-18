// Tests du chemin de l'avatar : longueur, rééchantillonnage à pas fixe, position à une distance, durée de marche.
import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { dureeMarche, longueur, pointA, reechantillonner, VITESSE_MARCHE } from './chemin.mjs'

const enL = [[0, 0, 0], [3, 0, 0], [3, 4, 0]]

describe('chemin', () => {
  it('mesure la longueur d’une polyligne', () => {
    expect(longueur(enL)).toBeCloseTo(7, 12)
  })

  it('rééchantillonne à pas constant (à 1 mm près) en gardant les extrémités', () => {
    const points = reechantillonner(enL, 0.1)
    expect(points[0]).toEqual([0, 0, 0])
    expect(points.at(-1)).toEqual([3, 4, 0])
    for (let i = 1; i < points.length; i++) {
      const pas = Math.hypot(...points[i].map((v, k) => v - points[i - 1][k]))
      // Au coin, la corde est un peu plus courte que l'arc : on mesure sur la longueur parcourue.
      if (i !== 30) expect(Math.abs(pas - 0.1)).toBeLessThan(0.001)
    }
    expect(points).toHaveLength(71)
  })

  it('donne la position et la tangente à une distance donnée', () => {
    const { position, tangente } = pointA(enL, 5)
    position.forEach((v, i) => expect(v).toBeCloseTo([3, 2, 0][i], 12))
    tangente.forEach((v, i) => expect(v).toBeCloseTo([0, 1, 0][i], 12))
  })

  it('borne la distance aux extrémités', () => {
    expect(pointA(enL, -1).position).toEqual([0, 0, 0])
    expect(pointA(enL, 99).position).toEqual([3, 4, 0])
  })

  it('donne les mêmes points que le calcul Python (scripts/scene/chemin.py) sur PATH_AVATAR', () => {
    // Fixture écrite par `py scripts/scene/fixture_chemin.py` à partir des points de contrôle de scene-cotes.json
    const python = JSON.parse(readFileSync(new URL('./fixtures/chemin-python.json', import.meta.url), 'utf8'))
    expect(longueur(python.entree)).toBeCloseTo(python.longueur, 9)
    const points = reechantillonner(python.entree, python.pas)
    expect(points).toHaveLength(python.sortie.length)
    points.forEach((p, i) => p.forEach((v, k) => expect(Math.abs(v - python.sortie[i][k])).toBeLessThan(1e-9)))
    expect(dureeMarche(longueur(points))).toBeCloseTo(python.duree_s, 9)
  })

  it('calcule la durée de marche à 1,223 m/s', () => {
    expect(VITESSE_MARCHE).toBe(1.223)
    expect(dureeMarche(18)).toBeCloseTo(14.718, 3)
  })
})
