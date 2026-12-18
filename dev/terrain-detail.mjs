// Test L2 (phase 03) : terrain détaillé près de la cabane, comme MAT_TERRAIN dans Blender (materiaux_exterieur.terrain).
// La visionneuse validée mélange deux couleurs unies selon la roche brute (canal G de la texture de données) : bords
// flous, taches sombres sans matière. Ici, jusqu'à rayons_m[0] du centre de la cabane (fondu jusqu'à rayons_m[1]) :
// - neige : couleur de la DA × photo snow_02 (2K, tuile de 3 m, relue à 14 m et mêlée à 35 % contre la répétition,
//   contraste 0,45 comme Blender) ; normales 2K (force 0,22) ;
// - roche : bord net comme dans Blender (plage 0,42 → 0,62 sur G + deux bruits), texture de roche (tuile de 4 m,
//   lue dans l'emplacement émissif, facteur 0), plaques de neige posées dans la roche.
// Au-delà : le calcul de la visionneuse validée, inchangé. Réglages : userData.detail_terrain (scene-optimiser.mjs).

import * as THREE from 'three'

import { retoucher } from './lib/shader.mjs'

const BRUIT = /* glsl */ `
  float hachage( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
  // bruit de valeur lissé, centré sur 0 (comme _bruit_centre de Blender, à une octave)
  float bruitCentre( vec2 p ) {
    vec2 i = floor( p ), f = fract( p ), w = f * f * ( 3.0 - 2.0 * f );
    return mix( mix( hachage( i ), hachage( i + vec2( 1.0, 0.0 ) ), w.x ),
                mix( hachage( i + vec2( 0.0, 1.0 ) ), hachage( i + vec2( 1.0, 1.0 ) ), w.x ), w.y ) - 0.5;
  }`

/** Vrai si la matière du terrain porte les textures du test L2. */
export function aDetailTerrain(mat) {
  return Boolean(mat.map && mat.emissiveMap && mat.userData?.detail_terrain)
}

/** Shader du terrain détaillé ; `communs` : uniformes partagés de la visionneuse (uNeige, uRoche). */
export function matiereTerrainDetail(mat, communs) {
  const d = mat.userData.detail_terrain
  const uniformes = {
    uNeige: communs.neige, uRoche: communs.roche,
    uCentre: { value: new THREE.Vector2(...d.centre_xz) },
    uRayons: { value: new THREE.Vector2(...d.rayons_m) },
    uMoyennes: { value: new THREE.Vector2(d.neige_moyenne, d.roche_moyenne) },
    uContraste: { value: d.contraste_neige },
    uLoin: { value: new THREE.Vector2(...d.neige_loin) }, // (rapport des tuiles, part de la tuile lointaine)
  }
  mat.aoMapIntensity = 0 // l'occlusion touche toute la lumière : appliquée dans la couleur, plus bas
  mat.customProgramCacheKey = () => 'terrain-detail'
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, uniformes)
    shader.vertexShader = retoucher(shader.vertexShader, [
      ['#include <common>', '#include <common>\nvarying vec3 vPosMonde;'],
      ['#include <begin_vertex>', '#include <begin_vertex>\nvPosMonde = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;'],
    ])
    shader.fragmentShader = retoucher(shader.fragmentShader, [
      ['#include <common>', `#include <common>
        uniform vec3 uNeige; uniform vec3 uRoche; uniform vec2 uCentre; uniform vec2 uRayons; uniform vec2 uMoyennes;
        uniform float uContraste; uniform vec2 uLoin; varying vec3 vPosMonde;${BRUIT}`],
      ['#include <map_fragment>', `
        vec4 donnees = texture2D( aoMap, vAoMapUv );
        float proche = 1.0 - smoothstep( uRayons.x, uRayons.y, distance( vPosMonde.xz, uCentre ) );
        vec2 m = vPosMonde.xz;
        // neige : photo ramenée à une moyenne de 1, contraste réduit comme dans Blender
        float photo = mix( texture2D( map, vMapUv ).r, texture2D( map, vMapUv * uLoin.x ).r, uLoin.y ) / uMoyennes.x;
        vec3 neige = uNeige * ( 1.0 + proche * uContraste * ( photo - 1.0 ) );
        // roche : bord cassé par deux bruits (0,35 et 1,6 par mètre) puis plage 0,42 → 0,62
        float bord = 0.6 * bruitCentre( m * 0.35 ) + 0.3 * bruitCentre( m * 1.6 );
        float nette = smoothstep( 0.42, 0.62, donnees.g + bord );
        float tache = bruitCentre( m * 0.9 ) + 0.5 * bruitCentre( m * 3.0 );
        nette *= 1.0 - 0.8 * smoothstep( -0.06, 0.06, tache - 0.1 * donnees.g ); // plaques de neige dans la roche
        float masque = mix( donnees.g, nette, proche );
        vec3 roche = uRoche * mix( 1.0, texture2D( emissiveMap, vEmissiveMapUv ).r / uMoyennes.y, proche );
        diffuseColor.rgb = mix( neige, roche, masque ) * ( 0.94 + 0.12 * donnees.a ) * ( 1.0 - 0.18 * donnees.b )
          * mix( 1.0, donnees.r, 0.85 );`],
    ])
  }
}
