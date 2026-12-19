// Déclarations de ambiance.mjs pour le site (phase 04) : le module ne change pas.
export interface EtatAmbiance {
  ciel: { haut: string; horizon: string }
  brouillard: { couleur: string; densite: number; visibilite95?: number }
  lumieres: {
    ambiante: { couleur: string; intensite: number }
    hemisphere: { ciel: string; sol: string; intensite: number }
    directionnelle: { couleur: string; intensite: number }
  }
  neige: { albedo: string }
  roche: { albedo: string }
  bois: { albedo: string }
  fenetre: { emissif: string; intensiteEmissive: number; emissionVitre?: number }
  exposition: number
  post: {
    bloom: { intensite: number; seuil: number; rayon: number }
    vignette: { decalage: number; obscurite: number }
  }
}
export function srgbVersLineaire(c: number): number
export function lineaireVersSrgb(c: number): number
export function hexVersLineaire(hex: string): [number, number, number]
export function lineaireVersHex(rgb: readonly number[]): string
export function etatAmbiance(ambiance: unknown, t: number): EtatAmbiance
