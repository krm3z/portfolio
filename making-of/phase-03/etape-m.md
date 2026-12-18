# Phase 03 · Étapes M et N : L2 allégé adopté, captures finales, tests (18/12/2026)

Demandé (`prompts/03-reponses-etape-l2.md`) : adopter une version allégée du test L2. Rochers fins, sapins en volume, détail de roche et de neige sur le terrain. Neige en 1K (et non 2K) sur ordinateur. Atlas de la pierre en 1K. Nouveaux budgets : 6 / 3 / 10 Mo sur ordinateur, 8 Mo sur mobile. Deux variantes gardées. Puis captures avant / après, tests, commit.

## Ce qui a changé dans la chaîne

- `scripts/scene/decor.py` : sapin en volume (SAPIN_13, SAPIN_06, 8 710 triangles) et 8 rochers fins de 4 000 triangles autour de l'arrivée. Les réglages sont dans `blender/scene-cotes.json` → `decor.sapins.volume` et `decor.rochers.finsArrivee`.
- `scripts/scene/cuisson.py` :
  - nouvel atlas de la pierre en 1 024 px (CHEMINEE_INT, ATRE, MANTEAU), au même facteur 8 bits que l'atlas principal ;
  - la bibliothèque reste dans l'atlas principal ;
  - les poutres restent cuites par sommet ;
  - tolérance de coupe de 0,1 mm dans `rangees_de_sommets`. Sans elle, chaque cuisson recoupait les poutres (5 044 → 8 448 sommets), et interior.glb dépassait son budget de 18 Ko.
- `scripts/scene-optimiser.mjs` : deux variantes, neige en 1 024 px pour les deux. Le script sort en erreur si un budget est dépassé.
- `scripts/scene-verifier.mjs` vérifie les deux variantes.
- Nouveaux scripts : `scene-nettete.mjs` et `scene-planche-etape-m.mjs`.

## Les deux variantes et la visionneuse

| Variante | Dossier | Rochers et roche du terrain | Atlas principal | Atlas de la pierre | Neige |
|---|---|---|---|---|---|
| ordinateur | `public/models/` | 512 px | 2 048 px | 1 024 px | 1 024 px |
| mobile | `public/models/mobile/` | 256 px | 1 024 px | 1 024 px | 1 024 px |

Les avatars (`avatar.glb`, `avatar-coat.glb`, `coat.glb`) sont les mêmes pour les deux variantes et restent dans `public/models/`.

La visionneuse lit la variante dans l'adresse :

- `dev/scene-viewer.html` charge la variante ordinateur ;
- `dev/scene-viewer.html?modeles=mobile` charge la variante mobile ;
- un autre nom arrête le chargement avec une erreur.

Le choix automatique selon l'appareil reste pour la phase 05.

## Poids

| | exterior.glb | interior.glb | Avatars | Avant l'accueil | Budget |
|---|---|---|---|---|---|
| Ordinateur | 5 391 Kio (budget 6 Mio) | 3 057 Kio (budget 3 Mio) | 1 712 Kio | 9,92 Mio | 10 Mio |
| Mobile | 4 123 Kio | 1 747 Kio | 1 712 Kio | 7,40 Mio | 8 Mio |
| Site validé (avant M, mesuré en L2) | 3 029 Kio | 2 640 Kio | 1 712 Kio | 7,21 Mio | 8 Mio |

Les budgets sont calculés en Mio (1 024 × 1 024 octets), comme depuis la phase 02.

**Ordinateur.**
- Il reste 15 Kio de marge sur interior.glb et 80 Kio sur le total.
- Compté en Mo décimaux, le total fait 10,40 Mo (10 404 112 octets).

**Mobile.** Le total fait 7,76 Mo décimaux.

Les deux variantes ont :
- 52 appels de dessin dans le fichier ;
- 198 546 triangles avant l'accueil ;
- une mémoire de textures de 25,5 Mio sur ordinateur et de 19,75 Mio sur mobile.

D'où vient le poids d'interior.glb sur ordinateur :

| Élément | Poids |
|---|---|
| Atlas principal 2 048 px | 1 843 Kio |
| Atlas de la pierre 1 024 px | 346 Kio |
| Cuir (couleur et normales) | 480 Kio |
| Écran | 73 Kio |
| Ombre de la chaise | 18 Kio |
| Géométrie | environ 300 Kio |

## Contrôles

- Ancres : `blender/anchors.json` est identique, à l'octet près, après l'export.
- `scene-verifier.mjs`, ordinateur et mobile :
  - 31 ancres à 0 mm ;
  - chemin : 178 points, pire écart 0,6 mm ;
  - genèse : 1 375 arêtes et 1 200 points ;
  - aucun écart.
- Validateur glTF : 0 erreur sur les 4 fichiers.
  - Les avertissements sont ceux qui existaient déjà : type MIME KTX2 inconnu du validateur, et tangentes calculées pour le cuir.
- Vitest : 13 fichiers, 97 tests, tous passent.
- Visionneuse : les 9 captures se sont faites sans erreur. Elles tournent à 60 images par seconde sur ce PC, avec 25 à 39 appels pour la scène et 65 à 91 avec la lueur et le post-traitement.
- Sphère de contrôle : pas remesurée, car elle n'a pas changé.

## Netteté

Mesure : laplacien absolu moyen sur des cadres fixes des captures.

| Zone | Blender | Site validé | Test L2 (2K) | Adopté |
|---|---|---|---|---|
| ARRIVÉE, neige du premier plan | 1,09 | 0,08 | 0,32 | **0,32** |
| ACCUEIL, pierre de la cheminée (haut) | 2,44 | 1,51 | 2,18 | **1,58** |
| ACCUEIL, pierre de la cheminée (bas) | 1,69 | 1,22 | 1,52 | **1,26** |
| ACCUEIL, âtre | 21,54 | 21,62 | 24,25 | **21,86** |
| ARRIVÉE mobile, neige | | 0,03 | 0,23 | **0,23** |
| ACCUEIL mobile, pierre | 2,29 | 1,53 | 1,71 | **1,60** |

**Neige.**
- La neige en 1K donne la même netteté que la 2K du test (0,32).
- Différence pixel à pixel dans le cadre de la neige, test 2K contre adopté :
  - moyenne : 0,14 niveau sur 255 ;
  - maximum : 5 niveaux.
- Pour comparer, le site validé contre l'adopté donne 0,69 en moyenne et 13 au maximum.
- À cette distance, l'écran ne montre pas plus de 1K. Pas besoin de valeur intermédiaire.

**Pierre.**
- Le haut est à 1,58 et le bas à 1,26. Les deux sont au-dessus du site validé, qui était à 1,55 et 1,23 dans la mesure de L2, et à 1,51 et 1,22 dans la recapture de M.
- La pierre reste en dessous du test 2K, comme prévu.

**Densité de l'atlas.**
- Pierre : 188, 201 et 225 texels par mètre, contre 170, 151 et 169 sur le site validé.
- Bibliothèque : 168 texels par mètre, au-dessus du minimum de 150.

## Planches

- `etape-m/planche-bureau.webp` : ARRIVÉE, ACCUEIL, COMPÉTENCES et CONTACT à 1 440 × 900, site validé contre modèles adoptés.
- `etape-m/planche-mobile.webp` : les mêmes plans à 390 × 844, avec la variante mobile.
- `etape-m/planche-neige-pierre.webp` : agrandissements de la neige (validé, 2K, 1K) et de la pierre (validé, adopté).

Captures brutes :
- `etape-m/avant/` : site validé ;
- `etape-m/apres/` et `etape-m/apres-mobile/` : modèles adoptés ;
- mesures : `nettete.json` et les fichiers `mesures.json` de chaque dossier.

Ce que montrent les planches :
- ARRIVÉE : rochers fins plus détaillés, sapins en volume, neige grainée au premier plan au lieu d'un aplat.
- Intérieur : ACCUEIL, COMPÉTENCES et CONTACT ne changent qu'à la pierre de la cheminée, un peu plus nette.
- Ni la lumière, ni l'avatar, ni les cadrages ne bougent.

## Chiffres

- Recuissons : 5 min 41 s, puis 5 min 55 s, celle-ci après correction des poutres.
- Export : 5 s. Optimiseur pour les deux variantes : 41 s.
- Captures : 9 plans, plus `arrivee-chemin`.

## Revues de fin de phase (N)

- python-reviewer (`decor.py`, `cuisson.py`, `export.py`) : aucun problème CRITICAL ni HIGH. Deux points MEDIUM sont laissés, car ils ne se produisent pas avec les réglages actuels :
  - un nom listé deux fois dans `finsArrivee` ou `sapins.volume.objets` lèverait une `KeyError` ;
  - `export.py` ne remet pas `hide_viewport` en place si l'export plante (`scene.blend` n'est pas enregistré après l'export).
- typescript-reviewer (scripts Node, visionneuse, `dev/lib`) : un HIGH, corrigé.
  - `scene-nettete.mjs`, `scene-planche-etape-m.mjs` et `scene-planche-etape-l.mjs` affichaient l'erreur mais sortaient avec le code 0. Ils mettent maintenant `process.exitCode = 1`.
  - Les chiffres de netteté ci-dessus viennent d'un passage réussi le 18/12, à 15 h 15.
- Corrigé aussi : `?clip=constructor` et `?sphere=toString` faisaient planter la visionneuse. Elle vérifie maintenant ces paramètres avec `Object.hasOwn`. Après la correction, la capture CONTACT est identique au pixel près.
- Laissé : si l'optimiseur plante au milieu, `public/models/` peut garder un mélange d'anciens et de nouveaux GLB. Il faut alors le relancer en entier.

## Skills : bilan de fin de phase (une ligne par skill du plan)

| Skill | Bilan |
|---|---|
| blender-web-pipeline | Appliqué : export par script, check-list avant export, cuisson Combined par script. |
| threejs-asset-pipeline | Appliqué : instance, meshopt en dernier, KTX2 UASTC, validation à 0 erreur, deux variantes de textures. |
| threejs-lighting | Appliqué : lumières dynamiques en candela dans la visionneuse, intérieur cuit sans ombres temps réel. |
| threejs-materials | Appliqué : atlas non éclairés, émissifs EMI_* seuls en ambre. |
| threejs-textures | Appliqué : sRGB et linéaire séparés ; texture de données du terrain réencodée en RGBA puis contrôlée ; mémoire comptée. |
| threejs-loaders | Appliqué : un KTX2Loader partagé, variante choisie par `?modeles=`. |
| threejs-geometry | Appliqué : genèse en LineSegments et Points, instances. |
| threejs-performance | Appliqué : `renderer.info` à chaque capture, 60 images par seconde, pixel ratio plafonné. |
| substance-3d-texturing | Appliqué : albédos gris dans les bornes, métal seulement sur le laiton de la lampe. |
| 3d-web-experience | Appliqué : budgets fixés avant la modélisation, puis revus avec Kerem. Les rendus fixes de secours restent pour la phase 05. |
| build-threejs-scroll-worlds | Appliqué : registre des caméras ordinateur et mobile, échelle contrôlée à chaque ancre. |
| scroll-world-storytelling | Appliqué : un seul monde, de l'extérieur à l'intérieur. Le pilotage par le scroll vient en phase 05. |
| webgl-3d-object | Appliqué : vraie géométrie, seule la vitre est un imposteur. |
| blender-motion-state-inspection | Appliqué : assise mesurée (pieds, mains, traversées). |
| site-3d-immersif | Appliqué : WebGLRenderer, lumière précalculée, composition asymétrique de l'accueil. |
| threejs-fundamentals, threejs-postprocessing, threejs-animation, threejs-shaders, threejs-interaction | Appliqués dans la visionneuse : brouillard, AgX, bloom sélectif, clips de l'avatar, ciel et feu en shader, OrbitControls. |
| threejs-react-three-fiber, react-three-fiber, web3d-integration-patterns | Non applicables : pas de React dans cette phase. `anchors.json` est prêt pour la phase 05. |

## Ouvert pour la phase 05

- Choisir la variante (`public/models/` ou `public/models/mobile/`) selon l'appareil, au chargement.
- Reporter dans le site les réglages de la visionneuse :
  - bloom × 2/3 ;
  - chemise × 0,86 ;
  - correction de la lampe (+4,7 %) ;
  - dégradé de la vitre ;
  - shaders du terrain détaillé et du feu.
- `ambiance.json` : émission de la vitre à 0,18. Neige de nuit : 55 contre 46, à régler.
- Rendus fixes de Blender pour le secours sans WebGL et pour `prefers-reduced-motion` : pas encore faits.
- Marge de poids sur ordinateur :
  - 15 Kio sur interior.glb et 80 Kio sur le total ;
  - tout ajout de texture à l'intérieur demande une économie ailleurs, ou une décision sur le budget.

## Pistes de réalisme pour la phase 05 (estimations, rien n'est mesuré)

| Piste | Poids ajouté | Coût au rendu | Travail |
|---|---|---|---|
| Neige : ondulations (deuxième échelle des normales de neige déjà chargées, mélangée selon la distance) | 0 Ko | négligeable (2 lectures de texture de plus) | ½ jour |
| Neige : lumière rasante (lune basse et froide qui éclaire le relief du terrain dans le shader, sans ombres portées) | 0 Ko | faible | 1 jour |
| Lumière rasante avec ombres des rochers et des sapins (carte d'ombre) | 0 Ko | 1 passe d'ombre, environ +15 à 25 appels à ARRIVÉE ; à couper sur mobile | 1 jour |
| Neige : scintillement (paillettes selon l'angle de vue, sous le seuil du bloom pour garder l'ambre seul) | 0 Ko | négligeable | ½ jour |
| Neige qui tombe (2 000 à 5 000 points) | 0 Ko | 1 appel | ½ à 1 jour |
| Traces de pas le long du chemin de l'avatar | 50 à 100 Ko | 1 appel | 1 jour |
| Nappes de brume basses animées | 0 à 50 Ko | 1 ou 2 appels, transparence | 1 jour |
| Tous les sapins visibles en volume (même maillage instancié) | environ 0 Ko | +8 700 triangles par sapin, environ +100 000 sur ordinateur ; à garder plat sur mobile | ½ jour |
| Profondeur de champ légère (DA) | 0 Ko | 2 passes plein écran ; à réduire ou couper sur mobile | ½ jour |
