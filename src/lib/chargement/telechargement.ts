// Téléchargement des fichiers lourds avec suivi des octets reçus (le loader affiche une progression réelle).
// Les octets sont gardés en mémoire : la scène 3D les relit sans second téléchargement (src/lib/three/modeles.ts).
// Ce module n'importe pas three.js : il fait partie du bundle initial, léger.

const octetsParUrl = new Map<string, Promise<ArrayBuffer>>()
const recus = new Map<string, number>()
// Réseau figé : sans aucun octet reçu pendant 20 s, le téléchargement échoue et le loader passe aux images fixes.
// Délai entre deux morceaux, pas durée totale : une connexion lente mais vivante n'est jamais coupée.
const DELAI_SANS_DONNEES_MS = 20_000

/** Octets reçus jusqu'ici pour une adresse (0 si pas commencé). */
export function octetsRecus(url: string): number {
  return recus.get(url) ?? 0
}

/** Télécharge une adresse une seule fois ; les appels suivants rendent la même promesse. */
export function telecharger(url: string): Promise<ArrayBuffer> {
  const deja = octetsParUrl.get(url)
  if (deja) return deja
  const promesse = (async () => {
    const controle = new AbortController()
    let minuteur: ReturnType<typeof setTimeout> | undefined
    const relancer = () => {
      clearTimeout(minuteur)
      minuteur = setTimeout(() => controle.abort(new Error(`${url} : aucune donnée depuis ${DELAI_SANS_DONNEES_MS / 1000} s`)), DELAI_SANS_DONNEES_MS)
    }
    relancer()
    const morceaux: Uint8Array[] = []
    let total = 0
    try {
      const reponse = await fetch(url, { signal: controle.signal })
      if (!reponse.ok || !reponse.body) throw new Error(`${url} : ${reponse.status}`)
      const lecteur = reponse.body.getReader()
      for (;;) {
        const { done, value } = await lecteur.read()
        if (done) break
        relancer()
        morceaux.push(value)
        total += value.byteLength
        recus.set(url, total)
      }
    } finally {
      clearTimeout(minuteur)
    }
    const tout = new Uint8Array(total)
    let decalage = 0
    for (const m of morceaux) {
      tout.set(m, decalage)
      decalage += m.byteLength
    }
    return tout.buffer
  })()
  // En cas d'échec, on oublie la promesse et le compte partiel : un nouvel essai repart de zéro.
  promesse.catch(() => {
    octetsParUrl.delete(url)
    recus.delete(url)
  })
  octetsParUrl.set(url, promesse)
  return promesse
}
