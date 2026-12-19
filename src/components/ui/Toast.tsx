'use client'
// Toast : message bref (2,4 s) en bas au centre, annoncé par une région aria-live toujours présente dans le DOM.
import { useEffect, useState } from 'react'

import { DUREE_TOAST_MS } from '@/lib/motion'
import { EVENEMENT_TOAST } from '@/lib/toast'

const DUREE_MS = DUREE_TOAST_MS

export function Toast() {
  const [message, setMessage] = useState('')
  useEffect(() => {
    let minuteur: ReturnType<typeof setTimeout> | undefined
    let image = 0
    const surToast = (e: Event) => {
      const texte = (e as CustomEvent<string>).detail
      setMessage('')
      // Vider puis remplir : un même message répété est annoncé à nouveau.
      cancelAnimationFrame(image)
      image = requestAnimationFrame(() => setMessage(texte))
      clearTimeout(minuteur)
      minuteur = setTimeout(() => setMessage(''), DUREE_MS)
    }
    window.addEventListener(EVENEMENT_TOAST, surToast)
    return () => {
      window.removeEventListener(EVENEMENT_TOAST, surToast)
      clearTimeout(minuteur)
      cancelAnimationFrame(image)
    }
  }, [])
  return (
    <div className="toast" role="status" aria-live="polite" aria-atomic="true" data-visible={message ? 'oui' : 'non'}>
      {message}
    </div>
  )
}
