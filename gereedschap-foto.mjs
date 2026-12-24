// foto's van de live site naar webp in twee maten: node gereedschap-foto.mjs
import sharp from 'sharp'; import { readdirSync, mkdirSync, writeFileSync } from 'node:fs'
mkdirSync('public/foto', { recursive: true }); const lijst = {}
for (const m of ['fotos', 'sfeer']) for (const f of readdirSync(`bron/${m}`)) {
  const n = f.replace('.jpg', ''), s = sharp(`bron/${m}/${f}`).rotate()
  for (const [k, b] of [['', 1200], ['-k', 640]]) { const i = await s.clone().resize({ width: b, withoutEnlargement: true }).webp({ quality: 76 }).toFile(`public/foto/${n}${k}.webp`); if (!k) lijst[n] = [i.width, i.height] }
}
writeFileSync('content/fotomaten.json', JSON.stringify(lijst))
