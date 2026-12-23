// Haalt de CC0-modellen, materialen en lichtopnames van polyhaven.com op en controleert elk bestand.
// Draaien: node blender/haal-assets.mjs      (wat al klopt, wordt overgeslagen)
import fs from 'node:fs'; import path from 'node:path'; import { createHash } from 'node:crypto'; import { fileURLToPath } from 'node:url'
const HIER = path.join(path.dirname(fileURLToPath(import.meta.url)), 'assets')
const MODELLEN = `fern_02 grass_medium_01 grass_medium_02 grass_bermuda_01 moss_01 nettle_plant dandelion_01 celandine_01 periwinkle_plant weed_plant_02
shrub_01 shrub_02 shrub_03 shrub_04 shrub_sorrel_01 flower_ursinia flower_heliophila flower_empodium tree_small_02 island_tree_01 island_tree_02
tree_stump_01 bark_debris_01 dry_branches_medium_01 root_cluster_01 rock_moss_set_01 rock_moss_set_02 rock_07 rock_09 boulder_01 stone_01
namaqualand_boulder_02 namaqualand_boulder_05 sand_rocks_small_01 planter_pot_clay watering_can_metal_01 rusted_spade_01 trowel_01 seeding_tray_01
wooden_lantern_01 potted_plant_04 garden_gloves_01`.split(/\s+/)
const MATERIALEN = `brown_mud_leaves_01 forest_ground_04 grass_path_2 excavated_soil_wall ganges_river_pebbles river_small_rocks large_sandstone_blocks_01
white_sandstone_blocks_02 weathered_planks oak_wood_planks leafy_grass farm_soil`.split(/\s+/)
const LICHT = ['residential_garden', 'suburban_garden', 'evening_meadow']
const H = { headers: { 'User-Agent': 'asset-browser/1.0' } }, taken = [], fouten = []
const tak = (doel, f) => {
  const p = path.resolve(HIER, doel), u = new URL(f.url)
  if (!p.startsWith(HIER + path.sep) || !u.hostname.endsWith('.polyhaven.org')) return fouten.push('geweigerd ' + doel + ' ' + u.hostname)
  taken.push({ p, url: f.url, md5: f.md5, size: f.size })
}
const lijst = [...MODELLEN.map(n => [n, 'm']), ...MATERIALEN.map(n => [n, 't']), ...LICHT.map(n => [n, 'h'])]
const pool = async (rij, n, fn) => { const q = [...rij]; await Promise.all(Array.from({ length: n }, async () => { while (q.length) await fn(q.shift()) })) }
await pool(lijst, 8, async ([n, s]) => {
  try {
    const f = await (await fetch('https://api.polyhaven.com/files/' + n, H)).json()
    if (s === 'm') { const b = (f.blend['2k'] ?? f.blend['1k']).blend; tak(`modellen/${n}/${n}.blend`, b); for (const [k, q] of Object.entries(b.include ?? {})) tak(`modellen/${n}/${k}`, q) }
    if (s === 't') for (const k of ['Diffuse', 'nor_gl', 'Rough', 'Displacement']) if (f[k]) tak(`materialen/${n}/${k}.jpg`, f[k]['4k'].jpg)
    if (s === 'h') tak(`licht/${n}.exr`, f.hdri['4k'].exr)
  } catch (e) { fouten.push(n + ' ' + e.message) }
})
const som = b => createHash('md5').update(b).digest('hex'); let mb = 0
await pool(taken, 6, async t => {
  for (let poging = 1; ; poging++) try {
    if (fs.existsSync(t.p) && som(fs.readFileSync(t.p)) === t.md5) return
    const b = Buffer.from(await (await fetch(t.url, H)).arrayBuffer()); if (som(b) !== t.md5) throw new Error('controlegetal klopt niet')
    fs.mkdirSync(path.dirname(t.p), { recursive: true }); fs.writeFileSync(t.p, b); mb += b.length / 1e6; return
  } catch (e) { if (poging === 3) { fouten.push(t.p + ' ' + e.message); return } }
})
console.log(`${taken.length} bestanden, ${mb.toFixed(0)} MB opgehaald, ${fouten.length} fouten`); fouten.forEach(f => console.log('FOUT', f)); process.exit(fouten.length ? 1 : 0)
