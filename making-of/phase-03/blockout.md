# Phase 03 · Arrêt 1 · blockout gris

> Date : 10/12/2026 · Plan : `plan.md` (validé, réponses : `prompts/03-reponses-plan.md`) · Étapes faites : A à E.
> Rien n'est modélisé en détail, rien n'est commité. En attente de la validation de Kerem.

## 1. Ce qui est construit

`blender/scene.blend` (5,4 Mo) : scènes EXTERIEUR et INTERIEUR, à la même origine. Chaque scène montre l'autre en contexte (collections `CONTEXTE_*`, jamais exportées). Tout est refait par les scripts de `scripts/scene/` (preparer, cabane, terrain, decor, interieur, ancres, avatar_test), à partir d'un seul fichier de cotes : `blender/scene-cotes.json`.

| Collection | Triangles (blockout) | Contenu |
|---|---:|---|
| CABANE | 511 | pans du toit (30 cm), neige du toit (20 à 38 cm), pignon, socle, FENETRE (façade vitrée percée pour la porte), menuiseries, PORTE (origine sur la charnière), perron et 2 marches (la première noyée dans la neige tassée), cheminée, lanterne, liserés (EMI_JOINTS), plan chaud derrière la porte |
| TERRAIN | 87 496 | grille de 0,5 m sur un disque de 59 m de rayon, bruits à graine fixe ; réduite vers 40 000 à l'étape G |
| DECOR | 12 916 | anneaux de montagnes de 6 000, 4 000 et 2 000 triangles à 60, 85 et 120 m ; 14 sapins et 36 rochers provisoires, en doubles liés (futures instances) |
| PIECE | 320 | plancher, doublage sous les pans, pignon intérieur, 5 entraits à 4,30 m, chevrons |
| MOBILIER | 730 | bureau, ECRAN_DALLE (UV 16:9), clavier, souris, carnet, tasse, lampe, CHAISE_BASE et CHAISE_PIVOT, bibliothèque, cheminée, âtre, bûches, FEU (plans croisés), cadre, vase, portemanteau, skis, tapis |
| AVATAR_TEST | (30 534) | `avatar.glb` et `coat.glb` tels que le site les charge ; jamais exportés |

- **30 ancres** : ANCHOR_PATH_START, ANCHOR_DOOR, ANCHOR_DOOR_LIGHT, ANCHOR_WINDOW_OUT, ANCHOR_FUMEE, ANCHOR_DOOR_IN, ANCHOR_COAT, ANCHOR_SEAT (enfant de CHAISE_PIVOT), ANCHOR_WALK_DESK_1 à 4, ANCHOR_LIGHT_LAMPE, _FEU, _ECRAN, _FENETRE, et **14 caméras** ANCHOR_CAM_* (7 bureau, 7 mobiles). Positions exactes : `blockout/reperes-blockout.json`.
- **PATH_AVATAR** : 17,78 m, soit 14,53 s de marche à 1,223 m/s ; pente de 10 % au plus ; un point tous les 0,10 m ; il finit au pied de la marche visible, sur la neige tassée.
- Contrôles : ANCHOR_SEAT est à (0,25 ; 3,0 ; 0,675), il regarde la vitre ; la chaise à -90° le tourne vers le bureau (-X) sans le déplacer.

## 2. L'avatar dans la chaise (mesures)

`avatar.glb` posé à ANCHOR_SEAT avec les décalages de `avatar-offsets.json`, contrôlé image par image (`blockout/mesures-assise.json`, script `scripts/scene/avatar_test.py`).

| Clip (chaise) | Pieds sous le plancher | Assise enfoncée | Accoudoirs | Dossier | Plateau du bureau | Doigts au-dessus des touches |
|---|---:|---:|---:|---:|---:|---:|
| sitIdle (face à la vitre) | 0,8 mm | 1,1 cm | 0 sommet | 0 | 0 | — |
| typing (chaise à -90°) | 0,7 mm | 1,1 cm | 0 | 0 | 0 | 1,73 cm au plus bas |
| standToSit (départ à W4) | 3,1 mm | 1,2 cm | 0 | 0 | 0 | — |

Un enfoncement de 1 cm dans l'assise est un contact (coussin), pas une traversée. Les 1,73 cm au-dessus du clavier sont ceux de la phase 02.

## 3. Images

- `blockout/planche-bureau.webp` : les 7 caméras en 1440 × 900 (argile).
- `blockout/planche-mobile.webp` : les 7 caméras mobiles en 390 × 844 (rendues en 2×).
- `blockout/planche-nuit.webp` : silhouettes de nuit tombée. Ciel en dégradé et brouillard FogExp2 sont calculés dans le compositeur depuis la profondeur. Les lumières sont provisoires.
- `blockout/dessus-cabane-cotee.webp` : plan de la cabane (coupe à 2,40 m), avec les caméras et leur champ, le trajet W1 → W4 et les cotes.
- `blockout/dessus-terrain-cotee.webp` : terrain, chemin, caméras extérieures, anneau 1, ouverture de la vallée.
- Chaque rendu seul, en WebP, dans `blockout/` (les PNG bruts restent hors Git dans `blockout/brut/`).

## 4. Tours de correction (3 tours de rendus)

| Tour | Écart vu | Correction |
|---|---|---|
| 1 | Le sommet derrière la cabane remplissait tout le fond : ni ciel ni chaîne visibles (GENESE, LARGE) | sommet plus bas (14 m) et plus loin (derrière à gauche, crête à 15–20 m entre 30 et 45 m) ; pente générale adoucie |
| 1 | À droite, le terrain ne descendait que devant : un plateau cachait la vallée | la chute vers la droite court sur toute la profondeur |
| 1 | 60 % du terrain en roche, relief hérissé | bruit ramené à 2 m d'amplitude et 45 m d'onde : 10 % de roche (la falaise et les flancs du sommet) |
| 1 | Accueil trop serré : la tête touchait le bord, pas de place pour le texte | caméra contre la vitre, **70 mm** (voir § 6) |
| 1 | À propos : avatar coupé à gauche | caméra reculée : avatar dans le tiers gauche, texte à droite |
| 1 | Les bras entraient de 8 cm dans les accoudoirs, le dos de 4 cm dans le dossier | mesure de la place prise par l'avatar, puis assise de 58 × 52 cm, accoudoirs à 27,5 cm du centre, dossier derrière l'assise (§ 6) |
| 1 et 2 | Arrivée : un rocher en premier plan, puis la cabane coupée | caméra à droite du chemin, 3 m au-dessus de la neige (3 essais) ; plus de sapin ni de rocher à moins de 4 m du champ des caméras extérieures |
| 2 | Compétences : écran coupé par le bord gauche | cadre tourné de 3° et 30 mm : écran entier à gauche, avatar à gauche du centre, moitié droite libre pour les cartes (B4) |
| 2 | Compétences mobile : de dos, on ne voyait que le dossier | par-dessus l'épaule droite : écran et lampe visibles |
| 2 | Vue de dessus : le toit cachait le plan, puis l'argile rendait le plan uniforme | coupe à 2,40 m, rendu Workbench (une teinte par matière, contours) |

## 5. Comparaison avec A1–A5 et le storyboard de la DA

| Point | État au blockout | Suite |
|---|---|---|
| Silhouette de l'A-frame lisible de loin, dans la brume | oui (GENESE, LARGE, nuit) | — |
| Plan large dans la brume (A5) : chaînes en plans successifs | oui sur `nuit-large` : trois lignes de crête qui s'effacent | réglage final avec le vrai ciel en phase 05 |
| Monochrome, ambre seulement aux sources | oui : lampe, écran, feu, lanterne, liserés | — |
| Fenêtre qui « s'allume en ambre » | **trop faible** : de dehors, le vitrage reste sombre autour de la lampe et de l'écran | arrêt 2 (lumière de l'intérieur, imposteur de la vitre) |
| Feu de la cheminée | **trop fort** dans l'accueil de nuit (carré blanc) | arrêt 2 |
| Neige du toit | elle s'arrête net à 40 cm du sol (petite arête en bas à droite des pans) | étape G : bord arrondi et congère au pied des pans |
| Genèse en fil de fer (A1–A2) | pas encore : CABANE_FILAIRE et CABANE_POINTS viennent à l'étape I | — |
| Rochers et sapins | volumes provisoires | étape G : rochers CC0 réduits, sapins stylisés à 600 triangles |
| Cadre de l'accueil « beau sans texte » | composition juste (buste centré, cheminée et bibliothèque derrière), lumière pas encore travaillée | arrêt 2 |

## 6. Décisions prises pendant le blockout (à valider)

1. **CAM_ACCUEIL à 70 mm** au lieu d'environ 85. À 85 mm, le cadre faisait 1,09 m de large à 2,58 m : la tête touchait le bord et il ne restait aucune place pour le nom à gauche et les mots à droite (B2). Contre la vitre et à 70 mm, il fait 1,46 m de large à 2,84 m. L'autre solution serait de reculer la chaise de 30 cm vers le fond, ce qui change le plan validé.
2. **Chaise de 58 × 52 cm** (au lieu de 50 × 50) : l'avatar occupe 24,5 cm de chaque côté du centre jusqu'à 20 cm au-dessus de l'assise ; ses hanches sont 5,4 cm en arrière du centre. Accoudoirs de 20 cm de haut, face intérieure à 27,5 cm ; dossier derrière l'assise. La hauteur d'assise validée (0,315) ne change pas.
3. **ANCHOR_COAT au bout du crochet** (12 cm devant le mât du portemanteau), là où l'origine de `coat.glb` doit tomber.
4. **Terrain** : sommet derrière à gauche (14 m, crête à 15–20 m entre 30 et 45 m), chute vers la droite sur toute la profondeur, ouverture de la vallée devant à droite (-60°).
5. **Plan chaud derrière la porte** (PORTE_INTERIEUR) : posé au-delà du débattement du vantail (la porte ouvre vers l'intérieur), masqué dans les rendus ; le code ne l'affiche que porte ouverte et intérieur pas encore chargé.
6. **Écran** : ambre très pâle #F7D3A0 (l'ambre éclairci vers le blanc, prompt 5.5). **Lumière froide de la vitre** : la directionnelle de nuit de `ambiance.json` (#C8CBCE × 0,35).
7. **Caméras de suggestion** : positions et focales dans `scene-cotes.json` → `cameras` ; ARRIVEE et COMPETENCES ont été recadrées (§ 4).

## 6 bis. Corrections demandées à l'arrêt 1 (prompts/03-reponses-arret1.md)

- Validés : accueil à 70 mm, chaise de 58 × 52 cm, `docs/missions.png` (la partie de Kerem dans le projet NASA) sur l'écran, en ambre monochrome.
- Faites, sur une seule planche (`corrections-arret1/planche-corrections.webp`) :
  1. contact : deux options, avatar debout qui fait coucou (A : près de la porte, plan large de la pièce depuis le fond ; B : sur le seuil, porte ouverte, vu du perron), en bureau et en mobile ; **choix de Kerem attendu** ;
  2. CAM_COMPETENCES déplacée vers (1,7 ; 1,3 ; 1,85) : écran, avatar et dossier dans les 60 % de gauche ;
  3. CAM_ARRIVEE_MOBILE tournée : la cabane est entière ;
  4. rochers en 5 amas au pied des pentes (dont un au pied du sommet, au plus 3 du même côté) et 5 isolés ; la « forme sombre » à droite de la façade était la fin de la neige du toit et le bas du pan à l'ombre (aucun rocher à moins de 8 m) : une congère au pied des pans l'enterre.
- Pour l'arrêt 2, en plus des points du § 5 : **visage bien lisible sur nuit-accueil**, avec une vraie lumière d'écran et de lampe sur le visage (c'est la première chose qu'un recruteur voit).

## 7. Ce qui attend

- Ta validation des volumes, cadrages, chemin et anneaux (et des décisions du § 6).
- Ta confirmation pour `docs/missions.png` (projet NASA, d'équipe) avant de l'utiliser sur l'écran du rendu fixe des compétences.
- L'outil `ktx` (KTX-Software) avant l'arrêt 2 : la comparaison des formats d'atlas en a besoin.

## 8. Fichiers

- Données : `blender/scene.blend`, `blender/scene-cotes.json`, `blender/sources.json` (assets CC0 ajoutés), `making-of/credits.md`.
- Scripts Blender : `scripts/scene/commun.py`, `preparer.py`, `cabane.py`, `terrain.py`, `chemin.py`, `decor.py`, `interieur.py`, `ancres.py`, `avatar_test.py`, `rendus_blockout.py`.
- Scripts Node : `scripts/scene-telecharger-cc0.mjs`, `scripts/scene-planches.mjs`.
- Fonctions pures et tests : `dev/lib/repere.mjs`, `ambiance.mjs`, `chemin.mjs` et leurs `.test.mjs` (83 tests, `npm test`).
- Images et mesures : `making-of/phase-03/blockout/`.
