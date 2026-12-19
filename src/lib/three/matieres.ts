// Matières des scènes, reprises telles quelles de la visionneuse validée en phase 03 (dev/scene-viewer.mjs) :
// - extérieur éclairé par le code et recoloré par shader (terrain, masque de neige, rochers, neige du toit, vitre) ;
// - intérieur cuit (non éclairé) ; flammes et braises rejouées dans un shader (dev/lib/feu.mjs) ;
// - chemise de l'avatar baissée à 0,86 dans le shader (avatar.glb ne change pas).
import * as THREE from 'three'

import ambiance from '@design/ambiance.json'
import { adapterBraises, creerMatiereFeu } from '@visionneuse/feu.mjs'
import { retoucher } from '@visionneuse/shader.mjs'

import { aDetailTerrain, matiereTerrainDetail } from '../../../dev/terrain-detail.mjs'
import { type CleTeinte, lineaire, type Monde } from './monde'

type Standard = THREE.MeshStandardMaterial
type Retouches = ReadonlyArray<readonly [string, string]>

const NUIT = ambiance.choisi.valeurs

function retoucherFragments(shader: THREE.WebGLProgramParametersWithUniforms, retouches: Retouches): void {
  shader.fragmentShader = retoucher(shader.fragmentShader, retouches)
}

/** Terrain : neige ou roche (G), occlusion (R), chemin tassé 18 % plus sombre (B), variation ± 6 % (A). */
function matiereTerrain(mat: Standard, monde: Monde): void {
  mat.aoMapIntensity = 0 // l'occlusion touche toute la lumière : appliquée dans la couleur, plus bas
  mat.customProgramCacheKey = () => 'terrain'
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, { uNeige: monde.uniformes.neige, uRoche: monde.uniformes.roche })
    retoucherFragments(shader, [
      ['#include <common>', '#include <common>\nuniform vec3 uNeige;\nuniform vec3 uRoche;'],
      ['#include <map_fragment>', `#include <map_fragment>
        vec4 donnees = texture2D( aoMap, vAoMapUv );
        diffuseColor.rgb = mix( uNeige, uRoche, donnees.g ) * ( 0.94 + 0.12 * donnees.a ) * ( 1.0 - 0.18 * donnees.b )
          * mix( 1.0, donnees.r, 0.85 );`],
    ])
  }
}

/** Sapins et montagnes : COLOR_0 = masque de neige (0 sombre, 1 neige). */
function matiereMasqueNeige(mat: Standard, monde: Monde): void {
  const sombre = { value: lineaire(String(mat.userData.albedo_sombre)) }
  mat.vertexColors = true
  mat.customProgramCacheKey = () => 'masque-neige'
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, { uNeige: monde.uniformes.neige, uSombre: sombre })
    retoucherFragments(shader, [
      ['#include <common>', '#include <common>\nuniform vec3 uNeige;\nuniform vec3 uSombre;'],
      ['#include <color_fragment>', 'diffuseColor.rgb = mix( uSombre, uNeige, vColor.r );'],
    ])
  }
}

/** Rochers : neige sur les faces qui montent (normale du monde, cos > neige_dessus_cos). */
function matiereRocher(mat: Standard, monde: Monde): void {
  const seuil = { value: Number(mat.userData.neige_dessus_cos) }
  mat.customProgramCacheKey = () => 'rocher'
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, { uNeige: monde.uniformes.neige, uCos: seuil })
    retoucherFragments(shader, [
      ['#include <common>', '#include <common>\nuniform vec3 uNeige;\nuniform float uCos;'],
      ['#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        float monte = normalize( ( vec4( normal, 0.0 ) * viewMatrix ).xyz ).y;
        diffuseColor.rgb = mix( diffuseColor.rgb, uNeige, smoothstep( uCos - 0.06, uCos + 0.06, monte ) );`],
    ])
  }
}

/** Neige du toit et de la cheminée : reçoit en plus la lune rasante (liaison de lumière de Blender). */
function matiereNeigeRasante(mat: Standard, monde: Monde): void {
  mat.customProgramCacheKey = () => 'neige-rasante'
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, {
      uRasanteDirection: monde.uniformes.rasanteDirection,
      uRasanteCouleur: monde.uniformes.rasanteCouleur,
    })
    retoucherFragments(shader, [
      ['#include <common>', '#include <common>\nuniform vec3 uRasanteDirection;\nuniform vec3 uRasanteCouleur;'],
      ['#include <lights_fragment_end>', `#include <lights_fragment_end>
        reflectedLight.directDiffuse += uRasanteCouleur * saturate( dot( normal, uRasanteDirection ) )
          * BRDF_Lambert( material.diffuseColor );`],
    ])
  }
}

// Dégradé vertical de la vitre vue de dehors (phase 03, étape L) : × 1,55 au pied, × 0,68 au-delà de 45 % de sa
// hauteur ; la moyenne, pondérée par la surface, reste à 1,05 (le bas montre la pièce éclairée, le haut le toit).
const DEGRADE_VITRE = new THREE.Vector3(1.55, 0.68, 0.45)

/** Vitre : ambre émissif vue de dehors (face avant) ; vue de dedans, verre presque transparent sans émission. */
function matiereVitre(mat: Standard, maille: THREE.Object3D): void {
  const boite = new THREE.Box3().setFromObject(maille)
  const hauteur = { value: new THREE.Vector2(boite.min.y, boite.max.y) }
  const degrade = { value: DEGRADE_VITRE }
  // Émission de nuit tirée de design/ambiance.json (fenetre.emissif × emissionVitre = 0,18, réglage de la phase 03) :
  // même rendu que l'émission écrite dans exterior.glb, mais une seule source de vérité.
  mat.emissive.copy(lineaire(NUIT.fenetre.emissif))
  mat.emissiveIntensity = NUIT.fenetre.emissionVitre
  mat.side = THREE.DoubleSide
  mat.transparent = true
  // Une seule passe : sinon three.js dessine d'abord les faces arrière en sens inversé et la vitre vue de dedans
  // reçoit l'ambre de la face avant.
  mat.forceSinglePass = true
  mat.customProgramCacheKey = () => 'vitre'
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uHauteurVitre = hauteur
    shader.uniforms.uDegradeVitre = degrade
    shader.vertexShader = retoucher(shader.vertexShader, [
      ['#include <common>', '#include <common>\nvarying float vHauteur;'],
      ['#include <begin_vertex>', '#include <begin_vertex>\nvHauteur = ( modelMatrix * vec4( transformed, 1.0 ) ).y;'],
    ])
    // glTF n'a pas la transmission de Blender : la couleur de base ferait une surface grise mate éclairée par la
    // lune. On la retire sur la face extérieure : il reste l'émission ambre et le reflet.
    retoucherFragments(shader, [
      ['#include <common>', '#include <common>\nuniform vec2 uHauteurVitre;\nuniform vec3 uDegradeVitre;\nvarying float vHauteur;'],
      ['#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        float h = clamp( ( vHauteur - uHauteurVitre.x ) / ( uHauteurVitre.y - uHauteurVitre.x ), 0.0, 1.0 );
        totalEmissiveRadiance *= mix( uDegradeVitre.x, uDegradeVitre.y, smoothstep( 0.0, uDegradeVitre.z, h ) );
        if ( ! gl_FrontFacing ) { totalEmissiveRadiance = vec3( 0.0 ); diffuseColor.a = 0.12; }
        else diffuseColor.rgb = vec3( 0.0 );`],
    ])
  }
}

/** Objets cachés (dans les rendus de Blender aussi) et objets de la genèse. */
export const MASQUES = new Set(['FENETRE_IMPOSTEUR', 'PORTE_INTERIEUR'])
export const GENESE = new Set(['CABANE_FILAIRE', 'CABANE_POINTS'])
const GENESE_LUMINEUX = 4 // blanc × 4 : au-dessus de la brume du jour une fois tone-mappé (pas de bloom : réservé à l'ambre)

function cleDeTeinte(mat: Standard): CleTeinte | null {
  if (mat.name.startsWith('MAT_NEIGE')) return 'neige'
  if (mat.name === 'MAT_BOIS_EXTERIEUR') return 'bois'
  if (mat.userData.neige_dessus_cos || mat.name === 'MAT_PIERRE') return 'roche'
  return null
}

function adapterMatiereExterieure(mat: Standard, maille: THREE.Object3D, monde: Monde): void {
  const nom = mat.name
  if (nom === 'MAT_TERRAIN') {
    if (aDetailTerrain(mat)) matiereTerrainDetail(mat, monde.uniformes)
    else matiereTerrain(mat, monde)
  } else if (nom === 'MAT_SAPIN' || nom === 'MAT_MONTAGNES') matiereMasqueNeige(mat, monde)
  else if (mat.userData.neige_dessus_cos) matiereRocher(mat, monde)
  else if (nom === 'MAT_NEIGE_RASANTE') matiereNeigeRasante(mat, monde)
  else if (nom === 'MAT_VITRE') matiereVitre(mat, maille)
  const cle = cleDeTeinte(mat)
  if (cle && mat.userData.albedo_nuit) monde.teintes.push([mat, cle, String(mat.userData.albedo_nuit)])
  if ((nom === 'MAT_VITRE' || nom === 'EMI_LANTERNE') && mat.emissiveIntensity > 0) {
    monde.emissifsExterieurs.push([mat, mat.emissiveIntensity])
  }
}

/** Extérieur : matières recolorées, masques cachés, genèse en lignes et points blancs lumineux. */
export function adapterExterieur(racine: THREE.Object3D, monde: Monde): void {
  const faites = new Set<THREE.Material>()
  racine.updateMatrixWorld(true)
  const blanc = lineaire('#EDEDEA').multiplyScalar(GENESE_LUMINEUX)
  racine.traverse((o) => {
    if (MASQUES.has(o.name)) o.visible = false
    if (o instanceof THREE.LineSegments) {
      o.material = new THREE.LineBasicMaterial({ color: blanc, transparent: true, opacity: 0.85, fog: false })
      return
    }
    if (o instanceof THREE.Points) {
      o.material = new THREE.PointsMaterial({ color: blanc, size: 2, sizeAttenuation: false, fog: false })
      return
    }
    if (!(o instanceof THREE.Mesh)) return
    for (const mat of [o.material].flat() as THREE.Material[]) {
      if (faites.has(mat) || !(mat instanceof THREE.MeshStandardMaterial)) continue
      faites.add(mat)
      adapterMatiereExterieure(mat, o, monde)
    }
  })
}

/** Genèse (référence A1) : lignes et points visibles, maillages cachés ; l'inverse hors de la genèse. */
export function basculerGenese(racine: THREE.Object3D, genese: boolean): void {
  racine.traverse((o) => {
    if (o === racine) return
    if (GENESE.has(o.name)) o.visible = genese
    else if (o.name === 'PATH_AVATAR') o.visible = false // chemin de l'avatar : repère de la phase 05, jamais montré
    else if (o instanceof THREE.Mesh && !MASQUES.has(o.name)) o.visible = !genese
  })
}

/** Intérieur : flammes et braises rejouées dans un shader ; le reste est cuit ou éclairé tel quel. */
export function adapterInterieur(racine: THREE.Object3D): void {
  let feu = false
  racine.traverse((o) => {
    if (!(o instanceof THREE.Mesh) || Array.isArray(o.material)) return
    const mat = o.material as THREE.Material
    if (mat.name === 'EMI_FEU') {
      o.material = creerMatiereFeu(THREE, mat)
      feu = true
    } else if (mat.name === 'EMI_BRAISES' && mat instanceof THREE.MeshStandardMaterial) adapterBraises(THREE, mat)
  })
  if (!feu) throw new Error('EMI_FEU absente de interior.glb')
}

// Chemise (phase 03, étape L) : plus claire que dans Blender ; on la baisse dans le code. Elle partage la texture de
// l'argile avec la peau : on la reconnaît à ses os (tronc et bras) et à ses texels clairs. Tête et cou jamais touchés.
const FACTEUR_CHEMISE = 0.86
const OS_CHEMISE = /(Hips|Spine|Shoulder|Arm)/ // ForeArm compris ; Hand, Neck et Head exclus
const SEUILS_CHEMISE = [0.47, 0.58] as const // luminance linéaire du texel : sRGB ≈ 182 (peau la plus claire) → 200

/** Attribut `chemise` (0 ou 1) par sommet : 1 si l'os qui pèse le plus sur lui est un os du tronc ou des bras. */
function attributChemise(maille: THREE.SkinnedMesh): THREE.BufferAttribute {
  const noms = maille.skeleton.bones.map((b) => b.name)
  const indices = maille.geometry.getAttribute('skinIndex')
  const poids = maille.geometry.getAttribute('skinWeight')
  const chemise = new Float32Array(indices.count)
  for (let v = 0; v < indices.count; v++) {
    let fort = 0
    for (let k = 1; k < 4; k++) if (poids.getComponent(v, k) > poids.getComponent(v, fort)) fort = k
    const nom = noms[indices.getComponent(v, fort)] ?? ''
    chemise[v] = OS_CHEMISE.test(nom) && !nom.includes('Hand') ? 1 : 0
  }
  return new THREE.BufferAttribute(chemise, 1)
}

export function marquerChemise(racine: THREE.Object3D): void {
  racine.traverse((o) => {
    if (!(o instanceof THREE.SkinnedMesh) || Array.isArray(o.material)) return
    o.geometry.setAttribute('chemise', attributChemise(o))
    const mat = o.material as THREE.Material
    mat.customProgramCacheKey = () => 'avatar-chemise'
    mat.onBeforeCompile = (shader) => {
      shader.vertexShader = retoucher(shader.vertexShader, [
        ['#include <common>', '#include <common>\nattribute float chemise;\nvarying float vChemise;'],
        ['#include <begin_vertex>', '#include <begin_vertex>\nvChemise = chemise;'],
      ])
      retoucherFragments(shader, [
        ['#include <common>', '#include <common>\nvarying float vChemise;'],
        ['#include <map_fragment>', `#include <map_fragment>
          float clair = smoothstep( ${SEUILS_CHEMISE[0].toFixed(2)}, ${SEUILS_CHEMISE[1].toFixed(2)}, dot( diffuseColor.rgb, vec3( 0.2126, 0.7152, 0.0722 ) ) );
          diffuseColor.rgb *= mix( 1.0, ${FACTEUR_CHEMISE.toFixed(2)}, vChemise * clair );`],
      ])
    }
  })
}

/** Avatars : la sphère englobante de la pose de repos ne suit pas l'animation ; verres des lunettes sans profondeur. */
export function preparerAvatar(racine: THREE.Object3D): void {
  racine.traverse((o) => {
    if (o instanceof THREE.SkinnedMesh) o.frustumCulled = false
    if (o instanceof THREE.Mesh && !Array.isArray(o.material) && (o.material as THREE.Material).transparent) {
      ;(o.material as THREE.Material).depthWrite = false
    }
  })
}
