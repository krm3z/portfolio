// Configuration de Next.js : langues (next-intl), Tailwind par Turbopack, en-têtes de sécurité et de cache.
import type { NextConfig } from 'next'
import createNextIntlPlugin from 'next-intl/plugin'

const avecLangues = createNextIntlPlugin('./src/i18n/request.ts')

const enDev = process.env.NODE_ENV !== 'production'
// Sur Vercel seulement : en local, « next start » sert en http et ces deux règles casseraient les tests.
const surVercel = process.env.VERCEL === '1'
// Les outils de capture (window.__portfolio, pages /dev) ne doivent jamais partir en ligne.
if (surVercel && process.env.NEXT_PUBLIC_OUTILS_CAPTURE === '1') {
  throw new Error('NEXT_PUBLIC_OUTILS_CAPTURE=1 est interdit sur Vercel : outils de capture réservés aux builds locaux')
}

// CSP statique (sans nonce, choix validé par Kerem) : un nonce rendrait toutes les pages dynamiques.
// - 'unsafe-inline' pour les scripts : Next injecte ses données de rendu en ligne ;
// - 'wasm-unsafe-eval' : transcodeur KTX2 (basis) et décodeur meshopt sont en WebAssembly ;
// - blob: pour les workers des décodeurs ; aucun domaine extérieur (police, décodeurs et modèles sont servis ici).
const csp = [
  "default-src 'self'",
  `script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval'${enDev ? " 'unsafe-eval'" : ''}`,
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data: blob:",
  "font-src 'self'",
  `connect-src 'self' blob: data:${enDev ? ' ws: wss:' : ''}`,
  "worker-src 'self' blob:",
  "media-src 'self' blob:",
  "object-src 'none'",
  "base-uri 'none'",
  "form-action 'none'",
  "frame-ancestors 'none'",
  "manifest-src 'self'",
  ...(surVercel ? ['upgrade-insecure-requests'] : []),
].join('; ')

const securite = [
  { key: 'Content-Security-Policy', value: csp },
  { key: 'X-Content-Type-Options', value: 'nosniff' },
  { key: 'Referrer-Policy', value: 'strict-origin-when-cross-origin' },
  { key: 'Permissions-Policy', value: 'camera=(), microphone=(), geolocation=(), payment=(), usb=(), browsing-topics=()' },
  { key: 'X-Frame-Options', value: 'DENY' },
  { key: 'Cross-Origin-Opener-Policy', value: 'same-origin' },
  ...(surVercel ? [{ key: 'Strict-Transport-Security', value: 'max-age=63072000; includeSubDomains' }] : []),
]

// Worker du transcodeur KTX2 (public/basis/ktx2-worker.js) : sa propre CSP, la seule du site qui permette
// 'unsafe-eval' (le transcodeur, compilé avec embind, crée ses fonctions par new Function). Un worker servi par une
// adresse http reçoit la CSP de sa réponse, pas celle de la page ; il n'a accès ni au DOM ni aux cookies.
const cspWorkerKtx2 = "default-src 'none'; script-src 'self' 'unsafe-eval' 'wasm-unsafe-eval'"

const nextConfig: NextConfig = {
  reactStrictMode: true,
  // Builds de capture (NEXT_PUBLIC_OUTILS_CAPTURE=1) dans leur propre dossier : le build normal reste intact.
  distDir: process.env.NEXT_DIST_DIR ?? '.next',
  poweredByHeader: false,
  turbopack: {
    rules: {
      '*.css': { loaders: ['@tailwindcss/turbopack'], as: '*.css' },
    },
  },
  async headers() {
    return [
      { source: '/:chemin*', headers: securite },
      // Modèles : adresses versionnées par leur empreinte (?v=…, manifeste du build) → cache permanent.
      { source: '/models/:fichier*', headers: [{ key: 'Cache-Control', value: 'public, max-age=31536000, immutable' }] },
      { source: '/basis/:fichier*', headers: [{ key: 'Cache-Control', value: 'public, max-age=604800' }] },
      // après la règle générale : remplace sa CSP pour ce seul fichier
      { source: '/basis/ktx2-worker.js', headers: [{ key: 'Content-Security-Policy', value: cspWorkerKtx2 }] },
      { source: '/draco/:fichier*', headers: [{ key: 'Cache-Control', value: 'public, max-age=604800' }] },
      { source: '/images/:fichier*', headers: [{ key: 'Cache-Control', value: 'public, max-age=86400, stale-while-revalidate=604800' }] },
      { source: '/audio/:fichier*', headers: [{ key: 'Cache-Control', value: 'public, max-age=604800' }] },
    ]
  },
}

export default avecLangues(nextConfig)
