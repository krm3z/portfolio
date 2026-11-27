PHASE 02 — AVATAR
Relis CLAUDE.md. Enregistre ce prompt mot pour mot dans prompts/02-avatar.md.

=====================================================================
0. PRÉALABLES (VÉRIFIE AVANT TOUT)
=====================================================================
- Blender est ouvert sur mon PC avec l'addon MCP et son serveur démarré (port 9876). Teste la connexion en lisant bpy.app.version_string. Si ça échoue, dis-moi exactement quoi cliquer dans Blender, puis attends.
- Ma taille : 175 cm (c'est la hauteur de l'avatar).
- Vérifie references/photos/ : 6 photos du visage (face, trois quarts gauche, trois quarts droit, profil gauche, profil droit, face avec léger sourire) et 4 photos du corps (face, dos, profil, assis de profil). S'il en manque, liste-les et attends.

=====================================================================
1. LIVRABLES
=====================================================================
- public/models/avatar.glb : moi sans manteau, pour l'intérieur. Clips : walk (sur place), idle, wave, standToSit, sitIdle, typing. 3 Mo maximum.
- public/models/avatar-coat.glb : moi avec le manteau long, pour l'extérieur (vu de loin). Clips : walk (sur place), idle. 1,5 Mo maximum.
- public/models/coat.glb : le manteau seul sur un cintre, statique, pour le portemanteau. 300 Ko maximum.
- blender/avatar.blend (source propre et nommée), blender/avatar-offsets.json, blender/renders/.
- public/images/avatar-poster.webp : rendu fixe pour les secours et l'image de partage.
- dev/avatar-viewer.html : visionneuse de test autonome.

=====================================================================
2. SKILLS À LIRE EN ENTIER
=====================================================================
blender-web-pipeline, blender-motion-state-inspection, threejs-asset-pipeline, threejs-loaders, threejs-animation, threejs-materials, threejs-lighting, threejs-fundamentals, 3d-web-experience, substance-3d-texturing (pour les règles de matière, sans utiliser Substance), webgl-3d-object (lecture), image, site-3d-immersif s'il est disponible.
Puis cherche dans .claude/skills avec les mots-clés avatar, character, rig, mixamo, gltf, animation, retarget, blender, et ajoute ce que tu trouves. Agent : planner pour le plan.

=====================================================================
3. DIRECTION DE L'AVATAR
=====================================================================
Style : une figurine stylisée en argile. Proportions réalistes légèrement stylisées (tête 8 à 10 % plus grande, mains simplifiées acceptées), surfaces lisses, aucune texture photo visible. La ressemblance passe par la coupe de cheveux, la barbe, les lunettes, la forme du visage, les sourcils, le nez, les oreilles et la silhouette. D'après mes photos : cheveux brun foncé, épais et ondulés, avec du volume sur le dessus et une mèche avant qui retombe en rideau ; côtés et nuque en dégradé court ; sourcils épais et droits ; barbe courte de quelques jours et fine moustache ; lunettes à monture fine en métal, noire et dorée, à double pont.
Monochrome, mais plusieurs gris (valeurs cibles) :
  peau #C9C6C0 · chemise #E4E3DF · pantalon #2E2F32 · cheveux, sourcils, barbe #2B2C2F · chaussures et ceinture #1E1F21 · bracelet de montre #2A2B2E · boîtier de montre #A9ABAE · iris #1A1B1D · manteau #3A3B3E
Matière : rugosité 0.55 à 0.7 ; la chemise un peu plus lisse (0.45) pour son aspect satiné, sans brillance, si un masque le permet ; pas de métal, sauf la montre et les lunettes (metalness 0.6, roughness 0.35).
Tenue « old money » : chemise blanche unie, coupe oversize (épaules légèrement tombantes, manches longues amples), dans un tissu fluide au léger aspect satiné sans être du satin brillant (viscose ou lyocell, par exemple), col ouvert, rentrée souplement et un peu blousante dans un pantalon de costume noir à pinces, coupe droite. La chemise tombe librement et ne colle jamais au corps ; ceinture en cuir fine ; mocassins en cuir noir ; montre classique au poignet gauche. À l'extérieur, en plus : un manteau long en laine anthracite, jusqu'aux genoux, col tailleur, porté ouvert sur le devant (la chemise et le pantalon visibles).
Pose de départ : A-pose (bras à 30 à 45 degrés du corps), jambes légèrement écartées, regard droit, bouche fermée, expression neutre et sympathique.
Lunettes : elles font partie de ma ressemblance. Les outils image vers 3D transforment mal les montures fines : le personnage est donc généré sans lunettes (étapes B et C), puis tu les modélises à part dans Blender (D10).

=====================================================================
4. ÉTAPE A (TOI) — PRÉPARER MES PHOTOS
=====================================================================
- Contrôle chaque photo (netteté, lumière uniforme, cadrage). Liste celles à refaire et pourquoi.
- Détoure-les (rembg, installé avec pip), recadre, mets-les sur un fond gris clair #D9D9D9, égalise l'exposition, en 1024 × 1024. Enregistre dans references/photos/prepared/.
- Fais une planche contact (references/photos/prepared/planche.png).

=====================================================================
5. ÉTAPE B (TOI, PUIS MOI) — IMAGES STYLISÉES : LA CLÉ DE LA RESSEMBLANCE
=====================================================================
Explique-moi en 3 lignes pourquoi : les outils photo vers 3D donnent un bien meilleur résultat à partir d'une image propre du personnage, en pied, sur fond uni, sous plusieurs angles cohérents, qu'à partir de photos.
Sur mes photos, je ne porte pas la tenue old money, et mon t-shirt colle au corps : il me fait paraître plus large que je ne le suis. Les prompts doivent garder mon visage, ma coupe de cheveux et ma carrure réelle (1,75 m), sans reproduire l'effet moulant du t-shirt, et remplacer mes vêtements par la tenue décrite à la section 3, avec une chemise oversize qui tombe librement. Les images B1 et B2 montrent le personnage sans lunettes (voir section 3). Ajoute un prompt B0 : un portrait en buste, de face et de trois quarts, en figurine stylisée façon argile, avec mes lunettes ; il sert à valider la ressemblance du visage et de modèle pour les lunettes. Écris-moi ensuite trois prompts d'image prêts à copier, en anglais, adaptés à ce que tu vois sur mes photos (couleur et coupe des cheveux, barbe, lunettes, carrure) :
B1, personnage intérieur : une planche de personnage en 4 vues (face, profil gauche, dos, profil droit), le même personnage en pied, en A-pose, en figurine 3D stylisée façon argile, lumière de studio douce, fond gris clair uni sans ombre portée, la tenue old money décrite à la section 3, la montre au poignet gauche, une expression neutre et sympathique, un visage très fidèle aux photos jointes, sans lunettes, sans texte, sans logo, sans autre accessoire.
B2, personnage extérieur : la même planche, avec en plus le manteau long en laine anthracite ouvert sur le devant.
B3, manteau seul : le manteau long en laine anthracite sur un cintre en bois, vue de face, fond uni, comme une photo produit.
Ajoute pour B1 et B2 une version « une seule vue » (front view only, back view only, left side view only, right side view only) pour les générateurs qui ne savent pas faire de planche, avec « same character as the reference image ».
Ce que je fais : je génère ces images avec un générateur gratuit (ChatGPT, Gemini ou autre), en joignant 2 ou 3 de mes photos préparées. Je recommence jusqu'à ce que ça me ressemble, puis je dépose les images dans references/stylise/ : interieur-face.png, interieur-gauche.png, interieur-dos.png, interieur-droite.png, exterieur-face.png, exterieur-gauche.png, exterieur-dos.png, exterieur-droite.png, manteau.png, portrait-lunettes.png.
Ce que tu fais ensuite : tu vérifies la cohérence entre les vues (mêmes proportions, mêmes vêtements, même coupe, même hauteur des épaules et de la taille). Toute différence entre les vues deviendra un défaut en 3D : liste-les et dis-moi quelles images refaire avant de passer à l'étape C.

=====================================================================
6. ÉTAPE C (MOI) — IMAGES VERS 3D
=====================================================================
Donne-moi ces instructions pas à pas, avec les réglages :
- Outil conseillé : Hunyuan3D, en version multi-vues (face, gauche, dos, droite), sur le site officiel de Tencent ou sur sa démo Hugging Face. Autres possibilités : Tripo ou Meshy (offres gratuites limitées).
- Avant d'envoyer quoi que ce soit : je vérifie si l'offre gratuite rend les modèles publics. Si c'est le cas, je n'envoie que les images stylisées, jamais mes photos.
- Réglages : géométrie de la plus haute qualité disponible, texture activée (tu la convertiras en gris), export en GLB.
- 2 ou 3 essais par modèle. Je dépose tout dans blender/source/ : avatar-interieur-v1.glb, avatar-interieur-v2.glb, avatar-exterieur-v1.glb, manteau-v1.glb, etc.
Ensuite, tu importes tous les essais dans Blender, tu fais des rendus des 4 angles côte à côte et tu me recommandes le meilleur de chaque modèle.

=====================================================================
7. ÉTAPE D (TOI, DANS BLENDER) — NETTOYAGE ET MATIÈRE
=====================================================================
D1. Importe les essais retenus dans blender/avatar.blend (collection SRC).
D2. Échelle et orientation : hauteur = ma taille, pieds à Z = 0, centré en X et Y, face vers -Y, transformations appliquées.
D3. Nettoyage : supprime les morceaux détachés (moins de 0,5 % des sommets), fusionne les sommets proches (0,0001 m), recalcule les normales, comble les trous (sous les pieds notamment).
D4. Maillage : remesh voxel (4 à 6 mm) pour un maillage étanche, puis decimate vers 22 000 à 28 000 triangles pour avatar.glb (garde le visage plus dense, avec un groupe de sommets protégé si possible), 8 000 à 12 000 pour avatar-coat.glb, 3 000 à 5 000 pour coat.glb. Lissage : shade smooth et modificateur Weighted Normal.
D5. Texture en gris : récupère la texture couleur générée et convertis-la en niveaux de gris avec un script Python (Pillow et numpy) : désaturation, courbe pour retomber sur les valeurs de la section 3, léger flou de 1 à 2 px pour l'effet argile, nettoyage des taches sur la peau. Rebake-la sur le maillage décimé (nouvelles UV en Smart UV Project) : 1024 px pour avatar.glb, 512 px pour les deux autres.
D6. Occlusion ambiante : bake AO (Cycles, 128 échantillons, distance 0,1 m), multipliée dans la texture de base, pour donner du volume aux plis, aux aisselles et au col.
D7. Matériau MAT_ARGILE : Principled BSDF, couleur = texture grise avec l'AO, rugosité 0.6, spéculaire 0.3.
D8. Contrôle : rendus Eevee 1024 × 1024 de face, de trois quarts, de profil et de dos, avec un éclairage de studio gris et un liseré ambre (lumière rectangulaire ambre derrière à gauche), dans blender/renders/. Compare-les aux photos et note sur 5 : cheveux, visage, barbe, lunettes, silhouette, tenue.
D9. Export pour Mixamo : FBX (transformations appliquées, échelle 1.0, textures intégrées) dans blender/export/mixamo-interieur.fbx et mixamo-exterieur.fbx.
D10. Lunettes : modélise-les à part, d'après mes photos et l'image B0 : monture rectangulaire fine en métal, double pont (une barre au-dessus du pont), plaquettes de nez, branches fines ; cercles foncés #2A2B2E, pont et branches en métal clair #A9ABAE (metalness 0.6, roughness 0.35) ; verres transparents très légers (opacité 0,1, petit reflet, sans réfraction, trop coûteuse sur le web). 1 500 triangles maximum, et une version simplifiée de 500 triangles pour avatar-coat.glb. Ajuste-les sur le nez et les oreilles, avec un contrôle de face et de profil. Ne les mets pas dans l'export Mixamo : tu les attaches à l'os de la tête après le rig (F1).

=====================================================================
8. ÉTAPE E (MOI) — MIXAMO
=====================================================================
Donne-moi ces étapes, avec les réglages exacts :
1. Sur mixamo.com (compte Adobe gratuit) : Upload character avec mixamo-interieur.fbx. Je place les marqueurs : menton, poignets, coudes, genoux, aine. Squelette « Standard » si les mains sont nettes, sinon « No fingers ».
2. Je télécharge le personnage riggué : FBX Binary, T-pose, With Skin.
3. Je télécharge chaque animation en FBX Binary, Without Skin, 30 images par seconde, sans réduction d'images clés : une respiration au repos (Breathing Idle ou équivalent), un coucou (Waving), le passage debout à assis (Stand To Sit), assis au repos (Sitting Idle), taper au clavier (Typing), marcher (Walking, case In Place cochée). Je choisis les versions les plus naturelles, sans exagération. Si l'option Character Arm-Space existe, je l'ajuste pour que les bras ne traversent pas le corps.
4. Même chose pour mixamo-exterieur.fbx : personnage riggué, puis Walking (case In Place cochée) et une respiration au repos.
5. Je dépose tout dans blender/mixamo/.
Si Mixamo n'est plus disponible, tu passes par Rigify dans Blender et tu me préviens que ce sera plus long.

=====================================================================
9. ÉTAPE F (TOI) — ANIMATIONS, CONTRÔLES ET EXPORT
=====================================================================
F1. Importe les FBX riggués et les animations. Une seule armature par personnage ; renomme les actions : idle, wave, standToSit, sitIdle, typing, walk. Attache les lunettes (D10) à l'os de la tête des deux avatars, et vérifie qu'elles suivent la tête dans tous les clips, sans traverser le visage.
F2. Contrôles avec le skill blender-motion-state-inspection : face vers -Y ; pieds au sol au repos ; aucun glissement ; mains qui ne traversent pas le corps ; walk qui boucle parfaitement (première et dernière image identiques) ; échelle des os à 1.0.
F3. Position assise : crée dans avatar.blend une chaise de test (assise à 0,48 m) et un bureau (plateau à 0,75 m, clavier à 0,76 m de haut et à 0,30 m du bord). Vérifie sitIdle et typing : assis sur l'assise, mains sur le clavier. Corrige par un décalage de la racine et note toutes les valeurs dans blender/avatar-offsets.json (hauteur d'assise, décalage de racine, distance au clavier). Les phases 03 et 07 s'en serviront.
F4. Coucou assis : l'accueil montre le coucou en position assise. Crée une action waveSeated qui ne garde que les os du bras droit de wave (épaule, bras, avant-bras, main et doigts), à jouer par-dessus sitIdle. Fais un rendu de test pour vérifier que c'est naturel.
F5. Os pour le suivi de la souris : relève les noms exacts après import (cou, tête, haut du dos, par exemple mixamorig:Neck, mixamorig:Head, mixamorig:Spine2) et note-les dans avatar-offsets.json.
F6. Export glTF binaire : axe +Y vers le haut, modificateurs appliqués, skinning activé, chaque action exportée comme un clip séparé, échantillonnage à 30 images par seconde, optimisation de la taille des animations, pas de morph targets. Fichiers : avatar.glb, avatar-coat.glb, coat.glb (statique, sans armature).
F7. Optimisation avec gltf-transform : compression meshopt, textures en WebP (1024 px pour avatar.glb, 512 px pour les autres), prune et dedup. Puis gltf-transform inspect et validate : zéro erreur. Donne-moi un tableau : triangles, nombre d'os, clips et leur durée, textures, poids. Respecte les budgets de la section 1.
F8. Rendu fixe public/images/avatar-poster.webp (1600 × 1000) : moi assis, en buste, de trois quarts, liseré ambre, fond --night.

=====================================================================
10. ÉTAPE G (TOI) — VISIONNEUSE DE TEST
=====================================================================
dev/avatar-viewer.html, servi en local avec npx serve : three.js chargé par importmap depuis un CDN, avec une version épinglée. Fond --night ; lumière hémisphérique faible, lumière principale douce, lumière rectangulaire ambre derrière à gauche pour le liseré. Un bouton par clip. Un interrupteur « suivi de la souris » : rotation répartie entre le cou (40 %) et la tête (60 %), 35 degrés maximum à gauche et à droite, 20 degrés en haut et en bas, mouvement amorti. Affiche les images par seconde et le nombre de triangles.
Captures dans making-of/phase-02/ : 8 angles (tous les 45 degrés) et une vidéo de 10 s par clip.

=====================================================================
11. LIVRAISON
=====================================================================
Montre-moi : mes photos et l'avatar côte à côte sous les mêmes angles, les notes de ressemblance, le tableau des budgets, les captures et les vidéos, la liste des skills avec ce que tu en as appliqué. Si le visage obtient moins de 4 sur 5, propose de refaire l'étape B plutôt que de retoucher la 3D. Attends ma validation, puis écris l'entrée de la phase dans making-of/notes.md et fais le commit « phase 02 : avatar ». Les fichiers .blend lourds restent hors de Git si un fichier dépasse 50 Mo (dis-le-moi).
