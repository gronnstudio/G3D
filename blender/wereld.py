# GRØNN Studio, G3D: de tuin als echte wereld, op ooghoogte.
# Draaien: blender -b --factory-startup -t 4 -P blender/wereld.py -- [camera] [breedte] [samples] [licht]
# Assenstelsel van Blender: x rechts, y van de kijker af, z omhoog. Alle maten in meters.
import bpy, bmesh, os, sys, math, re, time
import numpy as np
from mathutils import Vector, noise
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER); A = os.path.join(HIER, 'assets')
arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
CAM = arg[0] if arg else 'entree'; BREED = int(arg[1]) if len(arg) > 1 else 960; SMP = int(arg[2]) if len(arg) > 2 else 48; LICHT = arg[3] if len(arg) > 3 else 'goud'
OPT = dict(a.split('=') for a in arg if '=' in a); GROEI = float(OPT.get('groei', 1)); SEIZOEN = OPT.get('seizoen', 'zomer')    # varianten vanaf hetzelfde standpunt
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; rng = np.random.default_rng(7); T0 = time.time()
import planten, bloemen, soorten, oever, tafel, waterval
def tik(t): print('[%5.1fs] %s' % (time.time() - T0, t), flush=True)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ruis(x, y, f=1., z=0.): return noise.noise(Vector((x * f, y * f, z)))

# ------------------------------------------------------------------ vorm van de tuin
PX, PY, RX, RY, PEIL = 4.2, 5.2, 5.6, 4.2, -.10
def straal(a): return 1 + .10 * np.sin(2 * a + .6) + .07 * np.sin(3 * a + 2.2) + .035 * np.sin(5 * a) + .29 * np.exp(-((np.asarray(a, float) - 1.96) / .24) ** 2)     # inham aan de voet van de waterval
def vd(x, y):                              # meters tot de oever: negatief is water
    u, v = (np.asarray(x, float) - PX) / RX, (np.asarray(y, float) - PY) / RY
    return (np.hypot(u, v) - straal(np.arctan2(v, u))) * (RX + RY) / 2
def pad_x(y): return -3.1 + .75 * np.sin(np.asarray(y, float) * .33 + .4)     # looplijn van de stapstenen
def muur_y(x): return 12.2 + .6 * np.sin(np.asarray(x, float) * .24)
def H(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); d = vd(x, y)
    golf = .05 * np.sin(x * .55 + y * .4) + .035 * np.sin(y * .9 - x * .35)
    basis = golf * ss(.2, 2.5, d) - (ss(.05, -.45, d) * .34 + ss(-.7, -1.7, d) * .75) + .78 * ss(-.05, .12, y - muur_y(x)) * ss(2.2, 3.3, np.abs(x - waterval.X)) + .05 * ss(.7, .1, np.abs(d - .25)); heuvel = waterval.heuvel(x, y) + .78 * ss(12.4, 14.5, y) * (1 - ss(2.2, 3.3, np.abs(x - waterval.X))) * ss(14.6, 18.5, y)
    return np.where(heuvel > .02, np.maximum(basis, heuvel), basis)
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
def as_(a, b, c0, c1, n): return np.concatenate([-np.geomspace(-a, -c0, 80, endpoint=False), np.linspace(c0, c1, n, endpoint=False), np.geomspace(c1, b, 80)])      # rooster dat rond de vijver fijner is
gx, gy = as_(-240, 240, -6.5, 13.5, 420), as_(-180, 260, -13.5, 15.5, 620); X, Y = np.meshgrid(gx, gy, indexing='ij'); Z = H(X, Y)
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
bu = grond.data.attributes.new('weide', 'FLOAT', 'POINT'); bu.data.foreach_set('value', np.maximum(np.maximum(ss(-15.2, -16.2, X), ss(16.3, 17.3, X)), np.maximum(np.maximum(ss(-13, -14, Y), ss(20.2, 21.5, Y)), .8 * ss(.6, 1.1, vd(X, Y)) * ss(-3.9, -3.3, X) * ss(10.8, 10.2, X) * ss(10., 9., Y))).ravel().astype(np.float32))
bt = nt.new('ShaderNodeAttribute'); bt.attribute_name = 'weide'; c2 = nt.new('ShaderNodeTexCoord'); m2 = nt.new('ShaderNodeMapping'); m2.inputs['Scale'].default_value = (1 / .85,) * 3; lk.new(c2.outputs['Object'], m2.inputs[0]); gt_ = nt.new('ShaderNodeTexImage'); gt_.image = beeld(os.path.join(A, 'materialen', 'leafy_grass', 'Diffuse.jpg'), True); lk.new(m2.outputs[0], gt_.inputs[0])
mb2 = nt.new('ShaderNodeMix'); mb2.data_type = 'RGBA'; ig2 = [q for q in mb2.inputs if q.type == 'RGBA']; lk.new(bt.outputs['Fac'], mb2.inputs[0]); lk.new(pa.inputs['Base Color'].links[0].from_socket, ig2[0]); gh_ = nt.new('ShaderNodeMix'); gh_.data_type = 'RGBA'; gh_.blend_type = 'MULTIPLY'; gh_.inputs[0].default_value = 1; ig3 = [q for q in gh_.inputs if q.type == 'RGBA']; ig3[1].default_value = (.125, .235, .06, 1); rust = nt.new('ShaderNodeMix'); rust.data_type = 'RGBA'; rust.inputs[0].default_value = .55; ig5 = [q for q in rust.inputs if q.type == 'RGBA']; ig5[1].default_value = (.28, .22, .10, 1); lk.new(gt_.outputs[0], ig5[0]); lk.new(next(q for q in rust.outputs if q.type == 'RGBA'), ig3[0]); lk.new(next(q for q in gh_.outputs if q.type == 'RGBA'), ig2[1]); rt = grond.data.attributes.new('rots', 'FLOAT', 'POINT'); rt.data.foreach_set('value', (.9 * ss(.05, .35, waterval.heuvel(X, Y)) * ss(2.2, 1.0, np.abs(X - waterval.X))).ravel().astype(np.float32)); ra = nt.new('ShaderNodeAttribute'); ra.attribute_name = 'rots'      # natte donkere rots in de bedding van de waterval
mr2 = nt.new('ShaderNodeMix'); mr2.data_type = 'RGBA'; ig4 = [q for q in mr2.inputs if q.type == 'RGBA']; lk.new(ra.outputs['Fac'], mr2.inputs[0]); lk.new(next(q for q in mb2.outputs if q.type == 'RGBA'), ig4[0]); ig4[1].default_value = (.030, .029, .022, 1); lk.new(next(q for q in mr2.outputs if q.type == 'RGBA'), pa.inputs['Base Color'])
tik('grond')

# ------------------------------------------------------------------ water: helder aan de rand, donker in het hart
w = bpy.data.materials.new('water'); w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; p = next(q for q in n if q.type == 'BSDF_PRINCIPLED'); uit = next(q for q in n if q.type == 'OUTPUT_MATERIAL')
p.inputs['Base Color'].default_value = (1, 1, 1, 1); p.inputs['Roughness'].default_value = .0; p.inputs['IOR'].default_value = 1.333; p.inputs['Transmission Weight'].default_value = 1
nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.6; nz.inputs['Detail'].default_value = 3; tc = n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Object'], nz.inputs['Vector']); bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .10; bp.inputs['Distance'].default_value = .03; n2 = n.new('ShaderNodeTexWave'); n2.wave_type = 'RINGS'; n2.rings_direction = 'Z'; n2.inputs['Scale'].default_value = 3.2; n2.inputs['Distortion'].default_value = 5; n2.inputs['Detail'].default_value = 3; mq = n.new('ShaderNodeMapping'); mq.inputs['Location'].default_value = (-waterval.X, -10.0, 0); l.new(tc.outputs['Object'], mq.inputs[0]); l.new(mq.outputs[0], n2.inputs['Vector']); ln = n.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; l.new(mq.outputs[0], ln.inputs[0]); af = n.new('ShaderNodeMapRange'); af.inputs['From Min'].default_value = .2; af.inputs['From Max'].default_value = 3.6; af.inputs['To Min'].default_value = .85; af.inputs['To Max'].default_value = 0; l.new(ln.outputs['Value'], af.inputs[0]); mv = n.new('ShaderNodeMath'); mv.operation = 'MULTIPLY_ADD'; l.new(n2.outputs[1], mv.inputs[0]); l.new(af.outputs[0], mv.inputs[1]); l.new(nz.outputs[0], mv.inputs[2]); l.new(mv.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], p.inputs['Normal'])
tr = n.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.80, .88, .80, 1); lp = n.new('ShaderNodeLightPath'); ms = n.new('ShaderNodeMixShader'); l.new(lp.outputs['Is Shadow Ray'], ms.inputs[0]); l.new(p.outputs[0], ms.inputs[1]); l.new(tr.outputs[0], ms.inputs[2]); l.new(ms.outputs[0], uit.inputs['Surface'])
ab = n.new('ShaderNodeVolumeAbsorption'); ab.inputs['Color'].default_value = (.42, .52, .30, 1); ab.inputs['Density'].default_value = 1.5; l.new(ab.outputs[0], uit.inputs['Volume'])
hk = np.linspace(0, 2 * np.pi, 160, endpoint=False); r = straal(hk) * 1.10; ring = np.c_[PX + np.cos(hk) * RX * r, PY + np.sin(hk) * RY * r]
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
ROUTE = [(float(pad_x(y)), float(y)) for y in np.arange(-12.4, 7.2, .74)] + [(-2.42, 7.55), (-1.80, 7.95), (-1.12, 8.18)] + [(-.42 + .70 * k, 8.28 + .10 * math.sin(k * 1.7)) for k in range(9)]
for k, (x, y) in enumerate(ROUTE):                                     # platte flagstones op loopafstand, half in het gras of net boven het water
    x += rng.uniform(-.05, .05); STAP.append((x, y)); m_ = 34; w_ = np.linspace(0, 2 * np.pi, m_, endpoint=False); fase = rng.uniform(0, 9)
    rr = np.array([1 + .13 * ruis(math.cos(a) * 1.2 + fase, math.sin(a) * 1.2, 1.) + .035 * ruis(math.cos(a) * 5 + fase, math.sin(a) * 5, 1.) for a in w_]); q = rng.uniform(-.25, .25); b1 = len(v); nat = float(vd(x, y)) < .25; z = PEIL + .07 if nat else Hs(x, y)
    for sch, h in ((.9, -1.1) if nat else (1.02, -.06), (1.02, .018), (.985, .036), (.8, .040), (.45, .041), (0., .040)):
        for a, e in zip(w_, rr): u, t = math.cos(a) * e * .40 * sch, math.sin(a) * e * .29 * sch; X_, Y_ = x + u * math.cos(q) - t * math.sin(q), y + u * math.sin(q) + t * math.cos(q); v.append((X_, Y_, z + h + ruis(X_, Y_, 7.) * .006))
    f += [[b1 + r_ * m_ + e, b1 + r_ * m_ + (e + 1) % m_, b1 + (r_ + 1) * m_ + (e + 1) % m_, b1 + (r_ + 1) * m_ + e] for r_ in range(5) for e in range(m_)]
obj('stapstenen', v, f, steen)
VL = (5.45, 9.85, 6.75, 10.55)                                       # vlonder rechtsachter: de voorkant steekt ruim een meter over het water
def plankmat():                                                        # elke plank krijgt één plank uit de foto, over de volle lengte: geen dwarsnaden
    m = bpy.data.materials.new('plank'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = next(q for q in n if q.type == 'BSDF_PRINCIPLED'); uv = n.new('ShaderNodeTexCoord')
    def foto(k, kl): t = n.new('ShaderNodeTexImage'); t.image = beeld(os.path.join(A, 'materialen', 'weathered_planks', k + '.jpg'), kl); l.new(uv.outputs['UV'], t.inputs[0]); return t.outputs[0]
    at = n.new('ShaderNodeAttribute'); at.attribute_name = 'toon'; hs = n.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = .95; l.new(at.outputs['Fac'], hs.inputs['Value']); l.new(foto('Diffuse', True), hs.inputs['Color']); l.new(hs.outputs[0], p.inputs['Base Color'])
    rw = n.new('ShaderNodeMath'); rw.operation = 'MAXIMUM'; rw.inputs[1].default_value = .5; l.new(foto('Rough', False), rw.inputs[0]); l.new(rw.outputs[0], p.inputs['Roughness']); bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .012; l.new(foto('Displacement', False), bp.inputs['Height']); l.new(bp.outputs[0], p.inputs['Normal']); return m
VAK = [(.066, .163), (.175, .274), (.287, .388), (.398, .499), (.510, .611), (.622, .725), (.736, .836), (.848, .946)]                    # de planken in de foto, van links naar rechts
def planken(naam, stukken, mat):                                       # stukken: (midden, maat, langs 'x' of 'y')
    b = Bouw(); uv, toon = [], []; vn = 0
    for c_, mt, as__ in stukken:
        b.blok(c_, mt, rng.uniform(-.0012, .0012), .004); a_, e_ = VAK[int(rng.integers(8))]; lang, dw = (1, 0) if as__ == 'y' else (0, 1); u0, h0 = rng.uniform(0, 1), rng.uniform(1.15, 1.75); q = np.array(b.v[vn:]) - np.array(c_); vn = len(b.v)
        uv.append(np.c_[a_ + (e_ - a_) * np.clip(q[:, dw] / mt[dw] + .5, .02, .98), u0 + (q[:, lang] + q[:, 2]) / 2.3]); toon += [h0] * len(q)
    o = obj(naam, b.v, b.f, mat, False); me = o.data; U = np.concatenate(uv).astype(np.float32); ix = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', ix); me.uv_layers.new(name='UV').data.foreach_set('uv', U[ix].ravel()); me.attributes.new('toon', 'FLOAT', 'POINT').data.foreach_set('value', np.array(toon, np.float32)); return o
hout = plankmat(); st_ = []; x = VL[0]; yl = VL[3] - VL[2]; ym = (VL[2] + VL[3]) / 2
while x < VL[1] - .1: st_.append(((x + .0725, ym + rng.uniform(-.018, .018), .158 + rng.uniform(-.0015, .0015)), (.145, yl, .036), 'y')); x += .1515
bx = x - .0065
for y in np.arange(VL[2] + .10, VL[3], .62): st_.append((((VL[0] + bx) / 2, y, .070), (bx - VL[0] - .05, .065, .14), 'x'))
planken('vlonder', st_, hout); planken('vlonderrand', [((VL[0] - .014, ym, .100), (.028, yl, .15), 'y'), ((bx + .014, ym, .100), (.028, yl, .15), 'y'), (((VL[0] + bx) / 2, VL[2] - .034, .100), (bx - VL[0] + .056, .028, .15), 'x')], hout)
b = Bouw()
for x in np.linspace(VL[0] + .25, VL[1] - .25, 4):
    for y in (VL[2] + .75, VL[2] + 2.3): b.blok((x, y, -.55), (.12, .12, 1.1), 0, .006)
obj('palen', b.v, b.f, steen, False)
b = Bouw()
for laag in range(4):
    x = -14.6 + laag % 2 * .25
    while x < 15.4:
        L = rng.uniform(.38, .72); c = x + L / 2
        if abs(c - waterval.X) < 2.75: x += L; continue
        b.blok((c, float(muur_y(c)) - .02 + rng.uniform(-.015, .015), Hs(c, float(muur_y(c)) - .5) + .08 + laag * .205), (L - .007, .30, .199), math.atan(.144 * math.cos(c * .24)), .010, .0028); x += L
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
MERK = {}
for naam, k in KL.items():
    m = bloemmat(naam, *k); LIB[naam] = []
    for i in range(3): q = planten.Plant(); getattr(planten, naam)(q); MERK[naam, i] = getattr(q, 'merk', ([[0, 0, 0]], [[0, 1, 0]])); o = q.klaar(f'{naam}.{i}'); o.data.materials.clear(); o.data.materials.append(m); LIB[naam].append(o)
mb_ = bloemen.materiaal()                                            # deze soorten staan dicht op de camera en zijn tot in de bloem uitgewerkt
for naam in bloemen.SOORTEN: LIB[naam] = bloemen.bouw(naam, 4 if naam != 'alchemilla' else 3, mb_)
for naam, k in soorten.SOORTEN.items(): LIB[naam] = soorten.bouw(naam, 3, mb_)
LIB['maagdenpalm'] = haal('periwinkle_plant', r'LOD1$'); LIB['stronk'] = haal('tree_stump_01', r'.')
mo_, mw_ = oever.materiaal(), oever.wasmateriaal()                    # waterplanten: de eenvoudige versie hierboven blijft de maat (en houdt het toeval gelijk), deze komt in beeld
OUD_ = {}
if 'oud' not in arg:
    for naam in oever.SOORTEN: OUD_.update({f'{naam}.oever.{i}': o.data for i, o in enumerate(LIB[naam])}); LIB[naam] = [oever.bouw(naam, i, MERK[naam, i], mw_ if naam == 'lelie' else mo_) for i in range(3)]
tik('bloemen')
def bijkleuren(soort, tint, verz, licht):                            # scans op elkaar afstemmen: direct achter elke kleurfoto
    for m in {q for o in LIB[soort] for q in o.data.materials if q}:
        n, l = m.node_tree.nodes, m.node_tree.links
        for t in [q for q in n if q.type == 'TEX_IMAGE' and q.image and 'diff' in q.image.name]:
            doel = [k.to_socket for k in t.outputs[0].links]; h = n.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value = tint; h.inputs['Saturation'].default_value = verz; h.inputs['Value'].default_value = licht
            l.new(t.outputs[0], h.inputs['Color']); [l.new(h.outputs[0], d_) for d_ in doel]
bijkleuren('gras', .527, 1.08, 1.9); bijkleuren('varen', .51, 1., 1.15); bijkleuren('zwerf', .5, .45, 1.15); bijkleuren('boom', .505, 1.05, 1.35)
for k in ('boom2', 'boom3'): bijkleuren(k, .51, .95, 1.2)
def zode(i, n, maat, laag, hoog_, fijn=1.):                                   # één graszode van losse pollen: licht voor het geheugen, dicht voor het oog
    kort = [o for o in LIB['gras'] if .035 < o.dimensions.z < .16] or LIB['gras']; V, F, U, k0 = [], [], [], 0; mats = kort[0].data.materials[0]
    for _ in range(n):
        o = kort[int(rng.integers(len(kort)))]; me = o.data; c_ = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', c_); c_ = c_.reshape(-1, 3) * np.array(o.scale); h_ = max(np.ptp(c_[:, 2]), .01); s_ = rng.uniform(laag, hoog_) / h_
        c_[:, :2] -= c_[:, :2].mean(0); a_ = rng.uniform(0, 6.283); R = np.array([[math.cos(a_), -math.sin(a_), 0], [math.sin(a_), math.cos(a_), 0], [0, 0, 1]]); w_ = c_ * [min(s_, 1.3) * fijn, min(s_, 1.3) * fijn, s_] @ R.T; w_[:, 2] -= w_[:, 2].min(); w_[:, 0] += rng.uniform(-maat, maat) / 2; w_[:, 1] += rng.uniform(-maat, maat) / 2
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
LIB['zode'] = [zode(i, 105, .27, .028, .058, .62) for i in range(6)]; LIB['ruig'] = [zode(i + 9, 34, .34, .07, .16) for i in range(3)]
tik('bibliotheek zode %d vlakken' % len(LIB['zode'][0].data.polygons))

# ------------------------------------------------------------------ strooien in lagen, dezelfde volgorde als in de natuur
TEL = {}; COL = bpy.data.collections.new('strooi'); S.collection.children.link(COL)
def zet(soort, x, y, s, z=None, rot=None, helling=.10, kies=None):
    bron = LIB[soort]; o0 = bron[int(rng.integers(len(bron))) if kies is None else kies % len(bron)]; o = bpy.data.objects.new(soort, o0.data)
    o.location = (x, y, Hs(x, y) if z is None else z); o.rotation_euler = (rng.normal() * helling, rng.normal() * helling, rng.uniform(0, 6.283) if rot is None else rot); b = o0.scale
    o.scale = (b.x * s, b.y * s, b.z * s); COL.objects.link(o); TEL[soort] = TEL.get(soort, 0) + 1; return o
class Raster:                                                          # onthoudt wat waar staat, in vakken van 1 meter
    def __init__(s): s.d = {}
    def append(s, t): s.d.setdefault((math.floor(t[0]), math.floor(t[1])), []).append(t)
    def bij(s, x, y): return (t for i in range(-2, 3) for j in range(-2, 3) for t in s.d.get((math.floor(x) + i, math.floor(y) + j), ()))
bezet = Raster()
def past(x, y, r): return all((x - a) ** 2 + (y - b_) ** 2 > (r + q) ** 2 * .3 for a, b_, q in bezet.bij(x, y))
def opstap(x, y, r=0.): return any(((x - a) / (.40 + r)) ** 2 + ((y - b_) / (.29 + r)) ** 2 < 1 for a, b_ in STAP if abs(y - b_) < 1)
def opvl(x, y, r=.0): return VL[0] - r < x < VL[1] + r and VL[2] - r < y < VL[3] + r
def border(x, y):                                                    # waar de aarde open is voor planten
    d = float(vd(x, y)); m_ = float(muur_y(x)); k = ruis(x, y, .5) * .5
    if opvl(x, y, .12) or waterval.dicht(x, y): return False
    eiland = ((x - 6.3) / 2.5) ** 2 + ((y + 4.6) / 1.5) ** 2 < 1 + k or ((x - 2.3) / 2.1) ** 2 + ((y + 6.6) / 1.15) ** 2 < 1 + k; heuvel = abs(x - waterval.X) < 3.4 and 9.9 < y < 15 and d > .35
    return (x < float(pad_x(y)) - 1.35 + k and -13.8 < x and -10.5 < y < m_ - .1) or (y > m_ + .25 and y < m_ + 6.6 and -13.5 < x < 14.6) or (m_ - 1.6 + k < y < m_ - .2 and x > -2.2) or (10.7 + k < x < 14.8 and d > .5 and -9.5 < y < m_) or eiland or heuvel
# keien langs de oever, in groepen; de grootste half ingegraven
for a in np.arange(0, 6.28, .075):
    q = math.sin(a * 3 + 1) + .5 * math.sin(a * 7); s = (.34 if q > .5 else .2 if q > -.4 else .12) * rng.uniform(.75, 1.25); rr = float(straal(a)) * rng.uniform(1.0, 1.07); x, y = PX + math.cos(a) * RX * rr, PY + math.sin(a) * RY * rr
    if opvl(x, y, .1) or opstap(x, y, .25) or waterval.dicht(x, y): continue
    zet('kei', x, y, s, Hs(x, y) - .16 * s, helling=.08); bezet.append((x, y, s * .8))
for x, y, s in [(-5.6, -3.6, .5), (10.9, 1.2, .55), (-4.9, 5.4, .42), (8.0, -.9, .38), (-2.9, 9.2, .4), (5.0, -4.2, .42), (-6.6, 1.0, .45)]: zet('kei', x, y, s, Hs(x, y) - .25 * s); bezet.append((x, y, s * 1.4))
for _ in range(1700):
    a = rng.uniform(0, 6.283); rr = float(straal(a)) * rng.uniform(.93, 1.12); x, y = PX + math.cos(a) * RX * rr, PY + math.sin(a) * RY * rr
    if not opstap(x, y) and not waterval.dicht(x, y): zet('zwerf', x, y, rng.uniform(.2, .8), Hs(x, y) - .008, helling=.4)
BOMEN = [(-9.6, 4.6, 1.3, 'boom'), (10.6, 14.6, 1.35, 'boom'), (-5.4, 14.9, 1.4, 'boom'), (6.2, 16.4, 1.25, 'boom'), (13.0, 7.2, 1.3, 'boom'), (-11.6, -5.6, 1.35, 'boom'), (6.9, -4.7, .95, 'boom'), (-1.6, 17.2, 1.35, 'boom3'), (-13.2, 13.4, 1.5, 'boom'), (14.2, 17.5, 1.6, 'boom'), (-18., 21., 1.9, 'boom2'), (-9., 22.5, 1.9, 'boom'), (4., 23., 2., 'boom'), (-3., 25., 2., 'boom2'), (12.5, 24., 2.1, 'boom3'), (20., 8., 1.8, 'boom'), (21., 18., 2., 'boom2'), (-20., 3., 1.9, 'boom'), (-20., -9., 1.8, 'boom2'), (20.5, -5., 1.9, 'boom')]
for a in np.arange(0, 6.283, .085):                                   # bomenrijen in de verte, rondom
    for r_ in (38, 62): q = a + rng.normal() * .03; zet(('boom', 'boom2', 'boom3')[int(rng.integers(3))], 1 + math.cos(q) * r_ * rng.uniform(.9, 1.15), 4 + math.sin(q) * r_ * rng.uniform(.9, 1.15), rng.uniform(1.9, 3.0), helling=.02)
for x, y, s, k in BOMEN: zet(k, x, y, s, helling=.02); bezet.append((x, y, .5))
HG = [(-14.5, -13), (-15, -2), (-14.6, 9), (-11.8, 17), (0, 19.8), (10, 19.3), (15.2, 14.5), (16, 3), (15.6, -13)]    # haag rondom, met zachte bochten
hx, hy = (np.interp(np.linspace(0, 8, 600), range(9), [q[k] for q in HG]) for k in (0, 1)); kn = np.ones(41) / 41; hx, hy = (np.convolve(np.pad(q, 20, 'edge'), kn, 'valid') for q in (hx, hy)); lengte = np.r_[0, np.cumsum(np.hypot(np.diff(hx), np.diff(hy)))]
for t in np.arange(0, lengte[-1] - .5, .5):
    x, y = np.interp(t, lengte, hx), np.interp(t, lengte, hy); x2, y2 = np.interp(t + .4, lengte, hx), np.interp(t + .4, lengte, hy); zet('haag', x, y, rng.uniform(.98, 1.04), Hs(x, y) - .05, math.atan2(y2 - y, x2 - x), .01)
def golf(x, y, f=.55): return ruis(x, y, f, 9.) * .5 + .5
hoog = ['molinia', 'verbena', 'miscanthus', 'digitalis', 'echinacea', 'persicaria', 'achillea', 'hortensia', 'molinia']; mid = ['salvia', 'echinacea', 'rudbeckia', 'achillea', 'lavendel', 'persicaria', 'heester', 'salvia', 'geranium', 'rudbeckia']; laag_ = ['alchemilla', 'lavendel', 'geranium', 'carex', 'salvia', 'geranium', 'alchemilla']; schaduw_ = ['hosta', 'varen', 'hortensia', 'maagdenpalm', 'varen', 'hosta', 'alchemilla', 'geranium']; beek = ['varen', 'hosta', 'schildblad', 'alchemilla', 'carex', 'geranium', 'varen']
def vak(n, x0, x1, y0, y1, mag, kern):
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if not mag(x, y) or opstap(x, y, .28): continue
        naam, r, s = kern(x, y)
        if past(x, y, r): bezet.append((x, y, r)); zet(naam, x, y, s * rng.uniform(.85, 1.18))
RUIMTE = dict(heester=.2, kruid=.17, varen=.3, molinia=.27, carex=.19, miscanthus=.62, hortensia=.46, hosta=.36, schildblad=.58, persicaria=.34, lavendel=.24, rudbeckia=.27, geranium=.29, digitalis=.22, maagdenpalm=.2); MAAT = dict(heester=2.1, kruid=1.5, varen=.8, digitalis=.95, miscanthus=.92, maagdenpalm=1.3)
def kern(x, y):
    m_ = float(muur_y(x)); rand = min(abs(x - (float(pad_x(y)) - 1.35)) if x < pad_x(y) else 9, abs(y - m_ - .25) if y > m_ else 9, abs(m_ - 1.6 - y) if y < m_ and x > -2.2 else 9, abs(x - 10.7) if x > 10 else 9, 1.5 * (1 - math.hypot((x - 6.3) / 2.5, (y + 4.6) / 1.5)) if y < -2.5 and 4.4 < x < 9.6 else .3 if -8.5 < y < -5 and 0 < x < 4.6 else 9); g = golf(x, y) * .75 + golf(x + 40, y - 17, 1.1) * .25; donker = min(math.hypot(x - q[0], y - q[1]) for q in BOMEN) < 1.8
    rij = beek if abs(x - waterval.X) < 3.3 and 9.8 < y < 15 else schaduw_ if donker else laag_ if rand < .5 else mid if rand < 1.5 else hoog
    naam = rij[int(g * len(rij) * 2.6) % len(rij)]; return naam, RUIMTE.get(naam, .2), MAAT.get(naam, 1.)
waterval.bouw(S, obj, zet, LIB, bpy.data.materials['water'], Hs, PEIL, bezet); tik('waterval')
vak(5000, -2, 5.2, 9.8, 15, border, kern); vak(34000, -14, 15, -10.5, 19.2, border, kern)
for _ in range(1500):                                                 # oeverplanten in groepen, met open stukken om het water te zien
    a = rng.uniform(0, 6.283); g = math.sin(a * 2.0 + 2.6) + .6 * math.sin(a * 5 + 1); rr = float(straal(a)) * rng.uniform(.93, 1.16); x, y = PX + math.cos(a) * RX * rr, PY + math.sin(a) * RY * rr; ach = math.sin(a) > -.15
    if g < -.1 or opvl(x, y, .15) or opstap(x, y, .3) or waterval.dicht(x, y, .7): continue
    naam = 'schildblad' if golf(x, y, .5) > .66 else ('iris' if golf(x, y, .9) > .52 else 'lisdodde' if golf(x, y, .9) < .4 else 'kattenstaart') if ach else ('carex' if golf(x, y, 1.) > .42 else 'iris')
    if naam in ('lisdodde', 'kattenstaart') and x < 1.2 and 4.4 < y < 8.2: naam = 'carex'
    if past(x, y, .2): bezet.append((x, y, .2)); zet(naam, x, y, rng.uniform(.8, 1.1) * (1 if ach else .75), max(Hs(x, y), -.38 if naam != 'schildblad' else -.12))
for _ in range(2600):
    a = rng.uniform(0, 6.283); rr = float(straal(a)) * rng.uniform(1.03, 1.30); x, y = PX + math.cos(a) * RX * rr, PY + math.sin(a) * RY * rr
    if ruis(x, y, 1.1, 3.) < -.12 or opstap(x, y, .08) or opvl(x, y, .02) or waterval.dicht(x, y) or not past(x, y, .02): continue
    zet(['klaver', 'mos', 'ruig', 'onkruid', 'klaver', 'carex'][int(rng.integers(6))], x, y, rng.uniform(.5, .9)); bezet.append((x, y, .07))
for x, y, s in [(1.0, 4.2, 1.), (1.6, 3.7, .8), (1.7, 4.6, .9), (.6, 4.9, .75), (4.7, 4.6, 1.1), (5.4, 4.1, .9), (5.3, 5.0, .85), (4.2, 3.9, .8), (7.6, 4.4, 1.), (8.1, 3.8, .8), (3.2, 2.5, .85), (3.9, 2.2, .7)]: zet('lelie', x, y, s * 1.25, PEIL + .004, helling=0)
tik('borders')
gn = 0                                                               # gazon: dicht, korter langs het pad, met klaver en madelief-achtig onkruid
def gazon(x, y): return not border(x, y) and float(vd(x, y)) > .42 + ruis(x, y, 1.8) * .25 and y < float(muur_y(x)) - .25 and not opvl(x, y, .02) and not waterval.dicht(x, y) and Hs(x, y) < .3
cel = .145
for x in np.arange(-6, 14, cel):
    for y in np.arange(-13, 12.2, cel):
        a, b_ = x + rng.uniform(-.06, .06), y + rng.uniform(-.06, .06); afst = math.hypot(a, b_ + 6)
        if not gazon(a, b_) or opstap(a, b_, .06): continue
        rnd = float(vd(a, b_)) < .8 or border(a - .35, b_) or border(a + .35, b_); zet('ruig' if rnd and rng.random() < .6 else 'zode', a, b_, rng.uniform(.9, 1.1), Hs(a, b_) - .004, helling=.05); gn += 1
for _ in range(2600):
    x, y = rng.uniform(-6, 11), rng.uniform(-12, 11); g = golf(x, y, .8)
    if gazon(x, y) and not opstap(x, y) and g > .52: zet(['klaver', 'onkruid', 'klaver'][int(golf(x, y, 1.7) * 9) % 3], x, y, rng.uniform(.55, .95))
for _ in range(2600):                                                # mos op de voegen, bladafval en takjes op de aarde
    x, y = rng.uniform(-13, 14), rng.uniform(-12, 17); d = float(vd(x, y))
    if d < .2: continue
    if opstap(x, y, .1) and not opstap(x, y, -.03): zet('mos', x, y, rng.uniform(.6, 1.2), Hs(x, y))
    elif border(x, y) and rng.random() < .10: zet('tak' if rng.random() < .25 else 'schors', x, y, rng.uniform(.25, .6), Hs(x, y) + .01, helling=.2)
for x, y, s in [(9.45, 10.15, 1.5), (9.05, 10.3, 1.0)]: zet('pot', x, y, s, .176, helling=0); zet('varen' if s > 1 else 'carex', x, y, .5, .176 + .16 * s, helling=.02)
zet('gieter', 5.85, 10.2, 1., .176, 2.2, 0); tik('strooien ' + str(TEL))
_toeval = rng.bit_generator.state; TAFEL = tafel.bouw(A, S, Bouw, obj, fotomat, haal, zet, LIB); rng.bit_generator.state = _toeval; tik('tekentafel')   # het toeval gaat terug, zodat de rest van de tuin gelijk blijft

# ------------------------------------------------------------------ licht, camera en rendering
wl = bpy.data.worlds.new('lucht'); S.world = wl; wl.use_nodes = True; n, l = wl.node_tree.nodes, wl.node_tree.links; bgk = next(q for q in n if q.type == 'BACKGROUND')
L = dict(goud=('evening_meadow', .42, 26.0, (1., .79, .54), 33, -66), dag=('suburban_garden', 1.0, 3.5, (1., .93, .84), 42, -50), avond=('evening_meadow', .055, .35, (.62, .76, 1.), 30, 60), winter=('evening_meadow', .55, 13., (1., .86, .70), 17, -58))[LICHT]
e = n.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.join(A, 'licht', L[0] + '.exr')); l.new(e.outputs[0], bgk.inputs[0]); lpw = n.new('ShaderNodeLightPath'); mw = n.new('ShaderNodeMapRange'); mw.inputs['To Min'].default_value = L[1]; mw.inputs['To Max'].default_value = dict(goud=1.25, avond=.16, winter=1.3).get(LICHT, L[1]); l.new(lpw.outputs['Is Camera Ray'], mw.inputs[0]); l.new(mw.outputs[0], bgk.inputs[1])   # de lucht die je ziet staat los van het licht dat ze geeft
if LICHT == 'avond':
    q = n.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; g = [k for k in q.inputs if k.type == 'RGBA']; q.inputs[0].default_value = 1; l.new(e.outputs[0], g[0]); g[1].default_value = (.42, .62, 1.15, 1); l.new(next(k for k in q.outputs if k.type == 'RGBA'), bgk.inputs[0])
z = bpy.data.objects.new('zon', bpy.data.lights.new('zon', 'SUN')); z.data.energy = L[2]; z.data.color = L[3]; z.data.angle = math.radians(.8); S.collection.objects.link(z)
hg, az = math.radians(L[4]), math.radians(L[5]); richt = Vector((math.sin(az) * math.cos(hg), math.cos(az) * math.cos(hg), math.sin(hg))); z.rotation_euler = richt.to_track_quat('Z', 'Y').to_euler()
CAMS = dict(entree=((-1.75, -7.6, 1.45), (.1, 2.2, .35), 28), oever=((-1.5, -1.3, .75), (2.2, 3.0, .0), 32), boven=((-1.5, -9., 9.), (.5, 2.5, 0), 26), border=((-1.9, 1.5, 1.2), (-5.6, 3.6, .55), 35))
c = bpy.data.objects.new('camera', bpy.data.cameras.new('camera')); S.collection.objects.link(c); S.camera = c; c.data.clip_start = .02
# de rit: (beeld, plek, kijkpunt, lens). Haltes horen bij pagina's: 0 plattegrond, 32 home, 76 entree, 116 tuinen, 156 vijvers, 188 studio, 214 werk, op 200-214 de tekentafel, 240 kennismaken
RIT = [(0, (1.2, 2.2, 25.), (1.2, 3.0, 0), 27), (32, (-2.6, -13.6, 10.5), (1.8, 4.6, .2), 26), (56, (-3.3, -12.6, 3.8), (1.2, 4.8, .6), 27), (76, (-3.4, -9.6, 1.65), (1.0, 6.0, .85), 28), (98, (-3.3, -5.4, 1.5), (-6.2, .2, .70), 31), (116, (-3.0, -2.6, 1.4), (-6.8, 1.4, .70), 34), (136, (-2.75, -.4, 1.4), (-.2, 7.0, .60), 32), (156, (-2.45, 3.2, 1.35), (3.4, 9.0, .35), 30),
       (172, (-2.2, 6.4, 1.5), (1.7, 10.8, .70), 29), (188, (.5, 8.0, 1.62), (1.9, 11.2, .95), 28), (200, (4.0, 8.15, 1.75), (7.4, 9.5, .80), 29), (208, (6.45, 7.6, 2.0), (7.3, 9.3, .95), 30), (214, (7.3, 7.72, 2.12), (7.42, 9.32, .95), 30), (228, (3.0, -1.0, 4.6), (3.4, 8.2, .5), 28), (240, (-1.0, -10.8, 8.2), (2.4, 6.0, .1), 26)]
KN = np.array([[k, *a, *b_, q] for k, a, b_, q in RIT], float)
def rit(f):                                                            # monotone kubische lijn: vloeiend, zonder doorschieten
    i = int(np.clip(np.searchsorted(KN[:, 0], f, 'right') - 1, 0, len(KN) - 2)); x, y = KN[:, 0], KN[:, 1:]; h = np.diff(x)[:, None]; d = np.diff(y, axis=0) / h; m_ = np.zeros_like(y)
    for k in range(1, len(x) - 1): w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]; zelf = d[k - 1] * d[k] > 0; m_[k] = np.where(zelf, (w1 + w2) / (w1 / np.where(zelf, d[k - 1], 1) + w2 / np.where(zelf, d[k], 1)), 0)
    t = (f - x[i]) / h[i, 0]; g = y[i] * (2 * t ** 3 - 3 * t ** 2 + 1) + m_[i] * h[i] * (t ** 3 - 2 * t ** 2 + t) + y[i + 1] * (3 * t ** 2 - 2 * t ** 3) + m_[i + 1] * h[i] * (t ** 3 - t ** 2); return Vector(g[:3]), Vector(g[3:6]), float(g[6])
def richten(p0, p1, lens, dof=True):
    p0, p1 = Vector(p0), Vector(p1); c.location = p0; c.rotation_euler = (p1 - p0).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.dof.use_dof = dof; c.data.dof.focus_distance = (p1 - p0).length * .75; c.data.dof.aperture_fstop = 5.6
# ------------------------------------------------------------------ groei en seizoen: zelfde tuin, ander moment
BLOEI = ('echinacea', 'salvia', 'achillea', 'verbena'); BLAD = ('alchemilla_', 'carex', 'onkruid', 'netel')
def mats(soort): return {q for o in LIB[soort] for q in o.data.materials if q}
def nakleur(m, tint, verz, licht, verf=None, sterk=0.):              # laatste kleurstap vlak voor de shader
    n, l = m.node_tree.nodes, m.node_tree.links
    for doel in [q.inputs['Base Color'] if q.type == 'BSDF_PRINCIPLED' else q.inputs[0] for q in n if q.type in ('BSDF_PRINCIPLED', 'BSDF_TRANSLUCENT')]:
        if not doel.links: continue
        bron = doel.links[0].from_socket; h = n.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value = tint; h.inputs['Saturation'].default_value = verz; h.inputs['Value'].default_value = licht; l.new(bron, h.inputs['Color']); uit = h.outputs[0]
        if verf: q = n.new('ShaderNodeMix'); q.data_type = 'RGBA'; g = [e for e in q.inputs if e.type == 'RGBA']; q.inputs[0].default_value = sterk; l.new(uit, g[0]); g[1].default_value = (*verf, 1); uit = next(e for e in q.outputs if e.type == 'RGBA')
        l.new(uit, doel)
def soort_van(o): return o.name.split('.')[0]
def wissel(o, soort, s):                                              # zelfde plek, ander jong of afgestorven gewas
    b_ = LIB[soort][int(rng.integers(len(LIB[soort])))]; o.data = b_.data; o.scale = [q * s for q in b_.scale]
if GROEI < 1 or SEIZOEN != 'zomer':
    if SEIZOEN == 'lente':
        LIB['allium'] = []; ma = bloemmat('allium', G1, G2, (.26, .07, .36), (.40, .16, .52))
        for i in range(3): q = planten.Plant(); planten.allium(q); o = q.klaar(f'allium.{i}'); o.data.materials.clear(); o.data.materials.append(ma); LIB['allium'].append(o)
    for o in list(COL.objects):
        k = soort_van(o); jong = GROEI < .5
        if k in BLOEI:
            if SEIZOEN == 'lente': wissel(o, 'allium' if rng.random() < .34 else ('alchemilla', 'carex', 'kruid')[int(rng.integers(3))], rng.uniform(.6, 1.) if o.data.name.startswith('allium') else rng.uniform(.45, .8))
            elif GROEI < .2: wissel(o, ('alchemilla', 'carex', 'onkruid')[int(rng.integers(3))], rng.uniform(.30, .45))
            elif rng.random() < (.55 if jong else .22): wissel(o, ('alchemilla', 'carex', 'kruid')[int(rng.integers(3))], rng.uniform(.6, .9))      # jaar 1: bijna de helft bloeit al, jaar 3: de meeste
            else: o.scale = [q * (.55 + .45 * GROEI) for q in o.scale]
        elif k in ('molinia', 'heester', 'kruid', 'alchemilla', 'varen', 'carex', 'netel', 'iris', 'lisdodde', 'kattenstaart', 'lelie'): o.scale = [q * (.25 + .75 * GROEI) * (.62 if SEIZOEN == 'lente' and k != 'iris' else 1) for q in o.scale]
        elif k.startswith('boom'): o.scale = [q * (.45 + .55 * GROEI) for q in o.scale]
        elif k == 'haag': o.scale = (o.scale[0], o.scale[1] * (.5 + .5 * GROEI), o.scale[2] * (.38 + .62 * GROEI)) if False else (o.scale[0], o.scale[1] * (.6 + .4 * GROEI), o.scale[2] * (.40 + .60 * GROEI))
        elif k in ('mos', 'klaver', 'onkruid', 'ruig') and rng.random() > GROEI * 1.6: bpy.data.objects.remove(o); continue
        elif k == 'zode' and GROEI < .2: o.scale = [q * .8 for q in o.scale]
        if SEIZOEN == 'winter' and k in ('lelie', 'kattenstaart', 'alchemilla', 'netel', 'onkruid'): bpy.data.objects.remove(o)
    groen = set().union(*(mats(k) for k in ('boom', 'boom2', 'boom3'))); laag = set().union(*(mats(k) for k in ('molinia', 'carex', 'heester', 'kruid', 'varen', 'iris', 'lisdodde'))); print('BOOMMAT', [m.name for m in groen])
    blad_ = [m for m in groen if not re.search('bark|branch|trunk|stam|wood', m.name)]
    if SEIZOEN == 'lente': [nakleur(m, .515, 1.1, 1.25) for m in blad_]
    if SEIZOEN == 'herfst':
        for i, m in enumerate(blad_): nakleur(m, .40, 1.25, 1.25, (.52, .17, .02), .55 - .12 * (i % 3))
        for m in mats('haag'): nakleur(m, .46, 1., 1.1, (.30, .12, .025), .5)
        for m in laag: nakleur(m, .47, .9, 1.1, (.42, .25, .06), .45)
        nakleur(mb_, .49, .7, .75, (.17, .085, .035), .55)
    if SEIZOEN == 'winter':
        for m in blad_:
            n, l = m.node_tree.nodes, m.node_tree.links; uit = next(q for q in n if q.type == 'OUTPUT_MATERIAL'); l.new(n.new('ShaderNodeBsdfTransparent').outputs[0], uit.inputs['Surface'])
        for m in mats('haag'): nakleur(m, .46, .8, 1., (.24, .125, .05), .75)
        for m in laag: nakleur(m, .47, .6, 1.3, (.46, .36, .22), .7)
        nakleur(mb_, .5, .35, .7, (.12, .075, .045), .72)
        for m in mats('gras') | mats('zode'): nakleur(m, .49, .62, 1.25, (.55, .62, .60), .28)      # rijp
    if SEIZOEN in ('herfst', 'winter'):
        hb = bloemmat('herfstblad', (.42, .15, .02), (.55, .30, .04), G1, G2); LIB['herfstblad'] = []
        for i in range(4): q = planten.Plant(); a_ = np.c_[rng.uniform(-.4, .4, 9), rng.uniform(.012, .03, 9), rng.uniform(-.4, .4, 9)]; q.blad(a_, .026, planten.op(9), 0., .6, .5); o = q.klaar(f'herfstblad.{i}'); o.data.materials.clear(); o.data.materials.append(hb); LIB['herfstblad'].append(o)
        for _ in range(1500 if SEIZOEN == 'herfst' else 350):
            x, y = rng.uniform(-9, 9), rng.uniform(-9, 11)
            if float(vd(x, y)) > .1: zet('herfstblad', x, y, 1., Hs(x, y) + .035, helling=.05)
    tik(f'moment: groei {GROEI}, {SEIZOEN}')
if LICHT == 'avond':                                                  # blauwe uur met lage tuinlampen langs het pad
    gl = bpy.data.materials.new('lamp'); gl.use_nodes = True; p = next(q for q in gl.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); p.inputs['Emission Color'].default_value = (1, .62, .28, 1); p.inputs['Emission Strength'].default_value = 14
    zw = bpy.data.materials.new('paal'); zw.use_nodes = True; next(q for q in zw.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.03, .03, .03, 1); LP = [(a - .62, b_ + .1) for a, b_ in STAP[1::3]] + [(VL[0] - .12, VL[2] + .5), (VL[0] - .12, VL[3] - .3), (10.5, 1.6), (4.2, -3.2)]
    for x, y in LP:
        z0 = max(Hs(x, y), PEIL)
        for h, d, m in ((.16, .018, zw), (.345, .030, gl)):
            bpy.ops.mesh.primitive_cylinder_add(radius=d, depth=.32 if m is zw else .05, location=(x, y, z0 + h)); bpy.context.object.data.materials.append(m)
        q = bpy.data.objects.new('gloed', bpy.data.lights.new('gloed', 'POINT')); q.data.energy = 7; q.data.color = (1, .60, .28); q.data.shadow_soft_size = .035; q.location = (x, y, z0 + .42); S.collection.objects.link(q)
    for x, y in ((-9.2, 3.9), (10.3, 13.9), (-5.1, 14.1)):
        q = bpy.data.objects.new('boomlicht', bpy.data.lights.new('boomlicht', 'SPOT')); q.data.energy = 90; q.data.color = (1, .68, .38); q.data.spot_size = 1.1; q.location = (x + .5, y - .7, Hs(x, y) + .1); q.rotation_euler = (math.radians(180), 0, 0); S.collection.objects.link(q)
# loopruimte vrijhouden: wat tegen de lens zou komen gaat weg, zoals een hovenier het pad vrijknipt
PAD = [rit(f)[0] for f in range(0, 241)]; weg = 0; WEG = []
for o in list(COL.objects):
    if o.name.split('.')[0] in ('zode', 'ruig', 'zwerf', 'mos', 'klaver', 'lelie'): continue
    b_ = [o.matrix_basis @ Vector(q) for q in o.bound_box]; lo = [min(q[k] for q in b_) for k in range(3)]; hi = [max(q[k] for q in b_) for k in range(3)]; mid_ = [(a + e_) / 2 for a, e_ in zip(lo, hi)]; half = [(e_ - a) / 2 * .8 for a, e_ in zip(lo, hi)]
    if o.name.startswith(('boom', 'haag')): continue
    if any(q.z < hi[2] + .22 and q.z > lo[2] and math.hypot(max(0, abs(q.x - mid_[0]) - half[0]), max(0, abs(q.y - mid_[1]) - half[1])) < .30 for q in PAD):
        if o.name.split('.')[0] in oever.SOORTEN: WEG.append((o.data, np.array(o.matrix_basis)))
        bpy.data.objects.remove(o); weg += 1
tik(f'pad vrijgehouden, {weg} planten weg'); print('OEVER', sorted((o.name.split('.')[0], round(o.location.x, 2), round(o.location.y, 2)) for o in COL.objects if o.name.split('.')[0] in oever.SOORTEN))
def strook(f, marge=.012):                                             # uitsnede van een beeld waarin waterplanten, hun schaduw of spiegeling kunnen staan: (x0, x1, y0, y1) van 0 tot 1
    p0, p1, lens = rit(f); R = np.array((p1 - p0).to_track_quat('-Z', 'Y').to_matrix()); P = []
    for me, M in ([(o.data, np.array(o.matrix_world)) for o in TAFEL] if 'tafel' in arg else [(o.data, np.array(o.matrix_basis)) for o in COL.objects if o.name.split('.')[0] in oever.SOORTEN] + WEG):
      for me in (me, OUD_.get(me.name, me)):                             # ook de plek van de oude plant moet overschilderd worden
        if me.name not in PUNT: q = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', q); PUNT[me.name] = q.reshape(-1, 3)[::max(1, len(me.vertices) // 1500)]
        v = PUNT[me.name] @ M[:3, :3].T + M[:3, 3]; P += [v, v * [1, 1, -1] + [0, 0, 2 * PEIL], v - np.array(richt) * np.maximum(0, v[:, 2:] - PEIL) / richt.z]
    q = (np.concatenate(P) - np.array(p0)) @ R; q = q[q[:, 2] < -.05]; x, y = -q[:, 0] / q[:, 2] * lens / 36 + .5, -q[:, 1] / q[:, 2] * lens / 36 * 16 / 9 + .5; m_ = (x > -.01) & (x < 1.01) & (y > -.01) & (y < 1.01)
    return None if not m_.any() else tuple(float(np.clip(k, 0, 1)) for k in (x[m_].min() - marge, x[m_].max() + marge, y[m_].min() - marge * 1.8, y[m_].max() + marge * 1.8))
PUNT = {}
if 'stroken' in arg:
    for f in range(0, 241, 4): k = strook(f); print('STROOK', f, None if k is None else [round(q, 2) for q in k], 0 if k is None else round((k[1] - k[0]) * (k[3] - k[2]), 2))
if 'maquette' in arg or 'maquette' in OPT:                                                  # dezelfde tuin als lichte gegevens voor de draaibare weergave in de browser
    import json
    ob = {}
    for o in COL.objects:
        k = soort_van(o)
        if k in ('zode', 'ruig', 'zwerf', 'mos', 'klaver', 'onkruid', 'schors', 'tak'): continue
        ob.setdefault(k, []).append([round(float(q), 2) for q in (o.location.x, o.location.y, o.location.z, max(o.dimensions.x, o.dimensions.y), o.dimensions.z, o.rotation_euler.z % 6.283)])
    gx2, gy2 = np.linspace(-9.5, 9.5, 77), np.linspace(-9.5, 12, 87); json.dump(dict(peil=PEIL, waterval=[waterval.X, waterval.HALF, [list(q) for q in waterval.TREDEN]], vlonder=VL, stap=[[round(a, 2), round(b_, 2)] for a, b_ in STAP], oever=[[round(float(PX + math.cos(a) * RX * straal(a)), 2), round(float(PY + math.sin(a) * RY * straal(a)), 2)] for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)], muur=[[round(float(x), 2), round(float(muur_y(x)), 2)] for x in np.linspace(-9.5, 9.5, 39)], x=[-9.5, 9.5, 77], y=[-9.5, 12, 87], hoogte=[round(float(Hs(x, y)), 3) for x in gx2 for y in gy2], planten=ob), open(os.path.join(HIER, '..', *OPT.get('maquette', 'public/model/maquette.json').split('/')), 'w'), separators=(',', ':')); tik('maquette')
S.render.engine = 'CYCLES'; cy = S.cycles; cy.samples = SMP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03 if SMP < 60 else .018; cy.use_denoising = True; cy.max_bounces = 7; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 16; cy.sample_clamp_indirect = 6; cy.caustics_reflective = False; cy.caustics_refractive = False
S.render.use_simplify = True; cy.texture_limit_render = '2048' if BREED > 1300 else '1024'; S.render.use_persistent_data = True
S.render.resolution_x = BREED; S.render.resolution_y = BREED * 9 // 16; S.view_settings.view_transform = 'AgX'
try: S.view_settings.look = 'AgX - Medium High Contrast'
except TypeError as f_: print(f_)
S.view_settings.exposure = .25; S.render.image_settings.file_format = 'PNG'; os.makedirs(os.path.join(HIER, 'renders'), exist_ok=True)
if 'bewaar' in arg: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HIER, 'wereld.blend'), compress=True)
if 'botsing' in arg:                                                   # afstand van de camera tot elk hoekpunt in de buurt, plus hoogte boven grond en water
    bpy.context.view_layer.update(); P_ = np.array([tuple(q) for q in PAD]); best = np.full(241, 9.); wie = [''] * 241; punten = {}
    for o in S.objects:
        if o.type != 'MESH' or o.name in ('grond', 'water'): continue
        b_ = np.array([tuple(o.matrix_world @ Vector(q)) for q in o.bound_box]); lo, hi = b_.min(0), b_.max(0); af = np.linalg.norm(np.maximum(0, np.maximum(lo - P_, P_ - hi)), axis=1); fs = np.where(af < .6)[0]
        if not len(fs): continue
        me = o.data
        if me.name not in punten: q = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', q); punten[me.name] = q.reshape(-1, 3)
        M = np.array(o.matrix_world); v = punten[me.name] @ M[:3, :3].T + M[:3, 3]; v = v[np.all((v > P_[fs].min(0) - .7) & (v < P_[fs].max(0) + .7), 1)]
        for f in fs:
            if len(v): d = float(np.sqrt(((v - P_[f]) ** 2).sum(1).min())); best[f], wie[f] = (d, o.name) if d < best[f] else (best[f], wie[f])
    fout = 0
    for f in range(241):
        x, y, z_ = P_[f]; hoog_ = z_ - max(Hs(x, y), PEIL if float(vd(x, y)) < 0 else -9)
        if best[f] < .30 or hoog_ < .5: fout += 1; print('BOTSING', f, round(best[f], 2), wie[f], 'hoogte', round(hoog_, 2))
    tik(f'botsingscontrole: {fout} van 241 beelden fout, kleinste afstand {best.min():.2f} m, laagste hoogte {min(P_[f][2] - max(Hs(P_[f][0], P_[f][1]), PEIL) for f in range(241)):.2f} m')
if CAM == 'rit':                                                       # grof naar fijn, elk beeld apart en hervatbaar: ... -- rit <breedte> <samples> goud <map> <stap>
    MAP = arg[4]; STAP_ = int(arg[5]); uitmap = os.path.join(HIER, 'renders', MAP); os.makedirs(uitmap, exist_ok=True); rij, gehad = [], set()
    for st in [q for q in (32, 16, 8, 4, 2, 1) if q >= STAP_]: rij += [f for f in range(0, 241, st) if f not in gehad]; gehad |= set(rij)
    for f in rij:
        doel = os.path.join(uitmap, f'{f:04d}.png')
        if os.path.exists(doel): continue
        richten(*rit(f), dof=f > 60 and f < 226); S.render.filepath = os.path.join(uitmap, f'bezig-{f:04d}.png'); bpy.ops.render.render(write_still=True); os.replace(S.render.filepath, doel); tik(f'BEELD {f}')
elif CAM == 'lap':                                                     # bestaande beelden bijwerken na een wijziging aan de waterplanten: alleen de uitsnede, met zachte naad: lap <breedte> <samples> goud <van> <naar>
    VAN, NAAR = (os.path.join(HIER, 'renders', q) for q in arg[4:6]); os.makedirs(NAAR, exist_ok=True); import shutil
    def pix(pad): i_ = bpy.data.images.load(pad, check_existing=False); i_.colorspace_settings.name = 'Non-Color'; b_, h_ = i_.size; q = np.empty(b_ * h_ * 4, np.float32); i_.pixels.foreach_get(q); bpy.data.images.remove(i_); return q.reshape(h_, b_, 4)
    rij = [int(q) for q in OPT['beelden'].split(',')] if 'beelden' in OPT else [188, 176, 196, 140, 216] + [f for st in (32, 16, 8, 4, 2, 1) for f in range(0, 241, st)]
    for f in dict.fromkeys(rij):
        doel, oud_ = os.path.join(NAAR, f'{f:04d}.png'), os.path.join(VAN, f'{f:04d}.png')
        if os.path.exists(doel): continue
        k = strook(f); bezig = os.path.join(NAAR, f'bezig-{f:04d}.png')
        if k is None and os.path.exists(oud_): shutil.copyfile(oud_, doel); tik(f'BEELD {f} gelijk'); continue
        heel = k is None or not os.path.exists(oud_) or (k[1] - k[0]) * (k[3] - k[2]) > .82; richten(*rit(f), dof=f > 60 and f < 226); S.render.use_border = not heel
        if not heel: S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = k
        S.render.use_crop_to_border = False; S.render.filepath = bezig; bpy.ops.render.render(write_still=True)
        if not heel:
            n_, o_ = pix(bezig), pix(oud_); h_, b_ = n_.shape[:2]; X_, Y_ = np.meshgrid((np.arange(b_) + .5) / b_, (np.arange(h_) + .5) / h_); rand = np.ones((h_, b_)); zacht = 14 / b_
            for waarde, grens, ver in ((X_ - k[0], k[0] > 0, zacht), (k[1] - X_, k[1] < 1, zacht), (Y_ - k[2], k[2] > 0, zacht * 16 / 9), (k[3] - Y_, k[3] < 1, zacht * 16 / 9)):
                if grens: rand = np.minimum(rand, ss(.15, 1, waarde / ver))
            u = o_ * (1 - rand[..., None]) + n_ * rand[..., None]; u[..., 3] = 1; i_ = bpy.data.images.new('lap', b_, h_); i_.colorspace_settings.name = 'Non-Color'; i_.pixels.foreach_set(u.astype(np.float32).ravel()); i_.filepath_raw = bezig; i_.file_format = 'PNG'; i_.save(); bpy.data.images.remove(i_)
        os.replace(bezig, doel); tik(f'BEELD {f} ' + ('heel' if heel else 'strook %.2f' % ((k[1] - k[0]) * (k[3] - k[2]))))
elif CAM == 'diep':                                                    # diepte bij elk beeld van de rit, zodat de site tussen twee beelden echt kan bewegen: diep 480 1 goud <map> [beelden=..]
    import OpenImageIO as oiio
    uitmap = os.path.join(HIER, 'renders', arg[4]); os.makedirs(uitmap, exist_ok=True); bpy.context.view_layer.use_pass_z = True; cy.use_denoising = False; cy.use_adaptive_sampling = False; cy.max_bounces = 0
    im_ = S.render.image_settings
    if hasattr(im_, 'media_type'): im_.media_type = 'MULTI_LAYER_IMAGE'
    im_.file_format = 'OPEN_EXR_MULTILAYER'; im_.color_depth = '32'
    for f in [int(q) for q in OPT['beelden'].split(',')] if 'beelden' in OPT else range(241):
        doel = os.path.join(uitmap, f'{f:04d}.png')
        if os.path.exists(doel): continue
        richten(*rit(f), dof=False); S.render.filepath = os.path.join(uitmap, 'bezig.exr'); bpy.ops.render.render(write_still=True)
        b_ = next(q for q in (oiio.ImageBuf(S.render.filepath, n, 0) for n in range(9)) if q.spec().channelnames[0].endswith('Depth.Z')); z_ = b_.get_pixels(oiio.FLOAT)[..., 0]
        if f == 0 or 'beelden' in OPT: print('[diep] nabij', z_.min(), 'midden', np.median(z_), flush=True)
        v = (np.sqrt(np.clip(.2 / np.maximum(z_, .2), 0, 1)) * 65535).astype(np.uint16)       # wortel van omgekeerde diepte: fijn dichtbij en ver weg
        w_ = oiio.ImageOutput.create(doel); w_.open(doel, oiio.ImageSpec(v.shape[1], v.shape[0], 1, 'uint16')); w_.write_image(v[..., None].copy()); w_.close(); tik(f'DIEPTE {f}')
elif CAM == 'halte':                                                   # één beeld van de rit als variant: halte <breedte> <samples> <licht> beeld=116 naam=...
    fs_ = [int(q) for q in OPT['beeld'].split(',')]                      # meer beelden mag ook: beeld=196,206 geeft naam-196 en naam-206
    for f in fs_: naam = OPT['naam'] + (f'-{f}' if len(fs_) > 1 else ''); richten(*rit(f), dof=60 < f < 226); S.render.filepath = os.path.join(HIER, 'renders', naam + '.png'); bpy.ops.render.render(write_still=True); tik('BEELD ' + naam)
elif CAM != 'niets':
    for naam in CAM.split(','): richten(*CAMS[naam], dof=naam != 'boven'); S.render.filepath = os.path.join(HIER, 'renders', OPT.get('naam', f'{naam}-{LICHT}') + '.png'); bpy.ops.render.render(write_still=True); tik('BEELD ' + naam)
tik('KLAAR')
