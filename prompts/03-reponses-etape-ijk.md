# Phase 03 · réponses à la fin des étapes I, J et K (16/12/2026)

Message de validation, mot pour mot.

---

Validation des étapes I–K : bon travail, les deux bugs trouvés (canal rouge du terrain, émission ×5 de la fenêtre) étaient les bons.

Mes réponses à tes 4 décisions :
1. Émission fenêtre : on garde 0,18. Tu mettras ambiance.json à jour en phase 05.
2. Lampe : on garde la correction dans le code (+4,7 %). Pas de re-cuisson.
3. Neige de nuit (55 contre 46) : on laisse, réglage en phase 05.
4. Halo de l'écran : réglé maintenant, voir L.

CHANGEMENT DE CAP : Kerem trouve que l'ensemble n'est pas réaliste. Il dit que c'est bien modélisé mais qu'on voit que ce n'est pas une image réaliste. Il vise « presque photo » pour le décor. On garde l'avatar tel quel pour l'instant. Les causes que je vois : terrain à taches sombres floues, sapins en papier découpé, rochers en camouflage, textures de pierre et de bois plates de près.

ÉTAPE L — corrections rapides, dans cet ordre :

a) Halo de l'écran (COMPÉTENCES, bureau et mobile) : il vient du bloom de la visionneuse, que Blender n'a pas. Garde un bloom photographique discret mais réduis rayon et intensité d'environ un tiers, en même temps que la lueur de la fenêtre. Il ne doit plus inonder la tête de l'avatar ni le mur, et sur mobile le centre de l'écran ne doit plus être cramé. Le graphique doit rester lisible.

b) Chemise : trop claire par rapport à Blender. Baisse-la d'environ 12 à 15 % avec un facteur de couleur dans le code de scène, sans retoucher avatar.glb.

c) Coutures de cuisson : fissures sombres en escalier sur la sphère cuite (planche-sphere) et fines lignes verticales sur le mur de pierre à l'accueil. Vérifie si elles existent sur les vrais objets. Si ce sont de vraies coutures entre îlots UV, corrige-les (marge ou dilatation) et dis-moi ce que tu as trouvé.

d) Vitre vue de l'extérieur (ARRIVÉE) : plaque orange plate. Teste un dégradé vertical dans le matériau de la vitre, plus clair en bas et plus sombre en haut, sans poids ajouté, et garde-le seulement s'il améliore l'image.

ÉTAPE L2 — TEST DE RÉALISME (preuve, pas de refonte) :
Objectif : savoir ce qu'on gagne et ce que ça coûte avant de généraliser. Travaille sur UN petit périmètre :
1. Extérieur, caméra ARRIVÉE : remplace les rochers procéduraux par de vrais rochers scannés Poly Haven (CC0, ajoute les sources et hashes à blender/sources.json). Remplace la texture de neige de la zone proche de la cabane par une vraie neige PBR en 2K avec détail fin. Améliore le sapin le plus visible : plus de volume et de branches, moins de plan découpé.
2. Intérieur, caméra ACCUEIL : remplace le mur de pierre par une vraie texture PBR de pierre 2K, et améliore le bois visible (poutres, étagère).
3. Re-cuis uniquement ce périmètre, avec la même méthode (UASTC, atlas non éclairés, meshopt en dernier).

Rends compte de : poids ajouté en Ko pour chaque GLB, mémoire GPU, nombre de draw calls, temps de cuisson. Propose un budget réaliste avec une version « ordinateur » à 12–15 Mo et une version « mobile » allégée (réduction de résolution des textures), et dis-moi si c'est tenable.

Livrable : une planche avant / après (rendu actuel contre rendu test) pour ARRIVÉE et ACCUEIL, dans making-of/phase-03/etape-l2/, avec le rapport de poids dans making-of/phase-03/etape-l2.md.

ARRÊT : ne fais PAS les étapes M, N, O et ne commite rien. Attends ma validation du test.

Contraintes : validateur glTF à 0 erreur, ancres à 0 mm, identité Git noreply 230593522+krm3z@users.noreply.github.com, jamais de photo de moi dans Git, rien de plus de 50 Mo dans Git.

Si la limite de quota t'arrête, termine l'étape en cours et note l'état exact dans making-of/notes.md avant de t'arrêter.
