// De camerarit: gerenderde beelden, gekoppeld aan scroll of route. Eén canvas voor de hele site.
// Een kleine shader mengt twee beelden en kan het materiaal laten smelten tot lijnwerk (Blueprint) of tot het blauwe uur.
// Tussen twee beelden staat de camera echt op een andere plek. Overvloeien geeft dan dubbele planten en leest als stotteren. Daarom hoort bij
// elk beeld een dieptekaart (blender/wereld.py, stand 'diep'): elk punt gaat naar waar het vanaf de tussenliggende plek te zien is, en pas dan mengen de beelden.
import { baan } from './baan.js'
const WVS = `#version 300 es
precision highp float; uniform highp sampler2D z; uniform ivec2 net; uniform float deel; uniform mat3 M; uniform vec3 T; uniform vec4 lens; uniform vec2 dek, schuif; out vec2 uv; out float rand;
void main(){
  ivec2 g = ivec2(gl_VertexID % net.x, gl_VertexID / net.x); uv = vec2(g) / vec2(net - 1);
  ivec2 zm = textureSize(z, 0); vec2 vol = vec2(.5 + (uv.x - .5) * deel, uv.y); float v = max(texelFetch(z, clamp(ivec2(vol * vec2(zm)), ivec2(0), zm - 1), 0).r, .02), d = .2 / (v * v);
  vec3 q = M * vec3((vol.x * 2. - 1.) * lens.x * d, (1. - vol.y * 2.) * lens.y * d, d) + T;
  vec2 n = vec2(q.x / lens.z / deel, q.y / lens.w);                      // beeldvlak van de nieuwe camera
  n = (n - vec2(schuif.x, -schuif.y) * 2. * q.z) / dek; vec2 e = vec2(greaterThanEqual(g, net - 1)) - vec2(equal(g, ivec2(0))); rand = max(abs(e.x), abs(e.y)); n += e * vec2(.2, -.2) * abs(q.z);   // rand doortrekken, zodat er nooit een zwart hoekje openvalt
  gl_Position = vec4(n.x, -n.y, q.z - .1, q.z);
}`
const WFS = `#version 300 es
precision highp float; in vec2 uv; in float rand; out vec4 k; uniform sampler2D a; uniform float maat;
void main(){ vec2 x = dFdx(uv), y = dFdy(uv); float r = abs(x.x * y.y - x.y * y.x) * maat; float g = smoothstep(.2, .6, r); k = vec4(texture(a, uv).rgb, max(g, rand > 0. ? .004 : .02)); gl_FragDepth = gl_FragCoord.z * .5 + (g < .5 ? .5 : 0.); }`   // uitgerekte vlakken (tussen een blad en wat erachter ligt) liggen achteraan en tellen nauwelijks mee: ze vullen alleen gaten
const kijk = f => { const [x, y, z, a, b, c, l] = baan(f), n = v => { const q = Math.hypot(...v); return v.map(e => e / q) }, F = n([a - x, b - y, c - z]), R = n([F[1], -F[0], 0]), U = [R[1] * F[2] - R[2] * F[1], R[2] * F[0] - R[0] * F[2], R[0] * F[1] - R[1] * F[0]]; return { P: [x, y, z], as: [R, U, F], t: 18 / l } }
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
const VS = `#version 300 es
in vec2 p; out vec2 uv; uniform vec2 dek; uniform vec2 schuif;
void main(){ uv = (p*.5)*dek + .5 + schuif; uv.y = 1.-uv.y; gl_Position = vec4(p,0.,1.); }`
const FS = `#version 300 es
precision highp float; in vec2 uv; out vec4 k; uniform sampler2D a, b; uniform float m, blauw, nacht; uniform vec2 px;
uniform bool gewogen;
vec3 beeld(vec2 q){ vec4 A = texture(a,q), B = texture(b,q); if(!gewogen) return mix(A.rgb, B.rgb, m); float x = (1.-m)*A.a, y = m*B.a; return (A.rgb*x + B.rgb*y) / max(x + y, 1e-4); }
float l(vec2 q){ return dot(beeld(q), vec3(.299,.587,.114)); }
void main(){
  vec3 c = beeld(uv);
  if(nacht > 0.){ float g = dot(c, vec3(.299,.587,.114)); vec3 n = mix(vec3(g), c, .72) * vec3(.50,.60,.80) * (.66 + g*.62) + vec3(.004,.010,.022); c = mix(c, n, nacht); }
  if(blauw > 0.){
    float s = 0., d = 1.6;
    float tl=l(uv+px*vec2(-d,-d)), t=l(uv+px*vec2(0,-d)), tr=l(uv+px*vec2(d,-d)), le=l(uv+px*vec2(-d,0)), r=l(uv+px*vec2(d,0)), bl=l(uv+px*vec2(-d,d)), bo=l(uv+px*vec2(0,d)), br=l(uv+px*vec2(d,d));
    s = length(vec2(tr+2.*r+br-tl-2.*le-bl, bl+2.*bo+br-tl-2.*t-tr));
    float lijn = smoothstep(.16, .62, s);
    vec3 papier = mix(vec3(.937,.933,.918), vec3(.125), nacht), inkt = mix(vec3(.125), vec3(.937,.933,.918), nacht);
    vec3 tek = mix(papier, inkt, lijn * .82);
    float front = smoothstep(0., .18, blauw*1.18 - uv.x);   // de tekening trekt van links naar rechts over het beeld
    c = mix(c, tek, front);
  }
  k = vec4(c, 1.);
}`

export class Rit {
  constructor (canvas, { laatste, map, klein, stap = 1 }) {
    Object.assign(this, { canvas, laatste, maas: stap, pad: `${map}/${klein ? 'k' : 'g'}`, beelden: new Map(), dieptes: new Map(), diep: stap === 1, klein, bezig: new Set(), doel: 0, nu: 0, midden: 0, kring: klein ? 14 : 11, blauw: 0, nacht: 0, blauwDoel: 0, nachtDoel: 0, vorig: '', aan: true })
    this.uitsnede = { x: 0, y: 0 }
    const gl = this.gl = canvas.getContext('webgl2', { alpha: false, antialias: false, powerPreference: 'low-power' })
    if (!gl) { this.c2 = canvas.getContext('2d') } else {
      const mk = (t, s) => { const q = gl.createShader(t); gl.shaderSource(q, s); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(q)); return q }
      const pr = this.pr = gl.createProgram(); gl.attachShader(pr, mk(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, mk(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); gl.useProgram(pr)
      gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW)
      const loc = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0)
      this.u = Object.fromEntries(['dek', 'schuif', 'a', 'b', 'm', 'blauw', 'nacht', 'px', 'gewogen'].map(n => [n, gl.getUniformLocation(pr, n)]))
      const nieuw = f => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, f && v === gl.LINEAR ? gl.NEAREST : v); return { t, i: -1, n: 0 } }
      this.tex = [0, 1, 2].map(() => nieuw()); this.ztex = [0, 1, 2].map(() => nieuw(true)); this.tel = 0
      const wp = this.wp = gl.createProgram(); gl.attachShader(wp, mk(gl.VERTEX_SHADER, WVS)); gl.attachShader(wp, mk(gl.FRAGMENT_SHADER, WFS)); gl.linkProgram(wp)
      this.w = Object.fromEntries(['z', 'net', 'deel', 'M', 'T', 'lens', 'dek', 'schuif', 'a', 'maat'].map(n => [n, gl.getUniformLocation(wp, n)]))
      this.vol = gl.createVertexArray(); this.leeg = gl.createVertexArray(); gl.bindVertexArray(this.leeg)
      const [nx, ny] = this.net = klein ? [153, 180] : [481, 271], ix = new Uint32Array((nx - 1) * (ny - 1) * 6); let o = 0
      for (let y = 0; y < ny - 1; y++) for (let x = 0; x < nx - 1; x++) { const i = y * nx + x; ix.set([i, i + 1, i + nx, i + 1, i + nx + 1, i + nx], o); o += 6 }
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, ix, gl.STATIC_DRAW); this.nix = ix.length; gl.bindVertexArray(null)
      this.vlak = [0, 1].map(() => ({ ...nieuw(), f: gl.createFramebuffer(), d: gl.createRenderbuffer(), w: 0, h: 0 })); gl.useProgram(pr)
      gl.uniform1i(this.u.a, 0); gl.uniform1i(this.u.b, 1)
      canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); this.aan = false; canvas.dataset.klaar = 'nee' })
    }
    new ResizeObserver(() => this.maat()).observe(canvas); this.maat()
  }

  maat () {
    const d = Math.min(devicePixelRatio || 1, 2), w = Math.min(1920, Math.round(this.canvas.clientWidth * d)), h = Math.round(w * this.canvas.clientHeight / Math.max(1, this.canvas.clientWidth))
    if (w && h && (this.canvas.width !== w || this.canvas.height !== h)) { this.canvas.width = w; this.canvas.height = h; this.vorig = ''; this.teken() }
  }

  async laad (i) {
    if (i < 0 || i > this.laatste || i % this.maas || this.beelden.has(i) || this.bezig.has(i)) return
    this.bezig.add(i)
    try {
      const r = await fetch(`${this.pad}/${String(i).padStart(4, '0')}.webp?v=${document.body.dataset.versie}`); if (!r.ok) throw 0
      if (this.gl && this.diep) fetch(`${this.pad.replace(/\w$/, 'z')}/${String(i).padStart(4, '0')}.webp?v=${document.body.dataset.versie}`).then(q => q.ok ? q.blob() : Promise.reject()).then(q => createImageBitmap(q, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })).then(q => { this.dieptes.set(i, q); this.vorig = '' }).catch(() => {})
      this.beelden.set(i, await createImageBitmap(await r.blob())); this.vorig = ''; this.snoei()
    } catch { /* ontbreekt een beeld, dan mengt de rit de buren */ }
    this.bezig.delete(i)
  }

  // geheugen begrensd: ver weg gelegen tussenbeelden gaan weer weg, het grove raster (31) en de kring rond het doel blijven.
  // raster + kring moet onder max blijven, anders wordt een beeld weggegooid en meteen weer opgehaald
  snoei () {
    const max = this.laatste > 0 ? (this.pad.endsWith('g') ? 56 : 64) : 1
    if (this.beelden.size <= max) return
    const los = [...this.beelden.keys()].filter(i => i % 8 && Math.abs(i - this.midden) > this.kring).sort((a, b) => Math.abs(b - this.nu) - Math.abs(a - this.nu))
    for (const i of los.slice(0, this.beelden.size - max)) { this.beelden.get(i).close(); this.beelden.delete(i); this.dieptes.get(i)?.close(); this.dieptes.delete(i) }
  }

  async voorraad (stap = 8) { for (let i = 0; i <= this.laatste; i += stap * 4) await Promise.all([0, 1, 2, 3].map(k => this.laad(i + k * stap))) }
  rondom (i, r = this.kring) { const c = this.midden = Math.round(i); let n = 0; for (let d = 0; d <= r && this.bezig.size < 6; d++) for (const k of [c + d, c - d]) if (k >= 0 && k <= this.laatste && k % this.maas === 0 && !this.beelden.has(k) && !this.bezig.has(k)) { this.laad(k); if (++n > 5) return } }

  buren (f) {
    let a = Math.floor(f), b = Math.ceil(f); while (a > 0 && !this.beelden.has(a)) a--; while (b < this.laatste && !this.beelden.has(b)) b++
    const A = this.beelden.has(a), B = this.beelden.has(b); if (!A && !B) return null; if (!A) a = b; if (!B) b = a
    // liggen de buren ver uit elkaar (net na een sprong), dan toont vooral het dichtstbijzijnde beeld: scherp in plaats van dubbel
    const t = a === b ? 0 : (f - a) / (b - a); return [a, b, b - a > 2 ? Math.min(1, Math.max(0, (t - .5) * (b - a) * .7 + .5)) : t]
  }

  teken () {
    const q = this.buren(Math.max(0, Math.min(this.laatste, this.nu))); if (!q || !this.aan) return
    const [a, b, m] = q, sl = [a, b, m.toFixed(3), this.nu.toFixed(3), this.blauw.toFixed(3), this.nacht.toFixed(3), this.uitsnede.x.toFixed(4), this.canvas.width, this.canvas.height].join()
    if (sl === this.vorig) return; this.vorig = sl
    const W = this.canvas.width, H = this.canvas.height, ib = this.beelden.get(a), r = W / H, s = ib.width / ib.height, dek = r > s ? [1, s / r] : [r / s, 1]
    const sx = this.uitsnede.x * (1 - dek[0]) / 2
    if (!this.gl) { const c = this.c2, teken = (i, o) => { const im = this.beelden.get(i), w = im.width * dek[0], h = im.height * dek[1]; c.globalAlpha = o; c.drawImage(im, (im.width - w) / 2 + sx * im.width, (im.height - h) / 2, w, h, 0, 0, W, H) }; teken(a, 1); if (m) teken(b, m); return this.klaar() }
    const { gl, u } = this, warp = a !== b && this.nu !== a && this.nu !== b && this.dieptes.has(a) && this.dieptes.has(b)
    if (warp) [a, b].forEach((i, k) => this.verplaats(i, k, dek, sx, W, H))
    gl.useProgram(this.pr); gl.bindVertexArray(null); gl.disable(gl.DEPTH_TEST); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H)
    ;[a, b].forEach((i, k) => { if (warp) { gl.activeTexture(gl.TEXTURE0 + k); gl.bindTexture(gl.TEXTURE_2D, this.vlak[k].t) } else this.bind(this.tex, i, k, this.beelden, gl.RGBA) })
    gl.uniform1i(u.gewogen, warp ? 1 : 0); gl.uniform2f(u.dek, ...(warp ? [1, 1] : dek)); gl.uniform2f(u.schuif, warp ? 0 : sx, 0); gl.uniform1f(u.m, m); gl.uniform1f(u.blauw, this.blauw); gl.uniform1f(u.nacht, this.nacht); gl.uniform2f(u.px, 1 / ib.width, 1 / ib.height); gl.drawArrays(gl.TRIANGLES, 0, 3); this.klaar()
  }

  // drie plekken per soort: wie het langst niet gebruikt is, maakt ruimte. Zo gaat een beeld maar één keer naar de grafische kaart
  bind (pot, i, k, uit, soort) {
    const { gl } = this; gl.activeTexture(gl.TEXTURE0 + k); const t = pot.find(q => q.i === i) ?? pot.reduce((p, q) => q.n < p.n ? q : p); t.n = ++this.tel; gl.bindTexture(gl.TEXTURE_2D, t.t)
    if (t.i !== i) { gl.texImage2D(gl.TEXTURE_2D, 0, soort === gl.RED ? gl.R8 : soort, soort, gl.UNSIGNED_BYTE, uit.get(i)); t.i = i }
  }

  // beeld i getekend vanaf de plek waar de camera nu is
  verplaats (i, k, dek, sx, W, H) {
    const { gl, w } = this, v = this.vlak[k], van = kijk(i), nu = kijk(this.nu), dP = van.P.map((q, j) => q - nu.P[j])
    gl.bindFramebuffer(gl.FRAMEBUFFER, v.f); gl.activeTexture(gl.TEXTURE2)
    if (v.w !== W || v.h !== H) { v.w = W; v.h = H; gl.bindTexture(gl.TEXTURE_2D, v.t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, W, H, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, v.t, 0); gl.bindRenderbuffer(gl.RENDERBUFFER, v.d); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, W, H); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, v.d) }
    gl.useProgram(this.wp); gl.bindVertexArray(this.leeg); gl.viewport(0, 0, W, H); gl.enable(gl.DEPTH_TEST); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT)
    this.bind(this.tex, i, 0, this.beelden, gl.RGBA); this.bind(this.ztex, i, 1, this.dieptes, gl.RED)
    const ib = this.beelden.get(i); gl.uniform1i(w.a, 0); gl.uniform1i(w.z, 1); gl.uniform2i(w.net, ...this.net); gl.uniform1f(w.deel, Math.min(1, ib.width / ib.height * 9 / 16))
    gl.uniformMatrix3fv(w.M, false, van.as.flatMap(q => nu.as.map(e => dot(e, q)))); gl.uniform3f(w.T, ...nu.as.map(e => dot(e, dP))); gl.uniform4f(w.lens, van.t, van.t * 9 / 16, nu.t, nu.t * 9 / 16)
    gl.uniform2f(w.dek, ...dek); gl.uniform2f(w.schuif, sx, 0); gl.uniform1f(w.maat, W * H / dek[0] / dek[1]); gl.drawElements(gl.TRIANGLES, this.nix, gl.UNSIGNED_INT, 0)
  }

  klaar () { if (this.canvas.dataset.klaar !== 'ja') this.canvas.dataset.klaar = 'ja' }

  // de rit komt altijd tot stilstand op een bestaand beeld, anders blijft er een dubbel beeld staan
  rust (f) { return Math.max(0, Math.min(this.laatste, Math.round(f / this.maas) * this.maas)) }

  // één stap per beeldverversing; dt in seconden
  stap (dt, rustig) {
    if (this.vlucht) { const v = this.vlucht; v.t = Math.min(1, v.t + dt / v.duur); const e = v.t < .5 ? 4 * v.t ** 3 : 1 - (-2 * v.t + 2) ** 3 / 2; this.nu = v.van + (v.naar - v.van) * e; if (v.t === 1) { this.vlucht = null; v.af() } } else { const k = rustig ? 1 : 1 - Math.exp(-dt * (this.stil > .3 ? 3 : 9)); // onderweg volgt de camera de scroll precies; pas bij stilstand zakt hij rustig naar het dichtstbijzijnde gerenderde beeld
      if (Math.abs(this.doel - (this.laatstDoel ?? -9)) > .004) { this.laatstDoel = this.doel; this.stil = 0 } else this.stil = (this.stil ?? 0) + dt
      const af = rustig || !this.gl || this.stil > .3, d = af ? this.rust(this.doel) : this.doel; this.nu += (d - this.nu) * k; if (af && Math.abs(d - this.nu) < .004) this.nu = d }
    for (const n of ['blauw', 'nacht']) { const v = this[n], d = this[n + 'Doel'], s = rustig ? 1 : dt / 1.3; this[n] = v < d ? Math.min(d, v + s) : Math.max(d, v - s) }
    this.rondom(this.vlucht ? this.vlucht.naar : this.nu); this.teken()
  }

  // routewissel: de camera loopt over hetzelfde pad naar de andere plek
  vlieg (naar, rustig) {
    this.doel = naar = this.rust(naar); if (rustig || Math.abs(naar - this.nu) < 1) { this.nu = naar; this.vlucht = null; this.rondom(naar, 2); return Promise.resolve() }
    this.rondom(naar); return new Promise(af => { this.vlucht?.af(); this.vlucht = { van: this.nu, naar, t: 0, duur: Math.min(1.8, 1.2 + Math.abs(naar - this.nu) / 300), af } })
  }
}
