# Phase 02 · essais image vers 3D (étape C) et arrêt V1

> 08/11/2026 · Génération : Kerem · Analyse : Claude (`scripts/avatar/blender/essais.py`, `scripts/avatar/planches-essais.py`)
> Planches de l'avatar seul : `making-of/phase-02/essais/*.webp`. Planches avec les vues stylisées et gros plans : `making-of/phase-02/brut/essais/` (hors Git).

## Outil et conditions

- Tencent HY 3D Global (`hy3d.tencent.ai`), modèle 3DGeneration-V3.1, 1,5 million de faces, rendu PBR, export GLB.
- Offre gratuite : 5 générations par jour, toutes utilisées le 08/11/2026 ; file d'attente de 10 à 30 minutes par génération.
- Envoyé : les vues stylisées préparées (`references/stylise-prepare/`), jamais les photos.
- Conditions lues par Kerem (Terms of Service du 06/02/2026, Privacy Policy du 27/12/2025) : usage autorisé depuis la France ; pas d'entraînement sur le contenu non public, sauf les retours (like, dislike, share), non utilisés (art. 6.9) ; modèles générés à Kerem (art. 6.3) ; contenu généré par IA à signaler en cas de publication (art. 6.6) ; marquage IA possible, visible ou invisible (art. 6.7) ; images gardées 1 mois, modèles 1 an sauf suppression ; serveurs à Singapour et Tokyo.
- Mention à publier (art. 6.6), à ajouter au making-of et aux crédits du site avec l'accord de Kerem : « avatar généré par IA avec Tencent HY 3D, à partir d'images IA, puis retravaillé dans Blender ».
- Marquage (art. 6.7) : aucun marquage visible trouvé, ni dans les métadonnées des GLB (seul champ : « Khronos glTF Blender I/O v4.0.43 »), ni dans les textures, ni sur les rendus. Un marquage invisible reste possible ; on n'y touche pas.

## Ce que contiennent les essais

Chaque GLB : une seule pièce, un matériau PBR, trois textures de 4096 px (couleur, normales, rugosité et métal), extension KHR_materials_specular. Les textures sont découpées en centaines de petits morceaux, avec des bords pointillés : il faudra de nouvelles UV et un nouveau bake (D5), comme prévu.

## Mesures (avatar ramené à 1,75 m, pieds à Z = 0)

| Essai | Maillage | Bras et torse | Nez de profil (surface, avancée, longueur) |
|---|---|---|---|
| intérieur v1 | étanche, 1 morceau, 1,5 M triangles | séparés sous 1,10 m ; 6 à 10 cm d'écart à 1,00–1,05 m | **14,0 cm²**, 3,1 cm, 9,6 cm |
| intérieur v2 | étanche, 1 morceau | séparés sous 1,10 m ; 3,8 à 3,9 cm à 1,085 m | 18,7 cm², 3,9 cm, 9,6 cm |
| extérieur v1 | étanche, 1 morceau | manches soudées au manteau de l'aisselle à ~1,05 m (écart ≤ 2 mm plus bas) | 22,9 cm², 4,0 cm, 10,2 cm |
| extérieur v2 | étanche, 1 morceau | idem (soudées jusqu'à ~1,05 m) | 19,5 cm², 3,7 cm, 9,8 cm |
| manteau v1 | étanche, 1 morceau, 1,5 M triangles | sans objet | sans objet |

- Nez : surface du profil qui dépasse de la droite entre la racine du nez et sa base (`taille_nez`). Le nez de l'extérieur v1 est 64 % plus volumineux que celui de l'intérieur v1, celui de l'extérieur v2 40 %.
- Têtes et cous presque identiques dans les quatre essais : cou à 1,482–1,488 m, 14,1 à 15,0 cm de large ; tête de 22,2 à 22,4 cm de large (cheveux compris).
- Mains : les quatre essais ont des mains en moufle (pouce séparé, quatre doigts soudés). Squelette Mixamo « No Fingers » à prévoir.
- Montre : absente de l'intérieur (vues retouchées) ; bosse au poignet gauche sur l'extérieur (vues d'origine), à lisser.

## Notes sur 5 (provisoires : la ressemblance finale se juge en V2, en gris et avec les lunettes)

| Critère | intérieur v1 | intérieur v2 | extérieur v1 | extérieur v2 |
|---|---|---|---|---|
| Visage, de face | 3,5 | 3 | 2,5 | 3 |
| Nez, de profil | 4 | 3 | 2 | 2,5 |
| Cheveux | 4 | 4 | 4 | 3,5 (mèches pointues à l'arrière) |
| Mains | 3 (moufles) | 3 | 3 | 3 |
| Bras et aisselles | 4 | 4 | 2 (soudés au manteau) | 2 |
| Maillage | 5 | 5 | 5 | 5 |
| Texture d'origine | 3 (points blancs sur le pantalon) | 4 | 2 (traits autour des yeux) | 3 (iris bleutés) |

Les quatre visages 3D sont un peu plus étroits et plus longs que le visage stylisé, plus rond. À surveiller en V2.

## Recommandations

- **Intérieur : v1.** Le nez le plus proche de la vue stylisée (14,0 cm² contre 18,7), des bras nettement séparés, un maillage propre. Les défauts de sa texture disparaissent au passage en gris.
- **Extérieur : v2 pour le corps.** Corps et manteau équivalents à v1, mais visage plus propre. Le nez ne compte pas si l'on greffe la tête de l'intérieur. Les bras soudés au manteau posent une question à part (voir ci-dessous).
- **Manteau : v1.** Col tailleur, boutons, poches, dos propre, cintre compris ; plat de profil, ce qui est normal sur un cintre.

## Le nez de l'extérieur : greffe ou sculpture

**Greffe de la tête de l'intérieur v1 sur le corps extérieur** (proposition de Kerem)
- Pour : même visage dehors et dedans, nez compris ; la ressemblance validée en V2 vaut pour les deux avatars. Têtes de même taille et cous à la même hauteur (mesures ci-dessus) : l'alignement est presque direct. Un seul ajustement des lunettes. Les mèches pointues de l'extérieur v2 disparaissent.
- Contre : une jointure au cou à fondre (environ 5 mm d'écart de largeur sur 14 à 15 cm), cachée en partie par les cols ; deux sources de texture, unifiées par le passage en gris ; environ une heure de travail en plus.
- Méthode : coupe au cou juste au-dessus des cols, union des deux maillages, lissage sur quelques centimètres, puis décimation. Repli si la jointure se voit : projeter le visage de l'intérieur sur la tête extérieure, sans couture.

**Correction du nez par sculpture**
- Pour : pas de jointure, le maillage reste d'un seul tenant.
- Contre : je déforme par script (réduction locale, lissage), sans geste de sculpteur : résultat incertain, sans garantie de retrouver le nez de l'intérieur. Le reste du visage extérieur reste différent (yeux, joues) : deux visages un peu différents pour la même personne. Lunettes à ajuster deux fois.

**Avis : la greffe.** Elle est plus sûre, elle garantit le même visage partout, et les mesures la rendent simple.

## Bras soudés au manteau (extérieur)

Le plan prévoyait de retoucher les vues extérieures si leurs bras sortaient soudés : c'est le cas sur les deux essais. Au rig, Mixamo remet le personnage en T-pose : le flanc du manteau serait tiré jusqu'au coude, puis chaque balancement de bras à la marche l'étirerait.
- (a) Kerem retouche la face et le dos extérieurs (bras à ~35–40°, sans montre), garde le profil d'origine ; je refais le cadrage et le miroir ; 2 nouvelles générations. **Recommandé** : c'est ce qui a marché pour l'intérieur. La greffe de tête se fait ensuite sur le nouveau corps.
- (b) On garde l'extérieur v2 et je sépare les manches dans Blender (coupe, rebouchage, lissage) : plus de travail, aisselles moins propres.
- (c) On garde l'extérieur v2 tel quel et on juge après Mixamo, à la distance de la caméra de l'entrée.

L'étape D peut commencer tout de suite sur l'intérieur v1 et le manteau v1 : ils ne dépendent pas de l'extérieur.

---

# Deuxième série · têtes seules et extérieur v3, v4 (13/11/2026)

> Génération : Kerem · Analyse : Claude (`essais.py` : `analyser_essai`, `analyser_tete` ; `planches-essais.py`)
> Planches de l'avatar seul : `making-of/phase-02/essais/tete-v1.webp`, `tete-v2.webp`, `avatar-exterieur-v3.webp`, `avatar-exterieur-v4.webp`. Planches avec les vues stylisées et comparaison avec les photos : `making-of/phase-02/brut/essais/` (hors Git).

## Pourquoi cette série

- Arrêt V2 : visage noté 2,5 sur 5 sur l'intérieur v1 (nez long et pointu, yeux étroits, ni barbe ni moustache). Décision : refaire l'étape B pour la tête seule, puis greffer la tête retenue sur les deux corps.
- Extérieur v1 et v2 : manches soudées au manteau. Vues de face et de dos retouchées par Kerem (bras écartés), profil d'origine gardé.

## Outil et vues envoyées

- Tencent HY 3D Global, modèle 3DGeneration-V3.1, 1,5 million de faces, le 13/11/2026 entre 00:04 et 00:33. Mêmes conditions que la première série ; seules des vues stylisées ont été envoyées, jamais les photos.
- `tete-v1` : `tete-face`, `tete-gauche`, `tete-dos` (bustes Gemini préparés par `preparer-vues.py tete`). `tete-v2` : les mêmes, plus `tete-droite-miroir`.
- `avatar-exterieur-v3` : `exterieur-face`, `exterieur-gauche`, `exterieur-dos` (retouchés, recadrés par `preparer-vues.py exterieur-v3`). `avatar-exterieur-v4` : les mêmes, plus `exterieur-droite-miroir`.

## Mesures

Têtes : chaque buste est ramené à la taille de la tête de l'avatar (28,3 cm du dessous du menton au sommet des cheveux, sommet à 1,75 m), pour réutiliser les mesures du premier arrêt. La tête actuelle (intérieur v1) est mesurée de la même façon sur son maillage source.

| Tête | Maillage | Nez de profil (surface, avancée) | Mâchoire à hauteur de bouche | Du nez au menton | Cou (largeur) |
|---|---|---|---|---|---|
| actuelle (intérieur v1) | étanche, 1 morceau | 14,0 cm², 3,1 cm (12,5 cm² et 3,0 cm à taille égale) | 15,6 cm | 8,9 cm | 14,2 cm |
| **tete-v1** | étanche, 1 morceau, 1,5 M triangles | **10,0 cm²**, 2,6 cm | **15,5 cm** | 9,7 cm | 13,7 cm |
| tete-v2 | étanche, 1 morceau | 10,9 cm², 2,8 cm | 14,8 cm | 9,3 cm | 13,4 cm |

Corps extérieurs (1,75 m, coupes horizontales comme au premier arrêt : écart bras-manteau à droite / à gauche) :

| Essai | Maillage | 1,15 m | 1,10 m | 1,05 m | 1,00 m | 0,95 m |
|---|---|---|---|---|---|---|
| extérieur v1, v2 (rappel) | étanches | soudé | soudé | soudé | ≤ 0,2 cm | ≤ 0,2 cm |
| **extérieur v3** | étanche, 1 morceau | soudé | 1,2 / 1,9 cm | 3,7 / 4,1 cm | 5,7 / 5,8 cm | 7,5 / 7,7 cm |
| extérieur v4 | 1 arête ouverte, 2 arêtes non manifold, 1 morceau | soudé | soudé | 2,6 / 2,9 cm | 4,9 / 5,1 cm | 6,9 / 7,1 cm |

- Une coupe est dite « soudée » quand l'écart est inférieur à 8 mm. À l'œil, le fond se voit entre la manche et le manteau dès l'aisselle sur v3 et v4.
- Cous : extérieur v3 14,8 cm de large à 1,49 m ; extérieur v4 14,0 cm à 1,48 m. Les deux têtes ont un cou de 13,4 à 13,7 cm : moins de 1,5 cm d'écart à fondre à la greffe.
- Nez des extérieurs (remplacé par la greffe) : 18,4 et 19,8 cm².
- Orientation : les quatre essais sortent face vers -Y, sans demi-tour.

Face-à-face de face avec la photo 01 (repères lus à la règle sur les images) : distance des yeux à la bouche divisée par la distance de la bouche au menton = 1,44 sur la photo, 1,31 sur la tête actuelle, 1,09 sur les deux nouvelles têtes. Les nouvelles têtes ont donc une zone nez-bouche plus courte et un menton plus haut que la photo (le « nez court » demandé à l'étape B est allé un peu loin). Largeur de la mâchoire rapportée à la distance des yeux au menton : 1,25 (tete-v1), 1,19 (tete-v2), 1,22 (tête actuelle), 1,08 sur la photo, qui la réduit d'environ 10 % par la perspective : pas d'écart net sur ce rapport.

## Notes sur 5 (provisoires : en couleur, sans lunettes ; la note finale se donne en gris, après la greffe)

| Critère | tête actuelle | tete-v1 | tete-v2 |
|---|---|---|---|
| Forme du visage, joues | 2,5 | 4 | 3,5 |
| Nez, de profil | 2 | 4 | 3,5 |
| Yeux | 2,5 (étroits) | 3,5 (un peu grands, iris clairs) | 3,5 (un peu grands, iris bruns) |
| Sourcils | 4 | 4,5 | 4,5 |
| Cheveux, mèche devant | 3,5 | 4 | 4 |
| Barbe et moustache | 1,5 | 2 (très légères) | 2,5 (moustache un peu plus visible) |
| Expression | 3,5 | 4 (neutre) | 3,5 (sourire plus marqué) |

## Recommandations

- **Tête : tete-v1.** Le nez le plus petit et le plus rond (10,0 cm² contre 10,9), la mâchoire la plus pleine (15,5 cm contre 14,8), l'expression la plus neutre. Ses iris clairs et sa barbe légère se corrigent dans la texture grise (iris au gris #1A1B1D, barbe et moustache peintes) ; la moustache plus visible de tete-v2 ne suffit pas à compenser son visage plus étroit.
- **Corps extérieur : v3.** Étanche, bras détachés plus haut (1,10 m contre 1,05 m) et plus largement (5,7 cm contre 4,9 cm à 1,00 m). v4 a une arête ouverte à réparer et n'apporte rien de plus.
- Réserve : la zone nez-bouche des deux têtes est plus courte que sur la photo. À vérifier sur les rendus en gris après la greffe ; correction possible par une petite déformation mesurée (bouche descendue de quelques millimètres), seulement si Kerem la demande.
