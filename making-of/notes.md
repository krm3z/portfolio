# Making-of · journal des phases

Une entrée par phase : ce qui a été demandé, ce qui a été refait et pourquoi, les chiffres.

---

## Phase 00 · Mise en place du projet (07/11/2026)

**Demandé** : récupérer les skills de Lelon, créer l'arborescence, écrire les tables de contenu fr/en et leur schéma TypeScript, écrire CLAUDE.md, créer le dépôt GitHub public krm3z/portfolio.

**Fait**
- `.claude/` et `skills-lock.json` copiés depuis krm3z/Lelon (branche main). Le CLAUDE.md de Lelon n'a pas été copié.
- Contrôle avant publication : aucun secret réel dans `.claude/` (les clés de `mcp-configs/mcp-servers.json` sont des valeurs fictives du type `YOUR_..._HERE`).
- Six JSON par langue dans `content/`, schéma dans `types/content.ts`, contrôle automatique : JSON valides, mêmes clés en fr et en en, chaque slug et chaque ligne de parcours citée existe, `tsc --strict` sans erreur.
- CLAUDE.md : sections B à G extraites du prompt par script, puis vérifiées ligne à ligne (219 lignes sur 219).

**Refait et pourquoi**
- Les questions des projets 06, 07 et 08 : je les avais formulées moi-même. La section F ne les donne pas, donc je les ai vidées en attendant la réponse de Kerem (règle « zéro invention »).
- `references/photos/` et `references/stylise/` exclus du premier commit : le dépôt est public et ces dossiers contiennent le visage de Kerem. Publication seulement après son accord.

**Validation (même jour)** : Kerem a donné les questions des projets 06 à 08, choisi les textes d'interface (loader avec son nom, « Me contacter », micro-texte « // Portfolio © 2026 »), fixé la traduction des années (« 1st, 2nd, 3rd year of Bachelor's ») et les intitulés des 13 phases. J'ai retiré 17 jeux de règles ECC sans rapport avec le projet (ArkTS, Vue, PHP, Rust…). On garde common, python, react, typescript et web. Phase validée en un seul aller-retour.

**Chiffres**
- Skills : 282 · agents : 71 · commandes : 98 (conformes aux comptes attendus).
- Poids de `.claude/` : environ 51 Mo (le plus gros fichier : une vidéo de démo de 3,8 Mo dans le skill scroll-world-storytelling).
- Tours de boucle visuelle : 0 (aucun rendu dans cette phase).

---

## Phase 01 · Direction artistique (validée le 08/11/2026)

**Point d'étape (07/11/2026, avant validation du plan)**
- Prompt enregistré mot pour mot dans `prompts/01-direction-artistique.md`.
- Skills lus : les 28 demandés (SKILL.md en entier) et 16 autres trouvés par mots-clés (design, typo, couleur, mouvement, lumière 3D). Tableau « une ligne par skill » prêt.
- Vérifié : chiffres NASA du README (conformes au prompt), licences des polices (General Sans : ITF Free Font License, pas de redistribution ni de sous-ensemble ; Geist : SIL OFL 1.1), gris des barres du graphique (#66686C, contraste ≥ 3:1).
- Plan rédigé avec l'agent planner (une première tentative a été coupée par la limite d'utilisation, relancée à la reprise) et fusionné avec le tableau des skills : `making-of/phase-01/plan.md`.
- Plan validé par Kerem (réponses enregistrées dans `prompts/01-reponses-plan.md`) :
  - OneDrive : on reste dans le dossier synchronisé pour la phase 01. **Le déplacement du projet hors de OneDrive est obligatoire avant la phase 04.** *Fait le 08/11/2026, avant la phase 02 : le projet est dans `C:\dev\portfolio`.*
  - Cabane : A-frame moderne, grande façade triangulaire vitrée côté bureau (on y voit l'avatar assis), petite cheminée, toit à forte pente qui retient la neige, silhouette lisible dans le brouillard et en monochrome.
  - Focus sur fond clair : anneau ambre de 2 px entouré d'un liseré night de 1 px, sur fond clair uniquement.
  - Boucles : bouton pause à côté du son ; avec `prefers-reduced-motion`, les boucles sont arrêtées dès le départ.
  - Grille mobile : 4 colonnes à 390 px (au lieu de 12 colonnes regroupées par 3).
- Exécution en cours (voir les points d'étape ci-dessous).

**Point d'étape · exécution**
- Fait : outillage (Playwright 1.65 et son Chromium, pngjs, Vitest, axe), fonctions pures testées, `design/tokens.css`, `design/motion.json`, `design/ambiance.json` (valeurs de départ), fichiers tiers avec provenance, assemblage `scripts/da-build.mjs`, captures `scripts/da-captures.mjs`, mesure d'ambre `scripts/da-ambre.mjs` (étalonnée à 3,00 %), sections 04, 05, 06. 42 tests passent.
- Reste : sections 01, 02, 03, 07 à 13, script de focus, boucle de vérification, revues, livraison.

**Point d'étape · arrêt sur limite d'utilisation (07/11/2026, après-midi)**
- Fait depuis : sections 07 (composants), 08 (dataviz NASA), 09 (matière et lumière) et 11 (ambiances) construites et vérifiées en capture à 1440 px.
- Ambiances : rendu 2D calculé comme la future scène (`design/src/svg/paysage.mjs` : brouillard FogExp2 par plan, vignettage de postprocessing, relief, cabane A-frame, treillis de données). Export PNG 1200 × 675 et contraste mesuré sur les pixels : `node scripts/da-ambiances.mjs` → `making-of/phase-01/ambiances/` et `rapports/ambiances-contraste.json`.
- `ambiance.json` affiné : brouillard du jour plus dense (0,062, caché à 95 % à 27,9 m, seuls le treillis et la cabane se voient), bois désaturé `#57534E` ajouté, micro-texte en couleur par zone (`interface.texte.haut/bas`). L'heure bleue passe de 2,92:1 à 4,77:1 en bas à gauche avec un texte night sur la neige. `contrasteMin` reste à écrire avec les valeurs mesurées.
- Outils ajoutés : `scripts/da-zoom.mjs` (capture agrandie d'un élément), `lib/scene.mjs` (smoothstep, vignettage, couleur au loin) avec ses tests ; `typographier` pose les espaces insécables françaises. 48 tests passent.
- Reste, dans l'ordre : vérifier 09 et 11 à 390 px ; écrire `contrasteMin` ; recommandation d'ambiance en 3 lignes dans la section 11 ; sections 10 (mouvement), 02, 03, 12, 01 (moment orchestré), 13 (textes) ; alléger la page (740 Ko, à cause des 7 paysages de la section 09) ; script de focus ; boucle de vérification (ambre, contrastes, focus, revues) ; livraison.

**Livraison (07/11/2026, soir) · en attente du choix d'ambiance de Kerem**

*Demandé* : une page de direction artistique autonome en 13 sections, `tokens.css`, `motion.json` (avec la version réduite de chaque animation) et `ambiance.json` (l'état « jour » et trois ambiances candidates) ; captures à 1440 et 390 px, ambre ≤ 5 % hors palette, contrastes AA, focus clavier sur chaque composant, revues, 5 tours au plus.

*Fait*
- `design/direction-artistique.html` : 13 sections assemblées par `scripts/da-build.mjs` depuis `design/src/`. Toutes les valeurs affichées sont lues dans les trois fichiers de design ; tous les textes du site viennent de `content/`.
- Ambiances calculées comme la future scène (brouillard FogExp2 par plan, vignettage de postprocessing) ; contraste du micro-texte calculé, testé (`contrasteMin`) et vérifié sur les pixels.
- Huit démos de mouvement avec « Rejouer » et « Mouvement réduit », planches de 5 instants et vidéo (`making-of/phase-01/mouvement/`).
- Scripts de vérification : captures, ambre, focus clavier (planche de focus), axe, ambiances, planches de mouvement, archive.
- Archives commitées : `avant/` (tour 0, construction), `intermediaire/` (tour 1, avant les revues), `apres/` (tour 2), `ambiances/`, `mouvement/`, `rapports/`. Bilan des skills : `making-of/phase-01/skills-bilan.md`.

*Refait et pourquoi*
- Section 09 : dessins invisibles (le kit et le calque de vignettage partageaient la classe `.vignette`) ; grain et vignettage illisibles sur une scène sombre, refaits sur l'état « jour » ; teinte verte dans les flous (filtres en espace linéaire), passés en sRGB.
- Paysages : relief ajouté (flancs à l'ombre, couloirs rocheux, rochers) ; treillis refait en grille secouée sur deux profondeurs ; poids de la page ramené de 981 à 777 Ko.
- Heure bleue : « Faites défiler » illisible sur la neige (2,92:1) ; règle d'une couleur par zone (night sur la neige : 4,77:1).
- Focus : les liens d'un accordéon fermé étaient atteignables au clavier (masqués aussi au clavier maintenant) ; l'anneau du cadre qui défile (démo h) était recouvert par son contenu (porté par la scène).
- axe : lignes de timeline à 35 % d'opacité, illisibles avant le passage du point (elles restent en mist, 6,5:1, puis passent en snow) ; aperçus de contrastes en échec redessinés en SVG ; noms accessibles qui reprennent « KU » et « FR / EN ».
- Relectures de code (code-reviewer, typescript-reviewer) : serveur local protégé contre une adresse mal formée, erreurs volontairement ignorées limitées à l'annulation, compteur et loader sans boucles en double, dernière fenêtre d'écran comptée dans la mesure d'ambre.
- Gardés malgré la revue d'animation, car demandés dans le brief : soulignement de lien en 0,45 s, point « En cours » qui pulse.

*Chiffres*
- Tours de boucle visuelle : 3 (0 construction, 1 avant revues, 2 final) sur 5 autorisés.
- Ambre hors palette : 0,15 % à 390 px, 0,18 % à 1440 px ; pire écran : 3,34 % (en-tête, 390 px) et 2,84 % (composants, 1440 px).
- Focus clavier : 76/76 éléments à 1440 px, 55/55 à 390 px, ordre du DOM respecté, anneau conforme partout, contraste de l'anneau ≥ 7,9:1 ; 8 actions au clavier vérifiées.
- axe : 0 violation aux deux largeurs (contrastes sous les calques fixes vérifiés par la table des tokens).
- Micro-texte sur les ambiances : 13:1 (jour), 8,6:1 (brume claire), 4,5:1 (heure bleue), 8,7:1 (nuit tombée).
- Page : 777 Ko, 135 Ko compressé ; pleine page 1440 × 40 465 px. Tests : 53. Images par seconde : sans objet (pas de 3D dans cette phase).

**Validation (08/11/2026)**

*Décidé par Kerem* : ambiance 3 · Nuit tombée, sans emprunt ; l'heure bleue devient l'étape intermédiaire de la tombée de la nuit pendant l'entrée (phases 03 et 05). Les 11 propositions de textes sont validées, sauf « Path » : en anglais, « Background » reste pour le parcours, « Context » sert seulement au contexte d'un projet. Deux corrections demandées avant de finaliser.

*Refait et pourquoi*
- État « jour » : le treillis était un enchevêtrement aléatoire trop grand qui écrasait la cabane. Il est remplacé par des coquilles en forme d'A, ordonnées, qui convergent vers la silhouette de la cabane (rayons reliés point à point jusqu'à son contour), plus quelques points isolés dans la brume. Les points sont sombres sur le fond clair, la cabane plus marquée. Même treillis dans les vignettes A1 à A3 et dans la section 09.
- « FAITES DÉFILER » quasi invisible sur l'heure bleue alors que j'annonçais 4,6:1. Les exports venaient bien de la dernière version ; ma mesure regardait la bonne zone, mais elle comparait le fond à la couleur *prévue* du texte (méthode WCAG). Or un micro-texte de 9 px en graisse 400 a des traits plus fins qu'un pixel : son pixel le plus sombre n'atteignait qu'une luminance de 95 sur un fond à 135, soit 1,7:1 réel. Corrections : micro-texte posé sur la 3D en Geist Mono 500 et 12 px ; mesure double (prévue et rendue) dans `scripts/da-ambiances.mjs` ; sur l'heure bleue, texte du bas en snow et voile bas de 0,4 (`interface.voileBas`), d'où 5,2:1 prévu et 5,5:1 rendu. Leçon retenue : un chiffre de contraste se vérifie aussi sur les pixels dessinés, surtout pour du texte sombre et fin sur fond clair (il perd plus de la moitié de son contraste au rendu, alors que le texte clair sur fond sombre garde le sien).
- `ambiance.json` 1.0.0 : `choisi` = nuit tombée (valeurs identiques à la candidate, vérifiées par un test), progression jour → heure bleue → nuit tombée. Section 11 : bloc « Le choix », mention « Retenue » et « Étape de l'entrée ».
- Textes appliqués dans `content/fr` et `content/en` (pluriel ICU, « FR / EN », clés `navigation.competences`, `competences.prouveDans`, `contact.copieImpossible`, `boucles.pause` et `boucles.reprendre`, crédit honnête, « Context », espace fine insécable dans 11 246). La section 07 lit désormais ces libellés dans `ui.json` ; la section 13 devient le journal des corrections.
- Page en version 1.0.

*Chiffres finaux (tour 3)*
- Tours de boucle visuelle : 4 sur 5 (0 construction, 1 avant revues, 2 après revues, 3 version 1.0).
- Ambre hors palette : 0,15 % (390 px) et 0,18 % (1440 px) ; pire écran 3,34 % et 2,84 %.
- Focus clavier : 76/76 et 55/55, contraste de l'anneau ≥ 6,65:1 ; axe : 0 violation.
- Micro-texte de l'ambiance retenue (nuit tombée) : 14,1:1 prévu et 13,7:1 rendu en haut ; 8,6:1 prévu et 8,9:1 rendu en bas.
- Page : 769 Ko, 135 Ko compressé. Tests : 54. Durée de la phase : 7 et 8 novembre 2026.

---

## Phase 02 · Avatar (validée)

**Point d'étape (08/11/2026, avant validation du plan)**
- Projet déplacé hors de OneDrive par Kerem, dans `C:\dev\portfolio`. CLAUDE.md et ce journal le disent ; aucun chemin de l'ancien dossier n'y figurait.
- Prompt enregistré mot pour mot : `prompts/02-avatar.md` ; consignes préalables : `prompts/02-consignes-prealables.md`.
- Préalables : Blender 5.2.3 LTS répond (addon MCP 0.5.0) ; 11 photos présentes (6 du visage, 5 du corps).
- Étape B faite par Kerem (12 images dans `references/stylise/`). Contrôle de cohérence mesuré sur les silhouettes (planche locale hors Git : `making-of/phase-02/brut/coherence-vues.png`) : hauteurs et ceinture identiques à 0,5 cm près ; les deux vues « droite » sont des trois-quarts (environ 25 à 30°) ; montre incohérente entre les vues ; bras à environ 12° du corps au lieu de 30 à 45°.
- Convention de Hunyuan3D vérifiée sur l'exemple officiel : la case « left » montre le côté gauche du personnage, nez vers la gauche de l'image.
- Outils de l'étape C : site officiel `hy3d.tencent.ai` (connexion obligatoire), démo Hugging Face `tencent/Hunyuan3D-2mv` en ligne ; Mixamo toujours en ligne, en mode maintenance.
- Skills lus : les 13 demandés avec leurs références, plus add-mouse-driven-orbit et threejs-performance trouvés par mots-clés.
- Arrêt sur la limite d'utilisation avant le retour de l'agent planner.

**Reprise (08/11/2026)**
- Planner relancé ; son plan confronté au mien et fusionné dans `making-of/phase-02/plan.md` (section 4 : ce qui change). Retenu de son côté : retouche des 3 vues intérieures pour écarter les bras plutôt qu'une réparation dans Blender, gris par zones repérées par la couleur et la hauteur, remesh seulement si le maillage n'est pas étanche, os renommés sans préfixe (three.js retire « : »), coucou par deux clips synchrones, montre par transfert de poids, rig de test, pas de commande `optimize`.
- Vérifié : la licence du modèle ouvert Hunyuan 3D (2.0 et 2.1) exclut l'Union européenne → la démo Hugging Face sort des secours. Deux ajouts prévus à des fichiers de la phase 01 (`vitest.config.mjs`, `scripts/lib/serveur.mjs`), signalés à Kerem.
- Skill ajouté après lecture : threejs-textures.
- Plan final en attente de validation, avec 4 questions.

**Validation du plan et outillage (08/11/2026)**
- Plan validé par Kerem (réponses mot pour mot : `prompts/02-reponses-plan.md`) : vues droite non envoyées, miroir de la vue gauche à la place ; Kerem retouche les 3 vues intérieures envoyées (bras à environ 35°, sans montre) ; Hunyuan officiel, sinon Tripo ou Meshy ; fichiers intermédiaires et planches montrant une photo ou une image stylisée hors Git ; remesh seulement si le maillage n'est pas étanche ; deux ajouts aux fichiers de la phase 01 acceptés.
- Outillage fait :
  - `.venv` Python 3.14.2 : rembg 2.0.87, onnxruntime 1.31.1, Pillow 13.0.0, numpy 2.5.4 (versions dans `scripts/avatar/requirements.txt`). Pas besoin du repli en Python 3.12.
  - `@gltf-transform/cli` 4.5.1 en version exacte. `npm audit` signale 4 failles modérées dans ses dépendances (glob et minimatch, via @donmccurdy/caporal). La seule correction proposée redescend à la version 3.5.1 : refusée, l'outil ne sert qu'en local sur nos propres fichiers.
  - `.gitignore` : `.venv/`, `__pycache__/`, `references/stylise-prepare/`, `blender/source/`, `blender/mixamo/`, `blender/export/`.
  - Phase 01 complétée sans rien casser : `vitest.config.mjs` lit aussi `dev/**/*.test.mjs` ; `scripts/lib/serveur.mjs` sert `.mjs` et `.glb`. `npm test` : 54/54 ; `npm run da:captures` : la page DA s'affiche comme avant, aucun fichier suivi de la phase 01 modifié.
- En attente : les 3 vues intérieures retouchées (étape 2 du plan).

**Contrôle des retouches et vues préparées (08/11/2026)**
- Kerem a retouché la face et le dos intérieurs (bras écartés, montre retirée, 1024 px ; le dos est arrivé en `.webp`) et gardé le profil d'origine : la retouche de profil changeait la silhouette.
- `scripts/avatar/preparer-vues.py` : mesure, même cadrage pour toutes les vues, miroirs. Sorties hors Git : `references/stylise-prepare/` (8 vues de 1024 px) et `making-of/phase-02/brut/` (planche, mesures, visage avant et après).
- Refait et pourquoi : le premier masque (écart à la couleur du fond) perdait la chemise blanche, trop proche du fond gris, d'où des angles de bras faux (2° et 62°). Remplacé par un détourage rembg (modèle `u2net_human_seg`, 176 Mo, dans `~/.rembg/models/`, hors du projet). La ceinture du profil se lit maintenant devant le ventre, car le bras pendant la cache au milieu.
- Résultats : bras à 38,9–39,6° de face et de dos ; ceinture à 47,3 ± 0,1 % dans les 4 vues intérieures ; même échelle partout ; visage identique à la planche d'origine. Seul écart : sur le profil, le bout des doigts est 3,8 % plus bas (environ 6,7 cm), jugé mineur.
- Montre effacée du miroir extérieur (manche du manteau prolongée), vérifiée en gros plan.
- En attente : étape C (Kerem), instructions dans la section 6 du plan.

**Étape C faite par Kerem (08/11/2026)** · message mot pour mot : `prompts/02-etape-c-resultats.md`
- Outil : Tencent HY 3D Global (`hy3d.tencent.ai`), modèle 3DGeneration-V3.1, 1,5 million de faces, rendu PBR, export GLB.
- Offre gratuite : 5 générations par jour, toutes utilisées le 08/11/2026 ; file d'attente de 10 à 30 minutes par génération.
- Seules les vues stylisées ont été envoyées, jamais les photos de Kerem.
- Conditions lues par Kerem (Terms of Service du 06/02/2026, Privacy Policy du 27/12/2025) : usage autorisé depuis la France ; pas d'entraînement sur le contenu non public, sauf les retours (like, dislike, share), non utilisés (art. 6.9) ; les modèles générés appartiennent à Kerem (art. 6.3) ; obligation d'indiquer que le contenu est généré par IA en cas de publication (art. 6.6) ; marquage IA possible, visible ou invisible (art. 6.7) ; images envoyées gardées 1 mois, modèles 1 an sauf suppression ; serveurs à Singapour et Tokyo. Kerem supprimera les essais sur le site après le choix.
- Mention à publier (making-of et crédits du site, art. 6.6) : « avatar généré par IA avec Tencent HY 3D, à partir d'images IA, puis retravaillé dans Blender ».
- 5 essais dans `blender/source/` (71 à 80 Mo chacun, hors Git, vérifié) : intérieur v1 et v2, extérieur v1 et v2, manteau v1.
- Métadonnées des GLB : exportés par « Khronos glTF Blender I/O v4.0.43 », une pièce, un matériau, trois textures PNG (couleur, normales, rugosité et métal), extension KHR_materials_specular ; aucun champ de marquage dans le JSON.

**Arrêt V1 · analyse des essais (08/11/2026)** · détail : `making-of/phase-02/essais.md`
- `scripts/avatar/blender/essais.py` (exécuté dans Blender) : import un par un, mise à 1,75 m, mesures (étanchéité après soudure des coutures d'UV, morceaux, coupes horizontales bras-torse, profil du nez, cou et tête), rendus Eevee texturés et en argile (4 angles, visage, mains), suppression. Environ 11 s par essai, rien d'enregistré dans un .blend.
- `scripts/avatar/planches-essais.py` : planches avec les vues stylisées (`brut/essais/`, hors Git) et planches de l'avatar seul (`making-of/phase-02/essais/*.webp`, dans Git).
- Refait et pourquoi : gros plans recadrés (la tête stylisée, cheveux compris, fait environ 0,19 de la hauteur : le menton était coupé) ; zone des mains limitée à ce qui dépasse des hanches (le cadrage prenait les hanches) ; mesure du nez refaite en surface de profil (l'avancée seule ne distinguait pas les nez) ; coupe des bras refaite au seuil de 2 mm.
- Résultats : les 5 essais sont étanches et d'une seule pièce (le remesh devient inutile, comme décidé). Bras intérieurs séparés sous 1,10 m ; manches extérieures soudées au manteau jusqu'à ~1,05 m. Nez de profil : intérieur v1 14,0 cm², intérieur v2 18,7, extérieur v1 22,9, extérieur v2 19,5. Têtes et cous de même taille et à la même hauteur dans les quatre avatars. Mains en moufle partout. Aucun marquage visible dans les textures.
- Recommandations : intérieur v1, manteau v1 ; greffe de la tête de l'intérieur v1 sur le corps extérieur plutôt qu'une sculpture du nez ; retouche des vues extérieures (bras écartés) et 2 nouvelles générations, puisque leurs bras sont soudés au manteau.
- En attente : validation de Kerem (V1) avant l'étape D.

**Étape D en cours · arrêt demandé (09/11/2026)**
- Fait : D1 à D7 sur l'intérieur v1 et le manteau v1. UV de la tête refaites, avec le visage d'un seul tenant (Smart UV le découpait en petites îles, d'où des éclats clairs). Cuissons et texture grise relancées. Lunettes (D10) posées et contrôlées sous 5 angles : 848 triangles, et 332 pour la version simple.
- Scène enregistrée dans `blender/avatar.blend` : 163 Mo avec la collection SRC. À alléger (le script réimporte SRC) ou à garder hors de Git.
- Reste à faire : la montre au poignet gauche (sous la manche), les rendus D8 (studio refait, exposition -0,35), le face-à-face avec les photos, les notes de ressemblance, puis l'arrêt V2.
- Avant tout commit : ajouter `blender/bake/` et `blender/avatar.blend` au `.gitignore`, mettre à jour `plan.md`.

**Étape D sur l'intérieur v1 et le manteau v1, puis arrêt V2 (09 et 12/11/2026)** · consignes mot pour mot : `prompts/02-reponses-v1.md`, `prompts/02-reprise-v2.md`
- Scripts : `scripts/avatar/blender/etape-d.py` (import, décimation, UV, cuissons couleur, position et AO), `scripts/avatar/texture-grise.py` (gris par zones), `scripts/avatar/blender/accessoires.py` (lunettes et montre), `scripts/avatar/blender/rendus.py` (studio, rendus D8, face-à-face), `scripts/avatar/face-a-face.py` (planche avec les photos, hors Git).
- Chiffres : avatar 25 000 triangles (tête 8 833) ; manteau 3 999 ; lunettes 848 et 332 (budgets 1 500 et 500) ; montre 220. Zones à moins de 1 niveau de leur cible, mesurées avant l'AO (peau -0,1, chemise -0,6, pantalon +0,6, chaussures +0,1, ceinture +0,6 ; laine -0,5, doublure +0,2, cintre -0,9). Textures : 1024 px (921 Ko en PNG) et 512 px.
- Refait et pourquoi :
  - décimation : le groupe de sommets marquait la tête à décimer au lieu de la protéger (351 triangles restants) ; deux passes, groupe inversé ;
  - AO bruitée : la source de 1,5 million de faces était visible pendant la cuisson ; cachée ;
  - UV : Smart UV découpait le visage en dizaines de petites îles, et chaque bord laissait un éclat clair ; le visage est déplié d'un seul tenant, dessous du menton compris ;
  - texture grise : liseré blanc sous les sourcils (contraste renforcé aussi du côté clair) : seul le côté sombre est renforcé ; arc blanc au-dessus des sourcils (reflets peints) : reflets plafonnés à +10 ; taches noires sous le menton (classées « pantalon ») : zone de la tête étendue sous le menton ;
  - lunettes : un verre blanc à 10 % voilait les iris, il est teinté du gris des cercles ; reflet ramené à 0,12 ; les fils dessinaient des ombres en craquelures, ils ne projettent plus d'ombre ; une branche traversait l'oreille, elle va droit jusqu'au haut de l'oreille, à plat jusque derrière, puis descend, avec un contrôle de collision ;
  - studio : les rendus de contrôle avaient empilé 6 jeux de lumières ; un seul jeu, exposition -0,35 (la peau sortait à 221 au lieu de 201) ; liseré ambre invisible à 900 W de côté, porté à 2 500 W et placé plus derrière ;
  - manteau : les plis sombres des manches passaient pour de la doublure ; doublure limitée au centre. Restent deux ombres sombres sur une manche, venues de la texture générée : défaut connu, à reprendre à l'export.
- Rendus D8 : `blender/renders/` (corps sous 4 angles, 3 portraits, manteau) et planche `making-of/phase-02/v2-rendus.webp`. Face-à-face avec les 10 photos : `making-of/phase-02/brut/etape-d/face-a-face/planche.png` (hors Git). La photo 11 (assis) attend le rig.
- Notes de ressemblance proposées : cheveux 3,5 ; visage 2,5 ; barbe 1,5 ; lunettes 4,5 ; silhouette 3 ; tenue 4,5. Visage sous 4 : proposition faite à Kerem de refaire l'étape B pour la tête.
- `blender/avatar.blend` : 163 Mo avec la collection SRC, retirée en fin de phase (consigne du 12/11).
- Vues extérieures retouchées : arrivées dans `references/stylise-prepare/` (2048 px), copiées dans `brut/exterieur-retouches/` avant le cadrage. `references/stylise/exterieur-face.png` contient une autre image (une voiture), signalé à Kerem ; rien n'est modifié dans `references/stylise/`. Cadrage refait (`preparer-vues.py exterieur-v3`), montre effacée du profil et de son miroir. Bras à 22-23°, manches contre le manteau jusqu'à environ 1,10 m, puis 3 à 4 cm d'écart à 1,05 m, 6 à 8 cm à 0,98 m, 9 à 11 cm à 0,91 m. Feu vert donné pour v3 et v4.
- En attente : validation de Kerem (V2).

**V2 validé et tête refaite seule (12/11/2026)** · consignes mot pour mot : `prompts/02-reponses-v2.md`
- Validé par Kerem : notes de ressemblance ; corps plus mince que sur les photos (le t-shirt le grossissait) ; tête refaite seule, puis greffée sur les deux corps avec lunettes et cou réajustés (le cou actuel est trop long).
- `references/stylise/exterieur-face.png` remis en état à sa demande : sa face retouchée, recopiée depuis `brut/exterieur-retouches/` (fichier identique, vérifié par empreinte). `exterieur-dos.png` y reste l'original (bras serrés) ; la version retouchée est dans `brut/exterieur-retouches/`.
- Vues de la tête (bustes Gemini, 2048 px, JPEG) : même cadrage dans les trois vues. Sommet des cheveux à 152, 155 et 161 px ; sourcils à 730 et 720 ; yeux à 850 et 844 ; bas des oreilles à 1 140 dans les trois vues ; bas du menton à 1 450 et 1 455 ; col à la nuque à 1 340 et 1 355 (repères relevés à la règle, écarts sous 1 %). Préparées par `preparer-vues.py tete` (une seule échelle pour les trois, 89 % de l'image, buste centré) et miroir droit : `references/stylise-prepare/tete-*.png` ; planche `brut/vues-controle-tete.png`.
- Peau foncée d'un cran dans `texture-grise.py` (`CRAN_PEAU` = 8 niveaux, peau mesurée à 190,1 pour une cible de 190,2). Au rendu, l'effet est faible : front de 209 à 206, joue de 199 à 196, col de la chemise à 223 (AgX resserre les tons clairs). Deux et trois crans testés pour que Kerem choisisse.
- En attente : essais `tete-v1` et `tete-v2` (Kerem), puis analyse, greffe et retour en D5 sur le modèle greffé.

**Deuxième série d'essais : têtes seules et extérieur v3, v4 (13/11/2026)** · consignes mot pour mot : `prompts/02-essais-tete-exterieur.md` · détail : `making-of/phase-02/essais.md`
- `references/stylise/exterieur-dos.png` remplacé, à la demande de Kerem, par sa version retouchée (copie identique, vérifiée par empreinte). L'original (bras serrés) est gardé dans `brut/exterieur-retouches/stylise-exterieur-dos-origine-0711.png`.
- `essais.py` : les analyses ne vident plus la scène de travail (collections AVATAR, MANTEAU, LUNETTES, MONTRE, SRC), qu'elles cachent seulement pendant leurs rendus. Nouveau : `analyser_tete` (buste ramené à la taille de la tête de l'avatar, menton trouvé sur le profil, rendus texturés et en argile, vues aux angles des photos). `planches-essais.py` : une planche par tête, une planche photos / tête actuelle / tete-v1 / tete-v2 (hors Git), choix des essais en argument.
- Refait et pourquoi : le correctif envoyé par le shell cassait sur les guillemets, il est passé par un fichier ; les mesures de la tête actuelle prises sur le maillage décimé étaient fausses (sommets trop espacés pour le profil), elles sont refaites sur le maillage source.
- Résultats (environ 11 s par essai) : 4 essais d'un seul morceau ; tete-v1, tete-v2 et extérieur v3 étanches, extérieur v4 avec 1 arête ouverte. Nez de profil : 10,0 et 10,9 cm², contre 14,0 pour la tête actuelle. Bras de l'extérieur v3 détachés sous 1,10 m (5,7 cm d'écart à 1,00 m), ceux de v4 sous 1,05 m (4,9 cm).
- Recommandations faites à Kerem : tete-v1 et extérieur v3. Réserve : zone nez-bouche plus courte que sur la photo (yeux-bouche / bouche-menton : 1,09 contre 1,44).
- En attente : choix de Kerem, puis greffe de la tête sur les deux corps (cou raccourci, lunettes recalculées, barbe peinte, peau un cran plus foncée), rendus D8 et face-à-face.

**Greffe en cours · arrêt sur la limite d'utilisation (14/11/2026)** · consignes mot pour mot : `prompts/02-greffe.md`
- Choix de Kerem : tete-v1 et extérieur v3. Fait : mesures (col par secteur autour du cou, bord des épaules, profil du visage) ; script `scripts/avatar/blender/greffe.py` ; greffe de tete-v1 sur l'intérieur v1 : objet `GREFFE_interieur`, un seul morceau, 268 631 triangles, tête descendue de 2,66 cm, personnage remis à 1,75 m (× 1,01542), 55 s. Sources coupées pour la cuisson de la couleur : `CUIT_corps_interieur`, `CUIT_tete_interieur`.
- Scène en cours enregistrée dans `blender/source/greffe-en-cours.blend` (hors Git). `blender/avatar.blend` n'a pas changé (état validé à V2).
- Cou : sur la photo 07, on voit 2,5 cm de cou entre le menton et le col (0,20 fois la distance yeux-menton). La distance menton-épaules de l'ancien avatar était déjà plus courte que sur la photo : le cou paraissait long à cause du col ouvert. Règle retenue : dessous du menton à 2,5 cm au-dessus des pointes du col.
- Bouche : lecture refaite au zoom. Yeux-bouche / bouche-menton : 1,48 sur la photo ; 1,21 sur tete-v1 jusqu'au menton, 0,98 jusqu'au pli sous le menton. Le 1,09 annoncé était une lecture trop grossière. Version B prévue : bouche descendue d'environ 6 mm, entre la base du nez et le menton.
- Pas encore vérifié : les rendus de contrôle du cou (`brut/etape-d/greffe/cou-interieur.png`) sont faits mais pas regardés ; 2 arêtes ouvertes et 1 arête non manifold restent à refermer.
- Reste à faire : contrôler et lisser la jointure ; décimation à 25 000 triangles, UV, cuissons, texture grise (positions en flottant, iris, barbe et moustache peints, seuils de zones recalés sur le nouveau cou) ; lunettes et montre ; versions A et B du visage ; rendus D8, face-à-face, notes ; même chaîne pour l'extérieur v3 (vérifier d'abord le col du manteau à la nuque) ; arrêt avant Mixamo.

**Greffe de l'intérieur faite, versions A et B (15/11/2026)**
- Chaîne : `greffe.py` (union exacte des deux maillages fermés, coupe le long du col, jointure lissée sur 1 661 sommets), décimation à 24 999 triangles (tête 9 955), UV du visage d'un seul tenant (24,8 % de la texture), cuisson de la couleur depuis deux sources (corps coupé et nouvelle tête), positions en flottant, AO.
- Texture grise (`texture-grise.py` réécrit) : la tête est tout ce qui dépasse la coupe du cou ; courbe calée sur la luminance mesurée de la peau (149) et des cheveux (38) ; globe de l'œil repeint et iris recentrés (rayon 6,2 mm) ; moustache fine et barbe en dégradé peintes d'après la position des texels (forces 0,64 et 0,43) ; peau un cran plus foncée.
- Refait et pourquoi : couleurs décalées par des sommets isolés après la coupe (greffe relancée) ; iris d'abord coupés à moitié (l'ancien iris, sombre et décentré, restait dessous) ; barbe d'abord en masque gris uniforme (bord franc sur les joues), refaite en dégradé ; moustache et barbe renforcées d'un cran.
- Lunettes recalculées (848 et 332 triangles), montre reposée (220). Version B : lèvres descendues de 4,5 mm (121 sommets), nez et dessous du menton fixes. Rapport yeux-bouche / bouche-menton lu sur les rendus : A 1,24, B 1,43 jusqu'au menton (photo : 1,44 à 1,48) ; A 0,94, B 1,05 jusqu'au pli sous le menton.
- Rendus : `making-of/phase-02/v3-bouche-a-b.webp` (A et B), `v3-rendus.webp` (D8, version A), `blender/renders/avatar-interieur-*.webp` ; face-à-face avec les photos : `brut/etape-d/face-a-face/planche.png` (hors Git).
- Défauts connus, à très courte distance : bord de cheveux en escalier à l'arrière de la tête, une facette sous le menton, 2 arêtes ouvertes dans le maillage.
- Scène en cours : `blender/source/greffe-en-cours.blend` (hors Git). Reste : extérieur v3 (greffe, décimation, UV, cuissons, texture avec la zone du manteau, lunettes simplifiées), notes de ressemblance, arrêt avant Mixamo.

**Greffe de l'extérieur v3 et arrêt avant Mixamo (15/11/2026)**
- Extérieur v3 : même tête, à la même place que sur l'intérieur (les lunettes servent aux deux). Union en un seul morceau, 2 arêtes ouvertes et 6 non conformes ; décimation uniforme à 10 999 triangles (tête 4 129) ; texture 512 px ; lunettes simplifiées (332 triangles) ; pas de montre (cachée par la manche).
- Refait et pourquoi : la première union laissait 335 arêtes non conformes. Deux causes, isolées étape par étape : le manteau se recoupe lui-même (résolu en activant les recoupements sur la coupe du corps : 5 arêtes au lieu de plusieurs centaines) ; la tête allégée à 100 000 triangles n'était plus fermée et sa coupe ouvrait 261 arêtes (résolu en revenant à 120 000, comme pour l'intérieur).
- Texture de l'extérieur (`texture-grise.py avatar-coat`) : laine et pantalon séparés par la luminance (laine 55 à 80, pantalon 20 à 41) et par la position (sous l'ourlet, tout est pantalon ; au-dessus, seulement dans l'ouverture du manteau). Écarts aux cibles : manteau -2,4, pantalon -0,4, chemise -0,4, peau -0,8, chaussures +0,1, ceinture +0,5.
- Rendus : `making-of/phase-02/v3-rendus-exterieur.webp`, `blender/renders/avatar-exterieur-*.webp`.
- Notes de ressemblance proposées : cheveux 4 ; visage 3,5 en version A, 4 en version B ; barbe 3,5 ; lunettes 4,5 ; silhouette 3,5 ; tenue 4,5.
- Défauts connus : à 512 px, les iris de l'extérieur se voient à peine de près (avatar prévu pour être vu de loin) ; un triangle sombre isolé au creux du col de l'extérieur ; sur l'intérieur, bord de cheveux en escalier à l'arrière et une facette sous le menton.
- Fichiers : scène complète dans `blender/source/greffe-en-cours.blend` (hors Git). `blender/avatar.blend` contient encore l'état de V2 (ancienne tête) : il sera réécrit sans la collection SRC à la fin de la phase.
- En attente : choix de Kerem entre A et B, et sa note du visage (4 sur 5 au moins) avant l'export pour Mixamo (D9).

**Corrections du visage, version B · arrêt pour validation (15/11/2026)** · consignes mot pour mot : `prompts/02-corrections-visage.md`
- Demandé : version B (bouche descendue de 4,5 mm) avec texture recuite ; yeux plus ouverts et iris recentrés ; peau foncée de deux crans ; bord de cheveux en escalier, facette sous le menton, triangle sombre du col de l'extérieur ; rendu face, trois quarts, profil avant Mixamo.
- Fait, pour les deux modèles : `chaine_avatar()` dans `greffe.py` refait tout d'un trait (greffe, bouche et yeux déformés sur le maillage et sur la tête source, décimation, UV, cuissons), environ 100 s par modèle. Réglages retenus dans sa documentation. La texture est cuite sur la forme finale : la moustache n'est plus étirée.
- Yeux : cause mesurée. L'ouverture faisait 10,2 mm à gauche et 11,5 à droite pour 32,5 de large, et une bande sombre peinte (ombre et cils) couvrait les 3,5 mm du haut. Corrections : ouverture amenée à 11,7 et 11,9 mm ; œil repeint en entier (blanc, iris de 6,4 mm de rayon à la même hauteur et au même écart de l'axe, trait de cils fin) ; AO allégée entre les paupières ; triangles gardés autour des yeux à la décimation.
- Peau : `CRAN_PEAU` = 16. Texture : peau 181,6, chemise 225,3. Au rendu (AgX), portrait de face : front et joue à 209, col de la chemise à 228, soit 19 niveaux d'écart.
- Texture mieux remplie : marge entre îles fixée en pixels (26 % → 45 % de surface utile) ; visage déplié en « Minimum Stretch » avec priorité aux yeux. Taille d'un texel sur l'intérieur : yeux 0,48 mm, visage 0,74 (avant : 1,69), reste de la tête 1,14 (avant 1,40), corps 3,41 (avant 3,51).
- Bord de cheveux en escalier : ni le maillage ni la cuisson. Le contraste local se calculait dans la texture sur toute la tête et mélangeait des îles voisines ; il est limité à l'île du visage (bornes en 3D, fondu de 8 mm). Facette sous le menton : jointure lissée plus fort (20 passes, puis 3 après la décimation). Cols : un texel sombre du haut du corps prend l'étiquette de ses voisins en 3D.
- Refait et pourquoi : première ouverture des yeux trop forte (13,5 mm, regard écarquillé) ; iris rognés en biais par des paupières trop anguleuses (protection des yeux à la décimation, d'abord trop gourmande : 2 600 triangles, réglée par une réduction préalable) ; lissage du globe essayé puis retiré (il déformait les iris) ; filtre anti-griffures de l'AO limité à la tête. 8 passes de la chaîne pour l'intérieur, 3 pour l'extérieur.
- Chiffres : intérieur 24 999 triangles (tête 10 386), extérieur 10 999 (tête 4 581) ; 2 arêtes ouvertes par maillage (inchangé) ; lunettes 848 et 332 triangles, montre 220.
- Contrôle final en gros plan (`brut/etape-d/corrections/planche-defauts-final.png`) : nuque sans marche, dessous du menton lisse, plus de triangle sombre dans le col de l'extérieur.
- Défauts connus : un petit pli sombre de 5 mm sous la pointe gauche du col de l'intérieur (vrai pli du maillage généré) ; sur l'extérieur à 512 px, quelques éclats clairs d'un texel (cheveux, coin de la bouche), visibles de très près seulement.
- Rendus : `making-of/phase-02/v4-rendus.webp`, `v4-rendus-exterieur.webp`, `v4-rendus-en-pied.webp`, `blender/renders/`. Scène enregistrée : `blender/source/greffe-en-cours.blend` (hors Git, 509 Mo).
- Pas refait sur cette version : le face-à-face avec les photos. Revue du code prévue en fin de phase (étape 12). Rien n'est commité.
- En attente : validation du visage par Kerem (4 sur 5 au moins), puis D9 : export des deux FBX pour Mixamo, sans lunettes ni montre, et réglages Mixamo.

**Corrections de forme et de texture, d'après les photos · arrêt pour validation (15/11/2026)** · consignes mot pour mot : `prompts/02-corrections-forme.md`
- Version B validée. Demandé : visage plus long et moins large en bas, bouche plus large aux lèvres plus pleines, nez qui avance, dégradé plus bas et côtés foncés, arrière plus rond, mains plus petites ; moustache et barbe légères, lèvres un peu plus foncées, cheveux et chaussures plus foncés, mêmes lunettes rectangulaires sur l'extérieur.
- Forme (`scripts/avatar/blender/formes.py`, champs de déplacement doux, appliqués au maillage et à la source de la couleur) : menton descendu de 10,4 mm (5 % de la hauteur du visage), étirement nul sous les yeux et au col ; côtés resserrés de 2 % aux joues et 4,5 % à la mâchoire (3,5 mm au plus) ; bouche élargie (demi-largeur mesurée de 28,5 à 30,7 mm), lèvre du bas avancée de 1,6 mm, celle du haut de 0,9 mm, petit creux au-dessus, coins 1 mm plus bas ; nez avancé de 2,5 mm, bout arrondi (bout du nez de -147,3 à -150,4 mm) ; arrière de la tête reculé de 4 mm ; mains réduites de 10 % depuis le poignet.
- Texture (`texture-grise.py`) : moustache plus fine et plus claire, grain de poils, pointes qui descendent aux coins ; barbe en ombre légère avec grain ; lèvres 12 à 16 niveaux sous la peau ; cheveux en gris froid #2B2C2F et rugosité 0,85 ; côtés et nuque en cheveux courts foncés jusqu'à 1 cm sous l'oreille, peau seulement autour de l'oreille ; boucle de ceinture en métal #A9ABAE (elle prenait la teinte de la peau).
- Chaussures : elles étaient déjà à #1E1F21 dans la texture. Le marron venait du liseré ambre de mon studio de contrôle, qui éclaire le dessus des surfaces sombres : rendu mesuré (74, 69, 60) avec liseré, (52, 53, 55) sans. Les rendus de validation se font désormais sans liseré.
- Rapport hauteur / largeur du visage, vue de face (racine des cheveux → bas du menton ; le plus large sous les oreilles) : photo 1,48 ; avatar avant 1,37 (estimé : menton actuel remonté de la descente mesurée) ; avatar maintenant 1,45. Planche : `brut/etape-d/face-a-face-v5/planche-rapport.png` (hors Git, elle montre les photos).
- Refait et pourquoi : tache sombre sous le nez (le renfort de contraste changeait l'ombre de la texture générée en tache : il ne s'applique plus sous le nez ; peau relevée et AO allégée sous le nez, centre de la moustache moins dense) ; barbe d'abord trop marquée (même cause) ; côtés d'abord en aplat, comme un casque (grain et fondu plus long) ; éclats clairs dans les cheveux de l'extérieur (texel clair isolé remplacé par la médiane de ses 24 voisins en 3D).
- Code : la chaîne complète sort de `greffe.py` (568 lignes) vers `chaine.py` ; les corrections de forme sont dans `formes.py` ; `rapport-visage.py` fait la planche avec les rapports. Zones gardées à la décimation : yeux et bouche.
- Chiffres : intérieur 24 999 triangles (tête 10 519), extérieur 10 999 (tête 4 621) ; lunettes 848 et 476 triangles (500 au plus), montre 220 ; chaîne 102 s (intérieur) et 116 s (extérieur), textures 7 s. 2 arêtes ouvertes par maillage, comme avant.
- Rendus : `making-of/phase-02/v5-rendus.webp`, `v5-rendus-exterieur.webp`, `v5-rendus-en-pied.webp`, `blender/renders/`. Scène : `blender/source/greffe-en-cours.blend` (hors Git, 509 Mo). Rien n'est commité.
- En attente : validation de Kerem, puis D9 (deux FBX pour Mixamo, sans lunettes ni montre, et réglages).

**Visage validé (4 sur 5), dernières retouches et export pour Mixamo, D9 (26/11/2026)** · consignes mot pour mot : `prompts/02-export-mixamo.md`
- Éclats blancs dans les cheveux de l'extérieur : la cause n'était pas la couleur des cheveux. Rendu en gris uni, ils disparaissaient. Des triangles minuscules (4 texels) prenaient leurs texels dans une île voisine de la texture : le texel au centre de l'un d'eux avait la position d'un point du cou, à 22 cm. `corriger_uv_orphelines` (chaine.py) les repère grâce à la cuisson des positions (plus de 1 cm d'écart) et pose leurs UV sur un voisin juste : 208 triangles sur l'extérieur, 83 sur l'intérieur.
- Facettes du visage de l'extérieur : `lisser_normales_visage` (chaine.py) applique le Weighted Normal puis lisse les normales des joues et de la mâchoire (3 passes, 221 sommets) ; les sommets ne bougent pas. Le nez, les yeux et la bouche restent hors du lissage : un premier essai lissait aussi la bouche, qui perdait son pli.
- Moustache de l'intérieur un cran plus visible : force 0,45 → 0,58, grain plus couvrant ; toujours fine.
- D9 (`scripts/avatar/blender/export.py`) : FBX 7.4 binaire, maillage seul (sans lunettes ni montre), transformations appliquées, échelle 1,0, axes par défaut (le personnage regarde -Y dans Blender, donc la caméra dans Mixamo), textures intégrées. `blender/export/mixamo-interieur.fbx` (1,94 Mo, 24 999 triangles) et `mixamo-exterieur.fbx` (0,74 Mo, 10 999 triangles), hors Git.
- Contrôle de fin de D9 : réimport de chaque fichier ; mêmes sommets au même endroit que la source (écart 0), 1,75 m, pieds à 0, UV, normales personnalisées et deux textures présentes ; puis supprimés de la scène.
- Rendus : `making-of/phase-02/v6-rendus-export.webp`, `blender/renders/` ; avant/après des cheveux dans `brut/etape-d/export-mixamo/`. Scène : `blender/source/greffe-en-cours.blend`. Rien n'est commité.
- Étape E (Kerem) : rig et animations sur Mixamo, fichiers dans `blender/mixamo/`.

**Refus de Mixamo et nouvel export en maillage seul (26/11/2026)** · consignes mot pour mot : `prompts/02-export-mixamo-maillage-seul.md`
- Mixamo a refusé `mixamo-interieur.fbx` : « Sorry, unable to map your existing skeleton ». Contrôle du fichier refusé : aucun nœud de squelette (LimbNode, Skeleton, Deformer, Cluster, BindPose, Null : 0), un seul objet maillage au réimport. La cause du message n'est donc pas un squelette dans le fichier ; elle reste inconnue.
- Nouvel export quand même (`exporter_maillage_seul`, export.py) : une copie réduite au maillage (modificateurs appliqués, normales comprises ; plus de groupe de sommets, de poids, de clé de forme ni de propriété perso), un objet par fichier (`avatar_interieur`, `avatar_exterieur`), origine aux pieds, regard vers -Y, textures intégrées.
- Secours : `mixamo-interieur-obj.zip` (1,71 Mo) et `mixamo-exterieur-obj.zip` (0,63 Mo), OBJ + MTL + les deux textures. Un OBJ ne peut pas porter de squelette ; Mixamo accepte les .zip.
- Vérification dans une scène vide, pour les deux FBX et les deux OBJ : un seul objet, de type maillage ; 0 groupe de sommets, pas de clé de forme, aucun modificateur ni parent ; 1,75 m, pieds à 0, origine (0, 0, 0) ; sommets identiques à ceux de la source (écart 0).
- Mixamo refuse aussi ces deux fichiers, avec le même message. Test demandé par Kerem (`prompts/02-export-mixamo-nu.md`), d'après les forums Adobe : versions nues, sans matériau ni texture (`exporter_nu`, export.py). `mixamo-interieur-nu.obj` (2,35 Mo, sans .mtl ni ligne mtllib), `mixamo-interieur-nu.fbx` (0,90 Mo ; Path Mode Auto, textures non intégrées, Apply Scalings FBX All, avant -Z, haut Y, sans os de bout), et les mêmes pour l'extérieur (1,02 et 0,42 Mo). Dans les FBX : aucun matériau, texture ou nœud de squelette. Vérifiés dans une scène vide : un maillage seul, triangulé, UV et normales gardées, 0 matériau, 0 groupe de sommets, 1,75 m, sommets identiques à la source. Les textures se réappliqueront à l'étape F (UV inchangées).

**Mains ouvertes en moufle, avant le nouvel auto-rig (26/11/2026)** · consignes mot pour mot : `prompts/02-export-mixamo-nu.md` puis `prompts/02-mains.md`
- Mixamo a accepté `mixamo-interieur-nu.obj` (sans matériau ni texture) et l'auto-rig a fonctionné en « No Fingers ». Les textures se réappliquent à l'étape F (UV inchangées).
- Problème vu par Kerem : les mains générées sont des poings fermés (coucou et clavier, vus de près).
- `scripts/avatar/blender/mains.py`, appelé par la chaîne : chaque main est coupée 2 cm après le début de la peau (le poignet, déjà réduit de 10 %, ne bouge pas), puis remplacée par une moufle construite à partir de la boucle exacte de la coupe : pas de jointure. Paume presque plate, doigts d'un seul bloc légèrement courbés vers la paume, bout arrondi, paume tournée vers la cuisse ; pouce séparé, écarté de 35° vers l'avant, base charnue, réuni à la moufle par une union exacte. La même moufle est posée sur la source de la couleur, avec l'UV d'un point de peau du dos de la main : la cuisson donne la peau sur toute la main.
- Taille : d'après le poing qu'elle remplace (11,5 cm de large) : paume 9,2 cm, doigts 8,5 cm, longueur 19,6 cm depuis la coupe, épaisseur 3,5 cm à la paume et 2,8 cm aux doigts. Premier essai trop large (0,95 fois le poing, une pagaie) et pouce trop fin, sans base : repris.
- Refait et pourquoi : la source de la couleur a des sommets dédoublés aux coutures d'UV, qui bloquaient le repérage de la main (soudés dans la zone de la main) ; la moufle de la source n'avait pas d'UV quand le maillage greffé en avait (UV par défaut ajoutées).
- Chiffres : intérieur 25 685 triangles (tête 10 509), extérieur 11 129 (tête 4 612) ; un seul morceau, 2 arêtes ouvertes comme avant ; moufles de 6 500 à 6 850 sommets avant décimation ; chaîne 103 s et 105 s.
- Contrôle : `making-of/phase-02/v7-mains.webp` (les deux mains des deux avatars : face, profil, paume), `v7-rendus.webp`. Défaut connu : un petit pli sombre de 1 à 2 mm sur le bord de la main gauche de l'intérieur, vu de très près.
- Exports refaits : `blender/export/mixamo-interieur-nu.obj` (2,42 Mo), `mixamo-exterieur-nu.obj` (1,04 Mo), et les versions .fbx nues, .fbx texturées et .zip. Vérifiés dans une scène vide : un seul maillage, 0 matériau (versions nues), 0 groupe de sommets, 1,75 m, sommets identiques à la source.
- Le rig et la respiration téléchargés avec l'ancien maillage sont à refaire par Kerem. Rien n'est commité.

**Vraies mains du pack Human Base Meshes, avant le nouvel auto-rig (26/11/2026)** · consignes mot pour mot : `prompts/02-mains-reelles.md`
- Demande de Kerem : les moufles faites de primitives sont refusées (des palettes plates et longues, sans paume ni articulations, pouce en cheville). À la place, une vraie main modélisée, aux mesures de ses mains.
- Source : pack « Human Base Meshes » v1.4.1 de Blender Studio, pris sur le serveur officiel `download.blender.org/demo/asset-bundles/human-base-meshes/` (50,6 Mo). La page des fichiers de démo de blender.org était derrière une vérification anti-robot : je ne l'ai pas passée, le serveur de téléchargement liste les mêmes fichiers. Licence vérifiée dans le fichier : chaque asset porte « CC0 » dans ses métadonnées (main stylisée de Julien Kaspar, main réaliste de Dan Ulrich), ce que confirme la page des fichiers de démo. Pack hors Git (`blender/source/human-base-meshes/`) ; provenance, licence et empreintes dans `blender/sources.json`.
- Choix : la main stylisée. Formes pleines et simples, paume et articulations dessinées, doigts séparés : elle va avec l'argile. La réaliste, tirée d'un scan, a des doigts longs et fins. Comparaison en argile : `brut/mains/comparaison-zoom.png`.
- Préparation (`scripts/avatar/blender/mains.py`) : pli du poignet repéré là où la section commence à s'élargir ; mise à l'échelle des mains de Kerem, 18,5 cm du pli au bout du majeur (× 0,904) et 8,5 cm de paume aux articulations, sans le pouce (× 0,929, épaisseur comprise) ; doigts un peu écartés (de -5° pour l'auriculaire à +4° pour l'index) ; haut du poignet élargi de 15 % dans la manche.
- Greffe après la décimation, qui aurait cassé les boucles des doigts (utiles au rig) : la peau de la main générée est retirée jusqu'au bord du revers (repérée par la couleur de la source), la main sort de l'intérieur de la manche (pli du poignet à 1,8 cm du bord, bord de la main caché 6 mm dedans), et une bande de triangles relie les deux bords : l'intérieur du revers, couleur du tissu, arêtes nettes. Pourquoi ce montage : les mains générées étaient trapues, avec un poignet de 8,8 cm aussi large que le revers ; à la vraie taille, le poignet fait 5,2 cm au pli et ne remplit plus la manche.
- Source de la couleur : la même main et la même bande y sont posées, avec l'UV d'un point de peau pour la main et d'un point du revers pour la bande. La cuisson donne la même peau grise que le reste.
- Budget : 1 672 triangles par main à l'intérieur, 799 à l'extérieur (main décimée). Cibles de décimation baissées à 24 500 et 10 500 pour rester dans le plan : 25 467 triangles à l'intérieur (22 000 à 28 000) et 11 167 à l'extérieur (8 000 à 12 000). Un seul morceau, 2 arêtes ouvertes comme avant ; les 6 arêtes à plus de deux faces de l'extérieur étaient déjà dans l'export précédent.
- Montre recalculée sur le poignet plus fin (5,9 cm au lieu de 9,8 ; 220 triangles), lunettes refaites (848 et 476).
- Refait et pourquoi : (1) pointe de 5 mm au bout du majeur : il penche vers l'index et son bord prenait l'écart de l'index ; chaque doigt est maintenant repéré comme un morceau séparé sous la palmure. (2) Bande cousue au mauvais endroit, jusque sous l'aisselle (75 arêtes ouvertes) : `bm.from_mesh` réutilise la place des sommets supprimés juste avant ; la main est maintenant ajoutée sommet par sommet. (3) Sur la source haute définition, le parcours d'un bord très irrégulier tournait sans fin : Blender s'est bloqué, je l'ai arrêté et rouvert sur la scène enregistrée (rien de perdu). Garde-fou ajouté, et sur la source la main et la bande sont posées sans recoudre son bord, inutile pour la cuisson.
- Chiffres : chaîne 91 s (intérieur) et 93 s (extérieur), textures 7 s ; greffe des mains 9 s.
- Contrôle : `making-of/phase-02/v8-mains.webp` (les deux mains des deux avatars : face, profil, paume). Planche à côté de la photo du corps de face et de l'avatar en pied : `brut/etape-d/mains-v8/planche-photo.png` (hors Git, elle montre la photo). Script : `scripts/avatar/planche-mains.py`.
- Exports refaits : `blender/export/mixamo-interieur-nu.obj` (2,4 Mo) et `mixamo-exterieur-nu.obj` (1,04 Mo), plus les versions .fbx nues, .fbx texturées et .zip. Vérifiés dans une scène vide : un seul maillage, 0 matériau, 0 groupe de sommets, 1,75 m, sommets identiques à la source.
- Mixamo : auto-rig en « Standard Skeleton (65) », avec doigts (noté dans le plan, section 7). Rien n'est commité.

**Étape F : rigs, animations, contrôles, export, visionneuse (27/11/2026, nuit)** · consignes mot pour mot : `prompts/02-etape-f.md` · Kerem dormait : chaque décision ci-dessous est l'option la plus prudente, à valider à la livraison
- Demande : importer les rigs et les 12 fichiers de Mixamo (Standard Skeleton 65, avec doigts), nommer les actions, réappliquer les textures, attacher lunettes et montre, contrôles F2 et F3, waveSeated, os du suivi, export GLB, gltf-transform, poster, visionneuse et captures, puis livraison sans commit.
- Source : `blender/avatar.blend` refait dans une session propre (3,3 Mo, dans Git) : avatars, lunettes, montre et manteau repris de la scène de travail, rigs de Mixamo. Décision : l'ancien `avatar.blend` du 12/11 (163 Mo, avec SRC) n'est pas effacé, il est rangé dans `blender/source/avatar-2026-11-12.blend` (hors Git).
- Rig : Mixamo a renvoyé notre maillage sans le changer (A-pose, 12 730 sommets dans le même ordre). Décision : garder nos maillages (UV, normales lissées, matières grises : rien à réappliquer) et y copier les poids sommet par sommet (écart 0,001 mm). Armature à l'échelle 0,01 avec des données en mètres : remise à 1, courbes inchangées. Os renommés sans « mixamorig: ».
- Refait et pourquoi : les fichiers d'animation de Mixamo ont une armature au repos en T-pose, la nôtre est en A-pose (55° d'écart sur chaque bras). Recopiées telles quelles, les rotations faisaient entrer coudes et avant-bras dans le torse, mains croisées. Chaque clip est maintenant transféré os par os dans le repère du monde (contraintes Copy Transforms) puis cuit image par image. Échelle des os : 1 à 0,000003 près.
- Walk : rendu par Mixamo avec son avance (1,55 m par cycle). Décision : avance retirée des hanches, la marche est sur place et boucle exactement ; vitesse 1,22 m/s notée pour la phase 05.
- Extérieur : l'auto-rig n'a trouvé que le pouce et l'index (34 os) sur la main de 799 triangles. Décision : gardé, l'avatar en manteau ne fait que marcher et respirer, vu de loin. Ses mains entraient de 4 à 6 cm dans le manteau : bras écartés de 7° à l'épaule (équivalent du réglage Arm-Space de Mixamo), plus aucune traversée.
- Accessoires : lunettes enfants de l'os Head (rattachées en pose de repos) ; montre pondérée depuis la peau du poignet, os LeftHand seul (le pouce tordait le bracelet).
- F2 (`brut/etape-f/f2-mesures.json`) : face vers -Y ; pieds au sol à moins de 1 cm ; aucun glissement au repos (0,15 cm au plus) ; aucune main dans le corps (0,2 cm au plus, test par lancers de rayons ; le premier test, par la normale la plus proche, donnait de faux positifs près des épaules) ; walk boucle (0° et 0 mm) ; échelles à 1. standToSit : les pieds se replacent de 9 cm, c'est un pas, pas un glissement.
- F3 : conflit entre le brief et les animations. Pieds au sol, le dessous des cuisses est à 0,315 m et les doigts de typing descendent à 0,73 m (paumes à 0,67 m). Aucun décalage de racine ne tient l'assise à 0,48 m, le bureau à 0,75 m, les pieds au sol et les mains au clavier ensemble (assise à 0,48 m : pieds à 16,5 cm du sol, doigts 14 cm au-dessus du clavier). Décision : l'animation n'est pas retouchée ; mobilier ajusté et proposé : assise 0,315 m, plateau 0,655 m, dessus du clavier 0,705 m, bord du bureau à 0,45 m devant le centre de l'assise, clavier centré à 0,117 m du bord (à 0,30 m, genoux et mains de sitIdle passaient sous le plateau). Collection TEST_ASSISE de `avatar.blend`. Rendus : `brut/etape-f/assise/`.
- Décalages (`blender/avatar-offsets.json`) : clips assis à (0 ; 0,054 ; -0,315) de ANCHOR_SEAT ; standToSit à (0 ; -0,370 ; -0,315) car il recule de 0,42 m en s'asseyant ; jonctions des hanches à 3 mm au plus.
- F4 : waveSeated (bras droit et doigts de wave, 0,7 s), essayé par-dessus sitIdle : naturel (`brut/etape-f/waveSeated/`).
- F5 : os Neck, Head, Spine2 (mêmes noms dans three.js). sitToType et typeToSit ajoutés au plan et à `avatar-offsets.json` : `avatar.glb` a 9 clips.
- F6–F7 : export glTF par pistes NLA (une piste par clip : avec « ACTIONS », chaque fichier aurait pris les actions des deux avatars). `scripts/avatar-optimiser.mjs` : weld, resample, prune, dedup, resize, WebP (couleur 80, rugosité sans perte), meshopt en dernier. avatar.glb 1,27 Mo (budget 3), avatar-coat.glb 375 Ko (1,5), coat.glb 66 Ko (0,3) ; validate : 0 erreur ; tableau : `making-of/phase-02/budgets.md`.
- F8 : `public/images/avatar-poster.webp`, 1 600 × 1 000, 17,6 Ko, ambre 0,10 %. Refait : premier cadrage coupait la tête ; liseré invisible à 1 800 W dans le studio, replacé derrière l'avatar par rapport à la caméra.
- G : `dev/avatar-viewer.html` (three.js 0.187.0 par importmap), `dev/lib/suivi-tete.mjs` et 10 tests ; `scripts/avatar-captures.mjs`. 60 images/s à 1 440 × 900 sur la RTX 5060 Ti (plafond de l'écran), 7 appels de dessin. Refait : liseré ambre de la visionneuse trop fort vu de dos (le dos virait à l'orange) ; suivi qui se serait cumulé en pause (pose refaite à l'instant courant).
- Outils : `sharp` 0.35.5 déclaré en dépendance de développement (déjà installé par gltf-transform) ; scripts npm `avatar:optimiser` et `avatar:captures`.
- Revues (python-reviewer, typescript-reviewer) : corrigés les chargements de modèle concurrents, le suivi qui se cumulait sur un clip sans piste pour le cou, le bouton Pause (libellé fixe et aria-pressed), le focus clavier, la validation des paramètres d'adresse, la fermeture du navigateur de captures, la lecture des erreurs du validateur (colonne de gravité), le serveur local face à un fichier verrouillé, une boucle possible sans fin au rangement des modificateurs, la montre sans poids, la double ouverture des bras, la restauration des pistes et du manteau après export, le contrôle du bord de la main greffée. Laissé, faible risque : détail dans `making-of/phase-02/livraison.md`, section 8.
- Captures : 40 images (8 angles par avatar, 4 pour le manteau, à 1 440 × 900 et 390 × 844), planches `v9-angles-*.webp`, suivi de la souris `v9-suivi-souris.webp`, 11 vidéos de 10 s réencodées en VP9 (2 Mo au total au lieu de 20). Console propre. 60 images/s sur la RTX 5060 Ti. Un Chromium affiché ne se lance pas depuis cet environnement ; sans fenêtre, il utilise quand même la carte graphique (nom du moteur relevé). `npm test` : 64 tests passent.
- Livraison : `making-of/phase-02/livraison.md`. En attente de la validation de Kerem, puis statut dans CLAUDE.md, commit « phase 02 : avatar », push. Rien n'est commité.
- Décision : les 40 captures sont rangées dans `making-of/phase-02/angles/` et non `captures/`, que la règle `captures/` du `.gitignore` (phase 00) aurait laissé hors Git.

**Validation de la phase 02 (27/11/2026)** · consignes mot pour mot : `prompts/02-reponses-validation.md`
- Kerem valide la livraison V3 (`making-of/phase-02/livraison.md`).
- Mobilier assis : la proposition est retenue, « les proportions sont naturelles à l'œil ». Assise 0,315 m, plateau 0,655 m, dessus du clavier 0,705 m, bord du bureau à 0,45 m devant le centre de l'assise, clavier centré à 0,117 m du bord. Valeurs reportées pour les phases 03 et 07, à la place de 0,48 / 0,75 / 0,76 : `CLAUDE.md` (nouvelle section « Décisions validées en phase 02 » : le fichier ne citait pas encore ces hauteurs), plan de la phase (F3) et `blender/avatar-offsets.json` (`assise.mobilier_valide` ; le mobilier du brief reste noté comme écarté). Le script de contrôle garde le mobilier du brief pour refaire la comparaison.
- Validées aussi : walk sur place (racine à 1,22 m/s en phase 05), pouce et index seuls et bras écartés de 7° sur l'extérieur, décalage à part de standToSit, montre sur l'os LeftHand, fichiers (nouvel `avatar.blend` dans Git, l'ancien hors Git), vidéos en VP9.
- Texte alternatif du poster ajouté à `content/fr/ui.json` et `content/en/ui.json` (`secours.posterAvatar`) : « Kerem Uysal en figurine d'argile grise, assis, de trois quarts, avec ses lunettes » ; « Kerem Uysal as a grey clay figurine, seated, in three-quarter view, wearing his glasses ».
- Bilan de la phase (08/11 → 27/11/2026) : trois livraisons (V1, V2, V3), visage refait jusqu'à 4 sur 5, trois essais de mains (poing généré, moufle, main CC0), Mixamo n'a accepté que le quatrième export (l'OBJ nu). Poids : avatar.glb 1,27 Mo (budget 3), avatar-coat.glb 375 Ko (1,5 Mo), coat.glb 66 Ko (300 Ko), poster 17,6 Ko. 60 images/s dans la visionneuse à 1 440 × 900, 7 appels de dessin. 64 tests.
- Contrôle avant le commit, sur les 165 fichiers à ajouter : aucun ne dépasse 50 Mo (le plus gros : `blender/avatar.blend`, 3,3 Mo). Aucun n'est identique à l'un des 51 fichiers de `references/photos/`, `references/stylise/` et `references/stylise-prepare/` (empreintes SHA-256). Ressemblance d'image (dHash sur l'image entière, ses quarts et ses tiers, pour repérer une photo collée dans une planche) : une seule paire proche, `blender/renders/avatar-exterieur-profil.webp` et une vue stylisée de profil (38 bits sur 256) ; c'est bien un rendu Blender, deux silhouettes de profil sur fond uni. Les 89 images ont été regardées une par une sur planches-contact : uniquement des rendus de l'avatar, des textures grises et des captures de la visionneuse. `avatar.blend` ne contient que les 5 textures d'argile de `blender/textures/`, liées en relatif, aucune image empaquetée, aucune bibliothèque. Dossiers `brut/`, `blender/mixamo/`, `blender/export/`, `blender/source/` et `references/` hors Git.
- Refait avant le commit : ce contrôle a montré que les 8 captures du manteau seul étaient presque vides. Son origine est au bout du crochet (pour `ANCHOR_COAT`), il pendait donc sous le cadre prévu pour un avatar debout. La visionneuse vise maintenant le centre de la boîte d'un modèle statique, à une distance qui le fait tenir en hauteur et en largeur, en gardant l'angle de la caméra. Captures refaites (`npm run avatar:captures -- --sans-videos`) : manteau entier à 1 440 × 900 et 390 × 844, captures des avatars inchangées, console propre, 60 images/s.

## Phase 03 · Scènes 3D Blender (validée le 18/12/2026)

**Préparation et plan (27/11/2026)** · consignes mot pour mot : `prompts/03-consignes-prealables.md`, prompt : `prompts/03-scene.md`
- `references/stylise-originaux/` ajouté au `.gitignore` ; dans `references/`, seul `projets/.gitkeep` est suivi par Git (historique compris).
- Blender 5.2.3 joint par le serveur MCP, Cycles et OptiX disponibles ; manquent A.N.T. Landscape et l’outil `ktx` (KTX-Software).
- Skills lus (15 demandés, 6 trouvés par mots-clés). Plan au sol, façade et coupes de l’A-frame : `making-of/phase-03/plan-cabane-v1.webp` (6 × 6 m, faîtage 7 m, bureau en long près de la vitre, chaise au repos face à la vitre).
- Plan fusionné avec l’agent planner : `making-of/phase-03/plan.md`. Écarts relevés : montagnes du prompt invisibles dans le brouillard validé (anneaux proposés vers 60, 85 et 120 m), poids des atlas UASTC, cadrage mobile, marches du perron.
- Où j’en suis : plan envoyé à Kerem, en attente de ses réponses (section 12 du plan). Rien n’est modélisé ni commité.

**Exécution A à E (10/12/2026)** · réponses au plan mot pour mot : `prompts/03-reponses-plan.md`
- A : 9 textures et 6 modèles CC0 de Poly Haven téléchargés (78,8 Mo, hors Git, MD5 de l’API contrôlé, SHA-256 dans `blender/sources.json`, crédits dans `making-of/credits.md`) par `scripts/scene-telecharger-cc0.mjs`. Cotes uniques : `blender/scene-cotes.json`. `ktx` pas encore installé (Kerem s’en charge) : rien des étapes A à E n’en dépend.
- B : `dev/lib/repere.mjs`, `ambiance.mjs`, `chemin.mjs`, tests écrits d’abord (en échec), puis le code : 83 tests passent.
- C et D : `blender/scene.blend` (scènes EXTERIEUR et INTERIEUR) construit par `scripts/scene/*.py` (preparer, cabane, terrain, decor, interieur, ancres, avatar_test). 30 ancres, 14 caméras (dont 7 mobiles). Assise mesurée sur sitIdle, typing et standToSit : pieds au plancher, aucune traversée du plateau, des accoudoirs ni du dossier, doigts à 1,7 cm au-dessus des touches.
- Refait en route : jointure des pans du toit (matrices pas encore recalculées : la fusion passe par matrix_basis), normalisation du bruit (NaN sur un point isolé), bruit trop fort (60 % de roche → 10 %), chaise élargie à 58 cm et dossier reculé (les bras entraient de 8 cm dans les accoudoirs, le dos de 4 cm dans le dossier), sommet trop proche (il cachait le ciel), cadrages de l’accueil, d’à propos, des compétences et de l’arrivée (3 tours de rendus).
- E : 21 rendus (14 caméras en argile, 2 vues de dessus, 5 silhouettes de nuit), 3 tours de correction ; synthèse : `making-of/phase-03/blockout.md`.
- Où j’en suis : arrêt 1, en attente de la validation de Kerem (volumes, cadrages, chemin, anneaux, décisions du § 6), de sa réponse sur `docs/missions.png` et de l’installation de `ktx`. Rien n’est commité.

**Corrections de l’arrêt 1 (10/12/2026, en cours)** · réponse mot pour mot : `prompts/03-reponses-arret1.md` (70 mm et chaise 58 × 52 validés ; `docs/missions.png` confirmé, en ambre monochrome)
- Fait : la « forme sombre » à droite de la façade n’était pas un rocher (le plus proche est à 8,3 m) mais la fin de la neige du toit (40 cm du sol) et le bas du pan droit à l’ombre : congère ajoutée au pied des pans dans `terrain.py`. Rochers regroupés en 5 amas au pied des pentes + 5 isolés (`decor.py`, `placer_amas`) ; les 5 amas sont tous tombés sous la falaise (x = 18 à 21) : à vérifier sur rendu, peut-être forcer un amas au pied du sommet. CAM_COMPETENCES recadrée (1,7 ; 1,3 ; 1,85), CAM_ARRIVEE_MOBILE recadrée. Deux options de contact décrites dans `scene-cotes.json` → propositionsContact (A : debout, coucou, près de la porte, plan large depuis le fond ; B : sur le seuil, porte ouverte, vu du perron). `scene.blend` reconstruit et enregistré sans fenêtre (`scripts/scene/reconstruire.py`), mesures d’assise inchangées.
- Reste à faire : script de rendu des corrections (options de contact A et B en bureau et mobile avec le clip wave, compétences, arrivée mobile, genèse et vue de dessus pour les rochers et la congère), planche unique, envoi à Kerem, attente de sa réponse avant l’étape F. Le serveur MCP de Blender ne répond plus (Blender fermé) : tout passe par blender.exe --background.
- Pour l’arrêt 2 (Kerem) : visage bien lisible sur nuit-accueil, avec une vraie lumière d’écran et de lampe ; vitre plus ambre ; feu moins fort. `ktx` : Kerem l’installe et prévient.

**Corrections de l’arrêt 1, suite (10/12/2026)** · consigne mot pour mot : message de Kerem du 10/12 (« continue »), rendus sur une seule planche
- `ktx` v4.4.2 installé par Kerem, vu dans le PATH ; version et empreinte de ktx.exe notées dans `blender/sources.json`.
- Rochers : 5 amas mieux répartis (au plus 2 par quart, au plus 3 du même côté, un amas garanti au pied du sommet) : pied du sommet (-10,5 ; 19,5), loin à gauche (-51 ; 3), sous la falaise devant à droite et derrière à droite ; 5 isolés. Aucun rocher à moins de 12 m du centre de la cabane.
- Rendus des corrections (`scripts/scene/rendus_corrections.py`, sans fenêtre) : contact A (debout près de la porte, plan large depuis le fond) et B (sur le seuil, porte ouverte, vu du perron), en bureau et mobile, clip wave à l’image 10 (main droite au plus haut) ; compétences recadrée (40 % libres à droite) ; arrivée mobile (cabane entière) ; genèse, plan large, pied du pan (congère) et vue de dessus des amas. Planche : `making-of/phase-03/corrections-arret1/planche-corrections.webp` (`scripts/scene-planche-corrections.mjs`).
- Où j’en suis : planche envoyée à Kerem ; en attente de son choix entre les options de contact A et B, et de son accord avant l’étape F. Rien n’est commité.

**Étape F et arrêt 2 (10/12/2026)** · consigne mot pour mot : `prompts/03-reponses-corrections.md` ; détail et chiffres : `making-of/phase-03/arret2.md`
- Décisions de Kerem : CONTACT = option A (debout près de la porte, coucou, plan large), B abandonnée ; CONTACT A mobile plus proche ; ARRIVÉE mobile, cabane environ 30 % plus grande.
- Lumière (étape F) :
  - lampe déplacée au bout du bureau, côté vitre ; écran en vraie source de lumière ; lune intérieure douce ;
  - lumière projetée en « ambre adouci » (70 % vers snow) ; l'ambre pur est réservé aux surfaces émissives ;
  - vitre émissive sur sa face extérieure seulement, plus une lueur de 60 W sur le perron ;
  - feu en langues de flamme, force 1,1 ;
  - EMI_JOINTS éteint par défaut ;
  - monde de nuit corrigé (8 fois trop sombre) ; ciel de nuit en dégradé selon l'élévation.
- Textures de travail : 28 fichiers gris 1K (6,8 Mo, dans Git), tirés des cartes Poly Haven 2K. Dashboard NASA de Kerem en ambre sur night pour l'écran.
- 9 rendus Cycles (environ 4 min en tout). Visage sur nuit-accueil : 1,9 fois la luminance moyenne de l'image. Le « pied droit » de GENÈSE est le bout du pan de toit dans la neige : rien à corriger.
- Tranche finie : atlas du coin bureau (2 048 px, 1 024 échantillons, OIDN, facteur 0,148) et texture de données du terrain. Export glTF (non éclairé), gltf-transform, puis visionneuse three.js (12 appels, 4 926 triangles, 60 images/s).
- Formats de l'atlas : UASTC λ 1 = 895 Ko, 11,6 % de blocs aplatis dans les noirs ; WebP = 82 Ko, 25,1 % ; ETC1S = 165 Ko, 56,4 % et taches jaune-vert (écarté). Recommandation : UASTC pour le coin bureau.
- Refait et pourquoi :
  - premiers atlas uniformes : Cycles cuit selon la couche d'UV active ;
  - UV qui se chevauchaient : `lightmap_uvpack` remplacé par smart_project + pack_islands ;
  - sphères blanches dans les rendus : les lampes étaient visibles par la caméra ;
  - parquet miroir : rugosité remappée ;
  - teinte sépia : ambre adouci.
- Où j'en suis : arrêt 2, planches envoyées à Kerem. J'attends son choix de format avant l'étape G. Rien n'est commité.

### Étape G : extérieur détaillé (10/12/2026)

- Demandé (réponse de l'arrêt 2, `prompts/03-reponses-arret2.md`) :
  - cabane détaillée : neige du toit, stalactites, cheminée, menuiseries, vitre, porte, perron, lanterne ;
  - terrain final avec neige et roche, rochers sculptés, sapins, anneaux de montagnes ;
  - ciel et brouillard de nuit tombée ;
  - arrêt avec 3 rendus : GENÈSE, ARRIVÉE (bureau et mobile), gros plan de la façade et du perron.
- Fait :
  - cabane : 19 objets ; neige du toit 5 840 triangles ; 26 stalactites ; cheminée relevée à 5,75 m ; lanterne Poly Haven réduite de 30 000 à 1 759 triangles ;
  - terrain : 87 496 → 40 000 triangles, détail gardé près de la cabane, du chemin et des premiers plans ; 13,7 % de roche ;
  - décor : 3 rochers Poly Haven à 700 triangles (36 doublons liés), 2 sapins générés de 432 et 372 triangles (14 doublons), 3 anneaux (5 992, 3 990, 1 988) ;
  - ciel : dégradé à l'élévation, vu par la caméra seulement ; brouillard exp² et deux nappes, dans le compositeur.
- Chiffres : 4 tours de boucle visuelle ; rendus Cycles à 192 échantillons, environ 12 s par image de 1 440 × 900 ; `scene.blend` 5,5 Mo.
- Refait et pourquoi :
  - avatar sorti de sa chaise : la reconstruction des ancres recrée ANCHOR_SEAT ;
  - rocher à 26 611 triangles : scan coupé le long des coutures d'UV, sommets fusionnés avant la décimation ;
  - neige du toit qui ressemblait à du bois, neige du sol en gravier : photos ramenées à 30 et 45 % de leur contraste ;
  - piliers dans le brouillard : face intérieure du premier anneau presque verticale, élargie à 22 m, montée à 40° au plus depuis le bord du terrain ;
  - affleurements en taches d'huile : deux octaves et plaques de neige dans la roche.
- Question ouverte : la neige du toit se lit par sa silhouette, pas par sa clarté (36 contre 46 sur 255 au sol, juste pour une pente de 67°). Options A, B et C dans `phase-03/etape-g.md`.
- Où j'en suis : arrêt de fin d'étape G, planche envoyée à Kerem. J'attends sa validation avant l'étape H. Rien n'est commité.

### Étape H : intérieur détaillé et cuisson complète (10/12/2026)

- Demandé (réponse de l'étape G, `prompts/03-reponses-etape-g.md`) :
  - neige du toit : option A, plus une lune froide rasante sur le bord de la neige et le faîtage ;
  - extérieur : bande crème en bas de la vitre, traînées diagonales, sapins plus étoffés, neige du perron moins boudinée ;
  - intérieur détaillé et cuisson complète, avec les 4 points de l'arrêt 2 : vraies flammes, CONTACT A sans reflet blanc et abat-jour plus doux, lumière froide faible à gauche dans ACCUEIL, atlas mieux rempli (UASTC λ 1) ;
  - arrêt avec ACCUEIL, À PROPOS, COMPÉTENCES et CONTACT A en vraie lumière (bureau et mobile) et un tableau des poids.
- Fait :
  - mobilier complet (`scripts/scene/mobilier.py`) : bureau, écran sur bras, clavier, souris, carnet, tasse, lampe de banquier, chaise capitonnée, cheminée creuse, feu, braises, bibliothèque et livres, cadre, vase et branche, portemanteau, skis, tapis, plan d'ombre ; tout procédural ;
  - bande crème : la lumière de lueur au pied de la vitre, vue par les rayons qui traversent le verre ; plus aucune lumière n'est visible à travers le verre ;
  - lune rasante liée à la seule neige du toit et de la cheminée ;
  - cuisson : un atlas de 2 048 px (12 objets, 62 % rempli) et une cuisson par sommet pour 14 objets petits et nombreux ;
  - poids : intérieur 2,4 Mo (budget 3 Mo), 19 appels de dessin avec l'avatar et le manteau (budget 40), 45 529 triangles.
- Refait et pourquoi :
  - deux atlas remplis à 60 % et 41 % : les centaines d'îlots des livres et des touches ; une dizaine de rangements mesurés sans dépasser 64 %, d'où la cuisson par sommet ;
  - cuir de la chaise à 3 Mo (trois cartes de 1 024 px) : ramené à 512 px sans carte de rugosité ;
  - flammes en cônes pleins couleur crème et bûches à facettes au premier rendu : 14 langues plus fines et ondulées, cœur ambre, bûches lisses (2 tours) ;
  - traînées de la vitre : la mesure est passée de 3,15 à 1,11 (plancher 1,04, sans doublage ni chevrons).
- Laissé pour l'étape J : la texture de données du terrain (étape F) sort presque noire avec la scène des étapes G et H (cause non trouvée) ; version provisoire en place.
- Où j'en suis : arrêt de fin d'étape H, planches envoyées à Kerem. J'attends sa validation avant les étapes I à K. Rien n'est commité.

### Étapes I, J et K : genèse, export et visionneuse (11/12/2026)

- Demandé (réponse de l'étape H, `prompts/03-reponses-etape-h.md`) :
  - I : cabane filaire, nuage de points, chemin PATH_AVATAR ;
  - J : exterior.glb et interior.glb, anchors.json, optimisation (KTX2 UASTC, meshopt en dernier), validation à 0 erreur, `scene-verifier.mjs`, tableau des budgets ; refaire la texture de données du terrain (cause trouvée, pas de version provisoire) ;
  - K : visionneuse `dev/scene-viewer.html` ; écart entre la sphère de contrôle cuite et la même sphère éclairée par le code.
- Fait :
  - genèse : 1 375 arêtes, 1 200 points ; chemin de 17,8 m (14,5 s de marche), le même en Python et en JavaScript ;
  - poids : exterior.glb 3 029 Ko, interior.glb 2 385 Ko, 6,96 Mo avant l'accueil (budget 8 Mo), 21 Mo de textures, 47 appels de dessin ; validation : 0 erreur ; 31 ancres à 0 mm ;
  - sphère de contrôle : +4,7 % de luminance avec la part visible de chaque lumière (+26,9 % sans), +0,2 % sur la moitié à l'ombre ;
  - visionneuse : 60 images par seconde sur ce PC dans toutes les vues ; récapitulatif dans `making-of/phase-03/etape-ijk.md`.
- Refait et pourquoi :
  - texture du terrain, première cause : la cuisson suivait la couche UV en mètres ; couche `UV_DONNEES` à part ;
  - texture du terrain, deuxième cause (vue dans la visionneuse : neige noire) : KTX2 ne gardait que le canal R ; réencodée en RGBA, décodée et comparée à la cuisson à chaque optimisation ;
  - lampe et feu trop forts sur la sphère (+27 %) : la tige de laiton cache 22 % de la lampe, le clavier et le bureau cachent 58 % du feu ; le site applique la part visible depuis la tête de l'avatar ;
  - vitre ambre dans les vues de l'intérieur : face arrière dessinée dans une passe à part, sens des faces inversé ; une seule passe ;
  - feu blanc et brûlé : l'exporteur perd les nœuds procéduraux ; shader refait d'après les réglages de `mobilier.py`, chaleur remise en COLOR_0 ;
  - halo blanc sur la manche : bloom sur toute l'image ; bloom sélectif (sources de lumière seules) ;
  - fenêtre crème, halo sur la moitié de l'écran : émission × 5 et vitre grise opaque ; émission propre de la vitre de Blender (0,18), sans diffus vu de dehors ;
  - cadrages mobiles trop serrés : capteur posé sur la largeur, comme dans Blender ; avatar debout pour le contact ;
  - genèse invisible au jour : hors brouillard et plus claire que la brume.
- Chiffres : 3 étapes, 4 tours de captures de la visionneuse, 20 captures par tour.
- Où j'en suis : arrêt de fin d'étape K, planches envoyées à Kerem. J'attends sa validation avant les étapes L à O. Rien n'est commité.

### Étapes L et L2 : corrections et test de réalisme (16/12/2026)

- Demandé (réponse des étapes I à K, `prompts/03-reponses-etape-ijk.md`) :
  - décisions : émission de la vitre gardée à 0,18, correction de la lampe dans le code sans recuisson, neige de nuit réglée en phase 05 ;
  - L : halo de l'écran réduit d'un tiers avec la lueur de la fenêtre ; chemise 12 à 15 % plus sombre sans toucher `avatar.glb` ; coutures de cuisson vérifiées et corrigées si réelles ; dégradé vertical sur la vitre vue de dehors, gardé seulement s'il améliore l'image ;
  - L2 : test de réalisme sur un petit périmètre (rochers, neige et sapin à ARRIVÉE ; pierre et bois à ACCUEIL), même méthode de cuisson, rapport de poids, budget ordinateur de 12 à 15 Mo et version mobile ; arrêt avant M, N et O, rien de commité.
- Fait :
  - L : bloom × 2/3 (halo sur la tête divisé par deux) ; chemise × 0,86 dans le shader ; coutures réelles (bords d'îlots 24 % plus sombres dans Cycles, fond noir de l'atlas dans les mipmaps), réparées dans `cuisson.py` ; dégradé de la vitre gardé (profil de Blender, moyenne −2 %) ;
  - L2 : rochers fins, sapin en volume, neige et roche détaillées près de la cabane, second atlas cuit pour la cheminée, l'âtre, la tablette, la bibliothèque et les poutres ; version mobile ; tout dans `dev/test-l2/` (hors Git), le site validé n'a pas changé ;
  - poids : test ordinateur 13,64 Mo avant l'accueil, test mobile 7,58 Mo (site validé : 7,21 Mo) ; validation glTF à 0 erreur, 31 ancres à 0 mm ; 60 images par seconde sur ce PC ; détail dans `making-of/phase-03/etape-l2.md`.
- Refait et pourquoi :
  - premier sapin remplacé caché par la cabane (SAPIN_12) : remplacé par SAPIN_06, le sapin entier à droite ;
  - ombre au pied du nouveau sapin gardant la forme de l'ancien : texture de données du terrain recuite pour le test ;
  - atlas de détail exporté sans texture (chemin d'image écrit en dur vers `blender/bake/`) : chemin tiré du vrai fichier ; l'optimiseur refuse maintenant un atlas sans texture ;
  - normales de la neige en 2K (4,9 Mo pour un écart de 0,12 niveau) : normales partagées avec la neige de la cabane ;
  - âtre ajouté à l'atlas de détail : c'est la pierre la plus visible d'ACCUEIL.
- Chiffres : L, 3 tours de captures ; L2, 5 tours ; recuisson de L 281 s ; test L2 120 s dans Blender, 34 s d'optimisation (22 s en mobile).
- Où j'en suis : arrêt de fin d'étape L2, planches et rapport envoyés à Kerem. J'attends sa validation du test. Les étapes M, N et O ne sont pas commencées. Rien n'est commité.

### Étapes M, N et O : L2 allégé adopté, captures finales, tests, commit (16 au 18/12/2026)

- Demandé : `prompts/03-reponses-etape-l2.md` :
  - L2 allégé : rochers fins, sapins en volume, roche du terrain, neige en 1K, atlas de la pierre en 1K ;
  - budgets : ordinateur 6 / 3 / 10 Mo, mobile 8 Mo ;
  - deux variantes ;
  - M : captures avant / après ;
  - N : tests et mesures ;
  - O : contrôles Git, commit, push.
- Fait :
  - chaîne Blender : sapin en volume et rochers fins dans `decor.py` (réglages : `scene-cotes.json` → `decor.sapins.volume`, `decor.rochers.finsArrivee`) ;
  - atlas de la pierre en 1 024 px dans `cuisson.py` (CHEMINEE_INT, ATRE, MANTEAU) ; la bibliothèque reste dans l'atlas principal (168 texels par mètre) et les poutres restent cuites par sommet ;
  - `scripts/scene/test_l2.py` retiré (note dans `etape-l2.md`) ;
  - `scene-optimiser.mjs` : deux variantes (`public/models/` et `public/models/mobile/`), neige en 1 024 px pour les deux, nouveaux budgets, code de sortie 1 si un budget est dépassé ;
  - `scene-verifier.mjs` vérifie les deux variantes ;
  - visionneuse : `?modeles=mobile` ;
  - CLAUDE.md section G (budgets) et `making-of/credits.md` (Poly Haven, Hunyuan art. 6.6, KTX-Software) mis à jour ;
  - captures avant / après et planches : `making-of/phase-03/etape-m/` ; rapport : `making-of/phase-03/etape-m.md`.
- Refait et pourquoi :
  - après la première recuisson, interior.glb faisait 3 090 Ko : le budget de 3 Mo était dépassé de 18 Ko ;
  - cause : `rangees_de_sommets` recoupait les poutres à chaque cuisson (5 044 → 8 448 sommets) ;
  - correction : tolérance de coupe de 0,1 mm. `scene.blend` a été remis depuis la copie du site validé, puis recuit : les poutres sont à 5 044 sommets.
- Chiffres :
  - ordinateur : exterior.glb 5 391 Kio, interior.glb 3 057 Kio, 9,92 Mio avant l'accueil (10,40 Mo décimaux) ;
  - mobile : 4 123 + 1 747 Kio, 7,40 Mio ;
  - 52 appels de dessin dans les fichiers ; 60 images par seconde sur ce PC ;
  - validateur glTF : 0 erreur ; 31 ancres à 0 mm et chemin à 0,6 mm, dans les deux variantes ; 97 tests Vitest ;
  - netteté : neige 0,32 en 1K comme en 2K (écart moyen de 0,14 niveau sur 255) ; pierre 1,58 / 1,26 (site validé 1,55 / 1,23) ;
  - deux recuissons, de 5 min 41 s puis 5 min 55 s ; optimisation des deux variantes en 41 s.
- Où j'en suis : phase 03 terminée, commitée (« phase 03 : scènes 3D ») et poussée. La suite est pour la phase 05 : choix de la variante selon l'appareil, neige de nuit et pistes de réalisme (`etape-m.md`).

## Phase 04 · Base du site et loader (validée le 19/12/2026)

Validée par Kerem le 19/12/2026 : le loader, le passage à la 3D, la navigation, FR/EN, la copie de l'email et le son lui conviennent. Prompts mot pour mot : `prompts/04-base.md`, `04-ajouts.md`, `04-reponses-plan.md`, `04-reponses-rapport.md`, `04-reponses-validation.md`.

- Prévisualisation : https://portfolio-2r7p2xffm-lelon1.vercel.app (protégée par l'authentification Vercel).
- Décision de Kerem sur Vercel : projet « portfolio » dans l'équipe `lelon1`, son seul espace Vercel (le compte n'a plus d'espace personnel krm3z). Protection des prévisualisations gardée. Dépôt GitHub lié au projet après le commit de validation.

- Étapes 1 à 9 faites : versions, jetons et polices, langues, contenu, interface globale, loader, images de secours, scroll par chapitres, canvas 3D. Puis 10 (passage du loader à la 3D et secours testés), 11 (sécurité, tests, revues), 12 (sons, Vercel, Lighthouse, rapport).
- Canvas (étape 9) : la scène du site reprend la visionneuse de la phase 03 (matières, lueur × 2/3, chemise × 0,86, lampe, vitre en dégradé, émission 0,18) ; captures `making-of/phase-04/captures/etape09-*`.
  - Worker KTX2 servi comme fichier (`public/basis/ktx2-worker.js`, écrit par `scripts/copier-decodeurs.mjs`) avec sa propre CSP : le transcodeur appelle `new Function`, et un worker créé depuis un blob hérite de la CSP de la page, qui reste sans 'unsafe-eval'.
  - Vignettage : formule de la DA (postprocessing, `facteurVignette`) ; le VignetteShader de three.js éclaircissait les nuits (mélange vers un gris).
  - L'extérieur reste visible depuis l'intérieur, comme dans la visionneuse (la façade vitrée est dans `exterior.glb`).
  - Écart avec la visionneuse, au centre de l'image (hors vignettage, que la visionneuse n'a pas) : moins de 3 % sur 6 vues sur 7 ; compétences −6,2 % (pose de frappe capturée à un autre instant).
  - Micro-texte de l'entrée : night sur le brouillard clair, snow à partir de t = 0,85 (mesuré sur les pixels rendus), voile bas jusqu'à 0,4 à l'heure bleue (`src/lib/surface.ts`). Zone la plus faible : autour de 45 % de l'entrée, 3,8:1 mesuré (borne basse, lettres lissées) ; à revoir en phase 05.
  - Mesures : 60 images/s ; 23 à 104 appels de dessin ; 26 Mio de textures (20 Mio en mobile) ; 362 000 triangles au plus.
  - Poids au premier chargement, cache vide (gzip local) : ordinateur 6,32 Mio bloquants, 10,08 Mio avant l'accueil (dont 8,85 Mio de modèles) ; mobile 5,07 et 7,55 Mio (6,34 Mio de modèles).
  - Avertissement restant en console : « THREE.Clock » déprécié, créé par React Three Fiber 9.8.2 lui-même (store), sans effet.
  - Visionneuses portées en R3F : `/dev/scene` (chapitres, progression, caméra libre, `?modeles=mobile`) et `/dev/avatar` (modèles, clips, suivi de la souris).
- Étape 10 faite : passage du loader à la 3D mesuré (ΔE 2000 de 8,4 à 11,4 entre le fond du loader et la brume rendue) ; voile neige sur le canvas, de la couleur du loader, qui s'efface en 0,9 s : plus grand écart d'une image à la suivante 1,25. Suite Playwright créée (`playwright.config.ts`, `e2e/`, `scripts/servir-capture.mjs`) : mouvement réduit (ordinateur, mobile), sans WebGL, raccord 3D : 5 tests verts. Captures des deux modes de secours : `captures/etape10-secours`, console propre.

- Étape 11 faite : mesure de l'ambre, cinq revues d'agents, corrections, suite de tests renforcée.
  - Ambre (pixels « ambre » + « teinte » de `design/src/lib/ambre.mjs`) : au-dessus de 5 % sur quatre vues de l'intérieur (compétences mobile 33,3 %, contact 23,5 %, compétences 21,3 %, projets 8,0 %). L'ambre pur reste sous 1,34 % partout ; les autres vues sont sous 3,7 %, les images de secours sous 1,7 %. Le reste, c'est la lumière chaude cuite sur les murs et le bureau, validée en phase 03 (« ambre adouci ») : non modifiée (règle 8), question posée à Kerem.
  - Revues : code-reviewer, typescript-reviewer, react-reviewer, security-reviewer, e2e-runner (relancés après la limite de quota). Constat critique corrigé : revenir à l'accueil depuis /projets remontait le loader, qui rendait le contenu inerte et bloquait le défilement. Autres corrections : chargement qui reculait à « -1 % » (premier pas de temps négatif, test écrit d'abord), arrêt d'un téléchargement sans données au bout de 20 s, navigation qui s'arrêtait sur « apropos », menu mobile qui rend le focus, libellés du son et de la pause, en-tête HSTS sans preload, garde contre `NEXT_PUBLIC_OUTILS_CAPTURE` sur Vercel.
  - JavaScript initial : 310,7 Ko gzip au premier relevé ; Motion chargé à part (`LazyMotion`), polyfills `noModule` exclus de la mesure : 242,8 Ko sur / et /en, 228,4 Ko sur /projets (`npm run budget:js`).
  - axe : 12 sur 12 après deux corrections (liens des preuves soulignés en permanence, libellé du bouton de langue qui commence par le texte visible).
  - Tests : un contrôle commun à tous les tests Playwright fait échouer toute violation de CSP, erreur de page ou erreur de console ; forme du contenu vérifiée par Vitest (slugs, statuts, liens, étapes du parcours).
- Étape 12 faite : sons, Vercel, Lighthouse.
  - Sons : les cinq du prompt, tous CC0 (Kenney et OpenGameArt, détail dans `credits.md`), aucun emplacement vide. Conversion par `scripts/sons.mjs` : boucles à −26 LUFS, porte et clic à une crête fixe (clic à −20 dBFS, « très doux »). Poids mp3 / ogg : vent 71 / 57 Kio, feu 229 / 253, clavier 59 / 77, porte 17 / 17, clic 1 / 4. Sources hors Git (`audio-sources/`).
  - Vercel : `.vercelignore` en liste blanche ; `scripts/verifier-envoi-vercel.mjs` liste l'envoi (203 fichiers, 18,42 Mio, aucun fichier privé). Build réussi sur une copie qui ne contient que ces fichiers : décodeurs et General Sans produits sur place.
  - Lighthouse 13.9.1 (Chrome headless, `next start` local) : trois défauts trouvés et corrigés.
    - CLS de 1 sur l'accueil. Le script d'état initial (`<Script beforeInteractive>`) ne s'exécutait que vers 110 ms, après la lecture du body : l'entrée était d'abord mise en page « sans JS » (100svh), puis passait à 600vh. Script déplacé dans `<head>` : CLS 0,0001. Test de non-régression ajouté.
    - Erreur de console : `/favicon.ico` en 404. Icône SVG provisoire ajoutée (monogramme KU, snow sur night), à finaliser en phase 11.
    - hreflang en URL relative : `metadataBase` ajoutée (domaine de production Vercel, sinon localhost). En vérifiant, un autre défaut : posés dans le layout, les hreflang faisaient désigner l'accueil par toutes les pages. Ils sont maintenant calculés par page, avec l'adresse canonique (`src/lib/adresses.ts`, testé).
  - Limite d'erreur autour de la scène 3D (`LimiteErreur3d`, testée) : une erreur pendant le rendu de la scène retire la 3D et passe aux images fixes. Sans elle, Next aurait remplacé toute la page par son écran d'erreur (pas de `error.tsx`).
  - Après corrections (performance · accessibilité · bonnes pratiques · SEO) : accueil ordinateur 94 · 100 · 100 · 63 (LCP 0,25 s, TBT 196 ms) ; accueil mobile 74 · 100 · 100 · 63 (LCP 0,91 s, TBT 1 550 ms) ; /projets ordinateur 100, mobile 97 ; /en ordinateur 90. SEO limité par le `noindex` voulu sur les prévisualisations. Résumé : `phase-04/lighthouse/resume.json` (rapports HTML en local, hors Git).
  - TBT mobile : l'analyse de three.js (885 Ko) et des chargeurs glTF et KTX2 (435 Ko) pendant le loader, plus longue tâche 623 ms sous ralentissement × 4. À découper en phase 05 ou 11 (performance-optimizer).
- Réponses de Kerem au rapport (19/12/2026) : la règle des 5 % vise l'ambre pur (interface, accents), pas les surfaces éclairées par le feu et la lampe ; pas de désaturation de la cuisson, jugement à l'œil à l'étalonnage de la phase 05. Clé `navigation.chapitres` gardée. Icône provisoire gardée jusqu'à la phase 11.
- Mise en ligne de test :
  - Le compte Vercel de Kerem n'a plus d'espace personnel : `--scope krm3z` est refusé. Sur décision de Kerem, le projet `portfolio` est dans l'équipe `lelon1`, sans dépôt Git lié. Il a été créé par l'API, avec Next.js comme framework, puis déployé avec `VERCEL_ORG_ID` et `VERCEL_PROJECT_ID`, sans dossier `.vercel`.
  - Le premier déploiement d'un projet part en production chez Vercel, même sans `--prod`. La prévisualisation vient donc d'un second déploiement.
  - Défaut trouvé : la barre d'outils que Vercel injecte sur les prévisualisations est bloquée par la CSP, ce qui fait une erreur de console. Décision de Kerem : la désactiver dans les réglages du projet (liste ci-dessous).
  - Tests sur la prévisualisation : 41 réussis, 4 sautés. Les 6 échecs viennent de `window.__portfolio`, absent hors capture, comme voulu. Le parcours complet passe sur ordinateur et sur mobile.
  - Lighthouse : accueil 90 sur ordinateur et 72 sur mobile, /projets 100 et 99, accessibilité 100 partout. Résumé : `phase-04/lighthouse/resume-apercu.json`.
- Choix techniques notés en cours de phase :
  - `cacheComponents` non activé ; une seule police General Sans variable pour les graisses 400 à 600.
  - Post-traitement par les modules de `three/addons` (RenderPass, lueur, SMAA, vignettage de la DA, OutputPass).
  - Densité de pixels maximale : 1,75 sur ordinateur, 1,5 sur mobile, 1,25 au palier moyen, 1 au palier bas.
  - En mouvement réduit, pas de 3D : les images fixes de secours, et le curseur suit sans retard.
  - Menu des chapitres sous 1 024 px. Fichiers de déclaration `.d.mts` à côté des modules de `dev/`, laissés inchangés.
  - Chemise : le facteur 0,86 n'est appliqué que dans le shader du site, pas dans les rendus Cycles de secours (Cycles est la référence).
  - `npm audit` : 4 vulnérabilités modérées, toutes dans l'outil de développement `@gltf-transform/cli` (glob, minimatch) ; aucune dans les dépendances du site.
- Chiffres de la phase : Vitest 165 tests ; Playwright 47 réussis, 4 sautés volontairement sur mobile (email de la barre, lien d'évitement, décodage des sons, état initial : vérifiés une fois sur ordinateur). Captures finales : `phase-04/captures/final/` (15 points, deux écrans, planches), hors Git comme toutes les captures brutes ; sélection avant, intermédiaire et après en WebP dans `phase-04/selection/` (18 images, 0,63 Mio). Rapport de livraison : `phase-04/rapport.md`. Poids au premier chargement de l'accueil, mesuré par Lighthouse : 10,1 Mio sur ordinateur, 7,6 Mio sur mobile.

### À traiter en phase 05

Constaté par Kerem sur la prévisualisation (19/12/2026) :
- Écran du PC (COMPÉTENCES) surexposé : surface laiteuse, halo qui mange le graphique. Baisser sa luminosité d'environ la moitié, la rapprocher du rendu Blender (0,108 contre 0,34 sur le site), rendre les barres du graphique plus claires que le fond, puis régler le bloom à l'œil en comparant avec Blender.
- Anticrénelage (SMAA) : bords dentelés visibles sur la cheminée, les lunettes et la tête de l'avatar.
- Fenêtre de la cabane vue de près à l'arrivée : plaque orange plate, sans rien de l'intérieur. Prévoir des reflets et des indices de l'intérieur.
- Abat-jour de la lampe : orange uni, sans volume.
- Caméra de COMPÉTENCES inclinée sur la cheminée : vérifier si c'est voulu.
- Texte de l'accueil collé au monogramme KU : à régler avec les sections (phases 06 à 10).
- TBT mobile de l'accueil (1,55 s) : analyse de three.js pendant le loader.
- Barre d'outils Vercel (vercel.live) bloquée par la CSP sur les prévisualisations : à désactiver dans les réglages du projet.
