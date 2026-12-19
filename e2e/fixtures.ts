// Fixture commune : chaque test échoue s'il a provoqué une violation de CSP, une exception ou une erreur de console,
// sur toutes les pages visitées (la fonction exposée survit aux navigations, contrairement à une variable de page).
import { expect, test as base, type Page } from '@playwright/test'

export const test = base.extend<{ page: Page }>({
  page: async ({ page }, fournir) => {
    const problemes: string[] = []
    await page.exposeFunction('__signalerCsp', (texte: string) => problemes.push(`csp : ${texte}`))
    await page.addInitScript(() => {
      document.addEventListener('securitypolicyviolation', (e) => {
        const signaler = (window as unknown as { __signalerCsp?: (t: string) => void }).__signalerCsp
        signaler?.(`${e.violatedDirective} ${e.blockedURI}`)
      })
    })
    page.on('pageerror', (e) => problemes.push(`exception : ${e.message}`))
    page.on('console', (m) => { if (m.type() === 'error') problemes.push(`console : ${m.text()}`) })
    await fournir(page)
    expect(problemes, 'CSP, exceptions et erreurs de console').toEqual([])
  },
})

export { expect }
