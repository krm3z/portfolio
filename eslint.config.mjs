// ESLint : règles de Next (Core Web Vitals + TypeScript), limitées au code du site.
// Les outils des phases 01 à 03 (design/, dev/, scripts/*.mjs) et .claude/ (copié de Lelon) ne sont pas lintés ici.
import { defineConfig, globalIgnores } from 'eslint/config'
import nextVitals from 'eslint-config-next/core-web-vitals'
import nextTs from 'eslint-config-next/typescript'

export default defineConfig([
  ...nextVitals,
  ...nextTs,
  {
    files: ['src/**/*.{ts,tsx}'],
    rules: {
      // Règle ECC : pas de console.log dans le code livré (console.warn/error restent permis pour les vrais incidents).
      'no-console': ['error', { allow: ['warn', 'error'] }],
    },
  },
  {
    // Frontière du bundle initial : three, fiber, drei et postprocessing ne s'importent que dans la scène 3D,
    // chargée après l'affichage du loader (budget : JS initial hors three < 250 Ko gzip).
    files: ['src/**/*.{ts,tsx}'],
    ignores: ['src/components/three/**', 'src/lib/three/**', 'src/lib/scene/**', 'src/app/dev/**'],
    rules: {
      'no-restricted-imports': ['error', {
        patterns: [{
          group: ['three', 'three/*', '@react-three/*', 'postprocessing'],
          message: 'three.js se charge uniquement dans src/components/three (import dynamique), jamais dans le bundle initial.',
        }],
      }],
    },
  },
  globalIgnores([
    '.next/**', 'out/**', 'build/**', 'next-env.d.ts',
    '.claude/**', 'design/**', 'dev/**', 'blender/**', 'making-of/**', 'references/**', 'content/**',
    'scripts/**/*.mjs', 'scripts/**/*.py', 'public/**', 'src/styles/general-sans.ts',
  ]),
])
