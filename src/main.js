import './stijl.css'
import Lenis from 'lenis'
import { Rit } from './rit.js'
const D = document, R = D.documentElement, $ = (s, w = D) => w.querySelector(s), $$ = (s, w = D) => [...w.querySelectorAll(s)]
const G = JSON.parse($('#gegevens').textContent), klem = (x, a, b) => Math.min(b, Math.max(a, x))
let V = { taal: 'nl', licht: 'auto', weergave: 'klassiek', tekst: '100', toetsen: true }; try { Object.assign(V, JSON.parse(localStorage.gronn || '{}')) } catch { /* privémodus */ }
if (!('rustig' in V) && matchMedia('(prefers-reduced-motion:reduce)').matches) V.rustig = true
const bewaar = () => { try { localStorage.gronn = JSON.stringify(V) } catch { /* privémodus */ } }
const rustig = () => 'rustig' in R.dataset, en = () => R.lang === 'en', zeg = o => en() ? o.en : o.nl

// ------------------------------------------------------------------ taal: de tekst wisselt, de plek blijft
const KENM = ['alt', 'aria-label', 'placeholder']
function vertaal (wortel = D) {
  if (en() || $('h1[data-nl]')) $$('h1[aria-label]', wortel).forEach(h => h.removeAttribute('aria-label'))
  for (const e of $$('[data-en]', wortel)) { const meta = e.tagName === 'META'; if (e.dataset.nl === undefined) e.dataset.nl = meta ? e.content : e.textContent; const w = en() ? e.dataset.en : e.dataset.nl; meta ? e.content = w : e.textContent = w }
  for (const k of KENM) for (const e of $$(`[data-en-${k}]`, wortel)) { if (!e.hasAttribute('data-nl-' + k)) e.setAttribute('data-nl-' + k, e.getAttribute(k)); e.setAttribute(k, e.getAttribute(`data-${en() ? 'en' : 'nl'}-${k}`)) }
}
function kopGroei (h) { if (!h || rustig() || h.querySelector('.regel')) return; const w = h.textContent.trim().split(/\s+/); h.setAttribute('aria-label', h.textContent); h.innerHTML = ''; w.forEach((q, i) => { const a = D.createElement('span'), b = D.createElement('span'); a.className = 'regel'; a.ariaHidden = 'true'; b.style.setProperty('--n', i); b.textContent = q; a.append(b); h.append(a, i < w.length - 1 ? ' ' : '') }) }

// ------------------------------------------------------------------ het beeld
const doek = $('#beeld canvas'), klein = innerWidth < 900; let rit = null
const net = navigator.connection, spaar = net?.saveData, traag = spaar || /2g|3g/.test(net?.effectiveType || ''), body = D.body
if (doek && $('#beeld img')) {
  try { rit = new Rit(doek, { laatste: G.laatste, map: '/rit', klein, stap: traag ? Math.max(2, G.stap) : G.stap }) } catch { doek.remove() }
  if (rit) { rit.nu = rit.doel = rit.rust(+body.dataset.halte); rit.rondom(rit.nu, 0) }
}
// plek van de camera op het kaartje: beeld, x, y, richting in graden (zelfde haltes als in blender/wereld.py)
const PLEK = [[0, .6, 1.4, 0], [32, -1.5, -9, 10], [56, -2, -9.3, 11], [76, -2.2, -7.4, 13], [98, -2.5, -4.6, -10], [116, -2.35, -2.3, -40], [136, -2.05, -2, 9], [156, -1.5, -1.3, 41], [172, -1.62, .9, 52], [188, -1.45, 3.3, 73], [202, -.4, 3, 33], [214, 1, 2, 2], [228, .6, -2.4, 3], [240, .2, -7.6, 4]]
const jij = $('.jij')
function wijs (f) { if (!jij) return; let i = 0; while (i < PLEK.length - 2 && PLEK[i + 1][0] < f) i++; const a = PLEK[i], b = PLEK[i + 1], t = klem((f - a[0]) / (b[0] - a[0]), 0, 1), m = k => a[k] + (b[k] - a[k]) * t; jij.setAttribute('transform', `translate(${m(1).toFixed(2)} ${(-m(2)).toFixed(2)}) rotate(${m(3).toFixed(1)})`) }

// ankers: welke hoogte van de pagina hoort bij welk beeld
let ankers = []
function meet () {
  ankers = []; const H = innerHeight, y = e => { const r = e.getBoundingClientRect(); return [r.top + scrollY, r.height] }
  const ritd = $('[data-rit]')
  if (ritd) for (const e of ritd.children) { const [t, h] = y(e); if (e.dataset.halte) { const m = t + h - H; ankers.push([m - H * .16, +e.dataset.halte], [m + H * .18, +e.dataset.halte]) } else ankers.push([e === ritd.firstElementChild ? Math.max(0, t - H * .35) : t, +e.dataset.van]) }
  else for (const e of $$('.raam')) { const [t, h] = y(e); ankers.push([Math.max(0, t - H), +e.dataset.van], [t + h, +e.dataset.tot]) }
}
function beeldBij (y) { if (!ankers.length) return +body.dataset.halte; if (y <= ankers[0][0]) return ankers[0][1]; for (let i = 1; i < ankers.length; i++) if (y < ankers[i][0]) { const [a, f] = ankers[i - 1], [b, g] = ankers[i], t = (y - a) / (b - a || 1); return f + (g - f) * ($('[data-rit]') ? t * t * (3 - 2 * t) : t) } return ankers.at(-1)[1] }

let lenis = null
function rol () { if (lenis) { lenis.destroy(); lenis = null } if (!rustig() && matchMedia('(pointer:fine)').matches) lenis = new Lenis({ lerp: .11, anchors: { offset: -72 }, prevent: e => !!e.closest?.('dialog') }) }
// het eerste venster laat het midden van het beeld zien: het beeld schuift mee tot het venster vol in beeld is
const lagen = $$('#beeld img,#beeld>canvas'), BALK = 72; let schuifNu = -1
function schuif () { const r = $('.raam'), y = r && !main.classList.contains('weg') ? Math.max(0, Math.min(innerHeight, r.getBoundingClientRect().top - BALK)) * .62 : 0; if (Math.abs(y - schuifNu) < .3) return; schuifNu = y; for (const l of lagen) l.style.transform = y ? `translate3d(0,${y.toFixed(1)}px,0)` : '' }
const main = $('#inhoud'), modellen = new Set(); let vorige = performance.now(), zichtbaar = true
function lus (nu) {
  const dt = Math.min(.05, (nu - vorige) / 1000); vorige = nu; lenis?.raf(nu)
  if (rit && !('zonderBeeld' in body.dataset)) {
    if (!rit.vlucht && !bezig) { const f = beeldBij(scrollY); rit.doel = rustig() ? Math.round(f / 40) * 40 === f ? f : dichtst(f) : f }
    const r = $('.raam,.halte') ; if (rit.vlucht || !r || inBeeld) { rit.stap(dt, rustig()); wijs(rit.nu); schuif() }
  }
  for (const m of modellen) m.stap(dt)
  if (zichtbaar) requestAnimationFrame(lus)
}
// bij minder beweging springt het beeld van halte naar halte in plaats van te rijden
function dichtst (f) { const h = ankers.map(a => a[1]); return h.length ? h.reduce((a, b) => Math.abs(b - f) < Math.abs(a - f) ? b : a) : f }
let inBeeld = true; const kijk = new IntersectionObserver(l => { for (const e of l) e.isIntersecting ? gezien.add(e.target) : gezien.delete(e.target); inBeeld = gezien.size > 0 }), gezien = new Set()
D.addEventListener('visibilitychange', () => { const w = zichtbaar; zichtbaar = !D.hidden; if (zichtbaar && !w) { vorige = performance.now(); requestAnimationFrame(lus) } geluid.stil(D.hidden) })

// ------------------------------------------------------------------ inhoud tot leven brengen
let ruim = []
function leef () {
  ruim.forEach(f => f()); ruim = []; modellen.clear(); kijk.disconnect(); gezien.clear(); $$('.raam,.halte').forEach(e => kijk.observe(e))
  for (const r of $$('.reeks')) {
    const s = $('input', r), kn = $$('[data-stand]', r); let anim = 0
    const zet = v => { r.style.setProperty('--stand', v); s.value = v; const n = Math.round(v); kn.forEach((k, i) => k.setAttribute('aria-pressed', i === n)); s.setAttribute('aria-valuetext', kn[n].textContent) }
    const naar = (v, duur) => { cancelAnimationFrame(anim); const a = +s.value, t0 = performance.now(); if (rustig()) return zet(v); const f = t => { const q = klem((t - t0) / duur, 0, 1), e = q * q * (3 - 2 * q); zet(a + (v - a) * e); if (q < 1) anim = requestAnimationFrame(f) }; anim = requestAnimationFrame(f) }
    s.addEventListener('input', () => { cancelAnimationFrame(anim); zet(+s.value) }); kn.forEach((k, i) => k.addEventListener('click', () => naar(i, 700))); zet(+s.value)
    if (r.dataset.reeks === 'groei' && !rustig()) { const o = new IntersectionObserver(([e]) => { if (e.isIntersecting) { o.disconnect(); Promise.allSettled($$('img', r).map(i => { i.loading = 'eager'; return i.decode() })).then(() => { zet(0); setTimeout(() => naar(3, 3000), 500) }) } }, { threshold: .5 }); o.observe($('.reeks-beeld', r)); ruim.push(() => o.disconnect()) }
    ruim.push(() => cancelAnimationFrame(anim))
  }
  for (const e of $$('[data-model]')) { const o = new IntersectionObserver(async ([q]) => { if (!q.isIntersecting) return; o.disconnect(); try { const { maquette } = await import('./maquette.js'); if (!e.isConnected) return; const m = await maquette(e, { rustig, donker: () => R.dataset.licht === 'donker', blauw: () => R.dataset.weergave === 'blueprint' }); if (!e.isConnected) return m.weg(); modellen.add(m); e.model = m; ruim.push(() => m.weg()) } catch (f) { console.info('3D niet beschikbaar, het stilstaande beeld blijft staan.', f.message) } }, { rootMargin: '300px' }); o.observe(e); ruim.push(() => o.disconnect()) }
  $$('[data-filter]').forEach(k => k.addEventListener('click', () => { $$('[data-filter]').forEach(q => q.setAttribute('aria-pressed', q === k)); $$('.stukken li').forEach(l => { l.hidden = !!k.dataset.filter && l.dataset.cat !== k.dataset.filter }) }))
  const f = $('[data-formulier]')
  if (f) { const o = new URLSearchParams(location.search).get('onderwerp'); if (o && [...f.Onderwerp.options].some(q => q.value === o)) f.Onderwerp.value = o
    f.addEventListener('submit', e => { e.preventDefault(); const kies = n => f[n].selectedOptions[0].textContent, r = [en() ? 'Hi Nick,' : 'Hoi Nick,', '', f.Bericht.value.trim(), '', `${en() ? 'About' : 'Onderwerp'}: ${kies('Onderwerp')}`]; if (f.Budget.value) r.push(`Budget: ${kies('Budget')}`); if (f.Plaats.value) r.push(`${en() ? 'Town' : 'Plaats'}: ${f.Plaats.value.trim()}`); r.push('', f.Naam.value.trim()); const t = encodeURIComponent(r.join('\n')); if (e.submitter?.value === 'mail') location.href = `mailto:hello@gronn.studio?subject=${encodeURIComponent((en() ? 'Introduction: ' : 'Kennismaken: ') + kies('Onderwerp'))}&body=${t}`; else open('https://wa.me/31618118014?text=' + t, '_blank', 'noopener') }) }
  if (body.dataset.pad === '/' && rit && !spaar) { let af = false; ruim.push(() => { af = true }); const start = async () => { try { if (af) return; const { libel } = await import('./libel.js'); if (af) return; const m = await libel({ rit, rustig, klein, blauw: () => R.dataset.weergave === 'blueprint' }); if (af) return m.weg(); modellen.add(m); ruim.push(() => m.weg()) } catch (f) { console.info('De libel is niet beschikbaar.', f.message) } }; (window.requestIdleCallback || setTimeout)(start, { timeout: 4000 }) }
  requestAnimationFrame(meet)
}
new ResizeObserver(() => meet()).observe($('#inhoud'))
addEventListener('resize', meet)

// ------------------------------------------------------------------ router: een routewissel is een camerarit
let bezig = 0, teller = 0; const pot = new Map(); history.scrollRestoration = 'manual'
const haal = p => { if (!pot.has(p)) pot.set(p, fetch(p).then(r => { if (!r.ok && r.status !== 404) throw Error(r.status); return r.text() }).catch(e => { pot.delete(p); throw e })); return pot.get(p) }
async function ga (url, { duw = true, y = 0 } = {}) {
  const u = new URL(url, location.href), beurt = ++teller; sluitAlles()
  if (u.pathname === hier && u.search === location.search && duw) { const d = u.hash && $(u.hash); return d ? d.scrollIntoView({ behavior: rustig() ? 'auto' : 'smooth' }) : (lenis ? lenis.scrollTo(0) : scrollTo(0, 0)) }
  bezig = beurt; if (duw) { history.replaceState({ y: scrollY }, ''); history.pushState({ y: 0 }, '', u) }
  const M = $('#inhoud'), uit = !rustig(); if (uit) M.classList.add('weg')
  let nieuw; try { nieuw = new DOMParser().parseFromString(await haal(u.pathname), 'text/html') } catch { return location.assign(u) }
  if (beurt !== teller) return
  const nb = nieuw.body, zonder = 'zonderBeeld' in nb.dataset || 'zonderBeeld' in body.dataset; if (uit) await new Promise(r => setTimeout(r, 260)); if (beurt !== teller) return
  if (uit && !zonder) scrollTo(0, Math.min(scrollY, 0))
  const vlucht = rit && !zonder ? rit.vlieg(+nb.dataset.halte, rustig()) : Promise.resolve(); if (rit && zonder) rit.nu = rit.doel = rit.rust(+nb.dataset.halte)
  await Promise.race([vlucht, new Promise(r => setTimeout(r, uit && !zonder ? 950 : 0))]); if (beurt !== teller) return
  hier = u.pathname; for (const k of ['pad', 'halte', 'code']) body.dataset[k] = nb.dataset[k]; 'zonderBeeld' in nb.dataset ? body.dataset.zonderBeeld = '' : delete body.dataset.zonderBeeld
  $('title').replaceWith(D.importNode($('title', nieuw), true)); for (const s of ['meta[name=description]', 'link[rel=canonical]']) { const a = $(s), b = $(s, nieuw); if (a && b) a.replaceWith(D.importNode(b, true)) }
  M.innerHTML = $('#inhoud', nieuw).innerHTML; const bn = $('[data-blok-naam]', nieuw); if ($('[data-blok-naam]')) $('[data-blok-naam]').replaceWith(D.importNode(bn, true)); if ($('[data-blok-code]')) $('[data-blok-code]').textContent = nb.dataset.code
  $$('.balk nav a').forEach(a => { const p = a.getAttribute('href'); hier === p || hier.startsWith(p + '/') ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current') })
  vertaal(); lenis?.stop(); scrollTo(0, y); lenis?.start(); lenis?.resize(); const h = $('h1', M); leef(); meet(); if (!y) kopGroei(h); M.classList.remove('weg'); h?.focus({ preventScroll: true }); $('#melding').textContent = D.title
  if (u.hash) $(u.hash)?.scrollIntoView(); await vlucht; if (beurt === teller) bezig = 0
}
let hier = location.pathname
const eigen = a => a && a.origin === location.origin && !a.target && !a.hasAttribute('download') && !/\.\w+$/.test(a.pathname)
D.addEventListener('click', e => { const a = e.target.closest('a[href]'); if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || !eigen(a)) return; if (a.classList.contains('overslaan')) return; e.preventDefault(); ga(a.href) })
D.addEventListener('pointerover', e => { const a = e.target.closest?.('a[href]'); if (eigen(a) && !spaar) haal(a.pathname).catch(() => {}) })
addEventListener('popstate', e => ga(location.href, { duw: false, y: e.state?.y || 0 }))
let bw; addEventListener('scroll', () => { clearTimeout(bw); bw = setTimeout(() => { if (!bezig) history.replaceState({ y: scrollY }, '') }, 200) }, { passive: true })

// ------------------------------------------------------------------ weergave, zoeken, sneltoetsen
function pas () {
  R.lang = V.taal; const u = +new Intl.DateTimeFormat('en-GB', { hour: 'numeric', hour12: false, timeZone: 'Europe/Amsterdam' }).format(new Date()), nacht = V.licht === 'donker' || (V.licht === 'auto' && (u >= 19 || u < 7))
  R.dataset.licht = nacht ? 'donker' : 'licht'; R.dataset.weergave = V.weergave; R.style.fontSize = V.tekst + '%'; R.dataset.tekst = V.tekst; for (const k of ['contrast', 'lijnen', 'rustig']) V[k] ? R.dataset[k] = '' : delete R.dataset[k]
  $('meta[name=theme-color]').content = nacht ? '#202020' : '#EFEEEA'; if (rit) { rit.nachtDoel = nacht ? 1 : 0; rit.blauwDoel = V.weergave === 'blueprint' ? 1 : 0 } modellen.forEach(m => m.pas())
  const f = $('#weergave form'); for (const k of ['taal', 'licht', 'weergave', 'tekst']) { const i = $(`[name=${k}][value="${V[k]}"]`, f); if (i) i.checked = true } for (const k of ['contrast', 'lijnen', 'rustig', 'toetsen', 'geluid']) f[k].checked = k === 'geluid' ? geluid.aan : !!V[k]
}
const sluitAlles = () => $$('dialog[open]').forEach(d => d.close())
const openVel = id => { sluitAlles(); $('#' + id).showModal(); if (id === 'zoek') { const i = $('#zoek input'); i.value = ''; vul(); i.focus() } }
$('#weergave form').addEventListener('change', e => { const i = e.target; if (i.name === 'geluid') return i.checked ? geluid.start() : geluid.stop(); const r = V.rustig; V[i.name] = i.type === 'checkbox' ? i.checked : i.value; bewaar(); const taal = i.name === 'taal'; pas(); if (taal) {  vertaal() } if (r !== V.rustig) rol(); requestAnimationFrame(meet) })
D.addEventListener('click', e => { const o = e.target.closest('[data-open]'); if (o) return openVel(o.dataset.open); if (e.target.closest('[data-sluit]') || e.target.matches?.('dialog')) return e.target.closest('dialog').close(); if (e.target.closest('[data-taal]')) { V.taal = en() ? 'nl' : 'en'; bewaar(); pas();  vertaal(); requestAnimationFrame(meet) } })
const kaal = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ø/g, 'o')
let nuI = 0
function vul () { const q = kaal($('#zoek input').value.trim()), l = [...G.paginas.map(p => ({ n: zeg(p.naam), z: p.naam.nl + ' ' + p.naam.en + ' ' + p.code, u: p.pad, k: p.toets && V.toetsen ? 'G ' + p.toets.toUpperCase() : '' })), ...G.journaal.map(a => ({ n: a.t, z: a.t, u: a.u, k: zeg({ nl: 'Journaal', en: 'Journal' }) }))].filter(i => !q || kaal(i.z).includes(q)).slice(0, 12); nuI = 0; const ul = $('#zoek ul'); ul.innerHTML = ''; l.forEach((i, n) => { const li = D.createElement('li'), a = D.createElement('a'), k = D.createElement('kbd'); a.href = i.u; a.textContent = i.n; k.textContent = i.k; a.append(k); li.append(a); if (!n) li.className = 'nu'; ul.append(li) }); if (!l.length) { const li = D.createElement('li'); li.className = 'noot'; li.textContent = zeg({ nl: 'Niets gevonden. Probeer een ander woord.', en: 'Nothing found. Try another word.' }); ul.append(li) } }
$('#zoek input').addEventListener('input', vul)
$('#zoek').addEventListener('keydown', e => { const l = $$('#zoek li:has(a)'); if (!l.length) return; if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); l[nuI]?.classList.remove('nu'); nuI = (nuI + (e.key === 'ArrowDown' ? 1 : l.length - 1)) % l.length; l[nuI].classList.add('nu'); l[nuI].scrollIntoView({ block: 'nearest' }) } if (e.key === 'Enter' && e.target.matches('input')) { e.preventDefault(); $('a', l[nuI]).click() } })
let g = 0
addEventListener('keydown', e => { if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); return openVel('zoek') } if (!V.toetsen || e.metaKey || e.ctrlKey || e.altKey || e.target.closest?.('input,textarea,select,dialog')) return; const k = e.key.toLowerCase(); if (k === 'g') { g = Date.now(); return } if (Date.now() - g < 1200) { const p = G.paginas.find(q => q.toets === k); g = 0; if (p) { e.preventDefault(); ga(p.pad) } } })

// ------------------------------------------------------------------ geluid: gemaakt in de browser, alleen na een klik. Dichter bij het water klinkt meer water
const geluid = { aan: false, start () { this.aan = true; if (this.c) return this.c.resume(); const c = this.c = new AudioContext(), n = c.sampleRate * 4, b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0); let l = 0; for (let i = 0; i < n; i++) { l = (l + .02 * (Math.random() * 2 - 1)) / 1.02; d[i] = l * 3.2 } const laag = (type, f, q, v) => { const s = c.createBufferSource(), w = c.createBiquadFilter(), g = c.createGain(); s.buffer = b; s.loop = true; w.type = type; w.frequency.value = f; w.Q.value = q; g.gain.value = 0; s.connect(w).connect(g).connect(c.destination); s.start(0, Math.random() * 3); g.gain.linearRampToValueAtTime(v, c.currentTime + 2); return g }; const wind = laag('lowpass', 420, .4, .10), water = laag('bandpass', 1500, .8, .0); const lfo = c.createOscillator(), lg = c.createGain(); lfo.frequency.value = .09; lg.gain.value = .045; lfo.connect(lg).connect(wind.gain); lfo.start(); this.tik = setInterval(() => water.gain.setTargetAtTime(rit ? Math.max(0, 1 - Math.abs(rit.nu - 172) / 60) * .30 : .1, c.currentTime, .6), 300) }, stop () { this.aan = false; this.c?.suspend() }, stil (h) { if (this.aan) h ? this.c?.suspend() : this.c?.resume() } }

pas(); vertaal(); rol(); if (rit) { rit.nacht = rit.nachtDoel; rit.blauw = rit.blauwDoel } leef(); meet(); requestAnimationFrame(lus); history.replaceState({ y: scrollY }, '')
if (rit && !spaar && !('zonderBeeld' in body.dataset)) (window.requestIdleCallback || setTimeout)(() => rit.voorraad(8), { timeout: 2500 })
setInterval(() => V.licht === 'auto' && pas(), 60000)
