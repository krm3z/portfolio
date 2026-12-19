// Chapitres du site (CLAUDE.md, section E) : ordre, hauteurs de scroll et plan de caméra de chacun.
// Le loader n'est pas un chapitre de scroll : il recouvre la page avant « Entrer ».

export const CHAPITRES = ['entree', 'accueil', 'apropos', 'competences', 'parcours', 'projets', 'stack', 'contact'] as const
export type Chapitre = (typeof CHAPITRES)[number]

/** Chapitres de la barre de navigation (À PROPOS · COMPÉTENCES · PROJETS · CONTACT). */
export const CHAPITRES_NAVIGATION = ['apropos', 'competences', 'projets', 'contact'] as const satisfies readonly Chapitre[]

// Hauteurs de scroll du prompt (§ 8), en vh ; null : la hauteur suit le contenu (parcours) ou l'épinglage (projets).
const HAUTEURS: Record<Chapitre, number | { ordinateur: number; mobile: number } | null> = {
  entree: { ordinateur: 600, mobile: 450 },
  accueil: 120,
  apropos: 160,
  competences: 220,
  parcours: null,
  projets: null,
  stack: 140,
  contact: 120,
}

/** Hauteur CSS d'un chapitre (« 600vh »), ou null si elle suit le contenu. */
export function hauteurDuChapitre(chapitre: Chapitre, mobile: boolean): string | null {
  const h = HAUTEURS[chapitre]
  if (h === null) return null
  return `${typeof h === 'number' ? h : mobile ? h.mobile : h.ordinateur}vh`
}

export function estChapitre(valeur: string): valeur is Chapitre {
  return (CHAPITRES as readonly string[]).includes(valeur)
}

/** Chapitre visé par un lien profond (« #projets »), ou null. */
export function chapitreDepuisHash(hash: string): Chapitre | null {
  const id = hash.replace(/^#/, '')
  return estChapitre(id) ? id : null
}

export type Pose = 'assis' | 'frappe' | 'debout'
export type Plan = 'avant' | 'arriere'

export interface PlanCamera {
  /** Ancre de anchors.json (la variante _MOBILE est choisie au moment du cadrage). */
  ancre: string
  scene: 'exterieur' | 'interieur'
  pose: Pose
  /** arriere : la scène passe derrière le contenu, floue et assombrie (parcours, projets, stack). */
  plan: Plan
}

const PLANS: Record<Exclude<Chapitre, 'entree'>, PlanCamera> = {
  accueil: { ancre: 'ANCHOR_CAM_ACCUEIL', scene: 'interieur', pose: 'assis', plan: 'avant' },
  apropos: { ancre: 'ANCHOR_CAM_APROPOS', scene: 'interieur', pose: 'assis', plan: 'avant' },
  competences: { ancre: 'ANCHOR_CAM_COMPETENCES', scene: 'interieur', pose: 'frappe', plan: 'avant' },
  parcours: { ancre: 'ANCHOR_CAM_COMPETENCES', scene: 'interieur', pose: 'frappe', plan: 'arriere' },
  projets: { ancre: 'ANCHOR_CAM_COMPETENCES', scene: 'interieur', pose: 'frappe', plan: 'arriere' },
  stack: { ancre: 'ANCHOR_CAM_COMPETENCES', scene: 'interieur', pose: 'frappe', plan: 'arriere' },
  contact: { ancre: 'ANCHOR_CAM_CONTACT', scene: 'interieur', pose: 'debout', plan: 'avant' },
}

// Entrée (phase 04) : trois plans fixes par tiers, en coupe franche ; la phase 05 en fera un plan continu.
const PLANS_ENTREE = ['ANCHOR_CAM_GENESE', 'ANCHOR_CAM_LARGE', 'ANCHOR_CAM_ARRIVEE'] as const

/** Plan de caméra d'un chapitre pour une progression donnée (0 à 1). */
export function cameraDuChapitre(chapitre: Chapitre, progression: number): PlanCamera {
  if (chapitre !== 'entree') return PLANS[chapitre]
  const i = Math.min(2, Math.max(0, Math.floor(progression * 3)))
  return { ancre: PLANS_ENTREE[i] ?? 'ANCHOR_CAM_ARRIVEE', scene: 'exterieur', pose: 'assis', plan: 'avant' }
}

/** Ambiance pendant l'entrée : t de 0 (jour) à 2 (nuit tombée), en passant par l'heure bleue (dev/lib/ambiance.mjs). */
export function ambianceDeLEntree(progression: number): number {
  return Math.min(2, Math.max(0, progression * 2.4 - 0.2))
}
