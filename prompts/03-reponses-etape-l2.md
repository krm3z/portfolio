# Phase 03 · réponses à la fin des étapes L et L2 (16/12/2026)

Validation de L et du test L2. Bon travail, surtout la réparation des coutures et la rigueur des mesures.

DÉCISION SUR L2 : on adopte une version allégée du test, pas la version complète.
- On GARDE : les rochers à maillage fin (textures 512 px sur ordinateur, 256 px sur mobile), les sapins en volume (SAPIN_13 et SAPIN_06), le détail de roche du terrain, la neige.
- Neige : passe la neige à la 1K sur ordinateur aussi (au lieu de 2K). Vérifie avec une mesure de netteté et une comparaison côte à côte que la différence est faible ; si elle est visible, dis-le-moi et propose une valeur intermédiaire. Garde les normales partagées.
- Intérieur : utilise l'atlas de détail en 1K (la version « mobile ») pour l'ordinateur ET le mobile, sans le 2K. Vérifie que la netteté de la pierre reste au moins égale au site validé (1,55 / 1,23 à ACCUEIL ordinateur). Remonte la densité de la bibliothèque à au moins 150 texels par mètre.
- On ABANDONNE : la neige en 2K et l'atlas de détail intérieur en 2K.

NOUVEAUX BUDGETS (je les décide) : modifie la section G de CLAUDE.md :
- ordinateur : exterior.glb ≤ 6 Mo, interior.glb ≤ 3 Mo, total avant l'accueil ≤ 10 Mo ;
- mobile : total avant l'accueil ≤ 8 Mo (inchangé).
Objectif d'après mes estimations : environ 9 Mo sur ordinateur. Donne-moi les poids réels.

Le choix entre les deux versions (ordinateur / mobile) à l'exécution reste pour la phase 05. Conserve les deux variantes dans le projet et documente comment la visionneuse les charge.

ÉTAPE M : refais les captures finales (planches avant / après pour ARRIVÉE, ACCUEIL, COMPÉTENCES, CONTACT, desktop et mobile) avec les modèles adoptés.

ÉTAPE N : relance les tests de la visionneuse, les tests dev/lib, le validateur glTF (0 erreur), scene-verifier (31 ancres à 0 mm) et la vérification des budgets. Mets à jour making-of/notes.md et making-of/credits.md : crédits Poly Haven CC0 (rock_07, rock_09, boulder_01, snow_02, aerial_rocks_02, stacked_stone_wall, american_walnut_veneer, wood_planks_grey), mention de génération par IA (Hunyuan, art. 6.6 des conditions), KTX-Software.

ÉTAPE O : avant le commit, vérifie qu'aucune photo de moi n'est suivie par Git, qu'aucun fichier ne dépasse 50 Mo, que references/stylise-originaux/ est bien ignoré, et que dev/test-l2/ ne part pas dans Git sauf ce qui sert au site. Identité Git noreply 230593522+krm3z@users.noreply.github.com. Commit « phase 03 : scènes 3D », puis push. Termine par un rapport court : poids finaux, résultats des tests, ce qui reste ouvert pour la phase 05. Dans ce rapport, ajoute une liste courte des pistes de réalisme pour la phase 05 (neige : ondulation et lumière rasante ; autres idées que tu vois), avec ton estimation du coût de chacune.

Si la limite de quota t'arrête, termine l'étape en cours et note l'état exact dans making-of/notes.md avant de t'arrêter.
