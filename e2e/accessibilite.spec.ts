// Contrôle automatique d'accessibilité (axe-core, WCAG 2.2 A et AA) : loader, accueil et ses chapitres, pages
// /projets, /projets/[slug], /making-of, en français et en anglais. Zéro violation attendue.
import AxeBuilder from '@axe-core/playwright'
import { type Page } from '@playwright/test'

import { expect, test } from './fixtures'
import { allerA, attributRacine, entrer } from './outils'

const NORMES = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']

async function analyser(page: Page): Promise<string[]> {
  // le canvas 3D est décoratif (aria-hidden) ; le curseur personnalisé suit la souris
  const resultat = await new AxeBuilder({ page }).withTags(NORMES).exclude('.scene').exclude('.curseur').analyze()
  return resultat.violations.map((v) => `${v.id} (${v.impact}) : ${v.nodes.map((n) => n.target.join(' ')).slice(0, 3).join(' | ')}`)
}

test('le loader ne présente aucune violation', async ({ page }) => {
  await page.goto('/')
  await expect(page.locator('.pilule__bouton')).toBeVisible({ timeout: 90_000 })
  expect(await analyser(page)).toEqual([])
})

for (const langue of ['', '/en']) {
  test(`les chapitres de l’accueil${langue ? ' en anglais' : ''} ne présentent aucune violation`, async ({ page }) => {
    await page.goto(`${langue}/`)
    await entrer(page)
    await expect.poll(() => attributRacine(page, 'etape')).toBe('site')
    // la scène, exclue de l'analyse, doit bien être cachée aux technologies d'assistance
    await expect(page.locator('.scene')).toHaveAttribute('aria-hidden', 'true')
    for (const chapitre of ['entree', 'accueil', 'competences', 'contact']) {
      await allerA(page, chapitre)
      await expect.poll(() => attributRacine(page, 'chapitre')).toBe(chapitre)
      expect(await analyser(page), chapitre).toEqual([])
    }
  })
}

for (const chemin of ['/projets', '/projets/nasa-data-pipeline', '/making-of']) {
  test(`${chemin} ne présente aucune violation`, async ({ page }) => {
    await page.goto(chemin)
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible()
    expect(await analyser(page)).toEqual([])
  })
}
