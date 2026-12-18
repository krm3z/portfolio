# Phase 03 · Arrêt 2 : lumière réelle et tranche finie (10/12/2026)

Consigne : `prompts/03-reponses-corrections.md` (message de Kerem du 10/12, mot pour mot).
Planches : `arret2/planche-lumiere.webp` (9 rendus Cycles) et `arret2/planche-tranche.webp` (formats de l'atlas et visionneuse).

## 1. Lumière (rendus Cycles, 160 échantillons, OptiX)

Rendus : `arret2/nuit-*.webp`, produits par `scripts/scene/rendus_arret2.py`. Les PNG bruts sont dans `arret2/brut/`, hors Git.

| Priorité de Kerem | Ce qui a été fait | Résultat |
|---|---|---|
| 1. Visage lisible sur nuit-accueil, éclairé par l'écran et la lampe | La lampe passe au bout du bureau côté vitre. L'écran devient une vraie source : une surface de 0,71 × 0,40 m, 1 cm devant la dalle, qui diffuse l'image du dashboard. Une lune intérieure douce (10 W) arrive par la vitre. | Le visage est 1,9 fois plus lumineux que la moyenne de l'image (3,7 fois sur mobile). Mesure : `arret2/visages.json`. |
| 2. Vitre plus ambre vue de dehors | L'émission ambre est posée sur la face extérieure seulement : on voit toujours l'intérieur depuis la pièce. Une lueur de 60 W sort de la fenêtre et éclaire le perron. Le monde de nuit est corrigé : il était 8 fois trop sombre. | Façade ambre, intérieur visible (avatar, lampe, feu), flaque de lumière sur la neige. |
| 3. Feu surexposé | Le feu est maintenant fait de flammes en langues, avec du bruit et une transparence vers la pointe. Force 1,1 au lieu de 1,6. Il éclaire avec une lumière ponctuelle de 9 W. | Plus de blanc brûlé. La forme reste simple : je la reprends à l'étape G (détail). |
| 4. Ambre uniquement sur les sources | Les surfaces émissives (écran, abat-jour, feu, vitre) sont en ambre pur #F2A33A. La lumière qu'elles projettent est un « ambre adouci » (mélange à 70 % vers snow) : sans lui, toute la pièce virait au sépia. La bande lumineuse en bas de la vitre (EMI_JOINTS) est éteinte par défaut ; le site la rallume pendant la genèse. Contrôle : aucune couleur de base MAT_* au-dessus de 8 % de saturation. | Murs, bois, peau et chemise restent neutres ; l'ambre reste sur les sources. |

Autres demandes :
- CONTACT A : Kerem est debout près de la porte et fait coucou (clip wave), en plan large depuis le fond. Sur mobile, la caméra est plus proche (focale 55).
- ARRIVÉE mobile : la cabane est environ 30 % plus grande et reste entière.
- GENÈSE, la forme sombre au pied droit de la façade : sous la vraie lumière, c'est le bout du pan de toit posé dans la neige, symétrique du côté gauche. Rien à corriger.

Points restants, à reprendre à l'étape G :
- Dans CONTACT, l'abat-jour fait une boîte très claire et un reflet blanc apparaît sur l'écran.
- Un peu de bruit dans la zone de la vitre (CONTACT).
- Visage plus sombre que la moyenne sur À PROPOS (0,48) : il est vu de côté, mais reste lisible.

## 2. Tranche finie : coin bureau + carré de terrain, jusqu'au bout de la chaîne

Chaîne : `cuisson.py` (Cycles) → `export_tranche.py` (glTF) → `scene-tranche.mjs` (gltf-transform, KTX, meshopt) → `dev/scene-viewer.html` (three.js 0.187) → `scene-tranche-captures.mjs` (Playwright, GPU).

### Cuisson
- Atlas du coin bureau : 2 048 px, 1 024 échantillons, passes directe + indirecte + diffuse + émission (sans reflets). Neuf objets : plancher, tapis, bureau, lampe, support d'écran, clavier, souris, carnet, tasse.
- Débruitage OIDN. Les valeurs sont ramenées au 99,9ᵉ centile (0,148) et passées en 8 bits avec un tramage : 0,1 % des texels écrêtés. Dans le site, `baseColorFactor` = 0,148 redonne la vraie intensité.
- Texture de données du terrain (1 024 px, carré de 24 × 24 m) : R = roche, G = occlusion ambiante (portée 3 m), B = variation fine. Le code recolore le terrain selon l'ambiance (jour → heure bleue → nuit).
- La chaise et l'avatar ne sont pas cuits : ils bougent.
- Correctif : Cycles cuit selon la couche d'UV **active**, pas selon le nœud UV Map. Il faut activer UV_CUISSON pendant la cuisson.
- À améliorer à l'étape H : les UV n'occupent que 72 % de l'atlas (le quart bas-gauche est vide) et le plancher sous le tapis consomme des texels pour du noir.

### Formats de l'atlas : poids et bandes dans les noirs
Mesures sur les 524 421 texels sombres (niveaux 4 à 48 sur 255), en comparant l'atlas décodé à l'original. Un « bloc aplati » est un bloc de 4 × 4 dont le grain a disparu : c'est ce qui crée les bandes.

| Format | Texture | GLB | Mémoire GPU | Écart moyen | Écart p99 | ≥ 3 niveaux | Blocs aplatis |
|---|---|---|---|---|---|---|---|
| PNG original | 1 647 Ko | - | - | - | - | - | - |
| **UASTC** (RDO λ 1, zstd 18) | 895 Ko | 985 Ko | 5,3 Mo | 1,20 | 4 | 8,3 % | **11,6 %** |
| UASTC (RDO λ 4) | 778 Ko | 865 Ko | 5,3 Mo | 1,58 | 7 | 16,8 % | 20,9 % |
| ETC1S (qualité 128) | 165 Ko | 212 Ko | 5,3 Mo | 2,93 | 8 | 54,1 % | 56,4 % |
| WebP (qualité 90) | 82 Ko | 126 Ko | 21,3 Mo | 1,47 | 4 | 10,7 % | 25,1 % |

À l'œil (planche, niveaux × 4) :
- UASTC λ 1 est le plus proche de l'original.
- WebP lisse le grain et tire un peu vers le vert-brun dans les noirs : sa couleur est sous-échantillonnée.
- ETC1S fait des aplats et des taches jaune-vert : il est écarté pour les lumières cuites.

Recommandation : UASTC λ 1 pour l'atlas du coin bureau, le plus vu de près et dans les noirs.
- Avec WebP, le fichier est 11 fois plus léger mais prend 4 fois plus de mémoire GPU (RGBA8 non compressé).
- L'atlas de l'enveloppe (murs, toit, cheminée), vu de plus loin, pourrait passer en 1 024 px UASTC (~225 Ko) ou rester en WebP.
- Sans retouche, deux atlas UASTC de 2 048 px pèsent ~1,8 Mo sur les 3 Mo de la scène intérieure. Mieux remplir l'atlas (étape H) réduit ce poids.

Terrain : GLB de 31 Ko (meshopt). La texture de données pèse 879 Ko en PNG et 448 Ko en WebP sans perte : à réduire à l'étape H (512 px, ou B en procédural).

### Visionneuse (`dev/scene-viewer.html`)
- Choix de la vue (coin bureau, carré de terrain), du format de l'atlas et curseur de tombée de la nuit (`dev/lib/ambiance.mjs`). Le bureau est non éclairé (atlas × 0,148) ; le terrain est éclairé par les lumières du site.
- Captures : `arret2/visionneuse/*.webp` (1 440 × 900 et 390 × 844). Mesures : 12 appels de dessin, 4 926 triangles, 60 images/s (plafond de l'écran), aucune erreur dans la console.
- Limites, à reprendre à l'étape K :
  - pas de murs, donc fond uni derrière le bureau ;
  - de jour, la brume claire du début de la genèse efface presque le terrain ;
  - la vue mobile du bureau est trop basse.

## Fichiers de l'étape F
- `scripts/scene/` : `materiaux.py`, `eclairage.py`, `cuisson.py`, `export_tranche.py`, `rendus_arret2.py`.
- Scripts Node :
  - `scripts/scene-textures.mjs` : textures grises 1K de travail, dans Git ;
  - `scripts/scene-tranche.mjs` : formats et comparaison ;
  - `scripts/scene-tranche-captures.mjs` ;
  - `scripts/scene-planche-arret2.mjs` : WebP, mesure des visages, planches.
- `dev/scene-viewer.html` et `.mjs`.
- Hors Git : `blender/bake/`, `blender/export/` et `dev/tranche/`. On les régénère avec les scripts.
