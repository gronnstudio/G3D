// Meet of tekst op het glas leesbaar blijft (WCAG AA) boven de donkerste en lichtste plek van elk beeld van de rit.
// Gebruik: node gereedschap-contrast.mjs   De waarden hieronder horen gelijk te zijn aan --glas en --waas in src/stijl.css.
import sharp from 'sharp'
import { readdirSync } from 'node:fs'
const LICHT = [239, 238, 234], DONKER = [32, 32, 32], map = 'public/rit/g', klem = v => Math.min(255, Math.max(0, v))
const lum = c => { const [r, g, b] = c.map(v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b }
const contrast = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + .05) / (y + .05) }
const meng = (a, b, t) => a.map((v, i) => v * t + b[i] * (1 - t))
const STANDEN = [
  { naam: 'licht', grond: LICHT, inkt: DONKER, dekking: .68, helder: 1.12, beeld: 1 },
  { naam: 'donker, avondbeeld', grond: DONKER, inkt: LICHT, dekking: .68, helder: .8, beeld: .56 },
  { naam: 'donker, dagbeeld', grond: DONKER, inkt: LICHT, dekking: .68, helder: .8, beeld: 1 },
  { naam: 'voet', grond: DONKER, inkt: LICHT, dekking: .74, helder: 1, beeld: 1 }
]
const slechtst = STANDEN.map(() => ({ inkt: 99, zacht: 99 }))
const lijst = readdirSync(map).filter(f => f.endsWith('.webp'))
const werker = async () => { let f; while ((f = lijst.pop())) {
  const { data } = await sharp(`${map}/${f}`).resize(160).blur(2.4).removeAlpha().raw().toBuffer({ resolveWithObject: true })   // blur(24px) op 1600 px breed
  STANDEN.forEach((s, k) => { for (let i = 0; i < data.length; i += 3) {
    const achter = meng(s.grond, [data[i], data[i + 1], data[i + 2]].map(v => klem(v * s.beeld * s.helder)), s.dekking), zacht = meng(s.inkt, s.grond, .92)
    const a = contrast(s.inkt, achter), b = contrast(zacht, achter); if (a < slechtst[k].inkt) Object.assign(slechtst[k], { inkt: a, beeld: f }); if (b < slechtst[k].zacht) slechtst[k].zacht = b
  } })
} }
await Promise.all([1, 2, 3, 4].map(werker))
STANDEN.forEach((s, k) => console.log(s.naam.padEnd(20), 'tekst', slechtst[k].inkt.toFixed(2), 'zachte tekst', slechtst[k].zacht.toFixed(2), slechtst[k].beeld, slechtst[k].zacht >= 4.5 ? 'goed' : 'TE LAAG'))
