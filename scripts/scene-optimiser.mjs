// Phase 03 · étapes J et M : optimisation des deux scènes du site, en deux variantes, et tableau des budgets.
//
// Entrées (hors Git, refaites par Blender) : blender/export/exterior.glb, interior.glb et sphere-controle.glb
// (scripts/scene/export.py) ; blender/bake/cuisson.json et donnees-terrain.png (scripts/scene/cuisson.py).
// Deux variantes, mêmes maillages, textures plus petites sur mobile (le site choisira l'une ou l'autre à
// l'exécution, en phase 05) :
//   - ordinateur : public/models/exterior.glb et interior.glb ;
//   - mobile : public/models/mobile/exterior.glb et interior.glb (rochers et roche du terrain à 256 px, atlas
//     principal de l'intérieur à 1 024 px).
// La visionneuse charge l'ordinateur par défaut et le mobile avec ?modeles=mobile (dev/scene-viewer.mjs).
// Pour chaque scène et chaque variante :
// 1. Préparation propre à la scène :
//    - extérieur : la texture de données du terrain (R occlusion, G roche, B chemin, A variation) devient l'occlusion
//      de MAT_TERRAIN, lue sur TEXCOORD_1 (UV_DONNEES) ; R est bien l'occlusion au sens du glTF ; détail du terrain
//      près de la cabane (étape L2 : neige snow_02 en 1 024 px, roche en tuile) ;
//    - intérieur et sphère : matières cuites (MAT_CUISSON_*) non éclairées, facteur de lumière de la cuisson en
//      baseColorFactor, normales retirées ; cuir de la chaise sans carte de rugosité.
// 2. Instances (rochers et sapins : EXT_mesh_gpu_instancing), fusion des objets qui partagent une matière (join),
//    sauf ceux que le site anime ou traite à part ; dedup ; prune en gardant les nœuds vides (les ancres).
// 3. Textures réduites (voir `tailles`), KTX2 UASTC (RDO λ 1, zstd 18 : choix de l'arrêt 2), meshopt en dernier
//    (couleurs de sommets sur 16 bits). La texture de données du terrain est réencodée à part en RGBA (voir
//    donneesTerrainRgba), puis décodée et comparée à la cuisson, canal par canal.
// 4. Budgets (CLAUDE.md, décidés par Kerem le 16/12/2026) : ordinateur, exterior.glb ≤ 6 Mo, interior.glb ≤ 3 Mo et
//    10 Mo pour tout ce qui s'affiche avant l'accueil ; mobile, 8 Mo avant l'accueil ; moins de 150 appels de dessin
//    et moins de 150 Mo de textures en mémoire. Un budget dépassé donne un code de sortie 1 (rapports écrits).
// Sorties : public/models/ et public/models/mobile/ ; dev/tranche/sphere-controle.glb (visionneuse seulement) ;
// making-of/phase-03/budgets.md et making-of/phase-03/poids.json.
// Usage : node scripts/scene-optimiser.mjs
import { execFileSync } from 'node:child_process'
import { mkdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

import { KHRMaterialsUnlit, KHRTextureTransform } from '@gltf-transform/extensions'
import { dedup, instance, join as joindre, prune } from '@gltf-transform/functions'
import sharp from 'sharp'

import { erreur, journal } from './lib/journal.mjs'
import { compter, gltfTransform, ko, lecteur, mo, RACINE, textures, valider } from './lib/scene-glb.mjs'

const EXPORT = join(RACINE, 'blender', 'export')
const TRAVAIL = join(EXPORT, 'travail')
const MODELES = join(RACINE, 'public', 'models')
const DEV = join(RACINE, 'dev', 'tranche')
const MAKING = join(RACINE, 'making-of', 'phase-03')
const UASTC = ['uastc', '--level', '2', '--rdo', '--rdo-lambda', '1', '--zstd', '18']
// Mêmes réglages que UASTC, pour la commande ktx de KTX-Software (texture de données du terrain, en RGBA)
const UASTC_KTX = ['--encode', 'uastc', '--uastc-quality', '2', '--uastc-rdo', '--uastc-rdo-l', '1', '--zstd', '18']
const TOLERANCE_CANAL = 0.015 // écart permis entre la moyenne d'un canal décodé et celle de la cuisson (0 à 1)
const MESHOPT = ['meshopt', '--level', 'medium', '--quantize-color', '16', '--quantize-texcoord', '14']
const MIO = 1024 * 1024
const BUDGETS_COMMUNS = { appels: 150, gpu_octets: 150 * MIO }
// Variantes : dossier de sortie, tailles de textures qui changent, budgets (octets ; clé = scène ou avant_accueil)
const VARIANTES = [
  { nom: 'ordinateur', dossier: MODELES, rochers: 512, rocheTerrain: 512, atlasPrincipal: 2048,
    budgets: { exterior: 6 * MIO, interior: 3 * MIO, avant_accueil: 10 * MIO } },
  { nom: 'mobile', dossier: join(MODELES, 'mobile'), rochers: 256, rocheTerrain: 256, atlasPrincipal: 1024,
    budgets: { avant_accueil: 8 * MIO } },
]
// Modèles de la phase 02 affichés avant l'accueil (l'avatar arrive en manteau, s'assoit, le manteau est accroché) ;
// les mêmes pour les deux variantes
const AVATARS = { 'avatar.glb': 'avatar assis', 'avatar-coat.glb': 'avatar en manteau', 'coat.glb': 'manteau sur cintre' }

// ---------------------------------------------------------------- préparations

/**
 * Matières cuites : non éclairées, facteur de lumière, sans normales. Renvoie le facteur posé.
 * `cle` : entrée de cuisson.json qui porte le facteur (l'atlas pour l'intérieur ; la sphère a sa propre échelle).
 */
function preparerCuites(doc, attendues, cle = 'atlas') {
  const cuisson = JSON.parse(readFileSync(join(RACINE, 'blender', 'bake', 'cuisson.json'), 'utf8'))
  const facteur = cuisson[cle].multiplier_dans_le_site
  // l'atlas de la pierre (étape L2) est cuit à l'échelle de l'atlas principal : un seul facteur pour les deux
  if (cle === 'atlas' && cuisson.atlas_detail?.multiplier_dans_le_site !== facteur) {
    throw new Error(`atlas de détail : facteur ${cuisson.atlas_detail?.multiplier_dans_le_site}, attendu ${facteur}`)
  }
  const unlit = doc.createExtension(KHRMaterialsUnlit)
  const cuites = new Set()
  for (const mat of doc.getRoot().listMaterials()) {
    if (!mat.getName().startsWith('MAT_CUISSON_')) continue
    mat.setBaseColorFactor([facteur, facteur, facteur, 1])
    mat.setExtension('KHR_materials_unlit', unlit.createUnlit())
    cuites.add(mat)
  }
  if (cuites.size !== attendues) throw new Error(`matières cuites attendues : ${attendues}, trouvées : ${cuites.size}`)
  for (const prim of doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives())) {
    if (!cuites.has(prim.getMaterial())) continue
    prim.setAttribute('NORMAL', null)
    if (prim.getMaterial().getName() === 'MAT_CUISSON_SOMMETS' && !prim.getAttribute('COLOR_0')) {
      throw new Error('objet cuit par sommet sans COLOR_0 : la lumière cuite manque')
    }
    // un atlas dont l'image n'a pas été trouvée à l'export sortirait gris uni, sans erreur du validateur
    if (prim.getMaterial().getName() !== 'MAT_CUISSON_SOMMETS' && !prim.getMaterial().getBaseColorTexture()) {
      throw new Error(`${prim.getMaterial().getName()} sans texture : image de la cuisson introuvable à l'export`)
    }
  }
  return facteur
}

/** Cuir de la chaise (éclairé par le site) : rugosité fixe ; à 1 024 px ses trois cartes pesaient 3 Mo. */
function allegerCuir(doc) {
  const mat = doc.getRoot().listMaterials().find((m) => m.getName() === 'MAT_CUIR')
  if (!mat) throw new Error('MAT_CUIR absente de interior.glb')
  mat.setMetallicRoughnessTexture(null)
  mat.setRoughnessFactor(0.75) // carte ramenée dans [0,5 ; 1] par materiaux.py : moyenne ≈ 0,75
  mat.setMetallicFactor(0)
}

/**
 * Flammes : la matière n'utilise pas la couleur de sommet comme couleur de base, alors l'exporteur de Blender ajoute un
 * COLOR_0 blanc factice (option export_all_vertex_colors) et range l'attribut CHALEUR en COLOR_1. On remet CHALEUR en
 * COLOR_0 : le shader des flammes du site la lit dans vColor.
 */
function chaleurEnCouleur0(doc) {
  const prims = doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives()).filter((p) => p.getMaterial()?.getName() === 'EMI_FEU')
  if (prims.length === 0) throw new Error('EMI_FEU absente de interior.glb')
  for (const p of prims) {
    const [blanc, chaleur] = [p.getAttribute('COLOR_0'), p.getAttribute('COLOR_1')]
    if (!chaleur) throw new Error('FEU sans COLOR_1 : CHALEUR absente')
    const [min, max] = [blanc?.getMin([]) ?? [], blanc?.getMax([]) ?? []]
    if (blanc && min.some((v, i) => v !== max[i])) throw new Error('FEU : COLOR_0 n’est pas le blanc factice attendu')
    p.setAttribute('COLOR_0', chaleur)
    p.setAttribute('COLOR_1', null)
  }
  return `CHALEUR en COLOR_0 (${prims.length} primitive)`
}

/**
 * Glace des stalactites sans transmission : une seule matière à transmission oblige three.js à redessiner toute la
 * scène opaque dans une texture à chaque image (deux fois plus d'appels de dessin) pour 850 triangles.
 */
function glaceSansTransmission(doc) {
  const glace = doc.getRoot().listMaterials().find((m) => m.getName() === 'MAT_GLACE')
  if (!glace) throw new Error('MAT_GLACE absente de exterior.glb')
  glace.setExtension('KHR_materials_transmission', null)
  glace.setExtension('KHR_materials_ior', null)
  return 'transmission retirée'
}

/** Entrée de la texture de données du terrain dans cuisson.json. */
function infosDonneesTerrain() {
  return JSON.parse(readFileSync(join(RACINE, 'blender', 'bake', 'cuisson.json'), 'utf8')).donnees_terrain
}

/** Texture de données du terrain → occlusion de MAT_TERRAIN sur TEXCOORD_1. */
function ajouterDonneesTerrain(doc) {
  const infos = infosDonneesTerrain()
  if (!infos || infos.uv !== 'UV_DONNEES') throw new Error('cuisson.json : texture de données du terrain absente ou ancienne (lancer cuisson_terrain.py)')
  const mat = doc.getRoot().listMaterials().find((m) => m.getName() === 'MAT_TERRAIN')
  const prims = doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives()).filter((p) => p.getMaterial() === mat)
  if (!mat || prims.length === 0 || prims.some((p) => !p.getAttribute('TEXCOORD_1'))) throw new Error('MAT_TERRAIN sans TEXCOORD_1 (UV_DONNEES)')
  const tex = doc.createTexture('donnees-terrain').setMimeType('image/png').setImage(readFileSync(join(RACINE, infos.fichier)))
  mat.setOcclusionTexture(tex)
  mat.getOcclusionTextureInfo().setTexCoord(1)
  mat.setOcclusionStrength(1)
  return { texture: `${infos.taille}×${infos.taille}`, moyennes: infos.moyennes }
}

/**
 * Texture de données du terrain en RGBA. gltf-transform encode une texture d'occlusion sur le seul canal R (le glTF
 * n'y lit que R) : la première version de l'étape J sortait en UASTC « RRR », sans la roche (G), le chemin (B) ni la
 * variation (A), et la visionneuse voyait de la roche partout. On réencode donc l'image réduite (PNG, avant KTX2)
 * avec ktx create en R8G8B8A8, linéaire, et on la remet dans le GLB. Puis on la décode et on compare la moyenne de
 * chaque canal à celle de la cuisson : un écart arrête l'optimisation.
 */
async function donneesTerrainRgba(io, avantKtx, apresKtx) {
  const nom = 'donnees-terrain'
  const trouver = (doc) => doc.getRoot().listTextures().find((t) => t.getName() === nom)
  const png = trouver(await io.read(avantKtx))
  if (png?.getMimeType() !== 'image/png') throw new Error(`${nom} : PNG introuvable avant KTX2`)
  const [entree, ktx2, decodee] = ['.png', '.ktx2', '-decodee.png'].map((ext) => join(TRAVAIL, `${nom}${ext}`))
  for (const f of [ktx2, decodee]) rmSync(f, { force: true }) // ktx refuse d'écrire sur un fichier existant
  writeFileSync(entree, png.getImage())
  execFileSync('ktx', ['create', '--format', 'R8G8B8A8_UNORM', '--assign-tf', 'linear', '--generate-mipmap', ...UASTC_KTX, entree, ktx2])
  const doc = await io.read(apresKtx)
  const tex = trouver(doc)
  if (tex?.getMimeType() !== 'image/ktx2') throw new Error(`${nom} : KTX2 introuvable après UASTC`)
  tex.setImage(readFileSync(ktx2))
  await io.write(apresKtx, doc)
  // Contrôle : décodage en RGBA 8 bits, moyennes comparées à la cuisson (image de 2 048 px avant réduction)
  execFileSync('ktx', ['extract', '--transcode', 'rgba8', ktx2, decodee])
  const { channels } = await sharp(decodee).stats()
  const attendues = infosDonneesTerrain().moyennes
  const mesurees = Object.fromEntries(['R', 'G', 'B', 'A'].map((c, i) => [c, Math.round((channels[i]?.mean ?? 0) / 0.255) / 1000]))
  const ecarts = Object.keys(attendues).filter((c) => Math.abs(mesurees[c] - attendues[c]) > TOLERANCE_CANAL)
  if (channels.length !== 4 || ecarts.length > 0) {
    throw new Error(`${nom} décodée : moyennes ${JSON.stringify(mesurees)}, attendues ${JSON.stringify(attendues)}`)
  }
  return { format: 'UASTC RGBA, linéaire', moyennes_decodees: mesurees, moyennes_cuisson: attendues }
}

// ---------------------------------------------------------------- détail du terrain près de la cabane (étape L2)

const lin = (c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4)
// Neige : photo snow_02 (couleur passée en gris) ; roche : la texture grise de Blender (aerial_rocks_02, 1K, déjà
// ramenée à l'albédo de la roche). Tuiles et contraste comme MAT_TERRAIN dans Blender (materiaux_exterieur.py).
const DETAIL_TERRAIN = {
  // 1 024 px sur ordinateur aussi (décision du 16/12/2026) : le test en 2 048 px coûtait 3,3 Mo
  // tuile_loin_m, part_loin : la même photo relue à 14 m et mêlée à 35 % contre la répétition (Blender y mêle
  // neige-loin-couleur.jpg ; ici sans texture de plus)
  // normales : celles de la neige de la cabane (texture « neige-normale », même photo snow_02, 512 px), partagées. Une
  // carte à part en 2K coûtait 4,9 Mo pour un relief de force 0,22 (comparaison dans making-of/phase-03/etape-l2.md)
  neige: { couleur: 'blender/source/polyhaven/snow_02/snow_02_diff_2k.jpg', normale: 'neige-normale', taille: 1024, tuile_m: 3, contraste: 0.45,
    tuile_loin_m: 14, part_loin: 0.35,
    relief: 0.22 }, // force des normales de la neige dans Blender
  // roche en tuile de 4 m (taille selon la variante : 512 px, 128 texels par mètre, pour les affleurements vus à
  // ARRIVÉE, à 20 m et plus)
  roche: { couleur: 'blender/textures/scene/roche-couleur.jpg', tuile_m: 4 },
  // Zone proche : détail plein jusqu'à 35 m du centre de la cabane, fondu jusqu'à 50 m (au-delà : le terrain validé)
  // milieu de la cabane en coordonnées glTF : façade à z 0,55 (ANCHOR_DOOR), 6 m de profondeur (scene-cotes.json)
  centre_xz: [0, -2.45], rayons_m: [35, 50],
}

/** Image en gris (luminance), JPEG ; renvoie aussi sa luminance linéaire moyenne (le site divise par elle). */
async function grisJpeg(fichier, taille) {
  const { data, info } = await sharp(join(RACINE, fichier)).resize(taille, taille).removeAlpha().raw().toBuffer({ resolveWithObject: true })
  const n = info.width * info.height
  const gris = Buffer.alloc(n)
  let somme = 0
  for (let i = 0; i < n; i++) {
    const l = 0.2126 * lin(data[3 * i] / 255) + 0.7152 * lin(data[3 * i + 1] / 255) + 0.0722 * lin(data[3 * i + 2] / 255)
    somme += l
    gris[i] = Math.round((l <= 0.0031308 ? l * 12.92 : 1.055 * l ** (1 / 2.4) - 0.055) * 255)
  }
  const image = await sharp(gris, { raw: { width: info.width, height: info.height, channels: 1 } }).jpeg({ quality: 90 }).toBuffer()
  return { image, moyenne: Math.round((somme / n) * 1e4) / 1e4 }
}

/**
 * MAT_TERRAIN reçoit : la neige (couleur de base, tuile de 3 m ; normales partagées avec la neige de la cabane)
 * et la roche (tuile de 4 m) dans l'emplacement émissif, facteur 0 : un lecteur glTF ordinaire n'y voit aucune
 * émission ; la visionneuse la lit comme couleur de la roche (le glTF n'a pas d'emplacement pour une seconde couleur).
 * Réglages en extras (userData).
 */
async function ajouterDetailTerrain(doc, tailleRoche) {
  const mat = doc.getRoot().listMaterials().find((m) => m.getName() === 'MAT_TERRAIN')
  if (!mat) throw new Error('MAT_TERRAIN absente de exterior.glb')
  const transformation = doc.createExtension(KHRTextureTransform)
  const tuile = (info, m) => info.setTexCoord(0).setExtension('KHR_texture_transform', transformation.createTransform().setScale([1 / m, 1 / m]))
  const { neige, roche } = DETAIL_TERRAIN
  const neigeCouleur = await grisJpeg(neige.couleur, neige.taille)
  const rocheCouleur = await grisJpeg(roche.couleur, tailleRoche)
  const texture = (nom, image) => doc.createTexture(nom).setMimeType('image/jpeg').setImage(image)
  mat.setBaseColorTexture(texture('terrain-detail-couleur', neigeCouleur.image))
  tuile(mat.getBaseColorTextureInfo(), neige.tuile_m)
  const normale = doc.getRoot().listTextures().find((t) => t.getName() === neige.normale)
  if (!normale) throw new Error(`${neige.normale} absente de exterior.glb : pas de normales pour le terrain`)
  mat.setNormalTexture(normale).setNormalScale(neige.relief)
  tuile(mat.getNormalTextureInfo(), neige.tuile_m)
  mat.setEmissiveTexture(texture('terrain-detail-roche', rocheCouleur.image)).setEmissiveFactor([0, 0, 0])
  tuile(mat.getEmissiveTextureInfo(), roche.tuile_m)
  const detail = { neige_moyenne: neigeCouleur.moyenne, roche_moyenne: rocheCouleur.moyenne, contraste_neige: neige.contraste,
    neige_loin: [neige.tuile_m / neige.tuile_loin_m, neige.part_loin],
    centre_xz: DETAIL_TERRAIN.centre_xz, rayons_m: DETAIL_TERRAIN.rayons_m }
  mat.setExtras({ ...mat.getExtras(), detail_terrain: detail })
  return detail
}

// ---------------------------------------------------------------- scènes

/** Les deux scènes du site pour une variante. */
function scenes(v) {
  return [
    {
      nom: 'exterior', entree: 'exterior.glb', sortie: join(v.dossier, 'exterior.glb'), instances: true, donneesTerrain: true,
      preparer: async (doc) => ({ terrain: ajouterDonneesTerrain(doc), glace: glaceSansTransmission(doc),
        detail_terrain: await ajouterDetailTerrain(doc, v.rocheTerrain) }),
      // animés ou traités à part par le site : porte (pivot), vitre et son imposteur, plan chaud derrière la porte,
      // liserés allumés pendant la genèse, genèse, chemin, terrain (son propre shader)
      aPart: ['PORTE', 'FENETRE', 'FENETRE_IMPOSTEUR', 'PORTE_INTERIEUR', 'JOINTS', 'CABANE_FILAIRE', 'CABANE_POINTS', 'PATH_AVATAR', 'TERRAIN'],
      // Texture de données à 1 024 px (11,5 cm par texel) ; lanterne et pierre de la cheminée (vues à 8 m ou plus,
      // dans la brume) à 256 px ; bois et neige de la cabane à 512 px ; rochers à 512 px sur ordinateur (à 1 024 px,
      // 1,7 Mo par rocher pour des rochers vus à 35 m et plus), 256 sur mobile. Le motif de gltf-transform se cherche
      // n'importe où dans le nom : les textures du détail du terrain (terrain-detail-*) n'ont pas « neige- » dans le
      // leur, elles arrivent à leur taille
      tailles: [['donnees-terrain', 1024], ['lanterne*', 256], ['pierre-*', 256], ['rocher-*', v.rochers], ['bloc-*', v.rochers], ['bois-*', 512], ['neige-*', 512]],
    },
    {
      nom: 'interior', entree: 'interior.glb', sortie: join(v.dossier, 'interior.glb'), instances: false,
      // trois matières cuites : atlas principal, atlas de la pierre (1 024 px dès Blender), sommets
      preparer: (doc) => ({ facteur_de_lumiere: preparerCuites(doc, 3), cuir: allegerCuir(doc) ?? 'rugosité fixe 0,75',
        flammes: chaleurEnCouleur0(doc) }),
      // la chaise pivote (ANCHOR_SEAT est son enfant) ; le site fait scintiller le feu et change l'image de l'écran
      aPart: ['CHAISE_BASE', 'CHAISE_PIVOT', 'PLAN_OMBRE_CHAISE', 'FEU', 'BRAISES', 'ECRAN_DALLE'],
      tailles: [['cuir*', 512], ...(v.atlasPrincipal < 2048 ? [['CUISSON_INTERIEUR*', v.atlasPrincipal]] : [])],
    },
  ]
}

const SPHERE = {
  nom: 'sphere-controle', entree: 'sphere-controle.glb', sortie: join(DEV, 'sphere-controle.glb'), instances: false, horsSite: true,
  preparer: (doc) => ({ facteur_de_lumiere: preparerCuites(doc, 1, 'sphere_controle') }), aPart: [], tailles: [],
}

async function optimiser(io, scene, prefixe = '') {
  const doc = await io.read(join(EXPORT, scene.entree))
  const avant = compter(doc)
  const preparation = await scene.preparer(doc)
  const aPart = new Set(scene.aPart)
  const etapes = []
  if (scene.instances) etapes.push(instance({ min: 2 }))
  // cleanup: false : par défaut, join() enchaîne un prune() qui supprime les nœuds vides, donc toutes les ancres
  etapes.push(joindre({ keepNamed: false, cleanup: false, filter: (node) => !aPart.has(node.getName()) }), dedup(), prune({ keepLeaves: true, keepAttributes: true }))
  await doc.transform(...etapes)
  let courant = join(TRAVAIL, `${prefixe}${scene.nom}-1-fusion.glb`)
  await io.write(courant, doc)
  for (const [i, [motif, taille]] of scene.tailles.entries()) {
    const suivant = join(TRAVAIL, `${prefixe}${scene.nom}-2-taille-${i}.glb`)
    gltfTransform(['resize', courant, suivant, '--pattern', motif, '--width', String(taille), '--height', String(taille)])
    courant = suivant
  }
  const ktx = join(TRAVAIL, `${prefixe}${scene.nom}-3-uastc.glb`)
  gltfTransform([UASTC[0], courant, ktx, ...UASTC.slice(1)])
  if (scene.donneesTerrain) preparation.donnees_terrain_ktx2 = await donneesTerrainRgba(io, courant, ktx)
  gltfTransform([MESHOPT[0], ktx, scene.sortie, ...MESHOPT.slice(1)])
  const validation = await valider(scene.sortie)
  const fin = await io.read(scene.sortie)
  return { nom: scene.nom, fichier: scene.sortie.slice(RACINE.length + 1).replaceAll('\\', '/'), octets: statSync(scene.sortie).size,
    objets_avant: avant.appels, preparation, ...compter(fin), textures: textures(fin), validation, horsSite: !!scene.horsSite }
}

// ---------------------------------------------------------------- tableau

const budgetTexte = (octets) => (octets ? `budget ${octets / MIO} Mo` : 'pas de budget propre')

/** Tableau d'une variante, total et contrôles de ses budgets. */
function bilan(v, site, avatars) {
  const lignes = ['| Élément | Poids | Mémoire GPU | Triangles | Appels de dessin |', '|---|---|---|---|---|']
  for (const s of site) {
    for (const t of s.textures) lignes.push(`| ${s.nom} · texture ${t.nom} (${t.taille}) | ${ko(t.octets)} | ${ko(t.gpu_octets)} | | |`)
    const gpu = s.textures.reduce((n, t) => n + t.gpu_octets, 0)
    lignes.push(`| **${s.nom}.glb, tout compris** | **${ko(s.octets)}** (${budgetTexte(v.budgets[s.nom])}) | ${ko(gpu)} | **${s.triangles.toLocaleString('fr-FR')}** | **${s.appels}** |`)
  }
  for (const a of avatars) lignes.push(`| ${a.fichier} (${a.role}) | ${ko(a.octets)} | ${ko(a.gpu_octets)} | ${a.triangles.toLocaleString('fr-FR')} | ${a.appels} |`)
  const tout = [...site, ...avatars]
  const total = {
    octets: tout.reduce((n, s) => n + s.octets, 0),
    gpu_octets: tout.reduce((n, s) => n + (s.gpu_octets ?? s.textures.reduce((m, t) => m + t.gpu_octets, 0)), 0),
    triangles: tout.reduce((n, s) => n + s.triangles, 0),
    appels: tout.reduce((n, s) => n + s.appels, 0),
  }
  lignes.push(`| **Total avant l'accueil** | **${mo(total.octets)}** (${budgetTexte(v.budgets.avant_accueil)}) | **${mo(total.gpu_octets)}** (budget 150 Mo) | **${total.triangles.toLocaleString('fr-FR')}** | **${total.appels}** (budget 150) |`)
  const verdicts = {}
  for (const [cle, octets] of Object.entries(v.budgets)) {
    const mesure = cle === 'avant_accueil' ? total.octets : site.find((s) => s.nom === cle).octets
    verdicts[`${cle}_sous_${octets / MIO}_mo`] = mesure <= octets
  }
  Object.assign(verdicts, {
    appels_sous_150: total.appels <= BUDGETS_COMMUNS.appels,
    textures_sous_150_mo: total.gpu_octets <= BUDGETS_COMMUNS.gpu_octets,
    validation_sans_erreur: site.every((s) => s.validation.erreurs === 0),
  })
  return { lignes, total, verdicts }
}

async function main() {
  for (const d of [TRAVAIL, DEV, ...VARIANTES.map((v) => v.dossier)]) mkdirSync(d, { recursive: true })
  const io = await lecteur()
  const avatars = []
  for (const [fichier, role] of Object.entries(AVATARS)) {
    const chemin = join(MODELES, fichier)
    const doc = await io.read(chemin)
    avatars.push({ fichier, role, octets: statSync(chemin).size, ...compter(doc), gpu_octets: textures(doc).reduce((n, t) => n + t.gpu_octets, 0) })
  }
  const sphere = await optimiser(io, SPHERE)
  const rapport = { budgets: { communs: BUDGETS_COMMUNS }, avatars, sphere_controle: sphere, variantes: {} }
  const md = ['# Phase 03 · Budgets des scènes', '',
    'Généré par `node scripts/scene-optimiser.mjs` ; détail dans `poids.json`. Mémoire GPU : KTX2 UASTC transcodé à 1 octet par texel, plus un tiers pour les mipmaps. Triangles des rochers et sapins comptés une fois par instance. Les deux variantes ont les mêmes maillages ; le site choisira l\'une ou l\'autre à l\'exécution (phase 05).', '']
  let toutBon = sphere.validation.erreurs === 0
  for (const v of VARIANTES) {
    const site = []
    for (const scene of scenes(v)) site.push(await optimiser(io, scene, `${v.nom}-`))
    const { lignes, total, verdicts } = bilan(v, site, avatars)
    rapport.budgets[v.nom] = v.budgets
    rapport.variantes[v.nom] = { dossier: v.dossier.slice(RACINE.length + 1).replaceAll('\\', '/'), scenes: site, total, verdicts }
    toutBon &&= Object.values(verdicts).every(Boolean)
    md.push(`## Variante ${v.nom} (\`${rapport.variantes[v.nom].dossier}/\`)`, '', ...lignes, '',
      '| Contrôle | Résultat |', '|---|---|',
      ...Object.entries(verdicts).map(([k, ok]) => `| ${k.replaceAll('_', ' ')} | ${ok ? 'oui' : '**non**'} |`),
      ...site.map((s) => `| validation ${s.nom} (gltf-validator) | ${s.validation.erreurs} erreur, ${s.validation.avertissements} avertissement(s) |`), '')
    for (const l of lignes) journal(`${v.nom} ${l}`)
    journal(`${v.nom} ${JSON.stringify(verdicts)}`)
    for (const s of site) journal(`${v.nom} ${s.nom} : validation ${JSON.stringify(s.validation)}`)
  }
  writeFileSync(join(MAKING, 'poids.json'), `${JSON.stringify(rapport, null, 2)}\n`)
  writeFileSync(join(MAKING, 'budgets.md'), md.join('\n'))
  if (!toutBon) {
    erreur('budget dépassé ou validation en erreur : voir making-of/phase-03/budgets.md')
    process.exitCode = 1
  }
}

await main()
