// Zet alle keuringsfoto's op één blad met de naam erbij. Draaien: node blender/keuringsblad.mjs [naam ...]
import sharp from 'sharp'; import fs from 'node:fs'
const D = 'blender/renders/keuring/', W = 320, H = 236, K = 5, kies = process.argv.slice(2)
const f = fs.readdirSync(D).filter(n => n.endsWith('.jpg') && n[0] !== '_' && (!kies.length || kies.includes(n.slice(0, -4))))
const delen = await Promise.all(f.map(async (n, i) => ({ left: i % K * W, top: Math.floor(i / K) * H, input: await sharp({ create: { width: W, height: H, channels: 3, background: '#fff' } }).composite([{ input: await sharp(D + n).resize(W, 213).toBuffer(), left: 0, top: 0 }, { input: Buffer.from(`<svg width="${W}" height="22"><text x="6" y="16" font-family="Arial" font-size="14">${n.slice(0, -4)}</text></svg>`), left: 0, top: 213 }]).png().toBuffer() })))
await sharp({ create: { width: K * W, height: Math.ceil(f.length / K) * H, channels: 3, background: '#fff' } }).composite(delen).jpeg({ quality: 85 }).toFile(D + '_blad.jpg'); console.log(f.length, 'modellen')
