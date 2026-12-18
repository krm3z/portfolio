// Bloom sélectif de la visionneuse : seules les sources de lumière brillent (DA, section D : « bloom uniquement sur
// l'ambre »). Un bloom sur toute l'image faisait briller aussi les surfaces éclairées : la manche de l'avatar, éclairée
// de biais par l'écran, prenait un halo blanc. On rend la scène une seconde fois avec tout le reste en noir (il cache
// encore ce qui est derrière lui), on floute ce rendu (UnrealBloomPass), puis on l'ajoute à l'image.

import * as THREE from 'three'
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js'
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js'
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js'
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js'

const NOIR = new THREE.MeshBasicMaterial({ color: 0x000000, fog: false })

/** Source de lumière : matière émissive (fenêtre, lanterne, écran, lampe, braises) ou marquée lueur (flammes). */
export function estSourceDeLumiere(m) {
  if (m.userData?.lueur) return true
  return Boolean(m.emissive) && m.emissiveIntensity > 0 && m.emissive.r + m.emissive.g + m.emissive.b > 0
}

const MELANGE = {
  uniforms: { tDiffuse: { value: null }, tLueur: { value: null } },
  vertexShader: /* glsl */ `
    varying vec2 vUv;
    void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }`,
  fragmentShader: /* glsl */ `
    uniform sampler2D tDiffuse;
    uniform sampler2D tLueur;
    varying vec2 vUv;
    void main() { gl_FragColor = texture2D( tDiffuse, vUv ) + vec4( texture2D( tLueur, vUv ).rgb, 0.0 ); }`,
}

/**
 * Renvoie { bloom, melange, rendre, setSize } : `rendre()` avant le composeur principal ; `melange` est la passe à
 * placer entre la scène et la sortie ; `bloom` reçoit les réglages de l'ambiance (intensité, rayon, seuil).
 */
export function creerLueur(renderer, scene, camera) {
  const composeur = new EffectComposer(renderer)
  composeur.renderToScreen = false
  const bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), 1, 0.6, 0.9)
  composeur.addPass(new RenderPass(scene, camera))
  composeur.addPass(bloom)
  const melange = new ShaderPass(new THREE.ShaderMaterial(MELANGE), 'tDiffuse')
  melange.uniforms.tLueur.value = composeur.renderTarget2.texture // le bloom écrit dans le tampon de lecture

  function rendre() {
    const remis = []
    scene.traverse((o) => {
      if (o.isMesh && !(Array.isArray(o.material) ? o.material.some(estSourceDeLumiere) : estSourceDeLumiere(o.material))) {
        remis.push([o, 'material', o.material])
        o.material = NOIR
      } else if ((o.isLine || o.isPoints) && o.visible) {
        remis.push([o, 'visible', true]) // filaire et points de la genèse : ni source, ni cache
        o.visible = false
      }
    })
    composeur.render()
    for (const [o, cle, valeur] of remis) o[cle] = valeur
  }

  return { bloom, melange, rendre, setSize: (largeur, hauteur) => composeur.setSize(largeur, hauteur) }
}
