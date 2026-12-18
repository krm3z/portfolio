# Phase 03 · Budgets des scènes

Généré par `node scripts/scene-optimiser.mjs` ; détail dans `poids.json`. Mémoire GPU : KTX2 UASTC transcodé à 1 octet par texel, plus un tiers pour les mipmaps. Triangles des rochers et sapins comptés une fois par instance. Les deux variantes ont les mêmes maillages ; le site choisira l'une ou l'autre à l'exécution (phase 05).

## Variante ordinateur (`public/models/`)

| Élément | Poids | Mémoire GPU | Triangles | Appels de dessin |
|---|---|---|---|---|
| exterior · texture bois-exterieur-normale (512×512) | 202 Ko | 341 Ko | | |
| exterior · texture bois-exterieur-couleur (512×512) | 206 Ko | 341 Ko | | |
| exterior · texture pierre-normale (256×256) | 80 Ko | 85 Ko | | |
| exterior · texture pierre-couleur (256×256) | 69 Ko | 85 Ko | | |
| exterior · texture lanterne-normale (256×256) | 57 Ko | 85 Ko | | |
| exterior · texture lanterne-couleur (256×256) | 46 Ko | 85 Ko | | |
| exterior · texture neige-normale (512×512) | 309 Ko | 341 Ko | | |
| exterior · texture neige-couleur-douce (512×512) | 131 Ko | 341 Ko | | |
| exterior · texture rocher-07-normale (512×512) | 285 Ko | 341 Ko | | |
| exterior · texture rocher-07-couleur (512×512) | 183 Ko | 341 Ko | | |
| exterior · texture bloc-01-normale (512×512) | 321 Ko | 341 Ko | | |
| exterior · texture bloc-01-couleur (512×512) | 231 Ko | 341 Ko | | |
| exterior · texture rocher-09-normale (512×512) | 286 Ko | 341 Ko | | |
| exterior · texture rocher-09-couleur (512×512) | 183 Ko | 341 Ko | | |
| exterior · texture donnees-terrain (1024×1024) | 585 Ko | 1 365 Ko | | |
| exterior · texture terrain-detail-couleur (1024×1024) | 759 Ko | 1 365 Ko | | |
| exterior · texture terrain-detail-roche (512×512) | 250 Ko | 341 Ko | | |
| **exterior.glb, tout compris** | **5 391 Ko** (budget 6 Mo) | 6 827 Ko | **137 565** | **29** |
| interior · texture CUISSON_DETAIL_8 (1024×1024) | 346 Ko | 1 365 Ko | | |
| interior · texture CUISSON_INTERIEUR_8 (2048×2048) | 1 843 Ko | 5 461 Ko | | |
| interior · texture cuir-normale (512×512) | 292 Ko | 341 Ko | | |
| interior · texture cuir-couleur (512×512) | 188 Ko | 341 Ko | | |
| interior · texture ecran-missions-ambre (1024×576) | 73 Ko | 768 Ko | | |
| interior · texture ombre-chaise (256×256) | 18 Ko | 85 Ko | | |
| **interior.glb, tout compris** | **3 057 Ko** (budget 3 Mo) | 8 363 Ko | **18 804** | **12** |
| avatar.glb (avatar assis) | 1 271 Ko | 6 827 Ko | 26 535 | 6 |
| avatar-coat.glb (avatar en manteau) | 375 Ko | 2 731 Ko | 11 643 | 4 |
| coat.glb (manteau sur cintre) | 66 Ko | 1 365 Ko | 3 999 | 1 |
| **Total avant l'accueil** | **9,92 Mo** (budget 10 Mo) | **25,5 Mo** (budget 150 Mo) | **198 546** | **52** (budget 150) |

| Contrôle | Résultat |
|---|---|
| exterior sous 6 mo | oui |
| interior sous 3 mo | oui |
| avant accueil sous 10 mo | oui |
| appels sous 150 | oui |
| textures sous 150 mo | oui |
| validation sans erreur | oui |
| validation exterior (gltf-validator) | 0 erreur, 47 avertissement(s) |
| validation interior (gltf-validator) | 0 erreur, 13 avertissement(s) |

## Variante mobile (`public/models/mobile/`)

| Élément | Poids | Mémoire GPU | Triangles | Appels de dessin |
|---|---|---|---|---|
| exterior · texture bois-exterieur-normale (512×512) | 202 Ko | 341 Ko | | |
| exterior · texture bois-exterieur-couleur (512×512) | 206 Ko | 341 Ko | | |
| exterior · texture pierre-normale (256×256) | 80 Ko | 85 Ko | | |
| exterior · texture pierre-couleur (256×256) | 69 Ko | 85 Ko | | |
| exterior · texture lanterne-normale (256×256) | 57 Ko | 85 Ko | | |
| exterior · texture lanterne-couleur (256×256) | 46 Ko | 85 Ko | | |
| exterior · texture neige-normale (512×512) | 309 Ko | 341 Ko | | |
| exterior · texture neige-couleur-douce (512×512) | 131 Ko | 341 Ko | | |
| exterior · texture rocher-07-normale (256×256) | 76 Ko | 85 Ko | | |
| exterior · texture rocher-07-couleur (256×256) | 54 Ko | 85 Ko | | |
| exterior · texture bloc-01-normale (256×256) | 80 Ko | 85 Ko | | |
| exterior · texture bloc-01-couleur (256×256) | 62 Ko | 85 Ko | | |
| exterior · texture rocher-09-normale (256×256) | 77 Ko | 85 Ko | | |
| exterior · texture rocher-09-couleur (256×256) | 54 Ko | 85 Ko | | |
| exterior · texture donnees-terrain (1024×1024) | 585 Ko | 1 365 Ko | | |
| exterior · texture terrain-detail-couleur (1024×1024) | 759 Ko | 1 365 Ko | | |
| exterior · texture terrain-detail-roche (256×256) | 66 Ko | 85 Ko | | |
| **exterior.glb, tout compris** | **4 123 Ko** (pas de budget propre) | 5 035 Ko | **137 565** | **29** |
| interior · texture CUISSON_DETAIL_8 (1024×1024) | 346 Ko | 1 365 Ko | | |
| interior · texture CUISSON_INTERIEUR_8 (1024×1024) | 533 Ko | 1 365 Ko | | |
| interior · texture cuir-normale (512×512) | 292 Ko | 341 Ko | | |
| interior · texture cuir-couleur (512×512) | 188 Ko | 341 Ko | | |
| interior · texture ecran-missions-ambre (1024×576) | 73 Ko | 768 Ko | | |
| interior · texture ombre-chaise (256×256) | 18 Ko | 85 Ko | | |
| **interior.glb, tout compris** | **1 747 Ko** (pas de budget propre) | 4 267 Ko | **18 804** | **12** |
| avatar.glb (avatar assis) | 1 271 Ko | 6 827 Ko | 26 535 | 6 |
| avatar-coat.glb (avatar en manteau) | 375 Ko | 2 731 Ko | 11 643 | 4 |
| coat.glb (manteau sur cintre) | 66 Ko | 1 365 Ko | 3 999 | 1 |
| **Total avant l'accueil** | **7,4 Mo** (budget 8 Mo) | **19,75 Mo** (budget 150 Mo) | **198 546** | **52** (budget 150) |

| Contrôle | Résultat |
|---|---|
| avant accueil sous 8 mo | oui |
| appels sous 150 | oui |
| textures sous 150 mo | oui |
| validation sans erreur | oui |
| validation exterior (gltf-validator) | 0 erreur, 47 avertissement(s) |
| validation interior (gltf-validator) | 0 erreur, 13 avertissement(s) |
