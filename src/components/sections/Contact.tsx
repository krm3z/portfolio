// Contact (référence B8 adaptée, phase 10) : nom, email avec copie, localisation, réseaux, crédit.
import { ArrowUpRight } from 'lucide-react'
import { getTranslations } from 'next-intl/server'

import type { Identite } from '@schema'

import { CopierEmail } from '../ui/CopierEmail'
import { Chapitre } from './Chapitre'

export async function Contact({ identite }: { identite: Identite }) {
  const t = await getTranslations()
  const nouvelOnglet = t('liensExternes.nouvelOnglet')
  return (
    <Chapitre id="contact" etiquette={t('chapitres.contact')}>
      <div className="contact">
        <h2 className="contact__nom">{identite.nom}</h2>
        <dl className="contact__colonnes">
          <div>
            <dt className="etiquette">{t('contact.email')}</dt>
            <dd>
              <a href={`mailto:${identite.email}`}>{identite.email}</a>
              <CopierEmail email={identite.email} />
            </dd>
          </div>
          <div>
            <dt className="etiquette">{t('contact.localisation')}</dt>
            <dd>{identite.localisation}</dd>
          </div>
          <div>
            <dt className="etiquette">{t('contact.reseaux')}</dt>
            <dd className="contact__reseaux">
              <a href={identite.liens.linkedin} target="_blank" rel="noopener noreferrer">
                LinkedIn <ArrowUpRight width={14} height={14} strokeWidth={1.5} aria-hidden="true" />
                <span className="lecteur-seul"> {nouvelOnglet}</span>
              </a>
              <a href={identite.liens.github} target="_blank" rel="noopener noreferrer">
                GitHub <ArrowUpRight width={14} height={14} strokeWidth={1.5} aria-hidden="true" />
                <span className="lecteur-seul"> {nouvelOnglet}</span>
              </a>
            </dd>
          </div>
        </dl>
        <p className="contact__credit etiquette">{t('contact.credit')}</p>
      </div>
    </Chapitre>
  )
}
