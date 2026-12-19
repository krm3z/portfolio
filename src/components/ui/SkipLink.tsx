// Lien d'évitement : premier élément focusable de chaque page, visible au focus clavier.
export function SkipLink({ texte }: { texte: string }) {
  return (
    <a className="evitement" href="#contenu">
      {texte}
    </a>
  )
}
