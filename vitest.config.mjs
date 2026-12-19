// Configuration des tests (Vitest).
// Fonctions pures : design/, scripts/ et dev/ (phases 01 à 03), puis src/ (site, phase 04).
// Le dossier .claude/ (copié de Lelon, des milliers de fichiers) est exclu.
import { fileURLToPath } from 'node:url'

import { defineConfig } from 'vitest/config'

// Chemins absolus en barres obliques (Windows) : les alias se recollent au reste de l'import.
const racine = (chemin) => fileURLToPath(new URL(chemin, import.meta.url)).replace(/\\/g, '/')

export default defineConfig({
  resolve: {
    alias: [
      { find: /^@\/(.*)$/, replacement: `${racine('./src/')}$1` },
      { find: /^@content\/(.*)$/, replacement: `${racine('./content/')}$1` },
      { find: /^@design\/(.*)$/, replacement: `${racine('./design/')}$1` },
      { find: /^@visionneuse\/(.*)$/, replacement: `${racine('./dev/lib/')}$1` },
      { find: /^@schema$/, replacement: racine('./types/content.ts') },
    ],
  },
  test: {
    include: ['design/**/*.test.mjs', 'scripts/**/*.test.mjs', 'dev/**/*.test.mjs', 'src/**/*.test.ts'],
    exclude: ['**/node_modules/**', '.claude/**'],
    environment: 'node',
  },
})
