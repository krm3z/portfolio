ÉTAPE C TERMINÉE — RÉSULTATS ET SUITE (ARRÊT V1)

1. FICHIERS (blender/source/, 70 à 80 Mo chacun : vérifie que blender/source/ est bien dans .gitignore avant tout commit)
| Fichier | Vues envoyées | Faces | Mon constat |
|---|---|---|---|
| avatar-interieur-v1.glb | face, gauche, dos | 1 500 000 | Bon : bras séparés, pas de second visage, mains entières. Points blancs parasites sur le pantalon (texture). |
| avatar-interieur-v2.glb | face, gauche, dos + droite miroir | 1 500 000 | Bon aussi, pantalon plus propre que v1. |
| avatar-exterieur-v1.glb | exterieur face, gauche, dos | 1 500 000 | Corps et manteau ouvert bons. Nez trop long et bulbeux de profil, traits parasites autour des yeux sur la texture. |
| avatar-exterieur-v2.glb | idem + droite miroir | 1 499 954 | Mieux que v1, mais le nez reste trop gros de profil. Iris bleutés (sans importance, tout passe en gris). |
| manteau-v1.glb | manteau.png seul (Single Image) | 1 500 002 | Bon : col tailleur, boutons, poches, dos propre, cintre inclus. Un peu plat de profil, normal sur cintre. Pas de v2. |

2. CE QUE TU FAIS
- Importe les essais un par un (1,5 M de faces chacun : surveille la mémoire, et ne garde pas les maillages bruts complets dans avatar.blend si ça l'alourdit trop).
- Pour chaque essai : planche des 4 angles (face, trois quarts, profil, dos) côte à côte avec la vue stylisée correspondante, plus un gros plan du visage.
- Contrôle et note : ressemblance du visage, nez, mains et doigts (soudés ou non), écart bras-torse, aisselles, maillage étanche ou non, défauts de texture.
- Pour l'extérieur, vérifie en plus que les bras ne sont pas soudés au manteau (ces vues n'avaient pas été retouchées).
- Recommande le meilleur essai de chaque modèle, avec tes raisons.

3. LE NEZ DE L'AVATAR EXTÉRIEUR
La cause est dans l'image source : exterieur-gauche.png a déjà un nez plus gros que interieur-gauche.png. Régénérer ne corrigera donc rien.
Ma proposition : greffer la tête de l'avatar intérieur retenu sur le corps extérieur, avec la jointure au cou cachée par le col de la chemise et du manteau.
Compare avec une correction du nez par sculpture. Donne-moi le pour et le contre de chaque solution, puis ta recommandation. Ne lance rien avant mon accord.

4. TEXTURES
Les points blancs du pantalon et les traits autour des yeux sont des défauts de texture : traite-les au passage en gris (D5), pas maintenant.

5. POUR LE MAKING-OF (à noter dans making-of/notes.md)
- Outil : Tencent HY 3D Global (hy3d.tencent.ai), modèle 3DGeneration-V3.1, 1,5 M de faces, rendu PBR, export GLB.
- Offre gratuite : 5 générations par jour, toutes utilisées le 08/11/2026. File d'attente de 10 à 30 minutes par génération.
- Seules les vues stylisées ont été envoyées, jamais mes photos.
- Conditions lues (Terms of Service du 06/02/2026, Privacy Policy du 27/12/2025) :
  - usage autorisé depuis la France ;
  - pas d'entraînement sur le contenu non public, sauf les retours (like, dislike, share), que je n'ai pas utilisés (art. 6.9) ;
  - les modèles générés m'appartiennent (art. 6.3) ;
  - obligation d'indiquer que le contenu est généré par IA en cas de publication (art. 6.6) : à ajouter dans le making-of et dans les crédits du site (« avatar généré par IA avec Tencent HY 3D, à partir d'images IA, puis retravaillé dans Blender ») ;
  - marquage IA possible, visible ou invisible (art. 6.7) : regarde s'il y en a un de visible dans les textures et note-le. Ne cherche pas à retirer un marquage.
  - images envoyées gardées 1 mois, modèles 1 an sauf suppression ; serveurs à Singapour et Tokyo.
- Je supprimerai les essais sur le site une fois ton choix validé.

6. ARRÊT V1
Montre-moi les planches, tes notes, ta recommandation pour chaque modèle et ton avis sur le nez. Attends ma validation avant l'étape D.

Si ma limite d'utilisation risque d'être atteinte : termine la section en cours, enregistre tout sur le disque et écris où tu en es dans making-of/notes.md avant de t'arrêter.
