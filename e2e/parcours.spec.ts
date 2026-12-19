// Parcours clés du site avec la 3D (ordinateur et mobile) : loader, chapitres, liens profonds, retour depuis
// /projets, langues, email, son, visite récente, clavier. La fixture vérifie la CSP et la console à chaque test.
import { expect, test } from './fixtures'
import { allerA, attributRacine, boutonEntrer, entrer } from './outils'

const EMAIL = 'keremuysal19@icloud.com'
const CLE_VISITE = 'portfolio:v1:derniere-visite'

test('le loader progresse sans reculer, reste au moins 1,2 s, puis propose « Entrer »', async ({ page }) => {
  // Chaque valeur affichée est relevée par un observateur posé avant le chargement (aucune valeur manquée).
  await page.addInitScript(() => {
    const releve = { valeurs: [] as number[], pret: null as number | null }
    Object.assign(window, { __releveLoader: releve })
    new MutationObserver(() => {
      const texte = document.querySelector('.pilule__pourcent')?.textContent
      const n = texte ? Number.parseInt(texte, 10) : Number.NaN
      if (Number.isFinite(n) && releve.valeurs.at(-1) !== n) releve.valeurs.push(n)
      if (releve.pret === null && document.querySelector('.pilule__bouton')) releve.pret = performance.now()
    }).observe(document, { subtree: true, childList: true, characterData: true })
  })
  await page.goto('/')
  await expect(boutonEntrer(page)).toBeVisible({ timeout: 90_000 })
  const releve = await page.evaluate(() => (window as unknown as { __releveLoader: { valeurs: number[]; pret: number } }).__releveLoader)
  expect(releve.pret).toBeGreaterThanOrEqual(1200)
  expect(releve.valeurs.length).toBeGreaterThan(5)
  expect(releve.valeurs.at(-1)).toBe(100)
  for (let i = 1; i < releve.valeurs.length; i++) expect(releve.valeurs[i]).toBeGreaterThanOrEqual(releve.valeurs[i - 1] ?? 0)
  await boutonEntrer(page).click()
  await expect.poll(() => attributRacine(page, 'etape')).toBe('site')
})

test('le loader en anglais affiche ses textes anglais', async ({ page }) => {
  await page.goto('/en')
  await expect(page.locator('html')).toHaveAttribute('lang', 'en')
  await expect(page.getByRole('progressbar', { name: 'Loading' })).toBeVisible()
  await entrer(page)
  await expect(page.getByRole('link', { name: 'Skip intro' })).toBeVisible()
})

test('« Passer l’intro » reste visible pendant l’entrée et mène à l’accueil', async ({ page }) => {
  await page.goto('/')
  await entrer(page)
  const passer = page.getByRole('link', { name: 'Passer l’intro' })
  await expect(passer).toBeVisible()
  await passer.click()
  await expect.poll(() => attributRacine(page, 'chapitre'), { timeout: 10_000 }).toBe('accueil')
})

test('les chapitres s’atteignent par la navigation', async ({ page }, info) => {
  await page.goto('/')
  await entrer(page)
  await expect.poll(() => attributRacine(page, 'etape')).toBe('site')
  await allerA(page, 'accueil')
  await expect.poll(() => attributRacine(page, 'chapitre')).toBe('accueil')
  if (info.project.name === 'mobile') {
    await page.getByRole('button', { name: 'Ouvrir le menu' }).click()
    await page.locator('.menu-mobile__panneau').getByRole('link', { name: 'Compétences' }).click()
    // le focus revient au bouton du menu quand le panneau se ferme
    await expect(page.getByRole('button', { name: 'Ouvrir le menu' })).toBeFocused()
  } else {
    await page.getByRole('navigation', { name: 'Chapitres' }).getByRole('link', { name: 'Compétences' }).click()
  }
  await expect.poll(() => attributRacine(page, 'chapitre'), { timeout: 10_000 }).toBe('competences')
  await expect(page).toHaveURL(/#competences$/)
  if (info.project.name !== 'mobile') {
    await expect(page.getByRole('navigation', { name: 'Chapitres' }).getByRole('link', { name: 'Compétences' })).toHaveAttribute('aria-current', 'location')
  }
})

test('un lien profond (/#projets) saute le loader et arrive sur le chapitre', async ({ page }) => {
  await page.goto('/#projets')
  await expect.poll(() => attributRacine(page, 'chapitre')).toBe('projets')
  await expect(page.locator('.pilule')).toBeHidden()
  await expect(page.getByRole('heading', { name: 'Mes projets' })).toBeVisible()
})

test('une adresse avec un chapitre inconnu garde le loader, sans erreur', async ({ page }) => {
  await page.goto('/#nimporte')
  await expect(boutonEntrer(page)).toBeVisible({ timeout: 90_000 })
})

test('retour à l’accueil depuis /projets par un lien interne : la page reste utilisable', async ({ page }) => {
  await page.goto('/')
  await entrer(page)
  await expect.poll(() => attributRacine(page, 'etape')).toBe('site')
  await page.goto('/projets')
  await page.getByRole('link', { name: /Retour à l.accueil|Accueil/ }).first().click()
  await expect(page).toHaveURL(/\/(#accueil)?$/)
  // ni inerte ni bloquée : le contenu se lit et la page défile
  await expect(page.locator('#contenu')).not.toHaveJSProperty('inert', true)
  await expect(page.locator('html')).not.toHaveClass(/defilement-bloque/)
  await expect(page.getByRole('heading', { level: 1 })).toContainText('Kerem')
})

test('le site passe en anglais et revient en français', async ({ page }) => {
  await page.goto('/#contact')
  await expect.poll(() => attributRacine(page, 'chapitre')).toBe('contact')
  await page.getByRole('link', { name: /Voir le site en anglais/ }).first().click()
  await expect(page).toHaveURL(/\/en\/?#contact$/)
  await expect(page.locator('html')).toHaveAttribute('lang', 'en')
  await page.getByRole('link', { name: /View the site in French/ }).first().click()
  await expect(page.locator('html')).toHaveAttribute('lang', 'fr')
})

test('l’email de la barre se copie et la copie est annoncée', async ({ page, context }, info) => {
  test.skip(info.project.name === 'mobile', 'pilule email de la barre : ordinateur seulement')
  await context.grantPermissions(['clipboard-read', 'clipboard-write'])
  await page.goto('/#accueil')
  await expect.poll(() => attributRacine(page, 'chapitre')).toBe('accueil')
  await page.locator('.barre').getByRole('button', { name: /Copier l.email/ }).click()
  await expect(page.getByRole('status')).toHaveText(/Email copié/)
  expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(EMAIL)
})

test('l’email du contact se copie et la copie est annoncée', async ({ page, context }) => {
  await context.grantPermissions(['clipboard-read', 'clipboard-write'])
  await page.goto('/#contact')
  await expect.poll(() => attributRacine(page, 'chapitre')).toBe('contact')
  await page.locator('#contact').getByRole('button', { name: /Copier l.email/ }).click()
  await expect(page.getByRole('status')).toHaveText(/Email copié/)
})

test('le son est coupé par défaut, s’active et se coupe', async ({ page }) => {
  await page.goto('/')
  await entrer(page)
  const son = page.locator('.barre').getByRole('button', { name: 'Activer le son' })
  await expect(son).toHaveAttribute('aria-pressed', 'false')
  await son.click()
  await expect(son).toHaveAttribute('aria-pressed', 'true')
  await son.click()
  await expect(son).toHaveAttribute('aria-pressed', 'false')
})

test('une visite de moins de 24 h propose d’aller directement à l’accueil', async ({ page }) => {
  await page.addInitScript((cle) => localStorage.setItem(cle, String(Date.now() - 3_600_000)), CLE_VISITE)
  await page.goto('/')
  await page.getByRole('button', { name: /Aller directement à l.accueil/ }).click()
  await expect.poll(() => attributRacine(page, 'chapitre')).toBe('accueil')
})

test('une visite de plus de 24 h ne propose pas le raccourci', async ({ page }) => {
  await page.addInitScript((cle) => localStorage.setItem(cle, String(Date.now() - 25 * 3_600_000)), CLE_VISITE)
  await page.goto('/')
  await expect(boutonEntrer(page)).toBeVisible({ timeout: 90_000 })
  await expect(page.getByRole('button', { name: /Aller directement à l.accueil/ })).toHaveCount(0)
})

// Page sans ancre : avec /#accueil, le navigateur commence la tabulation à l'ancre (comportement normal).
test('le lien d’évitement est le premier arrêt du clavier et mène au contenu', async ({ page }, info) => {
  test.skip(info.project.name === 'mobile', 'clavier : ordinateur')
  await page.goto('/projets')
  await page.keyboard.press('Tab')
  const lien = page.getByRole('link', { name: 'Aller au contenu' })
  await expect(lien).toBeFocused()
  // anneau de focus de la DA : 2 px
  expect(await lien.evaluate((e) => getComputedStyle(e).outlineWidth)).toBe('2px')
  await page.keyboard.press('Enter')
  await expect(page).toHaveURL(/#contenu$/)
})

test('une page de projet inconnue répond 404', async ({ request }) => {
  expect((await request.get('/projets/nimporte')).status()).toBe(404)
})

test('les cinq sons du manifeste se décodent dans le navigateur (mp3 et ogg)', async ({ page }, info) => {
  test.skip(info.project.name === 'mobile', 'décodage : une fois suffit')
  await page.goto('/projets')
  const durees = await page.evaluate(async () => {
    const contexte = new OfflineAudioContext(1, 44_100, 44_100)
    const resultat: Record<string, number> = {}
    for (const son of ['vent', 'feu', 'clavier', 'porte', 'clic']) {
      for (const ext of ['mp3', 'ogg']) {
        const octets = await (await fetch(`/audio/${son}.${ext}`)).arrayBuffer()
        resultat[`${son}.${ext}`] = (await contexte.decodeAudioData(octets)).duration
      }
    }
    return resultat
  })
  for (const [fichier, duree] of Object.entries(durees)) expect(duree, fichier).toBeGreaterThan(0.01)
})

test("l'état initial est posé avant la lecture du body : l'entrée a sa hauteur dès la première mise en page", async ({ page }, info) => {
  test.skip(info.project.name === 'mobile', 'même script sur les deux projets')
  // Régression : posé par <Script beforeInteractive>, l'état arrivait vers 110 ms, après la lecture du body.
  // L'entrée passait alors de 100svh à 600vh et poussait l'accueil (CLS de 1 dans Lighthouse).
  await page.addInitScript(() => {
    new MutationObserver((_liste, observateur) => {
      const entree = document.getElementById('entree')
      if (!entree) return
      ;(window as unknown as { __jsAvantEntree: boolean }).__jsAvantEntree = document.documentElement.classList.contains('js')
      observateur.disconnect()
    }).observe(document, { childList: true, subtree: true })
  })
  await page.goto('/')
  expect(await page.evaluate(() => (window as unknown as { __jsAvantEntree?: boolean }).__jsAvantEntree)).toBe(true)
})
