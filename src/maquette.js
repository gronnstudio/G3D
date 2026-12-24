// De draaibare maquette: dezelfde tuin als in de rit, uit public/model/maquette.json. Drie standen: plan, snede en border.
import { Scene, PerspectiveCamera, WebGLRenderer, Color, HemisphereLight, DirectionalLight, BufferGeometry, Float32BufferAttribute, MeshStandardMaterial, MeshBasicMaterial, Mesh, InstancedMesh, Object3D, Group, CylinderGeometry, IcosahedronGeometry, BoxGeometry, PCFShadowMap, DoubleSide, Box3, Vector3 } from 'three'
let gegevens = null
const klem = (x, a, b) => Math.min(b, Math.max(a, x))
const rnd = s => () => (s = (s * 16807) % 2147483647) / 2147483647

// ---- kleine vormen, samengevoegd tot één geometrie per soort
class Vorm {
  p = []; n = []; c = []
  voeg (g, kleur, plek = [0, 0, 0], schaal = [1, 1, 1], kantel = [0, 0, 0]) { const o = new Object3D(); o.position.set(...plek); o.scale.set(...schaal); o.rotation.set(...kantel); o.updateMatrix(); const q = (g.index ? g.toNonIndexed() : g.clone()).applyMatrix4(o.matrix), k = new Color(kleur); this.p.push(...q.attributes.position.array); this.n.push(...q.attributes.normal.array); for (let i = 0; i < q.attributes.position.count; i++) this.c.push(k.r, k.g, k.b); return this }
  blad (x, z, hoek, h, buig, b, kleur) { const k = new Color(kleur), dx = Math.cos(hoek), dz = Math.sin(hoek), pt = t => [x + dx * buig * t * t, h * t * (1 - .18 * buig * t), z + dz * buig * t * t]; for (let i = 0; i < 3; i++) { const a = pt(i / 3), c = pt((i + 1) / 3), w = b * (1 - i / 3), v = b * (1 - (i + 1) / 3), P = [[a[0] - dz * w, a[1], a[2] + dx * w], [a[0] + dz * w, a[1], a[2] - dx * w], [c[0] + dz * v, c[1], c[2] - dx * v], [c[0] - dz * v, c[1], c[2] + dx * v]]; for (const j of [0, 1, 2, 0, 2, 3]) { this.p.push(...P[j]); this.n.push(dx * .3, .9, dz * .3); const l = .7 + .3 * (i + 1) / 3; this.c.push(k.r * l, k.g * l, k.b * l) } } return this }
  klaar () { const g = new BufferGeometry(); g.setAttribute('position', new Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new Float32BufferAttribute(this.n, 3)); g.setAttribute('color', new Float32BufferAttribute(this.c, 3)); return g }
}
const staaf = new CylinderGeometry(1, 1, 1, 5).translate(0, .5, 0), bol = new IcosahedronGeometry(1, 1), kei = new IcosahedronGeometry(1, 0), schijf = new CylinderGeometry(1, 1, 1, 9), kegel = new CylinderGeometry(.25, 1, 1, 6).translate(0, .5, 0)
// iedere plant is 1 hoog en ongeveer 1 breed en wordt op maat geschaald
const PLANT = {
  gras (v, r, kop = '#C2A566', blad = '#7C9152') { for (let i = 0; i < 20; i++) v.blad((r() - .5) * .12, (r() - .5) * .12, r() * 6.28, .55 + r() * .3, .25 + r() * .3, .016, blad); for (let i = 0; i < 11; i++) v.blad(0, 0, r() * 6.28, .85 + r() * .18, .16 + r() * .22, .009, kop) },
  bloem (v, r, kop) { for (let i = 0; i < 9; i++) v.blad((r() - .5) * .2, (r() - .5) * .2, r() * 6.28, .3 + r() * .25, .25, .045, '#5E7A46'); for (let i = 0; i < 8; i++) { const x = (r() - .5) * .75, z = (r() - .5) * .75, h = .74 + r() * .24; v.voeg(staaf, '#66804C', [x * .55, 0, z * .55], [.008, h * 1.02, .008], [z * .45, 0, -x * .45]); kop(v, x, h, z, r) } },
  bos (v, r, k1, k2, n = 9) { for (let i = 0; i < n; i++) { const a = r() * 6.28, d = Math.sqrt(r()) * .34, s = .16 + r() * .12; v.voeg(kei, i % 2 ? k1 : k2, [Math.cos(a) * d, .32 + r() * .4, Math.sin(a) * d], [s, s * 1.2, s], [r() * 3, r() * 3, 0]) } },
  boom (v, r, k1, k2) { v.voeg(staaf, '#6E5B49', [0, 0, 0], [.028, .5, .028], [0, 0, .04]); for (let i = 0; i < 4; i++) { const a = i * 1.6 + r(); v.voeg(staaf, '#6E5B49', [0, .34, 0], [.014, .36, .014], [Math.cos(a) * .7, 0, Math.sin(a) * .7]) } for (let i = 0; i < 17; i++) { const a = r() * 6.28, d = Math.sqrt(r()) * .33, s = .1 + r() * .08; v.voeg(kei, r() > .5 ? k1 : k2, [Math.cos(a) * d, .58 + r() * .34, Math.sin(a) * d], [s * 1.25, s, s * 1.25], [r() * 3, r() * 3, 0]) } }
}
const maak = (soort, r) => { const v = new Vorm(), P = PLANT
  if (soort === 'molinia') P.gras(v, r); else if (soort === 'carex') P.gras(v, r, '#8FA165', '#748C4E')
  else if (soort === 'echinacea') P.bloem(v, r, (q, x, h, z) => { q.voeg(kegel, '#B9588A', [x, h - .035, z], [.105, .03, .105]); q.voeg(bol, '#9A4B22', [x, h, z], [.038, .035, .038]) })
  else if (soort === 'salvia') P.bloem(v, r, (q, x, h, z) => q.voeg(kegel, '#5B4A9E', [x, h - .46, z], [.038, .5, .038]))
  else if (soort === 'achillea') P.bloem(v, r, (q, x, h, z) => q.voeg(schijf, '#D9AE45', [x, h, z], [.13, .03, .13]))
  else if (soort === 'verbena') P.bloem(v, r, (q, x, h, z) => q.voeg(bol, '#8E6BB5', [x, h, z], [.06, .025, .06]))
  else if (soort === 'alchemilla') P.bos(v, r, '#8EA35A', '#B4BB62', 12)
  else if (/^boom/.test(soort)) P.boom(v, r, '#7F9858', '#94A868')
  else if (soort === "pot" || soort === "gieter") v.voeg(schijf, soort === "pot" ? "#A8654A" : "#8C9294", [0, .5, 0], [.5, 1, .5])
  else if (soort === "haag") { v.voeg(new BoxGeometry(1, 1, 1), '#4F6B43', [0, .5, 0]) }
  else if (/kei|steen/.test(soort)) for (let i = 0; i < 7; i++) { const a = i * .9 + r() * .5, d = i ? .22 + r() * .16 : 0, q = i ? .09 + r() * .07 : .2; v.voeg(kei, ['#A79C8A', '#B5AA96', '#958B7A'][i % 3], [Math.cos(a) * d, q * .8, Math.sin(a) * d], [q, q * 1.1, q], [r() * 3, r() * 3, r() * 3]) }
  else if (/lelie|waterlelie/.test(soort)) { for (let i = 0; i < 7; i++) { const a = r() * 6.28, d = .12 + r() * .34; v.voeg(schijf, i % 2 ? '#64834B' : '#77945A', [Math.cos(a) * d, .1, Math.sin(a) * d], [.13, .06, .13]) } v.voeg(kegel, '#F4E9EC', [0, .1, 0], [.07, .5, .07]) }
  else if (/iris|lis|riet|lisdodde|oever/.test(soort)) { for (let i = 0; i < 16; i++) v.blad((r() - .5) * .3, (r() - .5) * .3, r() * 6.28, .7 + r() * .3, .08, .028, '#6C8A50') }
  else P.bos(v, r, '#5F7D4A', '#718E55', 10)
  return v.klaar() }

export async function maquette (el, { rustig, donker, blauw }) {
  gegevens ??= fetch('/model/maquette.json').then(r => r.json()); const G = await gegevens, soort = el.dataset.model, vlak = el.querySelector('.model-vlak'), [x0, x1, nx] = G.x, [y0, y1, ny] = G.y
  const gl = new WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'low-power' }); gl.setPixelRatio(Math.min(2, devicePixelRatio)); gl.shadowMap.enabled = true; gl.shadowMap.type = PCFShadowMap; gl.shadowMap.autoUpdate = false
  const doek = gl.domElement; doek.tabIndex = 0; doek.setAttribute('role', 'img'); doek.setAttribute('aria-label', document.documentElement.lang === 'en' ? 'Rotatable scale model of the garden. Use the arrow keys to turn it.' : 'Draaibare maquette van de tuin. Draai met de pijltjestoetsen.')
  const S = new Scene(), C = new PerspectiveCamera(30, 1, .5, 120), spul = [], delen = {}, laag = {}
  const lucht = new HemisphereLight('#FFFDF6', '#A39C8C', 1.7), zon = new DirectionalLight('#FFEBC8', 3.2); zon.position.set(-14, 17, 5); zon.castShadow = true; zon.shadow.mapSize.set(2048, 2048); Object.assign(zon.shadow.camera, { left: -15, right: 15, top: 15, bottom: -15, near: 1, far: 50 }); zon.shadow.normalBias = .03; S.add(lucht, zon)
  // materiaal dat zacht naar papier kan verbleken, zodat het gekozen deel oplicht
  const mat = (naam, o = {}) => { const m = new MeshStandardMaterial({ vertexColors: true, roughness: .92, side: DoubleSide, ...o }), u = { value: 0 }; m.onBeforeCompile = s => { s.uniforms.uBleek = u; s.fragmentShader = 'uniform float uBleek;\n' + s.fragmentShader.replace('#include <opaque_fragment>', 'outgoingLight = mix(outgoingLight, vec3(.60 + .34 * dot(outgoingLight, vec3(.3,.6,.1))), uBleek);\n#include <opaque_fragment>') }; spul.push(m); (delen[naam] ??= []).push({ u, doel: 0 }); return m }
  const h = (x, y) => { const i = klem((x - x0) / (x1 - x0) * (nx - 1), 0, nx - 1.001), j = klem((y - y0) / (y1 - y0) * (ny - 1), 0, ny - 1.001), a = i | 0, b = j | 0, s = i - a, t = j - b, H = (p, q) => G.hoogte[p * ny + q]; return (H(a, b) * (1 - s) + H(a + 1, b) * s) * (1 - t) + (H(a, b + 1) * (1 - s) + H(a + 1, b + 1) * s) * t }
  const W = new Group(); S.add(W); const erbij = (o, groep = W) => { o.castShadow = o.receiveShadow = true; groep.add(o); if (o.geometry) spul.push(o.geometry); return o }

  // welk stuk van de tuin laten we zien
  const mid = G.oever.reduce((a, p) => [a[0] + p[0] / G.oever.length, a[1] + p[1] / G.oever.length], [0, 0])
  const B = soort === 'snede' ? [-3.6, 6.9, mid[1], 9.6] : soort === 'border' ? [-9.4, -1.6, -6.2, 3.4] : [x0, x1, y0, y1], binnen = (x, y, m = .05) => x > B[0] + m && x < B[1] - m && y > B[2] + m && y < B[3] - m
  // dichtheid van de beplanting bepaalt waar de bodem aarde is en waar gras
  const aarde = new Float32Array(nx * ny); for (const [k, l] of Object.entries(G.planten)) if (/molinia|echinacea|salvia|achillea|verbena|alchemilla|heester/.test(k)) for (const p of l) { const i = Math.round((p[0] - x0) / (x1 - x0) * (nx - 1)), j = Math.round((p[1] - y0) / (y1 - y0) * (ny - 1)); for (let a = -2; a < 3; a++) for (let b = -2; b < 3; b++) if (i + a >= 0 && i + a < nx && j + b >= 0 && j + b < ny && a * a + b * b < 6) aarde[(j + b) * nx + i + a] = 1 }
  const isAarde = (x, y) => aarde[Math.round((y - y0) / (y1 - y0) * (ny - 1)) * nx + Math.round((x - x0) / (x1 - x0) * (nx - 1))]
  // een laag met een boven- en onderkant, dicht aan de randen: zo ontstaat de doorsnede vanzelf
  function plak (boven, onder, kleur, stap = .2) {
    const nX = Math.round((B[1] - B[0]) / stap), nY = Math.round((B[3] - B[2]) / stap), v = new Vorm(), k = new Color(), X = i => B[0] + (B[1] - B[0]) * i / nX, Y = j => B[2] + (B[3] - B[2]) * j / nY
    const T = [], O = []; for (let j = 0; j <= nY; j++) for (let i = 0; i <= nX; i++) { T.push(boven(X(i), Y(j))); O.push(onder(X(i), Y(j))) } const id = (i, j) => j * (nX + 1) + i, dik = (i, j) => T[id(i, j)] - O[id(i, j)] > .004
    const n = (i, j) => { const a = T[id(Math.max(0, i - 1), j)], b = T[id(Math.min(nX, i + 1), j)], c = T[id(i, Math.max(0, j - 1))], d = T[id(i, Math.min(nY, j + 1))], q = new Vector3((a - b) / (2 * stap), 1, (d - c) / (2 * stap)).normalize(); return [q.x, q.y, q.z] }
    const zet = (x, y, z, nn, zij) => { k.set(kleur(x, y, zij)); v.p.push(x, z, -y); v.n.push(...nn); v.c.push(k.r, k.g, k.b) }
    for (let j = 0; j < nY; j++) for (let i = 0; i < nX; i++) { const q = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]]; if (!q.some(p => dik(...p))) continue; for (const t of [0, 1, 2, 0, 2, 3]) { const [a, b] = q[t]; zet(X(a), Y(b), Math.max(T[id(a, b)], O[id(a, b)]), n(a, b), 0) } for (const t of [0, 2, 1, 0, 3, 2]) { const [a, b] = q[t]; zet(X(a), Y(b), O[id(a, b)], [0, -1, 0], 1) } }
    const wand = (a, b, nn) => { if (!dik(...a) && !dik(...b)) return; const P = [[...a, 0], [...b, 0], [...b, 1], [...a, 1]]; for (const t of [0, 1, 2, 0, 2, 3]) { const [i, j, s] = P[t], w = id(i, j); zet(X(i), Y(j), s ? Math.max(T[w], O[w]) : O[w], nn, 1) } }
    for (let i = 0; i < nX; i++) { wand([i, 0], [i + 1, 0], [0, 0, 1]); wand([i, nY], [i + 1, nY], [0, 0, -1]) } for (let j = 0; j < nY; j++) { wand([0, j], [0, j + 1], [-1, 0, 0]); wand([nX, j], [nX, j + 1], [1, 0, 0]) }
    return v.klaar()
  }
  const PEIL = G.peil, ruis = (x, y) => .5 + .5 * Math.sin(x * 7.3 + Math.sin(y * 5.1) * 2) * Math.cos(y * 6.7), top = (x, y, z) => z ? '#7A6551' : h(x, y) < PEIL + .02 ? '#8B8069' : isAarde(x, y) ? (ruis(x, y) > .5 ? '#7C6852' : '#745F4B') : (ruis(x, y) > .5 ? '#8FA35F' : '#879C58')
  const nat = (x, y) => klem((PEIL + .16 - h(x, y)) / .1, 0, 1), D = soort === 'snede' ? 2.35 : .55, fijn = soort === 'snede' ? .12 : .2
  for (const n of ['grond', 'vlies', 'folie', 'grind', 'water', 'planten']) { laag[n] = new Group(); W.add(laag[n]) }
  if (soort === 'snede') {
    erbij(new Mesh(plak((x, y) => h(x, y) - .27 * nat(x, y), () => -D, top, fijn), mat('grond')), laag.grond)
    const v3 = (a, b) => [(x, y) => h(x, y) - a * nat(x, y) - (nat(x, y) ? 0 : 1), (x, y) => h(x, y) - b * nat(x, y) - (nat(x, y) ? 0 : 1)]
    erbij(new Mesh(plak(...v3(.18, .27), () => '#CFC9BB', fijn), mat('vlies')), laag.vlies); erbij(new Mesh(plak(...v3(.10, .18), () => '#2B2B2B', fijn), mat('folie')), laag.folie); erbij(new Mesh(plak(...v3(0, .10), (x, y) => ruis(x * 3, y * 3) > .5 ? '#B1A691' : '#978C78', fijn), mat('grind')), laag.grind)
  } else erbij(new Mesh(plak(h, () => -Math.max(D, 1.25), top, fijn), mat('grond')), laag.grond)
  const water = erbij(new Mesh(plak((x, y) => h(x, y) < PEIL ? PEIL : h(x, y) - .01, h, () => '#5F7F7C', fijn), mat('water', { transparent: true, opacity: .72, roughness: .12, metalness: .1, depthWrite: false })), laag.water); water.castShadow = false; water.renderOrder = 2

  // muur, stapstenen en vlonder
  const blokken = (naam, lijst, kleuren, vorm = new BoxGeometry(1, 1, 1), groep = laag.grond) => { lijst = lijst.filter(p => binnen(p[0], p[1], .15)); if (!lijst.length) return; const v = new Vorm(); lijst.forEach((p, i) => v.voeg(vorm, kleuren[i % kleuren.length], [p[0], p[2], -p[1]], p[3], [0, p[4] || 0, 0])); erbij(new Mesh(v.klaar(), mat(naam)), groep) }
  const stenen = []; for (let i = 0; i < G.muur.length - 1; i++) { const [a, b] = G.muur[i], [c, d] = G.muur[i + 1], L = Math.hypot(c - a, d - b), w = Math.atan2(d - b, c - a); for (let r = 0; r < 4; r++) { const s = (r % 2) * .5; stenen.push([a + (c - a) * (.5 + s * .5), b + (d - b) * (.5 + s * .5), .07 + r * .17, [L * .97, .155, .34], w]) } } blokken('muur', stenen, ['#CFC2A2', '#C3B594', '#D8CCAF'])
  blokken('pad', G.stap.map(([x, y], i) => [x, y, h(x, y) + .02, [.34 + (i % 3) * .02, .09, .29], i]), ['#D2C7AE', '#C6BBA2'], schijf)
  const [vx0, vx1, vy0, vy1] = G.vlonder, pl = []; for (let i = 0; i < 14; i++) pl.push([(vx0 + vx1) / 2, vy0 + (vy1 - vy0) * (i + .5) / 14, .14, [vx1 - vx0, .06, (vy1 - vy0) / 14 * .9]]); if (soort !== 'border') { for (const x of [vx0 + .2, vx1 - .2]) for (const y of [vy0 + .2, vy1 - .2]) pl.push([x, y, -.35, [.1, .95, .1]]); blokken('vlonder', pl, ['#8A6A50', '#7E6048', '#94745A']) }

  // beplanting
  const o = new Object3D(), k = new Color(), planten = []
  for (const [naam, lijst] of Object.entries(G.planten)) { const l = lijst.filter(p => binnen(p[0], p[1], /haag|boom/.test(naam) ? .5 : .2)); if (!l.length) continue; const r = rnd(naam.length * 977 + naam.charCodeAt(0)), g = maak(naam, r), m = erbij(new InstancedMesh(g, mat(naam), l.length), /kei|steen/.test(naam) ? laag.grind : laag.planten); l.forEach((p, i) => { o.position.set(p[0], Math.max(p[2], /lelie/.test(naam) ? PEIL - .02 : -9), -p[1]); o.rotation.y = p[5]; o.scale.set(p[3], p[4], p[3]); o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, k.setScalar(.88 + r() * .24)) }); planten.push([naam, m]) }

  // ---- standpunt, slepen en veerkrachtig terugkeren
  const doos = new Box3().setFromObject(W), hart = new Vector3((B[0] + B[1]) / 2, soort === 'snede' ? -.45 : soort === 'border' ? .3 : .2, -(B[2] + B[3]) / 2), THUIS = { plan: [.5, .86, 47], snede: [.42, .34, 23], border: [.72, .42, 20.5] }[soort]
  let a = THUIS[0], e = THUIS[1], va = 0, ve = 0, sleep = null, los = 0, vuil = 3, lagen = 0, lagenDoel = 0, tijd = 0, open = 0, zicht = true; void doos
  const pak = q => { if (q.pointerType === 'mouse' && q.button) return; sleep = [q.clientX, q.clientY]; doek.setPointerCapture(q.pointerId); el.classList.add('gedraaid') }, beweeg = q => { if (!sleep) return; const dx = q.clientX - sleep[0], dy = q.clientY - sleep[1]; sleep = [q.clientX, q.clientY]; a -= dx * .0075; e = klem(e + dy * .005, .12, 1.45); va = -dx * .45; ve = 0; vuil = 2 }, laat = () => { if (sleep) { sleep = null; los = 1.4 } }
  doek.addEventListener('pointerdown', pak); doek.addEventListener('pointermove', beweeg); doek.addEventListener('pointerup', laat); doek.addEventListener('pointercancel', laat)
  doek.addEventListener('keydown', q => { const s = { ArrowLeft: [-.2, 0], ArrowRight: [.2, 0], ArrowUp: [0, .1], ArrowDown: [0, -.1] }[q.key]; if (!s) return; q.preventDefault(); a += s[0]; e = klem(e + s[1], .12, 1.45); los = 4; vuil = 2; el.classList.add('gedraaid') })
  const GROEP = { pad: ['pad'], border: planten.map(p => p[0]).filter(n => !/boom|haag|kei|lelie|iris|lisdodde|kattenstaart|carex|pot|gieter/.test(n)), water: ["water", ...planten.map(p => p[0]).filter(n => /kei|lelie|iris|lisdodde|kattenstaart|carex/.test(n))], vlonder: ['vlonder'], rand: ['muur', 'haag'] }
  let gekozen = false; el.querySelectorAll('summary').forEach(d => d.addEventListener('click', () => { gekozen = true; setTimeout(licht) }))
  function licht () { const q = gekozen && el.querySelector('details[open]'), kies = q && soort !== 'snede' ? (q.dataset.zone ? GROEP[q.dataset.zone] : [q.dataset.plant]) : null, mee = kies?.some(n => delen[n]) ? kies : null; for (const [n, l] of Object.entries(delen)) for (const d of l) d.doel = mee && !mee.includes(n) ? (n === 'grond' ? .45 : .72) : 0; vuil = 2; if (rustig()) for (const l of Object.values(delen)) for (const d of l) d.u.value = d.doel }
  el.querySelectorAll('details').forEach(d => d.addEventListener('toggle', licht)); const schuif = el.querySelector('[data-lagen]'); schuif?.addEventListener('input', () => { lagenDoel = +schuif.value; vuil = 2 })
  const ORDE = { grond: -.9, vlies: -.15, folie: .55, grind: 1.25, water: 2.1, planten: 2.9 }
  function maat () { const w = vlak.clientWidth, hh = vlak.clientHeight; if (!w || !hh) return; gl.setSize(w, hh, false); C.aspect = w / hh; C.updateProjectionMatrix(); vuil = 2 }
  const lijnen = new MeshBasicMaterial({ wireframe: true, transparent: true, opacity: .3 }); spul.push(lijnen)
  function pas () { const n = donker(); lijnen.color.set(n ? '#EFEEEA' : '#202020'); S.overrideMaterial = blauw() ? lijnen : null; zon.color.set(n ? '#9DB4D6' : '#FFEBC8'); zon.intensity = n ? 1.5 : 3.2; lucht.intensity = n ? .75 : 1.7; lucht.color.set(n ? '#8FA3C4' : '#FFFDF6'); vuil = 2 }
  function stap (dt) {
    if (!zicht) return; tijd += dt
    if (!sleep) { if (los > 0) { los -= dt; a += va * dt; va *= Math.exp(-dt * 4) ; if (Math.abs(va) > .002) vuil = 2 } else { while (a - THUIS[0] > Math.PI) a -= 2 * Math.PI; while (a - THUIS[0] < -Math.PI) a += 2 * Math.PI; const da = THUIS[0] - a, de = THUIS[1] - e; if (Math.abs(da) + Math.abs(de) + Math.abs(va) + Math.abs(ve) > .0008) { if (rustig()) { a = THUIS[0]; e = THUIS[1]; va = ve = 0 } else { va += (da * 26 - va * 6.4) * dt; ve += (de * 26 - ve * 6.4) * dt; a += va * dt; e += ve * dt } vuil = 2 } } }
    if (Math.abs(lagenDoel - lagen) > .0005) { lagen = rustig() ? lagenDoel : lagen + (lagenDoel - lagen) * (1 - Math.exp(-dt * 9)); vuil = 2 }
    for (const l of Object.values(delen)) for (const d of l) if (Math.abs(d.doel - d.u.value) > .003) { d.u.value += (d.doel - d.u.value) * (1 - Math.exp(-dt * 7)); vuil = 2 }
    if (open < 1) { open = rustig() ? 1 : Math.min(1, open + dt / 1.1); vuil = 2 }
    if (vuil <= 0) return; vuil--
    for (const n in ORDE) laag[n].position.y = ORDE[n] * lagen; const ver = THUIS[2] * Math.max(1, 1.28 / C.aspect) * (1 + .16 * lagen), g = 1 - (1 - open) ** 3, aa = a + (1 - g) * .5
    C.position.set(hart.x + Math.sin(aa) * Math.cos(e) * ver, hart.y + Math.sin(e) * ver, hart.z + Math.cos(aa) * Math.cos(e) * ver); C.lookAt(hart.x, hart.y + lagen * .9, hart.z); gl.shadowMap.needsUpdate = true; gl.render(S, C)
  }
  const ro = new ResizeObserver(maat), io = new IntersectionObserver(([q]) => { zicht = q.isIntersecting }); ro.observe(vlak); io.observe(vlak); maat(); pas(); licht(); vlak.insertBefore(doek, vlak.querySelector('.model-hint')); el.classList.add('levend'); stap(.016)
  doek.addEventListener('webglcontextlost', q => { q.preventDefault(); doek.remove(); el.classList.remove('levend') })
  return { stap, pas, foto () { vuil = 3; open = 1; const p = gl.getPixelRatio(); gl.setPixelRatio(1); gl.setSize(1280, 960, false); C.aspect = 4 / 3; C.updateProjectionMatrix(); stap(0); return new Promise(k => { gl.render(S, C); doek.toBlob(k) }).finally(() => { gl.setPixelRatio(p); maat() }) }, weg () { ro.disconnect(); io.disconnect(); spul.forEach(q => q.dispose()); planten.forEach(p => p[1].dispose()); gl.dispose(); gl.forceContextLoss(); doek.remove() } }
}
