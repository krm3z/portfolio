// Layout racine sans balisage : <html> et <body> sont posés par src/app/[locale]/layout.tsx (langue du document)
// et par src/app/dev/layout.tsx. Montage recommandé par next-intl quand la langue est le premier segment.
import type { ReactNode } from 'react'

export default function LayoutRacine({ children }: { children: ReactNode }) {
  return children
}
