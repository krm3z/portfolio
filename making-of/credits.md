# Crédits des assets tiers

Tous les assets tiers du site, avec leur licence. Empreintes SHA-256 de chaque fichier : `blender/sources.json`. Les fichiers sources restent hors Git (`blender/source/`).

## Phase 02 · Avatar

| Asset | Type | Auteur | Licence | Utilisé pour | Page |
|---|---|---|---|---|---|
| Hand - Stylized, pack Human Base Meshes v1.4.1 | modèle | Julien Kaspar (Blender Studio) | CC0 | mains des deux avatars | [blender.org/download/demo-files](https://www.blender.org/download/demo-files/) |

## Phase 03 · Scènes 3D

Source : Poly Haven ; licence de tous les assets : CC0 1.0 ([polyhaven.com/license](https://polyhaven.com/license)). Téléchargés le 09/12/2026 avec l’accord de Kerem (prompts/03-reponses-plan.md, réponse 4). Textures passées en gris dans Blender.

| Asset | Type | Auteur | Licence | Utilisé pour | Page |
|---|---|---|---|---|---|
| Snow Field Aerial (`snow_field_aerial`) | texture 2K JPG | Rob Tuytel | CC0 1.0 | neige du terrain, vue de loin | [polyhaven.com/a/snow_field_aerial](https://polyhaven.com/a/snow_field_aerial) |
| Snow 02 (`snow_02`) | texture 2K JPG | Rob Tuytel | CC0 1.0 | neige de près : chemin, perron, toit ; détail de la neige du terrain près de la cabane (étape L2, 1 024 px) | [polyhaven.com/a/snow_02](https://polyhaven.com/a/snow_02) |
| Aerial Rocks 02 (`aerial_rocks_02`) | texture 2K JPG | Rob Tuytel | CC0 1.0 | roche du terrain (pentes de plus de 38°) ; détail de la roche près de la cabane (étape L2) | [polyhaven.com/a/aerial_rocks_02](https://polyhaven.com/a/aerial_rocks_02) |
| Weathered Planks (`weathered_planks`) | texture 2K JPG | Dario Barresi, Dimitrios Savva | CC0 1.0 | toit, perron, porte | [polyhaven.com/a/weathered_planks](https://polyhaven.com/a/weathered_planks) |
| Wood Planks Grey (`wood_planks_grey`) | texture 2K JPG | Rob Tuytel | CC0 1.0 | planches intérieures sous les pans | [polyhaven.com/a/wood_planks_grey](https://polyhaven.com/a/wood_planks_grey) |
| Herringbone Parquet (`herringbone_parquet`) | texture 2K JPG | Jenelle van Heerden, Sergej Majboroda | CC0 1.0 | parquet en chevrons | [polyhaven.com/a/herringbone_parquet](https://polyhaven.com/a/herringbone_parquet) |
| Stacked Stone Wall (`stacked_stone_wall`) | texture 2K JPG | Dimitrios Savva | CC0 1.0 | cheminée intérieure (cuite dans l'atlas de la pierre, étape L2) et extérieure | [polyhaven.com/a/stacked_stone_wall](https://polyhaven.com/a/stacked_stone_wall) |
| American Walnut Veneer (`american_walnut_veneer`) | texture 2K JPG | Jenelle van Heerden | CC0 1.0 | bureau en noyer | [polyhaven.com/a/american_walnut_veneer](https://polyhaven.com/a/american_walnut_veneer) |
| Brown Leather (`brown_leather`) | texture 2K JPG | Rob Tuytel | CC0 1.0 | chaise en cuir | [polyhaven.com/a/brown_leather](https://polyhaven.com/a/brown_leather) |
| Lantern 01 (`Lantern_01`) | modèle glTF 1K | Rajil Jose Macatangay | CC0 1.0 | lanterne de la porte | [polyhaven.com/a/Lantern_01](https://polyhaven.com/a/Lantern_01) |
| Rock 07 (`rock_07`) | modèle glTF 1K | Jenelle van Heerden | CC0 1.0 | rocher, variante 1 (700 triangles ; 4 000 pour les rochers vus à ARRIVÉE, étape L2) | [polyhaven.com/a/rock_07](https://polyhaven.com/a/rock_07) |
| Rock 09 (`rock_09`) | modèle glTF 1K | Jenelle van Heerden | CC0 1.0 | rocher, variante 2 (idem) | [polyhaven.com/a/rock_09](https://polyhaven.com/a/rock_09) |
| Boulder 01 (`boulder_01`) | modèle glTF 1K | Rico Cilliers | CC0 1.0 | rocher, variante 3 (idem) | [polyhaven.com/a/boulder_01](https://polyhaven.com/a/boulder_01) |
| Book Encyclopedia Set 01 (`book_encyclopedia_set_01`) | modèle glTF 1K | John Malcolm | CC0 1.0 | livres de la bibliothèque | [polyhaven.com/a/book_encyclopedia_set_01](https://polyhaven.com/a/book_encyclopedia_set_01) |
| Ceramic Vase 02 (`ceramic_vase_02`) | modèle glTF 1K | James Ray Cock | CC0 1.0 | vase de la branche de sapin | [polyhaven.com/a/ceramic_vase_02](https://polyhaven.com/a/ceramic_vase_02) |

Les sapins (deux modèles d'étages, et le sapin en volume de l'étape L2), les montagnes, le terrain et la cabane sont modélisés par les scripts de `scripts/scene/` : pas d'asset tiers.

## Phase 04 · Site

### Sons

Téléchargés le 19/12/2026 avec l’accord de Kerem (sources CC0 de Kenney et d’OpenGameArt seulement). Fichiers d’origine hors Git, dans `audio-sources/` ; conversion reproductible par `scripts/sons.mjs` (ffmpeg) vers `public/audio/` en mp3 et ogg : boucles ramenées à −26 LUFS, sons ponctuels à une crête fixe, 300 Ko maximum chacun. Empreinte : 16 premiers caractères du SHA-256 du fichier téléchargé.

| Son | Fichier d’origine | Auteur | Licence | Page | Empreinte |
|---|---|---|---|---|---|
| vent (boucle) | `wind woosh loop.ogg` | SketchMan3 | CC0 | [opengameart.org/content/wind-whoosh-loop](https://opengameart.org/content/wind-whoosh-loop) | 0cfdbd3f21ed4496 |
| feu de cheminée (boucle) | `fire.wav`, « Fireplace Sound loop » | PagDev | CC0 | [opengameart.org/content/fireplace-sound-loop](https://opengameart.org/content/fireplace-sound-loop) | 85ca0cc60d0c037f |
| clavier (boucle) | `Human Typing/human_vel-005.wav` du « Keyboard Soundpack #1 » (fondus de 30 ms au raccord) | unicaegames | CC0 | [opengameart.org/content/keyboard-soundpack-1-typing-and-single-keystrokes](https://opengameart.org/content/keyboard-soundpack-1-typing-and-single-keystrokes) | 935eae2fa5c3742e (zip) |
| porte qui s’ouvre (une fois) | `Audio/doorOpen_2.ogg` du pack « RPG Audio » | Kenney | CC0 | [kenney.nl/assets/rpg-audio](https://kenney.nl/assets/rpg-audio) | 6dbeaf8544da958d (zip) |
| clic d’interface très doux (une fois) | `Audio/tick_001.ogg` du pack « Interface Sounds » | Kenney | CC0 | [kenney.nl/assets/interface-sounds](https://kenney.nl/assets/interface-sounds) | f2193d072726d675 (zip) |

Écartés pour leur licence : « Wind Loop » (CC-BY 3.0) et « Keyboard Typing » (CC-BY-SA 4.0), sur OpenGameArt. Aucun emplacement vide : les cinq sons du prompt sont fournis.

### Polices, icônes et décodeurs

| Élément | Auteur | Licence | Utilisé pour | Page |
|---|---|---|---|---|
| General Sans (fichier variable) | Indian Type Foundry | ITF Free Font License 2.0 (auto-hébergement permis, redistribution interdite) : téléchargée au build par `scripts/polices.mjs`, jamais dans Git | titres et textes | [fontshare.com/fonts/general-sans](https://www.fontshare.com/fonts/general-sans) |
| Geist Mono (paquet `geist`) | Vercel | SIL Open Font License 1.1 | chiffres, étiquettes, navigation | [github.com/vercel/geist-font](https://github.com/vercel/geist-font) |
| Icônes Lucide (`lucide-react`) | Lucide Contributors | ISC (les icônes reprises de Feather : MIT) | icônes d’interface, trait de 1,5 px | [lucide.dev/license](https://lucide.dev/license) |
| Transcodeur Basis Universal (`public/basis/`) | Binomial | Apache 2.0 | textures KTX2 | [github.com/BinomialLLC/basis_universal](https://github.com/BinomialLLC/basis_universal) |
| Décodeur Draco (`public/draco/`) | Google | Apache 2.0 | configuré, aucun modèle ne l’utilise | [github.com/google/draco](https://github.com/google/draco) |
| Décodeur meshoptimizer (dans three.js) | Arseny Kapoulkine | MIT | géométries compressées | [github.com/zeux/meshoptimizer](https://github.com/zeux/meshoptimizer) |

## Génération par IA

| Élément | Outil | Conditions | Mention à publier |
|---|---|---|---|
| Avatar (phase 02) | Tencent HY 3D Global (`hy3d.tencent.ai`), modèle 3DGeneration-V3.1 | Terms of Service du 06/02/2026, lues par Kerem : le contenu généré par IA doit être signalé quand il est publié (art. 6.6) ; les modèles générés appartiennent à Kerem (art. 6.3). Détail : `making-of/phase-02/essais.md` | « avatar généré par IA avec Tencent HY 3D, à partir d'images IA, puis retravaillé dans Blender » (making-of et crédits du site) |

## Outils

| Outil | Auteur | Licence | Utilisé pour | Page |
|---|---|---|---|---|
| KTX-Software 4.4.2 (`ktx`) | The Khronos Group | Apache 2.0 | compression des textures en KTX2 (UASTC), appelée par gltf-transform et par `scripts/scene-optimiser.mjs` ; installée hors dépôt | [github.com/KhronosGroup/KTX-Software](https://github.com/KhronosGroup/KTX-Software) |
