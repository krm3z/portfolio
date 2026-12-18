# Phase 03 · Étapes L et L2 : corrections et test de réalisme (16/12/2026)

Demandé (`prompts/03-reponses-etape-ijk.md`) :

- L : halo de l'écran (bloom) réduit d'un tiers avec la lueur de la fenêtre ; chemise 12 à 15 % plus sombre sans toucher `avatar.glb` ; vérifier les coutures de cuisson et les corriger si elles sont réelles ; essayer un dégradé vertical sur la vitre vue de dehors.
- L2 : test de réalisme sur un petit périmètre (preuve, pas de refonte), même méthode de cuisson, rapport de poids, budget ordinateur de 12 à 15 Mo et version mobile plus légère. Arrêt avant M, N et O, rien de commité.

## L · Corrections

Planches : `etape-l/planche-avant-apres.webp` (fin de K contre fin de L) et `etape-l/planche-sphere.webp` (sphère de contrôle cuite avant et après la réparation des bords).

### a) Halo de l'écran

`dev/scene-viewer.mjs` : intensité et rayon du bloom × 2/3 (`ATTENUATION_BLOOM`). La lueur de la fenêtre passe par le même bloom et baisse avec lui. `ambiance.json` garde 1,2 et 0,65 jusqu'à la phase 05.

Luminance linéaire mesurée dans des cadres fixes (COMPÉTENCES) :

| Capture | Écran | Pixels saturés | Tête | Mur |
|---|---|---|---|---|
| Ordinateur, avant | 0,394 | 8,2 % | 0,0227 | 0,0820 |
| Ordinateur, après | 0,342 | 7,0 % | 0,0122 | 0,0463 |
| Mobile, avant | 0,283 | 5,0 % | 0,0169 | 0,0252 |
| Mobile, après | 0,240 | 4,4 % | 0,0082 | 0,0179 |
| Blender, ordinateur | 0,108 | 0 | 0,0008 | 0,0138 |

Le halo sur la tête baisse de moitié, celui du mur de 44 %. Les pixels encore saturés sont les barres du graphique. Sur mobile, le centre de l'écran n'est plus cramé et le graphique se lit (vérifié en agrandissant la capture).

### b) Chemise

Facteur 0,86 sur la couleur, dans le shader de la visionneuse : seuls les sommets dont l'os principal est le bassin, le dos, une épaule ou un bras, et seulement sur les texels clairs (le tissu, pas la peau ni les boutons). `avatar.glb` n'est pas touché.

| Zone (ACCUEIL) | Avant | Après | Rapport |
|---|---|---|---|
| Torse | 0,2333 | 0,2105 | × 0,902 |
| Manche | 0,2677 | 0,2432 | × 0,908 |
| Visage | | | × 1,004 (inchangé) |

Aucun bord visible au col. L'écart qui reste avec Blender sur le torse (× 1,63) vient de l'ombre du torse dans Blender, pas de la couleur.

### c) Coutures de cuisson : réelles

- Constat : Cycles assombrit de 24 % environ les 1 à 2 texels au bord de chaque îlot UV. Mesuré sur la sphère, en cuisson brute (−25 %) et débruitée (−24 %), avec toutes les marges essayées (EXTEND 8, ADJACENT_FACES 8 et 16 : −23 à −25 %). La sphère livrée à l'étape K montrait −14 % (10e centile : −26 %).
- Deuxième cause : le fond noir de l'atlas (43,8 % des texels) entrait dans les niveaux de mipmap du KTX2 et noircissait les bords vus de loin.
- Correction (`scripts/scene/cuisson.py`, `reparer_bords`) : la couverture exacte des triangles est calculée, les texels de bord (2 px) sont refaits depuis l'intérieur de l'îlot, puis tout le fond est rempli couche par couche. Marge de cuisson en EXTEND.
- Résultats :
  - coutures de la sphère : +0,24 % (10e centile : −1,3 %) ;
  - atlas de la cheminée : 10e centile de −35,6 % à −14,7 % (mesure bruitée par la texture de pierre) ;
  - mur de pierre d'ACCUEIL : ligne verticale la plus sombre de −3,8 niveaux sRGB à −1,0 (les creux de la texture elle-même dans Blender : −0,8).
- À l'œil : plus de fissures sur la sphère, de légères marches peu contrastées entre îlots.
- Coût : `interior.glb` passe de 2 385 à 2 640 Ko (+255 Ko : le fond rempli se compresse moins bien que le noir). Total avant l'accueil : 7,21 Mo (budget 8 Mo).
- Recuisson : 281 s (sphère, atlas, sommets ; texture du terrain gardée). Validation glTF : 0 erreur. Ancres : 31, au pire 0 mm. Chemin : 0,6 mm au pire.

### d) Vitre vue de dehors : dégradé gardé

Dégradé vertical sur l'émission de la vitre, dans le shader : × 1,55 en bas, × 0,68 au-dessus de 45 % de la hauteur. Profil pris sur le rendu de Blender. Pas de texture, aucun poids en plus.

Luminance de la vitre par bandes, du haut vers le bas, rapportée à la moyenne :

| Source | Bandes | Moyenne |
|---|---|---|
| Blender | 0,67 · 0,68 · 0,70 · 0,95 · 1,50 | 0,0860 |
| Sans dégradé | 0,99 · 0,99 · 0,99 · 1,03 · 0,99 | 0,1634 |
| Avec dégradé | 0,71 · 0,71 · 0,73 · 1,07 · 1,36 | 0,1603 (−2 %) |

La vitre n'est plus une plaque unie. Gardé. L'écart qui reste : dans Blender, on voit l'intérieur éclairé (avatar, bureau) à travers la vitre. C'est pour la phase 05.

## L2 · Test de réalisme

Planches : `etape-l2/planche-arrivee.webp` et `etape-l2/planche-accueil.webp`. Sur chacune : le site validé (après L) et le test, les détails agrandis, puis en mobile le site validé, le test et le test en version mobile. Le site validé n'a pas changé : le test sort dans `dev/test-l2/` (hors Git), la visionneuse le charge avec `?modeles=test-l2` ou `?modeles=test-l2-mobile`.

### Ce qui change

Extérieur (ARRIVÉE), `scripts/scene/test_l2.py` :

- Rochers : les 8 rochers vus à ARRIVÉE passent sur des maillages fins. Mêmes scans Poly Haven (rock_07, rock_09, boulder_01), 4 000 triangles au lieu de 700, textures à 512 px au lieu de 256.
- Sapins : SAPIN_13 (derrière la cheminée) et SAPIN_06 (le sapin entier à droite de la cabane) prennent un sapin modélisé en volume (`sapin_volume`, 8 710 triangles, une seule fois dans le GLB grâce aux instances). Il a une vingtaine d'étages de branches en toit, des bords dentelés, un dessous sombre et de la neige sur le dessus. SAPIN_12 est caché par la cabane : il garde son modèle.
- Terrain, jusqu'à 35 m de la cabane (fondu jusqu'à 50 m), `dev/terrain-detail.mjs` :
  - neige : photo snow_02 en 2K, tuile de 3 m, relue à 14 m contre la répétition, contraste 0,45 comme dans Blender ;
  - normales : celles de la neige de la cabane, partagées ;
  - roche : aerial_rocks_02 (tuile de 4 m), avec le bord net de Blender et des plaques de neige.

  Avant, la visionneuse mêlait deux couleurs unies selon le masque flou de la roche : c'étaient les taches sombres floues.
- La texture de données du terrain est recuite avec ces rochers et ces sapins. Sans cela, l'ombre au pied du nouveau sapin gardait la forme de l'ancien.

Intérieur (ACCUEIL) : un second atlas de 2 048 px (`CUISSON_DETAIL`) pour la cheminée, l'âtre, la tablette, la bibliothèque et les poutres. Même cuisson que l'atlas principal : 1 024 échantillons, débruitage, réparation des bords. Même échelle de lumière aussi, donc un seul facteur dans le site.

| Objet | Texels par mètre, validé | Test |
|---|---|---|
| Cheminée (mur de pierre) | 170 | 332 |
| Âtre (dalle éclairée par le feu) | 151 | 296 |
| Tablette | 169 | 248 |
| Bibliothèque | 150 | 125 (−17 %, invisible à ACCUEIL : trop sombre) |
| Poutres | cuites par sommet, sans texture | 83 (hors du cadre d'ACCUEIL) |

Aucun nouvel asset : tout ce qui sert au test est déjà dans `blender/sources.json`, avec ses empreintes (rock_07, rock_09, boulder_01, snow_02, aerial_rocks_02, stacked_stone_wall, american_walnut_veneer, wood_planks_grey).

Pierre en 2K : pas utilisée. La photo de pierre à 1 024 px sur sa tuile de 1,8 m donne déjà 569 texels par mètre, plus que l'atlas (332). Une source en 2K ne se verrait pas à travers la cuisson : ici, c'est la densité de l'atlas qui limite, pas la photo.

### Résultat mesuré

Netteté : moyenne du laplacien absolu dans une même zone de l'image (plus c'est haut, plus c'est net). Référence : le rendu de Blender validé à la même caméra (étapes G et H).

| Zone | Site validé | Test | Blender |
|---|---|---|---|
| ARRIVÉE, neige du premier plan | 0,08 | 0,32 | 1,09 |
| ACCUEIL, pierre de la cheminée (haut) | 1,55 | 2,18 | 2,44 |
| ACCUEIL, pierre de la cheminée (bas) | 1,23 | 1,52 | 1,69 |
| ACCUEIL, âtre | 21,65 | 24,25 | 21,54 |
| ACCUEIL mobile, pierre : validé · test · test mobile | 1,71 | 1,85 · 1,71 | 2,29 |
| ARRIVÉE mobile, neige : validé · test · test mobile | 0,03 | 0,24 · 0,23 | |

À l'œil :

- rochers : les taches floues deviennent des affleurements de roche avec de la neige posée dessus (c'est le plus grand changement) ;
- sapins : plus d'effet papier découpé, on voit des branches et du volume ;
- neige : un grain fin, encore loin de Blender ;
- pierre et âtre : plus nets, de 64 % à 89 % de la netteté de Blender sur la pierre.

L'intérieur gagne moins que l'extérieur.

### Poids

| Élément | Site validé | Test ordinateur | Test mobile |
|---|---|---|---|
| exterior.glb | 3 029 Ko | 7 938 Ko (+4 909) | 4 123 Ko (+1 094) |
| · dont textures | 2 089 Ko | 6 730 Ko | 2 914 Ko |
| · dont géométrie et le reste | 941 Ko | 1 208 Ko (+267) | 1 208 Ko |
| interior.glb | 2 640 Ko | 4 315 Ko (+1 675) | 1 925 Ko (−715) |
| avatars (phase 02, inchangés) | 1 712 Ko | 1 712 Ko | 1 712 Ko |
| **Total avant l'accueil** | **7,21 Mo** | **13,64 Mo** | **7,58 Mo** |
| Mémoire des textures (GPU) | 21,0 Mo | 33,5 Mo | 19,7 Mo |
| Triangles (scènes et avatars) | 155 598 | 198 500 | 198 500 |
| Appels de dessin (somme des GLB) | 47 | 53 | 53 |
| Appels de dessin mesurés, ARRIVÉE · ACCUEIL | 21 · 32 | 25 · 36 | 25 · 36 |
| Images par seconde (ce PC) | 60 | 60 | 60 |

- Postes de l'extérieur (ordinateur) : couleur de la neige 2K, 3 307 Ko ; textures des rochers à 512 px, 1 489 Ko au lieu de 403 ; roche du terrain, 250 Ko ; maillages fins et sapin, 267 Ko.
- Intérieur : l'atlas de détail, 1 639 Ko en 2K et 504 Ko en 1K.
- Version mobile : couleur de la neige à 1 024 px, rochers et roche du terrain à 256 px, les deux atlas cuits à 1 024 px. Sur mobile, l'atlas de détail en 1K a la densité de l'atlas validé en 2K : la pierre reste aussi nette que sur le site validé (1,71), et la neige garde son grain.
- Temps :
  - Blender, 120 s en tout : atlas de détail 107 s (1 024 échantillons), texture du terrain 8,5 s, rochers 0,8 s, export 0,9 s ;
  - optimisation : 34 s pour l'ordinateur, 22 s pour le mobile.
- Contrôles :
  - validation glTF : 0 erreur sur les quatre GLB ; avertissements seulement sur le type KTX2 ;
  - `scene-verifier.mjs` sur `dev/test-l2` et `dev/test-l2/mobile` : 31 ancres, pire écart 0 mm ; chemin à 0,6 mm ; genèse complète.

Essayé et écarté :

- Normales de la neige en 2K à part : 4 883 Ko, le poste le plus lourd. Contre les normales partagées (512 px), l'écart sur la neige du premier plan est de 0,12 niveau sRGB en moyenne (5 au plus) : invisible à la force 0,22 de Blender. Elles sont donc partagées.
- Rochers à 1 024 px : 1,7 Mo par modèle de rocher, pour des rochers vus à 35 m et plus. Gardés à 512 px.

### Budget proposé

- Ordinateur, 13,6 Mo (mesuré, dans la fourchette de 12 à 15 Mo) : tenable.
  - Il faut changer deux budgets de CLAUDE.md (section G) : 3 Mo par scène (extérieur 7,9 Mo, intérieur 4,3 Mo) et 8 Mo avant l'accueil. C'est ta décision.
  - Téléchargement : environ 2,3 s à 50 Mbit/s et 5,7 s à 20 Mbit/s.
  - Piste pour la phase 05 : charger d'abord l'extérieur et l'avatar en manteau (environ 8,3 Mo), puis l'intérieur pendant le scroll de l'entrée.
- Mobile, 7,6 Mo (mesuré, sous les 8 Mo actuels) : tenable. L'extérieur (4,0 Mo) reste au-dessus des 3 Mo par scène.
- Non vérifié :
  - images par seconde et décodage KTX2 sur un vrai téléphone de milieu de gamme (60 images par seconde mesurées sur ce PC seulement) ;
  - choix entre les deux versions à l'exécution (taille d'écran, mémoire) : à faire en phase 05.

### Ce que le test ne règle pas

- Neige : 29 % de la netteté de Blender. Dans Blender, le relief vient aussi d'une ondulation et d'une lumière rasante que la visionneuse n'a pas. Ce serait la prochaine piste, à décider.
- Mur de pierre d'ACCUEIL : la limite est la densité d'un atlas de 2 048 px. Pour la netteté de Blender, il faudrait environ 1 000 texels par mètre. Une autre méthode y arriverait : la lumière cuite seule, à faible résolution, multipliée dans le site par la photo de pierre répétée (2K). Elle change la méthode de cuisson. Elle n'est pas testée ici.
- Bibliothèque : 150 → 125 texels par mètre dans le test. À remonter si on garde l'atlas de détail.

## Adoption (16/12/2026)

Kerem valide le test et adopte une version allégée (`prompts/03-reponses-etape-l2.md`) : rochers fins, sapins en volume, détail de roche du terrain, neige en 1 024 px (au lieu de 2 048), atlas de la pierre en 1 024 px pour l'ordinateur et le mobile. La neige en 2K et l'atlas de détail en 2K sont abandonnés. Suite et mesures : `etape-m.md`.

Le script du test (`scripts/scene/test_l2.py`) est fondu dans la chaîne normale, puis retiré : sapin en volume et rochers fins dans `decor.py` (réglages dans `scene-cotes.json` → `decor`), atlas de la pierre dans `cuisson.py` et `export.py`, deux variantes dans `scene-optimiser.mjs`. Les fichiers du test restent hors Git dans `dev/test-l2/` (planches et mesures de cette page). La visionneuse ne charge plus `?modeles=test-l2` : elle charge `?modeles=mobile` (variante mobile adoptée).
