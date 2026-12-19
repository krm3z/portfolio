'use client'
// Bouton « Copier l'email » du contact : copie, puis toast « Email copié » annoncé aux lecteurs d'écran.
import { Copy } from 'lucide-react'
import { useTranslations } from 'next-intl'
import { useRef } from 'react'

import { copierTexte } from '@/lib/email'
import { annoncer } from '@/lib/toast'

export function CopierEmail({ email }: { email: string }) {
  const t = useTranslations('contact')
  const adresse = useRef<HTMLSpanElement>(null)
  return (
    <>
      <span ref={adresse} className="lecteur-seul">{email}</span>
      <button
        type="button"
        className="bouton bouton--secondaire bouton--petit"
        onClick={async () => annoncer((await copierTexte(email, adresse.current)) ? t('emailCopie') : t('copieImpossible'))}
      >
        <span>{t('copierEmail')}</span>
        <span className="bouton__icone" aria-hidden="true"><Copy width={14} height={14} strokeWidth={1.5} /></span>
      </button>
    </>
  )
}
