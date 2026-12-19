// Petit canal d'annonces : un composant demande un toast, <Toast> l'affiche et l'annonce (aria-live).
export const EVENEMENT_TOAST = 'portfolio:toast'

export function annoncer(message: string): void {
  window.dispatchEvent(new CustomEvent<string>(EVENEMENT_TOAST, { detail: message }))
}
