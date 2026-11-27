Mixamo renvoie le même message avec le nouveau FBX et avec le zip OBJ. D'après les forums Adobe, ça vient souvent des textures intégrées ou de fichiers que Mixamo ne lit pas comme un FBX standard. Exporte une version de test sans aucune texture ni matériau :
1. mixamo-interieur-nu.obj : le maillage seul, sans fichier .mtl ni texture, UV et normales gardées, triangulé, échelle 1.0, 1,75 m, face vers -Y.
2. mixamo-interieur-nu.fbx : même maillage, sans matériau ni texture intégrée (Path Mode : Auto, Embed Textures décoché), FBX 7.4 binaire, Apply Scalings : FBX All, Forward : -Z, Up : Y, Add Leaf Bones décoché.
Fais la même chose pour l'extérieur. Note que les textures seront réappliquées à l'étape F (les UV ne changent pas).
