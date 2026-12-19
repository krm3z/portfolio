'use client'
// Visionneuse des scènes en R3F (portage de dev/scene-viewer.html) : la vraie scène du site, pilotée à la main.
// three.js par import dynamique, sans rendu serveur, comme sur le site.
import '@/styles/dev.css'

import dynamic from 'next/dynamic'

const VisionneuseScene = dynamic(() => import('@/components/three/dev/VisionneuseScene').then((m) => m.VisionneuseScene), { ssr: false })

export default function Page() {
  return <VisionneuseScene />
}
