// De camerarit: gerenderde beelden, gekoppeld aan scroll of route. Eén canvas voor de hele site.
// Een kleine shader mengt twee beelden en kan het materiaal laten smelten tot lijnwerk (Blueprint) of tot het blauwe uur.
const VS = `#version 300 es
in vec2 p; out vec2 uv; uniform vec2 dek; uniform vec2 schuif;
void main(){ uv = (p*.5)*dek + .5 + schuif; uv.y = 1.-uv.y; gl_Position = vec4(p,0.,1.); }`
const FS = `#version 300 es
precision highp float; in vec2 uv; out vec4 k; uniform sampler2D a, b; uniform float m, blauw, nacht; uniform vec2 px;
vec3 beeld(vec2 q){ return mix(texture(a,q).rgb, texture(b,q).rgb, m); }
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
    Object.assign(this, { canvas, laatste, maas: stap, pad: `${map}/${klein ? 'k' : 'g'}`, beelden: new Map(), bezig: new Set(), doel: 0, nu: 0, midden: 0, kring: klein ? 14 : 11, blauw: 0, nacht: 0, blauwDoel: 0, nachtDoel: 0, vorig: '', aan: true })
    this.uitsnede = { x: 0, y: 0 }
    const gl = this.gl = canvas.getContext('webgl2', { alpha: false, antialias: false, powerPreference: 'low-power' })
    if (!gl) { this.c2 = canvas.getContext('2d') } else {
      const mk = (t, s) => { const q = gl.createShader(t); gl.shaderSource(q, s); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(q)); return q }
      const pr = this.pr = gl.createProgram(); gl.attachShader(pr, mk(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, mk(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); gl.useProgram(pr)
      gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW)
      const loc = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0)
      this.u = Object.fromEntries(['dek', 'schuif', 'a', 'b', 'm', 'blauw', 'nacht', 'px'].map(n => [n, gl.getUniformLocation(pr, n)]))
      this.tex = [0, 1].map(() => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return { t, i: -1 } })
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
    for (const i of los.slice(0, this.beelden.size - max)) { this.beelden.get(i).close(); this.beelden.delete(i) }
  }

  async voorraad (stap = 8) { for (let i = 0; i <= this.laatste; i += stap * 4) await Promise.all([0, 1, 2, 3].map(k => this.laad(i + k * stap))) }
  rondom (i, r = this.kring) { const c = this.midden = Math.round(i); let n = 0; for (let d = 0; d <= r && this.bezig.size < 6; d++) for (const k of [c + d, c - d]) if (k >= 0 && k <= this.laatste && k % this.maas === 0 && !this.beelden.has(k) && !this.bezig.has(k)) { this.laad(k); if (++n > 5) return } }

  buren (f) {
    let a = Math.floor(f), b = Math.ceil(f); while (a > 0 && !this.beelden.has(a)) a--; while (b < this.laatste && !this.beelden.has(b)) b++
    const A = this.beelden.has(a), B = this.beelden.has(b); if (!A && !B) return null; if (!A) a = b; if (!B) b = a
    return [a, b, a === b ? 0 : (f - a) / (b - a)]
  }

  teken () {
    const q = this.buren(Math.max(0, Math.min(this.laatste, this.nu))); if (!q || !this.aan) return
    const [a, b, m] = q, sl = [a, b, m.toFixed(3), this.blauw.toFixed(3), this.nacht.toFixed(3), this.uitsnede.x.toFixed(4), this.canvas.width].join()
    if (sl === this.vorig) return; this.vorig = sl
    const W = this.canvas.width, H = this.canvas.height, ib = this.beelden.get(a), r = W / H, s = ib.width / ib.height, dek = r > s ? [1, s / r] : [r / s, 1]
    const sx = this.uitsnede.x * (1 - dek[0]) / 2
    if (!this.gl) { const c = this.c2, teken = (i, o) => { const im = this.beelden.get(i), w = im.width * dek[0], h = im.height * dek[1]; c.globalAlpha = o; c.drawImage(im, (im.width - w) / 2 + sx * im.width, (im.height - h) / 2, w, h, 0, 0, W, H) }; teken(a, 1); if (m) teken(b, m); return this.klaar() }
    const { gl, u } = this; gl.viewport(0, 0, W, H)
    ;[a, b].forEach((i, k) => { gl.activeTexture(gl.TEXTURE0 + k); const t = this.tex[k]; gl.bindTexture(gl.TEXTURE_2D, t.t); if (t.i !== i) { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, this.beelden.get(i)); t.i = i } })
    gl.uniform2f(u.dek, ...dek); gl.uniform2f(u.schuif, sx, 0); gl.uniform1f(u.m, m); gl.uniform1f(u.blauw, this.blauw); gl.uniform1f(u.nacht, this.nacht); gl.uniform2f(u.px, 1 / ib.width, 1 / ib.height); gl.drawArrays(gl.TRIANGLES, 0, 3); this.klaar()
  }

  klaar () { if (this.canvas.dataset.klaar !== 'ja') this.canvas.dataset.klaar = 'ja' }

  // de rit komt altijd tot stilstand op een bestaand beeld, anders blijft er een dubbel beeld staan
  rust (f) { return Math.max(0, Math.min(this.laatste, Math.round(f / this.maas) * this.maas)) }

  // één stap per beeldverversing; dt in seconden
  stap (dt, rustig) {
    if (this.vlucht) { const v = this.vlucht; v.t = Math.min(1, v.t + dt / v.duur); const e = v.t < .5 ? 4 * v.t ** 3 : 1 - (-2 * v.t + 2) ** 3 / 2; this.nu = v.van + (v.naar - v.van) * e; if (v.t === 1) { this.vlucht = null; v.af() } } else { const k = rustig ? 1 : 1 - Math.exp(-dt * 7); const d = this.rust(this.doel); this.nu += (d - this.nu) * k; if (Math.abs(d - this.nu) < .02) this.nu = d }
    for (const n of ['blauw', 'nacht']) { const v = this[n], d = this[n + 'Doel'], s = rustig ? 1 : dt / 1.3; this[n] = v < d ? Math.min(d, v + s) : Math.max(d, v - s) }
    this.rondom(this.vlucht ? this.vlucht.naar : this.nu); this.teken()
  }

  // routewissel: de camera loopt over hetzelfde pad naar de andere plek
  vlieg (naar, rustig) {
    this.doel = naar = this.rust(naar); if (rustig || Math.abs(naar - this.nu) < 1) { this.nu = naar; this.vlucht = null; this.rondom(naar, 2); return Promise.resolve() }
    this.rondom(naar); return new Promise(af => { this.vlucht?.af(); this.vlucht = { van: this.nu, naar, t: 0, duur: Math.min(1.8, 1.2 + Math.abs(naar - this.nu) / 300), af } })
  }
}
