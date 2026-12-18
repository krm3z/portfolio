# Phase 03 · Scènes 3D Blender · plan

> Statut : **validé par Kerem le 10/12/2026** (réponses mot pour mot : `prompts/03-reponses-plan.md`) : réponses recommandées aux 8 questions, section 13 validée. Exécution en cours : étapes A à E, arrêt 1 au blockout gris. `docs/missions.png` (NASA) attend la confirmation de Kerem avant usage (projet d'équipe).
> Date : 10/12/2026 · Prompt : `prompts/03-scene.md` · Consignes : `prompts/03-consignes-prealables.md` (elles l'emportent sur le prompt)
> Plan établi avec l'agent planner, confronté à mon brouillon, puis fusionné (section 5).

## 1. Ce que je comprends

- **Lecture du brief** : deux scènes Blender (l'extérieur pour l'entrée, l'intérieur pour l'accueil et la suite), exportées en deux GLB de 3 Mo au plus. Elles portent toutes les ancres du site, le chemin de l'avatar, la cabane en fil de fer et en points pour la genèse. S'y ajoutent 3 rendus fixes de secours, 2 textures de vitre et une visionneuse de test. C'est le décor des phases 05 à 10.
- **Ce qui compte le plus** : une silhouette d'A-frame lisible dans la brume, l'ambre qui ne vient que des sources de lumière, un cadre d'accueil beau même sans texte, et les budgets : 3 Mo par scène, moins de 40 appels de dessin à l'intérieur, 8 Mo au total avant l'accueil.

## 2. Déjà fait pendant la préparation

- `references/stylise-originaux/` ajouté au `.gitignore`. Contrôle de `references/` : un seul fichier suivi par Git (`references/projets/.gitkeep`, vide), et aucun autre dans tout l'historique.
- Prompt et consignes enregistrés mot pour mot (`prompts/03-scene.md`, `prompts/03-consignes-prealables.md`).
- Blender 5.2.3 LTS répond par le serveur MCP (addon 0.5.0). Cycles et OptiX disponibles sur la RTX 5060 Ti. Exécutable pour les tâches longues : `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe`.
- Exporteur glTF de Blender 5.2 vérifié : `use_mesh_edges` (arêtes isolées → lignes), `use_mesh_vertices` (points isolés), `export_gpu_instances`, `use_active_scene` (une scène par fichier), `export_extras` (propriétés des ancres).
- Manquent : l'extension **A.N.T. Landscape** et l'outil **`ktx`** de KTX-Software (gltf-transform en a besoin pour le KTX2). Voir les questions.
- Versions vérifiées avec `npm view` : three 0.187.0 (toujours la dernière, celle de `dev/avatar-viewer.html`), `@gltf-transform/cli` 4.5.1 (installé), serve 14.2.8.
- Relevés : la géométrie de l'A-frame de la DA (`design/src/svg/kit.mjs` : hauteur = 1,18 × largeur, cheminée à droite, montant central, deux traverses) ; les trois états d'ambiance (`jour`, `candidates.heure-bleue`, `choisi` = nuit tombée) ; les décalages et le mobilier validé de `blender/avatar-offsets.json`.
- 15 skills demandés lus en entier, plus 6 trouvés par mots-clés (section 9).
- **Plan au sol, façade et deux coupes de la cabane** : `plan-cabane-v1.webp` (source vectorielle : `plan-cabane-v1.svg`). C'est la proposition demandée avant tout détail (section 3).

## 3. La cabane A-frame (proposition à valider)

![Plan au sol, façade et coupes](plan-cabane-v1.webp)

Repère Blender : X à droite, Y en profondeur, Z en haut ; origine au pied de la façade, au centre, au niveau du sol. Toutes les hauteurs sont comptées depuis ce sol (Z = 0) : la porte va de 0,36 à 2,41 m, la traverse est à 2,50 m (linteau de 9 cm).

| Élément | Valeur | Pourquoi |
|---|---|---|
| Largeur au sol × faîtage | 6,0 × 7,0 m (pente 66,8°) | rapport de la DA (1,18) ; assez de place sous les pans pour un bureau |
| Profondeur | 6,0 m ; débord du toit 0,6 m devant, 0,3 m derrière | le débord abrite le perron |
| Toit | 0,30 m d'épaisseur, planches grises, neige de 20 cm au faîtage à 38 cm en bas, quelques stalactites au bord du débord | « toit qui retient la neige » (DA) |
| Plancher | à 0,36 m ; perron devant la façade ; 2 marches de 18 cm devant la porte | |
| Façade (FENETRE) | triangle vitré à Y = 0, tourné vers -Y ; montant central jusqu'au faîtage ; traverses à 2,50 m (tête de porte) et 3,87 m | menuiseries de la DA ; la traverse basse s'aligne sur la porte |
| PORTE | pleine, en planches, 0,95 × 2,05 m, centre x = -1,0, charnière à gauche (x = -1,475), ouvre vers l'intérieur | à 5 cm du pan gauche, on ne peut pas aller plus loin |
| Cheminée | 0,6 × 0,6 m en pierre, sort du pan droit près du pignon arrière, sommet à 5,2 m (ANCHOR_FUMEE) | position de la DA |
| Intérieur | plancher de 5,0 m de large ; hauteur libre de 1,8 m sur 3,5 m de large | |
| Bureau | 1,6 × 0,75 m, en long (axe Y), x -0,95 à -0,20, y 2,15 à 3,75 ; plateau 0,655, clavier 0,705 centré à 0,117 m du bord | mobilier validé en phase 02 ; bas, donc rien ne touche les pans |
| Chaise (ANCHOR_SEAT) | assise à (0,25 ; 3,0), 0,315 m ; au repos tournée vers la vitre ; -90° pour taper face au bureau | le repos est la pose de l'accueil |
| Écran 32″ | sur un bras, tourné de 15° vers la vitre | de dehors, on voit sa lueur ambre devant l'avatar |
| Fond (pignon arrière) | bibliothèque à gauche (1,4 × 1,95 m), cheminée en pierre à foyer surélevé à droite | les seuls endroits où un meuble haut tient |
| Entrée | portemanteau juste à droite de la porte (ANCHOR_COAT), skis contre la façade à droite | les skis se voient de dehors : la cabane paraît habitée |
| Poutres | entrait apparent à 4,3 m, chevrons sous les pans | |

**Ce que voit chaque caméra**
- **Dehors** : l'avatar à son bureau derrière la vitre, de profil, éclairé par l'écran et la lampe, à 3 m de la vitre (comme la vignette de la DA).
- **CAM_ACCUEIL** (85 mm, près de la vitre, à hauteur de visage assis) : buste de face sur 0,62 m de haut, à 2,58 m. Derrière lui, floues, la bibliothèque à gauche et la cheminée à droite, foyer dans le cadre. L'écran est à sa droite : sa lueur fait un liseré sur ce côté.
- **CAM_COMPETENCES** (35 mm, vers x = 1,72, sous le pan avec 18 cm de marge) : trois quarts arrière gauche quand il tape face à l'écran, avatar en entier, moitié droite de l'image libre pour les cartes (B4).
- **CAM_CONTACT** (50 mm) : de face, plus large que l'accueil. **CAM_APROPOS** : plus près, avatar dans le tiers gauche. Positions exactes fixées au blockout.
- **Trajet intérieur** W1 → W4 : porte, portemanteau, puis W4 à 0,37 m devant l'assise, face à la vitre. standToSit part de là et recule dans la chaise.

**Ce que je change dans le prompt pour l'A-frame**

| Prompt | Proposé | Raison |
|---|---|---|
| 4.1 Chalet en rondins 5 × 4 m, murs de 2,6 m, toit à deux pans | A-frame 6 × 6 m, faîtage à 7 m, les pans font les murs | consigne 1 |
| 4.1 Grande fenêtre 1,4 × 1,1 m (objet FENETRE) | toute la façade vitrée garde le nom FENETRE | le code la retrouve sous le même nom |
| 4.1 Fentes entre les rondins (EMI_JOINTS) | liserés le long du cadre de la porte, du seuil et du pied de la vitre | il n'y a plus de rondins ; même clin d'œil à A6, intensité faible |
| 5.1 Rondins gris à l'intérieur | planches grises (#6C6C6A) sous les pans | idem |
| 5.2 Bureau contre le mur de droite | bureau en long au milieu, près de la vitre | consigne 1 : on doit le voir de dehors ; les pans ne portent rien de haut |
| 5.2 Cheminée à gauche du centre, bibliothèque à droite | inversées | la cheminée de la DA sort du pan droit |
| 5.3 Plateau 0,75, clavier à 0,30 m du bord | plateau 0,655, clavier à 0,117 m | consigne 3 (mobilier validé) |
| 5.5, 5.6, 7 « heure bleue » | nuit tombée ; le curseur de la visionneuse va jour → heure bleue → nuit tombée | consigne 2 |

## 4. Écarts entre le prompt et la DA validée

1. **Montagnes à 250, 500 et 900 m (4.3)** : le brouillard de nuit tombée (densité 0,012) les cache à plus de 99 %. Même à 140 m, il en cache déjà 94 %. Proposition : anneaux aux plans de la DA, vers 60, 85 et 120 m (brouillard de nuit : 40 %, 65 % et 87 %), avec une crête proche à 30 m dans le terrain. Le brouillard du code fait la profondeur, comme le dit le prompt.
2. **A.N.T. Landscape** n'est pas installé. Proposition : les mêmes bruits (`mathutils.noise` : hetero_terrain, ridged multifractal) par un script versionné, à graine fixe.
3. **Terrain** : le prompt demande un albédo cuit. Or `ambiance.json` fait varier l'albédo de la neige (#F1F2F1 le jour, #6F7377 la nuit) et de la roche. Proposition : une texture de données 2048 (rouge = masque neige/roche, vert = occlusion ambiante, bleu = variation de détail), sans lumière, que le code recolore selon l'ambiance.
4. **KTX2** : gltf-transform appelle l'outil `ktx` de KTX-Software 4.4 ou plus. Il faut l'installer (section 8).
5. **Poids** : `avatar.glb`, `avatar-coat.glb` et `coat.glb` pèsent déjà 1,71 Mo. Pour rester sous 8 Mo avant l'accueil, je vise environ 2,7 Mo par scène. Un atlas 2048 en UASTC pèse environ 4 Mo brut : je compare UASTC (avec réduction RDO et zstd), ETC1S et WebP sur un vrai atlas avant de trancher (arrêt 2).
6. **Façade entièrement vitrée** : `exterior.glb` et `interior.glb` partagent la même origine ; l'intérieur se pose exactement dans la coque. La vitre, la façade et la PORTE n'existent que dans `exterior.glb`, qui reste chargé à l'intérieur : par la vitre, on voit la vraie neige. `fenetre-vue-interieur.webp` sert d'imposteur au loin (genèse, plan large) et tant que l'intérieur n'est pas chargé ; `fenetre-vue-exterieur.webp` sert de secours.
7. **Intérieur cuit de nuit** : vu de jour depuis dehors, il serait trop clair. Prévu : un multiplicateur dans le code et le reflet du ciel sur la vitre (phase 05). Réglage prêt dans la visionneuse.
8. **Lumière froide de la vitre à l'intérieur** : `ambiance.json` n'a pas de valeur pour l'intérieur. Je prends la directionnelle de nuit (#C8CBCE × 0,35), posée sur la façade.
9. **Écran allumé** de `competences-still.webp` : rien ne doit être inventé. Je prends le vrai dashboard du projet NASA (`docs/missions.png` de ton dépôt, nommé en section F).

## 5. Ce qui change après la confrontation avec le planner

| Point | Mon brouillon | Planner | Retenu |
|---|---|---|---|
| Anneaux de montagnes | 70, 100, 140 m | plans de la DA : 55–65, 85, 120 m | **planner** : à 140 m, 94 % de brouillard |
| Terrain | albédo × occlusion cuits | texture de données recolorée par le code | **planner** (question 3) |
| Ordre | outillage puis blockout | fonctions pures et leurs tests d'abord | **planner** (tdd) |
| Tranche finie | cadre de l'accueil rendu en Cycles | coin bureau + carré de terrain menés jusqu'à l'export et la visionneuse, avec comparaison des formats d'atlas | **planner** : on prouve toute la chaîne avant de tout détailler |
| Cuisson | Combined 2048 débruitée | en flottant 32 bits, mise à l'échelle sous 1, puis 8 bits sRGB | **planner** : évite les zones claires écrêtées et les bandes dans les noirs |
| Budget par scène | 3 Mo | ≈ 2,7 Mo | **planner** (les modèles de la phase 02 pèsent 1,71 Mo) |
| Mobile | captures à 390 × 844, réglage en phase 06 | à 390 × 844, l'accueil ne cadre que 0,32 m de large (le visage seul) | **ancres mobiles dédiées** `ANCHOR_CAM_*_MOBILE` (question 5) |
| Virage à W4 | non traité | l'avatar doit tourner d'environ 90° ; aucun clip ne le couvre | virage amorti sur les derniers pas de walk, dans le code (phase 06) ; pas de nouveau clip |
| Perron | 2 marches | walk est une marche à plat : les pieds entrent dans les marches | question 6 |
| Neige du toit | 20 à 38 cm | 10 à 15 cm + bourrelet au faîtage + congère au pied | question 7 |
| Ombre de la chaise | non traitée | la chaise et l'avatar ne sont pas dans la cuisson | petit plan d'ombre transparent sous la chaise, qui tourne avec elle |
| Livres | instances | une instance ne peut pas avoir sa propre lightmap | instances réalisées et fusionnées avant la cuisson |
| Contrôles | comptes et captures | + `scene-verifier.mjs` : chaque ancre de `anchors.json` existe dans le GLB à 1 mm près ; test croisé du chemin entre Python et JavaScript | **les deux** |
| Brouillard des rendus | non précisé | la passe Mist de Blender ne fait pas d'exp² : brouillard calculé dans le compositing depuis la profondeur | **planner** |
| Exposition des rendus | non précisée | -0,23 EV dans Blender = 0,85 dans three.js | **planner** |
| Fichier de cotes | `scene-parametres.json` | `scene-cotes.json` | `blender/scene-cotes.json` |
| Pas du chemin | 0,5 m | 0,05 m | 0,1 m (180 points pour 18 m) |

## 6. Étapes, dans l'ordre

Tout se fait par scripts rejouables : Python dans Blender (`scripts/scene/*.py`, lancés par le serveur MCP pour les essais et par `blender.exe --background` pour les cuissons, rendus et exports), Node côté web (`scripts/scene-*.mjs`). Les cotes, le mobilier validé et les ancres viennent d'un seul fichier, `blender/scene-cotes.json`, lu par Blender, par Node et par les tests. Avant chaque action destructive dans Blender : point de restauration. À la fin de chaque étape : `scene.blend` enregistré et une ligne d'avancement dans `making-of/notes.md`. Rien de la phase 02 n'est modifié.

**A. Préalables** (après tes réponses)
- Téléchargements de la section 8 dans `blender/source/` ; empreintes et licences dans `blender/sources.json` et `making-of/credits.md`. `ktx --version` vérifié une fois KTX-Software installé.
- `blender/scene-cotes.json` (les nombres du dessin), `scripts/scene/commun.py` (noms, collections, Empties orientés, lecture des JSON).

**B. Fonctions pures d'abord** (test en échec, puis code)
- `dev/lib/repere.mjs` : Blender → glTF, (x, y, z) → (x, z, -y), quaternions, cap.
- `dev/lib/ambiance.mjs` : t de 0 à 2 pour jour → heure bleue → nuit tombée ; couleurs interpolées en linéaire, brouillard, lumières, albédos de la neige et de la roche, bandes de brume complétées à 0.
- `dev/lib/chemin.mjs` : longueur, rééchantillonnage à pas fixe, position et cap à une distance donnée, durée à 1,223 m/s.
- Tests : t = 0, 1 et 2 rendent exactement les trois états ; aller-retour sRGB ↔ linéaire ; pas constant à 1 mm près, extrémités gardées ; conversion d'ANCHOR_SEAT. `npm test` vert.

**C. Blockout extérieur**
- `cabane.py` (A-frame paramétrique en volumes gris), `terrain.py` (bruits à graine fixe, épaulement aplani sous la cabane, chemin creusé), `decor.py` (anneaux, sapins et rochers provisoires).
- `blender/scene.blend` : scènes EXTERIEUR et INTERIEUR ; collections CABANE, TERRAIN, DECOR, GENESE, ANCRES ; ancres ANCHOR_PATH_START, ANCHOR_DOOR, ANCHOR_DOOR_LIGHT, ANCHOR_WINDOW_OUT, ANCHOR_FUMEE ; caméras ANCHOR_CAM_GENESE, ANCHOR_CAM_LARGE, ANCHOR_CAM_ARRIVEE et leurs versions `_MOBILE`.

**D. Blockout intérieur**
- `interieur.py` : doublage des pans, plancher, entrait, mobilier en boîtes aux cotes validées ; CHAISE_BASE et CHAISE_PIVOT (pivot sur l'axe du pied, ANCHOR_SEAT enfant) ; ancres ANCHOR_WALK_DESK_1 à 4, ANCHOR_COAT, ANCHOR_DOOR_IN, ANCHOR_LIGHT_LAMPE, _FEU, _ECRAN, _FENETRE ; caméras ACCUEIL, APROPOS, COMPETENCES, CONTACT et leurs versions `_MOBILE`.
- Avatar posé à ANCHOR_SEAT en sitIdle, puis en typing avec la chaise à -90° ; `coat.glb` à ANCHOR_COAT. Contrôle mesuré : pieds au sol, cuisses sur l'assise, doigts au-dessus des touches, genoux libres, aucune traversée ; tête sous les pans sur W1 à W4. Signe du décalage latéral du clavier relu dans TEST_ASSISE de `avatar.blend`. Mesures dans `making-of/phase-03/blockout.md`.

**E. Arrêt 1 · blockout et silhouette**
- Rendus Eevee depuis chaque caméra à 1440 × 900 et 390 × 844 ; silhouette de nuit (ciel en dégradé, brouillard exp² depuis la profondeur) ; vue de dessus cotée. Dans `making-of/phase-03/blockout/`.
- **Tu valides les volumes, les cadrages, le chemin et les anneaux avant le moindre détail.**

**F. Tranche finie : coin bureau et un carré de terrain, jusqu'au bout de la chaîne**
- `materiaux.py` : MAT_* et EMI_*, contrôle automatique « albédo gris, saturation ≤ 8 % », métal 0 ou 1.
- `cuisson.py` sur le bureau, la chaise, la lampe, l'écran, le sol et le tapis : UV Lightmap Pack, cuisson Combined en flottant, débruitage, mise à l'échelle, 8 bits sRGB, matières non éclairées. Texture de données du terrain.
- Export, optimisation, visionneuse minimale ; comparaison UASTC / ETC1S / WebP (poids, bandes dans les noirs).
- **Arrêt 2 : tu valides la matière, la lumière et le format des textures.**

**G. Extérieur détaillé**
- Cabane : planches du toit, neige, stalactites, cheminée en pierre, menuiseries, vitre (FENETRE), PORTE avec son origine sur la charnière, EMI_PORTE_INTERIEUR derrière, perron et marches, lanterne (EMI_LANTERNE), liserés (EMI_JOINTS), plan imposteur de la vitre.
- Terrain final réduit à ≈ 40 000 triangles, roche au-delà de 38°, rochers qui affleurent ; 3 anneaux de 2 000 à 6 000 triangles (couleur de sommets = neige des sommets) ; 2 sapins de 600 triangles × 7 et 3 rochers × 12, en doubles liés pour les instances.

**H. Intérieur détaillé et cuisson complète**
- Mobilier final aux cotes validées : bureau en noyer, écran 32″ sur bras (ECRAN_DALLE, UV 0–1 en 16:9, EMI_ECRAN), clavier, souris, carnet, tasse, lampe de banquier (EMI_LAMPE) ; chaise capitonnée ; cheminée, bûches, feu en plans croisés (EMI_FEU) ; bibliothèque, livres, cadre au graphique abstrait noir et blanc, branche de sapin dans un vase, skis ; portemanteau ; tapis ; plan d'ombre sous la chaise.
- Deux atlas au plus (coin bureau, enveloppe), regroupés pour rester sous 40 appels de dessin. Lumières de cuisson aux ANCHOR_LIGHT_* aux valeurs de `ambiance.json` (lampe 200 cd ; conversion watts → candelas de l'exporteur relue dans la doc de Blender). Contrôle : une sphère grise éclairée par le code, comparée à la même sphère dans la cuisson.

**I. Genèse et chemin**
- CABANE_FILAIRE (≈ 1 500 arêtes isolées, sur les coordonnées exactes de la cabane) et CABANE_POINTS (1 200 points répartis selon la longueur des arêtes, graine fixe).
- PATH_AVATAR : du premier plan à gauche jusqu'au perron, ≈ 18 m (≈ 15 s de marche à 1,22 m/s, ≈ 12 cycles), pente ≤ 10 %, rééchantillonné tous les 0,1 m ; même calcul que `dev/lib/chemin.mjs`, comparé par un test.

**J. Export, ancres, optimisation, budgets**
- `export.py` : `exterior.glb` et `interior.glb` (Y vers le haut, transformations appliquées, arêtes et points isolés, propriétés). `blender/anchors.json` généré par script : position et quaternion en glTF (et en Blender), cible, focale, champ vertical, distance de mise au point, longueur et durée du chemin.
- `scripts/scene-optimiser.mjs` : instance, prune, dedup, weld (sauf lignes et points), KTX2, meshopt en dernier ; `validate` à 0 erreur ; `inspect`. `scripts/scene-verifier.mjs` : chaque ancre existe dans le GLB à 1 mm près. Tableau dans `making-of/phase-03/budgets.md` : triangles, appels de dessin, textures, mémoire GPU, poids.

**K. Visionneuse** `dev/scene-viewer.html` + `dev/scene-viewer.mjs` (three 0.187.0 par importmap, servie par `npx serve`) : bascule extérieur / intérieur, curseur jour → heure bleue → nuit tombée (ciel, brouillard, lumières, fenêtre, lanterne), ancres nommées, un bouton par caméra (et sa version mobile), avatar à ANCHOR_SEAT avec les décalages de `avatar-offsets.json`, curseur de pivot de la chaise, bloom sur les émissifs, images par seconde et appels de dessin.

**L. Rendus fixes et vues de fenêtre** (Cycles + OptiX, nuit tombée, AgX, -0,23 EV ; compositing : brouillard exp², bloom par le nœud Glare, grain 0,04, vignettage) : `entree-still.webp` (neige qui tombe), `interieur-still.webp`, `competences-still.webp` en 2400 × 1350 ; `fenetre-vue-interieur.webp` et `fenetre-vue-exterieur.webp` floues, 100 Ko au plus chacune.

**M. Captures et boucle visuelle** : `scripts/scene-captures.mjs` (repris de `avatar-captures.mjs`) ; chaque caméra à 1440 × 900 et 390 × 844, plus une vidéo du curseur de la tombée de la nuit et du pivot de la chaise ; dans `making-of/phase-03/ancres/` (le dossier `captures/` est ignoré par Git). Écarts écrits par rapport à A1–A5 et au storyboard de la DA, avec les questions de la section 9 du prompt ; 5 tours au plus.

**N. Revues** : code-reviewer, typescript-reviewer (fichiers `.mjs`), python-reviewer (`scripts/scene/`) ; `npm test` ; tout ce qui est CRITICAL ou HIGH corrigé.

**O. Arrêt 3 · livraison** (`making-of/phase-03/livraison.md`) : captures, rendus fixes, budgets, crédits, une ligne par skill. Après ton accord : entrée dans `making-of/notes.md`, statut dans CLAUDE.md, commit « phase 03 : scènes 3D », push.

## 7. Points de validation

1. Ce plan, le plan au sol et la silhouette.
2. Arrêt 1 : le blockout gris (volumes, ancres, cadrages, chemin, anneaux).
3. Arrêt 2 : la tranche finie (matière, lumière, format des textures).
4. Arrêt 3 : la livraison.

## 8. Téléchargements à autoriser

Rangés hors Git dans `blender/source/` ; provenance, licence et empreinte SHA-256 notées dans `blender/sources.json` et `making-of/credits.md`. Les textures sont passées en gris dans Blender.

| Fichier | Source | Licence | Taille | Pour |
|---|---|---|---|---|
| `snow_field_aerial` 2K (couleur, normale, rugosité, JPG) | Poly Haven | CC0 | 6,9 Mo | neige du terrain, vue de loin |
| `snow_02` 2K | Poly Haven | CC0 | 6,7 Mo | neige de près : chemin, perron, toit |
| `aerial_rocks_02` 2K | Poly Haven | CC0 | 8,7 Mo | roche du terrain (pentes > 38°) |
| `weathered_planks` 2K | Poly Haven | CC0 | 6,6 Mo | toit, perron, porte |
| `wood_planks_grey` 2K | Poly Haven | CC0 | 2,5 Mo | planches intérieures sous les pans |
| `herringbone_parquet` 2K | Poly Haven | CC0 | 7,6 Mo | parquet en chevrons (« old money ») |
| `stacked_stone_wall` 2K | Poly Haven | CC0 | 9,3 Mo | cheminée intérieure et extérieure |
| `american_walnut_veneer` 2K | Poly Haven | CC0 | 7,2 Mo | bureau en noyer |
| `brown_leather` 2K | Poly Haven | CC0 | 8,0 Mo | chaise en cuir |
| `Lantern_01` (glTF 1K) | Poly Haven | CC0 | 1,4 Mo | lanterne de la porte |
| `rock_07`, `rock_09`, `boulder_01` (glTF 1K) | Poly Haven | CC0 | 10,0 Mo | 3 variantes de rochers, réduites |
| `book_encyclopedia_set_01` (glTF 1K) | Poly Haven | CC0 | 3,3 Mo | livres de la bibliothèque |
| `ceramic_vase_02` (glTF 1K) | Poly Haven | CC0 | 0,8 Mo | vase de la branche de sapin |
| `KTX-Software-4.4.2-Windows-x64.exe` | GitHub, KhronosGroup/KTX-Software (dernière version, 04/10/2025) | Apache 2.0 | 6,4 Mo | compression KTX2 (installe `ktx`) |
| `docs/missions.png` | ton dépôt `krm3z/nasa-data-pipeline` | le tien | 49,5 Ko | écran du rendu fixe des compétences |

Total : environ 86 Mo. Le tapis en laine, les sapins, la chaise, la lampe de banquier, le bureau, l'écran et la cabane sont modélisés (rien de fiable et sobre en CC0). Licence de Poly Haven : https://polyhaven.com/license (tout est CC0).

## 9. Skills : ce que j'en applique (une ligne par skill)

| Skill | Appliqué concrètement |
|---|---|
| blender-web-pipeline | export GLB par script (`export_apply`, Y vers le haut, sans caméras ni lumières), check-list avant export (modificateurs appliqués, origines, noms), cuisson Combined par script |
| threejs-asset-pipeline | `inspect` avant et après, `validate` à zéro erreur ; meshopt en dernier ; `instance` pour sapins et rochers ; KTX2 UASTC/ETC1S ; décodeurs meshopt et KTX2 câblés dans la visionneuse |
| threejs-lighting | lumières dynamiques aux ancres en candela (lampe 200 cd de la DA), pas d'ombres temps réel à l'intérieur (lumière cuite), hémisphère et directionnelle pour l'extérieur |
| threejs-materials | atlas cuits en matériaux non éclairés (KHR_materials_unlit), émissifs EMI_* seuls en ambre, dynamiques en MeshStandardMaterial, une seule instance par matière |
| threejs-textures | couleurs en sRGB, données (masque, occlusion, normale, rugosité) en linéaire ; canal d'UV de la cuisson choisi exprès ; mémoire des textures comptée (≈ 22 Mo pour 2048² RGBA non compressé) |
| threejs-loaders | un seul KTX2Loader partagé avec `detectSupport` ; LoadingManager pour la progression ; nettoyage complet à la fermeture |
| threejs-geometry | filaire en LineSegments (arêtes isolées), points en Points ; instances pour les répétitions ; boîtes englobantes recalculées |
| threejs-performance | `renderer.info` affiché (appels, triangles), pixel ratio plafonné à 2, objets statiques sans mise à jour de matrice, `compileAsync` avant le premier rendu |
| substance-3d-texturing (règles de matière) | albédos gris entre 30 et 240 sRGB, métal 0 ou 1 (laiton de la lampe seul en métal), rugosité variée par matière, aucune lumière dans l'albédo |
| 3d-web-experience | budget triangles et appels fixé avant de modéliser, poster de secours (rendus fixes), DPR raisonnable |
| build-threejs-scroll-worlds | bible du monde dans ce plan (1 unité = 1 m, palette, matières, rôles des lumières), registre des caméras desktop et mobile, échelle contrôlée avec l'avatar à chaque ancre, preuve à 1440 × 900 et 390 × 844 |
| scroll-world-storytelling | les deux scènes servent la même histoire (dehors → dedans) ; une seule direction artistique ; mode « monde Three.js » |
| webgl-3d-object | vraie géométrie et vraie lumière ; la seule image trompe-l'œil est l'imposteur de vitre, annoncé |
| blender-motion-state-inspection | avatar assis contrôlé par mesures (pieds, cuisses, mains, traversées) à 0°, à -90° et pendant standToSit, avant les captures |
| site-3d-immersif | WebGLRenderer, focale longue pour l'accueil, composition asymétrique, pré-calcul de la lumière, poster si WebGL échoue ; anti-clichés (pas de chambre isométrique) |
| threejs-fundamentals (mot-clé) | FogExp2 aux densités de `ambiance.json`, AgX et exposition de la DA dans la visionneuse, Timer au lieu de Clock |
| threejs-postprocessing (mot-clé) | bloom de la visionneuse : EffectComposer, UnrealBloomPass (seuil 0,9), OutputPass en dernier |
| threejs-animation (mot-clé) | sitIdle et typing de `avatar.glb` dans la visionneuse, décalage de racine depuis ANCHOR_SEAT, mixer mis à jour avant tout réglage d'os |
| threejs-shaders (mot-clé) | ciel en dégradé (ShaderMaterial avec `tonemapping_fragment` et `colorspace_fragment`) dans la visionneuse |
| threejs-interaction (mot-clé) | OrbitControls dans la visionneuse (cible, amortissement), boutons DOM pour chaque caméra |
| threejs-react-three-fiber, react-three-fiber, web3d-integration-patterns | pas de React dans cette phase ; `anchors.json` pensé pour être lu tel quel en phase 05 |

## 10. Agents ECC

- **planner** : ce plan.
- **python-reviewer** : `scripts/scene/*.py`, en fin de phase.
- **typescript-reviewer** et **code-reviewer** : la visionneuse et les scripts Node, en fin de phase.
- **e2e-runner** : non utilisé ; les captures passent par le script maison de la phase 02 (Playwright).

## 11. Risques et parades

| Risque | Parade |
|---|---|
| Atlas trop lourds pour ≈ 2,7 Mo par scène | deux atlas au plus ; comparaison mesurée UASTC / ETC1S / WebP à l'arrêt 2 ; repli : 2048 → 1536 pour le mobilier |
| Coutures, bavures, bandes dans les noirs | marge de 8 px entre les îlots, cuisson en flottant mise à l'échelle avant le 8 bits, débruitage, densité de texels régulière, contrôle à la caméra la plus proche (accueil) |
| Cuissons et rendus longs qui coupent le serveur MCP | lancés par `blender.exe --background` avec un script, journal dans `blender/bake/` |
| Arêtes et points isolés cassés par l'optimisation | pas de `weld` ni de `simplify` sur eux ; nombre d'arêtes et de points contrôlé après `inspect` |
| Instances non détectées (`instance` exige 5 copies par défaut) | `--instance-min 2`, une seule matière par variante, nombre de nœuds instanciés contrôlé |
| Doublons entre la coque extérieure et l'intérieur | vitre, façade et PORTE seulement dans `exterior.glb` ; l'intérieur ne garde que les faces tournées vers dedans ; les deux GLB testés ensemble |
| Avatar qui traverse la chaise ou le bureau | contrôle mesuré image par image avant les captures ; mobilier de la phase 02, rien n'est réinventé |
| Pieds dans les marches du perron | question 6 |
| Montage des matières non éclairées à l'export | vérifié dans la doc de Blender 5.2 avant l'étape F |
| Limite d'utilisation en cours de route | une étape finie = `scene.blend` enregistré + une ligne dans `making-of/notes.md` |

## 12. Questions

1. **Plan au sol et silhouette** (section 3) : on part là-dessus ? L'alternative serait un bureau parallèle à la vitre, avatar de dos vu de dehors : on verrait l'écran par-dessus son épaule, mais on perd le profil de la vignette de la DA et la chaise doit tourner de 180° pour l'accueil. Je recommande la proposition.
2. **Montagnes** : anneaux vers 60, 85 et 120 m (plans de la DA) au lieu de 250, 500 et 900 m ?
3. **Terrain** : bruits par script (sans A.N.T.) et texture de données recolorée par le code (au lieu d'un albédo cuit) ?
4. **Téléchargements** de la section 8 (≈ 86 Mo) : d'accord pour toute la liste ? Pour KTX-Software, c'est un installeur Windows : je préfère que tu le lances toi-même depuis la page officielle (https://github.com/KhronosGroup/KTX-Software/releases/tag/v4.4.2, fichier `KTX-Software-4.4.2-Windows-x64.exe`). Je vérifie ensuite `ktx --version`.
5. **Mobile** : des caméras dédiées `ANCHOR_CAM_*_MOBILE` (recommandé : chaque cadre mobile est composé, pas recadré), ou une règle de focale dans le code ?
6. **Perron** : la neige tassée recouvre la première marche et il n'en reste qu'une de 18 cm, que l'avatar monte loin de la caméra (recommandé) ; ou deux marches franches, et la montée se fait hors champ ?
7. **Neige du toit** : 20 à 38 cm comme sur le dessin et la vignette de la DA (recommandé, lisible de loin dans la brume), ou 10 à 15 cm avec un bourrelet au faîtage et une congère au pied ?
8. **Fichiers dans Git** : `blender/scene.blend` dans Git (comme `avatar.blend`, images non empaquetées), avec des textures de travail grises réduites à 1K dans `blender/textures/scene/` (≈ 8 Mo) pour qu'il s'ouvre complet ; sources 2K et cuissons brutes hors Git (elles se refont par script). D'accord ?

## 13. Décisions par défaut (si tu ne dis rien)

- Réponses recommandées aux questions 1 à 8.
- Format des atlas : tranché à l'arrêt 2, sur la comparaison mesurée.
- Virage à W4 : amorti sur les derniers pas de walk, dans le code (phase 06) ; pas de nouveau clip.
- Contenu de l'écran : `docs/missions.png` pour le rendu fixe ; dans la visionneuse, une texture neutre (les vrais dashboards arrivent en phase 07).
- Neige qui tombe dans `entree-still.webp` : particules dans Blender, léger flou de mouvement, sans texte.
- Nommage : objets en MAJUSCULES, `MAT_*`, `EMI_*`, `ANCHOR_*` ; les caméras de suggestion sont des Empties `ANCHOR_CAM_*` orientés, avec focale et champ vertical en propriétés.
