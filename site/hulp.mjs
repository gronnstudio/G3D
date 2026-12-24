// Kleine bouwstenen voor tweetalige HTML. Nederlands staat in de pagina, Engels reist mee in data-en.
import { readFileSync } from 'node:fs'
export const lees = p => JSON.parse(readFileSync(new URL('../' + p, import.meta.url)))
export const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c])
const recht = s => String(s ?? '').replace(/\s*→\s*$/, '').replace(/€ (\d)/g, '€\u00a0$1')
export const L = (nl, en) => ({ nl, en: en ?? nl })
export const t = (tag, o, attr = '') => { if (typeof o === 'string') o = L(o); const nl = esc(recht(o.nl)), en = esc(recht(o.en ?? o.nl)); return `<${tag}${attr ? ' ' + attr : ''}${nl === en ? '' : ` data-en="${en}"`}>${nl}</${tag.split(' ')[0]}>` }
export const knop = (href, o, soort = 'vol') => t('a', o, `class="knop ${soort}" href="${href}"`)
const maten = lees('content/fotomaten.json')
export const foto = (naam, alt, label, { klas = '', groot = false, maat = '(min-width:900px) 50vw, 100vw' } = {}) => { const [w, h] = maten[naam] ?? [4, 3]; return `<figure class="foto ${klas}"><img src="/foto/${naam}.webp" srcset="/foto/${naam}-k.webp 640w, /foto/${naam}.webp 1200w" sizes="${maat}" width="${w}" height="${h}" alt="${esc(alt)}" ${groot ? 'fetchpriority="high"' : 'loading="lazy"'} decoding="async">${label ? t('figcaption', label) : ''}</figure>` }
export const EIGEN = L('Eigen werk', 'Own work'), SFEER = L('Sfeerbeeld', 'Mood image'), VIS = L('Visualisatie', 'Visualisation')
