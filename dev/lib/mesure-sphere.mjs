// Phase 03 · étape K : comparaison de la sphère de contrôle cuite (Cycles) et de la même sphère éclairée par le code.
// Fonctions pures : elles reçoivent les pixels linéaires (RGBA en Float32, sans tone mapping) des deux rendus et le
// masque de la sphère, et rendent les écarts. Testées par dev/lib/mesure-sphere.test.mjs.

/** Luminance relative (Rec. 709) d'un pixel linéaire. */
export const luminance = (r, g, b) => 0.2126 * r + 0.7152 * g + 0.0722 * b

/** Écart relatif signé de `code` par rapport à `reference` (0,1 = le code est 10 % plus clair). */
export const ecartRelatif = (code, reference) => (code - reference) / reference

/** Pixels de la sphère : [{ cuite: [r, g, b], code: [r, g, b] }] pour chaque pixel où le masque dépasse 0,5. */
export function pixelsDeLaSphere(cuite, code, masque) {
  const pixels = []
  for (let i = 0; i < masque.length; i += 4) {
    if (masque[i] < 0.5) continue
    pixels.push({ cuite: [cuite[i], cuite[i + 1], cuite[i + 2]], code: [code[i], code[i + 1], code[i + 2]] })
  }
  return pixels
}

const moyenne = (valeurs) => valeurs.reduce((s, v) => s + v, 0) / valeurs.length
function centile(valeurs, p) {
  const tri = [...valeurs].sort((a, b) => a - b)
  return tri[Math.min(tri.length - 1, Math.floor(p * tri.length))]
}

/**
 * Écarts entre la sphère cuite et la sphère du code, en luminance : moyenne sur toute la sphère, sur sa moitié
 * éclairée (pixels cuits au-dessus de la médiane) et sur sa moitié dans l'ombre ; écart par pixel (médiane et
 * 95e centile de la valeur absolue) ; teinte (rapports R/G et B/G des moyennes).
 */
export function ecarts(pixels) {
  if (pixels.length === 0) throw new Error('masque vide : la sphère n’est pas dans le cadre')
  const y = pixels.map((p) => ({ cuite: luminance(...p.cuite), code: luminance(...p.code) }))
  const mediane = centile(y.map((v) => v.cuite), 0.5)
  const groupes = { sphere: y, eclairee: y.filter((v) => v.cuite >= mediane), ombre: y.filter((v) => v.cuite < mediane) }
  const sortie = {}
  for (const [nom, liste] of Object.entries(groupes)) {
    const cuite = moyenne(liste.map((v) => v.cuite))
    const code = moyenne(liste.map((v) => v.code))
    sortie[nom] = { cuite, code, ecart: ecartRelatif(code, cuite) }
  }
  const parPixel = y.filter((v) => v.cuite > 1e-4).map((v) => Math.abs(ecartRelatif(v.code, v.cuite)))
  sortie.parPixel = { mediane: centile(parPixel, 0.5), p95: centile(parPixel, 0.95) }
  const canal = (k, cle) => moyenne(pixels.map((p) => p[cle][k]))
  const teinte = (cle) => ({ rg: canal(0, cle) / canal(1, cle), bg: canal(2, cle) / canal(1, cle) })
  sortie.teinte = { cuite: teinte('cuite'), code: teinte('code') }
  sortie.pixels = pixels.length
  return sortie
}

/**
 * Remplissage uniforme (AmbientLight de three.js) qui rapproche le code de la cuisson, au sens des moindres carrés,
 * canal par canal. Une AmbientLight d'intensité k ajoute albedo × k / π à chaque pixel (BRDF de Lambert de three.js) :
 * k = moyenne(cuite − code) × π / albedo. Rend l'intensité par canal (linéaire), bornée à 0.
 */
export function remplissage(pixels, albedoLineaire) {
  return [0, 1, 2].map((k) => Math.max(0, (moyenne(pixels.map((p) => p.cuite[k] - p.code[k])) * Math.PI) / albedoLineaire))
}

/** Ajoute le remplissage `rgb` (intensités par canal) aux pixels du code, pour mesurer l'écart restant. */
export function avecRemplissage(pixels, rgb, albedoLineaire) {
  return pixels.map((p) => ({ cuite: p.cuite, code: p.code.map((v, k) => v + (albedoLineaire * rgb[k]) / Math.PI) }))
}
