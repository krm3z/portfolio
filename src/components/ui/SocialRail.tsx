// Rail social, en bas à gauche, à partir de l'accueil (masqué pendant l'entrée et sur mobile) : référence B2.
import { Mail } from 'lucide-react'

import { IconeGithub, IconeLinkedin } from './Icones'

export interface TextesRail {
  github: string
  linkedin: string
  email: string
  nouvelOnglet: string
  libelle: string
}

export function SocialRail({ liens, email, textes }: { liens: { github: string; linkedin: string }; email: string; textes: TextesRail }) {
  return (
    <nav className="rail" aria-label={textes.libelle}>
      <a href={liens.github} target="_blank" rel="noopener noreferrer" aria-label={`${textes.github} ${textes.nouvelOnglet}`}>
        <IconeGithub />
      </a>
      <a href={liens.linkedin} target="_blank" rel="noopener noreferrer" aria-label={`${textes.linkedin} ${textes.nouvelOnglet}`}>
        <IconeLinkedin />
      </a>
      <a href={`mailto:${email}`} aria-label={`${textes.email} : ${email}`}>
        <Mail width={18} height={18} strokeWidth={1.5} aria-hidden="true" />
      </a>
    </nav>
  )
}
