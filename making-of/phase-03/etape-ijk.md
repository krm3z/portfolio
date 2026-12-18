# Phase 03 · Étapes I, J et K : genèse, export et visionneuse (11/12/2026)

Demandé (réponse de l'étape H, `prompts/03-reponses-etape-h.md`) : genèse et chemin PATH_AVATAR (I) ; export des deux scènes, `anchors.json`, optimisation, validation à 0 erreur, `scene-verifier.mjs`, tableau des budgets (J) ; visionneuse `dev/scene-viewer.html` (K). Deux points imposés : refaire la texture de données du terrain (cause trouvée, pas de version provisoire) et donner l'écart entre la sphère de contrôle cuite et la même sphère éclairée par le code.

## I · Genèse et chemin

- `CABANE_FILAIRE` : 1 375 arêtes, dont 558 vives ; `CABANE_POINTS` : 1 200 points (graine 2026) ; matière `EMI_GENESE` (`scripts/scene/genese.py`).
- `PATH_AVATAR` : 178 points, 17,776 m, 14,53 s à 1,22 m/s (vitesse de walk), pente au plus 10 %. Le même chemin calculé en Python (Blender) et en JavaScript (`dev/lib/chemin.mjs`) : test croisé, 6 tests.

## J · Export, optimisation, vérification

### Texture de données du terrain

- Cause : la cuisson suit la couche UV active. Depuis l'étape G, la couche active du terrain, `UVMap`, est en mètres (elle répète les textures de neige tous les 3 m). Presque tous les texels tombaient hors du carré 0..1 : image presque noire.
- Correction : une couche à part, `UV_DONNEES` (x et y du monde ramenés à 0..1 sur les 118 m du terrain), rendue active pendant la cuisson, puis exportée en `TEXCOORD_1`. Cuite à 2 048 px, réduite à 1 024 px dans le GLB (11,5 cm par texel) pour tenir les 3 Mo.
- Canaux : R occlusion (moyenne 0,751), G roche (0,11, soit 11 % du terrain), B chemin tassé, A variation fine. La version provisoire n'existe plus : `cuisson_terrain.py` la recuit seule.
- Deuxième cause, trouvée dans la visionneuse (étape K) : la neige sortait presque noire (sRGB 6 contre 46 dans le rendu de Blender). La cuisson était juste, mais la compression KTX2 ne gardait que le canal R. gltf-transform voit la texture dans l'emplacement « occlusion », où le glTF ne lit que R, et l'encode en UASTC « RRR ». La visionneuse lisait alors l'occlusion (0,75) comme de la roche partout. Correction : `scene-optimiser.mjs` réencode cette texture à part, en RGBA linéaire (`ktx create`, mêmes réglages UASTC), puis la décode et compare chaque canal à la cuisson. Un écart de plus de 0,015 arrête l'optimisation. Décodée : R 0,750 · G 0,109 · B 0,002 · A 0,398 (cuisson : 0,751 · 0,110 · 0,002 · 0,399). Coût : 585 Ko au lieu de 481 Ko.

### Export (`scripts/scene/export.py`)

- Sorties : `exterior.glb`, `interior.glb`, la sphère de contrôle (hors site), `blender/anchors.json` (31 ancres, caméras, chemin, éclairage converti pour three.js).
- Ce que glTF ne porte pas est écrit dans les extras des matières et refait par le site : texture de données du terrain, masque de neige des sapins et des montagnes, neige sur le dessus des rochers, lune rasante du toit, vitre (deux faces), flammes et braises (voir K).
- Vitre : émission de 0,18 (celle de la vitre de Blender, voir K, point 7) au lieu du × 5 de `ambiance.json`.
- Lumières : soleil inchangé, ponctuelles en W/(4π), zones en W/(π · aire). Pour chaque lumière ponctuelle de l'intérieur, la part de sa sphère émettrice vue depuis la sphère de contrôle et depuis la tête de l'avatar assis : le site n'a pas d'ombres, il multiplie la lumière par cette part.

### Optimisation (`scripts/scene-optimiser.mjs`) et budgets

Ordre : instances → fusion → doublons → élagage → tailles → KTX2 UASTC (λ 1, zstd 18) → meshopt en dernier. Validation glTF : 0 erreur sur les trois fichiers ; avertissements seulement sur le type KTX2 (inconnu du validateur) et un espace tangent généré. Détail : `phase-03/budgets.md`.

| Élément | Poids | Budget |
|---|---|---|
| exterior.glb | 3 029 Ko | 3 Mo (3 072 Ko) |
| interior.glb | 2 385 Ko | 3 Mo (3 072 Ko) |
| avatar.glb + avatar-coat.glb + coat.glb (phase 02) | 1 712 Ko | |
| **Total avant l'accueil** | **6,96 Mo** | **8 Mo** |
| Mémoire des textures (GPU) | 21 Mo | 150 Mo |

### Vérification (`scripts/scene-verifier.mjs`)

31 ancres retrouvées dans les GLB à 0 mm et 0° ; chaque caméra regarde sa cible ; chemin à 0,6 mm au pire ; genèse 1 375 arêtes et 1 200 points. Aucun écart.

## K · Visionneuse (`dev/scene-viewer.html`)

Bascule extérieur / intérieur ; curseur jour → heure bleue → nuit tombée ; une vue par ancre de caméra, bureau et mobile ; avatar assis (sitIdle, typing) ou debout pour le contact (wave sur `ANCHOR_CONTACT`) ; pivot de la chaise ; genèse ; chemin ; sphère de contrôle ; images par seconde, appels de dessin, triangles et textures. Captures : `scripts/scene-visionneuse-captures.mjs` ; planches : `scripts/scene-planche-etape-k.mjs`.

Captures (nuit tombée, sur ce PC) : `etape-k/planche-exterieur.webp`, `planche-interieur.webp`, `planche-sphere.webp`, et `planche-blender-visionneuse.webp` (même caméra, rendu validé de Blender à gauche, visionneuse à droite).

| Vue | Appels de dessin, bureau (scène · avec bloom et post-traitement) | Mobile | Triangles | Images par seconde |
|---|---|---|---|---|
| LARGE, ARRIVÉE, GENÈSE | 21 · 57 | 21 · 57 | 95 616 | 60 |
| ACCUEIL | 32 · 77 | 34 · 81 | 138 232 au plus | 60 |
| À PROPOS | 31 · 75 | 32 · 77 | 132 609 au plus | 60 |
| COMPÉTENCES | 34 · 81 | 34 · 81 | 132 661 au plus | 60 |
| CONTACT (avatar debout) | 38 · 89 | 29 · 72 | 137 191 au plus | 60 |
| Genèse seule (jour) | 3 · 19 | | 960 | 60 |

Le bloom sélectif ajoute un second rendu de la scène : environ deux appels sur trois au total. Tout reste sous 150.

### Refait pendant la boucle visuelle

1. **Vitre vue de dedans : un mur ambre** (CONTACT). three.js dessine les faces arrière d'une matière transparente double face dans une passe à part, avec le sens des faces inversé : `gl_FrontFacing` y vaut vrai et la face arrière recevait l'ambre. La vitre est dessinée en une seule passe.
2. **Feu blanc, brûlé.** L'exporteur réduit les nœuds du feu (bruit, attribut CHALEUR, Layer Weight, mélange avec le transparent) à une émission blanche × 3 opaque ; les braises perdaient leurs fissures. Les réglages de `mobilier.matiere_feu` et `matiere_braises` passent dans les extras et `dev/lib/feu.mjs` refait le même calcul dans un shader. Les constantes sont maintenant dans `mobilier.FLAMMES` et `mobilier.BRAISES` ; les 22 nœuds du feu et les 5 des braises reconstruits sont identiques à ceux de `scene.blend` (le feu validé ne change pas). CHALEUR sortait en `COLOR_1` derrière un `COLOR_0` blanc ajouté par l'exporteur : l'optimiseur la remet en `COLOR_0`.
3. **Halo blanc autour de la manche** (ACCUEIL). Le bloom prenait toute l'image : la manche, éclairée de biais par l'écran, dépassait le seuil. Bloom sélectif (`dev/lueur.mjs`) : seules les matières émissives brillent, comme le veut la DA. Coût : un rendu de la scène en plus.
4. **Cadrages mobiles trop serrés** (COMPÉTENCES mobile coupait la tête). Blender pose le capteur de 36 mm sur la largeur de l'image (`sensor_fit = HORIZONTAL`) ; la visionneuse le posait sur la plus grande dimension. Corrigé : les cadrages mobiles sont ceux des rendus de l'étape H.
5. **CONTACT mobile sans avatar.** La visionneuse l'asseyait toujours ; il est debout sur `ANCHOR_CONTACT`, coucou figé à l'image 10 comme dans les rendus de l'étape H.
6. **Neige presque noire, rochers absents** (toutes les vues extérieures) : la texture de données du terrain compressée sur le seul canal R (voir J). Après correction, la neige mesure sRGB 55 contre 46 dans le rendu de Blender (ARRIVÉE, coin bas gauche).
7. **Fenêtre crème et halo sur la moitié de l'image** (nuit). Deux causes : l'émission × 5 de `ambiance.json` dans le GLB, et la couleur de base grise de la vitre, que le glTF dessine comme une surface mate éclairée (dans Blender, la vitre transmet la lumière). Dans Cycles, l'Alpha de la vitre (0,18) s'applique aussi à son émission : l'émission propre de la vitre vaut 1 × 0,18. Le reste de la fenêtre, c'est l'intérieur vu à travers, que l'étape L remplacera par une image floue. Le GLB porte donc 0,18 et la visionneuse retire le diffus de la face extérieure. Fenêtre (ARRIVÉE, mêmes pixels) : sRGB 147, 103, 52 contre 127, 94, 62 dans Blender ; elle était à 242, 227, 202. Le halo ne déborde plus.
8. **Genèse invisible au jour.** Lignes et points blanc neige, dans le brouillard du jour (95 % caché à 28 m) et de la même valeur que la brume. Ils sont maintenant hors brouillard et plus clairs que le fond (blanc × 4 avant le tone mapping), comme les lignes lumineuses de la référence A1. Pas de bloom : la DA le réserve à l'ambre.

## Sphère de contrôle

Une sphère grise (albédo #808080, 6 cm de rayon) posée sur le bureau. La sphère cuite (Cycles, lumière diffuse directe et indirecte, 8 bits, non éclairée dans le site) et la même sphère éclairée par les lumières du code sont rendues au même endroit, de la même caméra, en radiance linéaire (avant tone mapping), puis comparées pixel par pixel (14 503 pixels, `dev/lib/mesure-sphere.mjs`, résultats : `etape-k/sphere.json`).

| Écart de luminance, code par rapport à la cuisson | Sphère entière | Moitié éclairée | Moitié à l'ombre | Par pixel (médiane · 95 %) |
|---|---|---|---|---|
| Lumières converties, sans tenir compte de ce qui les cache | +26,9 % | +27,8 % | +22,1 % | 24,8 % · 67,4 % |
| **Lumières × leur part visible (réglage retenu)** | **+4,7 %** | **+5,4 %** | **+0,2 %** | **7,9 % · 62,0 %** |

- Ce qui faisait les +27 % : deux lumières ponctuelles sont en partie cachées dans Cycles. Le feu (LUM_FEU) n'est vu qu'à 42 % depuis la sphère (le clavier et le bureau en cachent le reste). La lampe (LUM_LAMPE) est posée sur l'axe de la tige de laiton : sa sphère émettrice (3 cm de rayon) dépasse de la tige (8 mm), qui en cache 22 % vue de la sphère et 32 % vue de la tête de l'avatar. Ma première lecture (lampe enfermée à 98,8 %) était fausse : elle traitait la lampe comme un point. Pas besoin de recuire.
- Ce qui reste : +5 % sur la moitié éclairée. La cuisson ne garde que le diffus ; la sphère du code ajoute un léger reflet (surtout au bord, côté écran). Le 95e centile par pixel vient de ce bord et des joints d'UV de la sphère cuite (traits sombres sur la planche).
- Teinte : la sphère du code est un peu plus froide (rouge/vert 1,210 contre 1,241 ; bleu/vert 0,847 contre 0,826, environ 2,5 %).
- Remplissage ambiant calculé : 0 (la lumière du code ne manque nulle part). Dans le site, la lampe est multipliée par 0,683 et le feu par 0,991 (parts vues depuis la tête de l'avatar assis).

## Pour l'étape L et la suite

- Réserves de Kerem (étape H) : la chemise reste la zone la plus claire de l'image ; de près, la vitre vue du dehors est un mur ambre uni (ARRIVÉE).
- L'éclairage extérieur du code (valeurs de nuit de `ambiance.json`) rend la neige un peu plus claire que Blender : +45 % en luminance linéaire, sRGB 55 contre 46. Non retouché : ce sont des valeurs de la DA ; à régler en phase 05 si tu le veux.
- `ambiance.json` garde l'émission × 5 de la fenêtre (DA de la phase 01). Avec la vitre opaque du glTF, × 5 la rend crème et fait déborder le halo bien au-delà des 5 % d'ambre de la DA. À trancher : voir les questions de l'arrêt.
- Le site devra garder un bloom sélectif (phase 05) : un bloom sur toute l'image fait briller la chemise.
- Avec les réglages de la DA (bloom 1,2, seuil 0,9), l'écran de COMPÉTENCES porte un grand halo ambre ; les rendus de Blender n'ont pas encore de bloom (nœud Glare à l'étape L). La fenêtre (0,18) reste sous le seuil : pas de halo. Les deux se règlent ensemble à l'étape L.
- Rochers du terrain : taches plus douces que dans Blender (masque de roche à 11,5 cm par texel, sans la photo de roche du rendu).
- Images par seconde : mesurées sur ce PC, mobile compris (fenêtre de 390 × 844 sur la même carte graphique). Pas encore de mesure sur un vrai téléphone.
- Scripts de la tranche de l'étape F remplacés par ceux de l'étape J et sortis de `scripts/` : `export_tranche.py`, `export_interieur.py`, `scene-tranche.mjs`, `scene-poids.mjs`, `scene-tranche-captures.mjs`.
