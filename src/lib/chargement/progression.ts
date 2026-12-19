// Progression du loader : réelle (octets reçus + étapes franchies), lissée, qui ne recule jamais.

export interface EtatChargement {
  octets: number
  octetsTotaux: number
  /** étapes sans poids : polices prêtes, modèles analysés, scène compilée… */
  etapes: number
  etapesTotales: number
}

const PART_OCTETS = 0.9

/** Progression réelle entre 0 et 1 : 90 % pour les octets, 10 % pour les étapes. */
export function progressionReelle({ octets, octetsTotaux, etapes, etapesTotales }: EtatChargement): number {
  const partEtapes = etapesTotales > 0 ? Math.min(1, etapes / etapesTotales) : 1
  if (octetsTotaux <= 0) return partEtapes
  const partOctets = Math.min(1, octets / octetsTotaux)
  return Math.min(1, PART_OCTETS * partOctets + (1 - PART_OCTETS) * partEtapes)
}

// Vitesse de rattrapage : on comble 90 % de l'écart en 600 ms, quelle que soit la fréquence d'images.
const DEMI_VIE_MS = 600 / Math.log2(10)

/** Valeur affichée à l'image suivante : rattrape la cible sans la dépasser et ne recule jamais. */
export function avancerAffichage(affiche: number, cible: number, dtMs: number): number {
  // Pas de temps négatif possible à la première image (horodatage de l'image antérieur au départ) : on attend.
  if (cible <= affiche || dtMs <= 0) return affiche
  const reste = (cible - affiche) * 2 ** (-dtMs / DEMI_VIE_MS)
  const suivant = cible - reste
  // Dernier millième : on arrive pile sur la cible (sinon 100 % n'arriverait jamais)
  return cible - suivant < 0.0005 ? cible : suivant
}

/** Durée minimale d'affichage du loader (prompt § 6) : 1,2 s, ou 0,6 s pour une visite de moins de 24 h. */
export function dureeMinimale(visiteRecente: boolean): number {
  return visiteRecente ? 600 : 1200
}
