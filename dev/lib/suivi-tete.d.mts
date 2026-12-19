// Déclarations de suivi-tete.mjs pour le site (phase 04) : le module ne change pas.
export type Quaternion4 = [number, number, number, number]
export interface Angles { lacet: number; tangage: number }
export const LIMITE_LACET: number
export const LIMITE_TANGAGE: number
export const PART_COU: number
export const PART_TETE: number
export const AMORTI: number
export function borner(valeur: number, max: number): number
export function anglesVises(x: number, y: number): Angles
export function amortir(courant: number, cible: number, dt: number): number
export function repartir(angles: Angles): { cou: Angles; tete: Angles }
export function multiplier(a: readonly number[], b: readonly number[]): Quaternion4
export function inverse(q: readonly number[]): Quaternion4
export function depuisAxeAngle(axe: readonly number[], degres: number): Quaternion4
export function rotationAvatar(angles: Angles): Quaternion4
export function decalageLocal(parentDansAvatar: readonly number[], rotation: readonly number[]): Quaternion4
