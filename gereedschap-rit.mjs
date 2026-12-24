// Zet gerenderde beelden om naar webp voor de site:  node gereedschap-rit.mjs <map in blender/renders>   (slaat bestaande, ongewijzigde beelden over)
import sharp from 'sharp'; import { readdirSync, mkdirSync, statSync, existsSync, rmSync } from 'node:fs'
const map = process.argv[2] || 'rit', bron = `blender/renders/${map}`; let n = 0
for (const k of ['g', 'k']) mkdirSync(`public/rit/${k}`, { recursive: true })
if (process.argv[3] === 'schoon') for (const k of ['g', 'k']) for (const f of readdirSync(`public/rit/${k}`)) rmSync(`public/rit/${k}/${f}`)
for (const f of readdirSync(bron).filter(f => /^\d{4}\.png$/.test(f))) for (const [k, b, q] of [['g', 1600, 62], ['k', 1100, 56]]) { const u = `public/rit/${k}/${f.replace('png', 'webp')}`; if (existsSync(u) && statSync(u).mtimeMs > statSync(`${bron}/${f}`).mtimeMs) continue; await sharp(`${bron}/${f}`).resize({ width: b, withoutEnlargement: true }).webp({ quality: q, effort: 5 }).toFile(u); n++ }
console.log(n, 'beelden omgezet')
