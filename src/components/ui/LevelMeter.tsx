// Indicateur de niveau : 3 barres de 14 × 4 px (maîtrisé 3, en progression 2, bases 1). Le texte porte l'information.
export function LevelMeter({ segments, libelle }: { segments: number; libelle: string }) {
  return (
    <span className="niveau" role="img" aria-label={libelle}>
      {[1, 2, 3].map((i) => (
        <span key={i} className={i <= segments ? 'niveau__barre niveau__barre--plein' : 'niveau__barre'} />
      ))}
    </span>
  )
}
