// Retouches des shaders de three.js par morceaux (#include <…>), sans dépendre de three.js.

/** Remplace un morceau de shader qui doit exister : sinon le remplacement ne ferait rien, sans bruit. */
export function remplacerUneFois(source, morceau, par) {
  if (!source.includes(morceau)) throw new Error(`morceau de shader introuvable : ${morceau}`)
  return source.replace(morceau, par)
}

/** Applique une liste de [morceau, remplacement] à un source de shader. */
export function retoucher(source, retouches) {
  return retouches.reduce((s, [morceau, par]) => remplacerUneFois(s, morceau, par), source)
}
