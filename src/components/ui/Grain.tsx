// Grain de la DA : bruit SVG (feTurbulence) en tuile, en surimpression fixe, opacité 0,04, fusion overlay
// (même texture que la page DA). Un seul grain pour tout le site : il couvre aussi la 3D.
export function Grain() {
  return <div className="grain" aria-hidden="true" />
}
