// Plaatselijke voorvertoning van dist/, met nette adressen zoals op Vercel:  node bedien.mjs [poort]
import { createServer } from 'node:http'; import { readFile, writeFile, mkdir } from 'node:fs/promises'; import { extname, normalize, join } from 'node:path'; import { brotliCompressSync } from 'node:zlib'
const T = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2', '.xml': 'text/xml', '.txt': 'text/plain' }
createServer(async (q, a) => {
  const p = normalize(decodeURIComponent(new URL(q.url, 'http://x').pathname)).replaceAll('\\', '/')
  if (q.method === 'PUT' && /^\/_beeld\/[a-z-]+\.png$/.test(p)) { const d = []; for await (const c of q) d.push(c); await mkdir('public/model', { recursive: true }); await writeFile('blender/renders/model-' + p.slice(8), Buffer.concat(d)); return a.end('ok') }
  for (const f of [p, p + '/index.html', p + 'index.html']) { if (!extname(f)) continue; try { let d = await readFile(join('dist', f)); const e = extname(f), h = { 'content-type': T[e] || 'application/octet-stream', 'cache-control': /assets|rit/.test(f) ? 'max-age=3600' : 'no-cache' }; if (/html|js|css|json|svg/.test(e)) { d = brotliCompressSync(d); h['content-encoding'] = 'br' } a.writeHead(200, h); return a.end(d) } catch { /* volgende */ } }
  a.writeHead(404, { 'content-type': T['.html'] }); a.end(await readFile('dist/404.html').catch(() => 'niet gevonden'))
}).listen(process.argv[2] || 4173, () => console.log('http://localhost:' + (process.argv[2] || 4173)))
