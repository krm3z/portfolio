// Mouvement : courbes et durées lues dans design/motion.json (source de vérité de la phase 01), jamais recopiées.
import mouvement from '../../design/motion.json'

type Courbe = [number, number, number, number]

/** Courbes de Bézier au format Motion ([x1, y1, x2, y2]). */
export const COURBES = {
  outExpo: mouvement.courbes.outExpo.motion as Courbe,
  inOut: mouvement.courbes.inOut.motion as Courbe,
}

/** Durées de la DA, en millisecondes. */
export const DUREES = mouvement.durees as { micro: number; interface: number; apparition: number }

/** Durées en secondes, pour Motion et GSAP. */
export const secondes = (ms: number): number => ms / 1000

/** Toast : temps d'affichage (2,4 s). */
export const DUREE_TOAST_MS = mouvement.animations.toast.affichage

/** Lenis : lissage du défilement (0,08). */
export const LISSAGE_LENIS = mouvement.scroll.lenis.lerp

/** Fondu du loader vers la scène (prompt de la phase 04, § 6). */
export const DUREE_SORTIE_LOADER_MS = 600
