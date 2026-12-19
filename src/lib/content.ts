// Contenu du site : la seule source des textes est content/<langue>/*.json (règle « zéro invention »).
// Chaque texte passe une fois par typographier() (design/src/lib/html.mjs, la fonction testée de la phase 01) :
// apostrophe typographique, espaces insécables avant « : ; ! ? % » et entre un nombre et son unité.
// Utilisé côté serveur : les composants reçoivent des textes déjà prêts.
import type { Competences, Contenu, Identite, Parcours, Projet, Stack, UiTextes } from '@schema'

import competencesEn from '@content/en/competences.json'
import identiteEn from '@content/en/identite.json'
import parcoursEn from '@content/en/parcours.json'
import projetsEn from '@content/en/projets.json'
import stackEn from '@content/en/stack.json'
import uiEn from '@content/en/ui.json'
import competencesFr from '@content/fr/competences.json'
import identiteFr from '@content/fr/identite.json'
import parcoursFr from '@content/fr/parcours.json'
import projetsFr from '@content/fr/projets.json'
import stackFr from '@content/fr/stack.json'
import uiFr from '@content/fr/ui.json'
import { typographier } from '@design/src/lib/html.mjs'

import type { Langue } from '@/i18n/routing'

const SOURCES = {
  fr: { identite: identiteFr, projets: projetsFr, parcours: parcoursFr, competences: competencesFr, stack: stackFr, ui: uiFr },
  en: { identite: identiteEn, projets: projetsEn, parcours: parcoursEn, competences: competencesEn, stack: stackEn, ui: uiEn },
} as const

// Clés dont la valeur n'est pas un texte à afficher : on n'y touche pas (adresses, identifiants).
const CLES_BRUTES = new Set([
  'email', 'linkedin', 'github', 'fichier', 'lien', 'href', 'slug', 'id', 'visuel', 'url', 'source',
  // valeurs d'énumération (statut, catégories, type d'étape, niveau) : identifiants, pas du texte
  'statut', 'categories', 'type', 'niveau',
])

/** Applique la typographie à toutes les chaînes d'un arbre JSON, sauf aux adresses et identifiants. */
export function typographierArbre<T>(valeur: T, cle = ''): T {
  if (typeof valeur === 'string') return (CLES_BRUTES.has(cle) ? valeur : typographier(valeur)) as T
  if (Array.isArray(valeur)) return valeur.map((v) => typographierArbre(v, cle)) as T
  if (valeur && typeof valeur === 'object') {
    return Object.fromEntries(Object.entries(valeur).map(([k, v]) => [k, typographierArbre(v, k)])) as T
  }
  return valeur
}

const cache = new Map<Langue, Contenu>()

/** Tout le contenu d'une langue, typographié (calculé une fois par langue). */
export function getContenu(langue: Langue): Contenu {
  const deja = cache.get(langue)
  if (deja) return deja
  const s = SOURCES[langue]
  const contenu: Contenu = typographierArbre({
    identite: s.identite as Identite,
    projets: s.projets as unknown as Projet[],
    parcours: s.parcours as unknown as Parcours,
    competences: s.competences as unknown as Competences,
    stack: s.stack as unknown as Stack,
    ui: s.ui as UiTextes,
  })
  cache.set(langue, contenu)
  return contenu
}

/** Textes d'interface (ui.json) pour next-intl. */
export function textesInterface(langue: Langue): UiTextes {
  return getContenu(langue).ui
}
