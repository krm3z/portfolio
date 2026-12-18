# Phase 03 · Réponse de Kerem à l'arrêt de fin d'étape H (10/12/2026)

Mot pour mot.

Étape H validée. Décisions :
- Feu : validé, on laisse les bûches telles quelles, pas de détails supplémentaires pour l'instant.
- Atlas à 62 % : accepté.
- Traînées sur la vitre : on garde la version actuelle (verre dépoli rejeté, tu as eu raison).

Réserves à reprendre plus tard :
- La chemise est la zone la plus claire de l'image, plus que le visage. Baisse un peu sa luminosité à l'étape L pour que l'œil aille d'abord au visage.
- De près, la vitre est un mur orange uni : vérifie qu'on devine l'intérieur depuis la caméra la plus proche.

Lance les étapes I, J et K :
- I : genèse (cabane filaire, nuage de points) et chemin PATH_AVATAR.
- J : export exterior.glb et interior.glb, anchors.json, optimisation (KTX2 UASTC, meshopt en dernier), validate à 0 erreur, scene-verifier.mjs, tableau des budgets.
- K : visionneuse dev/scene-viewer.html (bascule extérieur/intérieur, curseur jour / heure bleue / nuit tombée, une vue par ancre desktop et mobile, avatar assis, pivot de la chaise, FPS et appels de dessin).

Deux points à régler absolument dans J :
1. La texture de données du terrain (presque noire) : trouve la cause et refais-la correctement. Je ne veux pas de version provisoire dans le livrable.
2. La sphère de contrôle : compare la sphère cuite et la même sphère éclairée par le code dans la visionneuse, et donne-moi l'écart.

Arrête-toi à la fin de K avec : captures de la visionneuse (extérieur et intérieur, nuit tombée, desktop et mobile), le tableau des poids (exterior.glb + interior.glb, total avant l'accueil, limite 8 Mo), et le résultat de la sphère de contrôle. Attends ma validation avant L à O.

Si tu approches de la limite d'utilisation, finis l'étape en cours et note l'état dans making-of/notes.md.
