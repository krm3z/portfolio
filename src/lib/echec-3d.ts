// Repli de la scène 3D : le visiteur garde le site complet, les images fixes de Blender remplacent la 3D.
// Appelé quand un modèle ne se charge pas (Scene.tsx) et quand le rendu plante (LimiteErreur3d).
import { portfolioStore } from './store'

export function signalerEchec3d(erreur: unknown): void {
  console.warn('scène 3D indisponible, images fixes à la place', erreur)
  portfolioStore.getState().definirChargement({ erreur: erreur instanceof Error ? erreur.message : String(erreur) })
  portfolioStore.getState().definir({ webgl: false })
}
