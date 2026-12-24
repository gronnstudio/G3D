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
// vliegroute op de homepage: beeld, plek in het venster (-1 tot 1), spanwijdte als deel van de schermbreedte
const ROUTE = [[32, .24, .18, .15], [56, -.05, .10, .21], [76, .46, -.24, .17], [98, .12, .34, .20], [116, .50, .30, .17], [136, .16, .44, .20], [156, .22, -.22, .16], [168, -.22, .16, .18], [178, 0], [192, 0], [203, .46, .30, .17], [216, .12, .16, .21], [240, .40, .10, .18]]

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

export async function libel ({ rit, rustig, klein, blauw }) {
  const vlies = await new TextureLoader().loadAsync('/model/libel-vleugel.webp'); vlies.colorSpace = SRGBColorSpace; vlies.anisotropy = 4
  const gl = new WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'low-power' }), doek = gl.domElement; gl.setPixelRatio(Math.min(2, devicePixelRatio)); gl.setSize(VENSTER, VENSTER); gl.toneMapping = NeutralToneMapping; doek.id = 'libel'; doek.setAttribute('aria-hidden', 'true')
  const S = new Scene(), C = new PerspectiveCamera(40, 1, .02, 60), M = model(vlies), dier = M.L; C.up.set(0, 0, 1); S.add(dier); S.environment = omgeving(gl); S.environmentRotation.set(Math.PI / 2, 0, 0)
  const zon = new DirectionalLight('#FFDDB0', 3.4), lucht = new HemisphereLight('#DCE8FF', '#6A6A35', .7); zon.position.set(-.766, .341, .545); lucht.position.set(0, 0, 1); S.add(zon, lucht); document.body.append(doek)
  const R = V(), U = V(), B = V(), plek = V(), was = V(), snel = V(), stand = new Quaternion(), doelStand = new Quaternion(), m4 = new Matrix4(), schrik = { x: 0, y: 0, vx: 0, vy: 0 }, muis = { x: -999, y: -999, t: 0 }
  let tijd = 0, eerste = true, koers = V(1, 0, 0), zicht = 1, weg = false, start = null, slot = null, plekTot = -1, plekMaat = 0
  const muisweg = e => { if (e.pointerType === 'mouse') { muis.x = e.clientX; muis.y = e.clientY } }; addEventListener('pointermove', muisweg, { passive: true })
  const $ = s => document.querySelector(s)
  // richting uit twee assen: kop en rug
  const draai = (kop, rug, uit) => { const x = kop.clone().normalize(), y = rug.clone().cross(x).normalize(), z = x.clone().cross(y); return uit.setFromRotationMatrix(m4.makeBasis(x, y, z)) }

  function stap (dt) {
    if (weg) return; tijd += dt;  const W = document.documentElement.clientWidth, H = innerHeight, balk = $('.balk').offsetHeight, Hb = H - balk, r = W / Hb, ritd = $('[data-rit]'), titel = $('.opening h1'), knop = $('.actie .knop.vol')
    if (!ritd || !titel || blauw()) { doek.style.visibility = 'hidden'; eerste = true; return }
    // camera van de tuin, met dezelfde uitsnede als het beeld
    const b = baan(rit.nu), tv = r > 16 / 9 ? 18 / b[6] / r : 18 / b[6] * 9 / 16; C.fov = 2 * Math.atan(tv) * 180 / Math.PI; C.aspect = r; C.position.set(b[0], b[1], b[2]); C.lookAt(b[3], b[4], b[5]); C.updateMatrixWorld(); C.matrixWorld.extractBasis(R, U, B)
    const zak = parseFloat($('#beeld > canvas')?.style.transform.split(',')[1]) || 0, pxm = Hb / 2 / tv                         // px per meter op 1 m afstand
    const naarTuin = (x, y, span) => { const d = SPAN * pxm / span, nx = (x / W * 2 - 1) * tv * r, ny = -((y - balk - zak) / Hb * 2 - 1) * tv; return C.position.clone().addScaledVector(R, nx * d).addScaledVector(U, ny * d).addScaledVector(B, -d) }
    const maat = klein ? klem(W * .30, 96, 132) : klem(W * .11, 110, 190)

    // 1. op het papier naast de titel: de regel met de meeste ruimte rechts
    if (tijd > plekTot || plekMaat !== maat) { plekTot = tijd + .6; plekMaat = maat; start = vrijePlek($('.opening'), titel, maat, W); slot = knop ? vrijePlek($('.actie'), knop, maat, W) : null }
    const t0 = start && [start[0], start[1] - scrollY]
    const onder = $('.opening').getBoundingClientRect().bottom, los = rustig() ? 0 : W >= 1180 ? glad((scrollY - 24) / (H * .5)) : glad((balk + H * .16 - onder) / (H * .3) + .35)
    // 2. langs de rit
    let i = 0; const f = klem(rit.nu, 32, 240); while (i < ROUTE.length - 2 && ROUTE[i + 1][0] <= f) i++
    const punt = k => ROUTE[k].length === 2 ? DODDE.clone() : naarTuin((ROUTE[k][1] * (klein ? .62 : 1) + 1) / 2 * W, balk + (1 - ROUTE[k][2]) / 2 * Hb, ROUTE[k][3] * W * (klein ? 2.3 : 1.2)), q = glad((f - ROUTE[i][0]) / (ROUTE[i + 1][0] - ROUTE[i][0]))
    const zit = k => ROUTE[k].length === 2 ? 1 : 0, opDodde = zit(i) * (1 - q) + zit(i + 1) * q; plek.copy(punt(i)).lerp(punt(i + 1), q)
    // 3. na de rit: omhoog het beeld uit, en onderaan de pagina landen bij de knop
    const einde = ritd.getBoundingClientRect().bottom, op = glad((H * .9 - einde) / (H * .55)); if (op > 0) plek.addScaledVector(U, op * Hb / pxm * 1.1 * plek.distanceTo(C.position))
    let bij = 0; if (knop && slot) { const k = knop.getBoundingClientRect(), a = $('.actie').getBoundingClientRect(); bij = rustig() ? (a.top < H ? 1 : 0) : glad((H * .98 - k.bottom) / (H * .24)); if (a.top < H * 1.1) { const doel = naarTuin(slot[0], slot[1] - scrollY, maat), van = naarTuin(W + maat, k.top - H * .5, maat); plek.copy(van).lerp(doel, bij) } }
    const papier = Math.max(t0 ? 1 - los : 0, bij); if (los < 1 && t0) plek.lerp(naarTuin(...t0, maat), 1 - los)
    const rust = Math.max(glad((papier - .93) / .07), glad((opDodde - .95) / .05)), vlieg = 1 - rust

    // hij wijkt uit voor de muis
    const scherm = () => { const p = plek.clone().applyMatrix4(C.matrixWorldInverse), d = -p.z; return [(p.x / d / tv / r + 1) / 2 * W, balk + zak + (1 - p.y / d / tv) / 2 * Hb, d] }
    let [sx, sy, sd] = scherm(); const dx = sx + schrik.x - muis.x, dy = sy + schrik.y - muis.y, af = Math.hypot(dx, dy) || 1, duw = rustig() || klein ? 0 : klem(1 - af / 150) * 2600
    schrik.vx += (dx / af * duw - schrik.x * 26 - schrik.vx * 7.5) * dt; schrik.vy += (dy / af * duw - schrik.y * 26 - schrik.vy * 7.5) * dt; schrik.x += schrik.vx * dt; schrik.y += schrik.vy * dt; const bang = klem(Math.hypot(schrik.x, schrik.y) / 26), actief = Math.max(vlieg, bang), px = sd / pxm
    plek.addScaledVector(R, (schrik.x + actief * (Math.sin(tijd * 1.7) * 7 + Math.sin(tijd * 3.9) * 3)) * px).addScaledVector(U, (-schrik.y + actief * (Math.sin(tijd * 2.3 + 1) * 6 + Math.sin(tijd * 5.1) * 2)) * px);[sx, sy, sd] = scherm()

    // koers: in de vliegrichting zoals je die op het scherm ziet, in rust een vaste houding
    if (eerste) { was.set(sx, sy, sd); snel.set(0, 0, 0) } const n = V((sx - was.x) / Math.max(dt, .001), -(sy - was.y) / Math.max(dt, .001), (sd - was.z) / px / Math.max(dt, .001)); was.set(sx, sy, sd); if (n.length() < 6000) snel.lerp(n, 1 - Math.exp(-dt * 6))
    const gang = klem((snel.length() - 25) / 160), wens = R.clone().multiplyScalar(snel.x).addScaledVector(U, snel.y * .45).addScaledVector(B, klem(-snel.z * .3, -.4 * snel.length(), .1 * snel.length()) - snel.length() * .2); if (gang > 0 && wens.lengthSq() > 1) koers.lerp(wens.normalize(), (1 - Math.exp(-dt * 5)) * gang).normalize()
    const rug = V(0, 0, 1).addScaledVector(B, 1.5).addScaledVector(R, klem(snel.x / 900, -.5, .5)); draai(koers, rug, doelStand); const st = new Quaternion()
    if (papier > 0) { const kop = R.clone().multiplyScalar(bij > los ? .55 : -.62).addScaledVector(U, .8); doelStand.slerp(draai(kop, B.clone().addScaledVector(U, -.12), st), glad((papier - .55) / .4) * (1 - bang)) } else if (opDodde > 0) doelStand.slerp(draai(V(.30, -.90, .42), V(-.95, -.30, 1), st), glad((opDodde - .5) / .45) * (1 - bang))
    eerste ? stand.copy(doelStand) : stand.slerp(doelStand, 1 - Math.exp(-dt * 9)); eerste = false

    // het dier zelf
    const s = SPAN / 61 * (1 + 1.6 * glad(opDodde) * (1 - papier)); dier.scale.setScalar(s); dier.quaternion.copy(stand); dier.position.copy(plek); if (opDodde > 0) dier.position.addScaledVector(V(0, 0, 1).applyQuaternion(stand), 5.6 * s * glad((opDodde - .8) / .2))
    const slag = tijd * 61; for (const v of M.vleugels) { const fase = slag + (v.w ? 1.9 : 0), rustig_ = (v.w ? .02 : -.05) + Math.sin(tijd * .9) * .015; v.standen.forEach((m, k) => { const a = Math.sin(fase - k * .2) * .5 + .12, h = rustig_ * (1 - actief) + a * actief; m.rotation.x = v.s * h; m.rotation.z = v.s * ((v.w ? .10 : -.06) + .14 * (1 - actief) * -1 + actief * Math.cos(fase - k * .2) * .08); m.visible = !k || actief > .02; m.material.opacity = (k ? .55 * (1 - k / 7) * actief : 1) * (1 + 1.5 * (1 - papier)); m.material.color.setScalar(1 + .9 * (1 - papier) * (1 - rit.nacht) + 2.4 * papier * rit.nacht) }) }
    for (const g of M.poten) g.scale.set(1, 1 - .45 * actief, 1 - .75 * actief); M.kop.rotation.set(Math.sin(tijd * .7) * .10 * rust + Math.sin(tijd * 2.9) * .04, 0, Math.sin(tijd * .43) * .12 * rust)
    const nacht = rit.nacht * (1 - papier * .9); zon.intensity = 3.4 - 2.7 * nacht; zon.color.set('#FFDDB0').lerp(new Color('#9DB8E8'), nacht); lucht.intensity = .7 - .3 * nacht; S.environmentIntensity = (.62 + .5 * papier * (1 - nacht)) * (1 - .6 * nacht)

    // het venster volgt de libel; boven papier ligt hij op de tekst-laag, boven de tuin eronder zodat kaarten altijd leesbaar blijven
    const x = Math.round(sx - VENSTER / 2), y = Math.round(sy - VENSTER / 2), uit = (!t0 && los < 1 && !bij) || sx < -maat || sx > W + maat || sy < balk - maat || sy > H + maat || (rustig() && papier < 1); doek.style.visibility = uit ? 'hidden' : 'visible'; if (uit) return
    C.setViewOffset(W, Hb, x, y - balk - zak, VENSTER, VENSTER); C.updateProjectionMatrix(); doek.style.transform = `translate3d(${x}px,${y}px,0)`; doek.dataset.laag = papier > .02 ? 'papier' : 'tuin'
    const hoog = 3 + 22 * (1 - glad((papier - .8) / .2)) + 8 * bang; doek.style.filter = papier > .02 ? `drop-shadow(${(hoog * .8).toFixed(1)}px ${hoog.toFixed(1)}px ${(2 + hoog * .45).toFixed(1)}px rgba(32,32,32,${(.34 * glad(papier * 1.4) * (1 - .4 * bang)).toFixed(2)}))` : ''; gl.render(S, C)
  }
  return { stap, pas () {}, stand: () => ({ was: was.toArray(), laag: doek.dataset.laag, zicht: doek.style.visibility }), weg () { weg = true; removeEventListener('pointermove', muisweg); S.traverse(o => { o.geometry?.dispose(); o.material?.dispose?.() }); vlies.dispose(); S.environment.dispose(); gl.dispose(); gl.forceContextLoss(); doek.remove() } }
}
