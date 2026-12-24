// contactvel van testrenders: node blender/vellen.mjs <uit.jpg> <kolommen> <breedte> <beelden...>
import sharp from 'sharp'
const [uit, k, b, ...f] = process.argv.slice(2), K = +k, B = +b
const m = await Promise.all(f.map(p => sharp(p).resize(B).jpeg({ quality: 90 }).toBuffer({ resolveWithObject: true })))
const H = m[0].info.height
await sharp({ create: { width: B * K, height: H * Math.ceil(f.length / K), channels: 3, background: '#000' } }).composite(m.map((q, i) => ({ input: q.data, left: (i % K) * B, top: Math.floor(i / K) * H }))).jpeg({ quality: 88 }).toFile(uit)
