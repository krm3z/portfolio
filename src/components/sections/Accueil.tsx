// Accueil (référence B2 adaptée, mise en scène en phase 06) : nom, métier qui alterne, recherche, pitch.
import { getTranslations } from 'next-intl/server'

import type { Identite } from '@schema'

import { Chapitre } from './Chapitre'

/** Coupe le pitch autour du mot en ambre (« éclaire ») : seul ce mot porte l'accent. */
function decouperPitch(texte: string, mot: string): [string, string, string] {
  const i = texte.indexOf(mot)
  return i < 0 ? [texte, '', ''] : [texte.slice(0, i), mot, texte.slice(i + mot.length)]
}

export async function Accueil({ identite }: { identite: Identite }) {
  const t = await getTranslations()
  const [avant, mot, apres] = decouperPitch(identite.pitch.texte, identite.pitch.motAmbre)
  return (
    <Chapitre id="accueil" etiquette={t('chapitres.accueil')}>
      <div className="accueil">
        <div className="accueil__nom">
          <p className="accueil__bonjour">{t('accueil.bonjour')}</p>
          <h1 className="accueil__titre">{identite.nom}</h1>
        </div>
        <div className="accueil__metier">
          <p className="etiquette accueil__recherche">{t('accueil.avant')}</p>
          <ul className="accueil__mots" aria-label={identite.titre}>
            {identite.motsAlternes.map((m) => (
              <li key={m.texte} className={m.ambre ? 'accueil__mot accueil__mot--ambre' : 'accueil__mot'}>{m.texte}</li>
            ))}
          </ul>
        </div>
        <p className="accueil__pitch">
          {avant}
          {mot ? <span className="ambre">{mot}</span> : null}
          {apres}
        </p>
      </div>
    </Chapitre>
  )
}
