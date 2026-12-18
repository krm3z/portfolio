import { describe, expect, it } from 'vitest'
import { remplacerUneFois, retoucher } from './shader.mjs'

describe('retouches de shader', () => {
  it('remplace un morceau présent', () => {
    expect(remplacerUneFois('a\n#include <common>\nb', '#include <common>', 'X')).toBe('a\nX\nb')
  })

  it('échoue si le morceau manque, au lieu de ne rien faire', () => {
    expect(() => remplacerUneFois('void main() {}', '#include <common>', 'X')).toThrow(/introuvable : #include <common>/)
  })

  it('enchaîne les retouches dans l’ordre', () => {
    expect(retoucher('A B', [['A', 'C'], ['C B', 'D']])).toBe('D')
  })
})
