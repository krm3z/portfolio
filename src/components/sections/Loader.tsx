'use client'
// Loader (référence B1 adaptée) : fond neige, texte géant qui défile, pilule « CHARGEMENT 42 % » qui devient
// « ▌ ENTRER ». La progression est réelle : octets reçus de l'ensemble bloquant + étapes (polices, images, scène
// compilée), lissée, jamais en recul, affichée au moins 1,2 s (0,6 s pour une visite de moins de 24 h).
// Ce module n'importe pas three.js : la scène se charge à part (SceneHote) et signale qu'elle est compilée.
import { LazyMotion, m } from 'motion/react'
import { useLocale, useTranslations } from 'next-intl'
import { useCallback, useEffect, useRef, useState } from 'react'

import { avancerAffichage, dureeMinimale, progressionReelle } from '@/lib/chargement/progression'
import { ensembles, totalOctets } from '@/lib/chargement/ensembles'
import { octetsRecus, telecharger } from '@/lib/chargement/telechargement'
import { chapitreDepuisHash } from '@/lib/chapters'
import { allerAuChapitre, bloquerDefilement } from '@/lib/defilement'
import { COURBES, DUREE_SORTIE_LOADER_MS, DUREES, secondes } from '@/lib/motion'
import { CLE_SON, estVisiteRecente, lirePreference, noterVisite, stockageLocal } from '@/lib/preferences'
import { moteurAudio } from '@/lib/son'
import { portfolioStore, usePortfolio } from '@/lib/store'

import { SoundToggle } from '../ui/SoundToggle'

/** Image affichée juste après « Entrer » sans 3D : elle compte dans l'ensemble bloquant. */
function imageCritique(): string {
  return window.matchMedia('(orientation: portrait)').matches ? '/images/entree-still-mobile.webp' : '/images/entree-still.webp'
}

function chargerImage(src: string): Promise<void> {
  const img = new Image()
  img.src = src
  return img.decode().catch(() => undefined)
}

function contenuPrincipal(): HTMLElement | null {
  return document.getElementById('contenu')
}

interface SortiesChargement {
  pourcent: React.RefObject<HTMLSpanElement | null>
  barre: React.RefObject<HTMLDivElement | null>
  espace: string
  minimum: number
  /** appelé une fois, quand la progression affichée atteint 100 % après la durée minimale */
  termine: () => void
}

/**
 * Lance le chargement de l'ensemble bloquant et la boucle d'affichage (une écriture DOM par image, sans rendu
 * React). Renvoie la fonction d'arrêt, qui libère la boucle et l'abonnement au store.
 */
function demarrerChargement({ pourcent, barre, espace, minimum, termine }: SortiesChargement): () => void {
  let arret = false
  let image = 0
  let finScene: (() => void) | null = null
  const debut = performance.now()
  const s = portfolioStore.getState()
  const avec3d = s.webgl === true && !s.mouvementReduit
  const { bloquant } = ensembles(s.variante, avec3d)
  const octetsTotaux = totalOctets(bloquant)
  // Étapes : polices prêtes, puis la scène compilée (avec 3D) ou l'image fixe de l'entrée décodée (sans 3D).
  const etapes = { faites: 0, total: 2 }
  const franchir = () => { etapes.faites += 1 }

  void document.fonts.ready.then(franchir)
  if (!avec3d) void chargerImage(imageCritique()).then(franchir)
  else {
    // La scène se compile sous le loader ; « Entrer » n'apparaît qu'ensuite.
    if (portfolioStore.getState().chargement.scenePrete) franchir()
    else {
      finScene = portfolioStore.subscribe((e) => e.chargement.scenePrete, (prete) => {
        if (!prete) return
        franchir()
        finScene?.()
        finScene = null
      })
    }
    Promise.all(bloquant.map((f) => telecharger(f.url))).catch((erreur: unknown) => {
      if (arret) return
      // Échec réseau : on passe aux images fixes plutôt que de bloquer le visiteur.
      console.warn('chargement de la 3D impossible, images fixes à la place', erreur)
      portfolioStore.getState().definir({ webgl: false })
      portfolioStore.getState().definirChargement({ erreur: erreur instanceof Error ? erreur.message : String(erreur) })
      etapes.faites = etapes.total
    })
  }

  let affiche = 0
  let avant = performance.now()
  const pas = (t: number) => {
    if (arret) return
    const octets = bloquant.reduce((somme, f) => somme + Math.min(f.octets, octetsRecus(f.url)), 0)
    const erreur = portfolioStore.getState().chargement.erreur !== null
    const reelle = erreur ? 1 : progressionReelle({ octets, octetsTotaux, etapes: etapes.faites, etapesTotales: etapes.total })
    affiche = avancerAffichage(affiche, reelle, t - avant)
    avant = t
    const n = Math.floor(affiche * 100)
    if (pourcent.current) pourcent.current.textContent = `${n}${espace}%`
    barre.current?.setAttribute('aria-valuenow', String(n))
    if (affiche >= 1 && t - debut >= minimum) {
      portfolioStore.getState().definirChargement({ reelle, affichee: 1, termine: true, octetsBloquants: octetsTotaux })
      termine()
      return
    }
    image = requestAnimationFrame(pas)
  }
  image = requestAnimationFrame(pas)

  return () => {
    arret = true
    cancelAnimationFrame(image)
    finScene?.()
  }
}

/** Suit le chargement réel et écrit la valeur affichée dans le DOM, sans rendu React par image. */
function useChargement() {
  const locale = useLocale()
  const pourcent = useRef<HTMLSpanElement>(null)
  const barre = useRef<HTMLDivElement>(null)
  // Fin du chargement : null tant qu'il dure, puis l'état de la visite (récente ou non) pour le raccourci.
  const [fin, setFin] = useState<{ recente: boolean } | null>(null)

  useEffect(() => {
    // Retour à l'accueil par un lien interne alors que le visiteur est déjà entré : rien à charger ni à afficher.
    if (portfolioStore.getState().etape !== 'loader') return
    // Visite de moins de 24 h : loader plus court et raccourci vers l'accueil. Lu au montage (jamais au rendu
    // serveur, qui ne connaît pas le stockage du navigateur), puis la visite du jour est notée.
    const recente = estVisiteRecente(stockageLocal(), Date.now())
    noterVisite(stockageLocal(), Date.now())
    const espace = locale === 'fr' ? '\u00A0' : ''
    const sorties = { pourcent, barre, espace, minimum: dureeMinimale(recente), termine: () => setFin({ recente }) }

    // Builds de capture seulement : ?loader=42 fige la pilule (captures du loader à 0, 42 et 100 %).
    const fige = process.env.NEXT_PUBLIC_OUTILS_CAPTURE === '1' ? new URLSearchParams(window.location.search).get('loader') : null
    if (fige !== null) {
      const n = Math.min(100, Math.max(0, Number(fige) || 0))
      if (pourcent.current) pourcent.current.textContent = `${n}${espace}%`
      const image = n >= 100 ? requestAnimationFrame(() => setFin({ recente })) : 0
      return () => cancelAnimationFrame(image)
    }

    // Le chargement attend la sonde WebGL (Sondes) pour choisir la variante et l'ensemble bloquant.
    let arreter: (() => void) | null = null
    if (portfolioStore.getState().webgl !== null) arreter = demarrerChargement(sorties)
    const finSonde = portfolioStore.subscribe((e) => e.webgl, (w, avant) => {
      if (avant === null && w !== null && !arreter) arreter = demarrerChargement(sorties)
    })
    return () => {
      finSonde()
      arreter?.()
    }
  }, [locale])

  return { pret: fin !== null, visiteRecente: fin?.recente ?? false, pourcent, barre }
}

export function Loader() {
  const t = useTranslations('loader')
  const tNom = useTranslations('entree.microTexte')
  const bouton = useRef<HTMLButtonElement>(null)
  const [sortie, setSortie] = useState(false)
  const minuteurSortie = useRef(0)
  useEffect(() => () => window.clearTimeout(minuteurSortie.current), [])
  const reduit = usePortfolio((e) => e.mouvementReduit)
  const { pret, visiteRecente, pourcent, barre } = useChargement()

  // Ouverture : la page dessous est inerte et ne défile pas. Lien profond (#projets, posé sur <html> avant le
  // premier affichage) : le CSS cache déjà le loader, on va directement au chapitre ; la 3D arrive en fondu.
  // Retour à l'accueil par un lien interne (depuis /projets) : le visiteur est déjà entré, ou arrive sur un
  // chapitre précis ; le loader ne bloque rien et on va au chapitre demandé.
  useEffect(() => {
    const principal = contenuPrincipal()
    const racine = document.documentElement
    const dejaEntre = portfolioStore.getState().etape !== 'loader'
    // Chapitre dans l'adresse (sauf l'entrée) = lien profond : chargement direct de /#projets (déjà vu par le script
    // du layout) ou lien interne depuis /projets vers /#competences (que ce script ne voit pas).
    const depuisHash = chapitreDepuisHash(window.location.hash)
    const cible = depuisHash === 'entree' ? null : depuisHash
    if (dejaEntre) {
      if (cible) requestAnimationFrame(() => allerAuChapitre(cible, true))
      return
    }
    if (cible) {
      racine.dataset.lienProfond = cible
      portfolioStore.getState().definir({ etape: 'site', entered: true })
      requestAnimationFrame(() => allerAuChapitre(cible, true))
      return
    }
    if (principal) principal.inert = true
    bloquerDefilement(true)
  }, [])

  const entrer = useCallback((versAccueil: boolean) => {
    const s = portfolioStore.getState()
    if (s.etape !== 'loader') return
    // Geste du visiteur : le contexte audio peut naître ici. Le son reste coupé sauf choix gardé d'une visite.
    const moteur = moteurAudio()
    moteur.deverrouiller()
    if (lirePreference(stockageLocal(), CLE_SON) === '1') {
      s.definir({ son: true })
      moteur.activer(true)
    }
    s.definir({ etape: 'sortie-loader' })
    setSortie(true)
    minuteurSortie.current = window.setTimeout(() => {
      const principal = contenuPrincipal()
      if (principal) principal.inert = false
      // Mouvement réduit : après le fondu sur l'image de l'entrée, on arrive à l'accueil.
      if (versAccueil || portfolioStore.getState().mouvementReduit) allerAuChapitre('accueil', true)
      portfolioStore.getState().definir({ etape: 'site', entered: true })
      bloquerDefilement(false)
      principal?.focus({ preventScroll: true })
    }, DUREE_SORTIE_LOADER_MS)
  }, [])

  // « Entrer » prêt : focus automatique, et la touche Entrée fonctionne même si le focus est ailleurs.
  useEffect(() => {
    if (!pret) return
    bouton.current?.focus({ preventScroll: true })
    const surTouche = (e: KeyboardEvent) => {
      const surControle = e.target instanceof Element && e.target.closest('a, button, input, select, textarea')
      if (e.key === 'Enter' && !surControle) entrer(false)
    }
    window.addEventListener('keydown', surTouche)
    return () => window.removeEventListener('keydown', surTouche)
  }, [pret, entrer])

  const bascule = { duration: reduit ? 0 : secondes(DUREES.interface), ease: COURBES.outExpo }
  // Fonctions de Motion chargées à part (budget JS) : la pilule ne s'anime qu'à « Entrer », bien après leur arrivée.
  const fonctionsMotion = () => import('./fonctions-motion').then((r) => r.default)

  return (
    <section className="loader" data-surface="clair" data-sortie={sortie ? 'oui' : 'non'} aria-labelledby="loader-titre">
      <p id="loader-titre" className="loader__nom etiquette">{tNom('ligne2')}</p>
      <div className="loader__son">
        <SoundToggle sombre />
      </div>

      {/* Texte lu une fois ; la bande animée est cachée aux lecteurs d'écran (motion.json → defilementLoader) */}
      <p className="lecteur-seul">{t('texteDefilant')}</p>
      <div className="loader__bande" aria-hidden="true">
        <div className="loader__piste">
          <span>{t('texteDefilant')}&nbsp;</span>
          <span>{t('texteDefilant')}&nbsp;</span>
        </div>
      </div>

      <div className="loader__centre">
        <LazyMotion features={fonctionsMotion} strict>
        <m.div layout transition={bascule} className="pilule" data-pret={pret ? 'oui' : 'non'}>
          {pret ? (
            <m.button
              ref={bouton}
              type="button"
              className="pilule__bouton"
              aria-label={t('entrerLabel')}
              onClick={() => entrer(false)}
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={bascule}
            >
              <span className="pilule__curseur" aria-hidden="true" />
              <span className="pilule__texte">{t('entrer')}</span>
            </m.button>
          ) : (
            <div ref={barre} className="pilule__progression" role="progressbar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={0} aria-label={t('chargement')}>
              <span className="pilule__texte">{t('chargement')}</span>
              <span ref={pourcent} className="pilule__pourcent mono">0&nbsp;%</span>
              <span className="pilule__curseur pilule__curseur--clignote" aria-hidden="true" />
            </div>
          )}
        </m.div>
        </LazyMotion>
        {pret && visiteRecente ? (
          <button type="button" className="loader__raccourci" onClick={() => entrer(true)}>
            {t('allerAccueil')}
          </button>
        ) : null}
      </div>

      {/* Mouvement réduit : fondu sur l'image fixe de l'entrée avant d'arriver à l'accueil */}
      <picture className="loader__voile">
        <source media="(orientation: portrait)" srcSet="/images/entree-still-mobile.webp" />
        <img src="/images/entree-still.webp" alt="" width={1920} height={1080} loading="lazy" decoding="async" />
      </picture>
    </section>
  )
}
