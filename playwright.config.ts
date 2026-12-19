// Tests de bout en bout (Playwright) sur le build de capture, servi par scripts/servir-capture.mjs.
//   npm run e2e                  (E2E_BUILD=1 pour refaire le build avant)
// Trois projets : ordinateur et mobile avec la 3D (GPU activé comme pour les captures), et sans WebGL.
import { defineConfig } from '@playwright/test'

const PORT = 3200
const GPU = ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--force-color-profile=srgb']

export default defineConfig({
  testDir: 'e2e',
  timeout: 120_000,
  expect: { timeout: 15_000 },
  // une seule carte graphique : deux navigateurs à la fois au plus
  workers: 2,
  reporter: [['list']],
  use: {
    baseURL: `http://localhost:${PORT}`,
    launchOptions: { args: GPU },
    trace: 'retain-on-failure',
  },
  webServer: {
    command: `node scripts/servir-capture.mjs ${PORT}`,
    url: `http://localhost:${PORT}`,
    reuseExistingServer: false,
    timeout: 600_000,
  },
  projects: [
    { name: 'ordinateur', use: { viewport: { width: 1440, height: 900 } }, testIgnore: /sans-webgl/ },
    {
      name: 'mobile',
      use: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
      testIgnore: /sans-webgl/,
    },
    {
      name: 'sans-webgl',
      use: { viewport: { width: 1440, height: 900 }, launchOptions: { args: ['--disable-webgl', '--disable-3d-apis'] } },
      testMatch: /sans-webgl/,
    },
  ],
})
