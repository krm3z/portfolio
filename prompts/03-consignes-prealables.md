Avant le prompt de la phase 03, des décisions validées depuis son écriture, qui l'emportent sur le prompt (elles sont aussi dans CLAUDE.md) :

1. LA CABANE EST UN A-FRAME (validé en phase 01, voir design/ et la page de direction artistique), pas un chalet à deux pans. Adapte 4.1, 5.1 et 5.2 :
- toit très pentu qui descend presque jusqu'au sol et retient la neige, en planches ou bardeaux gris, petite cheminée ;
- grande façade triangulaire vitrée face à la caméra (-Y), avec ses montants et traverses, la porte intégrée en bas de cette façade (PORTE, pivot sur la charnière) et un perron ;
- c'est par cette façade vitrée qu'on voit l'intérieur et l'avatar assis : place le bureau à l'intérieur, près de la vitre, de façon que, vu de l'extérieur, on aperçoive l'avatar à son bureau dans la lumière ambre, et que la caméra de l'accueil, près de la vitre, le voie de face en buste ;
- garde les autres éléments du prompt (cheminée intérieure, bibliothèque, portemanteau, tapis, lanterne, liserés de lumière discrets, fenêtre comme source principale), en les plaçant de façon logique dans un A-frame. Les murs latéraux sont les pans du toit : n'y appuie pas de meuble haut.
Propose-moi le plan au sol et une vue de la silhouette avant de modéliser le détail.

2. AMBIANCE : l'ambiance finale est « Nuit tombée » (design/ambiance.json, choisi). L'heure bleue n'est qu'une étape de la tombée de la nuit. Partout où le prompt dit « heure bleue » pour l'état final (bake de la fenêtre, fenetre-vue-exterieur.webp, entree-still.webp), utilise Nuit tombée. Le curseur de la visionneuse va de jour à heure bleue puis à nuit tombée.

3. MOBILIER (validé en phase 02, blender/avatar-offsets.json, assise.mobilier_valide) : assise 0,315 m, plateau 0,655 m, dessus du clavier 0,705 m, bord du bureau à 0,45 m devant le centre de l'assise, clavier à 0,117 m du bord. Ces valeurs remplacent 0,48 / 0,75 / 0,30 du prompt. Garde un bureau de 1,6 m de large et une chaise aux proportions cohérentes avec cette assise.

4. AVATAR : public/models/avatar.glb (9 clips, dont sitIdle, typing, waveSeated), avatar-coat.glb, coat.glb. La marche fait 1,22 m/s, à prendre en compte pour la longueur de PATH_AVATAR.

Si ma limite d'utilisation risque d'être atteinte : termine la section en cours, enregistre tout sur le disque et écris où tu en es dans making-of/notes.md avant de t'arrêter.
