// Défilement par chapitres : un seul moteur (Lenis) branché sur le ticker GSAP, ScrollTrigger pour suivre les
// chapitres. Le store reçoit le chapitre et sa progression ; la 3D les lit dans sa boucle, sans rendu React.
// En mouvement réduit : défilement natif, sans Lenis (sauts instantanés vers les chapitres).
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import Lenis from 'lenis'

import type { Chapitre } from './chapters'
import { CHAPITRES } from './chapters'
import { LISSAGE_LENIS } from './motion'
import { courbeBezier } from './scroll'
import { portfolioStore } from './store'

gsap.registerPlugin(ScrollTrigger)

// Lissage du défilement validé par Kerem (0,08) ; saut vers un chapitre en 1,2 s, courbe ease-in-out de la DA.
const LISSAGE = LISSAGE_LENIS
const DUREE_SAUT_S = 1.2
const EASE_IN_OUT = courbeBezier(0.65, 0, 0.35, 1)
// Rattrapage des retards du ticker GSAP : coupé pendant le défilement (Lenis suit le temps réel), rétabli à l'arrêt.
const LISSAGE_RETARD_MS = 500
const LISSAGE_RETARD_AJUSTE_MS = 33

let lenis: Lenis | null = null
const declencheurs: ScrollTrigger[] = []
let suiviTicker: ((temps: number) => void) | null = null

/** Démarre le défilement et le suivi des chapitres. Renvoie la fonction d'arrêt. */
export function demarrerDefilement(reduit: boolean): () => void {
  arreterDefilement() // un seul moteur à la fois
  if (!reduit) {
    lenis = new Lenis({ lerp: LISSAGE, autoRaf: false })
    lenis.on('scroll', ScrollTrigger.update)
    suiviTicker = (temps) => lenis?.raf(temps * 1000)
    gsap.ticker.add(suiviTicker)
    gsap.ticker.lagSmoothing(0)
    // Loader encore ouvert : la page ne défile pas tant que le visiteur n'est pas entré.
    if (portfolioStore.getState().etape !== 'site') lenis.stop()
  }

  // Un déclencheur par chapitre : actif du haut de la section au bas de la section.
  for (const id of CHAPITRES) {
    const section = document.getElementById(id)
    if (!section) continue
    declencheurs.push(
      ScrollTrigger.create({
        trigger: section,
        start: 'top top',
        end: 'bottom bottom',
        onUpdate: (d) => ecrire(id, d.progress),
        onToggle: (d) => { if (d.isActive) ecrire(id, d.progress) },
      }),
    )
  }
  // Progression sur toute la page (lue par la 3D et la barre de progression).
  declencheurs.push(
    ScrollTrigger.create({ start: 0, end: 'max', onUpdate: (d) => ecrireGlobale(d.progress) }),
  )
  ScrollTrigger.refresh()
  // Les hauteurs de sections changent quand General Sans arrive : repères recalculés une fois les polices prêtes.
  void document.fonts.ready.then(() => { if (declencheurs.length) ScrollTrigger.refresh() })

  return arreterDefilement
}

function ecrire(id: Chapitre, progression: number): void {
  const { progressionGlobale, definirChapitre } = portfolioStore.getState()
  definirChapitre(id, progression, progressionGlobale)
}

function ecrireGlobale(globale: number): void {
  const { chapitre, progression, definirChapitre } = portfolioStore.getState()
  definirChapitre(chapitre, progression, globale)
}

export function arreterDefilement(): void {
  for (const d of declencheurs.splice(0)) d.kill()
  if (suiviTicker) {
    gsap.ticker.remove(suiviTicker)
    gsap.ticker.lagSmoothing(LISSAGE_RETARD_MS, LISSAGE_RETARD_AJUSTE_MS) // réglage par défaut de GSAP (pages /projets)
  }
  suiviTicker = null
  lenis?.destroy()
  lenis = null
}

/** Va au début d'un chapitre : en 1,2 s avec Lenis, instantanément en mouvement réduit ou si demandé. */
export function allerAuChapitre(id: Chapitre, immediat = false): void {
  const section = document.getElementById(id)
  if (!section) return
  // Le saut s'arrête pile au début de la section : ScrollTrigger ne la tient pas encore pour active (progression 0),
  // le chapitre est donc écrit à l'arrivée. Saut immédiat ou défilement natif : écrit tout de suite.
  if (lenis) {
    lenis.scrollTo(section, {
      duration: DUREE_SAUT_S,
      easing: EASE_IN_OUT,
      immediate: immediat,
      force: true,
      onComplete: () => ecrire(id, 0),
    })
  } else section.scrollIntoView({ behavior: 'auto', block: 'start' })
  if (immediat || !lenis) ecrire(id, 0)
}

/** Place le défilement à une progression donnée d'un chapitre (scripts de capture, phase 05). */
export function allerALaProgression(id: Chapitre, progression: number): void {
  const section = document.getElementById(id)
  if (!section) return
  const haut = section.getBoundingClientRect().top + window.scrollY
  const cible = haut + Math.max(0, section.offsetHeight - window.innerHeight) * progression
  if (lenis) lenis.scrollTo(cible, { immediate: true, force: true })
  else window.scrollTo(0, cible)
  ScrollTrigger.update()
}

/** Bloque ou libère le défilement (loader ouvert : pas de défilement de la page dessous). */
export function bloquerDefilement(bloque: boolean): void {
  if (lenis) {
    if (bloque) lenis.stop()
    else lenis.start()
  }
  document.documentElement.classList.toggle('defilement-bloque', bloque)
}
