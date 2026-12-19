// Statut d'un projet (Terminé, En cours, En ligne, Prochainement). « En cours » porte un point ambre qui pulse
// toutes les 2 s (boucle : arrêtée par le bouton pause et en mouvement réduit) ; le libellé porte l'information.
import type { StatutProjet } from '@schema'

export function StatusTag({ statut, libelle }: { statut: StatutProjet; libelle: string }) {
  return (
    <span className={`statut statut--${statut}`}>
      <span className="statut__point" aria-hidden="true" />
      {libelle}
    </span>
  )
}
