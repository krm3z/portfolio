// Toute adresse inconnue sous une langue affiche la page 404 traduite de [locale]/not-found.tsx.
import { notFound } from 'next/navigation'

export default function AdresseInconnue() {
  notFound()
}
