# Phase 04 · Plan proposé (18/12/2026)

Statut : en attente de la validation de Kerem. Rien n'est exécuté.
Sources : prompts/04-base.md, prompts/04-ajouts.md, CLAUDE.md. Plan préparé avec les agents architect et planner, puis vérifié dans le dépôt.

## 1. Ce que j'ai vérifié

### Versions retenues (npm view, 18/12/2026)

| Paquet | Version | Remarque |
|---|---|---|
| next, eslint-config-next | 16.5.3 | Turbopack par défaut, `proxy.ts` remplace `middleware.ts` |
| react, react-dom | 19.3.1 | fiber 9.8 exige react < 19.4 |
| typescript | 6.0.3 | la 7.1.2 existe, mais eslint-config-next exige < 6.1 |
| three, @types/three | 0.187.0 | même version que la visionneuse ; postprocessing exige < 0.188 |
| @react-three/fiber | 9.8.2 | |
| @react-three/drei | 10.7.9 | |
| @react-three/postprocessing | 3.2.2 | |
| postprocessing | 6.39.6 | |
| gsap | 3.15.1 | licence « Standard no charge » : gratuite, plugins compris |
| @gsap/react | 2.1.2 | |
| lenis | 1.3.31 | MIT |
| motion | 15.0.3 | MIT |
| zustand | 5.1.0 | |
| next-intl | 4.17.4 | MIT |
| tailwindcss, @tailwindcss/postcss | 4.3.5 | |
| eslint | 10.17.0 | |
| tsx | 4.23.16 | |
| @playwright/test | 1.65.0 | aligné sur `playwright` 1.65.0 déjà installé : pas de second Chromium (la 1.66.1 existe) |
| geist | 1.10.0 | OFL 1.1 |
| lucide-react | 1.94.0 | |
| @types/react, @types/react-dom, @types/node | 19.3.4, 19.3.0, 26.6.12 | |
| vitest | 5.1.0 | déjà installé |

Ce tableau ira dans CLAUDE.md, section « Versions ».

### Modèles (public/models)

| Fichier | Ordinateur | Mobile | Extensions requises |
|---|---|---|---|
| exterior.glb | 5,26 Mio | 4,03 Mio | meshopt, quantization, KTX2 (basis), texture_transform |
| interior.glb | 2,99 Mio | 1,71 Mio | meshopt, quantization, KTX2 |
| avatar.glb | 1,24 Mio | commun | meshopt, quantization, WebP |
| avatar-coat.glb | 0,37 Mio | commun | idem |
| coat.glb | 0,07 Mio | commun | idem |
| **Total avant l'accueil** | **9,92 Mio** (budget 10) | **7,40 Mio** (budget 8) | |

Aucun modèle n'utilise Draco : le décodeur Draco sera copié et configuré, mais jamais téléchargé.
Ensemble bloquant (avant « Entrer ») : exterior.glb + avatar-coat.glb = 5,63 Mio sur ordinateur, 4,40 Mio sur mobile, plus le transcodeur basis et les polices (mesurés en É10).

### Environnement

- Blender 5.2, ffmpeg 8.0.1 complet, Playwright 1.65.0 avec Chromium : présents.
- CLI Vercel 65.12.1 : **déconnecté**.
- `.claude/` compte 2 323 fichiers suivis par Git : Tailwind v4, TypeScript et ESLint doivent l'ignorer explicitement.

## 2. Architecture (schéma)

```
Serveur (rendu statique, contenu lisible sans JS ni WebGL)
  src/app/[locale]/layout.tsx    <html lang>, polices, SkipLink, TopBar, SocialRail, Grain, Cursor, Toast
  src/app/[locale]/page.tsx      Loader (balisage) + <main> avec 8 <section data-chapter>
  src/app/[locale]/projets, projets/[slug], making-of, not-found
  src/app/dev/avatar, dev/scene  visionneuses R3F, introuvables en production
  src/lib/content.ts             content/*.json typés par types/content.ts, passés par typographier()

Client léger (bundle initial, sans three, < 250 Ko gzip)
  store.ts (zustand)  ←  LoaderControleur, ScrollChapitres, PreferencesProbe, SoundToggle
  chargement/         téléchargement en flux d'octets + manifeste des poids → progression réelle
  attributs data-* sur <html> : le CSS réagit (barre, curseur, secours) sans rendu React

Client lourd (chargé après l'affichage du loader)
  ScrollChapitres     Lenis → ticker GSAP → ScrollTrigger → store
  SceneHost → Experience (import dynamique, ssr: false)
    Canvas frameloop="never", avancé par le ticker GSAP : une seule boucle par image
    chargeurs créés une fois : KTX2 (/basis/), meshopt, Draco (/draco/)
    Exterior, Interior, Avatar, Coat, LightRig, Sky, CameraRig, Effects
    lisent le store par getState() dans useFrame : aucun re-rendu React par image
  src/lib/scene/      façade typée de dev/lib (qui ne bouge pas) + matières reprises de la visionneuse
```

Choix clés :
- Le Canvas vit dans le layout : il reste monté entre l'accueil et /projets (caché, rendu arrêté).
- Arrivée directe sur /projets ou /making-of : ni loader ni three.
- Pas de `useGLTF` ni `useProgress` : ils comptent des fichiers, pas des octets. Un cache de module lit les octets téléchargés et appelle `GLTFLoader.parseAsync`.
- Compiler avant de révéler : `gl.compileAsync` sous le loader ; « Entrer » n'apparaît qu'ensuite.
- Pas de nonce dans la CSP : il rendrait toutes les pages dynamiques (plus de cache statique). `'unsafe-inline'` pour les scripts, assumé et noté ; `'wasm-unsafe-eval'` pour basis et meshopt.

## 3. Étapes

Effort : S moins de 1 h, M 1 à 3 h, L plus de 3 h. Après chaque étape visible : captures 1440×900 et 390×844, liste des écarts, correction (règle 3).

**É1 · Images de secours Blender (M), en premier (ajout 4)**
- `scripts/scene/rendus_secours.py`, repris de rendus_arret2.py et rendus_h.py : Cycles, caméras validées, 1920×1080 et 1080×1920, scene.blend jamais enregistré, chemise × 0,86 appliquée en mémoire.
- `scripts/secours-webp.mjs` : sharp, meilleure qualité sous 150 Ko, échec si une image dépasse.
- Sorties : `public/images/<vue>.webp` et `<vue>-mobile.webp` pour entree-still, accueil, apropos, competences, contact, projets.
- Focale légèrement compensée pour que `object-fit: cover` redonne les cadrages validés à 1440×900 et 390×844.
- Planche dans `making-of/phase-04/secours/` ; PNG bruts dans `brut/` (hors Git).
- Fin : 12 fichiers sous 150 Ko, `git status blender/` vide, planche comparée aux rendus de la phase 03.

**É2 · Socle Next.js (M)**
- Gabarit create-next-app généré dans un dossier temporaire (il refuse un dossier non vide et apporte son propre .gitignore), puis fusion à la main.
- package.json : scripts da:* et avatar:* gardés ; ajout de dev, build, start, lint, typecheck, capture, postinstall. Versions exactes.
- `scripts/copier-decodeurs.mjs` en postinstall → public/draco/ et public/basis/ (hors Git).
- tsconfig strict, alias @/ (src), @content/, @design/, @visionneuse/ (dev) ; exclusions .claude, blender, making-of.
- Tailwind limité à src/ ; ESLint ignore .claude, design, dev, blender, making-of.
- Vitest : ajout de `src/**/*.test.ts`, les globs existants restent.
- .gitignore : ajouts seulement. CLAUDE.md : section « Versions ».
- Fin : build, lint, typecheck verts ; tous les tests existants passent ; `npm run da:build` ne change rien dans design/ ; `git check-ignore` toujours positif sur une photo.

**É3 · Script de captures v1 (S)**
- `scripts/capture.ts` (tsx, `npm run capture`) : --phase, --viewports desktop,mobile, --url. Options GPU reprises de la phase 03, sur un build de production.
- Complété en É7 (--points), É9 (états du loader), É12 (--video, --reduced-motion, --no-webgl).

**É4 · Tokens, Tailwind, polices, motion (M)**
- `src/styles/tokens.css` importe design/tokens.css (pas de copie) et ajoute les valeurs propres au site (z-index du loader). `@theme inline` pour Tailwind.
- `src/lib/motion.ts` lit design/motion.json ; courbe exacte 0.16, 1, 0.3, 1 par CustomEase.
- Geist Mono par le paquet geist ; General Sans selon la question 2 ; police de repli ajustée (size-adjust) contre le saut du texte géant.
- Fin : tests de motion.ts ; test « aucune couleur en dur dans src/components » ; page témoin comparée à design/direction-artistique.html ; CLS < 0,1.

**É5 · Langues, contenu, routes, squelettes (M)**
- `src/i18n/` (FR sans préfixe, /en), `src/proxy.ts` ; pages [locale] (layout, page aux 9 chapitres, projets, projets/[slug] statiques sans « energie », making-of, not-found) ; dev/avatar et dev/scene.
- `src/lib/content.ts`, `chapters.ts` ; metadata par langue, hreflang, noindex sur les prévisualisations.
- Fin : tests (mêmes clés et slugs en FR et EN), pages générées en statique, captures FR et EN, attribut lang vérifié.

**É6 · Store et fonctions pures, tests d'abord (S)**
- store.ts, scroll.ts (clamp, remap, courbes, progression par chapitre), quality.ts (règle de l'ajout 1, ?modeles en dev seulement), anchors.ts (FOV vertical calculé : les caméras Blender sont en FOV horizontal), chargement/progression.ts (octets, ne recule jamais, 1,2 s ou 0,6 s), preferences.ts (localStorage avec try/catch).
- Fin : tests qui échouent puis passent ; cas limites (deviceMemory absent sur Safari, localStorage qui lève une erreur, valeur qui recule).

**É7 · Scroll par chapitres (M)**
- Lenis (lerp 0,08) sur le ticker GSAP, un ScrollTrigger par chapitre qui écrit dans le store, rendu 3D avancé dans le même tic.
- Hauteurs en CSS rendues côté serveur (entrée 600vh, 450vh sur mobile ; accueil 120 ; à propos 160 ; compétences 220 ; parcours selon le contenu ; projets épinglé en sticky ; stack 140 ; contact 120).
- scrollToChapter en 1,2 s, liens profonds #chapitre, pas de Lenis en mouvement réduit, `window.__portfolio.goTo` dans les builds de capture.
- Fin : Playwright (goTo, /#projets), aucun re-rendu React pendant le défilement, captures --points.

**É8 · Interface globale (M)**
- SkipLink, Grain, TopBar (masquée, minimale façon A5, complète), SocialRail, Cursor, SoundToggle, LangToggle, Toast avec aria-live, ScrollHint, Button, StatusTag, LevelMeter.
- Fin : captures de chaque mode et des survols ; Playwright (lien d'évitement en premier, copie de l'email, toast 2,4 s, FR/EN garde l'ancre, pas de curseur en tactile) ; axe sans violation grave ; ambre sous 5 %.

**É9 · Loader (M)**
- Balisage rendu côté serveur, visible sans JS en moins de 1 s ; défilement en CSS (18 s) ; pilule de 56 px ; « ▌ ENTRER » par layout Motion en 0,45 s ; focus et touche Entrée ; visite récente.
- Le contrôleur n'importe pas three. Manifeste des poids écrit au build.
- Fin : captures à 0, 42 et 100 % et au survol, aux deux tailles ; vidéo ; CLS < 0,1.

**É10 · Canvas persistant et modèles (L)**
- Renderer (antialias coupé, AgX, DPR 1,75 / 1,5, PerformanceMonitor → palier, pause onglet caché), chargeurs, téléchargement en flux, Exterior, Interior, Avatar, Coat, CameraRig (coupe franche sur l'ancre du chapitre), compileAsync, panneau de perf en dev, portage de /dev/avatar.
- Fin : captures à chaque ancre ; < 150 appels de dessin ; textures < 150 Mo ; environ 60 images/s ; poids bloquants mesurés ; three arrive après le premier affichage du loader ; console propre.

**É11 · Parité avec la visionneuse (L)**
- src/lib/scene/ : façade typée de dev/lib, matières (terrain, neige, rochers, vitre en dégradé, feu, braises), chemise × 0,86, lumières (lampe : même calcul que la visionneuse, part visible depuis la tête, qui laisse l'écart de +4,7 % mesuré en phase 03), ambiance.
- Effects : SelectiveBloom × 2/3, tone mapping AgX, SMAA, vignettage. Repli si le bloom diffère trop : une passe qui reprend dev/lueur.mjs.
- ambiance.json selon la question 1, dans la même étape que ses tests et la page DA. Portage de /dev/scene.
- Fin : `npm test`, `da:build`, `da:ambiances` verts ; planche site / visionneuse sur 7 vues aux deux tailles ; écart de luminance ≤ 3 % ; au bout de 5 tours, je te montre où j'en suis.

**É12 · Passage du loader à la 3D, et secours (M)**
- Fondu de 0,6 s sur fond snow, canvas déjà compilé dessous (brume du jour, CAM_GENESE), barre minimale, focus sur le contenu, déverrouillage du son.
- Sans WebGL : image fixe par chapitre. Mouvement réduit : scroll natif, entree-still, fondus seulement.
- Fin : écart de couleur mesuré entre la dernière image du loader et la première du canvas (ΔE < 2, sinon voile neige) ; captures et tests Playwright des deux modes.

**É13 · Son (S pour le code)**
- `src/lib/audio.ts` : contexte créé au clic sur Entrer, coupé par défaut, fondus de 1,5 s par chapitre, fichier absent toléré.
- Fichiers mp3 + ogg ≤ 300 Ko (ffmpeg), crédits dans making-of/credits.md. Voir la question 7.

**É14 · Sécurité, tests de bout en bout, revues (M)**
- En-têtes et CSP, test des violations de CSP, suite Playwright complète, script de budget JS (< 250 Ko gzip).
- Agents : code-reviewer, typescript-reviewer, react-reviewer, e2e-runner, security-reviewer.

**É15 · Vercel, Lighthouse, livraison (S)**
- Après ton `vercel login` : portée krm3z vérifiée, projet créé hors de lelon1, prévisualisation, Lighthouse ordinateur et mobile, rapport (URL, captures, versions, schéma, poids, skills, questions).
- Après ta validation : notes.md, statut dans CLAUDE.md, commit « phase 04 : base du site et loader », push, liaison GitHub.

## 4. Ce qui pourrait casser une phase validée

- **dev/lib/*.mjs** (visionneuses, scene-verifier.mjs, tests) : rien n'est déplacé. Le site les importe par une façade typée (fichiers de déclaration ajoutés à côté).
- **design/ambiance.json** : écrire 0,18 dans `intensiteEmissive` rendrait la fenêtre 17 fois trop forte à l'heure bleue dans la visionneuse et ferait échouer `dev/lib/ambiance.test.mjs`. D'où la question 1.
- **design/tokens.css et motion.json** : lus par la page DA, les scripts da:* et les tests. Le site les importe sans les copier ; ses ajouts vont dans src/styles.
- **Scripts da:* et avatar:*** : gardés tels quels ; Playwright reste en 1.65.0.
- **.gitignore** : jamais remplacé. `git check-ignore -v` sur une photo avant chaque `git add`.
- **Déploiement depuis le dossier** : le CLI Vercel enverrait tout, photos comprises. Parade : `.vercelignore` en liste blanche (seuls src, public, content, design, types et les fichiers de configuration partent).
- **CLAUDE.md** : sections B à G intactes.

## 5. Skills (une ligne chacun)

Nommés dans le prompt
- nextjs-turbopack : Next 16 avec Turbopack, proxy.ts pour next-intl, racine Turbopack fixée.
- react-best-practices : three en import dynamique sans SSR ; optimizePackageImports pour lucide-react ; refs plutôt qu'état React pour ce qui change souvent ; écouteurs passifs ; localStorage versionné avec try/catch.
- frontend-patterns : composition, error boundary autour du Canvas, Suspense pour les modèles.
- threejs-react-three-fiber : dpr plafonné, AgX forcé (fiber met ACES par défaut), useFrame sans setState, SkeletonUtils.clone pour l'avatar.
- react-three-fiber : PerformanceMonitor → palier de qualité ; compiler avant de révéler.
- threejs-fundamentals : sRGB, AgX, exposition depuis ambiance.json, Timer à la place de Clock.
- threejs-loaders : un seul KTX2Loader partagé (detectSupport), MeshoptDecoder en workers, chemins /basis/ et /draco/ servis par le site (CSP).
- threejs-performance : appels de dessin et mémoire mesurés dans le panneau de dev ; pause onglet caché ; dt plafonné ; dispose au démontage.
- web3d-integration-patterns : un moteur par usage (R3F ; Lenis + ScrollTrigger ; Motion) ; le DOM porte le sens.
- cinematic-gsap-lenis-motion-system : Lenis sur le ticker GSAP, lagSmoothing(0), refresh après le chargement des polices.
- gsap-core : CustomEase pour la courbe exacte de motion.json ; transform et opacity seulement.
- gsap-react : useGSAP avec scope et contextSafe, nettoyage automatique.
- gsap-scrolltrigger : un déclencheur par chapitre, créés dans l'ordre, invalidateOnRefresh.
- gsap-timeline : timelines de chapitre prêtes à remplir en phase 05.
- gsap-performance : quickTo pour le curseur ; aucune propriété de mise en page animée.
- gsap-frameworks : plugins enregistrés une seule fois côté client.
- gsap-utils : clamp et mapRange en miroir des fonctions pures testées.
- gsap-plugins : ScrollTrigger et CustomEase ; licence notée.
- motion-framer et motion : LazyMotion, MotionConfig reducedMotion="user", layout pour la pilule, AnimatePresence toujours monté pour le toast.
- animation-performance : défilement du loader en CSS pour rester fluide pendant l'analyse des GLB ; pas de `transition: all`.
- design-system : tokens en trois couches déjà en place ; Tailwind relié par @theme ; aucune valeur en dur.
- ui-styling : Tailwind seul (pas de shadcn en phase 04).
- fixing-accessibility : noms accessibles des boutons à icône, aria-pressed sur le son, aria-live pour l'email, inert sur ce qui est caché.
- fixing-metadata : metadata par langue, hreflang, canonical, noindex sur les prévisualisations, theme-color night.
- e2e-testing : Playwright sur le build de production, parcours du loader au contact, FR/EN, email, son, mouvement réduit, sans WebGL.
- browser-qa : console et réseau propres, Web Vitals, axe-core sur chaque page.
- verification-loop : build, types, lint, tests, recherche de secrets et de console.log avant la livraison.
- git-workflow : aucun commit avant ta validation, puis un seul commit de phase.
- security-review : en-têtes, CSP sans unsafe-eval, aucun secret, liens externes en noopener.
- documentation-lookup : chaque API vérifiée dans le code installé (node_modules) et la doc officielle, par l'agent docs-lookup si Context7 répond.
- react-view-transitions : non applicable en phase 04 (pas encore de transition entre pages) ; gardé pour /projets en phase 09.

Trouvés par mots-clés (next, react, lenis, scroll, loader, playwright ; rien pour i18n, audio ni vercel)
- site-3d-immersif (compte) : le chargement est la scène, progression honnête, poster de secours.
- build-threejs-scroll-worlds : un monde persistant, une progression de scroll déterministe ; progression exacte pour la navigation, lissée pour la caméra.
- scroll-world-storytelling et scroll-scrubbed-visual-sequence : progression normalisée par chapitre, mesurée après les polices, identique en avant, en arrière et après rechargement.
- horizontal-scroll-scenes : l'état se dérive du scroll, rien ne s'accumule ; `scroll-behavior: auto` (sinon les captures tombent en plein défilement).
- build-awwwards-quality-sites : un seul moteur de scroll ; contenu lisible avant la fin des animations ; icônes Lucide (CLAUDE.md) plutôt que Solar.
- 3d-web-experience : fallback du Canvas, error boundary, DPR plafonné sur mobile.
- threejs-postprocessing : ordre des passes vérifié dans le code de postprocessing.
- threejs-asset-pipeline : aucun ré-encodage ; extensions requises de chaque GLB vérifiées.
- threejs-textures : KTX2 garde son orientation et ses mipmaps ; espace colorimétrique lu dans le fichier.
- animation-systems : retenue, un seul moment fort, écarts de 40 à 90 ms.
- composition-patterns : Button en variantes explicites ; pas de forwardRef (React 19).
- web-design-guidelines : revue des composants d'interface à la fin.
- design-taste-frontend : un seul h1, marges égales, pas de dégradé ni d'ombre au repos. Ses interdits (monospace, étiquettes en capitales, numéros 01/02, lignes fines) contredisent la DA validée, qui passe avant.
- design-motion-principles : chaque animation a une raison ; seules les boucles demandées par le brief (égaliseur, point « En cours »).
- stop-slop : sur les nouveaux textes d'interface.
- locomotive-scroll, scroll-reveal-libraries : principes seulement, rien d'installé.

## 6. Risques principaux

| Risque | Probabilité × impact | Parade |
|---|---|---|
| Le site ne ressemble pas à la visionneuse (bloom pmndrs différent, tone mapping appliqué deux fois) | haute × élevé | planche comparée sur 7 vues, constantes de calage, repli sur la passe de lueur.mjs |
| three ou GSAP dans le bundle initial | moyenne × élevé | imports dynamiques, règle ESLint de frontières, script de budget en échec |
| CSP qui bloque wasm ou les workers en production seulement | moyenne × élevé | tests sous `next start`, relevé des violations |
| Saccades de compilation à la révélation | moyenne × élevé | compileAsync sous le loader, nombre de lumières constant |
| Photos envoyées sur Vercel ou GitHub | faible × critique | .vercelignore en liste blanche, check-ignore avant chaque add |
| Passage loader → 3D visible | moyenne × moyen | ΔE mesuré, voile neige si besoin |
| Quota qui coupe une grande étape | haute × moyen | arrêts propres ci-dessous |

## 7. Arrêts propres (ajout 5)

- Arrêts possibles après É1, É3, É5, É7, É9, É11 et É14 : build, lint, types et tests verts, et un « Où j'en suis » dans making-of/notes.md (étapes faites, fichiers, prochaine commande).
- Je ne commence pas É2, É10 ou É11 en fin de session.
