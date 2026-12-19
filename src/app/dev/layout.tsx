// Outils de développement (/dev/avatar, /dev/scene) : visionneuses R3F, introuvables en production.
import '@/styles/globals.css'

import { notFound } from 'next/navigation'
import type { ReactNode } from 'react'

export const metadata = { robots: { index: false, follow: false } }

export default function LayoutDev({ children }: { children: ReactNode }) {
  if (process.env.NODE_ENV === 'production' && process.env.NEXT_PUBLIC_OUTILS_CAPTURE !== '1') notFound()
  return (
    <html lang="fr">
      <body className="dev">{children}</body>
    </html>
  )
}
