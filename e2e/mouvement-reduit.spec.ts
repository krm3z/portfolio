// Mouvement réduit : pas de 3D (ni three.js ni modèles), l'intro est remplacée par l'image fixe de l'entrée, puis
// l'accueil ; uniquement des fondus (CLAUDE.md, section G).
import { expect, test } from './fixtures'
import { attributRacine, entrer, suivreModeles } from './outils'

test.use({ reducedMotion: 'reduce' })

test('le loader mène à l’accueil par un fondu sur l’image de l’entrée, sans rien charger de 3D', async ({ page }) => {
  const modeles = suivreModeles(page)
  await page.goto('/')
  await expect.poll(() => attributRacine(page, '3d')).toBe('non')
  await entrer(page)
  // fondu sur l'image fixe de l'entrée pendant la sortie du loader
  await expect(page.locator('.loader__voile img')).toBeVisible()
  await expect.poll(() => attributRacine(page, 'etape')).toBe('site')
  await expect.poll(() => attributRacine(page, 'chapitre')).toBe('accueil')
  await expect(page.locator('canvas')).toHaveCount(0)
  await expect(page.locator('#accueil .chapitre__secours img')).toBeVisible()
  await expect(page.getByRole('heading', { level: 1 })).toContainText('Kerem')
  expect(modeles).toEqual([])
})
