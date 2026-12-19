// Outils partagés des tests de bout en bout.
import { expect, type Locator, type Page, type Request } from '@playwright/test'

/** Requêtes vers les modèles 3D, relevées pendant tout le test. */
export function suivreModeles(page: Page): string[] {
  const modeles: string[] = []
  page.on('request', (r: Request) => {
    if (new URL(r.url()).pathname.startsWith('/models/')) modeles.push(r.url())
  })
  return modeles
}

/** Bouton « Entrer » du loader, par son nom accessible (français ou anglais). */
export function boutonEntrer(page: Page): Locator {
  return page.getByRole('button', { name: /^(Entrer sur le site|Enter the site)$/ })
}

/** Attend « Entrer » (fin du loader) et clique dessus. */
export async function entrer(page: Page): Promise<void> {
  const bouton = boutonEntrer(page)
  await expect(bouton).toBeVisible({ timeout: 90_000 })
  await bouton.click()
}

/** Attribut posé sur <html> par les sondes (étape, chapitre, 3d, scene...). */
export async function attributRacine(page: Page, nom: string): Promise<string | null> {
  return page.evaluate((n) => document.documentElement.getAttribute(`data-${n}`), nom)
}

/** Va à un chapitre par l'outil des builds de capture (window.__portfolio). */
export async function allerA(page: Page, chapitre: string): Promise<void> {
  await page.evaluate((c) => {
    const outils = (window as unknown as { __portfolio?: { goTo: (c: string, immediat?: boolean) => void } }).__portfolio
    if (!outils) throw new Error('window.__portfolio absent : build de capture requis')
    outils.goTo(c, true)
  }, chapitre)
}
