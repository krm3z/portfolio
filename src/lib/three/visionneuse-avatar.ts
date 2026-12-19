// Éclairage de la visionneuse de l'avatar (/dev/avatar), repris tel quel de dev/avatar-viewer.mjs (phase 02) :
// hémisphérique faible (snow / night-2), principale douce devant à gauche, débouchage à droite, liseré ambre derrière.
// Intensité 3 pour le liseré : à 9, vu de dos, tout le dos virait à l'orange (règle de l'ambre).
export const LUMIERES_AVATAR = {
  fond: '#0E0F11', // night
  hemisphere: { ciel: '#EDEDEA', sol: '#16171A', intensite: 0.8 },
  principale: { couleur: '#FFFFFF', intensite: 3, position: [-2.2, 3, 3] },
  debouchage: { couleur: '#FFFFFF', intensite: 0.6, position: [3, 1.6, 2.2] },
  lisere: { couleur: '#F2A33A', intensite: 3, largeur: 0.3, hauteur: 1.4, position: [-1.2, 1.9, -1.6], vise: [0, 1.1, 0] },
} as const
