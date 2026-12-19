// 404 des adresses qui ne passent pas par une langue (fichier introuvable, par exemple).
// Les autres adresses inconnues affichent src/app/[locale]/not-found.tsx, traduite.
import '@/styles/globals.css'

import { GeistMono } from 'geist/font/mono'
import Link from 'next/link'

import { generalSans } from '@/styles/general-sans'
import { getContenu } from '@/lib/content'

export default function Introuvable() {
  const { erreur404 } = getContenu('fr').ui as { erreur404: Record<string, string> }
  return (
    <html lang="fr" className={`${generalSans.variable} ${GeistMono.variable}`}>
      <body>
        <main id="contenu" className="page-simple">
          <h1 className="page-simple__titre">{erreur404.titre}</h1>
          <p>{erreur404.texte}</p>
          <Link className="bouton bouton--secondaire" href="/">{erreur404.retour}</Link>
        </main>
      </body>
    </html>
  )
}
