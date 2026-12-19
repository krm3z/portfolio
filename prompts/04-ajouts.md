AJOUTS À CE PROMPT. Ce sont des décisions prises en phase 03 ; elles priment sur le texte précédent en cas de conflit.

1. Variantes de modèles : il existe deux variantes de scène, public/models/ (ordinateur) et public/models/mobile/ (mobile). Choisis la variante au chargement : mobile si l'écran est tactile et que la largeur est ≤ 820 px, ou si le palier de qualité est bas, ou si navigator.deviceMemory ≤ 4 ; sinon ordinateur. En développement, ?modeles=mobile ou ?modeles=desktop force le choix. Les avatars sont communs. Budgets : voir CLAUDE.md, section G (ordinateur ≤ 10 Mio, mobile ≤ 8 Mio avant l'accueil).

2. Chargement du loader : bloquant = polices, images critiques, exterior.glb, avatar-coat.glb, décodeurs. En arrière-plan : interior.glb, avatar.glb, coat.glb. Mesure les poids réels bloquants sur ordinateur et sur mobile et note-les dans le rapport.

3. Réglages de la visionneuse à reporter dans les composants R3F (Exterior, Interior, Avatar, Effects) pour que le site ressemble à la visionneuse : chemise ×0,86 (dans le shader, sans toucher avatar.glb), lampe +4,7 %, dégradé de la vitre, shaders du terrain et du feu, bloom ×2/3. Mets aussi l'émission de la fenêtre à 0,18 dans ambiance.json. Le réglage fin de la neige de nuit (55 contre 46) reste pour la phase 05.

4. Images de secours : les rendus fixes n'existent pas encore. Avant de coder les secours, fais-les avec Blender en ligne de commande (Cycles, à partir des caméras validées en phase 03) : entree-still, accueil, apropos, competences, contact et projets, en 1920 × 1080 pour l'ordinateur et 1080 × 1920 pour le mobile, en webp, 150 Ko maximum chacun, dans public/images/. Ajoute une planche de ces images à ton rapport final.

5. Si la limite de quota t'arrête, termine l'étape en cours et note l'état exact dans making-of/notes.md avant de t'arrêter.
