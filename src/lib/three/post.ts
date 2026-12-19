// Post-traitement (composeur de three/addons, comme la visionneuse validée en phase 03) :
// scène → lueur (bloom sélectif : seules les sources de lumière brillent, × 2/3) → SMAA (antialias coupé sur le
// renderer) → vignettage doux (design/ambiance.json) → sortie (tone mapping AgX et sRGB). Le grain est celui du DOM.
import type * as THREE from 'three'
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js'
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js'
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js'
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js'
import { SMAAPass } from 'three/addons/postprocessing/SMAAPass.js'

import ambiance from '@design/ambiance.json'

import { creerLueur } from '../../../dev/lueur.mjs'
import { appliquerAmbiance } from './eclairage'
import { mesures } from './mesures'
import type { Monde } from './monde'

const VIGNETTE = ambiance.choisi.valeurs.post.vignette

/**
 * Vignettage de la DA (phase 01) : la formule de la bibliothèque postprocessing, effet Vignette, technique par défaut,
 * la même que facteurVignette (design/src/lib/scene.mjs, testée) : la couleur linéaire est multipliée par
 * smoothstep(0,8 ; décalage × 0,799 ; distance au centre × (obscurité + décalage)). Le VignetteShader de three.js
 * (« Eskil ») ne convient pas : il mélange l'image avec un gris (1 − obscurité) et éclaircit donc les nuits.
 * smoothstep est écrit à la main : GLSL ne garantit pas le cas bord0 > bord1.
 */
const VignetteDA = {
  name: 'VignetteDA',
  uniforms: {
    tDiffuse: { value: null },
    decalage: { value: VIGNETTE.decalage },
    obscurite: { value: VIGNETTE.obscurite },
  },
  vertexShader: /* glsl */ `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }`,
  fragmentShader: /* glsl */ `
    uniform sampler2D tDiffuse;
    uniform float decalage;
    uniform float obscurite;
    varying vec2 vUv;
    void main() {
      vec4 texel = texture2D(tDiffuse, vUv);
      float x = distance(vUv, vec2(0.5)) * (obscurite + decalage);
      float t = clamp((x - 0.8) / (decalage * 0.799 - 0.8), 0.0, 1.0);
      gl_FragColor = vec4(texel.rgb * t * t * (3.0 - 2.0 * t), texel.a);
    }`,
}

export interface PostTraitement {
  /** une image complète : lueur, puis composeur ; mesures écrites au passage */
  rendre: () => void
  setSize: (largeur: number, hauteur: number, dpr: number) => void
  liberer: () => void
}

export function creerPostTraitement(
  renderer: THREE.WebGLRenderer,
  scene: THREE.Scene,
  camera: THREE.Camera,
  monde: Monde,
): PostTraitement {
  const lueur = creerLueur(renderer, scene, camera)
  const composeur = new EffectComposer(renderer)
  const rendu = new RenderPass(scene, camera)
  // appels de dessin de la scène seule (la lueur et le post-traitement viennent en plus)
  const rendreScene = rendu.render.bind(rendu)
  rendu.render = (...args: Parameters<RenderPass['render']>) => {
    const avant = renderer.info.render.calls
    rendreScene(...args)
    mesures.appelsScene = renderer.info.render.calls - avant
  }
  const vignette = new ShaderPass(VignetteDA)
  composeur.addPass(rendu)
  composeur.addPass(lueur.melange)
  composeur.addPass(new SMAAPass())
  composeur.addPass(vignette)
  composeur.addPass(new OutputPass())
  monde.bloom = lueur.bloom
  if (!Number.isNaN(monde.t)) appliquerAmbiance(monde, monde.t, renderer, lueur.bloom)

  return {
    rendre: () => {
      renderer.info.reset()
      lueur.rendre()
      composeur.render()
      mesures.appels = renderer.info.render.calls
      mesures.triangles = renderer.info.render.triangles
    },
    setSize: (largeur, hauteur, dpr) => {
      composeur.setPixelRatio(dpr)
      composeur.setSize(largeur, hauteur)
      lueur.setSize(largeur, hauteur)
    },
    liberer: () => {
      monde.bloom = null
      composeur.dispose()
      lueur.bloom.dispose()
    },
  }
}
