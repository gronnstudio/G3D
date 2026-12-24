// Zet gerenderde beelden om naar webp voor de site:  node gereedschap-rit.mjs [map] [schoon]
// g = 1600x900 voor brede schermen, k = staande uitsnede van 760x900 voor telefoon en staande tablet. Ongewijzigde beelden worden overgeslagen.
import sharp from 'sharp'; import { readdirSync, mkdirSync, statSync, existsSync, rmSync } from 'node:fs'
const map = process.argv[2] || 'rit', bron = `blender/renders/${map}`; let n = 0
const nieuw = (van, naar) => !existsSync(naar) || statSync(naar).mtimeMs < statSync(van).mtimeMs
const breed = (van, naar, q) => sharp(van).resize({ width: 1600 }).webp({ quality: q, effort: 5 }).toFile(naar)
const staand = (van, naar, b, q) => sharp(van).resize({ width: 1600 }).extract({ left: Math.round((1600 - b) / 2), top: 0, width: b, height: 900 }).webp({ quality: q, effort: 5 }).toFile(naar)
for (const k of ['rit/g', 'rit/k', 'rit/z', 'moment']) mkdirSync(`public/${k}`, { recursive: true })
if (process.argv[3] === 'schoon') for (const k of ['g', 'k']) for (const f of readdirSync(`public/rit/${k}`)) rmSync(`public/rit/${k}/${f}`)
// alleen de fijnste stap die helemaal klaar is; losse beelden van een halve stap blijven wachten
const er = new Set(existsSync(bron) ? readdirSync(bron).filter(f => /^\d{4}\.png$/.test(f)).map(f => +f.slice(0, 4)) : [])
const heel = [1, 2, 4, 8, 16, 32].find(s => { for (let i = 0; i <= 240; i += s) if (!er.has(i)) return false; return true })
console.log('complete stap:', heel ?? 'geen')
for (const f of heel ? [...er].filter(i => i % heel === 0).sort((a, b) => a - b).map(i => String(i).padStart(4, '0') + '.png') : []) { const v = `${bron}/${f}`, u = f.replace('png', 'webp'); if (nieuw(v, 'public/rit/g/' + u)) { await breed(v, 'public/rit/g/' + u, 60); n++ } if (nieuw(v, 'public/rit/k/' + u)) { await staand(v, 'public/rit/k/' + u, 760, 56); n++ } }
// z = dieptekaart bij elk beeld, zonder verlies en in 256 stappen: daarmee berekent src/rit.js de camerastanden tussen twee beelden
const dz = 'blender/renders/diepte'; for (const f of existsSync(dz) ? readdirSync(dz).filter(f => /^\d{4}\.png$/.test(f)) : []) { const v = `${dz}/${f}`, u = 'public/rit/z/' + f.replace('png', 'webp'); if (nieuw(v, u)) { const { data, info } = await sharp(v).toColourspace('grey16').raw({ depth: 'ushort' }).toBuffer({ resolveWithObject: true }), w = new Uint16Array(data.buffer, data.byteOffset, data.length / 2); await sharp(Uint8Array.from(w, q => Math.round(q / 257)), { raw: { width: info.width, height: info.height, channels: 1 } }).webp({ lossless: true, effort: 6 }).toFile(u); n++ } }
const m = existsSync('blender/renders/moment-oever/seizoen-3.png') ? 'blender/renders/moment-oever' : 'blender/renders/moment'; for (const f of existsSync(m) ? readdirSync(m).filter(f => /^(groei|seizoen)-\d\.png$/.test(f)) : []) { const v = `${m}/${f}`, b = 'public/moment/' + f.replace('.png', ''); if (nieuw(v, b + '.webp')) { await breed(v, b + '.webp', 74); await staand(v, b + '-k.webp', 720, 68); n += 2 } }
console.log(n, 'beelden omgezet')
