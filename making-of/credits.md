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

## Génération par IA

| Élément | Outil | Conditions | Mention à publier |
|---|---|---|---|
| Avatar (phase 02) | Tencent HY 3D Global (`hy3d.tencent.ai`), modèle 3DGeneration-V3.1 | Terms of Service du 06/02/2026, lues par Kerem : le contenu généré par IA doit être signalé quand il est publié (art. 6.6) ; les modèles générés appartiennent à Kerem (art. 6.3). Détail : `making-of/phase-02/essais.md` | « avatar généré par IA avec Tencent HY 3D, à partir d'images IA, puis retravaillé dans Blender » (making-of et crédits du site) |

## Outils

| Outil | Auteur | Licence | Utilisé pour | Page |
|---|---|---|---|---|
| KTX-Software 4.4.2 (`ktx`) | The Khronos Group | Apache 2.0 | compression des textures en KTX2 (UASTC), appelée par gltf-transform et par `scripts/scene-optimiser.mjs` ; installée hors dépôt | [github.com/KhronosGroup/KTX-Software](https://github.com/KhronosGroup/KTX-Software) |
