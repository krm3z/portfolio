// Suivi de la souris par la tête de l'avatar (phase 02, étape G) : fonctions pures, sans three.js,
// testées par Vitest (suivi-tete.test.mjs). La visionneuse convertit le résultat en THREE.Quaternion.
//
// Brief : rotation répartie entre le cou (40 %) et la tête (60 %), 35° au plus à gauche et à droite,
// 20° en haut et en bas, mouvement amorti. Quaternions notés [x, y, z, w], comme three.js.

export const LIMITE_LACET = 35 // degrés, gauche-droite
export const LIMITE_TANGAGE = 20 // degrés, haut-bas
export const PART_COU = 0.4
export const PART_TETE = 0.6
export const AMORTI = 0.055 // part du chemin parcourue en 1/60 s (skill add-mouse-driven-orbit)

const RAD = Math.PI / 180

/** Borne une valeur entre -max et +max. */
export function borner(valeur, max) {
  return Math.max(-max, Math.min(max, valeur))
}

/**
 * Angles visés à partir de la position du pointeur, normalisée de -1 à 1 (x vers la droite de l'écran,
 * y vers le haut). Pointeur à droite : l'avatar, tourné vers le visiteur, tourne la tête vers sa gauche.
 */
export function anglesVises(x, y) {
  return { lacet: borner(x, 1) * LIMITE_LACET, tangage: borner(y, 1) * LIMITE_TANGAGE }
}

/** Amorti indépendant de la fréquence d'affichage : même trajectoire à 30, 60 ou 144 images par seconde. */
export function amortir(courant, cible, dt) {
  const alpha = 1 - (1 - AMORTI) ** (dt * 60)
  return courant + (cible - courant) * alpha
}

/** Part de la rotation portée par chaque os. */
export function repartir({ lacet, tangage }) {
  return {
    cou: { lacet: lacet * PART_COU, tangage: tangage * PART_COU },
    tete: { lacet: lacet * PART_TETE, tangage: tangage * PART_TETE },
  }
}

export function multiplier(a, b) {
  const [ax, ay, az, aw] = a
  const [bx, by, bz, bw] = b
  return [
    aw * bx + ax * bw + ay * bz - az * by,
    aw * by - ax * bz + ay * bw + az * bx,
    aw * bz + ax * by - ay * bx + az * bw,
    aw * bw - ax * bx - ay * by - az * bz,
  ]
}

export function inverse([x, y, z, w]) {
  const n = x * x + y * y + z * z + w * w
  return [-x / n, -y / n, -z / n, w / n]
}

export function depuisAxeAngle([ax, ay, az], degres) {
  const l = Math.hypot(ax, ay, az)
  const s = Math.sin((degres * RAD) / 2) / l
  return [ax * s, ay * s, az * s, Math.cos((degres * RAD) / 2)]
}

/**
 * Rotation dans le repère de l'avatar (three.js : Y en haut, l'avatar regarde +Z, sa gauche est +X).
 * Lacet positif : la tête tourne vers +X ; tangage positif : elle se lève (rotation négative autour de X).
 */
export function rotationAvatar({ lacet, tangage }) {
  return multiplier(depuisAxeAngle([0, 1, 0], lacet), depuisAxeAngle([1, 0, 0], -tangage))
}

/**
 * Décalage à appliquer à la rotation locale d'un os (après le mélange des animations) pour qu'il tourne
 * de `rotation` dans le repère de l'avatar. Les axes des os de Mixamo ne sont pas ceux de l'avatar :
 * la rotation passe dans le repère du parent de l'os.
 *   monde' = R · monde = R · P · L  ⇒  L' = (P⁻¹ · R · P) · L
 * parentDansAvatar : rotation du parent de l'os, exprimée dans le repère de l'avatar.
 */
export function decalageLocal(parentDansAvatar, rotation) {
  return multiplier(multiplier(inverse(parentDansAvatar), rotation), parentDansAvatar)
}
