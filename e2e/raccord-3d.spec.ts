// Avec la 3D : la scène est compilée sous le loader, « Entrer » ouvre l'entrée sous un voile neige qui s'efface.
import { expect, test } from './fixtures'
import { attributRacine, entrer, suivreModeles } from './outils'

test('« Entrer » ouvre l’entrée en 3D, scène déjà prête, sous un voile neige qui s’efface', async ({ page }) => {
  const modeles = suivreModeles(page)
  await page.goto('/')
  await entrer(page)
  expect(await attributRacine(page, 'scene')).toBe('prete')
  await expect.poll(() => attributRacine(page, 'etape')).toBe('site')
  expect(await attributRacine(page, 'chapitre')).toBe('entree')
  await expect(page.locator('.scene canvas')).toBeVisible()
  await expect.poll(() => page.locator('.scene__voile').evaluate((e) => Number(getComputedStyle(e).opacity))).toBe(0)
  expect(modeles.some((u) => u.includes('exterior.glb'))).toBe(true)
})
