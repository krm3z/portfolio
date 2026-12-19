'use client'
// Limite d'erreur de la scène 3D. Sans elle, une erreur pendant le rendu (dans un composant de la scène ou dans
// une image) remontait jusqu'à la racine, et Next remplaçait toute la page par son écran d'erreur : la 3D aurait
// caché le contenu. Ici, la scène est retirée et le site passe aux images fixes, comme sans WebGL.
// React 19 n'a pas d'équivalent en fonction : une limite d'erreur reste une classe.
import { Component, type ReactNode } from 'react'

import { signalerEchec3d } from '@/lib/echec-3d'

interface Props {
  children: ReactNode
}

interface Etat {
  plantee: boolean
}

export class LimiteErreur3d extends Component<Props, Etat> {
  state: Etat = { plantee: false }

  static getDerivedStateFromError(): Etat {
    return { plantee: true }
  }

  componentDidCatch(erreur: Error): void {
    signalerEchec3d(erreur)
  }

  render(): ReactNode {
    return this.state.plantee ? null : this.props.children
  }
}
