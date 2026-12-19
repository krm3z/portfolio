Phase 04 validée par Kerem : le loader, le passage à la 3D, la navigation, FR/EN, la copie de l'email et le son lui conviennent.

1. Écris l'entrée finale dans making-of/notes.md, avec l'URL de prévisualisation et ma décision sur Vercel (projet « portfolio » dans l'équipe lelon1).

2. Ajoute dans notes.md une liste « À traiter en phase 05 » avec ce que j'ai constaté sur la prévisualisation :
   - Écran du PC (COMPÉTENCES) surexposé : surface laiteuse, halo qui mange le graphique. Baisser sa luminosité d'environ la moitié, rapprocher du rendu Blender (0,108 contre 0,34 sur le site), barres du graphique plus claires que le fond, puis régler le bloom à l'œil en comparant avec Blender.
   - Anticrénelage (SMAA) : bords dentelés visibles sur la cheminée, les lunettes et la tête de l'avatar.
   - Fenêtre de la cabane vue de près à l'arrivée : plaque orange plate sans rien d'intérieur. Prévoir des reflets et des indices de l'intérieur.
   - Abat-jour de la lampe : orange uni, sans volume.
   - Caméra de COMPÉTENCES inclinée sur la cheminée : vérifier si c'est voulu.
   - Texte de l'accueil collé au monogramme KU : à régler avec les sections (phases 06 à 10).
   - TBT mobile de l'accueil (1,55 s) : analyse de three.js pendant le loader.
   - Barre d'outils Vercel (vercel.live) bloquée par la CSP sur les prévisualisations : à désactiver dans les réglages du projet.

3. Commit « phase 04 : base du site et loader », puis push sur main.

4. Après le push, lie le dépôt GitHub au projet Vercel « portfolio » pour que chaque push crée une prévisualisation, si tu peux le faire en ligne de commande. Si cela demande que je clique quelque part, donne-moi les clics exacts, un par un.

5. Termine par un rapport de deux lignes : le hash du commit et l'état de la liaison GitHub.
