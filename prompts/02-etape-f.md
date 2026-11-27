AVANT DE COMMENCER : mon quota se réinitialise à 1 h. N'utilise aucun outil sauf celui-ci jusqu'à 1 h 05 : recommence jusqu'à ce qu'il soit 1 h 05 ou plus. Ne lis aucun fichier, ne réfléchis pas à la suite et n'écris rien pendant l'attente. À 1 h 05, commence le travail ci-dessous.

Mixamo terminé. L'auto-rig a fonctionné avec mixamo-interieur-nu.obj et mixamo-exterieur-nu.obj, en Standard Skeleton (65), avec doigts (et non No Fingers). Les 12 fichiers sont dans C:\dev\portfolio\blender\mixamo\ :
- interieur-perso.fbx (FBX Binary, T-pose, With Skin)
- interieur-idle.fbx (Breathing Idle : Sway 15, Breathing 40, Overdrive 40)
- interieur-wave.fbx (Waving, bras droit, main ouverte : Energy 24, Overdrive 40, Arm-Space 69)
- interieur-standToSit.fbx (Stand To Sit : Overdrive 33, Arm-Space 66)
- interieur-sitIdle.fbx (Sitting Idle, mains sur les genoux, même pose que la fin de standToSit : Overdrive 27)
- interieur-typing.fbx (Typing : Overdrive 57, Arm-Space 61)
- interieur-sitToType.fbx et interieur-typeToSit.fbx (transitions bonus, pour passer de sitIdle à typing et inversement dans la section Compétences)
- interieur-walking.fbx (Walking, In Place) : c'est le clip walk, renomme l'action en walk
- exterieur-perso.fbx, exterieur-walk.fbx (In Place), exterieur-idle.fbx
Toutes les animations : FBX Binary, Without Skin, 30 i/s, Keyframe Reduction none.
Pas de coucou assis sur Mixamo : fabrique waveSeated à partir de wave (bras droit et doigts seulement, par-dessus sitIdle), comme prévu en F4.

Lance l'étape F complète :
1. Import, une armature par avatar, actions nommées idle, wave, standToSit, sitIdle, typing, sitToType, typeToSit, walk (+ waveSeated). Ajoute sitToType et typeToSit à la liste des clips dans le plan et dans avatar-offsets.json.
2. Réapplique les textures grises (les OBJ envoyés à Mixamo étaient nus ; les UV n'ont pas changé).
3. Lunettes attachées à l'os de la tête, montre au poignet gauche, vérifiées dans tous les clips.
4. Contrôles F2 (pieds au sol, pas de glissement, mains qui ne traversent pas le corps, walk qui boucle) et F3 (chaise à 0,48 m, bureau à 0,75 m, mains sur le clavier dans typing, doigts au-dessus des touches), offsets notés dans avatar-offsets.json.
5. Os pour le suivi de la souris (F5), export GLB (F6), optimisation gltf-transform (F7) avec le tableau des budgets, poster (F8), puis la visionneuse dev/avatar-viewer.html (étape G) et les captures.
6. Ensuite, livraison (section 11) et arrêt : j'attends de valider avant le commit « phase 02 : avatar ». Les fichiers bruts de blender/mixamo/ restent hors de Git.
Je dors pendant ce travail : ne me pose aucune question en cours de route. Pour chaque décision, prends l'option la plus prudente, note-la dans making-of/notes.md, et je validerai à la livraison.
Si ma limite d'utilisation risque d'être atteinte : termine la section en cours, enregistre tout sur le disque et écris où tu en es dans making-of/notes.md avant de t'arrêter.
