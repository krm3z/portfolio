Prompt 4 — Base du site et loader
L'agent pose les fondations : l'application, la scène 3D persistante, le système de scroll, les langues, le son, l'interface globale, le loader complet, le script de captures et une première mise en ligne de test.

```text
PHASE 04 — BASE DU SITE ET LOADER
Relis CLAUDE.md, design/tokens.css, design/motion.json, design/ambiance.json et blender/anchors.json. Enregistre ce prompt mot pour mot dans prompts/04-base.md.

=====================================================================
1. OBJECTIF
=====================================================================
Une application Next.js qui tourne de bout en bout : les tokens et les polices branchés, le français et l'anglais, le contenu lu depuis content/, un canvas 3D persistant qui charge déjà les modèles, le système de scroll par chapitres, l'interface globale, le loader terminé, les secours, le script de captures, les visionneuses de test et un déploiement de prévisualisation sur Vercel. Les chapitres sont encore des squelettes : on les remplit dans les phases 05 à 10.

=====================================================================
2. SKILLS À LIRE EN ENTIER
=====================================================================
nextjs-turbopack, react-best-practices, frontend-patterns, threejs-react-three-fiber, react-three-fiber, threejs-fundamentals, threejs-loaders, threejs-performance, web3d-integration-patterns, cinematic-gsap-lenis-motion-system, gsap-core, gsap-react, gsap-scrolltrigger, gsap-timeline, gsap-performance, gsap-frameworks, gsap-utils, gsap-plugins, motion-framer, motion, animation-performance, design-system, ui-styling, fixing-accessibility, fixing-metadata, e2e-testing, browser-qa, verification-loop, git-workflow, security-review, documentation-lookup, react-view-transitions (lecture, servira en phase 09).
Puis cherche dans .claude/skills avec les mots-clés next, react, lenis, scroll, i18n, audio, loader, playwright, vercel, et ajoute ce que tu trouves.
Agents : architect pour l'architecture, planner pour le plan, puis code-reviewer, typescript-reviewer, react-reviewer et e2e-runner à la fin.

=====================================================================
3. INSTALLATION
=====================================================================
- Crée l'application Next.js à la racine du dépôt (App Router, TypeScript strict, ESLint, Tailwind CSS, dossier src/), sans écraser .claude/, content/, design/, blender/, prompts/ ni making-of/.
- Installe la pile de la section G de CLAUDE.md. Vérifie chaque version stable avec npm view et la compatibilité entre three, @react-three/fiber, @react-three/drei et @react-three/postprocessing. Écris les versions dans CLAUDE.md (section « Versions »).
- Alias : @/ pour src/, @content/ pour content/.
- Copie les décodeurs Draco et KTX2 (basis) de three dans public/draco/ et public/basis/ par un script npm (postinstall), pour qu'ils restent synchronisés avec la version de three.
- Polices auto-hébergées dans public/fonts/ (General Sans 400, 500, 600 en woff2 ; Geist Mono 400, 500), chargées avec next/font/local, avec font-display swap et un préchargement des deux graisses utilisées par le loader.
- tokens.css et motion.json de design/ deviennent src/styles/tokens.css et src/lib/motion.ts. Tailwind lit les variables CSS : aucune couleur en dur dans les composants.

=====================================================================
4. ARCHITECTURE
=====================================================================
src/app/[locale]/layout.tsx, page.tsx (une seule page avec les chapitres), projets/page.tsx, projets/[slug]/page.tsx, making-of/page.tsx, not-found.tsx
src/app/dev/avatar/page.tsx et src/app/dev/scene/page.tsx : portages R3F des visionneuses des phases 02 et 03, disponibles seulement en développement.
src/i18n/ : configuration de next-intl (français par défaut sans préfixe, anglais sous /en).
src/components/three/ : Experience.tsx (le canvas persistant), Exterior.tsx, Interior.tsx, Avatar.tsx, CameraRig.tsx, Effects.tsx.
src/components/ui/ : TopBar, SocialRail, Cursor, SoundToggle, LangToggle, Grain, SkipLink, Toast, ScrollHint, Button, StatusTag, LevelMeter.
src/components/sections/ : Loader, Entree, Accueil, APropos, Competences, Parcours, Projets, Stack, Contact.
src/lib/ : store.ts, scroll.ts, chapters.ts, motion.ts, audio.ts, quality.ts, content.ts, anchors.ts.

store.ts (zustand) : chapitre courant ; progression 0 à 1 de chaque chapitre ; progression globale ; chargement (pourcentage, terminé) ; entered (le visiteur a cliqué sur Entrer) ; son activé ; langue ; compétence sélectionnée ; palier de qualité ; mouvement réduit ; WebGL disponible.
Règle de performance : la 3D lit le store à chaque image par des abonnements transitoires (getState ou subscribe), jamais par un re-rendu React. Aucun setState React à chaque image.

=====================================================================
5. INTERFACE GLOBALE
=====================================================================
Lien d'évitement « Aller au contenu », premier élément focusable.
Grain : surimpression fixe sur tout le site, au-dessus du contenu, sous le curseur, sans capter la souris.
Barre du haut (64 px, fixe, marges latérales de la grille) :
- Gauche : monogramme « KU » (General Sans 600, 18 px), lien vers le haut de l'accueil.
- Centre : l'email en Geist Mono 12 px, couleur mist puis snow au survol. Au clic, il est copié, un toast « Email copié » s'affiche 2,4 s et une région aria-live l'annonce.
- Droite : À PROPOS · COMPÉTENCES · PROJETS · CONTACT en Geist Mono 12 px majuscules, interlettrage 0.12em, mist puis snow au survol ; le chapitre actif est en snow avec un petit point ambre. Puis le bouton FR · EN et le bouton son (égaliseur de 4 barres, animé seulement quand le son est actif, aria-pressed).
- Pendant le loader : la barre est cachée. Pendant l'entrée : version minimale, à la manière de la référence A5. À gauche, sous « KU », trois lignes de micro-texte Geist Mono 11 px : « // Portfolio © 2026 », « Kerem Uysal », « Data Analyst · alternance sept. 2027 ». À droite, une colonne de micro-texte : « RÉGION LYONNAISE · FR » et la progression en direct (« ENTRÉE 37 % »), plus le bouton « Passer l'intro ↓ », le son et la langue. La navigation complète apparaît à l'accueil.
Rail social (fixe, en bas à gauche, à 24 px du bord) : GitHub, LinkedIn, email, icônes de 18 px espacées de 16 px. Visible à partir de l'accueil. Masqué sur mobile, où ces liens sont dans le contact.
Curseur personnalisé : point ambre de 10 px qui suit la souris avec un léger retard, anneau de 36 px (trait ambre de 1 px) sur les éléments cliquables. Désactivé sur écran tactile ; sans retard si le mouvement est réduit. Le curseur système reste disponible pour le texte sélectionnable.
Indice de scroll (accueil) : en bas à droite, « DÉFILER » en Geist Mono 11 px et un trait vertical de 40 px parcouru par un segment ambre.

=====================================================================
6. LE LOADER (RÉFÉRENCE B1 ADAPTÉE)
=====================================================================
- Fond --snow en plein écran. En haut à gauche, « Kerem Uysal » en Geist Mono 12 px, couleur --night à 70 %. En haut à droite, le bouton son en version sombre.
- Au centre, un défilement horizontal infini : « DATA ANALYST • KEREM UYSAL • IA & DATA • » répété, en General Sans 600, clamp(64px, 9vw, 150px), majuscules, couleur --night, interlettrage -0.02em. Une boucle complète dure 18 s, vitesse constante, vers la gauche, animée par transform sur une piste dupliquée.
- Par-dessus, au centre, une pilule --night de 56 px de haut, coins entièrement arrondis, 22 px de marge interne : « CHARGEMENT » (Geist Mono 12 px, snow, interlettrage 0.12em), 28 px d'espace, le pourcentage en chiffres fixes (« 42 % »), puis un petit bloc-curseur clignotant de 6 × 14 px. La pilule est opaque : elle masque les lettres qui passent derrière.
- La progression est réelle : polices, images critiques, exterior.glb, avatar-coat.glb et les décodeurs. Valeur affichée lissée, qui ne recule jamais, avec un affichage minimal de 1,2 s. interior.glb, avatar.glb et coat.glb se chargent ensuite en arrière-plan pendant le début de l'entrée.
- À 100 % : la pilule se transforme en 0,45 s (animation de mise en page Motion) en bouton « ▌ ENTRER ». Au survol, fond ambre et texte --night. Il reçoit le focus automatiquement et la touche Entrée fonctionne.
- Au clic sur Entrer : le contexte audio se déverrouille (si le son est activé) ; le texte et la pilule disparaissent en fondu (0,6 s) pendant que le fond reste --snow ; le canvas apparaît depuis ce blanc, car la première image de l'entrée est une brume presque blanche (état jour de ambiance.json) : le passage est invisible ; la barre minimale apparaît ; le focus passe au contenu principal.
- Visite récente (moins de 24 h, mémorisée en localStorage avec try/catch) : affichage minimal réduit à 0,6 s, et un petit lien « Aller directement à l'accueil » sous la pilule.
- Mouvement réduit : le texte ne défile pas. Entrer mène directement à l'accueil, après un fondu sur entree-still.webp.
- Sans WebGL : le loader fonctionne avec les polices et les images ; Entrer mène au site avec les images fixes.

=====================================================================
7. LE CANVAS 3D PERSISTANT
=====================================================================
- Fixe, en plein écran, derrière le DOM. Les sections ont un fond transparent là où la 3D doit se voir.
- Import dynamique sans rendu serveur, Suspense.
- Renderer : antialias désactivé (le SMAA viendra en post-traitement), powerPreference high-performance, tone mapping AgX (ou ACES si la phase 01 l'a choisi), espace couleur de sortie sRGB.
- Densité de pixels limitée à 1,75 sur ordinateur et 1,5 sur mobile ; PerformanceMonitor de drei qui fait varier le palier de qualité (haute, moyenne, basse) dans le store ; rendu en pause quand l'onglet est caché.
- Loaders configurés une seule fois : KTX2 (/basis/), meshopt, Draco (/draco/).
- Pour cette phase : charge exterior.glb, interior.glb, avatar.glb et coat.glb ; place la caméra sur l'ancre correspondant à chaque chapitre, sans animation (coupe franche), pour vérifier que toute la chaîne fonctionne. Les vraies trajectoires viennent en phase 05.
- En développement seulement : un panneau de performance (images par seconde, draw calls, triangles, mémoire), si un paquet compatible existe.

=====================================================================
8. LE SCROLL PAR CHAPITRES
=====================================================================
- Lenis pour le scroll fluide (interpolation d'environ 0.1), synchronisé avec le ticker de GSAP, et ScrollTrigger mis à jour à chaque défilement de Lenis : une seule boucle d'animation pour tout le site.
- Un élément section par chapitre (id et data-chapter). Hauteurs de départ : entree 600vh (450vh sur mobile), accueil 120vh, apropos 160vh, competences 220vh, parcours selon le contenu, projets épinglé (longueur = largeur de la piste horizontale), stack 140vh, contact 120vh. Elles seront ajustées dans les phases suivantes.
- Un ScrollTrigger par chapitre écrit sa progression (0 à 1) dans le store et met à jour le chapitre courant.
- Fonctions utilitaires pures dans chapters.ts et scroll.ts : remap(p, a, b) (ramène une plage de progression à 0-1), clamp, courbes d'accélération. Tests Vitest pour chacune.
- scrollToChapter(id) pour la navigation et « Passer l'intro » : Lenis scrollTo en 1,2 s ; immédiat si le mouvement est réduit.
- Liens profonds : une URL avec #projets (par exemple) saute l'entrée et arrive directement au chapitre.
- Expose en développement window.__portfolio.goTo(chapitre, progression) pour les captures.

=====================================================================
9. LANGUES
=====================================================================
next-intl : français par défaut sans préfixe, anglais sous /en. FR · EN change de langue en gardant le chapitre et l'ancre. Contenu lu dans content/fr ou content/en. L'attribut lang de la page suit la langue.

=====================================================================
10. LE SON
=====================================================================
- src/lib/audio.ts avec Web Audio : le contexte est créé au clic sur Entrer, jamais avant.
- Sons dans public/audio/ (mp3 et ogg, 300 Ko maximum chacun, volume normalisé) : vent (boucle), porte qui s'ouvre (une fois), feu de cheminée (boucle), clavier (boucle), clic d'interface très doux (une fois).
- Sources : uniquement des sons CC0 ou sous licence gratuite qui autorise cet usage. Si un téléchargement demande un compte, donne-moi la liste exacte des recherches à faire et où déposer les fichiers. Note chaque son et sa licence dans making-of/credits.md.
- Coupé par défaut, choix mémorisé (localStorage avec try/catch). Mélange par chapitre avec des fondus de 1,5 s : dehors, le vent ; à l'ouverture de la porte, le son de porte ; dedans, le feu ; pendant les compétences, le clavier en plus.

=====================================================================
11. SECOURS
=====================================================================
- Sans WebGL : chaque chapitre affiche l'image fixe correspondante (public/images/) en fond, avec des fondus. Tout le texte reste là.
- Mouvement réduit : scroll natif sans lissage, aucune caméra pilotée par le scroll, l'entrée remplacée par entree-still.webp et une phrase, uniquement des fondus.
- Teste les deux modes avec Playwright (émulation de prefers-reduced-motion et WebGL désactivé).

=====================================================================
12. SCRIPT DE CAPTURES (UTILISÉ DANS TOUTES LES PHASES SUIVANTES)
=====================================================================
scripts/capture.ts (Playwright, lancé avec tsx), commande npm run capture :
- --phase 05 : dossier de sortie making-of/phase-05/<date-heure>/
- --points "entree:0,entree:0.25,accueil:0.5" : captures à des progressions exactes, via window.__portfolio.goTo, avec le lissage de Lenis désactivé pour des captures reproductibles
- --viewports desktop,mobile (1440 × 900 et 390 × 844)
- --video entree : enregistre le passage complet d'un chapitre en 8 s
- --reduced-motion et --no-webgl pour les secours
Le script attend la fin du chargement et clique sur Entrer avant de capturer.

=====================================================================
13. SÉCURITÉ ET DÉPLOIEMENT
=====================================================================
- En-têtes dans next.config : X-Content-Type-Options, Referrer-Policy, Permissions-Policy, et une Content-Security-Policy compatible avec WebGL et les décodeurs WebAssembly (vérifie ce dont ils ont besoin plutôt que de tout ouvrir).
- Vercel : relie le dépôt GitHub (avec le CLI vercel si je suis connecté, sinon dis-moi quoi cliquer). Chaque push produit une prévisualisation. Crée le projet sur mon compte personnel krm3z, pas dans l'équipe LELON (lelon1), qui est l'équipe active par défaut : utilise l'option de portée du CLI, ou demande-moi de changer d'équipe avant de créer le projet.

=====================================================================
14. VÉRIFICATION
=====================================================================
- Build, lint, types et tests Vitest sans erreur.
- Playwright : loader, puis Entrer, puis chaque chapitre atteignable par la navigation ; passage FR/EN ; copie de l'email ; son activable ; mouvement réduit ; sans WebGL.
- Captures du loader à 0 %, 42 %, 100 % (bouton Entrer) et au survol, sur ordinateur et mobile.
- Lighthouse sur la prévisualisation (ordinateur et mobile) : note les scores de départ.
- Les agents code-reviewer, typescript-reviewer et react-reviewer relisent ; corrige ce qu'ils trouvent.

=====================================================================
15. LIVRAISON
=====================================================================
Montre-moi : l'URL de prévisualisation Vercel, les captures, le tableau des versions installées, un schéma de l'architecture (en texte), les scores Lighthouse de départ, la liste des skills avec ce que tu en as appliqué, et tes questions. Attends ma validation, puis écris l'entrée dans making-of/notes.md et fais le commit « phase 04 : base du site et loader ».
```

Critères de validation

* ☐ Le loader ressemble à la description : fond neige, texte géant qui défile, pilule qui devient « Entrer »
* ☐ Le passage du loader à la 3D se fait sans coupure visible
* ☐ La navigation, FR/EN, la copie de l'email et le son fonctionnent
* ☐ Le site s'affiche correctement sans WebGL et en mouvement réduit
* ☐ La prévisualisation Vercel est en ligne
