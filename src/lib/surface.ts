// Couleur du micro-texte posé sur la 3D pendant l'entrée (décisions de la phase 01, design/ambiance.json) :
// - état « jour » : texte night (le brouillard est presque blanc) ;
// - heure bleue : texte snow, avec un voile bas de 0,4 sous « Défiler » ;
// - nuit tombée : texte snow, sans voile.
// La couleur du texte ne peut pas s'interpoler (le gris du milieu serait illisible sur les deux fonds) : elle bascule
// d'un coup, au moment où snow devient plus lisible que night. Le voile, lui, s'interpole.
import ambiance from '@design/ambiance.json'

import { ambianceDeLEntree, type Chapitre } from './chapters'
import type { Etape } from './store'

export type Surface = 'clair' | 'sombre'

/** Ce que lisent les deux fonctions : un sous-ensemble du store, pour les tester sans lui. */
export interface EtatSurface {
  etape: Etape
  chapitre: Chapitre
  progression: number
  webgl: boolean | null
  mouvementReduit: boolean
}

/**
 * Ambiance t (0 jour → 2 nuit) à partir de laquelle le micro-texte passe en snow.
 * Mesuré sur les pixels rendus (captures making-of/phase-04/captures/etape09-ton) : en haut de l'écran, night et snow
 * se valent vers t = 0,88 (4,1:1 contre 3,95:1). Le calcul sur les couleurs de ambiance.json donnerait t = 1,1, mais
 * le rendu (AgX, exposition, vignettage) assombrit l'image. À revoir en phase 05, quand l'entrée deviendra un plan continu.
 */
export const BASCULE_TEXTE = 0.85

/** Voile bas de chaque état, lu dans design/ambiance.json : jour (t = 0), heure bleue (t = 1), nuit tombée (t = 2). */
const VOILES = [
  ambiance.jour.interface.voileBas,
  ambiance.candidates['heure-bleue'].interface.voileBas,
  ambiance.choisi.valeurs.interface.voileBas,
] as const

/** La 3D est-elle affichée derrière le micro-texte de l'entrée ? (sinon : image fixe de nuit, texte snow) */
function entreeEn3d(e: EtatSurface): boolean {
  return e.etape === 'site' && e.chapitre === 'entree' && e.webgl === true && !e.mouvementReduit
}

/** « clair » : fond clair derrière le micro-texte, qui passe en night (jetons [data-surface="clair"] de tokens.css). */
export function surfaceDuMicroTexte(e: EtatSurface): Surface {
  if (!entreeEn3d(e)) return 'sombre'
  return ambianceDeLEntree(e.progression) < BASCULE_TEXTE ? 'clair' : 'sombre'
}

/** Opacité du voile bas (0 à 0,4), interpolée entre les états ; seulement sous un texte snow. */
export function voileDuMicroTexte(e: EtatSurface): number {
  if (surfaceDuMicroTexte(e) === 'clair' || !entreeEn3d(e)) return 0
  const t = ambianceDeLEntree(e.progression)
  const i = Math.min(1, Math.floor(t))
  const debut = VOILES[i] ?? 0
  const fin = VOILES[i + 1] ?? 0
  return debut + (fin - debut) * (t - i)
}
