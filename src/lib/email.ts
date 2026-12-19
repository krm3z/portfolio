// Copie de l'email (barre du haut et contact). Si le presse-papiers est refusé, l'adresse est sélectionnée
// pour que le visiteur la copie lui-même, et le toast le dit.
export async function copierTexte(texte: string, repli: HTMLElement | null): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(texte)
    return true
  } catch {
    if (repli) {
      const selection = window.getSelection()
      const plage = document.createRange()
      plage.selectNodeContents(repli)
      selection?.removeAllRanges()
      selection?.addRange(plage)
    }
    return false
  }
}
