# Phase 02 · Avatar · plan

> Statut : **validé par Kerem le 08/11/2026** (réponses mot pour mot : `prompts/02-reponses-plan.md`). Exécution en cours : outillage fait, retouches contrôlées, étape C faite par Kerem, essais analysés (`making-of/phase-02/essais.md`), V1 validé (`prompts/02-reponses-v1.md`). Étape D faite sur l'intérieur v1 et le manteau v1 (D1 à D8, D10, montre). **V2 validé le 12/11/2026** (`prompts/02-reponses-v2.md`) : notes de ressemblance acceptées, corps mince accepté, tête refaite seule (étape B pour la tête, vues `tete-*` préparées, essais `tete-v1` et `tete-v2` à générer), puis greffée sur les deux corps avec lunettes et cou réajustés. Essais extérieurs v3 et v4 lancés par Kerem. **13/11/2026** : les 4 essais (`tete-v1`, `tete-v2`, `avatar-exterieur-v3`, `avatar-exterieur-v4`) sont analysés (`essais.md`, deuxième série) ; recommandation : tete-v1 et extérieur v3, validée par Kerem (`prompts/02-greffe.md`). **15/11/2026** : tête greffée sur l'intérieur v1 (24 999 triangles) et sur l'extérieur v3 (10 999), cou raccourci, lunettes recalculées, iris, moustache et barbe peints, peau un cran plus foncée ; versions A et B de la bouche rendues ; **version B choisie** par Kerem (`prompts/02-corrections-visage.md`) ; corrections faites sur les deux modèles : texture recuite sur la forme finale, yeux ouverts et iris symétriques, peau foncée de deux crans, bord de cheveux, dessous du menton et col de l'extérieur repris ; rendus `v4-rendus*.webp`. Version B validée ; corrections de forme et de texture d'après les photos (`prompts/02-corrections-forme.md`) faites sur les deux modèles, rendus `v5-rendus*.webp`, rapport hauteur / largeur du visage 1,45 (photo 1,48). **26/11/2026** : visage validé (4 sur 5, `prompts/02-export-mixamo.md`), éclats des cheveux et facettes de l'extérieur corrigés, moustache un cran plus visible ; **D9 fait** : `blender/export/mixamo-interieur.fbx` et `mixamo-exterieur.fbx`, contrôlés par réimport. Mixamo refuse ces FBX puis accepte l'OBJ sans matériau (`mixamo-*-nu.obj`, `prompts/02-export-mixamo-nu.md`). Mains : moufles faites de primitives (`prompts/02-mains.md`), refusées ; remplacées par une vraie main du pack Human Base Meshes de Blender Studio, CC0 (`prompts/02-mains-reelles.md`), greffée sur les deux avatars, OBJ nus réexportés. Étape E faite par Kerem le 27/11 (Standard Skeleton 65, 12 fichiers). **Étapes F et G faites le 27/11/2026 ; livraison V3 : `making-of/phase-02/livraison.md`, validée par Kerem le 27/11/2026** (`prompts/02-reponses-validation.md`) : mobilier proposé et toutes les décisions de la nuit.
> Date : 08/11/2026 · Prompt : `prompts/02-avatar.md` · Consignes : `prompts/02-consignes-prealables.md`
> Plan établi avec l'agent planner (relancé après l'arrêt de la session sur la limite d'utilisation), confronté à mon brouillon, puis fusionné (section 4).

## 1. Ce que je comprends

- **Lecture du brief** : trois modèles web (toi sans manteau, toi en manteau long vu de loin, le manteau seul sur un cintre), animés pour les phases 03 à 07, plus une visionneuse de test et une image fixe de secours. La ressemblance passe par la forme (cheveux, barbe, lunettes, visage, silhouette), pas par une texture photo : une figurine d'argile en plusieurs gris.
- **Chaîne** : images stylisées (faites) → modèle 3D généré par un outil en ligne (toi) → nettoyage, gris, lunettes dans Blender (moi) → rig et animations sur Mixamo (toi) → contrôles, export, compression, visionneuse (moi).
- **Ce qui compte le plus** : un visage à 4 sur 5 au moins, des bras qui se déforment bien au clavier et au coucou, des fichiers sous les budgets (3 Mo, 1,5 Mo, 300 Ko).

## 2. Déjà fait pendant la préparation

- Prompt enregistré mot pour mot (`prompts/02-avatar.md`), consignes préalables aussi (`prompts/02-consignes-prealables.md`).
- Chemins : CLAUDE.md et `making-of/notes.md` ne citaient pas l'ancien dossier, seulement l'obligation de quitter OneDrive. Les deux disent maintenant que c'est fait (`C:\dev\portfolio`). Le plan de la phase 01 n'est pas modifié (archive).
- Préalables : Blender 5.2.3 LTS répond par le serveur MCP « blender » (addon 0.5.0) ; les 11 photos sont là (6 du visage dont le sourire, 5 du corps : la photo en plus est le second profil du corps). Rien ne manque.
- Contrôle de cohérence des 12 images : section 3.
- Vérifié pour l'étape C :
  - convention de Tencent, sur l'exemple officiel du dépôt Hunyuan3D-2 : la case « left » attend la vue où l'on voit le côté gauche du personnage, nez vers la gauche de l'image (tes fichiers `*-gauche.png`) ;
  - `3d.hunyuanglobal.com` mène à `hy3d.tencent.ai`, connexion obligatoire, outils regroupés dans « 3D Studio » (Geometry Generation, Retopology, Texture Painting) ; sa politique de confidentialité s'affiche en image, je n'ai pas pu la lire ;
  - la licence du modèle ouvert Hunyuan 3D (2.0 et 2.1) exclut l'Union européenne, le Royaume-Uni et la Corée du Sud : la démo Hugging Face n'est donc pas un secours possible depuis la France ;
  - Mixamo répond aujourd'hui, l'auto-rig est toujours proposé.
- Versions vérifiées avec `npm view` : three 0.187.0 (30/10/2026), `@gltf-transform/cli` 4.5.1, serve 14.2.7. Options de l'exporteur glTF et de l'import FBX de Blender 5.2 relevées (section 5, étapes 9 et 10).
- Skills lus en entier, avec leurs références (section 9). Environnement : Python 3.14 par `py`, sans Pillow, numpy ni rembg ; uv 0.13.

## 3. Contrôle de cohérence des 12 images (étape B)

Méthode : chaque vue détourée par comparaison au fond, ramenée à la même hauteur, pieds alignés ; mesure du haut du crâne, du bas des chaussures, de la ceinture, de l'ourlet et des largeurs ligne par ligne. Planche locale, hors Git : `making-of/phase-02/brut/coherence-vues.png` (mesures : `coherence-mesures.json`).

**Ce qui est cohérent**
- Hauteur du personnage identique dans les 8 vues à 0,4 % près (1280 à 1288 px).
- Ceinture à 47,1–47,4 % de la hauteur dans les 4 vues intérieures : moins de 0,5 cm d'écart à l'échelle de 1,75 m.
- Même visage, même coupe (rideau devant, dégradé court sur les côtés et la nuque), même chemise rentrée, même pantalon à pinces, mêmes mocassins, mêmes manches retroussées.
- Le manteau seul (`manteau.png`) a le même col tailleur, la même longueur relative et la même laine que le manteau porté.
- `portrait-lunettes.png` donne un bon modèle pour les lunettes : cercles noirs rectangulaires, double pont doré, branches dorées, plaquettes visibles de trois quarts.

**Les écarts, du plus grave au moins grave**
1. **Les deux vues « droite » ne sont pas des profils** (`interieur-droite.png`, `exterieur-droite.png`) : elles sont tournées d'environ 25 à 30° vers l'avant (devant de la chemise visible, main gauche devant le corps, pieds décalés) et sont 29 % plus larges que les vues gauche, qui sont de vrais profils. Un outil multi-vues suppose 0°, 90°, 180° et 270° : cette vue déformerait le volume.
2. **Bras trop près du corps** (écart au brief, pas entre les vues) : environ 12° au lieu de 30 à 45°. Le haut des manches touche le flanc de l'aisselle au coude. Conséquences : bras soudés au torse dans le modèle 3D, puis aisselles étirées quand Mixamo remet le personnage en T-pose, et mauvaises déformations au clavier et au coucou.
3. **La montre** : bracelet cuir brun en face, dos et droite ; absente dans `interieur-gauche.png` alors que le poignet gauche y est au premier plan ; bracelet métal argenté dans `exterieur-gauche.png`.
4. **L'ourlet du manteau** varie de 70,9 % (face) à 73,1 % (dos) de la hauteur : jusqu'à 3,8 cm. Mineur, il se redresse au nettoyage.
5. Bande de fond plus claire au centre des vues séparées (recadrage puis élargissement du canevas). Sans effet : les outils détourent le personnage.

**Images à refaire**
- **Les 3 vues intérieures envoyées à l'outil** (`interieur-face`, `interieur-gauche`, `interieur-dos`) : seulement pour écarter les bras à environ 35° du corps, rien d'autre (question 2). C'est la correction la moins chère : réparer les bras dans Blender obligerait à inventer la face intérieure des bras et le flanc, que l'outil n'a jamais vus.
- **Aucune autre** : les vues droite ne sont pas envoyées (question 1), la montre est modélisée à part (décision par défaut 3), l'ourlet se corrige au nettoyage. Les vues extérieures restent telles quelles : l'avatar en manteau ne fait que marcher et respirer, vu de loin ; on ne les retouche que si son essai sort avec les bras soudés.

**Contrôle des retouches (08/11/2026)** · mesures sur détourage rembg (modèle `u2net_human_seg`), planche locale `making-of/phase-02/brut/vues-controle.png`, mesures `vues-mesures.json`.
- Kerem a remplacé `interieur-face.png` et `interieur-dos` (arrivé en `.webp`), en 1024 px : bras à 38,9–39,6°, montre retirée. Il a gardé `interieur-gauche.png` : la retouche de profil changeait la silhouette.
- Même échelle que les vues d'origine : le personnage occupe 89 % de la hauteur de l'image dans toutes les vues.
- Ceinture à 47,3 ± 0,1 % de la hauteur dans les 4 vues intérieures (écart < 0,3 cm).
- Visage identique à la planche d'origine (coiffure, sourcils, yeux, nez, barbe), lumière un peu plus neutre : `visage-avant-apres.png`.
- Seul écart : sur le profil gardé tel quel, le bout des doigts est 3,8 % plus bas que de face et de dos (environ 6,7 cm), parce que ses bras sont restés à 12°. Mineur : l'outil prend l'écart des bras sur la face ; je vérifie les mains sur chaque essai.
- Vues prêtes à envoyer (1024 px, torse centré, pieds alignés) et miroirs dans `references/stylise-prepare/` ; montre effacée du miroir extérieur.

## 4. Ce qui change après la confrontation avec le planner

| Point | Mon brouillon | Planner | Retenu |
|---|---|---|---|
| Bras collés | Option A-pose de l'outil, sinon séparation dans Blender | Retoucher les 3 vues intérieures avant l'étape C | **Planner.** Le remesh soude tout contact, la T-pose de Mixamo étire les aisselles ; corriger l'image coûte moins cher (question 2) |
| Gris par zones | Zones repérées par la couleur | Couleur + position : pantalon, chaussures, ceinture et cheveux sont tous sombres | **Planner.** Carte des zones (couleur et hauteur), courbe à trois points sur la tête pour garder le dégradé de la barbe |
| Remesh voxel | Toujours (D4 du prompt) | Seulement si le maillage n'est pas étanche | **Planner.** C'est le but du remesh dans le prompt ; sinon il soude doigts et aisselles. Écart au prompt, à valider |
| Noms des os | Préfixes normalisés, `mixamorig:Neck` noté | Os renommés sans préfixe : three.js retire « : » (`mixamorig:Neck` devient `mixamorigNeck`) | **Planner.** Noms identiques dans les deux avatars ; `avatar-offsets.json` note les noms tels que three.js les voit |
| Coucou assis | sitIdle filtré à la volée | sitIdle découpé au chargement en deux clips synchrones (corps sans bras droit, bras droit seul) ; seul le bras passe en fondu vers waveSeated | **Planner**, plus précis |
| Montre | Enfant rigide de l'avant-bras | Transfert de poids depuis la peau | **Planner** : en rigide, elle flotte quand le poignet tourne |
| Suivi de la souris | Rotations sur le cou et la tête | Calcul dans le repère de l'avatar, puis conversion dans le repère de chaque os | **Planner** : les axes des os Mixamo ne sont pas ceux de l'avatar |
| Secours de l'étape C | Démo Hugging Face | Licence à vérifier | **Vérifié** : licence hors Union européenne → retirée des secours |
| Validation de l'export | Export d'essai au premier rig | Rig de test (cube à deux os, deux actions) dès le début | **Planner** : on valide la chaîne avant le vrai avatar |
| gltf-transform | Chaîne avec resample et meshopt | Commandes une par une, jamais `optimize` (il simplifie, fusionne et aplatit) ; rugosité en WebP sans perte | **Planner** |
| Poster | Rendu Eevee sur fond night | Film transparent puis fond #0E0F11 posé ensuite (AgX décale le fond) ; ambre ≤ 5 % mesuré | **Planner** |
| Coucou de Mixamo | Montage seul | Essayer un vrai coucou assis s'il existe | Décision par défaut 13 : tu le télécharges s'il existe, je compare au montage du prompt |
| Fichiers de la phase 01 | Non prévu | `vitest.config.mjs` et `scripts/lib/serveur.mjs` à compléter | **Retenu, je te préviens (règle 8)** : deux ajouts, rien ne change pour la page DA |
| Skills | 15 lignes | Ajouter threejs-textures ; iris #1A1B1D = 26, sous le plancher de 30 | **Retenu** (section 9) |

## 5. Étapes, dans l'ordre

« Moi » = Claude, « Kerem » = toi. Chaque étape finit par un critère vérifiable.

**0. V0 (Kerem).** Tu valides le plan et tu réponds aux questions. Rien ne démarre avant.

**1. Outillage (moi).**
- `.venv` Python à la racine (`py -m venv .venv`, puis `pip install rembg[cpu] pillow numpy`), versions écrites dans `scripts/avatar/requirements.txt` ; repli `uv venv --python 3.12` si onnxruntime n'existe pas pour Python 3.14.
- `npm i -D @gltf-transform/cli@4.5.1` (version exacte).
- `.gitignore` selon la question 4.
- Deux ajouts à des fichiers de la phase 01 (règle 8) : `vitest.config.mjs` lit aussi `dev/**/*.test.mjs` ; `scripts/lib/serveur.mjs` sert `.mjs` comme JavaScript et `.glb` (sans le bon type, le navigateur refuse un module).
- *Fin quand* : imports Python passés, `gltf-transform --version` = 4.5.1, `npm test` et `npm run da:captures` toujours verts.

**2. Retouche des bras (Kerem, si question 2 = a).** Les 3 vues intérieures envoyées, bras à environ 35° du corps, rien d'autre. Nouveaux noms à côté des originaux, qui restent intacts : `interieur-face-bras.png`, `interieur-gauche-bras.png`, `interieur-dos-bras.png`.

**3. Contrôle des retouches et vues dérivées (moi).**
- Je remesure hauteurs, ceinture et angle des bras ; je compare le visage, zone par zone, avec les originaux.
- Miroirs de la vue gauche dans `references/stylise-prepare/` (hors Git) : intérieur depuis la vue retouchée, extérieur depuis `exterieur-gauche.png`, montre retirée.
- *Fin quand* : planche alignée, écarts ≤ 0,5 %, bras ≥ 30°, même visage. Tu la vois, puis tu lances l'étape C.

**4. Étape C (Kerem)** : section 6. Tu me donnes l'outil, les vues, les réglages, les crédits utilisés et ce que disent les conditions ; je note tout dans `making-of/phase-02/essais.md`. *Fin* : essais dans `blender/source/`.

**5. Planches d'essais (moi) → V1.**
- Rendus des 4 angles de l'avatar seul dans `making-of/phase-02/essais/` ; la version avec l'image stylisée à côté va dans `brut/` (hors Git).
- Pour chaque essai : écart bras-torse, maillage étanche ou non, triangles, mains.
- *Fin quand* : une recommandation par modèle ; tu choisis.

**6. Étape D (moi) → V2.**
- D1–D2 : `blender/avatar.blend`, collection `SRC` ; 1,75 m, pieds à Z = 0, centré, face vers −Y, transformations appliquées.
- D3 : morceaux détachés (< 0,5 % des sommets), sommets fusionnés à 0,0001 m, normales, trous.
- D4 : remesh voxel 4 mm seulement si le maillage n'est pas étanche ; decimate (22 000–28 000 triangles intérieur, 8 000–12 000 extérieur, 3 000–5 000 manteau), visage protégé par un groupe de sommets ; shade smooth, Weighted Normal.
- D5 : `scripts/avatar/texture-grise.py` (Pillow, numpy) avec une carte des zones (couleur et hauteur : chaussures sous la cheville, ceinture vers 47 %, cheveux au-dessus du front). Vêtements : valeur cible et un peu de détail pour les plis. Tête : courbe à trois points (iris, poils, peau) qui garde le dégradé de la barbe. Zones sans cible (blanc des yeux, lèvres) : courbe générale. Flou 1–2 px, taches de peau nettoyées. Rebake en Smart UV Project : 1024 px intérieur, 512 px extérieur et manteau.
- D6 : bake AO (Cycles, 128 échantillons, 0,1 m) multipliée dans la couleur.
- D7 : `MAT_ARGILE` (rugosité 0,6, spéculaire 0,3) ; chemise à 0,45 par une texture de rugosité 512 px.
- D10 : lunettes ajustées sur le nez et les oreilles (contrôle de face et de profil), montre posée.
- D8 : rendus Eevee 1024 × 1024 (face, trois quarts, profil, dos ; studio gris, liseré ambre) dans `blender/renders/`, notes sur 5.
- *Fin quand* : triangles dans les fourchettes, chaque zone à ±4 niveaux de sa cible (mesuré avant l'AO), rendus avec lunettes. **V2** : je propose les notes, tu tranches. Visage sous 4 sur 5 : on refait l'étape B.
- **Fait (09 et 12/11)** : intérieur 25 000 triangles, manteau 3 999, lunettes 848 et 332, montre 220 ; zones à moins de 1 niveau de leur cible ; UV du visage d'un seul tenant (`uv_visage_continu`) ; rendus dans `blender/renders/` et face-à-face avec les photos (hors Git). Détail et « refait et pourquoi » : `making-of/notes.md`. Reste après V2 : SRC retirée de `avatar.blend` en fin de phase, deux ombres sombres sur une manche du manteau (texture générée).

**7. D9 (moi).** `blender/export/mixamo-interieur.fbx` et `mixamo-exterieur.fbx`, sans lunettes ni montre. *Fin* : chaque fichier se réimporte proprement dans une scène vide.

**8. Étape E (Kerem)** : section 7. Fichiers dans `blender/mixamo/`.

**9. F1–F5 (moi).**
- Import FBX avec `ignore_leaf_bones=True` ; sommets et UV comparés aux nôtres ; `MAT_ARGILE` réassigné, Weighted Normal refait.
- Un script renomme les os sans préfixe (Hips, Spine2, Neck, Head…), mêmes noms dans les deux avatars, groupes de sommets et courbes de toutes les actions compris. Actions : `idle`, `wave`, `standToSit`, `sitIdle`, `typing`, `sitToType`, `typeToSit`, `walk` (+ `waveSeated`). sitToType et typeToSit ajoutés le 27/11/2026 (`prompts/02-etape-f.md`) : transitions de la section Compétences.
- Échelle appliquée et courbes de position multipliées par 0,01 (sinon les hanches s'envolent) ; Z des pieds contrôlé.
- Lunettes : enfant de l'os Head. Montre : transfert de poids depuis la peau.
- F2 : `making-of/phase-02/rapport-mouvement.md` (forme du skill blender-motion-state-inspection), avec la vitesse de recul du pied d'appui sur walk (vitesse de la racine en phase 05).
- F3 : chaise et bureau de test ; décalage de chaque clip assis par rapport à `ANCHOR_SEAT`, hanches à moins de 2 cm à la jonction standToSit → sitIdle, distance siège-bureau. **Mobilier validé par Kerem le 27/11/2026** (`prompts/02-reponses-validation.md`), à utiliser en phases 03 et 07 à la place de 0,48 / 0,75 / 0,76 : assise 0,315 m, plateau 0,655 m, dessus du clavier 0,705 m, bord du bureau 0,45 m devant le centre de l'assise, clavier centré à 0,117 m du bord. Avec ces valeurs, l'avatar a les pieds au sol et les doigts au-dessus des touches, sans retouche des animations (`blender/avatar-offsets.json` → `assise.mobilier_valide`).
- F4 : `waveSeated` (bras droit de wave), rendu de test sur sitIdle.
- F5 : noms des os tels que three.js les voit.
- *Fin quand* : rapport sans échec ; lunettes et montre suivent dans tous les clips.

**10. F6–F8 (moi).**
- Export glTF : `export_animation_mode='ACTIONS'`, `export_morph=False`, `export_apply`, `export_yup`, skinning, 30 images/s, optimisation des animations.
- `scripts/avatar-optimiser.mjs`, commandes une par une : inspect, weld, resample, prune, dedup, textures WebP (couleur qualité 80, rugosité sans perte), meshopt en dernier, validate.
- Sorties : `public/models/avatar.glb` (9 clips), `avatar-coat.glb` (2 clips), `coat.glb` (statique, origine au crochet du cintre) ; tableau des budgets.
- F8 : `public/images/avatar-poster.webp` 1600 × 1000 (assis, en buste, trois quarts, liseré ambre) : film transparent puis fond #0E0F11, ambre ≤ 5 % mesuré comme en phase 01.
- *Fin quand* : validate sans erreur ; inspect montre 9 et 2 clips bien nommés ; 3 / 1,5 / 0,3 Mo tenus.

**11. Étape G (moi).**
- `dev/avatar-viewer.html` (three.js par importmap épinglée), `dev/lib/suivi-tete.mjs` et ses tests Vitest (limites, répartition 40/60, amorti, conversion de repère).
- `scripts/avatar-captures.mjs` (Playwright) avec un mode reproductible `?capture=1&modele=…&clip=…&t=…&angle=…` : 8 angles par avatar à 1440 × 900 et 390 × 844, une vidéo de 10 s par clip, dans `making-of/phase-02/`.
- Images par seconde mesurées avec la carte graphique ; la visionneuse affiche le nom du moteur WebGL (on voit tout de suite un rendu logiciel).
- *Fin quand* : boucle visuelle en 5 tours au plus, console propre.

**12. Revues et livraison (moi) → V3.** code-reviewer, typescript-reviewer, python-reviewer ; `npm test`. Livraison : tes photos et l'avatar côte à côte sous les mêmes angles (planche locale), notes de ressemblance, budgets, captures, vidéos, bilan des skills. Après ta validation : `making-of/notes.md`, statut dans CLAUDE.md, commit « phase 02 : avatar », push.

## 6. Étape C · tes instructions (image vers 3D)

**Avant d'envoyer quoi que ce soit**
1. Ouvre `3d.hunyuanglobal.com` (l'adresse mène à `hy3d.tencent.ai`) et connecte-toi.
2. Lis les conditions d'utilisation et la politique de confidentialité (liens sous le bouton de connexion). Trois points : l'usage est-il permis depuis la France ? les créations gratuites sont-elles publiques ? les images servent-elles à l'entraînement ? Si l'usage n'est pas permis depuis la France, on passe à Tripo ou Meshy (question 3). Dans tous les cas : images stylisées seulement, jamais tes photos.

**Réglages**
3. « 3D Studio », module Geometry Generation, entrée par image en multi-vues.
4. Prends les vues dans `references/stylise-prepare/` (même cadrage, même échelle, préparées par `scripts/avatar/preparer-vues.py`), pas dans `references/stylise/` :
   - Front : `interieur-face.png`
   - Left : `interieur-gauche.png` (nez vers la gauche de l'image, convention de Tencent)
   - Back : `interieur-dos.png`
   - Right : vide pour le premier essai, `interieur-droite-miroir.png` pour le deuxième
5. Géométrie : la plus haute qualité proposée (nombre de faces maximal). Texture : activée. Si la géométrie sort sans texture, passe Texture Painting seulement sur le ou les deux meilleurs essais, pour économiser les crédits.
6. Si Retopology est gratuit, ajoute une version retopologisée du meilleur essai (en plus, pas à la place).
7. Option de pose standard (A-pose) : inutile, les bras des vues intérieures sont déjà à 39°.
8. Export : GLB, textures comprises.

**Essais et noms de fichiers** (tout dans `blender/source/`)

| Fichier | Vues envoyées |
|---|---|
| `avatar-interieur-v1.glb` | `interieur-face`, `interieur-gauche`, `interieur-dos` |
| `avatar-interieur-v2.glb` | les mêmes + `interieur-droite-miroir` en Right |
| `avatar-exterieur-v1.glb` | `exterieur-face`, `exterieur-gauche`, `exterieur-dos` |
| `avatar-exterieur-v2.glb` | les mêmes + `exterieur-droite-miroir` en Right (montre effacée) |
| `manteau-v1.glb`, `manteau-v2.glb` | `references/stylise/manteau.png` seul (mode image unique), deux tirages |
| `avatar-exterieur-v3.glb` (12/11) | `exterieur-face`, `exterieur-gauche`, `exterieur-dos` retouchés et recadrés (`preparer-vues.py exterieur-v3`) |
| `avatar-exterieur-v4.glb` (12/11) | les mêmes + `exterieur-droite-miroir` en Right (montre effacée) |
| `tete-v1.glb` (12/11) | `tete-face`, `tete-gauche`, `tete-dos` (bustes, préparés par `preparer-vues.py tete`) |
| `tete-v2.glb` (12/11) | les mêmes + `tete-droite-miroir` en Right |

**Après les essais de tête (moi)** : analyse et choix comme en V1 (nez, visage, barbe, cou) ; greffe de la tête retenue sur l'intérieur v1 et sur l'extérieur retenu (coupe au cou au-dessus des cols, cou raccourci, union, lissage, décimation), puis nouvelles UV et cuissons ; lunettes recalculées par `accessoires.py` ; barbe et moustache peintes dans la texture grise si l'essai les rate (gris plus foncé, flou doux) ; peau foncée d'un cran (`CRAN_PEAU`, valeur à confirmer par Kerem).

**Contrôle rapide dans l'aperçu, avant de télécharger** : fais tourner le modèle. Le nez doit être devant, pas de second visage derrière le crâne, les mains entières, un espace visible entre les bras et le torse. Si le visage se retrouve derrière ou en double, la case gauche est inversée : relance avec la vue gauche dans la case Right.

**Si Hunyuan n'est pas possible**
- Tripo (multi-vues) ou Meshy : offres gratuites sous licence CC BY 4.0, modèles publics → images stylisées seulement, crédit dans le making-of. Multi-vues et option A-pose de Meshy : payantes, avec quelques essais gratuits.
- Pas la démo Hugging Face : la licence du modèle ouvert exclut l'Union européenne.

Ensuite, j'importe tous les essais, je fais les planches et je te recommande le meilleur de chaque modèle (V1).

## 7. Étape E · tes instructions (Mixamo)

Je te les redonnerai au moment de l'étape, après V2. Réglages prévus :

1. `mixamo.com`, compte Adobe gratuit. « Upload Character » avec `blender/export/mixamo-interieur-nu.obj` (26/11/2026 : Mixamo refuse les FBX, accepte l'OBJ sans matériau ; les textures reviennent à l'étape F, UV inchangées).
2. Marqueurs : menton (Chin), poignets (Wrists), coudes (Elbows), genoux (Knees), aine (Groin). « Use Symmetry » coché. Squelette **« Standard Skeleton (65) », avec doigts** (changement noté le 26/11/2026, `prompts/02-mains-reelles.md`) : les mains ont maintenant des doigts séparés et un peu écartés. Le premier rig, fait en « No Fingers (25) » sur les moufles, est abandonné.
3. Personnage riggé : « Download », Format « FBX Binary (.fbx) », Pose « T-pose », Skin « With Skin ».
4. Chaque animation : Format « FBX Binary (.fbx) », Skin « Without Skin », Frames per Second « 30 », Keyframe Reduction « none ». Breathing Idle (ou la respiration la plus calme), Waving, Stand To Sit, Sitting Idle, Typing, Walking avec « In Place » coché. Les versions les plus sobres. Curseur « Character Arm-Space » augmenté si les bras traversent le corps.
5. Si un coucou assis existe (recherche « sitting wave » ou « seated wave »), télécharge-le aussi, mêmes réglages.
6. Même chose avec `mixamo-exterieur-nu.obj` (même squelette, avec doigts) : personnage riggé, Walking (« In Place ») et Breathing Idle.
7. Tout va dans `blender/mixamo/`, noms clairs (`interieur-perso.fbx`, `interieur-typing.fbx`…).

Si Mixamo ne répond pas (en maintenance, déjà tombé en panne en juin 2025), je passe par Rigify dans Blender et je te préviens : c'est plus long.

## 8. Points de validation et travail en parallèle

**Où l'on s'arrête**
- V0 · ce plan et tes réponses.
- Contrôle des retouches (étape 3) · tu vois la planche avant de lancer l'étape C.
- V1 · choix des essais : c'est ta ressemblance, toi seul peux juger.
- V2 · ressemblance avec les lunettes, avant Mixamo : on n'anime pas un visage raté.
- V3 · livraison.

**Pendant la retouche et l'étape C** : étape A en version légère (photos préparées pour les comparaisons et les lunettes, sans te demander de photos à refaire), lunettes et montre, chaise et bureau de test, rig de test (cube à deux os, deux actions : export, compression, chargement dans la visionneuse), fonctions du suivi et leurs tests, coquille de la visionneuse.
**Pendant l'étape E** : chaîne d'optimisation sur l'avatar statique (poids du maillage et de la texture connus avant les animations), visionneuse sur l'avatar statique (matières, AgX, lumières), éclairage du poster, script d'inspection du mouvement prêt sur le rig de test.

## 9. Skills : ce que j'en applique (une ligne par skill)

Lus en entier, avec leurs fichiers de référence quand ils y renvoient pour une tâche de cette phase.

| Skill | Ce que j'en applique |
|---|---|
| blender-web-pipeline (+ gltf_export_guide, optimization_strategies, bpy_api_reference) | Checklist avant export (transformations et modificateurs appliqués, fusion des sommets, Principled BSDF seul, données orphelines purgées, noms clairs) ; Smart UV Project et bake ; export glTF avec `export_apply`, `export_yup`, sans morph targets ; Blender en ligne de commande pour les rendus longs. Le Draco du skill est remplacé par meshopt, demandé par le prompt. |
| blender-motion-state-inspection | Contrôles F2 par des faits mesurés avant toute capture : inventaire, noms des os, vecteur avant (cou → tête, orteils), Z minimal des pieds image par image, dérive du pied d'appui, échelle des os, première et dernière image de walk ; seuils 1–2 cm et 5 % ; rapport « Image · Constat · Preuve ». |
| threejs-asset-pipeline | `inspect` avant et après, `validate` à zéro erreur, `weld` avant meshopt, meshopt en dernier, commandes une par une plutôt que `optimize` ; vérification que `prune` garde tous les clips ; MeshoptDecoder dans la visionneuse. |
| threejs-loaders | GLTFLoader avec `setMeshoptDecoder`, `SkeletonUtils.clone` si deux avatars, libération (dispose) au changement de modèle. |
| threejs-animation | Un AnimationMixer, une action par clip, `crossFadeTo`, rotation du cou et de la tête après `mixer.update()`, `Timer` au lieu de `Clock`, sitIdle découpé en deux clips synchrones pour le coucou, sphère englobante du SkinnedMesh recalculée. |
| threejs-materials | MeshStandardMaterial, ou Physical si l'export garde le spéculaire 0,3 ; couleur en sRGB ; occlusion cuite dans la couleur (pas d'aoMap) ; verres très transparents avec `depthWrite: false`. |
| threejs-textures (trouvé par mots-clés) | Couleur en sRGB, rugosité et métal en données linéaires ; rugosité lue dans le canal vert, métal dans le bleu ; une WebP se décompresse en RGBA dans la carte graphique (mémoire comptée) ; anisotropie. |
| threejs-lighting | Visionneuse : HemisphereLight faible, DirectionalLight principale douce, RectAreaLight ambre derrière à gauche (`RectAreaLightUniformsLib.init()`, Standard et Physical seulement). |
| threejs-fundamentals | three.js par importmap épinglée, WebGLRenderer, DPR ≤ 2, `setAnimationLoop`, redimensionnement, fond night, AgX et exposition 0,85 comme `ambiance.json`. |
| threejs-performance (trouvé par mots-clés) | Compteurs `renderer.info.render.triangles` et `calls` lus après `render()`, images par seconde moyennées sur 1 s, `compileAsync` au chargement, mémoire des textures estimée. |
| 3d-web-experience | Indicateur de chargement, poster de secours, poids, décodage et temps de trame mesurés contre les budgets. |
| substance-3d-texturing (+ pbr_channel_guide) | Règles de matière sans Substance : albédo entre 30 et 240 en sRGB (cheveux 43, chaussures 30, chemise 228) ; l'iris #1A1B1D vaut 26, sous le plancher, mais le prompt l'emporte et la zone est minuscule ; rugosité par matière ; marge de bake contre les coutures. Metalness binaire selon le skill, 0,6 selon le prompt : le prompt l'emporte (règle 5 de CLAUDE.md). |
| webgl-3d-object (lecture) | Lumière clé + ambiante + contre-jour, image fixe en mouvement réduit, libération des ressources. |
| image | Poster WebP 1600 × 1000 compressé (cible < 200 Ko) ; texte alternatif proposé, ajouté à `content/` plus tard avec ton accord. La partie prompts ne s'applique pas : l'étape B est faite. |
| site-3d-immersif (+ three-2026, perf-a11y, portfolio-recruteur, anti-cliche) | WebGLRenderer, `Timer`, `dt` ≤ 1/30 s, pré-compilation, DPR ≤ 2 ; la 3D crée le lieu, le DOM porte le sens ; poster si WebGL échoue. |
| add-mouse-driven-orbit (trouvé par mots-clés) | Suivi de la souris : amorti indépendant de la fréquence d'affichage, `alpha = 1 − (1 − 0,055)^(dt·60)`, retour au centre quand la souris sort, rien au tactile, image fixe en mouvement réduit. |

Trouvés par mots-clés mais non retenus : threejs-react-three-fiber et react-three-fiber (visionneuse en three.js pur ; phase 04 et après), build-awwwards-quality-sites (sa règle « des photos pour chaque avatar » contredit le brief), ads et video (faux positifs : « avatar » au sens photo de profil ou avatar vidéo).

## 10. Agents ECC

- planner : ce plan (relancé une fois après l'arrêt de la session).
- Fin de phase : code-reviewer et typescript-reviewer (JavaScript de la visionneuse et des scripts), python-reviewer (scripts Python).
- e2e-runner : captures et vidéos, si besoin.
- Non prévus ici (CLAUDE.md) : architect (phase 04), performance-optimizer (phases 05 et 11), a11y-architect (phases 06 à 11), react-reviewer (pas de React).

## 11. Risques et parades

| Risque | Parade |
|---|---|
| Vues droite en trois-quarts | Pas envoyées ; essai avec la vue gauche en miroir (question 1) |
| Bras soudés : le remesh fusionne tout contact plus fin qu'un voxel, la T-pose étire les aisselles | Vues retouchées (question 2) ; écart bras-torse mesuré sur chaque essai |
| Zones sombres impossibles à séparer par la couleur ; lumière cuite dans la texture | Carte des zones (couleur et hauteur) ; cibles mesurées avant l'AO |
| Visage abîmé par le remesh et le decimate | Remesh seulement s'il le faut ; visage protégé par un groupe de sommets |
| Montre incohérente, puis qui traverse le poignet | Montre modélisée à part, transfert de poids |
| Hunyuan : usage depuis la France, quota, conditions inconnues | Question 3 ; images stylisées seulement ; Tripo ou Meshy en secours |
| Mixamo en panne | Rigify, plus long : je te préviens |
| Préfixes d'os variables ; three.js retire « : » | Renommage scripté ; test `getObjectByName` dans la visionneuse |
| Échelle 0,01 appliquée seule : les hanches s'envolent | Courbes de position × 0,01 ; Z des pieds contrôlé |
| Maillage remis en T-pose par Mixamo, aisselles étirées | Contrôle dans typing et wave |
| Pan arrière du manteau étiré entre les jambes à la marche | Poids de l'ourlet déplacés vers Hips ; contrôle de dos |
| Saut entre standToSit et sitIdle ; mains loin du clavier | Décalage par clip ; hanches à moins de 2 cm à la jonction ; distance siège-bureau notée |
| Actions à emplacements de Blender 5 à l'export | Rig de test dès le début ; repli `export_animation_mode='NLA_TRACKS'` |
| Coucou mélangé à 50/50 avec sitIdle par le mixer | sitIdle découpé en deux clips synchrones |
| Animations au-delà du budget (7 clips, jusqu'à 65 os) | resample, meshopt, pas de doigts s'ils ne servent pas |
| Rugosité abîmée par une WebP avec perte | WebP sans perte pour cette texture |
| Fond du poster décalé par AgX | Film transparent, fond #0E0F11 posé ensuite |
| Images par seconde faussées par le rendu logiciel | Mesure avec la carte graphique ; nom du moteur WebGL affiché |
| Pas d'onnxruntime pour Python 3.14 | uv avec Python 3.12 |
| `avatar.blend` au-delà de 50 Mo | SRC dans un fichier à part ignoré par Git ; enregistrement compressé |
| Tes photos ou tes images stylisées dans le dépôt public | Question 4 |
| Visage sous 4 sur 5 | Étape B refaite, arrêt en V2 |
| Limite d'utilisation en cours de route | Point d'étape dans `making-of/notes.md` à la fin de chaque étape, `avatar.blend` enregistré |

## 12. Questions

**Réponses de Kerem (08/11/2026)** : 1 (a), 2 (a), 3 (a) sinon (b), 4 (a). Il accepte aussi le remesh seulement si le maillage n'est pas étanche, et les deux ajouts aux fichiers de la phase 01. Outil : la plateforme mondiale officielle (20 générations gratuites par jour) ; il vérifie lui-même ses conditions avant d'envoyer quoi que ce soit. Les vues retouchées n'auront plus de montre.

1. **Vues droite en trois-quarts.** (a) On ne les envoie pas ; un essai de plus avec la vue gauche en miroir. **Recommandé** : rien à refaire, et le miroir reste fidèle, ta pose et ta coiffure sont presque symétriques. (b) Tu refais deux vrais profils droits. (c) On les envoie telles quelles (déconseillé).
2. **Bras collés au corps.** (a) Tu retouches les 3 vues intérieures envoyées (face, gauche, dos) : bras à environ 35°, rien d'autre, avec le générateur de l'étape B, environ 30 minutes ; je contrôle avant l'étape C. **Recommandé** : l'avatar intérieur tape au clavier et fait coucou, vu de près. (b) On essaie d'abord l'option A-pose de l'outil, et tu retouches seulement si les bras sortent soudés. (c) Je sépare les bras dans Blender (dernier recours, résultat moins propre aux aisselles).
3. **Outil.** (a) Hunyuan officiel, si ses conditions permettent l'usage depuis la France ; tu notes si les créations sont publiques et si les images servent à l'entraînement. (b) Tripo ou Meshy en gratuit : modèles publics sous CC BY 4.0, crédit dans le making-of. (c) Un mois payant (modèles privés, option A-pose ; prix à vérifier sur le site). **Recommandé : (a), sinon (b).** De toute façon, `avatar.glb` sera téléchargeable sur le site.
4. **Ce qui entre dans Git.** (a) Hors Git : essais générés, FBX de Mixamo, exports intermédiaires, et toute planche qui montre une photo ou une image stylisée. Dans Git : les rendus de l'avatar seul, les scripts, les modèles finaux, `avatar.blend` s'il fait moins de 50 Mo. **Recommandé** : ça prolonge la décision de la phase 00. (b) Les intermédiaires entrent aussi dans Git (100 à 300 Mo dans un dépôt public) ; photos et images stylisées restent dehors.

## 13. Décisions par défaut (si tu ne dis rien)

1. Versions : three 0.187.0 par importmap (repli 0.186.0, la version de référence des skills) ; `@gltf-transform/cli` 4.5.1 ; serve 14.2.7 pour toi, le serveur du projet pour les captures.
2. Python : `.venv` à la racine, ignoré par Git, versions dans `scripts/avatar/requirements.txt`.
3. Montre modélisée à part (environ 200 triangles, bracelet #2A2B2E, boîtier #A9ABAE en métal 0,6 / rugosité 0,35), liée par transfert de poids ; la bosse produite par l'outil est lissée.
4. Lunettes : enfant de l'os Head ; 1 500 triangles (intérieur) et 500 (extérieur).
5. Os sans préfixe, mêmes noms dans les deux avatars.
6. Spéculaire 0,3 gardé, donc MeshPhysicalMaterial dans three.js ; retour à 0,5 si le coût se voit.
7. Squelette sans doigts si les mains sortent en moufle.
8. `avatar.glb` : 9 clips (walk, idle, wave, standToSit, sitIdle, typing, sitToType, typeToSit, waveSeated) ; sitToType et typeToSit ajoutés le 27/11/2026.
9. `avatar-offsets.json` : décalage de chaque clip assis par rapport à `ANCHOR_SEAT`, distance siège-bureau, vitesse de walk, noms des os, conventions (mètres ; −Y dans Blender = +Z dans three.js).
10. Origine de `coat.glb` au crochet du cintre (pose sur `ANCHOR_COAT` en phase 03).
11. Captures : 8 angles pour `avatar.glb` et `avatar-coat.glb`, 4 pour `coat.glb` ; vidéos webm de 10 s en 1280 × 800.
12. Visionneuse en français, au clavier, anneau de focus ambre de 2 px décalé de 3 px ; en mouvement réduit, clips arrêtés et suivi coupé au départ.
13. Si Mixamo propose un coucou assis, je le compare au montage waveSeated du prompt et je te montre les deux ; le montage reste le repli.
14. Si `avatar.blend` dépasse 50 Mo : SRC dans un fichier à part, hors Git, et je te préviens.
