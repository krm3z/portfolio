'use client'
// Visionneuse de l'avatar en R3F (portage de dev/avatar-viewer.html) : modèles, clips, suivi de la souris.
// three.js par import dynamique, sans rendu serveur, comme sur le site.
import '@/styles/dev.css'

import dynamic from 'next/dynamic'

const VisionneuseAvatar = dynamic(() => import('@/components/three/dev/VisionneuseAvatar').then((m) => m.VisionneuseAvatar), { ssr: false })

export default function Page() {
  return <VisionneuseAvatar />
}
