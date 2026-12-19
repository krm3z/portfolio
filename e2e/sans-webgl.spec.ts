// Sans WebGL : le loader fonctionne jusqu'à « Entrer », aucun modèle n'est demandé, chaque chapitre montre son image
// fixe et tout le contenu reste dans le DOM.
import { expect, test } from './fixtures'
import { attributRacine, entrer, suivreModeles } from './outils'

test('le site reste complet sans WebGL', async ({ page }) => {
  const modeles = suivreModeles(page)
  await page.goto('/')
  await expect.poll(() => attributRacine(page, '3d')).toBe('non')
  await entrer(page)
  await expect.poll(() => attributRacine(page, 'etape')).toBe('site')
  await expect(page.locator('canvas')).toHaveCount(0)
  for (const id of ['accueil', 'apropos', 'competences', 'parcours', 'projets', 'stack', 'contact']) {
    await expect(page.locator(`#${id} .chapitre__secours img`)).toHaveCount(1)
  }
  await expect(page.locator('#accueil .chapitre__secours img')).toBeVisible()
  // l'image a vraiment été décodée (pas seulement présente dans le DOM)
  for (const id of ['accueil', 'contact']) {
    const img = page.locator(`#${id} .chapitre__secours img`)
    await img.scrollIntoViewIfNeeded()
    await expect.poll(() => img.evaluate((i) => (i as HTMLImageElement).naturalWidth)).toBeGreaterThan(0)
  }
  await expect(page.getByRole('heading', { level: 1 })).toContainText('Kerem')
  expect(modeles).toEqual([])
})
