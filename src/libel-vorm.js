// Omtrek van de vleugels, gedeeld door het tekenscript en het 3D-model. u loopt van wortel (0) naar punt (1); rand geeft boven en onder, 0 tot 1.
const punt = u => Math.sqrt(Math.max(0, 1 - Math.max(0, (u - .80) / .20) ** 2.3)), rond = (a, b, u) => { const q = punt(u), m = a + (b - a) * .30; return [m + (a - m) * q, m + (b - m) * q] }
export const VLEUGEL = [
  { lang: 29, breed: .27, rand: u => rond(.03 + .05 * (1 - u) + .05 * Math.max(0, (u - .75) / .25) ** 2, (.30 + .62 * Math.sin(Math.min(1, u / .74) * Math.PI / 2) ** 1.15) * (1 - .10 * Math.max(0, (u - .74) / .26)), u) },
  { lang: 27.5, breed: .36, rand: u => rond(.03 + .04 * (1 - u) + .05 * Math.max(0, (u - .75) / .25) ** 2, (.42 + .52 * Math.sin(Math.min(1, u / .36) * Math.PI / 2)) * (1 - .30 * Math.max(0, (u - .4) / .6) ** 1.5), u) }
]
