# GRØNN Studio, G3D: de tuin als echte wereld, op ooghoogte.
# Draaien: blender -b --factory-startup -t 4 -P blender/wereld.py -- [camera] [breedte] [samples] [licht]
# Assenstelsel van Blender: x rechts, y van de kijker af, z omhoog. Alle maten in meters.
import bpy, bmesh, os, sys, math, re, time
import numpy as np
from mathutils import Vector, noise
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER); A = os.path.join(HIER, 'assets')
arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
CAM = arg[0] if arg else 'entree'; BREED = int(arg[1]) if len(arg) > 1 else 960; SMP = int(arg[2]) if len(arg) > 2 else 48; LICHT = arg[3] if len(arg) > 3 else 'goud'
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; rng = np.random.default_rng(7); T0 = time.time()
import planten
def tik(t): print('[%5.1fs] %s' % (time.time() - T0, t), flush=True)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ruis(x, y, f=1., z=0.): return noise.noise(Vector((x * f, y * f, z)))

# ------------------------------------------------------------------ vorm van de tuin
PX, PY, RX, RY, PEIL = 1.6, 2.2, 3.5, 2.5, -.10
def straal(a): return 1 + .10 * np.sin(2 * a + .6) + .07 * np.sin(3 * a + 2.2) + .035 * np.sin(5 * a)
def vd(x, y):                              # meters tot de oever: negatief is water
    u, v = (np.asarray(x, float) - PX) / RX, (np.asarray(y, float) - PY) / RY
    return (np.hypot(u, v) - straal(np.arctan2(v, u))) * (RX + RY) / 2
def pad_x(y): return -2.15 + .75 * np.sin(np.asarray(y, float) * .33 + .4)     # looplijn van de stapstenen
def muur_y(x): return 7.3 + .5 * np.sin(np.asarray(x, float) * .28)
def H(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); d = vd(x, y)
    golf = .05 * np.sin(x * .55 + y * .4) + .035 * np.sin(y * .9 - x * .35)
    return golf * ss(.2, 2.5, d) - (ss(.05, -.45, d) * .34 + ss(-.7, -1.7, d) * .75) + .62 * ss(-.05, .12, y - muur_y(x)) + .05 * ss(.7, .1, np.abs(d - .25))
def Hs(x, y): return float(H(x, y))

# ------------------------------------------------------------------ materialen uit foto's
def beeld(pad, kleur): i = bpy.data.images.load(pad, check_existing=True); i.colorspace_settings.name = 'sRGB' if kleur else 'Non-Color'; return i
def fotomat(naam, bron, maat, kubus=False, tint=None, ruwmin=.0, bobbel=.6, variatie=.25):
    m = bpy.data.materials.new(naam); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = next(q for q in n if q.type == 'BSDF_PRINCIPLED')
    c = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / maat,) * 3; l.new(c.outputs['Object'], mp.inputs[0])
    def foto(k, kl):
        t = n.new('ShaderNodeTexImage'); t.image = beeld(os.path.join(A, 'materialen', bron, k + '.jpg'), kl)
        if kubus: t.projection = 'BOX'; t.projection_blend = .2
        l.new(mp.outputs[0], t.inputs[0]); return t.outputs[0]
    kleur = foto('Diffuse', True)
    # grote, zachte vlekken breken de herhaling van de foto
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .9; nz.inputs['Detail'].default_value = 5; l.new(c.outputs['Object'], nz.inputs['Vector'])
    hsv = n.new('ShaderNodeHueSaturation'); mr = n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 1 - variatie * 1.6; mr.inputs['To Max'].default_value = 1 + variatie; l.new(nz.outputs[0], mr.inputs[0]); l.new(mr.outputs[0], hsv.inputs['Value']); l.new(kleur, hsv.inputs['Color']); uit = hsv.outputs[0]
    if tint:
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; ing = [q for q in mx.inputs if q.type == 'RGBA']; mx.inputs[0].default_value = 1; l.new(uit, ing[0]); ing[1].default_value = (*tint, 1); uit = next(q for q in mx.outputs if q.type == 'RGBA')
    l.new(uit, p.inputs['Base Color'])
    rw = n.new('ShaderNodeMath'); rw.operation = 'MAXIMUM'; rw.inputs[1].default_value = ruwmin; l.new(foto('Rough', False), rw.inputs[0]); l.new(rw.outputs[0], p.inputs['Roughness'])
    b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bobbel; b.inputs['Distance'].default_value = .03; l.new(foto('Displacement', False), b.inputs['Height']); l.new(b.outputs[0], p.inputs['Normal'])
    return m, p, uit, b
def obj(naam, v, f, m, glad=True):
    me = bpy.data.meshes.new(naam); me.from_pydata([tuple(q) for q in v], [], [tuple(map(int, q)) for q in f]); me.update(); me.materials.append(m); me.polygons.foreach_set('use_smooth', [glad] * len(me.polygons)); o = bpy.data.objects.new(naam, me); S.collection.objects.link(o); return o

# ------------------------------------------------------------------ grond: aarde, bij het water overlopend in riviergrind
def as_(a, b, n, dicht):                   # rooster dat rond de vijver fijner is
    t = np.linspace(0, 1, n); return a + (b - a) * t if not dicht else np.concatenate([np.linspace(a, -5, 36, endpoint=False), np.linspace(-5, 9, 300, endpoint=False), np.linspace(9, b, 36)])
gx, gy = as_(-26, 26, 0, True), as_(-14, 34, 0, True); X, Y = np.meshgrid(gx, gy, indexing='ij'); Z = H(X, Y)
Z += np.array([[ruis(x, y, 3.1) * .018 + ruis(x, y, 9.) * .007 for y in gy] for x in gx])
nx, ny = len(gx), len(gy); i, j = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing='ij'); b0 = (i * ny + j).ravel()
aarde, pa, ka, ba = fotomat('aarde', 'brown_mud_leaves_01', 2.2, tint=(.72, .66, .6), ruwmin=.8, bobbel=.8)
grind, pg, kg, bg = fotomat('grind', 'river_small_rocks', 1.5, ruwmin=.35, bobbel=1.)
grond = obj('grond', np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([b0, b0 + ny, b0 + ny + 1, b0 + 1], 1), aarde)
nt, lk = aarde.node_tree.nodes, aarde.node_tree.links                 # grind bovenop de aarde, met een grillige rand
wk = grond.data.attributes.new('oever', 'FLOAT', 'POINT'); wk.data.foreach_set('value', ss(.75, .15, vd(X, Y) + np.array([[ruis(x, y, 1.6, 4.) * .45 for y in gy] for x in gx])).ravel().astype(np.float32))
at = nt.new('ShaderNodeAttribute'); at.attribute_name = 'oever'
c = nt.new('ShaderNodeTexCoord'); mp = nt.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 1.5,) * 3; lk.new(c.outputs['Object'], mp.inputs[0])
def gf(k, kl): t = nt.new('ShaderNodeTexImage'); t.image = beeld(os.path.join(A, 'materialen', 'river_small_rocks', k + '.jpg'), kl); lk.new(mp.outputs[0], t.inputs[0]); return t.outputs[0]
mx = nt.new('ShaderNodeMix'); mx.data_type = 'RGBA'; ing = [q for q in mx.inputs if q.type == 'RGBA']; lk.new(at.outputs['Fac'], mx.inputs[0]); lk.new(ka, ing[0]); lk.new(gf('Diffuse', True), ing[1]); lk.new(next(q for q in mx.outputs if q.type == 'RGBA'), pa.inputs['Base Color'])
hm = nt.new('ShaderNodeMix'); oud = ba.inputs['Height'].links[0].from_socket; lk.new(at.outputs['Fac'], hm.inputs[0]); lk.new(oud, hm.inputs[2]); lk.new(gf('Displacement', False), hm.inputs[3]); lk.new(hm.outputs[0], ba.inputs['Height'])
tik('grond')

# ------------------------------------------------------------------ water: helder aan de rand, donker in het hart
w = bpy.data.materials.new('water'); w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; p = next(q for q in n if q.type == 'BSDF_PRINCIPLED'); uit = next(q for q in n if q.type == 'OUTPUT_MATERIAL')
p.inputs['Base Color'].default_value = (1, 1, 1, 1); p.inputs['Roughness'].default_value = .0; p.inputs['IOR'].default_value = 1.333; p.inputs['Transmission Weight'].default_value = 1
nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.6; nz.inputs['Detail'].default_value = 3; tc = n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Object'], nz.inputs['Vector']); bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .10; bp.inputs['Distance'].default_value = .03; l.new(nz.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], p.inputs['Normal'])
tr = n.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.80, .88, .80, 1); lp = n.new('ShaderNodeLightPath'); ms = n.new('ShaderNodeMixShader'); l.new(lp.outputs['Is Shadow Ray'], ms.inputs[0]); l.new(p.outputs[0], ms.inputs[1]); l.new(tr.outputs[0], ms.inputs[2]); l.new(ms.outputs[0], uit.inputs['Surface'])
ab = n.new('ShaderNodeVolumeAbsorption'); ab.inputs['Color'].default_value = (.42, .52, .30, 1); ab.inputs['Density'].default_value = 1.5; l.new(ab.outputs[0], uit.inputs['Volume'])
hk = np.linspace(0, 2 * np.pi, 160, endpoint=False); r = straal(hk) * 1.12; ring = np.c_[PX + np.cos(hk) * RX * r, PY + np.sin(hk) * RY * r]
v = [(x, y, PEIL) for x, y in ring] + [(x, y, -1.6) for x, y in ring]; obj('water', v, [list(range(160)), list(range(319, 159, -1))] + [[k, k + 160, (k + 1) % 160 + 160, (k + 1) % 160] for k in range(160)], w, False)

# ------------------------------------------------------------------ stapstenen, vlonder en muur
class Bouw:
    def __init__(s): s.v, s.f, s.n = [], [], 0
    def blok(s, c, m, rot=0., bev=.012, ruw=0., kantel=0.):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for q in bm.verts: q.co = (q.co.x * m[0], q.co.y * m[1], q.co.z * m[2])
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bev, min(m) * .3), segments=2, affect='EDGES')
        if ruw: bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=2, use_grid_fill=True)
        bm.verts.index_update(); cr, sr = math.cos(rot), math.sin(rot); z0 = rng.uniform(0, 99)
        for q in bm.verts:
            x, y, z = q.co
            if ruw: k = noise.noise_vector(Vector((x * 6 + z0, y * 6, z * 6))); x += k.x * ruw; y += k.y * ruw; z += k.z * ruw
            z += x * kantel; s.v.append((x * cr - y * sr + c[0], x * sr + y * cr + c[1], z + c[2]))
        s.f += [[q.index + s.n for q in g.verts] for g in bm.faces]; s.n += len(bm.verts); bm.free()
steen, *_ = fotomat('steen', 'large_sandstone_blocks_01', 2.4, True, (.86, .84, .8), .7, .5)
mergel, *_ = fotomat('mergel', 'white_sandstone_blocks_02', 2.0, True, (1., .93, .74), .8, .45)
hout, *_ = fotomat('hout', 'weathered_planks', 1.6, True, (.92, .84, .74), .5, .5)
STAP = []; v, f = [], []
for k, y in enumerate(np.arange(-7.4, 6.6, .74)):                     # platte flagstones op loopafstand, half in het gras
    x = float(pad_x(y)) + rng.uniform(-.07, .07); STAP.append((x, y)); m_ = 34; w_ = np.linspace(0, 2 * np.pi, m_, endpoint=False); fase = rng.uniform(0, 9)
    rr = np.array([1 + .13 * ruis(math.cos(a) * 1.2 + fase, math.sin(a) * 1.2, 1.) + .035 * ruis(math.cos(a) * 5 + fase, math.sin(a) * 5, 1.) for a in w_]); q = rng.uniform(-.25, .25); b1 = len(v); z = Hs(x, y)
    for sch, h in ((1.02, -.06), (1.02, .018), (.985, .036), (.8, .040), (.45, .041), (0., .040)):
        for a, e in zip(w_, rr): u, t = math.cos(a) * e * .40 * sch, math.sin(a) * e * .29 * sch; X_, Y_ = x + u * math.cos(q) - t * math.sin(q), y + u * math.sin(q) + t * math.cos(q); v.append((X_, Y_, z + h + ruis(X_, Y_, 7.) * .006))
    f += [[b1 + r_ * m_ + e, b1 + r_ * m_ + (e + 1) % m_, b1 + (r_ + 1) * m_ + (e + 1) % m_, b1 + (r_ + 1) * m_ + e] for r_ in range(5) for e in range(m_)]
obj('stapstenen', v, f, steen)
VL = (3.0, 6.2, 4.05, 6.15)                                          # vlonder rechtsachter, half over het water
b = Bouw(); x = VL[0]
while x < VL[1]: b.blok((x + .07, (VL[2] + VL[3]) / 2 + rng.uniform(-.015, .015), .16 + rng.uniform(-.0015, .0015)), (.136, VL[3] - VL[2], .032), rng.uniform(-.002, .002), .004); x += .143
for y in (VL[2] + .12, (VL[2] + VL[3]) / 2, VL[3] - .12): b.blok(((VL[0] + VL[1]) / 2, y, .095), (VL[1] - VL[0] - .06, .07, .10), 0, .004)
for x in (VL[0] + .15, (VL[0] + VL[1]) / 2, VL[1] - .15): b.blok((x, VL[2] + .12, -.4), (.1, .1, .95), 0, .005)
obj('vlonder', b.v, b.f, hout, False)
b = Bouw()
for laag in range(4):
    x = -13 + laag % 2 * .25
    while x < 13:
        L = rng.uniform(.38, .72); c = x + L / 2; b.blok((c, float(muur_y(c)) - .02 + rng.uniform(-.015, .015), Hs(c, float(muur_y(c)) - .5) + .08 + laag * .178), (L - .007, .28, .172), math.atan(.14 * math.cos(c * .28)), .010, .0028); x += L
obj('muur', b.v, b.f, mergel, False); tik('bouwwerk')

# ------------------------------------------------------------------ bibliotheek van scans: alleen de varianten die nodig zijn
def haal(model, patroon):
    pad = os.path.join(A, 'modellen', model, model + '.blend')
    with bpy.data.libraries.load(pad, link=False) as (van, naar): naar.objects = [o for o in van.objects if re.search(patroon, o)]
    uit = [o for o in naar.objects if o and o.type == 'MESH']; assert uit, model + ' ' + patroon
    for o in uit:
        o.modifiers.clear(); o.parent = None
        for q in o.data.materials:
            if q and q.use_nodes:                                    # blad laat tegenlicht door: dat maakt groen levend
                for e in q.node_tree.nodes:
                    if e.type == 'BSDF_PRINCIPLED' and not re.search('rock|stone|boulder|bark|branch|trunk|pot|spade|metal|root', q.name): e.inputs['Subsurface Weight'].default_value = 0
    return uit
def zijkant(o): return max(o.dimensions.x, o.dimensions.y)
LIB = dict(gras=haal('grass_medium_01', r'(short|tall|medium|tiny).*LOD1$|_[a-z]_LOD1$'), pol=haal('grass_medium_02', r'grass_medium_02_[a-e]$'), varen=haal('fern_02', r'fern_02_[a-d]$'), mos=haal('moss_01', r'LOD1$'),
    netel=haal('nettle_plant', r'LOD1$'), paardenbloem=haal('dandelion_01', r'[a-e]_LOD1$'), speenkruid=haal('celandine_01', r'[a-e]_LOD1$'), onkruid=haal('weed_plant_02', r'LOD1$'), heester=haal('shrub_04', r'LOD1$'), struik=haal('shrub_02', r'LOD0$'), kruid=haal('shrub_01', r'LOD2$'), klaver=haal('shrub_sorrel_01', r'.'),
    kei=haal('rock_moss_set_01', r'rock0[1-6]$') + haal('rock_moss_set_02', r'rock'), zwerf=haal('stone_01', r'LOD3$') + haal('rock_07', r'LOD3$'), tak=haal('dry_branches_medium_01', r'_[abc]$'), schors=haal('bark_debris_01', r'LOD3$'),
    boom=haal('tree_small_02', r'^tree_small_02_LOD1$'), boom2=haal('island_tree_01', r'^island_tree_01_LOD1$'), boom3=haal('island_tree_02', r'^island_tree_02_LOD1$'), pot=haal('planter_pot_clay', r'.'), gieter=haal('watering_can_metal_01', r'.'))
print('BIEB', {k: [(o.name, tuple(round(q, 2) for q in o.dimensions)) for o in v][:3] + [len(v)] for k, v in LIB.items()})
# borderplanten met eigen bloemkleur; blad laat licht door
def bloemmat(naam, blad, blad2, bloem, bloem2):
    m = bpy.data.materials.new(naam); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = next(q for q in n if q.type == 'BSDF_PRINCIPLED'); uit = next(q for q in n if q.type == 'OUTPUT_MATERIAL')
    a = n.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; s = n.new('ShaderNodeSeparateColor'); l.new(a.outputs['Color'], s.inputs[0])
    def meng(f, x, y, t='MIX'):
        q = n.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = t; g = [e for e in q.inputs if e.type == 'RGBA']
        l.new(f, q.inputs[0]) if not isinstance(f, float) else setattr(q.inputs[0], 'default_value', f)
        for e, c in zip(g, (x, y)): l.new(c, e) if not isinstance(c, tuple) else setattr(e, 'default_value', (*c, 1))
        return next(e for e in q.outputs if e.type == 'RGBA')
    oi = n.new('ShaderNodeObjectInfo'); groen = meng(s.outputs[1], blad, blad2); bl = meng(s.outputs[1], bloem, bloem2); st = n.new('ShaderNodeMapRange'); st.inputs['From Min'].default_value = .6; st.inputs['From Max'].default_value = .75; l.new(s.outputs[2], st.inputs[0])
    kl = meng(st.outputs[0], groen, bl); hs = n.new('ShaderNodeHueSaturation'); l.new(kl, hs.inputs['Color']); mr = n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .75; mr.inputs['To Max'].default_value = 1.2; l.new(oi.outputs['Random'], mr.inputs[0]); l.new(mr.outputs[0], hs.inputs['Value'])
    l.new(hs.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .5; p.inputs['Specular IOR Level'].default_value = .35
    t = n.new('ShaderNodeBsdfTranslucent'); l.new(hs.outputs[0], t.inputs[0]); x = n.new('ShaderNodeMixShader'); x.inputs[0].default_value = .38; l.new(p.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], uit.inputs['Surface']); return m
G1, G2 = (.055, .115, .022), (.12, .20, .045)
KL = dict(salvia=(G1, (.08, .15, .05), (.085, .05, .20), (.17, .10, .33)), echinacea=(G1, G2, (.50, .10, .25), (.62, .20, .36)), achillea=((.09, .14, .05), (.15, .21, .08), (.62, .40, .05), (.75, .55, .12)), verbena=(G1, G2, (.24, .12, .34), (.38, .22, .48)),
    molinia=((.13, .19, .04), (.26, .28, .07), (.36, .24, .10), (.50, .36, .16)), alchemilla=((.09, .17, .04), (.15, .25, .06), (.42, .46, .06), (.55, .55, .12)), carex=((.07, .13, .03), (.14, .20, .05), G1, G2), iris=((.06, .14, .04), (.11, .21, .06), (.12, .16, .05), (.16, .15, .05)), lisdodde=((.08, .15, .05), (.13, .21, .07), G1, G2), kattenstaart=(G1, G2, (.42, .07, .33), (.55, .14, .45)), lelie=((.04, .10, .03), (.08, .16, .05), (.80, .75, .70), (.85, .70, .72)))
for naam, k in KL.items():
    m = bloemmat(naam, *k); LIB[naam] = []
    for i in range(3): q = planten.Plant(); getattr(planten, naam)(q); o = q.klaar(f'{naam}.{i}'); o.data.materials.clear(); o.data.materials.append(m); LIB[naam].append(o)
def bijkleuren(soort, tint, verz, licht):                            # scans op elkaar afstemmen: direct achter elke kleurfoto
    for m in {q for o in LIB[soort] for q in o.data.materials if q}:
        n, l = m.node_tree.nodes, m.node_tree.links
        for t in [q for q in n if q.type == 'TEX_IMAGE' and q.image and 'diff' in q.image.name]:
            doel = [k.to_socket for k in t.outputs[0].links]; h = n.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value = tint; h.inputs['Saturation'].default_value = verz; h.inputs['Value'].default_value = licht
            l.new(t.outputs[0], h.inputs['Color']); [l.new(h.outputs[0], d_) for d_ in doel]
bijkleuren('gras', .515, 1.12, 1.9); bijkleuren('varen', .51, 1., 1.15); bijkleuren('zwerf', .5, .45, 1.15); bijkleuren('boom', .505, 1.05, 1.35)
for k in ('boom2', 'boom3'): bijkleuren(k, .51, .95, 1.2)
def zode(i, n, maat, laag, hoog_):                                   # één graszode van losse pollen: licht voor het geheugen, dicht voor het oog
    kort = [o for o in LIB['gras'] if .035 < o.dimensions.z < .16] or LIB['gras']; V, F, U, k0 = [], [], [], 0; mats = kort[0].data.materials[0]
    for _ in range(n):
        o = kort[int(rng.integers(len(kort)))]; me = o.data; c_ = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', c_); c_ = c_.reshape(-1, 3) * np.array(o.scale); h_ = max(np.ptp(c_[:, 2]), .01); s_ = rng.uniform(laag, hoog_) / h_
        c_[:, :2] -= c_[:, :2].mean(0); a_ = rng.uniform(0, 6.283); R = np.array([[math.cos(a_), -math.sin(a_), 0], [math.sin(a_), math.cos(a_), 0], [0, 0, 1]]); w_ = c_ * [min(s_, 1.3), min(s_, 1.3), s_] @ R.T; w_[:, 2] -= w_[:, 2].min(); w_[:, 0] += rng.uniform(-maat, maat) / 2; w_[:, 1] += rng.uniform(-maat, maat) / 2
        uv = me.uv_layers.active.data; V.append(w_)
        for g in me.polygons: F.append([q + k0 for q in g.vertices]); U += [uv[q].uv[:] for q in g.loop_indices]
        k0 += len(w_)
    me = bpy.data.meshes.new(f'zode.{i}'); me.from_pydata(np.concatenate(V).tolist(), [], F); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(U, np.float32).ravel()); me.materials.append(mats); me.update(); return bpy.data.objects.new(f'zode.{i}', me)
def haagblok():                                                       # beukenhaag: 1 meter breed, 2 meter hoog, losse blaadjes
    q = planten.Plant(); n_ = 5200; vl = rng.random(n_); a_ = np.c_[rng.uniform(-.56, .56, n_), rng.uniform(0, 2.05, n_), np.where(rng.random(n_) < .5, -.32, .32) + rng.normal(size=n_) * .055]; nm = np.c_[np.zeros(n_), np.full(n_, .25), np.sign(a_[:, 2])]
    top = vl < .2; a_[top, 1] = 2.03 + rng.normal(size=top.sum()) * .05; a_[top, 2] = rng.uniform(-.34, .34, top.sum()); nm[top] = [0, 1, 0]; a_ += rng.normal(size=a_.shape) * .025
    q.blad(a_, .036, nm, 0., .62, .75, schaduw=np.ones(n_)); return q.klaar('haag')
hm_ = bloemmat('haag', (.045, .105, .018), (.105, .185, .035), G1, G2); LIB['haag'] = []
for _ in range(3): o = haagblok(); o.data.materials.clear(); o.data.materials.append(hm_); LIB['haag'].append(o)
LIB['zode'] = [zode(i, 46, .30, .035, .075) for i in range(5)]; LIB['ruig'] = [zode(i + 9, 34, .34, .07, .16) for i in range(3)]
tik('bibliotheek zode %d vlakken' % len(LIB['zode'][0].data.polygons))

# ------------------------------------------------------------------ strooien in lagen, dezelfde volgorde als in de natuur
TEL = {}; COL = bpy.data.collections.new('strooi'); S.collection.children.link(COL)
def zet(soort, x, y, s, z=None, rot=None, helling=.10, kies=None):
    bron = LIB[soort]; o0 = bron[int(rng.integers(len(bron))) if kies is None else kies % len(bron)]; o = bpy.data.objects.new(soort, o0.data)
    o.location = (x, y, Hs(x, y) if z is None else z); o.rotation_euler = (rng.normal() * helling, rng.normal() * helling, rng.uniform(0, 6.283) if rot is None else rot); b = o0.scale
    o.scale = (b.x * s, b.y * s, b.z * s); COL.objects.link(o); TEL[soort] = TEL.get(soort, 0) + 1; return o
bezet = []
def past(x, y, r): return all((x - a) ** 2 + (y - b_) ** 2 > (r + q) ** 2 * .3 for a, b_, q in bezet)
def opstap(x, y, r=0.): return any(((x - a) / (.40 + r)) ** 2 + ((y - b_) / (.29 + r)) ** 2 < 1 for a, b_ in STAP if abs(y - b_) < 1)
def opvl(x, y, r=.0): return VL[0] - r < x < VL[1] + r and VL[2] - r < y < VL[3] + r
def border(x, y):                                                    # waar de aarde open is voor planten
    d = float(vd(x, y)); m_ = float(muur_y(x)); k = ruis(x, y, .5) * .5
    return (x < float(pad_x(y)) - 1.35 + k and x > -9 and y > -5.5 and y < m_ - .1) or (y > m_ + .25 and y < m_ + 3.4) or (m_ - 1.3 + k < y < m_ - .2 and x > -.9) or (x > 5.9 + k and d > .5 and y > -4.5 and y < m_)
# keien langs de oever, in groepen; de grootste half ingegraven
for a in np.arange(0, 6.28, .13):
    q = math.sin(a * 3 + 1) + .5 * math.sin(a * 7); s = (.34 if q > .5 else .2 if q > -.4 else .12) * rng.uniform(.75, 1.25); rr = float(straal(a)) * rng.uniform(1.0, 1.07); x, y = PX + math.cos(a) * RX * rr, PY + math.sin(a) * RY * rr
    if opvl(x, y, .1) or opstap(x, y, .25): continue
    zet('kei', x, y, s, Hs(x, y) - .16 * s, helling=.08); bezet.append((x, y, s * .8))
for x, y, s in [(-4.6, -1.6, .5), (6.3, .2, .55), (-3.7, 4.9, .42), (4.4, -1.15, .38), (-.7, 6.6, .3)]: zet('kei', x, y, s, Hs(x, y) - .25 * s); bezet.append((x, y, s * 1.4))
for _ in range(900):
    a = rng.uniform(0, 6.283); rr = float(straal(a)) * rng.uniform(.93, 1.12); x, y = PX + math.cos(a) * RX * rr, PY + math.sin(a) * RY * rr
    if not opstap(x, y): zet('zwerf', x, y, rng.uniform(.2, .8), Hs(x, y) - .008, helling=.4)
for x, y, s, k in [(-6.9, 4.2, 1.15, 'boom'), (6.9, 9.4, 1.25, 'boom'), (-3.6, 10.4, 1.3, 'boom'), (2.2, 11.6, 1.15, 'boom'), (10.6, 5.0, 1.3, 'boom'), (-9.8, 10.5, 1.5, 'boom'), (12., 11.5, 1.6, 'boom'), (-13., 16., 1.9, 'boom2'), (-6., 16.5, 1.9, 'boom'), (5., 17., 2., 'boom'), (-.5, 18.5, 2., 'boom2'), (10.5, 18.5, 2.1, 'boom3'), (15., 5., 1.7, 'boom'), (17., 13., 2., 'boom2')]: zet(k, x, y, s, helling=.02); bezet.append((x, y, .5))
HG = [(-10.5, -9), (-10.8, 0), (-10.2, 8), (-7.5, 12.2), (0, 13.6), (7, 12.8), (11.2, 9), (11.8, 0), (11.4, -9)]    # haag rondom, met zachte bochten
hx, hy = (np.interp(np.linspace(0, 8, 400), range(9), [q[k] for q in HG]) for k in (0, 1)); kn = np.ones(41) / 41; hx, hy = (np.convolve(np.pad(q, 20, 'edge'), kn, 'valid') for q in (hx, hy)); lengte = np.r_[0, np.cumsum(np.hypot(np.diff(hx), np.diff(hy)))]
for t in np.arange(0, lengte[-1] - .5, .5):
    x, y = np.interp(t, lengte, hx), np.interp(t, lengte, hy); x2, y2 = np.interp(t + .4, lengte, hx), np.interp(t + .4, lengte, hy); zet('haag', x, y, rng.uniform(.98, 1.04), Hs(x, y) - .05, math.atan2(y2 - y, x2 - x), .01)
def golf(x, y, f=.55): return ruis(x, y, f, 9.) * .5 + .5
hoog = ['molinia', 'verbena', 'echinacea', 'achillea', 'molinia']; mid = ['salvia', 'echinacea', 'achillea', 'salvia', 'heester', 'kruid']; laag_ = ['alchemilla', 'salvia', 'carex', 'alchemilla', 'varen']
def vak(n, x0, x1, y0, y1, mag, kern):
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if not mag(x, y) or opstap(x, y, .28): continue
        naam, r, s = kern(x, y)
        if past(x, y, r): bezet.append((x, y, r)); zet(naam, x, y, s * rng.uniform(.85, 1.18))
def kern(x, y):
    m_ = float(muur_y(x)); rand = min(abs(x - (float(pad_x(y)) - 1.35)) if x < pad_x(y) else 9, abs(y - m_ - .25) if y > m_ else 9, abs(m_ - 1.3 - y) if y < m_ and x > -.9 else 9, abs(x - 5.9) if x > 5 else 9); g = golf(x, y); schaduw = min(math.hypot(x - a, y - b_) for a, b_ in ((-6.9, 4.2), (6.9, 9.4), (-3.6, 10.4), (2.2, 11.6))) < 1.7
    if schaduw: return [('varen', .3, 1.05), ('alchemilla', .24, 1.), ('varen', .3, .9), ('netel', .14, 1.6)][int(g * 7.9) % 4]
    rij = laag_ if rand < .45 else mid if rand < 1.15 else hoog; naam = rij[int(g * len(rij) * 2.2) % len(rij)]; return naam, {'heester': .2, 'kruid': .17, 'varen': .3, 'molinia': .27, 'carex': .19}.get(naam, .2), {'heester': 2.1, 'kruid': 1.5, 'varen': .8}.get(naam, 1.)
vak(16000, -9, 10, -5.5, 11, border, kern)
for _ in range(700):                                                 # oeverplanten in groepen, met open stukken om het water te zien
    a = rng.uniform(0, 6.283); g = math.sin(a * 2.0 + 2.6) + .6 * math.sin(a * 5 + 1); rr = float(straal(a)) * rng.uniform(.93, 1.16); x, y = PX + math.cos(a) * RX * rr, PY + math.sin(a) * RY * rr; ach = math.sin(a) > -.15
    if g < .1 or opvl(x, y, .15) or opstap(x, y, .3): continue
    naam = ('iris' if golf(x, y, .9) > .52 else 'lisdodde' if golf(x, y, .9) < .4 else 'kattenstaart') if ach else ('carex' if golf(x, y, 1.) > .42 else 'iris')
    if past(x, y, .2): bezet.append((x, y, .2)); zet(naam, x, y, rng.uniform(.8, 1.1) * (1 if ach else .75), max(Hs(x, y), -.38))
for _ in range(1300):
    a = rng.uniform(0, 6.283); rr = float(straal(a)) * rng.uniform(1.03, 1.30); x, y = PX + math.cos(a) * RX * rr, PY + math.sin(a) * RY * rr
    if ruis(x, y, 1.1, 3.) < -.12 or opstap(x, y, .08) or opvl(x, y, -.1) or not past(x, y, .02): continue
    zet(['klaver', 'mos', 'ruig', 'onkruid', 'klaver', 'carex'][int(rng.integers(6))], x, y, rng.uniform(.5, .9)); bezet.append((x, y, .07))
for x, y, s in [(.2, 1.6, 1.), (.75, 1.25, .8), (2.7, 2.9, 1.1), (3.3, 2.5, .9), (1.6, 3.2, .85), (-.4, 2.5, .8), (2.4, 1.0, .7)]: zet('lelie', x, y, s * 1.25, PEIL + .004, helling=0)
tik('borders')
gn = 0                                                               # gazon: dicht, korter langs het pad, met klaver en madelief-achtig onkruid
def gazon(x, y): return not border(x, y) and float(vd(x, y)) > .42 + ruis(x, y, 1.8) * .25 and y < float(muur_y(x)) - .25 and not opvl(x, y, -.1)
cel = .17
for x in np.arange(-9, 9.5, cel):
    for y in np.arange(-9.5, 8, cel):
        a, b_ = x + rng.uniform(-.06, .06), y + rng.uniform(-.06, .06); afst = math.hypot(a, b_ + 6)
        if not gazon(a, b_) or opstap(a, b_, .06): continue
        rnd = float(vd(a, b_)) < .8 or border(a - .35, b_) or border(a + .35, b_); zet('ruig' if rnd and rng.random() < .6 else 'zode', a, b_, rng.uniform(.9, 1.1), Hs(a, b_) - .004, helling=.05); gn += 1
for _ in range(1500):
    x, y = rng.uniform(-6, 7), rng.uniform(-8, 7); g = golf(x, y, .8)
    if gazon(x, y) and not opstap(x, y) and g > .52: zet(['klaver', 'onkruid', 'klaver'][int(golf(x, y, 1.7) * 9) % 3], x, y, rng.uniform(.55, .95))
for _ in range(2600):                                                # mos op de voegen, bladafval en takjes op de aarde
    x, y = rng.uniform(-9, 9), rng.uniform(-8, 10); d = float(vd(x, y))
    if opstap(x, y, .1) and not opstap(x, y, -.03): zet('mos', x, y, rng.uniform(.6, 1.2), Hs(x, y))
    elif border(x, y) and rng.random() < .10: zet('tak' if rng.random() < .25 else 'schors', x, y, rng.uniform(.25, .6), Hs(x, y) + .01, helling=.2)
for x, y, s in [(5.75, 5.85, 1.3), (5.35, 5.95, .9)]: zet('pot', x, y, s, .176, helling=0); zet('varen' if s > 1 else 'carex', x, y, .5, .176 + .16 * s, helling=.02)
zet('gieter', 3.35, 5.8, 1., .176, 2.2, 0); tik('strooien ' + str(TEL))

# ------------------------------------------------------------------ licht, camera en rendering
wl = bpy.data.worlds.new('lucht'); S.world = wl; wl.use_nodes = True; n, l = wl.node_tree.nodes, wl.node_tree.links; bgk = next(q for q in n if q.type == 'BACKGROUND')
L = dict(goud=('evening_meadow', .42, 26.0, (1., .79, .54), 33, -66), dag=('suburban_garden', 1.0, 3.5, (1., .93, .84), 42, -50))[LICHT]
e = n.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.join(A, 'licht', L[0] + '.exr')); l.new(e.outputs[0], bgk.inputs[0]); lpw = n.new('ShaderNodeLightPath'); mw = n.new('ShaderNodeMapRange'); mw.inputs['To Min'].default_value = L[1]; mw.inputs['To Max'].default_value = 1.25 if LICHT == 'goud' else L[1]; l.new(lpw.outputs['Is Camera Ray'], mw.inputs[0]); l.new(mw.outputs[0], bgk.inputs[1])   # de lucht die je ziet staat los van het licht dat ze geeft
z = bpy.data.objects.new('zon', bpy.data.lights.new('zon', 'SUN')); z.data.energy = L[2]; z.data.color = L[3]; z.data.angle = math.radians(.8); S.collection.objects.link(z)
hg, az = math.radians(L[4]), math.radians(L[5]); richt = Vector((math.sin(az) * math.cos(hg), math.cos(az) * math.cos(hg), math.sin(hg))); z.rotation_euler = richt.to_track_quat('Z', 'Y').to_euler()
CAMS = dict(entree=((-1.75, -7.6, 1.45), (.1, 2.2, .35), 28), oever=((-1.5, -1.3, .75), (2.2, 3.0, .0), 32), boven=((-1.5, -9., 9.), (.5, 2.5, 0), 26), border=((-1.9, 1.5, 1.2), (-5.6, 3.6, .55), 35))
c = bpy.data.objects.new('camera', bpy.data.cameras.new('camera')); S.collection.objects.link(c); S.camera = c; c.data.clip_start = .02
S.render.engine = 'CYCLES'; cy = S.cycles; cy.samples = SMP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.use_denoising = True; cy.max_bounces = 7; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 16; cy.sample_clamp_indirect = 6; cy.caustics_reflective = False; cy.caustics_refractive = False
S.render.use_simplify = True; cy.texture_limit_render = '2048' if BREED > 1300 else '1024'; S.render.use_persistent_data = True
S.render.resolution_x = BREED; S.render.resolution_y = BREED * 9 // 16; S.view_settings.view_transform = 'AgX'
try: S.view_settings.look = 'AgX - Medium High Contrast'
except TypeError as f_: print(f_)
S.view_settings.exposure = .25; S.render.image_settings.file_format = 'PNG'; os.makedirs(os.path.join(HIER, 'renders'), exist_ok=True)
if 'bewaar' in arg: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HIER, 'wereld.blend'), compress=True)
if 'zonproef' in arg: l.remove(bgk.inputs[1].links[0]); bgk.inputs[1].default_value = 0; print('ZON', tuple(richt), tuple(z.matrix_world.to_3x3().col[2]), z.data.energy)
for naam in CAM.split(','):
    p0, p1, lens = CAMS[naam]; c.location = p0; c.rotation_euler = (Vector(p1) - Vector(p0)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens
    c.data.dof.use_dof = naam != 'boven'; c.data.dof.focus_distance = (Vector(p1) - Vector(p0)).length * .75; c.data.dof.aperture_fstop = 5.6
    S.render.filepath = os.path.join(HIER, 'renders', f'{naam}-{LICHT}.png'); bpy.ops.render.render(write_still=True); tik('BEELD ' + naam)
tik('KLAAR')
