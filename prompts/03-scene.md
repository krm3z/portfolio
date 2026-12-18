PHASE 03 — SCÈNE BLENDER : MONTAGNE, CABANE, INTÉRIEUR
Relis CLAUDE.md, design/ambiance.json et blender/avatar-offsets.json. Enregistre ce prompt mot pour mot dans prompts/03-scene.md.
Préalable : Blender ouvert avec le serveur MCP démarré (port 9876). Teste la connexion avant tout.

=====================================================================
1. LIVRABLES
=====================================================================
- blender/scene.blend : deux scènes Blender, EXTERIEUR et INTERIEUR, propres et nommées.
- public/models/exterior.glb (3 Mo maximum) et public/models/interior.glb (3 Mo maximum).
- public/images/entree-still.webp (2400 × 1350), public/images/interieur-still.webp (2400 × 1350), public/images/competences-still.webp (2400 × 1350) : rendus fixes pour les secours (sans WebGL, mouvement réduit) et l'image de partage.
- public/textures/fenetre-vue-interieur.webp et public/textures/fenetre-vue-exterieur.webp (voir 4.4 et 5.6).
- blender/anchors.json : la liste de toutes les ancres avec leurs positions et rotations (en coordonnées glTF, Y vers le haut).
- dev/scene-viewer.html : visionneuse de test autonome.
- making-of/phase-03/ : captures et notes.

=====================================================================
2. SKILLS À LIRE EN ENTIER
=====================================================================
blender-web-pipeline, threejs-asset-pipeline, threejs-lighting, threejs-materials, threejs-textures, threejs-loaders, threejs-geometry, threejs-performance, substance-3d-texturing (règles de matière), 3d-web-experience, build-threejs-scroll-worlds, scroll-world-storytelling, webgl-3d-object, blender-motion-state-inspection (avatar dans la chaise), site-3d-immersif s'il est disponible.
Puis cherche dans .claude/skills avec les mots-clés blender, bake, lightmap, terrain, gltf, instancing, ktx2, texture, et ajoute ce que tu trouves. Agent : planner.

=====================================================================
3. RÈGLES COMMUNES
=====================================================================
- Unités en mètres. Dans Blender, Z vers le haut ; à l'export, Y vers le haut.
- Toutes les matières ont un albédo en niveaux de gris. La seule couleur est l'ambre #F2A33A des matériaux émissifs (EMI_*).
- Pas de modélisation inutile : utilise des assets et textures CC0 de qualité quand ils existent (Poly Haven, ambientCG), désaturés. Jamais d'asset sous licence non commerciale ou douteuse. Note chaque asset et sa licence dans making-of/credits.md.
- Nomme tout : objets en MAJUSCULES (CABANE_MURS, PORTE...), matériaux MAT_*, émissifs EMI_*, ancres ANCHOR_* (des Empties, avec leur orientation).
- Les objets que le site anime restent séparés, avec leur pivot au bon endroit : PORTE (pivot sur la charnière), CHAISE_PIVOT (pivot au centre du pied), ECRAN_DALLE.

=====================================================================
4. EXTÉRIEUR
=====================================================================
4.1 La cabane (origine du monde : pied de la façade, au centre)
- Chalet en rondins horizontaux de 22 cm de diamètre, avec les extrémités des rondins qui dépassent de 25 cm aux angles.
- 5,0 m de large (X) et 4,0 m de profondeur (Y), murs de 2,6 m, toit à deux pans avec le pignon face à la caméra (façade tournée vers -Y), faîte à 4,3 m, débord de toit de 0,5 m.
- Une couche de neige de 35 cm aux bords arrondis sur le toit, et quelques stalactites discrètes.
- Une cheminée en pierre de 0,6 × 0,6 m sur le pan droit (la fumée sera faite dans le code : place ANCHOR_FUMEE en haut).
- Sur la façade : la porte à gauche (0,95 × 2,05 m, en planches, objet PORTE, pivot sur la charnière gauche) et une grande fenêtre à droite (1,4 × 1,1 m, croisillon, objet FENETRE). Un perron de 2 marches devant la porte. Une lanterne à droite de la porte (EMI_LANTERNE).
- Derrière la porte : un plan EMI_PORTE_INTERIEUR, chaud et flou, visible seulement quand la porte s'ouvre.
- Lumière qui s'échappe, en clin d'œil à la référence A6 : un fin liseré émissif autour du cadre de la porte et sous la porte, et quelques fentes très discrètes entre les rondins près de la fenêtre (EMI_JOINTS). Intensité faible : la fenêtre reste la source principale.
4.2 Le terrain
- Un plateau de 120 × 120 m sculpté : la cabane est posée sur un épaulement d'un sommet, le terrain descend vers la droite et vers l'avant, des rochers affleurent. Construis-le avec des bruits et l'addon A.N.T. Landscape, puis réduis-le à environ 40 000 triangles.
- Neige sur les pentes douces, roche sur les pentes de plus de 38 degrés. Bake une texture de 2048 px qui contient l'albédo et l'occlusion ambiante, sans la lumière directe : la lumière changera dans le code avec la tombée du jour.
- Un chemin tassé dans la neige, qui part du premier plan à gauche et monte jusqu'au perron. Exporte-le aussi comme une polyligne PATH_AVATAR (sommets ordonnés) : l'avatar la suivra.
4.3 Le décor lointain
- Trois anneaux de chaînes de montagnes en silhouette, à environ 250, 500 et 900 m, de plus en plus simples (2 000 à 6 000 triangles chacun), sommets enneigés par couleur de sommets. Le brouillard du code fera la profondeur.
- 14 sapins stylisés en 2 variantes (600 triangles chacun, neige sur les branches) et 3 variantes de rochers répétées 12 fois : en instances.
- Pas de ciel modélisé : il sera fait dans le code.
4.4 Les pièces de la genèse (référence A1 à A3)
- CABANE_FILAIRE : une version simplifiée de la cabane réduite à ses arêtes principales (contours des murs, du toit, des rondins simplifiés, cadres de la porte et de la fenêtre), environ 1 500 arêtes, exportée en lignes (option d'export des arêtes isolées).
- CABANE_POINTS : 1 200 points répartis sur ces arêtes, exportés en points (option d'export des sommets isolés). Le nuage de données du début viendra se poser sur ces points.
- public/textures/fenetre-vue-interieur.webp : un rendu flou de l'intérieur vu à travers la fenêtre (bureau, lampe, écran), à plaquer derrière la vitre pour que la fenêtre ne soit jamais un simple rectangle lumineux.
4.5 Ancres extérieures
ANCHOR_PATH_START, ANCHOR_DOOR (où l'avatar s'arrête), ANCHOR_DOOR_LIGHT (où placer la lumière qui sort de la porte), ANCHOR_WINDOW_OUT (la cible de la caméra avant de traverser la vitre), ANCHOR_FUMEE, et des suggestions de caméra : ANCHOR_CAM_GENESE (proche, cabane petite au centre), ANCHOR_CAM_LARGE (plan large sur les montagnes), ANCHOR_CAM_ARRIVEE (l'avatar sur le chemin).

=====================================================================
5. INTÉRIEUR
=====================================================================
5.1 La pièce
- Intérieur de 4,6 × 3,6 m, murs de 2,5 m, plafond qui suit le toit avec des poutres apparentes. Mêmes rondins, en gris.
- La porte et la grande fenêtre sont sur le mur de façade, aux mêmes positions qu'à l'extérieur.
5.2 Le plan (vu de dessus, façade en bas)
- Portemanteau juste à droite de la porte, à l'intérieur (ANCHOR_COAT, où sera posé coat.glb).
- Bureau contre le mur de droite (+X), centré en profondeur. La personne assise regarde le mur de droite : on la voit de profil depuis le centre de la pièce.
- Chaise de bureau pivotante devant le bureau.
- Cheminée en pierre sur le mur du fond, à gauche du centre ; bibliothèque sur le mur du fond, à droite ; tapis en laine sous la zone du bureau.
- La caméra de l'accueil sera près de la fenêtre, à hauteur de visage assis, tournée vers la chaise. Derrière l'avatar, on doit voir la cheminée et la bibliothèque (des reflets ambre dans le fond), et la lueur de l'écran doit tomber sur son côté comme un liseré.
5.3 Le mobilier (style « old money », en gris)
- Bureau en noyer de 1,6 × 0,75 m, plateau à 0,75 m.
- Dessus : un écran de 32 pouces sur un bras (dalle de 0,71 × 0,40 m, objet ECRAN_DALLE, UV de 0 à 1 en 16:9, matériau EMI_ECRAN qui recevra une texture dans le code), un clavier à 0,30 m du bord (reprends les valeurs de avatar-offsets.json), une souris, un carnet, une tasse, une lampe de banquier dont l'abat-jour est EMI_LAMPE.
- Chaise de bureau en cuir capitonné, style Chesterfield : CHAISE_BASE (fixe) et CHAISE_PIVOT (assise et dossier, pivot au centre du pied, rotation autour de l'axe vertical). Hauteur d'assise : celle de avatar-offsets.json. ANCHOR_SEAT est enfant de CHAISE_PIVOT : l'avatar y sera attaché et pivotera avec la chaise.
- Cheminée : feu en plans croisés EMI_FEU (le code l'animera), bûches, pierre.
- Bibliothèque : livres en instances, quelques objets ; un cadre au mur avec un graphique abstrait en noir et blanc ; une branche de sapin dans un vase ; une paire de skis anciens posée contre le mur, si ça reste sobre.
5.4 Matières (albédo en gris)
Rondins #6C6C6A · parquet #5A5A58 · noyer #3C3B3A · cuir #2A2A2B · pierre #7A7B7D · tapis #8F9092 · laiton de la lampe #9C9A95 · livres, divers gris de #3A3B3E à #B7B8B9.
5.5 Lumière et bake
- Sources pour le bake (Cycles) : la lampe (ambre), le feu (ambre, intensité moyenne), l'écran (ambre très pâle), la fenêtre (lumière froide et faible de l'heure bleue, valeurs de design/ambiance.json).
- Objets statiques (murs, sol, plafond, mobilier fixe) : nouvelles UV dédiées (Lightmap Pack), bake Combined en 2048 px avec débruitage, regroupés sur 1 à 3 atlas. Dans le site, ils utiliseront ces textures sans calcul de lumière.
- Objets dynamiques (CHAISE_PIVOT, PORTE, ECRAN_DALLE, feu, avatar) : matériaux normaux, éclairés dans le code par des lumières placées aux ancres ANCHOR_LIGHT_LAMPE, ANCHOR_LIGHT_FEU, ANCHOR_LIGHT_ECRAN, ANCHOR_LIGHT_FENETRE.
- Regroupe les objets statiques par atlas pour descendre sous 40 draw calls pour l'intérieur.
5.6 Vue par la fenêtre
public/textures/fenetre-vue-exterieur.webp : un rendu flou de la neige et des montagnes à l'heure bleue, plaqué derrière la vitre intérieure.
5.7 Ancres intérieures
ANCHOR_DOOR_IN, ANCHOR_COAT, ANCHOR_SEAT, ANCHOR_WALK_DESK (le trajet de la porte à la chaise : 3 ou 4 Empties ordonnés), ANCHOR_LIGHT_*, et des suggestions de caméra : ANCHOR_CAM_ACCUEIL (buste, focale d'environ 85 mm), ANCHOR_CAM_APROPOS (plus proche, avatar dans le tiers gauche), ANCHOR_CAM_COMPETENCES (trois quarts arrière gauche, avatar en entier, environ 35 mm), ANCHOR_CAM_CONTACT (face à l'avatar, environ 50 mm).

=====================================================================
6. EXPORT ET OPTIMISATION
=====================================================================
- exterior.glb : terrain, cabane, PORTE, FENETRE, décor lointain, sapins et rochers en instances (EXT_mesh_gpu_instancing), CABANE_FILAIRE (lignes), CABANE_POINTS (points), PATH_AVATAR, ancres.
- interior.glb : atlas bakés, objets dynamiques, ancres. coat.glb est placé à ANCHOR_COAT dans le code.
- gltf-transform : compression meshopt, textures en KTX2 (UASTC pour les atlas de lumière, ETC1S pour le reste), instance, prune, dedup, puis validate (zéro erreur) et inspect.
- Donne-moi un tableau par fichier : triangles, draw calls estimés, textures (taille, format), poids. Respecte les budgets.
- Génère blender/anchors.json depuis Blender par script.

=====================================================================
7. RENDUS FIXES
=====================================================================
Avec Cycles (ou Eevee si le rendu est équivalent), avec l'ambiance choisie et le grain, sans texte :
- entree-still.webp : plan large à l'heure bleue, la cabane et sa fenêtre ambre, la neige qui tombe, les montagnes dans la brume.
- interieur-still.webp : la composition de l'accueil, avec avatar.glb assis sur la chaise, tourné vers la caméra.
- competences-still.webp : l'avatar au bureau de trois quarts arrière, l'écran allumé.

=====================================================================
8. VISIONNEUSE DE TEST
=====================================================================
dev/scene-viewer.html (three.js par importmap, version épinglée, servi avec npx serve) :
- bascule extérieur / intérieur ;
- un curseur « tombée du jour » qui va de l'état jour à l'état heure bleue de design/ambiance.json (ciel en dégradé, couleur et densité du brouillard, lumière ambiante, intensité de la fenêtre et de la lanterne) ;
- les ancres affichées et nommées, avec un bouton par ancre de caméra ;
- l'avatar assis à ANCHOR_SEAT, la chaise qui pivote avec un curseur ;
- un bloom simple sur les émissifs, les images par seconde et les draw calls.

=====================================================================
9. VÉRIFICATION
=====================================================================
- Captures depuis chaque ancre de caméra, à 1440 × 900 et 390 × 844, dans making-of/phase-03/.
- Compare-les aux descriptions A1 à A5 de CLAUDE.md et au storyboard de design/direction-artistique.html. Écris les écarts. Questions à te poser : la scène est-elle vraiment monochrome ? L'ambre ne vient-il que des sources de lumière ? Les montagnes lointaines se perdent-elles dans la brume ? La cabane paraît-elle chaleureuse et habitée ? Le cadre de l'accueil est-il beau même sans texte ?
- Jusqu'à 5 tours de correction.

=====================================================================
10. LIVRAISON
=====================================================================
Montre-moi : les captures depuis chaque ancre, les 3 rendus fixes, les tableaux de poids, la liste des assets et de leurs licences, la liste des skills avec ce que tu en as appliqué. Attends ma validation, puis écris l'entrée dans making-of/notes.md et fais le commit « phase 03 : scènes 3D ».
