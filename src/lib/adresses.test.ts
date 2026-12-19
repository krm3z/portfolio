import { describe, expect, test } from 'vitest'

import { alternatesPour } from './adresses'

describe('adresses de langue (hreflang et canonique)', () => {
  test("l'accueil français est à la racine, l'anglais sous /en", () => {
    expect(alternatesPour('fr', '')).toEqual({ canonical: '/', languages: { fr: '/', en: '/en', 'x-default': '/' } })
    expect(alternatesPour('en', '').canonical).toBe('/en')
  })

  test('chaque page désigne sa propre version dans l’autre langue, pas l’accueil', () => {
    expect(alternatesPour('en', '/projets/nasa-data-pipeline')).toEqual({
      canonical: '/en/projets/nasa-data-pipeline',
      languages: { fr: '/projets/nasa-data-pipeline', en: '/en/projets/nasa-data-pipeline', 'x-default': '/projets/nasa-data-pipeline' },
    })
  })
})
