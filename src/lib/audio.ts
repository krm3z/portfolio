// Son du site (Web Audio). Coupé par défaut ; le contexte audio n'est créé qu'au premier geste du visiteur
// (clic sur « Entrer » ou sur le bouton son), comme l'exigent les navigateurs.
// Chaque chapitre a son mélange de boucles (vent, feu, clavier) ; on passe de l'un à l'autre en 1,5 s.
// Un son absent (fichier pas encore fourni) est simplement ignoré : la liste vient du manifeste du build.
import type { Chapitre } from './chapters'

export const SONS_EN_BOUCLE = ['vent', 'feu', 'clavier'] as const
export const SONS_PONCTUELS = ['porte', 'clic'] as const
export type SonBoucle = (typeof SONS_EN_BOUCLE)[number]
export type SonPonctuel = (typeof SONS_PONCTUELS)[number]
export type Son = SonBoucle | SonPonctuel

export const FONDU_CHAPITRE_S = 1.5
const FONDU_ACTIVATION_S = 0.6
const VOLUME_GENERAL = 0.8

/** Volume de chaque boucle (0 à 1) selon le chapitre : dehors le vent, dedans le feu, au bureau le clavier. */
export function melangeDuChapitre(chapitre: Chapitre): Record<SonBoucle, number> {
  switch (chapitre) {
    case 'entree':
      return { vent: 0.9, feu: 0, clavier: 0 }
    case 'competences':
      return { vent: 0.05, feu: 0.35, clavier: 0.5 }
    case 'parcours':
    case 'projets':
    case 'stack':
      return { vent: 0.05, feu: 0.3, clavier: 0.2 }
    default:
      return { vent: 0.1, feu: 0.55, clavier: 0 }
  }
}

/** Format lisible par ce navigateur : Ogg Vorbis si possible (plus léger), sinon MP3 (Safari). */
export function formatAudio(peutLire: (type: string) => string): 'ogg' | 'mp3' {
  return peutLire('audio/ogg; codecs="vorbis"') ? 'ogg' : 'mp3'
}

export interface MoteurAudio {
  /** Crée ou réveille le contexte audio : à appeler dans un gestionnaire de clic. */
  deverrouiller: () => void
  activer: (actif: boolean) => void
  chapitre: (chapitre: Chapitre) => void
  jouer: (son: SonPonctuel) => void
}

/** Moteur audio du site. `disponibles` : sons présents dans public/audio (manifeste du build). */
export function creerMoteurAudio(disponibles: readonly Son[]): MoteurAudio {
  let contexte: AudioContext | null = null
  let general: GainNode | null = null
  const gains = new Map<SonBoucle, GainNode>()
  const tampons = new Map<Son, Promise<AudioBuffer | null>>()
  let actif = false
  let chapitreCourant: Chapitre = 'entree'

  let minuteurSuspension: ReturnType<typeof setTimeout> | undefined

  function charger(son: Son): Promise<AudioBuffer | null> {
    const deja = tampons.get(son)
    if (deja) return deja
    const ctx = contexte
    const promesse = !ctx || !disponibles.includes(son)
      ? Promise.resolve(null)
      : fetch(`/audio/${son}.${formatAudio((t) => new Audio().canPlayType(t))}`)
        .then((r) => (r.ok ? r.arrayBuffer() : Promise.reject(new Error(`${son} : ${r.status}`))))
        .then((octets) => ctx.decodeAudioData(octets))
        .catch((e: unknown) => {
          console.warn('son indisponible', son, e)
          tampons.delete(son) // un nouvel essai reste possible
          return null
        })
    tampons.set(son, promesse)
    return promesse
  }

  async function demarrerBoucle(son: SonBoucle): Promise<void> {
    const tampon = await charger(son)
    if (!tampon || !contexte || !general || gains.has(son)) return
    const gain = contexte.createGain()
    gain.gain.value = 0
    gain.connect(general)
    const source = contexte.createBufferSource()
    source.buffer = tampon
    source.loop = true
    source.connect(gain)
    source.start()
    gains.set(son, gain)
    appliquerMelange()
  }

  function appliquerMelange(): void {
    if (!contexte) return
    const cible = melangeDuChapitre(chapitreCourant)
    const t = contexte.currentTime
    for (const [son, gain] of gains) {
      gain.gain.cancelScheduledValues(t)
      gain.gain.setValueAtTime(gain.gain.value, t)
      gain.gain.linearRampToValueAtTime(cible[son], t + FONDU_CHAPITRE_S)
    }
  }

  return {
    deverrouiller() {
      if (typeof AudioContext === 'undefined') return
      if (!contexte) {
        contexte = new AudioContext()
        general = contexte.createGain()
        general.gain.value = 0
        general.connect(contexte.destination)
      }
      if (contexte.state === 'suspended') contexte.resume().catch((e: unknown) => console.warn('audio : reprise refusée', e))
    },
    activer(valeur) {
      actif = valeur
      if (!contexte || !general) return
      const t = contexte.currentTime
      general.gain.cancelScheduledValues(t)
      general.gain.setValueAtTime(general.gain.value, t)
      general.gain.linearRampToValueAtTime(actif ? VOLUME_GENERAL : 0, t + FONDU_ACTIVATION_S)
      clearTimeout(minuteurSuspension)
      if (actif) {
        if (contexte.state === 'suspended') contexte.resume().catch((e: unknown) => console.warn('audio : reprise refusée', e))
        for (const son of SONS_EN_BOUCLE) void demarrerBoucle(son)
      } else {
        // Après le fondu de sortie, le contexte est suspendu : les boucles ne tournent plus pour rien.
        const ctx = contexte
        minuteurSuspension = setTimeout(() => { if (!actif) void ctx.suspend() }, FONDU_ACTIVATION_S * 1000)
      }
    },
    chapitre(valeur) {
      chapitreCourant = valeur
      appliquerMelange()
    },
    jouer(son) {
      if (!actif || !contexte || !general) return
      void charger(son).then((tampon) => {
        if (!tampon || !contexte || !general) return
        try {
          const source = contexte.createBufferSource()
          source.buffer = tampon
          source.connect(general)
          source.start()
        } catch (e: unknown) {
          console.warn('son non joué', son, e)
        }
      })
    },
  }
}
