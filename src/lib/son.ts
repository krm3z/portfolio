// Moteur audio unique du site, créé à la demande (aucun son ni contexte audio avant un geste du visiteur).
import { creerMoteurAudio, type MoteurAudio, type Son } from './audio'
import { SONS_DISPONIBLES } from './chargement/ensembles'

let moteur: MoteurAudio | null = null

export function moteurAudio(): MoteurAudio {
  moteur ??= creerMoteurAudio(SONS_DISPONIBLES as readonly Son[])
  return moteur
}
