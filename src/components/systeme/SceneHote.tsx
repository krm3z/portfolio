'use client'
// Hôte de la scène 3D : canvas fixe derrière le DOM. three.js n'est chargé qu'ici, par un import dynamique,
// après le premier affichage du loader. Une fois montée, la scène le reste (elle est seulement cachée hors de
// l'accueil). Sans WebGL 2 ou en mouvement réduit : rien n'est chargé, les images fixes prennent le relais ;
// de même si la scène plante (LimiteErreur3d).
import dynamic from 'next/dynamic'
import { useState } from 'react'

import { LimiteErreur3d } from '@/components/systeme/LimiteErreur3d'
import { usePathname } from '@/i18n/navigation'
import { usePortfolio } from '@/lib/store'

const Experience = dynamic(() => import('@/components/three/Experience'), { ssr: false, loading: () => null })

export function SceneHote() {
  const surAccueil = usePathname() === '/'
  const avec3d = usePortfolio((e) => e.webgl === true && !e.mouvementReduit)
  const [dejaMontee, setDejaMontee] = useState(false)
  // Arrivée directe sur /projets ou /making-of : ni loader ni three.
  if (surAccueil && avec3d && !dejaMontee) setDejaMontee(true)
  if (!dejaMontee) return null
  return (
    <div className="scene" data-active={surAccueil ? 'oui' : 'non'} aria-hidden="true">
      <LimiteErreur3d>
        <Experience actif={surAccueil && avec3d} />
      </LimiteErreur3d>
      {/* voile neige de la sortie du loader (chapitres.css) */}
      <div className="scene__voile" />
    </div>
  )
}
