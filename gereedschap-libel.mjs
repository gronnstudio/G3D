// Tekent de vleugels van de libel met aderen, cellen en vleugelvlek:  node gereedschap-libel.mjs
// Uitkomst: public/model/libel-vleugel.webp, boven de voorvleugel en onder de achtervleugel. Wortel links, voorrand boven.
import sharp from 'sharp'
import { VLEUGEL } from './src/libel-vorm.js'
const B = 896, H = 336, uit = new Uint8ClampedArray(B * H * 2 * 4); let zaad = 7; const r = () => (zaad = (zaad * 16807) % 2147483647) / 2147483647
const ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t) }
VLEUGEL.forEach((vorm, w) => {
  // cellen: grof bij de wortel en voorrand, fijn langs de achterrand
  const P = [], breed = vorm.breed
  for (let n = 0; n < 60000 && P.length < 620; n++) { const u = .02 + r() * .97, k = r(), [a, b] = vorm.rand(u), y = a + (b - a) * k, d = (.030 - .017 * k) * (1.1 - .35 * u) ; if (P.every(p => Math.hypot(p[0] - u, (p[1] - y) * breed) > d)) P.push([u, y]) }
  const G = 32, raster = Array.from({ length: G * G }, () => []); P.forEach(p => { const i = Math.min(G - 1, p[0] * G | 0), j = Math.min(G - 1, p[1] * G | 0); raster[j * G + i].push(p) })
  const lengte = [0, .075, .15, .34, .52, .72]                       // hoofdaderen, als deel van voorrand naar achterrand
  for (let j = 0; j < H; j++) for (let i = 0; i < B; i++) {
    const u = (i + .5) / B, y = (j + .5) / H, [a, b] = vorm.rand(u), o = ((j + w * H) * B + i) * 4, k = (y - a) / Math.max(1e-4, b - a), binnen = Math.min(y - a, b - y) * breed
    if (binnen < -.004) continue
    let f1 = 9, f2 = 9; const gi = u * G | 0, gj = y * G | 0
    for (let q = Math.max(0, gj - 4); q <= Math.min(G - 1, gj + 4); q++) for (let p = Math.max(0, gi - 2); p <= Math.min(G - 1, gi + 2); p++) for (const c of raster[q * G + p]) { const d = Math.hypot(c[0] - u, (c[1] - y) * breed); if (d < f1) { f2 = f1; f1 = d } else if (d < f2) f2 = d }
    let ader = (1 - ss(.0006, .0024, f2 - f1)) * .62
    lengte.forEach((l, n) => { const kromme = l + (n > 2 ? .10 * u * u * (1 - l) : 0), dik = (n < 3 ? .0030 : .0019) * (1.15 - .6 * u); ader = Math.max(ader, (1 - ss(dik * .5, dik * 1.5, Math.abs(k - kromme) * (b - a) * breed)) * (n < 3 ? .95 : .85)) })
    ader = Math.max(ader, (1 - ss(.0012, .0036, binnen)) * .85)
    if (Math.abs(u - .5) < .006 && k < .16) ader = 1                   // nodus
    const vlek = (ss(.832, .838, u) - ss(.905, .911, u)) * (k > -.05 && k < .16 ? 1 : 0), gloed = (1 - ss(.02, .20, u)) * .34 * (w ? 1.2 : .8)
    const vlies = .10 + gloed + .02 * Math.sin(u * 40 + y * 23), alfa = Math.max(vlies, ader * .92, vlek * .95) * ss(-.004, .001, binnen)
    const t = Math.max(ader, vlek), kleur = vlek > .5 ? [104, 40, 18] : [[214, 190, 150], [44, 26, 18]].reduce((p, q) => p.map((v, n) => v * (1 - t) + q[n] * t)); if (gloed > .02 && t < .4) { kleur[0] = 214; kleur[1] = 140; kleur[2] = 60 }
    uit[o] = kleur[0]; uit[o + 1] = kleur[1]; uit[o + 2] = kleur[2]; uit[o + 3] = alfa * 255
  }
})
const i = await sharp(Buffer.from(uit), { raw: { width: B, height: H * 2, channels: 4 } }).webp({ quality: 60, alphaQuality: 70, effort: 6 }).toFile('public/model/libel-vleugel.webp'); console.log('vleugels', Math.round(i.size / 1024), 'KB')
