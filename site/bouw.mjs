// Bouwt de hele site: vite bundelt script en stijl, daarna krijgt elke route zijn eigen volledige HTML.  node site/bouw.mjs
import { build } from 'vite'
import { readFileSync, writeFileSync, mkdirSync, existsSync, readdirSync } from 'node:fs'
import { esc, L, t, lees } from './hulp.mjs'
import { PAGINAS, JOURNAAL } from './paginas.mjs'
const BASIS = (process.env.SITE_URL || (process.env.VERCEL_URL ? 'https://' + process.env.VERCEL_URL : 'http://localhost:4173')).replace(/\/$/, '')
const PREVIEW = process.env.VERCEL_ENV !== 'production' || !process.env.SITE_URL
await build({ configFile: false, logLevel: 'warn', publicDir: 'public', build: { outDir: 'dist', emptyOutDir: true, manifest: 'manifest.json', assetsInlineLimit: 0, rollupOptions: { input: 'src/main.js' } } })
const man = JSON.parse(readFileSync('dist/manifest.json')), ing = man['src/main.js'], js = '/' + ing.file, css = (ing.css || []).map(c => '/' + c)
const lettertypen = readdirSync('dist/assets').filter(f => /(syne-latin-700|montserrat-latin-wght-normal).*woff2$/.test(f))
const ritten = existsSync('public/rit/g') ? readdirSync('public/rit/g').map(f => parseInt(f)).sort((a, b) => a - b) : []
const stap = ritten.length > 1 ? Math.min(...ritten.slice(1).map((f, i) => f - ritten[i])) : 8
const pad = JSON.stringify({ laatste: 240, stap, paginas: PAGINAS.filter(p => !p.verborgen).map(p => ({ pad: p.pad, halte: p.halte, code: p.code, toets: p.sneltoets, naam: p.naam })), journaal: JOURNAAL }).replace(/</g, '\\u003c')
const maq = existsSync('public/model/maquette.json') ? lees('public/model/maquette.json') : null
const kaart = maq ? `<svg class="kaartje" viewBox="-9.5 -12 19 21.5" aria-hidden="true"><rect x="-9.4" y="-11.9" width="18.8" height="21.3" rx=".2"/><polygon points="${maq.oever.map(([x, y]) => `${x},${-y}`).join(' ')}"/><rect x="${maq.vlonder[0]}" y="${-maq.vlonder[3]}" width="${maq.vlonder[1] - maq.vlonder[0]}" height="${maq.vlonder[3] - maq.vlonder[2]}"/><polyline points="${maq.muur.map(([x, y]) => `${x},${-y}`).join(' ')}"/>${maq.stap.map(([x, y]) => `<circle cx="${x}" cy="${-y}" r=".3"/>`).join('')}<g class="jij"><path d="M0 0L-1.7 -4.2L1.7 -4.2Z"/><circle r=".62"/></g></svg>` : ''
const zaakgegevens = { '@context': 'https://schema.org', '@type': 'LocalBusiness', '@id': BASIS + '/#studio', name: 'GRØNN Studio', slogan: 'Designing Living Ecosystems', url: BASIS, email: 'hello@gronn.studio', telephone: '+31618118014', founder: { '@type': 'Person', name: 'Nick Peters' }, address: { '@type': 'PostalAddress', addressLocality: 'Stein', addressRegion: 'Limburg', addressCountry: 'NL' }, areaServed: { '@type': 'GeoCircle', geoMidpoint: { '@type': 'GeoCoordinates', latitude: 50.97, longitude: 5.77 }, geoRadius: 30000 }, vatID: 'NL005473265B04', image: BASIS + '/og.jpg' }
const nav = ['/vijvers', '/tuinen', '/plattegrond', '/werk', '/shop', '/studio', '/journaal'].map(p => PAGINAS.find(q => q.pad === p))
const schakel = (groep, naam, opties) => `<fieldset><legend>${t('span', naam)}</legend><div class="segment">${opties.map(([w, o]) => `<label><input type="radio" name="${groep}" value="${w}">${t('span', o)}</label>`).join('')}</div></fieldset>`
const vink = (id, o) => `<label class="vink"><input type="checkbox" name="${id}">${t('span', o)}</label>`

const pagina = p => {
  const titel = p.pad === '/' ? p.titel : L(`${p.titel.nl} | GRØNN Studio`, `${p.titel.en} | GRØNN Studio`), oms = L(p.oms.nl.slice(0, 200), (p.oms.en ?? p.oms.nl).slice(0, 200)), h = String(p.halte).padStart(4, '0')
  const ld = [zaakgegevens]; if (p.dienst) ld.push({ '@context': 'https://schema.org', '@type': 'Service', name: p.dienst, description: p.oms.nl, provider: { '@id': BASIS + '/#studio' }, areaServed: 'Stein en omgeving, tot ongeveer 30 km' }); if (p.ouder) ld.push({ '@context': 'https://schema.org', '@type': 'BreadcrumbList', itemListElement: [['Werk', '/werk'], [p.titel.nl, p.pad]].map(([n, u], i) => ({ '@type': 'ListItem', position: i + 1, name: n, item: BASIS + u })) })
  return `<!doctype html>
<html lang="nl" data-geen-js>
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title data-en="${esc(titel.en)}">${esc(titel.nl)}</title>
<meta name="description" content="${esc(oms.nl)}" data-en="${esc(oms.en)}">
<link rel="canonical" href="${BASIS}${p.pad === '/' ? '/' : p.pad}">${PREVIEW || p.verborgen ? '\n<meta name="robots" content="noindex">' : ''}
<meta property="og:type" content="website"><meta property="og:site_name" content="GRØNN Studio"><meta property="og:locale" content="nl_NL"><meta property="og:title" content="${esc(titel.nl)}"><meta property="og:description" content="${esc(oms.nl)}"><meta property="og:url" content="${BASIS}${p.pad}"><meta property="og:image" content="${BASIS}${p.foto ? `/foto/${p.foto}.webp` : '/og.jpg'}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/icon.png" type="image/png"><meta name="theme-color" content="#EFEEEA">
<script>(d=>{let v={};try{v=JSON.parse(localStorage.gronn||'{}')}catch{}delete d.dataset.geenJs;const u=+new Intl.DateTimeFormat('en-GB',{hour:'numeric',hour12:false,timeZone:'Europe/Amsterdam'}).format(new Date),n=u>=19||u<7;d.dataset.licht=v.licht==='donker'||(v.licht!=='licht'&&n)?'donker':'licht';d.dataset.weergave=v.weergave||'klassiek';d.style.fontSize=(v.tekst||100)+'%';for(const k of['contrast','lijnen','rustig'])if(v[k]||(k==='rustig'&&matchMedia('(prefers-reduced-motion:reduce)').matches))d.dataset[k]='';if(v.taal==='en')d.lang='en'})(document.documentElement)</script>
${lettertypen.map(f => `<link rel="preload" href="/assets/${f}" as="font" type="font/woff2" crossorigin>`).join('\n')}
${css.map(c => `<link rel="stylesheet" href="${c}">`).join('')}
<script type="module" src="${js}"></script>
<script type="application/ld+json">${JSON.stringify(ld.length > 1 ? ld : ld[0]).replace(/</g, '\\u003c')}</script>
</head>
<body data-pad="${p.pad}" data-halte="${p.halte}" data-code="${p.code}"${p.zonderBeeld ? ' data-zonder-beeld' : ''}>
${t('a', L('Naar de inhoud', 'Skip to content'), 'class="overslaan" href="#inhoud"')}
<header class="balk"><a class="merk" href="/" aria-label="GRØNN Studio, home"><img class="m-licht" src="/merk/woordmerk-antraciet.svg" width="131" height="28" alt=""><img class="m-donker" src="/merk/woordmerk-wit.svg" width="131" height="28" alt=""></a>
<nav aria-label="Hoofdmenu" data-en-aria-label="Main menu">${nav.map(q => t('a', q.naam, `href="${q.pad}"${q.pad === p.pad || q.pad === p.ouder ? ' aria-current="page"' : ''}`)).join('')}</nav>
<div class="balk-rechts"><button type="button" class="taal" data-taal><span lang="nl">NL</span><span aria-hidden="true">/</span><span lang="en">EN</span></button><button type="button" class="tekstknop zoekknop" data-open="zoek"><span data-en="Search">Zoek</span></button><button type="button" class="tekstknop" data-open="weergave"><span data-en="Display">Weergave</span></button><a class="knop vol klein-knop" href="/kennismaken" data-en="Get in touch">Kennismaken</a><button type="button" class="tekstknop menuknop" data-open="menu"><span>Menu</span></button></div></header>
<div id="beeld" aria-hidden="true">${ritten.length ? `<img src="/rit/g/${h}.webp" srcset="/rit/k/${h}.webp 1100w, /rit/g/${h}.webp 1600w" sizes="100vw" width="1600" height="900" alt="" fetchpriority="high">` : ''}<canvas></canvas><div class="beeld-info"><span class="merkje" data-en="Visualisation">Visualisatie</span>${kaart}</div><div class="titelblok"><b>GRØNN Studio</b><span data-blok-naam data-en="${esc(p.naam.en)}">${esc(p.naam.nl)}</span><span data-blok-code>${p.code}</span><span data-en="Drawn: N. Peters">Getekend: N. Peters</span></div></div>
<main id="inhoud">${p.html}</main>
<footer class="voet"><div class="maat"><p class="voet-groot" data-en="Designing Living Ecosystems" lang="en">Designing Living Ecosystems</p><div class="voet-kolommen"><div><a href="tel:+31618118014">06 181 180 14</a><a href="mailto:hello@gronn.studio">hello@gronn.studio</a><a href="https://wa.me/31618118014">WhatsApp</a></div><div>${PAGINAS.filter(q => q.sneltoets && q.pad !== '/').map(q => t('a', q.naam, `href="${q.pad}"`)).join('')}</div><div><a href="https://instagram.com/gronn.studio">Instagram</a><a href="https://www.linkedin.com/in/nick-peters-58678a431">LinkedIn</a><a href="https://gronn.studio/voorwaarden" data-en="Terms (in Dutch)">Voorwaarden</a><a href="https://gronn.studio/privacy">Privacy</a></div><div><span>GRØNN Studio, Stein</span><span>KVK 42072154</span><span data-en="VAT NL005473265B04">BTW NL005473265B04</span></div></div></div></footer>
<dialog id="menu" class="vel" aria-label="Menu"><div class="vel-kop"><strong>Menu</strong><button type="button" data-sluit data-en="Close">Sluiten</button></div><nav>${PAGINAS.filter(q => q.sneltoets).map(q => t('a', q.naam, `href="${q.pad}"`)).join('')}</nav></dialog>
<dialog id="weergave" class="vel" aria-label="Weergave" data-en-aria-label="Display"><div class="vel-kop"><strong data-en="Display">Weergave</strong><button type="button" data-sluit data-en="Close">Sluiten</button></div><form>${schakel('taal', L('Taal', 'Language'), [['nl', L('Nederlands')], ['en', L('English')]])}${schakel('licht', L('Licht', 'Light'), [['auto', L('Auto')], ['licht', L('Licht', 'Light')], ['donker', L('Donker', 'Dark')]])}<p class="noot" data-en="Auto follows the clock in Stein: Golden hour by day, Blue hour from 19:00 to 07:00.">Auto volgt de klok in Stein: overdag Gouden Uur, van 19.00 tot 07.00 uur Blauwe Uur.</p>${schakel('weergave', L('Tekening', 'Drawing'), [['klassiek', L('Klassiek', 'Classic')], ['blueprint', L('Blueprint')]])}${schakel('tekst', L('Tekstgrootte', 'Text size'), [100, 115, 130, 150].map(n => [String(n), L(n + '%')]))}<div class="vinken">${vink('contrast', L('Meer contrast', 'Higher contrast'))}${vink('lijnen', L('Links onderstrepen', 'Underline links'))}${vink('rustig', L('Minder beweging', 'Reduce motion'))}${vink('toetsen', L('Sneltoetsen met G en een letter', 'Shortcuts with G and a letter'))}${vink('geluid', L('Geluid van wind en water', 'Sound of wind and water'))}</div></form></dialog>
<dialog id="zoek" class="vel zoek" aria-label="Zoeken" data-en-aria-label="Search"><div class="vel-kop"><label><span class="alleen-lezer" data-en="Search">Zoeken</span><input type="search" autocomplete="off" placeholder="Zoek een pagina of artikel" data-en-placeholder="Search a page or article"></label><button type="button" data-sluit data-en="Close">Sluiten</button></div><ul></ul></dialog>
<div class="alleen-lezer" aria-live="polite" id="melding"></div>
<script type="application/json" id="gegevens">${pad}</script>
<script>if(document.documentElement.lang==='en')for(const e of document.querySelectorAll('[data-en]')){e.dataset.nl=e.tagName==='META'?e.content:e.textContent;e.tagName==='META'?e.content=e.dataset.en:e.textContent=e.dataset.en}</script>
</body></html>`
}
for (const p of PAGINAS) { const f = p.pad === '/' ? 'dist/index.html' : p.pad === '/404' ? 'dist/404.html' : `dist${p.pad}/index.html`; mkdirSync(f.replace(/\/[^/]*$/, ''), { recursive: true }); writeFileSync(f, pagina(p)) }
writeFileSync('dist/sitemap.xml', `<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${PAGINAS.filter(p => !p.verborgen).map(p => `<url><loc>${BASIS}${p.pad}</loc></url>`).join('')}</urlset>`)
writeFileSync('dist/robots.txt', PREVIEW ? 'User-agent: *\nDisallow: /\n' : `User-agent: *\nAllow: /\nSitemap: ${BASIS}/sitemap.xml\n`)
console.log(`${PAGINAS.length} pagina's, ${ritten.length} beelden van de rit (stap ${stap})`)
