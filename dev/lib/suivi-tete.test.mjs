import { describe, expect, it } from 'vitest'

import {
  AMORTI,
  LIMITE_LACET,
  LIMITE_TANGAGE,
  amortir,
  anglesVises,
  decalageLocal,
  depuisAxeAngle,
  multiplier,
  repartir,
  rotationAvatar,
} from './suivi-tete.mjs'

function tourner(q, v) {
  const p = multiplier(multiplier(q, [...v, 0]), [-q[0], -q[1], -q[2], q[3]])
  return p.slice(0, 3)
}

function proches(a, b, precision = 6) {
  a.forEach((x, i) => expect(x).toBeCloseTo(b[i], precision))
}

describe('anglesVises', () => {
  it('borne le lacet à 35° et le tangage à 20°', () => {
    expect(anglesVises(3, -4)).toEqual({ lacet: LIMITE_LACET, tangage: -LIMITE_TANGAGE })
  })

  it('donne zéro au centre de l\'écran', () => {
    expect(anglesVises(0, 0)).toEqual({ lacet: 0, tangage: 0 })
  })
})

describe('repartir', () => {
  it('donne 40 % au cou et 60 % à la tête', () => {
    const r = repartir({ lacet: 30, tangage: -10 })
    expect(r.cou.lacet).toBeCloseTo(12)
    expect(r.tete.lacet).toBeCloseTo(18)
    expect(r.cou.tangage + r.tete.tangage).toBeCloseTo(-10)
  })
})

describe('amortir', () => {
  it('parcourt 5,5 % du chemin en 1/60 s', () => {
    expect(amortir(0, 100, 1 / 60)).toBeCloseTo(AMORTI * 100)
  })

  it('suit la même trajectoire à 30 et à 120 images par seconde', () => {
    let a = 0
    let b = 0
    for (let i = 0; i < 30; i += 1) a = amortir(a, 10, 1 / 30)
    for (let i = 0; i < 120; i += 1) b = amortir(b, 10, 1 / 120)
    expect(a).toBeCloseTo(b, 6)
  })

  it('ne dépasse jamais la cible', () => {
    expect(amortir(0, 1, 10)).toBeLessThanOrEqual(1)
  })
})

describe('rotationAvatar', () => {
  it('un lacet positif tourne le regard (+Z) vers la gauche de l\'avatar (+X)', () => {
    const regard = tourner(rotationAvatar({ lacet: 30, tangage: 0 }), [0, 0, 1])
    expect(regard[0]).toBeCloseTo(Math.sin(Math.PI / 6))
  })

  it('un tangage positif lève le regard', () => {
    const regard = tourner(rotationAvatar({ lacet: 0, tangage: 15 }), [0, 0, 1])
    expect(regard[1]).toBeGreaterThan(0.2)
  })
})

describe('decalageLocal', () => {
  it('fait tourner l\'os de la rotation voulue dans le repère de l\'avatar, quel que soit le parent', () => {
    const parent = multiplier(depuisAxeAngle([1, 2, 3], 70), depuisAxeAngle([0, 1, 0], -40))
    const local = depuisAxeAngle([0.3, -1, 0.2], 25)
    const voulue = rotationAvatar({ lacet: 20, tangage: 10 })
    const avant = multiplier(parent, local)
    const apres = multiplier(parent, multiplier(decalageLocal(parent, voulue), local))
    proches(apres, multiplier(voulue, avant))
  })

  it('ne change rien sans rotation', () => {
    const parent = depuisAxeAngle([0, 0, 1], 90)
    proches(decalageLocal(parent, [0, 0, 0, 1]), [0, 0, 0, 1])
  })
})
