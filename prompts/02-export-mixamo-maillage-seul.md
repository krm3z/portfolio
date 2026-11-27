Mixamo refuse mixamo-interieur.fbx : « Sorry, unable to map your existing skeleton ». Le FBX contient un squelette (armature ou os), alors que l'Auto-Rigger de Mixamo veut un maillage sans squelette.
Réexporte les deux FBX en maillage seul :
- uniquement l'objet maillage (Object Types : Mesh), aucune armature, aucun os, aucun empty, aucune caméra ni lumière ;
- retire tout modificateur Armature, tous les groupes de sommets liés à des os et toute clé de forme ;
- un seul objet par fichier, transformations appliquées, échelle 1.0, origine aux pieds, face vers -Y, textures intégrées (Path Mode : Copy, Embed Textures) ;
- vérifie en réimportant chaque FBX dans une scène vide qu'il n'y a ni armature ni groupe de sommets.
Donne-moi les nouveaux fichiers quand c'est fait.
Si ma limite d'utilisation risque d'être atteinte : termine la section en cours, enregistre tout sur le disque et écris où tu en es dans making-of/notes.md avant de t'arrêter.
