# Phase 02 · avatar · livraison (V3, 27/11/2026)

Étape F faite de nuit, sans question (`prompts/02-etape-f.md`). **Validée par Kerem le 27/11/2026** (`prompts/02-reponses-validation.md`) : mobilier proposé, toutes les décisions de la section 1 et texte alternatif du poster. Commit « phase 02 : avatar ». Détail de chaque étape : `making-of/notes.md`.

## 1. À valider : les décisions prises cette nuit

Chaque fois, l'option la plus prudente ; tout se défait si tu préfères l'autre.

1. **Mobilier assis (F3) : conflit entre le brief et les animations.** Pieds au sol, Mixamo assoit l'avatar avec le dessous des cuisses à 0,315 m et les doigts de typing à 0,73 m. Aucun décalage de racine ne tient à la fois une assise à 0,48 m, un bureau à 0,75 m, les pieds au sol et les mains au clavier : avec l'assise à 0,48 m, les pieds flottent à 16,5 cm et les doigts tapent 14 cm au-dessus du clavier. Je n'ai pas retouché l'animation. Mobilier proposé pour les phases 03 et 07 : **assise 0,315 m, plateau 0,655 m, dessus du clavier 0,705 m, bord du bureau 0,45 m devant le centre de l'assise, clavier centré à 0,117 m du bord**. Avec un clavier à 0,30 m du bord, les genoux et les mains de sitIdle passent sous le plateau. Autre voie : retoucher les jambes et les bras en phase 07 (cinématique inverse), plus long. Rendus : `brut/etape-f/assise/planche-ajuste.png` (proposé) et `planche.png` (assise du brief).
2. **Walk sur place.** Mixamo a rendu la marche avec son avance (1,55 m par cycle). Je l'ai retirée des hanches : la marche boucle exactement. Vitesse à donner à la racine en phase 05 : 1,22 m/s.
3. **Extérieur, doigts.** L'auto-rig n'a trouvé que le pouce et l'index sur la main de 799 triangles (34 os au lieu de 52). Gardé tel quel : l'avatar en manteau ne fait que marcher et respirer, vu de loin. Pour avoir tous les doigts, il faudrait refaire l'auto-rig avec une main plus détaillée.
4. **Extérieur, bras écartés de 7°.** Sans cela, les mains entraient de 4 à 6 cm dans le manteau (idle et walk). C'est l'équivalent du réglage « Character Arm-Space » de Mixamo.
5. **standToSit recule de 0,42 m en s'asseyant.** Son décalage de racine est donc à part : il commence 0,42 m devant la chaise et finit exactement dans la pose de sitIdle.
6. **Montre** pondérée sur l'os de la main gauche seulement : le pouce tordait le bracelet.
7. **Fichiers.** Le nouvel `blender/avatar.blend` (3,3 Mo, sans SRC) entre dans Git. L'ancien (163 Mo, du 12/11) est rangé dans `blender/source/avatar-2026-11-12.blend`, hors Git, pas effacé.
8. **Vidéos** réencodées en VP9 : 2 Mo pour les 11 au lieu de 20 Mo. Les originales sont dans `brut/videos-brutes/`, hors Git.

## 2. Ressemblance

- Planches côte à côte, hors Git (elles montrent tes photos) : visage de face, de trois quarts et de profil, avec le rapport hauteur / largeur, dans `brut/etape-d/face-a-face-v5/planche-rapport.png` ; corps de face et mains dans `brut/etape-d/mains-v8/planche-photo.png`. Le visage n'a pas changé depuis ta validation du 26/11.
- Notes sur 5 : cheveux 4 · visage 4 (validé) · barbe 3,5 · lunettes 4,5 · silhouette 3,5 · tenue 4,5.

## 3. Budgets (F7)

Tableau mesuré : `budgets.md`.

| Modèle | Poids | Budget | Triangles | Os | Clips | Textures |
|---|---|---|---|---|---|---|
| avatar.glb | 1,27 Mo | 3 Mo | 26 535 | 52 | 9 | WebP 1024 (60 Ko) + rugosité 512 sans perte (59 Ko) |
| avatar-coat.glb | 375 Ko | 1,5 Mo | 11 643 | 34 | 2 | WebP 512 (18 Ko) + rugosité 512 (45 Ko) |
| coat.glb | 66 Ko | 300 Ko | 3 999 | — | statique | WebP 512 (8 Ko) |

Validation Khronos : 0 erreur (2 avertissements habituels, « maillage skinné enfant de l'armature »). Visionneuse : 60 images/s à 1 440 × 900 sur la RTX 5060 Ti (plafond de l'écran), 7 appels de dessin pour l'intérieur, 5 pour l'extérieur. Poster : `public/images/avatar-poster.webp`, 1 600 × 1 000, 17,6 Ko, 0,10 % d'ambre.

## 4. Clips

| Clip | Durée | Boucle | Note |
|---|---|---|---|
| idle | 7,1 s | oui | |
| wave | 0,73 s | oui | coucou debout, bras droit |
| standToSit | 2,73 s | non | recule de 0,42 m |
| sitIdle | 5,63 s | oui | mains sur les genoux |
| typing | 14,33 s | oui | |
| sitToType | 1,47 s | non | ajouté au plan et à `avatar-offsets.json` |
| typeToSit | 1,1 s | non | idem |
| walk | 1,3 s | oui | sur place, 1,22 m/s |
| waveSeated | 0,73 s | oui | bras droit de wave seul, à jouer par-dessus sitIdle |
| avatar-coat : walk, idle | 1,3 s · 7,23 s | oui | bras écartés de 7° |

## 5. Contrôles

- **F2** (`brut/etape-f/f2-mesures.json`) : face vers -Y ; pieds au sol à moins de 1 cm ; aucun glissement au repos ; aucune main dans le corps (0,2 cm au plus) ; walk boucle (0° et 0 mm) ; échelle des os à 1. Dans standToSit, les pieds se replacent de 9 cm : c'est un pas.
- **F3** : jonctions des hanches entre clips assis à 3 mm au plus ; valeurs dans `blender/avatar-offsets.json`.
- **Lunettes et montre** : elles suivent la tête et le poignet dans tous les clips (rendus de contrôle dans `brut/etape-f/transfert/`).
- **F4** : waveSeated naturel par-dessus sitIdle (`brut/etape-f/waveSeated/planche.png`).

## 6. Captures et vidéos (G)

- 8 angles par avatar et 4 pour le manteau, à 1 440 × 900 et 390 × 844 : `angles/` ; planches `v9-angles-avatar.webp` et `v9-angles-avatar-coat.webp`.
- Suivi de la souris (regard au centre, en haut à droite, en bas à gauche) : `v9-suivi-souris.webp`.
- Une vidéo de 10 s par clip : `videos/` (11 fichiers).
- Visionneuse : `dev/avatar-viewer.html`, à servir depuis la racine du dépôt (`npx serve` puis `/dev/avatar-viewer.html`). Commandes : modèle, clips, pause, suivi de la souris ; flèches du clavier sur la scène.

## 7. Skills : ce que j'en ai appliqué

| Skill | Bilan |
|---|---|
| blender-web-pipeline | Appliqué : transformations appliquées, Principled BSDF seul, orphelins purgés, export glTF avec `export_apply`, `export_yup`, sans morph ; meshopt à la place de Draco (prompt). |
| blender-motion-state-inspection | Appliqué : faits mesurés avant les captures (sol, glissement, mains, boucle, échelle, vecteur avant), seuils 1 à 2 cm. C'est cette méthode qui a révélé le décalage T-pose / A-pose. |
| threejs-asset-pipeline | Appliqué : inspect et validate, weld avant meshopt, commandes une par une, clips vérifiés après prune. |
| threejs-loaders | Appliqué : GLTFLoader avec MeshoptDecoder, libération complète au changement de modèle (géométries, matières, textures, squelette, cache du mélangeur). |
| threejs-animation | Appliqué : un AnimationMixer, fondus `crossFadeTo`, suivi après `mixer.update`, Timer. Découpage de sitIdle en deux clips synchrones : prévu en phase 06 (le fichier contient waveSeated). |
| threejs-materials | Appliqué : matières du glTF (KHR_materials_specular), verres sans écriture de profondeur. |
| threejs-textures | Appliqué : couleur en WebP qualité 80, rugosité en WebP sans perte. |
| threejs-lighting | Appliqué : hémisphérique faible, principale douce, RectAreaLight ambre derrière à gauche (baissée : vue de dos, elle dépassait les 5 % d'ambre). |
| threejs-fundamentals | Appliqué : importmap épinglée (0.187.0), DPR ≤ 2, `setAnimationLoop`, AgX, exposition 0,85. |
| threejs-performance | Appliqué : images par seconde sur 1 s, appels de dessin, `compileAsync`, moteur WebGL affiché. |
| 3d-web-experience | Appliqué : poids, temps de trame et poster de secours mesurés contre les budgets. |
| substance-3d-texturing | Appliqué en phase D (règles de matière) ; rien de nouveau ici. |
| webgl-3d-object | Appliqué (lecture) : clé, ambiante, contre-jour ; libération des ressources. |
| image | Appliqué : poster WebP compressé (17,6 Ko pour une cible de 200 Ko). Texte alternatif proposé : « Kerem Uysal en figurine d'argile grise, assis, de trois quarts, avec ses lunettes » (à ajouter à `content/` avec ton accord). |
| site-3d-immersif | Appliqué : WebGLRenderer, Timer, `dt` ≤ 1/30 s, pré-compilation. |
| add-mouse-driven-orbit | Appliqué : amorti indépendant de la fréquence (`1 − (1 − 0,055)^(dt·60)`), retour au centre quand la souris sort, rien au tactile. |

## 8. Revues de code

- python-reviewer et typescript-reviewer, lancés sur les scripts de l'étape F, `mains.py`, la visionneuse et les scripts Node.
- Corrigé : chargements de modèle concurrents ; suivi qui se cumulait sur un clip sans piste pour le cou (waveSeated seul) ; libellé du bouton Pause contradictoire pour un lecteur d'écran ; focus perdu au changement de modèle ; scène sans focus clavier ; paramètres d'adresse non validés ; navigateur de captures non fermé en cas d'erreur ; lecture des erreurs du validateur (colonne de gravité au lieu d'une expression régulière) ; serveur local qui tombait sur un fichier verrouillé ; boucle possible sans fin au rangement des modificateurs ; montre sans poids non signalée ; double ouverture des bras possible ; restauration des pistes et du manteau après export ; contrôle du bord de la main greffée ; code mort.
- Laissé, faible risque : three.js sans empreinte d'intégrité (outil local) ; le serveur local sert toute la racine sur 127.0.0.1 ; scripts Blender non transactionnels (la chaîne repart des sources à chaque fois) ; quelques fonctions de contrôle qui laissent l'action en place dans la scène de travail.
- `npm test` : 64 tests passent (dont les 10 du suivi).

## 9. Après ta validation

Statut de la phase dans `CLAUDE.md`, commit « phase 02 : avatar », push. Hors Git (déjà dans `.gitignore`) : `blender/mixamo/`, `blender/export/`, `blender/source/`, `making-of/**/brut/`.
