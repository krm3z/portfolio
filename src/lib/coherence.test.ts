// Garde-fous du site : contenu identique en structure dans les deux langues, aucune couleur en dur hors des tokens.
import { readdirSync, readFileSync, statSync } from 'node:fs'
import { join } from 'node:path'

import { describe, expect, it } from 'vitest'

import { getContenu, typographierArbre } from './content'

/** Toutes les clés d'un arbre JSON, en chemins (« loader.entrer »), sans les indices de tableaux. */
function cles(valeur: unknown, prefixe = ''): string[] {
  if (Array.isArray(valeur)) return valeur.flatMap((v) => cles(v, prefixe))
  if (valeur && typeof valeur === 'object') {
    return Object.entries(valeur).flatMap(([k, v]) => [`${prefixe}${k}`, ...cles(v, `${prefixe}${k}.`)])
  }
  return []
}

describe('contenu FR / EN', () => {
  const fr = getContenu('fr')
  const en = getContenu('en')
  it('mêmes clés dans les textes d\'interface', () => {
    expect(new Set(cles(en.ui))).toEqual(new Set(cles(fr.ui)))
  })
  it('mêmes projets, dans le même ordre, avec les mêmes statuts et pages', () => {
    const resume = (c: typeof fr) => c.projets.map((p) => [p.slug, p.statut, p.aUnePage, p.vedette, p.lien.url])
    expect(resume(en)).toEqual(resume(fr))
  })
  it('mêmes étapes de parcours, compétences et outils', () => {
    expect(en.parcours.map((e) => e.id)).toEqual(fr.parcours.map((e) => e.id))
    expect(en.competences.flatMap((g) => g.competences.map((c) => c.id))).toEqual(fr.competences.flatMap((g) => g.competences.map((c) => c.id)))
    expect(en.stack.outils.map((o) => [o.id, o.niveau])).toEqual(fr.stack.outils.map((o) => [o.id, o.niveau]))
  })
  it('chaque preuve de projet pointe vers un projet existant', () => {
    const slugs = new Set(fr.projets.map((p) => p.slug))
    const preuves = [...fr.competences.flatMap((g) => g.competences.flatMap((c) => c.preuves)), ...fr.stack.outils.flatMap((o) => o.preuves)]
    for (const p of preuves) if (p.type === 'projet') expect(slugs.has(p.slug)).toBe(true)
  })
})

// Les JSON de content/ sont convertis vers types/content.ts sans contrôle du compilateur (src/lib/content.ts) :
// ces tests vérifient à l'exécution les champs dont le site dépend.
describe('forme du contenu', () => {
  const STATUTS = ['termine', 'en-cours', 'en-ligne', 'prochainement']
  const CATEGORIES = ['data', 'ia', 'dev-web']
  for (const langue of ['fr', 'en'] as const) {
    const c = getContenu(langue)
    it(`${langue} : projets complets, slugs uniques, statuts et catégories connus, liens en https`, () => {
      expect(new Set(c.projets.map((p) => p.slug)).size).toBe(c.projets.length)
      for (const p of c.projets) {
        for (const champ of [p.slug, p.numero, p.titre, p.description]) expect(champ.trim()).not.toBe('')
        // la question manque seulement pour un projet « Prochainement » (Énergie : section F sans question)
        if (p.statut !== 'prochainement') expect(p.question.trim()).not.toBe('')
        expect(STATUTS).toContain(p.statut)
        expect(p.categories.length).toBeGreaterThan(0)
        for (const cat of p.categories) expect(CATEGORIES).toContain(cat)
        if (p.lien.url !== null) expect(p.lien.url).toMatch(/^https:\/\//)
      }
    })
    it(`${langue} : chaque preuve « parcours » pointe vers une étape existante`, () => {
      const etapes = new Set(c.parcours.map((e) => e.id))
      const preuves = [...c.competences.flatMap((g) => g.competences.flatMap((x) => x.preuves)), ...c.stack.outils.flatMap((o) => o.preuves)]
      for (const p of preuves) if (p.type === 'parcours') expect(etapes.has(p.id)).toBe(true)
    })
  }
})

describe('typographie du contenu', () => {
  it('apostrophe typographique et espace insécable avant les deux-points', () => {
    expect(typographierArbre({ t: "l'accueil : oui" }).t).toBe('l’accueil\u00A0: oui')
  })
  it('ne touche ni aux adresses ni aux identifiants', () => {
    const brut = { email: "a'b@c.fr", slug: "x'y", statut: 'en-cours', lien: { url: "https://x.fr/a'b" } }
    expect(typographierArbre(brut)).toEqual(brut)
  })
})

describe('couleurs', () => {
  // Toute couleur passe par les tokens (design/tokens.css) : pas de #hex, rgb() ni hsl() dans src/.
  const fichiers = (dossier: string): string[] =>
    readdirSync(dossier).flatMap((nom) => {
      const chemin = join(dossier, nom)
      return statSync(chemin).isDirectory() ? fichiers(chemin) : /\.(css|tsx)$/.test(nom) ? [chemin] : []
    })
  it('aucune couleur en dur dans src/components et src/styles', () => {
    const fautifs: string[] = []
    for (const f of [...fichiers('src/components'), ...fichiers('src/styles')]) {
      // Le grain est une image SVG encodée : sa matrice de couleurs n'est pas une couleur de l'interface.
      const texte = readFileSync(f, 'utf8').replace(/url\("data:image\/svg\+xml[^"]*"\)/g, '')
      const trouve = texte.match(/#[0-9a-fA-F]{3,8}\b|\brgba?\(|\bhsla?\(/g)
      if (trouve) fautifs.push(`${f} : ${trouve.join(', ')}`)
    }
    expect(fautifs).toEqual([])
  })
})
