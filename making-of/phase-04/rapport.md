# Phase 04 · Rapport de livraison

Base du site et loader. Rapport du 19/12/2026, à relire avant la validation (prompt 04, § 15).

## 1. État

Tout est fait. La prévisualisation est en ligne, protégée par l'authentification Vercel : https://portfolio-2r7p2xffm-lelon1.vercel.app

- Projet Vercel `portfolio` dans l'équipe LELON (`lelon1`), le seul espace Vercel de Kerem (son compte n'a plus d'espace personnel). Créé sans dépôt Git lié : la liaison se fera au commit final, après validation.
- Envoi vérifié avant le déploiement par `node scripts/verifier-envoi-vercel.mjs` : 209 fichiers, 18,43 Mio, aucun fichier privé. Build Vercel propre : General Sans téléchargée (37,2 Ko), décodeurs copiés, 27 pages générées.
- Vercel a classé le tout premier déploiement en production, alors que `--prod` n'était pas passé (règle du premier déploiement d'un projet). Il répond sur https://portfolio-tau-two-i8q2s5rrjw.vercel.app, protégé lui aussi (`all_except_custom_domains`). La prévisualisation ci-dessus vient d'un second déploiement, en `--target preview`.
- `vercel curl` a créé un secret de contournement de la protection (« Protection Bypass for Automation ») sur le projet. Il sert aux tests automatisés ; il se révoque dans Settings → Deployment Protection. Il n'est écrit dans aucun fichier du dépôt.

## 2. Captures

- Dans Git : une sélection en WebP, `making-of/phase-04/selection/` (avant, intermédiaire, après ; 18 images, 0,63 Mio).
- Captures brutes, en local seulement (la règle `captures/` du `.gitignore` les exclut, 67 Mio) : `making-of/phase-04/captures/`. État final : `captures/final/`. Quinze points, sur ordinateur (1440 × 900) et mobile (390 × 844).
- Planches : `planche-loader.png` (loader à 0, 42, 100 % et au survol), `planche-mobile.png`, `planche-chapitres.png`.
- Le lien « Aller directement à l'accueil » apparaît sur les captures à 100 %. Le script enchaîne les captures dans le même navigateur, donc la deuxième visite compte comme récente. Le test Playwright vérifie les deux cas, visite récente et visite de plus de 24 h.
- Secours sans WebGL et en mouvement réduit : `captures/etape10-secours/`.
- Passage du loader à la 3D : `captures/etape10-raccord/`.
- Mesure de l'ambre : `captures/etape11-ambre/`.

## 3. Versions installées

| Paquet | Version | Note |
|---|---|---|
| next | 16.5.3 | App Router, Turbopack ; `cacheComponents` non activé |
| react, react-dom | 19.3.1 | |
| typescript | 6.0.3 | strict, `noUncheckedIndexedAccess` |
| tailwindcss | 4.3.5 | chargé par `@tailwindcss/turbopack` 4.3.5 (loader du gabarit Next 16.5, à la place de `@tailwindcss/postcss`) |
| three | 0.187.0 | WebGL 2 seulement ; `@types/three` 0.187.0 |
| @react-three/fiber | 9.8.2 | |
| @react-three/drei | 10.7.9 | |
| @react-three/postprocessing | 3.2.2 | postprocessing 6.39.6 |
| gsap | 3.15.1 | licence « Standard no charge » (gratuite, ScrollTrigger compris) ; @gsap/react 2.1.2 |
| lenis | 1.3.31 | lerp 0,08 |
| motion | 15.0.3 | import depuis `motion/react` |
| zustand | 5.1.0 | |
| next-intl | 4.17.4 | FR sans préfixe, /en, pas de détection automatique |
| geist | 1.10.0 | Geist Mono (SIL OFL 1.1) |
| lucide-react | 1.94.0 | sans logos de marques : GitHub et LinkedIn en SVG locaux |
| eslint | 10.17.0 | eslint-config-next 16.5.3 |
| vitest | 5.1.0 | |
| @playwright/test, playwright | 1.65.0 | |
| tsx | 4.23.16 | `npm run capture` |
| @gltf-transform/cli | 4.5.1 | outil des phases 02 et 03 |
| sharp | 0.35.5 | |
| ignore | 7.0.18 | ajouté le 19/12/2026 : lecture du `.vercelignore` par `scripts/verifier-envoi-vercel.mjs` |

## 4. Architecture

```
Serveur : pages statiques, tout le texte est dans le HTML (lisible sans JS ni WebGL)
  app/[locale]/layout.tsx    <html lang>, script d'état initial dans <head>, polices, SkipLink, Sondes,
                             SceneHote, InterfaceGlobale (TopBar, SocialRail, Cursor, Toast...), Grain
  app/[locale]/page.tsx      Loader + <main> : 8 chapitres <section data-chapitre> (squelettes des phases 05 à 10)
  app/[locale]/projets, projets/[slug], making-of, [...reste] (404) ; app/dev/* : visionneuses, 404 en production
  lib/content.ts             content/*.json, typés par types/content.ts, passés par typographier()
  lib/adresses.ts            hreflang et adresse canonique de chaque page

Client léger : JS initial de 243 Ko gzip, sans three.js
  lib/store.ts (zustand)     chapitre, progressions, chargement, son, langue, palier, mouvement réduit, WebGL
  Sondes                     recopie le store en attributs data-* sur <html> : le CSS réagit sans rendu React
  lib/chargement/            téléchargement en flux d'octets et manifeste des poids : progression réelle du loader
  Loader                     pilule Motion (LazyMotion), défilement du texte en CSS, entrée et sortie
  lib/audio.ts, lib/son.ts   Web Audio créé au clic sur Entrer, mélange par chapitre, fondus de 1,5 s

Client lourd : chargé après l'affichage du loader
  ScrollChapitres            Lenis sur le ticker GSAP, ScrollTrigger (un par chapitre), puis le store
  SceneHote > LimiteErreur3d > Experience (import dynamique, sans SSR)
    Canvas frameloop="never", avancé par le ticker GSAP : une seule boucle par image
    lib/three/chargeurs.ts   KTX2 (/basis/, worker avec sa propre CSP), meshopt, Draco (/draco/)
    Scene : Exterior, Interior, Avatar, CameraRig, Effects (RenderPass, lueur, SMAA, vignettage, OutputPass)
    lit le store par getState() dans useFrame : aucun rendu React par image
  En cas d'échec (chargement ou rendu) : WebGL passe à « non », les images fixes de Blender prennent le relais
```

## 5. Lighthouse de départ

Lighthouse 13.9.1, Chrome headless, `next start` en local (résumé : `lighthouse/resume.json`). Le SEO est limité par le `noindex` voulu sur les prévisualisations.

| Page | Performance | Accessibilité | Bonnes pratiques | SEO | FCP | LCP | TBT | CLS |
|---|---|---|---|---|---|---|---|---|
| Accueil (/), ordinateur | 94 | 100 | 100 | 63 | 0,25 s | 0,25 s | 196 ms | 0,0001 |
| Accueil (/), mobile | 74 | 100 | 100 | 63 | 0,91 s | 0,91 s | 1550 ms | 0 |
| Accueil anglais (/en), ordinateur | 90 | 100 | 100 | 63 | 0,25 s | 0,25 s | 264 ms | 0,0001 |
| /projets, ordinateur | 100 | 100 | 100 | 60 | 0,21 s | 0,21 s | 28 ms | 0 |
| /projets, mobile | 97 | 100 | 100 | 60 | 0,76 s | 0,76 s | 206 ms | 0 |

Trois défauts trouvés au premier passage, puis corrigés :
- **CLS de 1 sur l'accueil.** Le script d'état initial s'exécutait après la lecture du `<body>`. Il est maintenant dans `<head>`.
- **Erreur de console** : le site n'avait pas d'icône. Une icône provisoire est ajoutée.
- **hreflang en URL relative**, et posés pour tout le site : ils sont maintenant absolus et calculés page par page.

Reste le TBT de l'accueil mobile (1 550 ms) : c'est l'analyse de three.js pendant le loader, avec un ralentissement × 4. Il est à découper en phase 05 ou 11.

### Sur la prévisualisation Vercel

Mêmes pages, même Lighthouse, sur https://portfolio-2r7p2xffm-lelon1.vercel.app (résumé : `lighthouse/resume-apercu.json`). La protection est franchie par l'en-tête de contournement ; le secret a été retiré des rapports locaux.

| Page | Performance | Accessibilité | Bonnes pratiques | SEO | FCP | LCP | TBT | CLS | Poids |
|---|---|---|---|---|---|---|---|---|---|
| Accueil (/), ordinateur | 90 | 100 | 92 | 54 | 0,29 s | 0,29 s | 262 ms | 0,0001 | 10,1 Mio |
| Accueil (/), mobile | 72 | 100 | 92 | 54 | 1,06 s | 1,06 s | 1943 ms | 0 | 7,6 Mio |
| Accueil anglais (/en), ordinateur | 86 | 100 | 92 | 54 | 0,29 s | 0,29 s | 325 ms | 0,0001 | 10,1 Mio |
| /projets, ordinateur | 100 | 100 | 92 | 50 | 0,28 s | 0,28 s | 56 ms | 0 | 413 Kio |
| /projets, mobile | 99 | 100 | 92 | 50 | 0,91 s | 0,91 s | 114 ms | 0 | 397 Kio |

Les écarts avec la mesure locale viennent de Vercel et de la protection, pas du site :
- **Bonnes pratiques 92** : Vercel injecte sa barre d'outils (`vercel.live/_next-live/feedback/feedback.js`) sur les prévisualisations, et la CSP du site la bloque. Cela fait une erreur de console. L'en-tête `x-vercel-skip-toolbar` n'a pas suffi à la retirer. La production n'est pas concernée.
- **SEO 50–54** : `noindex` voulu ; `robots.txt` inaccessible derrière la protection ; l'adresse canonique pointe vers le domaine de production du projet, différent de celui de la prévisualisation.
- Performance un peu plus basse qu'en local (réseau réel au lieu de localhost) ; LCP toujours sous 1,1 s.

## 6. Poids au premier chargement (cache vide)

| | Ordinateur | Mobile |
|---|---|---|
| Bloquant avant « Entrer » (polices, images, exterior.glb, avatar-coat.glb, décodeurs) | 6,32 Mio | 5,07 Mio |
| Tout ce qui est affiché avant l'accueil | 10,08 Mio | 7,55 Mio |
| dont modèles (budget 10 Mio ordinateur, 8 Mio mobile) | 8,85 Mio | 6,34 Mio |
| Poids total de la page mesuré par Lighthouse | 10,1 Mio | 7,6 Mio |
| JavaScript initial, hors three.js (budget 250 Ko gzip) | 243 Ko | 243 Ko |
| Sons (chargés seulement si le son est activé) | 5 sons, 1 à 253 Kio chacun | idem |

## 7. Skills : ce que j'en ai appliqué

Nommés dans le prompt
- nextjs-turbopack : appliqué. Next 16 avec Turbopack, `proxy.ts` pour next-intl, Tailwind chargé par `@tailwindcss/turbopack`. Racine Turbopack non fixée : inutile, le seul fichier de verrou est celui du projet.
- react-best-practices : appliqué.
  - three.js en import dynamique sans SSR ; refs plutôt qu'état React pour ce qui change à chaque image.
  - Préférences dans un localStorage versionné, avec try/catch.
  - `optimizePackageImports` inutile : Next optimise déjà lucide-react par défaut.
- frontend-patterns : appliqué. Limite d'erreur autour de la scène, ajoutée en fin de phase. Pas de Suspense : les modèles passent par le cache d'octets du loader.
- threejs-react-three-fiber : appliqué. DPR plafonné, AgX, useFrame sans setState. SkeletonUtils inutile : chaque avatar a son propre fichier.
- react-three-fiber : appliqué. PerformanceMonitor qui règle le palier de qualité, `compileAsync` sous le loader.
- threejs-fundamentals : appliqué. sRGB, AgX, exposition lue dans ambiance.json. Timer non utilisé : l'horloge est celle de R3F, d'où l'avertissement « THREE.Clock » restant.
- threejs-loaders : appliqué. Un seul KTX2Loader partagé, meshopt, décodeurs servis par le site, worker KTX2 servi en fichier pour la CSP.
- threejs-performance : appliqué. Appels de dessin et mémoire relevés dans le panneau de dev, pause quand l'onglet est caché, pas de temps plafonné.
- web3d-integration-patterns : appliqué. Un moteur par usage : R3F ; Lenis avec ScrollTrigger ; Motion.
- cinematic-gsap-lenis-motion-system : appliqué. Lenis sur le ticker GSAP, `lagSmoothing` réglé puis rétabli à l'arrêt, recalcul après le chargement des polices.
- gsap-core, gsap-timeline, gsap-react, CustomEase : non applicables en phase 04. Aucune animation GSAP (les sections sont des squelettes), et les sauts de chapitre passent par Lenis avec la courbe de la DA. À reprendre en phase 05.
- gsap-scrolltrigger : appliqué. Un déclencheur par chapitre, dans l'ordre. `invalidateOnRefresh` sans objet, faute d'animation.
- gsap-performance : appliqué. Aucune propriété de mise en page animée. Pour le curseur, un amorti indépendant de la fréquence d'images plutôt que quickTo.
- gsap-frameworks, gsap-plugins : appliqués. Plugins enregistrés une fois côté client ; licence « Standard no charge » notée. gsap-utils non utilisé.
- motion-framer, motion : appliqués. LazyMotion strict, `layout` pour la pilule, durée 0 en mouvement réduit. Le toast est en CSS, sans AnimatePresence.
- animation-performance : appliqué. Défilement du loader en CSS (fluide pendant l'analyse des GLB), seulement transform et opacity.
- design-system, ui-styling : appliqués. Jetons reliés à Tailwind par @theme, aucune couleur en dur (vérifié par un test), Tailwind seul.
- fixing-accessibility : appliqué. Noms des boutons à icône, aria-pressed (son, pause), aria-live (email), inert. axe 12/12, Lighthouse 100.
- fixing-metadata : appliqué. Métadonnées par langue, hreflang et canonique par page, noindex sur les prévisualisations. theme-color laissée à la phase 11 : le loader est clair et le site sombre.
- e2e-testing : appliqué. 47 tests Playwright sur le build de production.
- browser-qa : appliqué. CSP, erreurs de page et de console vérifiées dans chaque test ; axe ; Web Vitals par Lighthouse.
- verification-loop : appliqué. Build, types, lint, Vitest, Playwright, budget JS ; aucun console.log dans src/ (seuls les scripts en ligne de commande écrivent dans la console) ; aucun secret.
- git-workflow : appliqué. Aucun commit avant ta validation.
- security-review : appliqué. En-têtes, CSP sans 'unsafe-eval' sur les pages, liens externes en noopener, envoi Vercel en liste blanche.
- documentation-lookup : appliqué. API vérifiées dans le code installé (Lenis `onComplete`, `lagSmoothing`, KTX2Loader, next-intl `hasLocale`).
- react-view-transitions : non applicable (pas de transition entre pages) ; pour /projets en phase 09.

Trouvés par mots-clés
- site-3d-immersif : appliqué. Le chargement fait partie de la scène, la progression est honnête, images fixes de secours.
- build-threejs-scroll-worlds, scroll-world-storytelling, scroll-scrubbed-visual-sequence : appliqués. Un monde persistant ; progression par chapitre déterministe, la même en avant, en arrière et après rechargement.
- horizontal-scroll-scenes : appliqué. L'état se déduit du scroll ; `scroll-behavior: auto`.
- build-awwwards-quality-sites : appliqué. Un seul moteur de scroll, contenu lisible avant la fin des animations, icônes Lucide.
- 3d-web-experience : appliqué. Secours sans WebGL, limite d'erreur, DPR plafonné sur mobile.
- threejs-postprocessing, threejs-asset-pipeline, threejs-textures : appliqués. Ordre des passes vérifié, aucun ré-encodage des modèles, orientation et espace colorimétrique des KTX2 gardés.
- animation-systems, design-motion-principles : appliqués. Retenue ; seules les boucles du brief (égaliseur, point « En cours »).
- composition-patterns : appliqué. Button à variantes explicites, pas de forwardRef.
- web-design-guidelines : pas de passe séparée. La revue est couverte par axe, Lighthouse et le react-reviewer.
- design-taste-frontend : appliqué, sauf ce qui contredit la DA validée (monospace, capitales, numéros, lignes fines), qui passe avant.
- stop-slop : appliqué aux nouveaux textes d'interface.
- locomotive-scroll, scroll-reveal-libraries : principes lus, rien d'installé.

Agents : planner et architect (plan) ; code-reviewer, typescript-reviewer, react-reviewer, security-reviewer, e2e-runner (revues de fin de phase).

## 8. Écarts connus

- Ambre au-dessus de 5 % sur quatre vues de l'intérieur (voir la question 1).
- Accueil et contact : le texte passe sur l'avatar, surtout sur mobile. Mise en page des phases 06 et 10.
- « Passer l'intro » avant l'arrivée d'interior.glb : seul l'extérieur est affiché le temps du chargement.
- Micro-texte de l'entrée vers 45 % de la progression : 3,8:1 mesuré sur les pixels rendus. À reprendre en phase 05.
- TBT de l'accueil mobile, et avertissement « THREE.Clock » de R3F (sans effet).

- Barre d'outils Vercel bloquée par la CSP sur les prévisualisations (voir § 5). Décision de Kerem : la désactiver dans les réglages du projet (liste « À traiter en phase 05 » de `making-of/notes.md`).

## 9. Questions et réponses de Kerem (19/12/2026)

1. **Ambre dans la 3D de l'intérieur.** Les pixels d'ambre pur restent sous 1,34 %. La lumière chaude cuite (« ambre adouci », phase 03) monte à 21–33 % sur compétences et contact.
   Réponse : la règle des 5 % vise l'ambre pur (interface, accents), pas les surfaces éclairées par le feu et la lampe, qui font partie du rendu validé en phase 03. On ne désature pas la cuisson ; on jugera à l'œil à l'étalonnage de la phase 05.
2. **Clé d'interface** `navigation.chapitres` (« Chapitres » / « Chapters »). Réponse : gardée.
3. **Icône provisoire** « KU » (`src/app/icon.svg`). Réponse : gardée jusqu'à la phase 11.
4. **Vercel.** Le compte de Kerem n'a plus d'espace personnel (type « northstar ») : le CLI refuse `--scope krm3z`. Réponse : déployer dans l'équipe `lelon1`, son seul espace Vercel, projet `portfolio`, protection gardée, dépôt GitHub lié seulement au commit final. Fait le 19/12/2026.

## 10. Prévisualisation testée de bout en bout

Suite Playwright lancée contre https://portfolio-2r7p2xffm-lelon1.vercel.app (configuration temporaire hors Git, secret de contournement passé en en-tête, jamais écrit dans un fichier) :
- Première passe : 45 échecs, tous dus à la même erreur de console, la barre Vercel bloquée par la CSP.
- En ignorant les seuls messages de `vercel.live` : 41 réussis, 4 sautés volontairement sur mobile, 6 en échec. Ces 6 tests appellent `window.__portfolio`, qui n'existe que dans les builds de capture (voulu).
- Parcours ajouté pour la prévisualisation, réussi sur ordinateur et sur mobile : loader, « Entrer », 3D prête (`data-3d=oui`, `data-scene=prete`), entrée au début et à mi-course, « Passer l'intro », puis À propos, Compétences, Projets et Contact par la navigation, et passage en anglais.
- Captures vérifiées à l'œil : genèse en fil de fer, cabane dans la neige, intérieur au feu de bois, avatar assis puis au bureau, coucou du contact. Planches : `selection/apercu/planche-ordinateur.webp` et `planche-mobile.webp`.
