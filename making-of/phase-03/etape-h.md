# Phase 03 · fin de l'étape H : intérieur détaillé et cuisson complète (10/12/2026)

Planches : `etape-h/planche-interieur.webp` (ACCUEIL, À PROPOS, COMPÉTENCES, CONTACT A, bureau et mobile, en vraie lumière Cycles) et `etape-h/planche-exterieur.webp` (corrections de l'extérieur).
Aperçu de l'atlas : `etape-h/atlas-apercu.webp`. Essais sur la vitre : `etape-h/vitre-essais.webp`. Poids : `etape-h/poids.json`.
Scripts : `scripts/scene/mobilier.py` (mobilier), `cuisson.py` (cuisson), `export_interieur.py` et `scripts/scene-poids.mjs` (poids), `rendus_h.py` et `scripts/scene-planche-etape-h.mjs` (rendus et planches).

## Tes 4 points de l'arrêt 2

| Point | Ce qui est fait |
|---|---|
| 1. Vraies flammes | Quatorze langues de flamme en volume, fines (2,4 à 4,5 cm), d'axe ondulé, penchées, de 8 à 28 cm de haut. Elles sont translucides : un dégradé de chaleur va de la base (ambre éclairci) à la pointe (ambre, transparente), et un bruit étiré à la verticale effiloche les pointes en stries. Dessous : trois bûches carbonisées lisses et 40 braises, sous et entre les bûches, dont seules les fissures rougeoient. La lumière du feu (LUM_FEU) est maintenant dans les flammes, au-dessus des bûches : avant, elle éclairait le devant des bûches, qui paraissaient claires. Le scintillement sera fait dans le code (FEU et LUM_FEU). |
| 2. CONTACT A : reflet blanc, abat-jour | Écran mat : rugosité 0,6 (au lieu de 0,25) et reflet spéculaire à 0,15. Abat-jour refait en demi-cylindre : dehors, un verre sombre à peine lumineux (0,15) ; dedans, la source ambre, visible seulement par-dessous. |
| 3. ACCUEIL : lumière froide à gauche | Un clair de lune très faible (3 W, gris froid #C8CBCE, 1,6 × 1,6 m) éclaire la bibliothèque depuis la gauche. Luminance moyenne des 460 px de gauche : 36 sur 255 (32,6 à l'arrêt 2). La bibliothèque se devine, la zone reste sombre pour le texte. |
| 4. Atlas mieux rempli (UASTC λ 1) | Voir « Cuisson » plus bas. |

## Tes 4 corrections de l'extérieur

1. **Bande crème en bas de la vitre.** Ce n'était ni le tapis ni le sol. C'était la lumière LUM_LUEUR_FENETRE : un rectangle lumineux posé au pied de la vitre, côté intérieur, pour faire déborder la lueur ambre sur la neige. Les rayons qui traversent la vitre le voyaient comme une surface claire (la lanterne aussi, un peu). Correction : aucune lumière n'est plus visible à travers le verre (`visible_transmission` désactivé). La lueur sur la neige ne change pas.
2. **Traînées diagonales.** Ce sont les planches du doublage et les chevrons, vus à travers la vitre : leurs arêtes éclairées suivent la pente du toit. Correction : relief des planches divisé par deux (0,5 → 0,25) et photo des planches ramenée à 30 % de son contraste. Mesure sur un carreau de vitre seul (écart-type du détail fin, en niveaux sur 255) :

   | Rendu de la façade | Traînées |
   |---|---|
   | Fin de l'étape G | 3,15 |
   | Après H | 1,11 |
   | Sans doublage ni chevrons (plancher de la mesure) | 1,04 |
   | Planches unies, sans photo ni relief (essai) | 3,26 |
   | Vitre dépolie (essai) | 0,72 |

   Les traînées sont presque au plancher. Les planches unies font pire : ce sont les arêtes éclairées qui dessinent les lignes, pas la photo. La vitre dépolie les efface, mais toute la vitre devient jaune pâle : écartée. Sur le site, la vitre vue de dehors sera de toute façon une image floue (étape L).
3. **Sapins étoffés.** 10 à 13 branches par étage au lieu de 8, angle, longueur et retombée tirés au hasard, étages légèrement décentrés et plus épais. Décor : 43 596 triangles (42 798 avant).
4. **Neige du perron.** Congères à contour bruité, plus hautes côté mur, avec deux échelles de bosses ; bords amincis au lieu d'arrondis.

Neige du toit (ta décision : option A et lumière rasante) : une lune froide et neutre, rasante (14°), n'éclaire que la neige du toit et de la cheminée (liaison de lumière). Le bord avant de la neige la prend à 97 %, le faîtage à 24 %, chaque pan à 9 % seulement : le volume se lit, la couleur de la neige ne change pas.

## Mobilier (étape H du plan)

- Bureau en noyer aux cotes validées (plateau 0,655 m, bord à 0,45 m devant l'assise) : plateau arrondi, pieds fuselés, ceinture sans panneau avant.
- Écran 32″ sur bras : coque, boîtier VESA, mât, pince ; la dalle ECRAN_DALLE garde ses UV 0–1 en 16:9.
- Clavier : socle et 5 rangées de 15 touches (1,4 cm), dessus à 0,705 m comme validé. Souris, carnet avec élastique, tasse avec café.
- Lampe de banquier : pied et bras en laiton, abat-jour en demi-cylindre (voir le point 2).
- Chaise capitonnée : piétement à 5 branches et roulettes (CHAISE_BASE), assise, dossier et accoudoirs en cuir (CHAISE_PIVOT, origine sur le pivot).
- Cheminée creuse avec foyer en suie, âtre, manteau, pile de bûches ; feu et braises (point 1).
- Bibliothèque et environ 175 livres (debout, couchés en piles, penchés) ; cadre au graphique abstrait noir et blanc ; vase et branche de sapin.
- Entrée : portemanteau (le crochet 0 porte ANCHOR_COAT), skis, tapis ; plan d'ombre sous la chaise (pour le site).
- Contrôle de l'avatar après reconstruction (`blockout/mesures-assise.json`) : pieds au sol, aucun sommet dans l'assise, le dossier, les accoudoirs ni le plateau ; doigts à 1,7 cm au-dessus du clavier au plus bas.
- Tout est procédural : aucun nouvel asset, rien à ajouter aux crédits.

## Cuisson

Ce qui a changé depuis l'étape F, et pourquoi. L'atlas de l'arrêt 2 remplissait 72 % de son carré, mais il ne contenait que le coin bureau. Avec toute la pièce et ses centaines de petits objets, le remplissage est tombé à 60 % et 41 % (deux atlas). Chaque livre, chaque touche faisait 5 îlots, et chaque îlot est entouré de son écart. J'ai mesuré une dizaine de rangements (formes, rotations, écarts, dépliages en bandes) sans dépasser 64 %.

La solution retenue :
- **Un seul atlas de 2 048 px** pour les grandes surfaces (12 objets : bureau, carnet, plancher, tapis, doublage, pignon, cheminée, foyer, âtre, manteau, toile du cadre, bibliothèque). Remplissage : **62 %** (65 % mesuré avant la cuisson ; les marges de cuisson en prennent un peu). Les faces jamais vues sont retirées avant : dessous des objets posés, dos contre le mur, plancher sous le tapis, pignon derrière la cheminée et la bibliothèque, tranches du tapis.
- **Cuisson par sommet** pour les 14 objets petits et nombreux (livres, touches, souris, tasse, lampe, bras de l'écran, branche, portemanteau, cadre, vase, bûches, skis, chevrons) : une couleur par coin de face, 16 bits, aucun texel. Les chevrons reçoivent des rangées de sommets tous les 35 cm pour garder les variations de lumière le long de la pente.
- Densité : plateau du bureau 424 texels/m, carnet 577, toile du cadre 577, plancher et cheminée 167, tapis 133, pignon 100, doublage 75.
- 1 024 échantillons, débruitage OIDN, facteur de lumière 0,175 (le même pour l'atlas, les sommets et la sphère). 0,09 % des texels écrêtés.
- Deux atlas (coin bureau 1 024 px, pièce 2 048 px) remplissaient 58 % et 68 % ; un seul fait un appel de dessin et environ 250 Ko de moins.

Ce que je n'ai pas obtenu : un remplissage au-dessus de 72 %. Ce qui compte pour le budget, c'est le poids, et il tient : voir le tableau.

### Poids (après KTX2 UASTC λ 1 + zstd 18 et meshopt)

| Élément | Poids | Mémoire GPU | Triangles | Appels de dessin |
|---|---|---|---|---|
| Atlas de lumière (2 048 × 2 048) | 1 576 Ko | 5,3 Mo | | |
| Cuir de la chaise, couleur et normale (512 × 512) | 188 + 292 Ko | 2 × 0,33 Mo | | |
| Écran (dashboard NASA, 1 024 × 576) | 73 Ko | 0,75 Mo | | |
| Ombre de la chaise (256 × 256) | 18 Ko | 0,08 Mo | | |
| Sphère de contrôle (256 × 256, outil de mise au point, pas pour le site) | 32 Ko | 0,08 Mo | 960 | 1 |
| **interieur-h-opt.glb, tout compris** | **2 413 Ko** (budget 3 Mo) | | **14 995** | **12** |
| Avatar (`avatar.glb`, phase 02) | 1 271 Ko | | 26 535 | 6 |
| Manteau sur son cintre (`coat.glb`) | 66 Ko | | 3 999 | 1 |
| **Pièce entière** | | | **45 529** | **19** (budget 40) |

Détail des triangles de l'intérieur : atlas 1 115 · cuits par sommet 8 610 · émissifs (dalle, abat-jour, feu, braises) 3 084 · chaise et plan d'ombre 1 226 · sphère 960.
Le cuir de la chaise (seule matière éclairée en temps réel avec l'avatar) avait trois cartes de 1 024 px : 3 Mo à elles seules. Ramenées à 512 px, et la rugosité fixée à 0,75 : 480 Ko.
Sans la sphère de contrôle, le GLB du site fera environ 2,4 Mo. La façade vue de l'intérieur (vitre, menuiseries, porte) vient du GLB extérieur : son poids sera mesuré à l'étape J.

## Boucle visuelle (2 tours)

1. Premiers rendus (`etape-h/planche-interieur.webp` avant correction, non gardée) : l'écran n'a plus de reflet, l'abat-jour est doux, la bibliothèque se devine à gauche. Écarts : les flammes faisaient des cônes pleins couleur crème, trop réguliers ; les bûches montraient leurs 8 facettes ; des braises posées devant les bûches brillaient comme des pépites.
2. Tour 2 : 14 langues plus fines et ondulées, pointes effilochées, cœur ambre ; bûches lisses à 16 pans, rayon irrégulier ; braises sous et entre les bûches. Le feu se lit comme un feu. Les bûches restent assez lisses et unies de près : si tu veux plus (écorce, fentes qui rougeoient), je le fais à l'étape L, pour les rendus fixes.

Mesures de l'avatar après la reconstruction (`blockout/mesures-assise.json`) : pieds à 0,359 m (plancher 0,36), aucun sommet dans le plateau, assise enfoncée de 1,1 cm au plus (le coussin), doigts à 1,7 cm au-dessus du clavier.

## À vérifier plus tard

- **Sphère de contrôle** : la sphère grise est cuite (`SPHERE_CONTROLE`, dans le GLB). La comparaison avec la même sphère éclairée par le code se fera dans la visionneuse de l'étape K, où l'éclairage du site est écrit. Je n'ai pas encore fait cette comparaison.
- **Texture de données du terrain (étape F)** : refaite avec la scène des étapes G et H, son occlusion ambiante sort presque noire (moyenne 0,001 au lieu de 0,909). Ce n'est ni la géométrie (rayons de contrôle libres), ni le GPU (même résultat sur le CPU), ni la liaison de lumière, ni la vitre, les émissifs ou la neige. Il faut cacher à la fois la cabane et l'intérieur pour retrouver 0,99. Une version provisoire (terrain seul) remplace le fichier ; la vraie sera refaite à l'étape J, où se décide le rendu du terrain sur le site. La cuisson de l'intérieur ne la refait plus par défaut.
- `scripts/scene/export_tranche.py` et `scripts/scene-tranche.mjs` (étape F) lisent l'ancien atlas du coin bureau : remplacés par `export_interieur.py` et `scene-poids.mjs`, à retirer à l'étape J.
