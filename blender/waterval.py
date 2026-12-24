# De waterval: drie treden tussen zwerfkeien, met een bekken per trede. Het water komt uit de verhoogde tuin achter de muur en valt in de vijver.
import bpy, math
import numpy as np
from mathutils import Vector, noise
X, HALF = 1.6, .62                                                     # as van de stroom en halve breedte
TREDEN = ((10.30, .52), (11.25, 1.12), (12.20, 1.74), (13.9, 1.74))     # (y van de overloop, waterhoogte) van onder naar boven; de laatste is de bron
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def peil(y, zacht=.05):                                                # waterhoogte langs de stroom, met steile sprong bij elke overloop
    y = np.asarray(y, float); h = 0 * y; vorig = 0.
    for ly, lz in TREDEN[:3]: h = h + (lz - vorig) * ss(ly - zacht, ly + zacht, y); vorig = lz
    return h
def heuvel(x, y):                                                      # hoogte van het rotslichaam: 0 buiten het bereik
    x, y = np.asarray(x, float), np.asarray(y, float); dx = np.abs(x - X); bed = peil(y) - .20; oever_ = peil(y, .45) + .17 + .10 * np.sin(y * 3 + x * 2)
    h = bed + (oever_ - bed) * ss(HALF - .02, HALF + .22, dx); return h * (1 - ss(1.25, 3.5, dx)) * ss(9.95, 10.25, y) * (1 - ss(14.6, 18.5, y))
def dicht(x, y, r=0.): return abs(x - X) < HALF + .12 + r and 9.3 - r < y < TREDEN[-1][0] + .3 + r     # waar niets mag groeien

def bouw(S, obj, zet, LIB, water, Hs, PEIL, bezet):
    g = np.random.default_rng(77)
    def kei(x, y, z, maat, plat=1., kies=None, soort='kei'):
        o0 = LIB[soort][int(g.integers(len(LIB[soort]))) if kies is None else kies % len(LIB[soort])]; k = maat / max(o0.dimensions.x, o0.dimensions.y); o = zet(soort, x, y, k, z, helling=.12); o.scale[2] *= plat; return o
    vorig = PEIL
    for n, (ly, lz) in enumerate(TREDEN[:3]):
        for k, dx in enumerate((-.36, .10, .47)): kei(X + dx, ly + .20 + g.uniform(-.03, .03), lz - .17, g.uniform(.62, .78), .42, k + n * 3)      # overloop van platte stenen
        for dx in np.arange(-.6, .7, .24): kei(X + dx, ly + .06, vorig - .12 + g.uniform(0, .18), g.uniform(.34, .5), 1.1)                            # rotswand achter het vallende water
        for dx in (-.34, .02, .30): kei(X + dx + g.uniform(-.06, .06), ly - .30 + g.uniform(-.05, .05), vorig - .15, g.uniform(.18, .30))              # stenen waar het water op breekt
        vorig = lz
    for kant in (-1, 1):                                               # flanken: groot tegen de stroom, kleiner naar buiten
        for y in np.arange(9.75, 14.4, .42): m = g.uniform(.62, .95) if y < 12.3 else g.uniform(.42, .6); x_ = X + kant * (HALF + .30 + g.uniform(-.04, .12)); y_ = y + g.uniform(-.1, .1); kei(x_, y_, float(peil(y_, .4)) - .22, m); bezet.append((x_, y_, m * .5))
        for _ in range(16):
            y_ = g.uniform(9.9, 14.6); x_ = X + kant * g.uniform(1.4, 3.1); m = g.uniform(.3, .8); kei(x_, y_, Hs(x_, y_) - m * .22, m); bezet.append((x_, y_, m * .5))
    for y in np.arange(9.9, 13.9, .24):                                # de wanden van de bedding zelf
        for kant in (-1, 1): m = g.uniform(.34, .56); kei(X + kant * (HALF + g.uniform(.06, .20)), y, float(peil(y, .1)) - g.uniform(.05, .16), m, 1.1); kei(X + kant * (HALF + g.uniform(.22, .40)), y + .1, float(peil(y, .4)) + g.uniform(-.06, .06), m)
    # het hele rotslichaam bekleed met half ingegraven keien, met ruimte voor planten ertussen
    for y in np.arange(9.95, 15.2, .40):
        for dx in np.arange(HALF + .28, 3.3, .42):
            for kant in (-1, 1):
                x_, y_ = X + kant * (dx + g.uniform(-.13, .13)), y + g.uniform(-.14, .14)
                if y_ > 12.6 + dx * .3 and g.random() < .6 or g.random() < .10 * (dx - 1): continue
                h_ = float(heuvel(x_, y_)); m = g.uniform(.44, .82) * (1.12 - .10 * dx)
                if h_ > .05: kei(x_, y_, Hs(x_, y_) - m * .16, m, g.uniform(.8, 1.15)); bezet.append((x_, y_, .06))
    for x_ in (-.75, -.1, .6): kei(X + x_, 14.15 + g.uniform(-.1, .1), 1.62, g.uniform(.6, .85)); bezet.append((X + x_, 14.2, .4))                      # bron tussen de stenen
    for _ in range(150):
        y_ = g.uniform(10.4, 13.8); x_ = X + g.uniform(-.6, .6); zet('zwerf', x_, y_, g.uniform(.3, .8), float(peil(y_)) - .20, helling=.4)

    # stilstaand water in de bekkens
    for n in range(3):
        y0, z0 = TREDEN[n]; y1 = TREDEN[n + 1][0] + (.02 if n < 2 else 0); nx, ny = 14, 12; v = [(X + (i / nx - .5) * 2 * (HALF + .2), y0 + .02 + (y1 - y0 - .02) * j / ny, z0) for j in range(ny + 1) for i in range(nx + 1)]
        obj(f'bekken.{n}', v, [[j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i] for j in range(ny) for i in range(nx)], water)

    # vallend water: een gebogen vlies dat onderweg in strengen breekt
    m = bpy.data.materials.new('val'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = next(q for q in N if q.type == 'BSDF_PRINCIPLED'); uit = next(q for q in N if q.type == 'OUTPUT_MATERIAL')
    uv = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs['UV'], sep.inputs[0])
    def ruis_(sx, sy, det):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (sx, sy, 1); L.new(uv.outputs['UV'], mp.inputs[0]); q = N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = 1; q.inputs['Detail'].default_value = det; q.inputs['Roughness'].default_value = .62; L.new(mp.outputs[0], q.inputs['Vector']); return q.outputs[0]
    def reken(op, a, b):
        q = N.new('ShaderNodeMath'); q.operation = op
        for e, w in zip(q.inputs, (a, b)): L.new(w, e) if not isinstance(w, (int, float)) else setattr(e, 'default_value', w)
        return q.outputs[0]
    fijn, grof = ruis_(58, 3.2, 6), ruis_(7, 1.5, 3); mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .47; mr.inputs['From Max'].default_value = .70
    L.new(reken('ADD', reken('ADD', reken('MULTIPLY', fijn, .48), reken('MULTIPLY', grof, .60)), reken('MULTIPLY', reken('SUBTRACT', sep.outputs[1], .45), .30)), mr.inputs[0])
    p.inputs['Base Color'].default_value = (.86, .92, .94, 1); p.inputs['Roughness'].default_value = .22; p.inputs['IOR'].default_value = 1.33; p.inputs['Transmission Weight'].default_value = .35
    tl = N.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value = (.85, .92, .95, 1); mw = N.new('ShaderNodeMixShader'); mw.inputs[0].default_value = .35; L.new(p.outputs[0], mw.inputs[1]); L.new(tl.outputs[0], mw.inputs[2])
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .06; tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.93, .97, .96, 1); mg = N.new('ShaderNodeMixShader'); mg.inputs[0].default_value = .14; L.new(tr.outputs[0], mg.inputs[1]); L.new(gl.outputs[0], mg.inputs[2])
    ms = N.new('ShaderNodeMixShader'); L.new(mr.outputs[0], ms.inputs[0]); L.new(mg.outputs[0], ms.inputs[1]); L.new(mw.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], uit.inputs['Surface']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .02; L.new(fijn, bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal'])
    vorig = PEIL; druppels = []
    for n, (ly, lz) in enumerate(TREDEN[:3]):
        for laag in range(2):                                          # twee vliezen achter elkaar geven diepte
            nx, nt = 90, 44; br = HALF * (1.45 - .25 * laag); v, uvs = [], []
            for j in range(nt + 1):
                t = j / nt; loop = min(1, t / .22); val_ = max(0, (t - .22) / .78)
                for i in range(nx + 1):
                    a = i / nx - .5; r1 = noise.noise(Vector((a * 5.5, n * 5 + laag * 3, 0))) * 1.8; r2 = noise.noise(Vector((a * 26, t * 1.6, n * 7 + laag))); y = ly + .20 - .24 * loop - (.20 + .10 * r1 + .05 * laag) * math.sqrt(val_) * val_ ** .3; z = lz + .012 - .02 * loop + .030 * noise.noise(Vector((a * 5, n * 3, 1))) * (1 - val_) - (lz - vorig + .03) * val_ ** 1.7
                    v.append((X + a * br * (1 - .16 * val_ + .10 * noise.noise(Vector((t * 3, n, laag + (a > 0) * 5)))) + r2 * .04 * val_, y + r2 * .035 * val_, z)); uvs.append((i / nx + n * .37 + laag * .5, t))
            f = [[j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i] for j in range(nt) for i in range(nx)]; o = obj(f'val.{n}.{laag}', v, f, m); me = o.data; lg = me.uv_layers.new(name='UV')
            idx = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', idx); lg.data.foreach_set('uv', np.array(uvs, np.float32)[idx].ravel())
        for _ in range(4200): w = abs(g.normal()) * .20; druppels.append((X + g.uniform(-.5, .5) * HALF * 1.5, ly - .24 + g.normal() * .13, vorig + .008 + w * g.random(), g.uniform(.0012, .0042)))
        vorig = lz
    # spatten en schuim aan de voet
    wit = bpy.data.materials.new('schuim'); wit.use_nodes = True; q = next(e for e in wit.node_tree.nodes if e.type == 'BSDF_PRINCIPLED'); q.inputs['Base Color'].default_value = (.88, .93, .95, 1); q.inputs['Roughness'].default_value = .15; q.inputs['Transmission Weight'].default_value = .55; q.inputs['IOR'].default_value = 1.33
    oct_ = np.array([[1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float); of = np.array([[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [1, 0, 5], [2, 1, 5], [3, 2, 5], [0, 3, 5]]); D = np.array(druppels); vv = (oct_[None] * D[:, 3:4, None] + D[:, None, :3]).reshape(-1, 3); obj('spatten', vv, (of[None] + np.arange(len(D))[:, None, None] * 6).reshape(-1, 3), wit)
    for z, ly, n in ((PEIL, TREDEN[0][0], 2600), (TREDEN[0][1], TREDEN[1][0], 1500), (TREDEN[1][1], TREDEN[2][0], 1500)):               # schuimbelletjes die van de voet wegdrijven
        r = np.abs(g.normal(size=n)) * (.42 if z < 0 else .2); a = g.uniform(-math.pi, 0, n); P = np.c_[X + np.cos(a) * r * 1.5, ly - .28 + np.sin(a) * r, np.full(n, z + .001)]; s = g.uniform(.003, .010, n) * np.exp(-r * 1.2); obj(f'schuim.{ly}', (oct_[None] * [1, 1, .45] * s[:, None, None] + P[:, None]).reshape(-1, 3), (of[None] + np.arange(n)[:, None, None] * 6).reshape(-1, 3), wit)
