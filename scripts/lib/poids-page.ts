// Poids réellement téléchargé au premier chargement (cache vide), mesuré sur le réseau par Playwright :
// - « bloquant » : tout ce qui arrive avant que la pilule devienne « Entrer » (HTML, JS, CSS, polices, images,
//   exterior.glb, avatar-coat.glb, transcodeur KTX2) ;
// - « avant l'accueil » : en plus, ce qui arrive jusqu'à ce que l'intérieur soit prêt (interior.glb, avatar.glb, coat.glb).
// Tailles encodées (gzip de « next start » en local ; Vercel sert en brotli, un peu plus petit).
import type { Browser, BrowserContextOptions, Request } from 'playwright'

export interface Ligne {
  url: string
  categorie: string
  octets: number
  moment: 'bloquant' | 'avant-accueil'
}

export interface Bilan {
  bloquant: Record<string, number>
  avantAccueil: Record<string, number>
  lignes: Ligne[]
}

function categorie(requete: Request): string {
  const chemin = new URL(requete.url()).pathname
  if (chemin.startsWith('/models/')) return 'modèles'
  if (chemin.startsWith('/basis/') || chemin.startsWith('/draco/')) return 'décodeurs'
  if (/\.(woff2?|ttf|otf)$/.test(chemin)) return 'polices'
  if (chemin.startsWith('/images/') || requete.resourceType() === 'image') return 'images'
  if (chemin.startsWith('/audio/')) return 'sons'
  if (requete.resourceType() === 'document') return 'html'
  if (chemin.endsWith('.css')) return 'css'
  if (chemin.endsWith('.js')) return 'js'
  return 'autres'
}

function sommer(lignes: readonly Ligne[]): Record<string, number> {
  const totaux: Record<string, number> = {}
  for (const l of lignes) totaux[l.categorie] = (totaux[l.categorie] ?? 0) + l.octets
  totaux.total = lignes.reduce((s, l) => s + l.octets, 0)
  return totaux
}

const MIO = 1024 * 1024
export const enMio = (octets: number): string => `${(octets / MIO).toFixed(2)} Mio`

/** Charge la page dans un contexte neuf (cache vide), entre, attend l'intérieur ; renvoie les poids par moment. */
export async function mesurerPoidsPage(navigateur: Browser, url: string, ecran: BrowserContextOptions): Promise<Bilan> {
  const contexte = await navigateur.newContext(ecran)
  const page = await contexte.newPage()
  const lignes: Ligne[] = []
  const enCours: Promise<void>[] = []
  let moment: Ligne['moment'] = 'bloquant'
  page.on('requestfinished', (requete) => {
    const quand = moment
    enCours.push(
      requete.sizes().then((t) => {
        lignes.push({ url: requete.url(), categorie: categorie(requete), octets: t.responseBodySize + t.responseHeadersSize, moment: quand })
      }, () => undefined),
    )
  })
  await page.goto(url)
  await page.locator('.pilule__bouton').waitFor({ state: 'visible', timeout: 120_000 })
  moment = 'avant-accueil'
  await page.locator('.pilule__bouton').click()
  await page.waitForFunction(() => {
    const outils = (window as { __portfolio?: { etat: () => { chargement: { scenes: { interieur: boolean } } } } }).__portfolio
    return outils?.etat().chargement.scenes.interieur === true
  }, undefined, { timeout: 120_000 })
  await page.waitForTimeout(1500)
  await Promise.all(enCours)
  await contexte.close()
  const bloquant = lignes.filter((l) => l.moment === 'bloquant')
  return { bloquant: sommer(bloquant), avantAccueil: sommer(lignes), lignes }
}
