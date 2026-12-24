// De libel: een steenrode heidelibel die met de camerarit meevliegt. Live 3D in een klein venster dat over de pagina schuift,
// met dezelfde camera als de gerenderde tuin. Hij begint op het papier naast de titel, rust op een lisdodde en eindigt bij de knop.
import { WebGLRenderer, Scene, PerspectiveCamera, Group, Mesh, BufferGeometry, Float32BufferAttribute, MeshPhysicalMaterial, MeshStandardMaterial, MeshBasicMaterial, SphereGeometry, CylinderGeometry, DirectionalLight, HemisphereLight, Color, Vector3, Quaternion, Matrix4, TextureLoader, SRGBColorSpace, DoubleSide, BackSide, PMREMGenerator, NeutralToneMapping } from 'three'
import { baan } from './baan.js'
import { VLEUGEL } from './libel-vorm.js'

// Een vrije rustplek op het papier (paginacoördinaten): nooit over tekst of een knop. Geen plek? Dan blijft hij weg.
function vrijePlek(blok, eerst, maat, W) {
  const vak = blok.getBoundingClientRect(), vol = [], voor = [], b = maat * .54, h = maat * .46, loper = document.createTreeWalker(blok, NodeFilter.SHOW_TEXT), bereik = document.createRange()
  const erbij = (q, el) => { if (q.width < 2 || q.height < 2) return; vol.push(q); if (eerst.contains(el)) voor.push(q) }
  while (loper.nextNode()) { const t = loper.currentNode; if (!t.data.trim()) continue; bereik.selectNodeContents(t); for (const q of bereik.getClientRects()) erbij(q, t.parentElement) }
  for (const k of blok.querySelectorAll('a, button, input, img')) erbij(k.getBoundingClientRect(), k)
  const vrij = (x, y) => x - b > 4 && x + b < W - 4 && y - h > vak.top && y + h < vak.bottom && vol.every(q => x + b < q.left || x - b > q.right || y + h < q.top || y - h > q.bottom)
  for (const q of [...voor].reverse()) for (const dx of [.6, .8, 1.1, 1.5, 2, 2.6, 3.4, 4.2]) for (const dy of [0, .2, -.2, .45, -.45]) { const x = q.right + maat * dx, y = (q.top + q.bottom) / 2 + maat * dy; if (vrij(x, y)) return [x, y + scrollY] }
  for (let y = vak.bottom - h - 4; y > vak.top + h; y -= 12) for (let x = W - b - 8; x > W * .4; x -= 12) if (vrij(x, y)) return [x, y + scrollY]
  return null
}

const klem = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), glad = t => { t = klem(t); return t * t * (3 - 2 * t) }, V = (x = 0, y = 0, z = 0) => new Vector3(x, y, z)
const VENSTER = 460, SPAN = .058, DODDE = V(-.286, 3.757, 1.032)      // venster in px, spanwijdte in m, top van de lisdodde in de tuin
// vliegroute op de homepage: beeld, plek in het venster (-1 tot 1), spanwijdte (maal GROOT) als deel van de schermbreedte. Tussen ZIT rust hij op de lisdodde
const GROOT = .36, ZIT = [177, 193]
const ROUTE = [[32, .24, .18, .15], [56, -.05, .10, .21], [76, .46, -.24, .17], [98, .12, .34, .20], [116, .50, .30, .17], [136, .16, .44, .20], [156, .22, -.22, .16], [168, -.22, .16, .18], [203, .46, .30, .17], [216, .12, .16, .21], [240, .40, .10, .18]]

// ------------------------------------------------------------------ het model, in millimeters. Kop naar +x, rug naar +z
function schaal (ringen, n, straal, kleur) {
  const p = [], c = [], ix = [], k = new Color(); ringen.forEach((t, i) => { for (let j = 0; j <= n; j++) { const a = j / n * Math.PI * 2, q = straal(t, a); p.push(...q); k.set(kleur(t, a)); c.push(k.r, k.g, k.b); if (i && j < n) { const b = i * (n + 1) + j, d = b - n - 1; ix.push(d, b, d + 1, b, b + 1, d + 1) } } })
  const g = new BufferGeometry(); g.setAttribute('position', new Float32BufferAttribute(p, 3)); g.setAttribute('color', new Float32BufferAttribute(c, 3)); g.setIndex(ix); g.computeVertexNormals(); return g
}
const reeks = n => Array.from({ length: n + 1 }, (_, i) => i / n), meng = (a, b, t) => new Color(a).lerp(new Color(b), klem(t))
function model (vlies) {
  const L = new Group(), lak = new MeshPhysicalMaterial({ vertexColors: true, roughness: .42, clearcoat: .45, clearcoatRoughness: .35 }), dof = new MeshStandardMaterial({ vertexColors: true, roughness: .72 }), zwart = new MeshStandardMaterial({ color: '#1a1310', roughness: .5 })
  // achterlijf: tien segmenten, iets ingesnoerd voorin, met donkere naden en vlekjes opzij
  const S = 10, buik = schaal(reeks(120), 28, (t, a) => { const s = t * S, naad = Math.min(s % 1, 1 - s % 1), r = (1.75 - .55 * Math.exp(-(((t - .24) / .11) ** 2)) + .22 * Math.exp(-(((t - .62) / .2) ** 2)) - .55 * glad((t - .78) / .22)) * (1 - .06 * Math.exp(-naad * 22)) * (t < .004 || t > .996 ? .3 : 1); return [-4.2 - t * 24, Math.cos(a) * r * 1.02, Math.sin(a) * r * .92 - 2.2 * t * t] }, (t, a) => {
    const s = t * S, f = s % 1, op = Math.sin(a), zij = Math.abs(Math.cos(a)); let k = meng('#7a1c0a', '#d8431a', .5 + .5 * op); k = meng(k, '#e8692c', glad((op - .5) * 2) * .35); k = meng(k, '#1d0f0b', (f < .05 || f > .955) && t > .02 ? .75 : 0); if (zij > .72 && op > -.35 && op < .25 && f > .55 && f < .85) k = meng(k, '#22110c', .8); if (op < -.75) k = meng(k, '#2a1510', .7); return k })
  L.add(new Mesh(buik, lak)); for (const y of [-.45, .45]) { const q = new Mesh(new CylinderGeometry(.12, .2, 1.9, 6), zwart); q.rotation.z = Math.PI / 2; q.position.set(-29, y, -2.3); L.add(q) }
  // borststuk met lichte zijbanden en fijn haar
  const borst = (t, a) => { const u = Math.cos(t * Math.PI), r = Math.sin(t * Math.PI) ** .72; return [u * 5.7 + .3, Math.cos(a) * r * 3.15, Math.sin(a) * r * (Math.sin(a) > 0 ? 3.7 : 3.9) - .35 + u * -.3] }
  L.add(new Mesh(schaal(reeks(40), 40, borst, (t, a) => { const op = Math.sin(a), x = Math.cos(t * Math.PI) + op * .35; let k = meng('#8a4a1f', '#5a2413', glad(op)); if (op < .45) { const b = Math.sin(x * 8.2 + .6); k = meng(k, '#c9b25a', glad(b * 1.6) * .8); k = meng(k, '#1c110c', glad((Math.abs(b) < .2 ? 1 : 0)) * .8) } return meng(k, '#2a1812', op < -.8 ? .7 : 0) }), dof))
  const hp = [], hc = [], hn = []; let z = 5; const r = () => (z = (z * 16807) % 2147483647) / 2147483647
  for (let i = 0; i < 900; i++) { const t = .06 + r() * .8, a = r() * 6.283, p = V(...borst(t, a)), n = V(p.x * .25, p.y, p.z).normalize(), d = V(-.5, r() - .5, r() - .5).multiplyScalar(.6).add(n).normalize().multiplyScalar(.5 + r() * .7), b = d.clone().cross(n.clone().add(V(.3, .2, .1))).normalize().multiplyScalar(.028), k = meng('#a87242', '#e0bf86', r()); for (const q of [p.clone().sub(b), p.clone().add(b), p.clone().add(d)]) { hp.push(q.x, q.y, q.z); hc.push(k.r, k.g, k.b); hn.push(n.x, n.y, n.z) } }
  const haar = new BufferGeometry(); haar.setAttribute('position', new Float32BufferAttribute(hp, 3)); haar.setAttribute('color', new Float32BufferAttribute(hc, 3)); haar.setAttribute('normal', new Float32BufferAttribute(hn, 3)); L.add(new Mesh(haar, new MeshStandardMaterial({ vertexColors: true, roughness: .9, side: DoubleSide })))
  // kop: twee grote facetogen die elkaar bovenop raken
  const kop = new Group(); kop.position.set(7.3, 0, .35); L.add(kop); const oog = new MeshPhysicalMaterial({ vertexColors: true, roughness: .22, clearcoat: 1, clearcoatRoughness: .06 })
  for (const s of [-1, 1]) { const g = new SphereGeometry(1, 32, 24), c = [], q = g.attributes.position; for (let i = 0; i < q.count; i++) { const k = meng('#8d8a5c', '#5e170b', glad(q.getY(i) * .9 + .55)); c.push(k.r, k.g, k.b) } g.setAttribute('color', new Float32BufferAttribute(c, 3)); g.rotateX(Math.PI / 2); g.scale(1.85, 2.0, 2.2); const m = new Mesh(g, oog); m.position.set(0, s * 1.55, .15); m.rotation.x = -s * .25; kop.add(m) }
  const snuit = new Mesh(new SphereGeometry(1, 20, 16), new MeshStandardMaterial({ color: '#b5552a', roughness: .5 })); snuit.scale.set(1.35, 1.55, 1.7); snuit.position.set(1.15, 0, -.75); kop.add(snuit)
  // poten: in rust gestrekt, tijdens het vliegen opgetrokken
  const poten = [[3.4, 5.4, 2.6], [1.8, 1.6, 4.4], [.4, -3.2, 4.6]].flatMap(([x, dx, dy]) => [-1, 1].map(s => { const g = new Group(); g.position.set(x, s * 1.3, -2.6); const k = V(dx * .45, s * dy * .75, .6), e = V(dx, s * dy, -3.6); for (const [a, b, d] of [[V(), k, .2], [k, e, .13]]) { const m = new Mesh(new CylinderGeometry(d * .75, d, a.distanceTo(b), 6), zwart); m.position.copy(a).add(b).multiplyScalar(.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize()); g.add(m) } L.add(g); return g }))
  // vleugels: één vel per vleugel, tijdens het vliegen een waaier van zes doorzichtige standen zodat de slag vervaagt
  const vleugels = []; VLEUGEL.forEach((vorm, w) => { for (const s of [-1, 1]) {
    const nx = 22, ny = 6, p = [], uv = [], ix = []; for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const u = i / nx, v = j / ny; p.push(-(v - .16) * vorm.lang * vorm.breed * 1.0, s * u * vorm.lang, .22 * Math.sin(v * 11) * (1 - u) - .9 * u * u * v); uv.push(u, 1 - (v + w) / 2); if (i < nx && j < ny) { const a = j * (nx + 1) + i; ix.push(a, a + 1, a + nx + 1, a + 1, a + nx + 2, a + nx + 1) } }
    const g = new BufferGeometry(); g.setAttribute('position', new Float32BufferAttribute(p, 3)); g.setAttribute('uv', new Float32BufferAttribute(uv, 2)); g.setIndex(ix); g.computeVertexNormals()
    const as = new Group(); as.position.set(w ? -.9 : 2.2, s * 1.5, 2.7); L.add(as)
    const standen = Array.from({ length: 6 }, (_, i) => { const m = new Mesh(g, new MeshPhysicalMaterial({ map: vlies, transparent: true, depthWrite: false, side: DoubleSide, roughness: .22, iridescence: .7, iridescenceIOR: 1.45, iridescenceThicknessMinimum: 180, iridescenceThicknessMaximum: 420, envMapIntensity: 1.5 })); m.renderOrder = 2 + i; as.add(m); return m }); vleugels.push({ as, standen, s, w })
  } })
  return { L, poten, vleugels, kop }
}
// eenvoudige omgeving voor weerschijn: warme lucht, haag en gras
function omgeving (gl) { const S = new Scene(), g = new SphereGeometry(10, 32, 24), c = [], q = g.attributes.position; for (let i = 0; i < q.count; i++) { const y = q.getY(i) / 10, k = y > .12 ? meng('#fff0d8', '#9fbfe6', y * 1.3) : y > -.08 ? new Color('#54683a') : new Color('#5b5f2c'); c.push(k.r, k.g, k.b) } g.setAttribute('color', new Float32BufferAttribute(c, 3)); S.add(new Mesh(g, new MeshBasicMaterial({ vertexColors: true, side: BackSide }))); const zon = new Mesh(new SphereGeometry(1.1, 16, 12), new MeshBasicMaterial({ color: new Color(14, 11, 7) })); zon.position.set(-7.66, 5.45, -3.41).multiplyScalar(.9); S.add(zon); const P = new PMREMGenerator(gl), t = P.fromScene(S, .02).texture; P.dispose(); return t }

export async function libel ({ rit, rustig, klein, blauw, stilte = async () => {} }) {
  const vlies = await new TextureLoader().loadAsync('/model/libel-vleugel.webp'); vlies.colorSpace = SRGBColorSpace; vlies.anisotropy = 4; await stilte()
  const gl = new WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'low-power' }), doek = gl.domElement; gl.setPixelRatio(Math.min(2, devicePixelRatio)); gl.setSize(VENSTER, VENSTER); gl.toneMapping = NeutralToneMapping; doek.id = 'libel'; doek.setAttribute('aria-hidden', 'true')
  const S = new Scene(), C = new PerspectiveCamera(40, 1, .02, 60), M = model(vlies), dier = M.L; C.up.set(0, 0, 1); S.add(dier); S.environment = omgeving(gl); S.environmentRotation.set(Math.PI / 2, 0, 0)
  const zon = new DirectionalLight('#FFDDB0', 3.4), lucht = new HemisphereLight('#DCE8FF', '#6A6A35', .7); zon.position.set(-.766, .341, .545); lucht.position.set(0, 0, 1); S.add(zon, lucht); document.body.append(doek)
  const R = V(), U = V(), B = V(), stand = new Quaternion(), doelStand = new Quaternion(), m4 = new Matrix4(), muis = { x: -999, y: -999 }
  // plek op het scherm in px (x, y), spanwijdte in px, en wat hij aan het doen is
  const p = { x: 0, y: 0, vx: 0, vy: 0, m: 100, ax: 0, ay: 0 }, anker = { x: 0, y: 0, tot: 0 }, vorig = { x: 0, y: 0 }, hoofd = { x: 0, z: 0, dx: 0, dz: 0, tot: 0 }
  let tijd = 0, eerste = true, koers = V(1, 0, 0), wil = V(1, 0, 0), weg = false, start = null, slot = null, plekTot = -1, plekMaat = 0, soort = '', rust = 1, sinds = 0, aanloop = 0, bangTot = 0, uitstap = 8, uitTot = 0
  const tussenin = (a, b) => a + Math.random() * (b - a), kant = () => Math.random() < .5 ? -1 : 1, naar = (t, dt) => 1 - Math.exp(-dt * t)
  const ruis = (t, k) => { const h = i => { const q = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return (q - Math.floor(q)) * 2 - 1 }, i = Math.floor(t); return h(i) + (h(i + 1) - h(i)) * glad(t - i) }
  const muisweg = e => { if (e.pointerType === 'mouse') { muis.x = e.clientX; muis.y = e.clientY } }; addEventListener('pointermove', muisweg, { passive: true })
  const $ = s => document.querySelector(s)
  // richting uit twee assen: kop en rug
  const draai = (kop, rug, uit) => { const x = kop.clone().normalize(), y = rug.clone().cross(x).normalize(), z = x.clone().cross(y); return uit.setFromRotationMatrix(m4.makeBasis(x, y, z)) }

  function stap (dt) {
    if (weg) return; tijd += dt;  const W = document.documentElement.clientWidth, H = innerHeight, balk = $('.balk').offsetHeight, Hb = H, r = W / Hb, ritd = $('[data-rit]'), titel = $('.opening h1'), knop = $('.actie .knop.vol')
    if (!ritd || !titel || blauw()) { doek.style.visibility = 'hidden'; eerste = true; return }
    // camera van de tuin, met dezelfde uitsnede als het beeld
    const b = baan(rit.nu), tv = r > 16 / 9 ? 18 / b[6] / r : 18 / b[6] * 9 / 16; C.fov = 2 * Math.atan(tv) * 180 / Math.PI; C.aspect = r; C.position.set(b[0], b[1], b[2]); C.lookAt(b[3], b[4], b[5]); C.updateMatrixWorld(); C.matrixWorld.extractBasis(R, U, B)
    const zak = parseFloat($('#beeld > canvas')?.style.transform.split(',')[1]) || 0, pxm = Hb / 2 / tv                         // px per meter op 1 m afstand
    const naarTuin = (x, y, span) => { const d = SPAN * pxm / span, nx = (x / W * 2 - 1) * tv * r, ny = -((y - zak) / Hb * 2 - 1) * tv; return C.position.clone().addScaledVector(R, nx * d).addScaledVector(U, ny * d).addScaledVector(B, -d) }
    const maat = klein ? klem(W * .19, 64, 84) : klem(W * .065, 74, 104), opScherm = w => { const q = w.clone().applyMatrix4(C.matrixWorldInverse), d = -q.z; return [(q.x / d / tv / r + 1) / 2 * W, zak + (1 - q.y / d / tv) / 2 * Hb, d] }
    if (tijd > plekTot || plekMaat !== maat) { plekTot = tijd + .6; plekMaat = maat; start = vrijePlek($('.opening .maat'), titel, maat, W); slot = knop ? vrijePlek($('.actie'), knop, maat, W) : null }

    // 1. waar wil hij zijn? Een besluit, geen glijdende schaal: zitten bij de titel, rondvliegen in de tuin, op de lisdodde, weg, of landen bij de knop
    const onder = $('.opening').getBoundingClientRect().bottom, f = klem(rit.nu, 32, 240), einde = ritd.getBoundingClientRect().bottom, slotY = slot ? slot[1] - scrollY : 1e5, marge = soort === 'slot' ? .97 : .88
    const nieuw = start && scrollY < H * (soort === 'start' ? .06 : .03) ? 'start' : slotY + maat < H * marge ? 'slot' : slotY < H * 1.6 ? 'wacht' : einde < H * (soort === 'weg' ? .72 : .64) ? 'weg' : f > ZIT[0] && f < ZIT[1] ? 'dodde' : 'tuin'
    let zit = nieuw === 'start' || nieuw === 'slot' || nieuw === 'dodde', gx, gy, gm = maat
    if (nieuw === 'start') { gx = start[0]; gy = start[1] - scrollY } else if (nieuw === 'slot') { gx = slot[0]; gy = slotY } else if (nieuw === 'wacht') { gx = W + maat * 1.6; gy = slotY - H * .12 } else if (nieuw === 'dodde') { const q = opScherm(DODDE); gx = q[0]; gy = q[1]; gm = klem(SPAN * 1.7 * pxm / q[2], 34, maat * 1.2) } else {
      let i = 0; while (i < ROUTE.length - 2 && ROUTE[i + 1][0] <= f) i++; const a = ROUTE[i], c = ROUTE[i + 1], q = glad((f - a[0]) / (c[0] - a[0])), w = k => a[k] + (c[k] - a[k]) * q
      gx = (w(1) * (klein ? .62 : 1) + 1) / 2 * W; gy = (1 - w(2)) / 2 * Hb; gm = w(3) * W * GROOT * (klein ? 2.1 : 1); if (onder > balk) gy = Math.min(Math.max(gy, onder + gm * .7), H - gm * .5); if (nieuw === 'weg') { gx += W * .12; gy = balk - maat * 2.5 }
    }
    if (nieuw !== soort) { anker.tot = 0; sinds = 0; if (soort && rust > .5) aanloop = .17; soort = nieuw; vorig.x = gx; vorig.y = gy }
    const buiten = (x, y) => x < -maat || x > W + maat || y < balk - maat || y > H + maat, stil = rustig()
    if (eerste || stil || (buiten(p.x, p.y) && buiten(gx, gy)) || Math.hypot(gx - p.x, gy - p.y) > W + H) { p.x = anker.x = gx; p.y = anker.y = gy; p.m = gm; p.vx = p.vy = 0; vorig.x = gx; vorig.y = gy; rust = zit ? 1 : 0; aanloop = 0 }

    // 2. schrikken van de muis, en af en toe een kort rondje vanaf de lisdodde, zoals heidelibellen doen
    const mx = p.x - muis.x, my = p.y - muis.y, ver = Math.hypot(mx, my) || 1; if (!stil && !klein && ver < p.m * .5 + 34 && tijd > bangTot - .5) { bangTot = tijd + tussenin(1, 1.7); anker.x = klem(p.x + mx / ver * maat * 1.9, maat, W - maat); anker.y = klem(p.y + my / ver * maat * 1.5 - maat * .4, balk + maat * .6, H - maat); anker.tot = bangTot; if (rust > .5) aanloop = .05 }
    if (!stil && soort === 'dodde' && rust > .98 && sinds > uitstap) { uitstap = sinds + tussenin(6, 13); uitTot = tijd + tussenin(.7, 1.3); anker.x = gx + kant() * p.m * tussenin(1.2, 2.4); anker.y = gy - p.m * tussenin(.8, 1.8); anker.tot = uitTot; aanloop = .1 }
    const bang = tijd < bangTot, los = bang || tijd < uitTot; if (los) zit = false; sinds += dt

    // 3. vliegen: stilhangen op een punt, dan in een halve tel naar het volgende
    if (zit || soort === 'weg' || soort === 'wacht') { anker.x = gx; anker.y = gy; anker.tot = 0 } else if (!los && (tijd > anker.tot || Math.hypot(gx - anker.x, gy - anker.y) > W * (klein ? .2 : .13))) {
      const ruim = Math.random() < .22 ? 1.7 : 1, ox = anker.x, oy = anker.y; anker.x = klem(gx + kant() * tussenin(.02, .075) * W * ruim, maat * .6, W - maat * .6); anker.y = gy + tussenin(-.055, .055) * H * ruim; if (onder > balk) anker.y = Math.max(anker.y, onder + gm * .6); anker.tot = tijd + tussenin(.55, 2.3)
      // hij draait in één ruk naar waar hij heen gaat; kleine stukjes vliegt hij zijwaarts
      const dx = anker.x - p.x, dy = p.y - anker.y; if (Math.abs(dx) > p.m * .55) wil = R.clone().multiplyScalar(Math.sign(dx)).addScaledVector(B, tussenin(-.25, .75)); else wil = koers.clone().applyAxisAngle(V(0, 0, 1), tussenin(-.6, .6)); if (dy) wil.z = 0
    }
    if (aanloop > 0) aanloop -= dt                                      // eerst de vleugels op gang, dan pas los
    const vast = zit || los && soort !== 'tuin' ? 1 : 0, mee = vast || aanloop > 0; if (mee) { p.x += gx - vorig.x; p.y += gy - vorig.y; if (los) { anker.x += gx - vorig.x; anker.y += gy - vorig.y } } vorig.x = gx; vorig.y = gy
    const afst = Math.hypot(anker.x - p.x, anker.y - p.y), w0 = zit && afst < maat * .8 ? 6.5 : 8.5, demp = zit ? 1 : .82, vx0 = p.vx, vy0 = p.vy
    if (!stil && !(aanloop > 0)) { const n = Math.max(1, Math.ceil(dt * 120)), h = dt / n; for (let i = 0; i < n; i++) { let ax = w0 * w0 * (anker.x - p.x) - 2 * demp * w0 * p.vx, ay = w0 * w0 * (anker.y - p.y) - 2 * demp * w0 * p.vy; const a = Math.hypot(ax, ay), top = W * 5.5 + 2500; if (a > top) { ax *= top / a; ay *= top / a } p.vx += ax * h; p.vy += ay * h; p.x += p.vx * h; p.y += p.vy * h } }
    p.m += (gm - p.m) * naar(3.5, dt); const v = Math.hypot(p.vx, p.vy), aan = zit && afst < 5 && v < 45; rust = stil ? 1 : aan && !(aanloop > 0) ? Math.min(1, rust + dt / .3) : Math.max(0, rust - dt / .12)
    const actief = 1 - glad(rust); if (dt > 0) { p.ax += (klem((p.vx - vx0) / dt / 5200, -.7, .7) - p.ax) * naar(11, dt); p.ay += (klem((vy0 - p.vy) / dt / 5200, -.7, .7) - p.ay) * naar(11, dt) }
    const sx = p.x + actief * p.m * (.035 * ruis(tijd * 2.1, 1) + .012 * ruis(tijd * 7, 2)), sy = p.y + actief * p.m * (.045 * ruis(tijd * 1.7, 3) + .015 * ruis(tijd * 6, 4)), papier = soort === 'start' || soort === 'slot' || soort === 'wacht' ? 1 : onder > balk ? klem((onder - sy) / p.m + .5) : 0, plek = naarTuin(sx, sy, p.m)

    // 4. houding: het lijf vrijwel waterpas, de rug helt mee met de versnelling (zo stuurt hij), neus iets omlaag bij gas geven
    if (soort === 'weg' || soort === 'wacht' || soort === 'slot' || zit && afst > p.m) { if (Math.abs(p.vx) > 60) wil = R.clone().multiplyScalar(Math.sign(p.vx)).addScaledVector(B, .3) } wil.z = 0; if (wil.lengthSq() < .01) wil.copy(R); wil.normalize(); koers.lerp(wil, naar(9, dt)); if (koers.lengthSq() < .02) koers.addScaledVector(B, .2); koers.z = 0; koers.normalize()
    const vooruit = p.ax * Math.sign(koers.dot(R) || 1) * Math.abs(koers.dot(R)); draai(koers.clone().add(V(0, 0, .13 - .55 * vooruit + .05 * ruis(tijd * 1.3, 5))), V(0, 0, 1).addScaledVector(B, .62).addScaledVector(R, p.ax * .9).addScaledVector(U, p.ay * .3), doelStand); const st = new Quaternion(), dicht = zit ? glad(1 - (afst - 4) / (p.m * 1.1)) : 0
    if (dicht > 0 && soort !== 'dodde') doelStand.slerp(draai(R.clone().multiplyScalar(soort === 'slot' ? .55 : -.62).addScaledVector(U, .8), B.clone().addScaledVector(U, -.12), st), dicht); else if (dicht > 0) doelStand.slerp(draai(V(.30, -.90, .42), V(-.95, -.30, 1), st), dicht)
    eerste ? stand.copy(doelStand) : stand.slerp(doelStand, naar(13, dt)); eerste = false

    // het dier zelf. Zittend zakken de vleugels in stapjes naar voren; in de vlucht zie je bijna alleen een waas
    const s = SPAN / 61; dier.scale.setScalar(s); dier.quaternion.copy(stand); dier.position.copy(plek); if (soort === 'dodde') dier.position.addScaledVector(V(0, 0, 1).applyQuaternion(stand), 5.6 * s * dicht)
    const zak1 = stil ? 1 : (glad((sinds - 1.4) / .16) + glad((sinds - 2.3) / .2) + glad((sinds - 4.1) / .2)) / 3, slag = tijd * 232; for (const vl of M.vleugels) { const fase = slag + (vl.w ? 1.9 : 0), laag = (vl.w ? .04 : 0) - .17 * zak1; vl.standen.forEach((m, k) => { const a = Math.sin(fase - k * .62) * .6 + .1; m.rotation.x = vl.s * (laag * (1 - actief) + a * actief); m.rotation.z = vl.s * ((vl.w ? .10 : -.06) - (.10 + .16 * zak1) * (1 - actief) + actief * Math.cos(fase - k * .62) * .09); m.visible = !k || actief > .02; m.material.opacity = (k ? .27 * actief : 1 - .7 * actief) * (1 + 1.1 * (1 - papier)); m.material.color.setScalar(1 + .9 * (1 - papier) * (1 - rit.nacht) + 2.4 * papier * rit.nacht) }) }
    if (tijd > hoofd.tot) { hoofd.tot = tijd + tussenin(.5, 3.2); hoofd.dx = tussenin(-.28, .28); hoofd.dz = tussenin(-.32, .32) } if (!stil) { hoofd.x += (hoofd.dx - hoofd.x) * naar(16, dt); hoofd.z += (hoofd.dz - hoofd.z) * naar(16, dt) }
    for (const g of M.poten) g.scale.set(1, 1 - .45 * actief, 1 - .75 * actief); M.kop.rotation.set(hoofd.x * (1 - .5 * actief), 0, hoofd.z * (1 - .5 * actief))
    const nacht = rit.nacht * (1 - papier * .9); zon.intensity = 3.4 - 2.7 * nacht; zon.color.set('#FFDDB0').lerp(new Color('#9DB8E8'), nacht); lucht.intensity = .7 - .3 * nacht; S.environmentIntensity = (.62 + .5 * papier * (1 - nacht)) * (1 - .6 * nacht)

    // het venster volgt de libel; boven papier ligt hij op de tekst-laag, boven de tuin eronder zodat kaarten altijd leesbaar blijven
    const x = Math.round(sx - VENSTER / 2), y = Math.round(sy - VENSTER / 2), uit = buiten(sx, sy) || (stil && soort !== 'start' && soort !== 'slot'); doek.style.visibility = uit ? 'hidden' : 'visible'; if (uit) return
    C.setViewOffset(W, Hb, x, y - zak, VENSTER, VENSTER); C.updateProjectionMatrix(); doek.style.transform = `translate3d(${x}px,${y}px,0)`; doek.dataset.laag = soort === 'start' || soort === 'slot' || soort === 'wacht' || (onder > balk && sy - p.m * .7 < onder) ? 'papier' : 'tuin'
    const hoog = 2 + 20 * actief; doek.style.filter = papier > .02 ? `drop-shadow(${(hoog * .8).toFixed(1)}px ${hoog.toFixed(1)}px ${(1.5 + hoog * .45).toFixed(1)}px rgba(32,32,32,${(.34 * papier * (1 - .45 * actief)).toFixed(2)}))` : ''; gl.render(S, C)
  }
  await gl.compileAsync(S, C); await stilte(250)
  return { stap, pas () {}, stand: () => ({ x: p.x, y: p.y, m: p.m, soort, rust, laag: doek.dataset.laag, zicht: doek.style.visibility }), weg () { weg = true; removeEventListener('pointermove', muisweg); S.traverse(o => { o.geometry?.dispose(); o.material?.dispose?.() }); vlies.dispose(); S.environment.dispose(); gl.dispose(); gl.forceContextLoss(); doek.remove() } }
}
