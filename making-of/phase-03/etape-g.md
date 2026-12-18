# Phase 03 · fin de l'étape G : extérieur détaillé (10/12/2026)

Planche : `etape-g/planche-etape-g.webp` (GENÈSE, ARRIVÉE bureau et mobile, gros plan de la façade et du perron).
Rendus Cycles à 192 échantillons, environ 12 s par image de 1 440 × 900 (OptiX). Script : `scripts/scene/rendus_g.py`.

## Ce qui est fait

| Élément | Ce qu'il y a | Triangles |
|---|---|---|
| Neige du toit | Couche fermée par pan, bruitée, corniche arrondie devant et derrière, faîtage commun | 5 840 |
| Stalactites | 26 cônes à 6 pans sous la corniche avant, longueurs de 0,12 à 0,75 m, glace grise translucide | 850 |
| Cheminée | Relevée à 5,75 m (la neige du toit enterrait la face amont), couronnement, conduit, chapeau, congère amont | — |
| Menuiseries et vitre | Appuis, montants, traverses ; vitre ambre inchangée (validée à l'arrêt 2) | — |
| Porte | 6 planches rainurées, pentures, poignée, gâche ; pivot sur le gond | 156 |
| Perron | Sous-structure, lames, bandeau, marche ; neige en coussins hors du passage | 132 |
| Lanterne | Modèle Poly Haven (CC0) réduit de 30 000 à 1 759 triangles, potence en L, lumière ambre adoucie de 6 W | 1 759 |
| Terrain | Affleurements de roche à deux octaves, maillage réduit de 87 496 à 40 000 triangles en gardant le détail près de la cabane, du chemin et des premiers plans | 40 000 |
| Matière du terrain | Neige proche (3 m) et lointaine (14 m) adoucies, roche (4 m) avec plaques de neige, chemin tassé 18 % plus sombre | — |
| Rochers | 3 modèles Poly Haven (CC0) réduits à 700 triangles, neige sur le dessus selon la normale ; 36 doublons liés | 3 × 700 |
| Sapins | 2 modèles générés (7 et 6 étages de branches tombantes, dessus enneigé) ; 14 doublons liés | 432 et 372 |
| Anneaux de montagnes | Crêtes à pics et dents, face intérieure concave de 22 m, couloirs de roche dans la moitié haute | 5 992 · 3 990 · 1 988 |
| Ciel | Dégradé horizon #3F4348 → haut #17181A à 30°, voile de nuages à ± 8 %, vu par la caméra seulement : l'éclairage ne change pas | — |
| Brouillard | Exp² de l'ambiance (0,012) et deux nappes : vallée à −9 m, mi-montagne à 14 m | — |

Réglages : `blender/scene-cotes.json` (`cabane.detail`, `terrain.affleurements`, `terrain.reduction`, `ciel`, `camerasRendu`).
`blender/scene.blend` : 5,5 Mo.

## La boucle visuelle (4 tours)

1. Premier rendu de la façade : l'avatar flottait devant la vitre. La reconstruction des ancres recrée ANCHOR_SEAT et l'avatar perdait son parent. Corrigé : l'étape `avatar_test` repasse après `ancres`.
   Avant le rendu, un des rochers pesait 26 611 triangles : le scan Poly Haven est coupé le long de ses coutures d'UV et la décimation butait sur ces bords. Corrigé : fusion des sommets en double avant de réduire.
2. Écarts du tour 1 (`etape-g/tour-1.webp`) :
   - la neige du toit avait des traces sombres qui ressemblaient à du bois (photo de neige avec des empreintes) ;
   - la neige du sol ressemblait à du gravier (photo lointaine très contrastée, σ 29) ;
   - des piliers sombres sortaient du brouillard derrière la cabane ;
   - les affleurements faisaient des ellipses lisses, comme des taches d'huile.
3. Tour 2 : neige adoucie (la photo ne garde que 30 % de son contraste sur le toit, 45 % au sol, plus une ondulation douce de ± 6 %). Gravier et traces disparus.
4. Tour 3 : affleurements à deux octaves et plaques de neige dans la roche ; ils se lisent comme de la roche sous la neige.
   Les piliers venaient de la face intérieure du premier anneau : 60 m de haut sur 11 m de large, presque un mur, rayé par mes couloirs de roche. Face élargie à 22 m.
5. Tour 4 (`etape-g/tour-4.webp`) : dans l'emprise du terrain, l'anneau passe sous le sol ; au-delà, il monte depuis le bord du terrain à 40° au plus. Plus de mur ni de pilier.

## Une question pour toi : la neige du toit

Mesure sur un rendu de contrôle : le toit est à 36 sur 255, la neige du sol à 46. En lumière linéaire, cela fait 65 %, ce qui est juste pour une pente de 67° sous un ciel uniforme.
Avec la neige #6F7377 et la lune à 0,35 de l'ambiance, la neige du toit est aussi sombre que le ciel derrière elle. Elle se lit par sa silhouette (la corniche claire le long du A, nette sur le gros plan), pas par sa clarté. Sur GENÈSE, la cabane reste un A sombre et ambre sur la neige.

- A · On garde (recommandé) : la DA est respectée et la silhouette reste forte.
- B · Ciel plus clair à l'horizon dans l'éclairage d'ambiance : physique à la nuit tombée, les pentes raides s'éclairent plus que le sol plat. Mais c'est l'équilibre validé aux arrêts 1 et 2 qui bouge : je referais les mesures de contraste du micro-texte.
- C · Neige plus claire sur le toit seulement : un écart à la couleur de la DA.

## Ce qui reste à vérifier plus tard

- Le poids et les appels de dessin de l'extérieur exporté : à l'export (étape J), budget de 3 Mo par scène.
- Le ciel, le brouillard et ses nappes sont faits ici dans Blender (compositeur) pour les rendus fixes. Sur le site, ils seront refaits en code (FogExp2 et un petit shader pour les nappes) en phase 05.
- Les sapins sont facettés et réguliers : lisibles de loin, à surveiller s'ils passent au premier plan.

## Étape H (après ta validation)

Intérieur fini et cuisson, avec tes 4 points de l'arrêt 2 :
1. vraies flammes (formes irrégulières, braises, scintillement léger dans le code), sans surexposition ;
2. CONTACT A : plus de reflet blanc sur l'écran, abat-jour adouci ;
3. ACCUEIL : lumière froide très faible dans la zone de gauche ;
4. atlas mieux rempli (72 % aujourd'hui).

Format des atlas : UASTC λ 1. Rien n'est commité.
