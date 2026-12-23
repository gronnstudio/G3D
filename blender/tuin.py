# GRØNN Studio, G3D: de tuin op een plint in doorsnede.
# Draaien:  blender -b --factory-startup -t 4 -P blender/tuin.py
# Maakt:    blender/uit/hard.glb, blender/uit/planten.glb, public/model/tuin.json en blender/tuin.blend
#
# Alle maten in meters. Ik reken in het assenstelsel van de browser: x rechts, y omhoog, z naar de kijker.
# Blender krijgt (x, -z, y); de GLB-exporter draait dat weer terug.
import bpy, bmesh, math, json, os, sys
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HIER)
UIT = os.path.join(HIER, 'uit'); MODEL = os.path.join(ROOT, 'public', 'model')
os.makedirs(UIT, exist_ok=True); os.makedirs(MODEL, exist_ok=True)
rng = np.random.default_rng(2026)
bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene

# ------------------------------------------------------------------ maten
X0, X1, Z0, Z1 = -7.0, 7.0, -4.5, 4.5      # de plint: 14 x 9 m
BODEM = -2.05                              # onderkant van de doorsnede
BOVEN = .68                                # hoogte van het bovenste terras
PEIL = -.09                                # waterpeil, overal en altijd gelijk
PX, PZ = 2.3, Z1                           # hart van de vijver, precies op de snede
LAGEN = [('grind', .10), ('folie', .035), ('vlies', .04), ('zand', .10)]   # van water naar grond
DIK = sum(d for _, d in LAGEN)
TRAP = (-2.05, -.75)                       # opening in de muur

def ss(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def muurlijn(x): return -1.0 + .38 * np.sin(np.asarray(x, float) * .45 + .5)
def vijverstraal(a):                       # onregelmatig, geen cirkel
    return 1 + .085 * np.sin(2 * a + .6) + .06 * np.sin(3 * a + 2.4) + .03 * np.sin(5 * a)
def vijver_d(x, z):                        # 1 in het hart, 0 op de oever, negatief op het land
    u, v = (np.asarray(x, float) - PX) / 3.15, (np.asarray(z, float) - PZ) / 2.75
    return 1 - np.hypot(u, v) / vijverstraal(np.arctan2(v, u))
def diepte(d):                             # plantenplateau op 32 cm, hart op 112 cm
    return -(ss(0, .10, d) * .32 + ss(.20, .52, d) * .80)
def land(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    golf = .025 * np.sin(x * 1.1 + z * .8) + .018 * np.sin(z * 1.9 - x * .6)
    boven = 1 - ss(-.16, .06, z - muurlijn(x))
    return golf * ss(0, .25, np.abs(vijver_d(x, z))) + boven * BOVEN
def H(x, z):
    d = vijver_d(x, z); return np.where(d > 0, diepte(d), land(x, z))
def Hs(x, z): return float(H(x, z))

# ------------------------------------------------------------------ meshes
MAT = {}
def mat(naam, kleur=(.5, .5, .5), ruw=.8):
    if naam not in MAT:
        m = bpy.data.materials.new(naam); m.use_nodes = True
        p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        p.inputs['Base Color'].default_value = (*kleur, 1); p.inputs['Roughness'].default_value = ruw
        MAT[naam] = m
    return MAT[naam]
def bl(v): v = np.asarray(v, float); return np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)

def maak(naam, v, f, kleur=None, normaal=None, anker=None, uv=None, glad=True, m=None, link=True):
    """v en normaal in browserassen; f is een lijst van drie- of vierhoeken."""
    me = bpy.data.meshes.new(naam); me.from_pydata(bl(v).tolist(), [], [list(map(int, q)) for q in f]); me.update()
    me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), glad))
    if kleur is not None:
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.asarray(kleur, np.float32).ravel())
    if anker is not None:
        a = me.attributes.new('_ANKER', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', (np.asarray(anker) / 8).astype(np.float32).ravel())
    if uv is not None:
        l = me.uv_layers.new(name='UVMap'); idx = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', idx)
        l.data.foreach_set('uv', np.asarray(uv, np.float32)[idx].ravel())
    me.materials.append(m or mat(naam.split('.')[0]))
    if normaal is not None:
        n = bl(normaal); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; me.normals_split_custom_set_from_vertices(n.tolist())
    o = bpy.data.objects.new(naam, me)
    if link: SC.collection.objects.link(o)
    return o

def rooster(nx, ny, om=False):
    i, j = np.meshgrid(np.arange(nx), np.arange(ny), indexing='ij'); b = (i * (ny + 1) + j).ravel()
    q = np.stack([b, b + 1, b + ny + 2, b + ny + 1], 1); return q[:, ::-1] if om else q

class Bouw:                                # verzamelt losse blokken tot één mesh
    def __init__(s): s.v, s.f, s.n = [], [], 0
    def blok(s, c, m, rot=0., bev=.012, kantel=0., ruis=0.):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for q in bm.verts: q.co = (q.co.x * m[0], q.co.y * m[1], q.co.z * m[2])
        if bev: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bev, min(m) * .3), segments=1, affect='EDGES')
        v = np.array([q.co[:] for q in bm.verts]); bm.verts.index_update()
        if ruis: v += rng.normal(size=v.shape) * ruis
        ck, sk = math.cos(kantel), math.sin(kantel); y, z = v[:, 1] * ck - v[:, 2] * sk, v[:, 1] * sk + v[:, 2] * ck
        cr, sr = math.cos(rot), math.sin(rot); x2, z2 = v[:, 0] * cr + z * sr, -v[:, 0] * sr + z * cr
        s.v.append(np.stack([x2 + c[0], y + c[1], z2 + c[2]], 1)); s.f += [[q.index + s.n for q in g.verts] for g in bm.faces]; s.n += len(v); bm.free()
    def balk(s, a, b, d):                  # staaf tussen twee punten
        a, b = np.array(a, float), np.array(b, float); r = b - a; L = np.linalg.norm(r); r /= L
        h = np.array([0, 1, 0.]) if abs(r[1]) < .9 else np.array([1, 0, 0.]); u = np.cross(r, h); u /= np.linalg.norm(u); w = np.cross(r, u)
        k = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]]) * d / 2
        v = np.array([p + q[0] * u + q[1] * w for p in (a, b) for q in k]); s.v.append(v)
        s.f += [[i + s.n for i in q] for q in ([0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0])]; s.n += 8
    def draai(s, c, prof, seg=14):         # gedraaid profiel [(straal, hoogte)], voor potten
        w = np.linspace(0, 2 * np.pi, seg, endpoint=False); k = len(prof)
        v = np.array([[c[0] + r * math.cos(t), c[1] + h, c[2] + r * math.sin(t)] for r, h in prof for t in w]); s.v.append(v)
        s.f += [[s.n + i * seg + j, s.n + (i + 1) * seg + j, s.n + (i + 1) * seg + (j + 1) % seg, s.n + i * seg + (j + 1) % seg] for i in range(k - 1) for j in range(seg)]; s.n += len(v)
    def klaar(s, naam, glad=False): return maak(naam, np.concatenate(s.v), s.f, glad=glad)

HARD = []
# ------------------------------------------------------------------ grond
nx, nz = 336, 216
xs, zs = np.linspace(X0, X1, nx + 1), np.linspace(Z0, Z1, nz + 1); XX, ZZ = np.meshgrid(xs, zs, indexing='ij')
D = vijver_d(XX, ZZ); YY = H(XX, ZZ) - DIK * ss(0, .07, D)
HARD.append(maak('grond', np.stack([XX, YY, ZZ], -1).reshape(-1, 3), rooster(nx, nz)))
def wand(naam, lijn, hoogte, normaal):
    n = len(lijn); rijen = 22; t = np.linspace(0, 1, rijen + 1) ** 1.3
    v = np.concatenate([np.c_[lijn[:, 0], hoogte * (1 - q) + BODEM * q, lijn[:, 1]] for q in t])
    f = [[r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i] for r in range(rijen) for i in range(n - 1)]
    return maak(naam, v, f, normaal=np.tile(normaal, (len(v), 1)))
HARD += [wand('snede.voor', np.c_[xs, np.full(nx + 1, Z1)][::-1], YY[:, -1][::-1], (0, 0, 1)),
         wand('snede.achter', np.c_[xs, np.full(nx + 1, Z0)], YY[:, 0], (0, 0, -1)),
         wand('snede.links', np.c_[np.full(nz + 1, X0), zs][::-1], YY[0][::-1], (-1, 0, 0)),
         wand('snede.rechts', np.c_[np.full(nz + 1, X1), zs], YY[-1], (1, 0, 0))]

# ------------------------------------------------------------------ de vijver als lade: elke laag een eigen schil
na, nr = 120, 56
hoek = np.linspace(np.pi, 2 * np.pi, na + 1); rho = np.linspace(0, 1, nr + 1)
A, Rr = np.meshgrid(hoek, rho, indexing='ij'); rad = Rr * vijverstraal(np.arctan2(np.sin(A), np.cos(A)))
VX, VZ = PX + np.cos(A) * rad * 3.15, PZ + np.sin(A) * rad * 2.75; VD = 1 - Rr
rand = ss(0, .07, VD)
def schil(naam, boven, onder):
    n = VX.size; v = np.r_[np.stack([VX, boven, VZ], -1).reshape(-1, 3), np.stack([VX, onder, VZ], -1).reshape(-1, 3)]
    q = rooster(na, nr); f = np.r_[q[:, ::-1], q + n].tolist(); w = nr + 1
    # voorkant: van de linkeroever naar het hart en door naar de rechteroever
    lijn = [k for k in range(nr, -1, -1)] + [na * w + k for k in range(1, nr + 1)]; m = len(v)
    voor = np.r_[v[lijn], v[[k + n for k in lijn]]]; v = np.r_[v, voor]; L = len(lijn)
    f += [[m + L + i, m + L + i + 1, m + i + 1, m + i] for i in range(L - 1)]
    nm = np.r_[np.zeros((2 * n, 3)), np.tile([0, 0, 1.], (2 * L, 1))]
    for k, s in ((boven, 1), (onder, -1)):
        gx = np.stack([np.gradient(VX, axis=0), np.gradient(k, axis=0), np.gradient(VZ, axis=0)], -1); gr = np.stack([np.gradient(VX, axis=1), np.gradient(k, axis=1), np.gradient(VZ, axis=1)], -1)
        c = np.cross(gx, gr); c *= np.sign(c[..., 1:2] + 1e-9) * s; c /= np.linalg.norm(c, axis=-1, keepdims=True) + 1e-9; c[np.abs(c).sum(-1) < .1] = [0, s, 0]
        nm[(0 if s > 0 else n):(n if s > 0 else 2 * n)] = c.reshape(-1, 3)
    return maak(naam, v, f, normaal=nm)
BED = diepte(VD); hier = BED.copy(); SCHILLEN = []
for naam, d in LAGEN: SCHILLEN.append(schil('laag_' + naam, hier, hier - d * rand)); hier = hier - d * rand
WB = np.minimum(BED + .004, PEIL); SCHILLEN.append(schil('water', np.full_like(BED, PEIL), WB))

# ------------------------------------------------------------------ keien: bol, afgevlakt met willekeurige snijvlakken
def keivorm(naam, delen=3, snijden=15):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=delen, radius=1); v = np.array([q.co[:] for q in bm.verts]); bm.verts.index_update()
    f = [[q.index for q in g.verts] for g in bm.faces]; bm.free()
    for _ in range(snijden):
        n = rng.normal(size=3); n /= np.linalg.norm(n); t = rng.uniform(.62, .9); h = v @ n; v -= np.outer(np.maximum(h - t, 0) * .9, n)
    fr = rng.uniform(2, 5, (4, 3)); ph = rng.uniform(0, 6, 4)
    for q in range(4): v *= (1 + .02 * np.sin(v @ fr[q] * (1 + q * .6) + ph[q]))[:, None]
    v *= [1, rng.uniform(.58, .78), rng.uniform(.7, .95)]; v /= np.abs(v[:, 0]).max() * 2; v[:, 1] -= v[:, 1].min()
    return maak(naam, v, [q[::-1] for q in f], link=False)     # breedte 1 m, onderkant op 0
KEI = [keivorm(f'kei.{i}') for i in range(6)]
GRINDJE = [keivorm(f'kiezel.{i}', 1, 5) for i in range(3)]
PLAATS = {}                                # soort -> rijen [x, y, z, draai, schaal, vertraging, kantel]
def zet(soort, x, z, s, y=None, rot=None, wacht=0., kantel=0.):
    PLAATS.setdefault(soort, []).append([x, Hs(x, z) if y is None else y, z, rng.uniform(0, 6.283) if rot is None else rot, s, wacht, kantel])
def vrij_vlonder(x, z): return not (-4.75 < x < -.35 and 1.75 < z)
for k, a in enumerate(np.linspace(np.pi + .02, 2 * np.pi - .02, 23)):      # oever
    r = vijverstraal(math.atan2(math.sin(a), math.cos(a))); x, z = PX + math.cos(a) * 3.15 * r * 1.05, PZ + math.sin(a) * 2.75 * r * 1.05
    b = [.62, .36, .5, .3, .78, .42, .33][k % 7] * rng.uniform(.88, 1.12)
    if vrij_vlonder(x, z - .1) and z < Z1 - .25: zet(f'kei.{k % 6}', x, z, b, y=float(land(x, z)) - .11 * b - .03)
for x, z, b in [(5.9, 2.75, .8), (6.3, 3.3, .5), (.35, 1.2, .55), (-5.7, -.35, .55), (4.6, -.35, .5), (6.35, -.2, .7), (-3.4, -.55, .42)]:
    zet(f'kei.{int(rng.integers(6))}', x, z, b, y=Hs(x, z) - .12 * b)
# Maasgrind in de doorsnede: rolkeien die voor de helft uit de wand steken
for k in range(760):
    diep = rng.random() < .9; y = rng.uniform(BODEM + .05, -1.50) if diep else rng.uniform(-1.4, -.3); s = rng.uniform(.045, .15) if diep else rng.uniform(.02, .05)
    zijde = rng.random()
    if zijde < .5: x, z, r = rng.uniform(X0, X1), Z1, 0.
    elif zijde < .75: x, z, r = X0, rng.uniform(Z0, Z1), math.pi / 2
    else: x, z, r = X1, rng.uniform(Z0, Z1), math.pi / 2
    if zijde < .5 and y > Hs(x, Z1) - DIK - .1: continue
    zet(f'kiezel.{int(rng.integers(3))}', x, z, s, y=y, rot=r + rng.uniform(-.3, .3))
for k in range(420):                       # los grind op de oever
    a = rng.uniform(np.pi, 2 * np.pi); r = vijverstraal(math.atan2(math.sin(a), math.cos(a))) * rng.uniform(1.0, 1.13)
    x, z = PX + math.cos(a) * 3.15 * r, PZ + math.sin(a) * 2.75 * r
    if vrij_vlonder(x, z) and z < Z1 - .06: zet(f'kiezel.{int(rng.integers(3))}', x, z, rng.uniform(.03, .1), y=float(land(x, z)) - .012)

# ------------------------------------------------------------------ mergelmuur en trap
m = Bouw()
for laag in range(4):
    h = .185; x = X0 + .02 + (laag % 2) * .2
    while x < X1 - .05:
        L = min(rng.uniform(.34, .66), X1 - .02 - x)
        if L < .12: break
        if not (x + L > TRAP[0] and x < TRAP[1]):
            c = x + L / 2; r = -math.atan(.38 * .45 * math.cos(c * .45 + .5)); m.blok((c, laag * h + h / 2 - .01, float(muurlijn(c)) + .02 + rng.uniform(-.012, .012)), (L - .008, h - .007, .27), r, .014, 0, .0022)
        x += L
mz = float(muurlijn(-1.4))
for t in range(4): m.blok((-1.4, .17 * (t + .5) + .0, mz + .62 - t * .28), (1.26, .17, .42), rng.uniform(-.01, .01), .016, 0, .002)
HARD.append(m.klaar('mergel'))

# ------------------------------------------------------------------ vlonder van eiken, in de doorsnede zie je de onderbouw
m = Bouw(); x = -4.6
while x < -.45: m.blok((x + .07, .135, (1.95 + Z1) / 2 + rng.uniform(-.012, 0)), (.134, .03, Z1 - 1.95), 0, .005); x += .142
for z in (2.1, 2.9, 3.7, Z1 - .05): m.blok((-2.55, .08, z), (4.1, .075, .06), 0, .004)
for x in (-4.4, -2.9, -1.45):
    for z in (2.1, Z1 - .05): m.blok((x, -.16, z), (.09, .42, .09), 0, .004)
# werkbank en gereedschap
wx, wz, wy = 1.0, -3.75, BOVEN
for q in range(4): m.blok((wx, wy + .86, wz - .24 + q * .16), (1.75, .045, .15), 0, .006)
for a in (-.78, .78):
    for b in (-.22, .22): m.blok((wx + a, wy + .43, wz + b), (.075, .86, .075), 0, .005)
m.blok((wx, wy + .25, wz), (1.55, .03, .5), 0, .004); m.blok((wx, wy + 1.35, wz - .3), (1.75, .15, .03), 0, .004)
for a in (-.8, .8): m.blok((wx + a, wy + 1.1, wz - .3), (.05, .62, .04), 0, .004)
m.balk((2.12, wy + .02, wz + .22), (2.0, wy + 1.15, wz - .2), .032); HARD.append(m.klaar('eik'))
m = Bouw(); m.blok((2.125, wy + .13, wz + .24), (.19, .3, .02), 0, .004, -.35)
# ------------------------------------------------------------------ kas
KX0, KX1, KZ0, KZ1 = -6.45, -3.75, -3.95, -1.95; KY = BOVEN + .36; GOOT = BOVEN + 1.62; NOK = BOVEN + 2.32; KZ = (KZ0 + KZ1) / 2
for x in np.linspace(KX0, KX1, 7):
    for z in (KZ0, KZ1): m.balk((x, KY, z), (x, GOOT, z), .032); m.balk((x, GOOT, z), (x, NOK, KZ), .028)
for z in (KZ0, KZ1):
    m.balk((KX0, GOOT, z), (KX1, GOOT, z), .045); m.balk((KX0, KY, z), (KX1, KY, z), .04)
    m.balk((KX0, (GOOT + NOK) / 2, (z + KZ) / 2), (KX1, (GOOT + NOK) / 2, (z + KZ) / 2), .02); m.balk((KX0, KY + .72, z), (KX1, KY + .72, z), .02)
m.balk((KX0 - .03, NOK, KZ), (KX1 + .03, NOK, KZ), .05)
for x in (KX0, KX1):
    m.balk((x, GOOT, KZ0), (x, GOOT, KZ1), .03)
    for z in (KZ - .42, KZ + .42): m.balk((x, KY if x == KX0 else BOVEN + .04, z), (x, GOOT + .42, z), .035)
    m.balk((x, KY + .72, KZ0), (x, KY + .72, KZ1), .02)
# ------------------------------------------------------------------ fotopanelen: hier staat echt werk
PANELEN = [(3.35, -3.05, .10), (4.75, -3.2, -.02), (6.12, -3.05, -.16)]; PB, PH, PY = 1.2, 1.5, BOVEN + .5
for x, z, r in PANELEN:
    u = np.array([math.cos(r), 0, -math.sin(r)]); c = np.array([x, 0, z])
    for s in (-1, 1): m.balk(c + u * s * (PB / 2 + .02) + [0, BOVEN - .05, 0], c + u * s * (PB / 2 + .02) + [0, PY + PH + .03, 0], .035)
    for y in (PY - .02, PY + PH + .02): m.balk(c - u * PB / 2 + [0, y, 0], c + u * PB / 2 + [0, y, 0], .035)
    m.blok((x - math.sin(r) * .012, PY + PH / 2, z - math.cos(r) * .012), (PB, PH, .014), r, 0)
# ------------------------------------------------------------------ lampen langs de route
LAMPEN = [(-.62, 1.55), (-2.35, .55), (-2.35, -1.75), (-3.35, -1.65), (2.55, -2.75), (-5.0, 1.55), (5.75, .95)]
for x, z in LAMPEN:
    y = Hs(x, z); m.balk((x, y - .05, z), (x, y + .46, z), .035); m.blok((x, y + .53, z), (.11, .015, .11), 0, .002)
HARD.append(m.klaar('staal'))
l = Bouw(); [l.blok((x, Hs(x, z) + .49, z), (.06, .06, .06), 0, .004) for x, z in LAMPEN]; HARD.append(l.klaar('lamp'))
for i, (x, z, r) in enumerate(PANELEN):
    c, s = math.cos(r), math.sin(r); v = [[x + a * c + .006 * s, PY + b, z - a * s + .006 * c] for a, b in ((-PB / 2, 0), (PB / 2, 0), (PB / 2, PH), (-PB / 2, PH))]
    maak(f'foto.{i}', v, [[0, 1, 2, 3]], uv=[(0, 0), (1, 0), (1, 1), (0, 1)], glad=False)
v, f = [], []
def ruit(*p): f.append([len(v) + i for i in range(len(p))]); v.extend(p)
for z in (KZ0, KZ1): ruit((KX0, KY, z), (KX1, KY, z), (KX1, GOOT, z), (KX0, GOOT, z)); ruit((KX0, GOOT, z), (KX1, GOOT, z), (KX1, NOK, KZ), (KX0, NOK, KZ))
for x in (KX0, KX1): ruit((x, KY, KZ0), (x, KY, KZ1), (x, GOOT, KZ1), (x, NOK, KZ), (x, GOOT, KZ0))
maak('glas', v, f, glad=False)
# mergel voet van de kas, tafel en potten
m = Bouw()
for a, b in (((KX0, KZ0), (KX1, KZ0)), ((KX0, KZ1), (KX1, KZ1)), ((KX0, KZ0), (KX0, KZ1)), ((KX1, KZ0), (KX1, KZ - .42)), ((KX1, KZ + .42), (KX1, KZ1))):
    L = math.dist(a, b); n = max(1, round(L / .45)); r = 0 if a[1] == b[1] else math.pi / 2
    for laag in range(2):
        for q in range(n): t = (q + .5) / n; m.blok((a[0] + (b[0] - a[0]) * t, BOVEN + .09 + laag * .18, a[1] + (b[1] - a[1]) * t), (L / n - .006, .175, .15), r, .01, 0, .0015)
HARD.append(m.klaar('mergel.kas'))
m = Bouw(); m.blok((-5.35, BOVEN + .82, KZ0 + .32), (2.0, .04, .5), 0, .004); m.blok((-5.35, BOVEN + .82, KZ1 - .32), (2.0, .04, .5), 0, .004)
for x in (-6.25, -4.45):
    for z in (KZ0 + .12, KZ0 + .52, KZ1 - .12, KZ1 - .52): m.balk((x, BOVEN, z), (x, BOVEN + .82, z), .045)
HARD.append(m.klaar('eik.kas'))
m = Bouw(); POT = [(.0, .0), (.052, 0), (.075, .13), (.085, .13), (.085, .16), (.07, .16), (.066, .125), (.0, .125)]; POTTEN = []
for q in range(9): POTTEN += [(-6.2 + q * .215, BOVEN + .84, KZ1 - .32 + rng.uniform(-.1, .1), rng.uniform(.8, 1.15)), (-6.2 + q * .215, BOVEN + .84, KZ0 + .32 + rng.uniform(-.1, .1), rng.uniform(.8, 1.15))]
POTTEN += [(.35, wy + .885, wz - .1, 1.2), (.62, wy + .885, wz + .06, .9), (1.55, wy + .885, wz - .08, 1.35), (.5, wy + .27, wz, 1.5), (.85, wy + .27, wz + .05, 1.3), (-3.3, BOVEN, -3.6, 2.6), (-2.75, BOVEN, -3.85, 1.9)]
for x, y, z, s in POTTEN: m.draai((x, y, z), [(a * s, b * s) for a, b in POT])
HARD.append(m.klaar('terracotta', True))
# vijf stapstenen: de vijf stappen van de werkwijze
STAP = [(-1.32, 1.28), (-1.5, .42), (-1.42, -2.05), (-2.25, -2.55), (-3.1, -2.95)]; v, f = [], []
for i, (x, z) in enumerate(STAP):
    n = 11; w = np.sort(np.arange(n) / n * 6.283 + rng.uniform(-.16, .16, n)); r = rng.uniform(.86, 1.08, n); y = Hs(x, z); b0 = len(v)
    for schaal, h in ((1., -.05), (1., .03), (.93, .048), (.0, .05)): v += [(x + math.cos(a) * q * .43 * schaal, y + h, z + math.sin(a) * q * .33 * schaal) for a, q in zip(w, r)]
    f += [[b0 + k * n + j, b0 + (k + 1) * n + j, b0 + (k + 1) * n + (j + 1) % n, b0 + k * n + (j + 1) % n] for k in range(3) for j in range(n)]
HARD.append(maak('stap', v, f, glad=False))

# ================================================================== planten
# Elk hoekpunt draagt: kleur r = schaduw binnen de plant, g = tintverschil, b = deel (0 blad, .5 stengel, 1 bloem), a = meebewegen.
# Het anker is het punt waar het blad of de bloem vastzit: daarheen krimpt het bij groei, bladval en knop.
class Plant:
    def __init__(s): s.d = [[], [], [], [], []]; s.n = 0
    def erbij(s, v, n, c, a, f): [l.append(q) for l, q in zip(s.d, (v, n, c, a, f + s.n))]; s.n += len(v)
    def halm(s, p, richting, L, uit, br, deel=0., seg=4, boog=2., zak=.25, donker=.35, wind=1., anker=None, tip=.08):
        """bladeren en stengels: gebogen linten. Geeft de toppen terug."""
        n = len(p); L = np.broadcast_to(L, n).astype(float); uit = np.broadcast_to(uit, n).astype(float); br = np.broadcast_to(br, n).astype(float)
        t = np.linspace(0, 1, seg + 1); d = np.c_[np.cos(richting), np.zeros(n), np.sin(richting)]; zij = np.c_[-np.sin(richting), np.zeros(n), np.cos(richting)]
        r = uit[:, None] * t ** boog; h = L[:, None] * (t - zak * np.minimum(1.5, uit / L)[:, None] * t ** 3); as_ = p[:, None] + d[:, None] * r[..., None]; as_[..., 1] += h
        w = br[:, None] * (1 - (1 - tip) * t ** 1.7) * (.55 + .45 * np.minimum(1, t * 4)); lk, rk = as_ - zij[:, None] * w[..., None], as_ + zij[:, None] * w[..., None]
        v = np.stack([lk, rk], 2).reshape(-1, 3); k = np.arange(seg); b = (np.arange(n)[:, None] * (seg + 1) * 2 + k * 2).ravel()
        f = np.r_[np.c_[b, b + 1, b + 3], np.c_[b, b + 3, b + 2]]; T = np.tile(np.repeat(t, 2), n)
        nm = np.repeat(d * .55 + [0, .75, 0], (seg + 1) * 2, 0) + np.tile(np.array([[-1.], [1.]]), (n * (seg + 1), 1)) * np.repeat(zij, (seg + 1) * 2, 0) * .35
        tint = np.repeat(rng.random(n), (seg + 1) * 2); c = np.c_[donker + (1 - donker) * T ** .8, tint, np.full(len(v), deel), wind * T ** 1.6]
        s.erbij(v, nm, c, np.repeat(p if anker is None else anker, (seg + 1) * 2, 0), f); return as_[:, -1]
    def blad(s, c, groot, normaal, deel=0., smal=.5, wild=.4, anker=None, schaduw=None, wind=.6, vorm=None, om=None):
        """los blad of bloemblad: een licht gevouwen ruit"""
        n = len(c); nm = normaal + rng.normal(size=(n, 3)) * wild; nm /= np.linalg.norm(nm, axis=1, keepdims=True) + 1e-9
        t = np.cross(nm, rng.normal(size=(n, 3))) if om is None else om - nm * (om * nm).sum(1, keepdims=True); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; u = np.cross(nm, t)
        g = (np.broadcast_to(groot, n) * rng.uniform(.75, 1.25, n))[:, None]
        v = np.stack([c - t * g, c - u * g * smal + nm * g * .16, c + t * g, c + u * g * smal + nm * g * .16], 1).reshape(-1, 3); i = np.arange(n)[:, None] * 4
        f = np.r_[i + [0, 1, 2], i + [0, 2, 3]]; sh = np.ones(n) if schaduw is None else schaduw
        zacht = normaal * .8 + nm * .35; C = np.c_[sh, rng.random(n), np.full(n, deel), np.broadcast_to(wind, n)]
        s.erbij(v, np.repeat(zacht, 4, 0), np.repeat(C, 4, 0), np.repeat(c - t * g if anker is None else anker, 4, 0), f)
    def bol(s, n, r, h, groot, deel=0., smal=.6, onder=.0, wild=.5, wind=.35):
        """volle bladmassa als halve bol, met donkere kern"""
        w = rng.uniform(0, 6.283, n); y = rng.uniform(onder, 1, n); q = np.sqrt(np.maximum(0, 1 - y * y)); laag = rng.uniform(.62, 1, n) ** .6
        nm = np.c_[np.cos(w) * q, y, np.sin(w) * q]; c = nm * laag[:, None] * [r, h, r]
        s.blad(c, groot, nm + [0, .35, 0], deel, smal, wild, anker=c * .25, schaduw=np.clip((laag - .6) * 2.0 + .1 + y * .3, .16, 1), wind=wind * y)
    def buis(s, a, b, ra, rb, z=6, schaduw=1., wind=(0, 0), tint=None):
        d = b - a; d = d / (np.linalg.norm(d) + 1e-9); h = np.array([.3, .1, .95]); u = np.cross(d, h); u /= np.linalg.norm(u); w = np.cross(d, u)
        k = np.linspace(0, 6.283, z, endpoint=False); ring = np.cos(k)[:, None] * u + np.sin(k)[:, None] * w; v = np.r_[a + ring * ra, b + ring * rb]; i = np.arange(z); j = (i + 1) % z
        f = np.r_[np.c_[i, i + z, j + z], np.c_[i, j + z, j]]; c = np.c_[np.broadcast_to(schaduw, 2 * z), rng.random(2 * z) if tint is None else np.full(2 * z, tint), np.full(2 * z, .5), np.r_[np.full(z, wind[0]), np.full(z, wind[1])]]
        s.erbij(v, np.r_[ring, ring], c, np.repeat(np.array([[a[0] * .0, 0, a[2] * .0]]), 2 * z, 0), f)
    def klaar(s, naam):
        v, n, c, a, f = (np.concatenate(q) for q in s.d); return maak(naam, v, f, kleur=c, normaal=n, anker=a, link=False)
def rondom(n, r): w = rng.uniform(0, 6.283, n); q = r * np.sqrt(rng.random(n)); return np.c_[np.cos(w) * q, np.zeros(n), np.sin(w) * q], w + rng.uniform(-.6, .6, n)
OP = np.array([0, 1., 0])
def op(n): return np.tile(OP, (n, 1))

def molinia(p):                            # pijpenstrootje: lage pol, hoge goudgele aren
    q, w = rondom(105, .07); p.halm(q, w, rng.uniform(.4, .75, 105), rng.uniform(.12, .48, 105), .0042, seg=4)
    q, w = rondom(30, .05); t = p.halm(q, w, rng.uniform(1.0, 1.45, 30), rng.uniform(.1, .42, 30), .0022, .5, seg=4, zak=.12, tip=.5)
    for k in range(11): c = t - np.c_[np.cos(w) * k * .011, np.full(30, k * .027), np.sin(w) * k * .011] + rng.normal(size=(30, 3)) * .013; p.blad(c, .017, op(30) * .5, 1., .28, .7, anker=t - [0, .2, 0], wind=1., om=op(30))
def salvia(p):                             # Salvia nemorosa 'Caradonna'
    p.bol(150, .23, .3, .036, smal=.42); n = 24; q, w = rondom(n, .12); t = p.halm(q, w, rng.uniform(.5, .72, n), rng.uniform(.06, .22, n), .0035, .5, seg=3, zak=.05, tip=.6)
    for k in range(13): h = k / 13; c = t - np.c_[np.cos(w) * h * .05, np.full(n, h * .27), np.sin(w) * h * .05] + rng.normal(size=(n, 3)) * [.011, .006, .011] * (.4 + h); p.blad(c, .015, op(n) * .5, 1., .7, .8, anker=c * 1., wind=.8)
def echinacea(p):                          # Echinacea purpurea
    p.bol(75, .2, .34, .058, smal=.38); n = 12; q, w = rondom(n, .11); t = p.halm(q, w, rng.uniform(.68, .95, n), rng.uniform(.05, .25, n), .0045, .5, seg=3, zak=.05, tip=.8)
    for k in range(12): a = k / 12 * 6.283; r = np.c_[np.full(n, math.cos(a)), np.full(n, -.38), np.full(n, math.sin(a))]; p.blad(t + r * .036, .031, np.tile([math.cos(a) * .4, 1., math.sin(a) * .4], (n, 1)), 1., .34, .1, anker=t, wind=.8, om=r)
    for k in range(16): a = k * 2.4; r = .019 * math.sqrt(k / 16); c = t + [math.cos(a) * r, .016 - r * .45, math.sin(a) * r]; p.blad(c, .0085, op(n), .8, .8, .5, anker=t, wind=.8)
def achillea(p):                           # Achillea filipendulina: platte gele schermen
    p.bol(150, .24, .36, .042, smal=.2, wild=.8); n = 12; q, w = rondom(n, .12); t = p.halm(q, w, rng.uniform(.75, 1.0, n), rng.uniform(.05, .28, n), .004, .5, seg=3, zak=.05, tip=.8)
    for k in range(26): a = k * 2.4; r = .062 * math.sqrt(k / 26); p.blad(t + [math.cos(a) * r, .008 - r * r * 3, math.sin(a) * r], .0165, op(n), 1., .85, .25, anker=t, wind=.8)
def verbena(p):                            # Verbena bonariensis: ijl en hoog
    p.bol(26, .12, .2, .05, smal=.3); n = 9; q, w = rondom(n, .06); t = p.halm(q, w, rng.uniform(1.0, 1.4, n), rng.uniform(.08, .3, n), .0035, .5, seg=4, zak=.03, tip=.7)
    for j in range(3):
        a = w + j * 2.1; e = p.halm(t - [0, .16, 0], a, .18, .1, .0022, .5, seg=2, zak=0, tip=.8, anker=t - [0, .16, 0], wind=1.)
        for k in range(9): p.blad(e + rng.normal(size=(n, 3)) * [.019, .009, .019], .0125, op(n), 1., .9, .5, anker=e, wind=1.)
def alchemilla(p):                         # Alchemilla mollis: rand die over de muur hangt
    p.bol(95, .27, .22, .062, smal=.95, wild=.3); w = rng.uniform(0, 6.283, 130); r = rng.uniform(.08, .33, 130); c = np.c_[np.cos(w) * r, .27 - r * .38 + rng.uniform(-.03, .05, 130), np.sin(w) * r]; p.blad(c, .017, op(130), 1., .8, .8, anker=c * [.7, .6, .7], wind=.6)
def allium(p):                             # Allium 'Purple Sensation': voorjaar
    q, w = rondom(12, .05); p.halm(q, w, .3, .26, .012, seg=3); n = 5; q, w = rondom(n, .13); t = p.halm(q, w, rng.uniform(.7, .95, n), .03, .0045, .5, seg=3, zak=0, tip=.9)
    for k in range(64): y = 1 - 2 * (k + .5) / 64; a = k * 2.4; r = np.array([math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)]); p.blad(t + r * .047, .0115, np.tile(r, (n, 1)), 1., .8, .2, anker=t, wind=.8)
def varen(p):                              # Dryopteris filix-mas
    for k in range(12):
        a = k / 12 * 6.283 + rng.uniform(-.2, .2); L = rng.uniform(.5, .72); d = np.array([math.cos(a), 0, math.sin(a)]); zij = np.array([-d[2], 0, d[0]]); m_ = 15; t = np.linspace(.12, 1, m_)
        as_ = d * (L * .85 * t ** 1.3)[:, None] + OP * (L * (1.05 * t - .75 * t ** 2.4))[:, None]; p.halm(np.zeros((1, 3)), np.array([a]), L * .7, L * .8, .004, .5, seg=5, zak=.45)
        for s in (-1, 1): b = .15 * np.sin(np.pi * np.clip(t * .92 + .05, 0, 1)) ** .8; p.blad(as_ + zij * s * b[:, None] * .5, b * .55 + .008, op(m_) + d * .3, 0., .24, .08, anker=as_, schaduw=.45 + .55 * t, wind=t, om=np.tile(zij * s + d * .35, (m_, 1)))
def carex(p): q, w = rondom(95, .06); p.halm(q, w, rng.uniform(.28, .5, 95), rng.uniform(.12, .4, 95), .0042, seg=4, zak=.45)
def iris(p):                               # Iris pseudacorus, gele lis
    q, w = rondom(30, .1); p.halm(q, w, rng.uniform(.7, 1.1, 30), rng.uniform(.04, .28, 30), .0125, seg=4, boog=2.6, zak=.1); n = 5; q, w = rondom(n, .07); t = p.halm(q, w, rng.uniform(.85, 1.08, n), .07, .006, .5, seg=3, zak=0, tip=.8)
    for k in range(6): a = k / 6 * 6.283; r = np.array([math.cos(a), -.35 if k % 2 else .9, math.sin(a)]); p.blad(t + r * .034, .038, np.tile([math.cos(a), .8, math.sin(a)], (n, 1)), 1., .55, .15, anker=t, wind=.7, om=np.tile(r, (n, 1)))
def lisdodde(p):                           # Typha angustifolia
    q, w = rondom(24, .1); p.halm(q, w, rng.uniform(1.0, 1.55, 24), rng.uniform(.04, .3, 24), .008, seg=4, boog=2.6, zak=.05); q, w = rondom(5, .08); t = p.halm(q, w, rng.uniform(1.15, 1.45, 5), .05, .004, .5, seg=3, zak=0, tip=.8)
    for e in t: p.buis(e - [0, .19, 0], e, .013, .013, 6, .45, (.9, 1.), tint=0)
def kattenstaart(p):                       # Lythrum salicaria
    n = 13; q, w = rondom(n, .1); t = p.halm(q, w, rng.uniform(.9, 1.2, n), rng.uniform(.05, .22, n), .005, .5, seg=3, zak=.03, tip=.6)
    for k in range(9): h = .15 + k * .06; c = q + (t - q) * h; a = w + k * 2.2; r = np.c_[np.cos(a), np.full(n, .35), np.sin(a)]; p.blad(c + r * .045, .045, op(n), 0., .24, .2, anker=c, schaduw=np.full(n, .45 + .05 * k), om=r)
    for k in range(17): h = k / 17; c = q + (t - q) * (1 - h * .34) + rng.normal(size=(n, 3)) * [.014, .005, .014]; p.blad(c, .0165, op(n) * .4, 1., .75, .9, anker=c, wind=.9)
def taxus(p):                              # Taxus baccata, geschoren bol: groen in elk seizoen
    p.bol(1250, .4, .42, .021, smal=.36, onder=-.7, wild=.9, wind=.05)
def lelie(p):                              # Nymphaea alba
    for k in range(7):
        a = k * 2.4 + .3; r = .13 * math.sqrt(k) * 1.25; c = np.array([math.cos(a) * r, .003 + k * .0012, math.sin(a) * r]); s = rng.uniform(.085, .135); w = np.linspace(.22, 6.06, 13) + rng.uniform(0, 6); v = np.r_[[c], c + np.c_[np.cos(w), np.zeros(13), np.sin(w)] * s]
        f = np.array([[0, i + 1, i] for i in range(1, 13)]); p.erbij(v, op(14), np.tile([.9, rng.random(), 0, 0], (14, 1)), np.tile(c, (14, 1)), f)
    c = np.array([[.1, .03, .05]])
    for ring, (m_, h, g) in enumerate([(9, .15, .043), (7, .6, .036), (5, 1.3, .026)]):
        for k in range(m_): a = k / m_ * 6.283 + ring * .4; r = np.array([[math.cos(a), h, math.sin(a)]]); p.blad(c + r * g * .55, g, r * [-.5, 1, -.5] + [0, .6, 0], 1., .42, .05, anker=c, wind=0, om=r)
def gras(p):                               # gazon: pol van 36 x 36 cm
    n = 210; q = np.c_[rng.uniform(-.18, .18, n), np.zeros(n), rng.uniform(-.18, .18, n)]; p.halm(q, rng.uniform(0, 6.283, n), rng.uniform(.03, .062, n), rng.uniform(.005, .03, n), .0034, seg=1, donker=.5, wind=.25)

def boom(p, hoogte, stammen, kleed, bladmaat, bloem=False, dikte=.05, uitloop=.18):
    """meerstammige boom: stammen, takken, twijgen en dan pas blad"""
    blad_c, blad_a, blad_n = [], [], []
    for s in range(stammen):
        a = s / stammen * 6.283 + rng.uniform(-.35, .35); h = hoogte * rng.uniform(.78, 1.); N = 13; fase = rng.uniform(0, 6)
        pt = [np.array([math.cos(a) * (.06 + uitloop * h * (i / N) ** 1.35) + .04 * math.sin(i * .6 + fase), h * i / N, math.sin(a) * (.06 + uitloop * h * (i / N) ** 1.35) + .04 * math.cos(i * .5 + fase)]) for i in range(N + 1)]
        dik = lambda t: dikte * (1 - t) ** .8 + .006
        for i in range(N):
            for j in range(2):
                q0, q1 = (i + j / 2) / N, (i + (j + 1) / 2) / N; A_, B_ = pt[i] + (pt[i + 1] - pt[i]) * j / 2, pt[i] + (pt[i + 1] - pt[i]) * (j + 1) / 2
                sc = np.where(rng.random(16) < (.12 if q0 > .1 else .5), .28, rng.uniform(.85, 1, 16)); p.buis(A_, B_, dik(q0), dik(q1), 8, sc, (.25 * q0 ** 2, .25 * q1 ** 2), tint=0)
        for k in range(kleed):
            t = rng.uniform(.24, .98); i = min(N - 1, int(t * N)); b = pt[i] + (pt[i + 1] - pt[i]) * (t * N - i); r = rng.uniform(0, 6.283); L = hoogte * .27 * (1.14 - t) ** .75 * rng.uniform(.65, 1.1) + .1
            d = np.array([math.cos(r), rng.uniform(.5, 1.15), math.sin(r)]); d /= np.linalg.norm(d); q = b
            for g in range(4):
                d = d + [0, -.13 * g, 0] + rng.normal(size=3) * .14; d /= np.linalg.norm(d); e = q + d * L / 4; w0, w1 = .25 * t * t + g * .06, .25 * t * t + (g + 1) * .06; p.buis(q, e, .011 * (1 - g / 5), .011 * (1 - (g + 1) / 5), 4, .32, (w0, w1), tint=1)
                for _ in range(3):
                    tw = d * .4 + rng.normal(size=3) * .6 + [0, -.28, 0]; tw /= np.linalg.norm(tw); TL = rng.uniform(.1, .26) * hoogte / 3.5; m_ = 9; u = rng.random((m_, 1)); c = e + tw * TL * u + rng.normal(size=(m_, 3)) * .035 * hoogte / 3.5
                    blad_c.append(c); blad_a.append(e + tw * TL * u); blad_n.append(np.tile(d * .3, (m_, 1)))
                q = e
    c, a = np.concatenate(blad_c), np.concatenate(blad_a); mid = c.mean(0); uit = (c - mid) / (np.ptp(c, 0) / 2); rr = np.linalg.norm(uit, axis=1); nm = uit / (rr[:, None] + 1e-6) + [0, .45, 0]
    p.blad(c, bladmaat, nm, 0., .66, .55, anker=a, schaduw=np.clip(.3 + .75 * rr, .3, 1), wind=.35 + .5 * rng.random(len(c)))
    if bloem: k = rng.random(len(c)) < .75; p.blad(c[k] + rng.normal(size=(k.sum(), 3)) * .02, bladmaat * .72, nm[k], 1., .6, .8, anker=a[k], wind=.6)
def berk(p): boom(p, 4.1, 4, 24, .046)
def berk_smal(p): boom(p, 3.5, 3, 24, .044)
def krent(p): boom(p, 2.5, 5, 13, .036, True, .03, .3)

SOORT = {f.__name__: f for f in (molinia, salvia, echinacea, achillea, verbena, alchemilla, allium, varen, carex, iris, lisdodde, kattenstaart, taxus, lelie, gras, berk, berk_smal, krent)}
VAR = {'taxus': 1, 'lelie': 2, 'berk': 1, 'berk_smal': 1, 'krent': 1, 'gras': 2}; PLANT = {}
for naam, fn in SOORT.items():
    for i in range(VAR.get(naam, 2)): p = Plant(); fn(p); PLANT[f'{naam}.{i}'] = p.klaar(f'{naam}.{i}')

# ------------------------------------------------------------------ beplantingsplan: groepen die terugkomen
AFSTAND = dict(molinia=.46, salvia=.33, echinacea=.32, achillea=.36, verbena=.36, alchemilla=.38, allium=.3, varen=.5, carex=.3, iris=.36, lisdodde=.4, kattenstaart=.36)
HOOG = {}
bezet = []
def past(x, z, r):
    return all((x - a) ** 2 + (z - b) ** 2 > ((r + q) * .5) ** 2 for a, b, q in bezet)
def poot(naam, x, z, s=1., ruimte=None, y=None, dwing=False):
    r = ruimte or AFSTAND.get(naam, .4)
    if not dwing and not past(x, z, r): return False
    bezet.append((x, z, r)); zet(f'{naam}.{int(rng.integers(VAR.get(naam, 2)))}', x, z, s * rng.uniform(.88, 1.12), y=y, wacht=float(rng.uniform(0, 1))); return True
for naam, x, z, s in [('berk', -6.05, .75, 1.), ('berk_smal', 6.35, -3.95, 1.), ('berk_smal', 2.62, -4.0, .92), ('krent', 6.1, 1.75, 1.), ('krent', -.35, -3.2, .82)]: poot(naam, x, z, s, .55, dwing=True)
for x, z, s in [(1.1, -1.75, 1.), (4.25, -1.9, 1.15), (6.45, -1.75, .9), (-5.75, 2.75, 1.05), (2.9, .0, .8), (-6.3, -.7, .8), (-3.0, -3.75, .7)]: poot('taxus', x, z, s, .85 * s, y=Hs(x, z) + .2 * s, dwing=True)
def vak(x0, x1, z0, z1, kern, mag, n=2600):
    """vult een vak in golven: kern(x, z, u) kiest de soort, u loopt van voor (0) naar achter (1)"""
    for _ in range(n):
        x, z = rng.uniform(x0, x1), rng.uniform(z0, z1)
        if mag(x, z) and (k := kern(x, z)): poot(k, x, z)
def golf(x, f=1.9, p=0.): return int(np.floor((x * f + .55 * math.sin(x * 1.7 + p)) + p))
def op_muur(x, z):                         # border boven de muur: laag vooraan, ijl en hoog achteraan
    u = (float(muurlijn(x)) - .2 - z) / 1.35
    if u < .2: return 'alchemilla' if golf(x, 1.1) % 3 else 'salvia'
    if u < .55: return ['salvia', 'echinacea', 'achillea', 'salvia', 'molinia'][golf(x, 1.25, .4) % 5]
    return ['molinia', 'verbena', 'echinacea', 'molinia', 'achillea'][golf(x, 1.15, 1.3) % 5]
vak(.15, 6.8, -2.65, -1.0, op_muur, lambda x, z: -1.4 < z - float(muurlijn(x)) < -.2)
def voet(x, z): return ['salvia', 'alchemilla', 'carex', 'echinacea', 'alchemilla', 'molinia'][golf(x, 1.35, 2.) % 6]
vak(.1, 6.85, -.9, .55, voet, lambda x, z: .22 < z - float(muurlijn(x)) < 1.0 + .22 * math.sin(x * 1.6))
def links(x, z): return ['molinia', 'achillea', 'salvia', 'verbena', 'echinacea', 'salvia'][golf(z, 1.3, x * .5) % 6] if x < -5.35 else ('alchemilla' if golf(z, 1.) % 2 else 'salvia')
vak(-6.85, -4.85, -.5, 4.35, links, lambda x, z: x < -5.0 + .25 * math.sin(z * 1.5) and z > muurlijn(x) + .3 and (z < 4.36))
vak(-6.6, -2.3, -1.75, -1.2, lambda x, z: ['varen', 'alchemilla', 'varen', 'carex'][golf(x, .9) % 4], lambda x, z: -.75 < z - float(muurlijn(x)) < -.25 and x < -2.45)
vak(4.6, 6.8, .4, 4.3, lambda x, z: ['carex', 'molinia', 'kattenstaart', 'alchemilla'][golf(z, 1.1, x) % 4], lambda x, z: vijver_d(x, z) < -.13 and x > 5.0 + .3 * math.sin(z * 2) and z > .9)
for a, k in [(np.pi + .62, 'iris'), (np.pi + .8, 'carex'), (np.pi + .98, 'kattenstaart'), (np.pi + 1.2, 'iris'), (np.pi + 1.4, 'carex'), (np.pi + 1.62, 'lisdodde'), (np.pi + 1.8, 'lisdodde'), (np.pi + 2.0, 'carex'), (np.pi + 2.2, 'kattenstaart'), (np.pi + 2.42, 'iris'), (np.pi + 2.62, 'carex'), (np.pi + 2.84, 'iris'), (np.pi + 3.0, 'kattenstaart')]:
    for r in (1.035, 1.13, 1.22):
        q = vijverstraal(math.atan2(math.sin(a), math.cos(a))) * r; b = a + rng.uniform(-.06, .06); x, z = PX + math.cos(b) * 3.15 * q, PZ + math.sin(b) * 2.75 * q
        if vrij_vlonder(x, z) and z < Z1 - .15: poot(k if r < 1.2 else 'carex', x, z, .92, .27)
for x, z, s in [(1.5, 3.3, 1.), (2.6, 2.75, .9), (3.6, 3.55, 1.1), (2.9, 3.75, .8), (.75, 3.95, .75)]: zet(f'lelie.{int(rng.integers(2))}', x, z, s, y=PEIL, wacht=float(rng.uniform(.2, 1)))
for naam, reeks in list(PLAATS.items()):   # voorjaarsbollen tussen de salvia en de zonnehoed
    if naam.startswith(('salvia', 'echinacea')):
        for r in reeks[::3]: PLAATS.setdefault(f'allium.{len(r) % 2}', []).append([r[0] + .14, r[1], r[2] + .06, rng.uniform(0, 6), rng.uniform(.85, 1.1), r[5], 0])
for x, y, z, s in POTTEN[:18:2] + POTTEN[1:18:3] + POTTEN[-2:]: PLAATS.setdefault('carex.1' if s < 1.5 else 'varen.0', []).append([x, y + .12 * s, z, rng.uniform(0, 6), .34 * s if s < 1.5 else .7, rng.uniform(0, 1), 0])
for x in np.arange(X0 + .16, X1 - .1, .2):          # gazon, met vrije paden en borders
    for z in np.arange(Z0 + .16, Z1 - .1, .2):
        a, b = x + rng.uniform(-.05, .05), z + rng.uniform(-.05, .05); mw = b - float(muurlijn(a))
        if vijver_d(a, b) > -.13 or not vrij_vlonder(a, b) or -.32 < mw < .28 or (TRAP[0] - .1 < a < TRAP[1] + .1 and -.3 < mw < 1.0): continue
        if a < -5.0 + .25 * math.sin(b * 1.5) and mw > 0: continue
        if mw > 0 and a > .0 and mw < 1.05 + .22 * math.sin(a * 1.6): continue
        if a > .1 and -1.45 < mw < 0: continue
        if KX0 - .1 < a < KX1 + .1 and KZ0 - .1 < b < KZ1 + .1 or any(abs(a - p) < .42 and abs(b - q) < .32 for p, q in STAP): continue
        if a > 5.0 + .3 * math.sin(b * 2) and b > .9: continue
        zet(f'gras.{int(rng.integers(2))}', a, b, rng.uniform(.85, 1.2), wacht=float(rng.uniform(0, 1)))

# ------------------------------------------------------------------ alles neerzetten, omgevingslicht bakken, wegschrijven
BRON = {o.name: o for o in KEI + GRINDJE + list(PLANT.values())}; GROEI = bpy.data.collections.new('beplanting'); STEEN = bpy.data.collections.new('keien'); [SC.collection.children.link(c) for c in (GROEI, STEEN)]
for naam, rij in PLAATS.items():
    for k, (x, y, z, r, s, w, _) in enumerate(rij):
        o = bpy.data.objects.new(f'{naam}#{k}', BRON[naam].data); o.location = (x, -z, y); o.rotation_euler = (0, 0, r); o.scale = (s, s, s); (STEEN if naam.startswith(('kei', 'kiezel')) else GROEI).objects.link(o)
SC.render.engine = 'CYCLES'; SC.cycles.samples = 24; SC.cycles.device = 'CPU'; SC.world = bpy.data.worlds.new('w'); SC.world.light_settings.distance = 1.4; SC.render.bake.target = 'VERTEX_COLORS'
def bak(objs):
    uit = {}
    for o in objs:
        me = o.data; a = me.color_attributes.get('AO') or me.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = a
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='AO')
        k = np.empty(len(a.data) * 4, np.float32); a.data.foreach_get('color', k); uit[o.name] = k.reshape(-1, 4)[:, 0].copy()
    return uit
for o in SCHILLEN: o.hide_render = True
for o in SC.objects:
    if o.name.startswith(('glas', 'foto')): o.hide_render = True
GROEI.hide_render = True; kaal = bak(HARD); GROEI.hide_render = False; vol = bak([o for o in HARD if o.name in ('grond', 'mergel', 'stap', 'eik')])
for o in HARD:                             # r = licht bij kale tuin, g = licht bij volle beplanting
    a = o.data.color_attributes['AO']; k = kaal[o.name]; g = vol.get(o.name, k); a.data.foreach_set('color', np.c_[k, g, k, np.ones(len(k))].astype(np.float32).ravel()); o.data.color_attributes.render_color_index = 0
for o in SCHILLEN: o.hide_render = False

def schrijf(pad, objs):
    bpy.ops.object.select_all(action='DESELECT'); tijdelijk = []
    for o in objs:
        if not o.users_collection: SC.collection.objects.link(o); tijdelijk.append(o)
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=pad, export_format='GLB', use_selection=True, export_attributes=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_materials='PLACEHOLDER', export_animations=False, export_yup=True, export_tangents=False)
    for o in tijdelijk: SC.collection.objects.unlink(o)
schrijf(os.path.join(UIT, 'hard.glb'), HARD + SCHILLEN + [o for o in SC.objects if o.name.startswith(('glas', 'foto'))])
for o in PLANT.values(): o.data.color_attributes.active_color = o.data.color_attributes['Col']
schrijf(os.path.join(UIT, 'planten.glb'), list(PLANT.values()) + KEI + GRINDJE)
telling = {}
for naam, r in PLAATS.items(): telling[naam.split('.')[0]] = telling.get(naam.split('.')[0], 0) + len(r)
json.dump({'maat': dict(x0=X0, x1=X1, z0=Z0, z1=Z1, bodem=BODEM, boven=BOVEN, peil=PEIL, vijver=[PX, PZ], diep=round(-float(diepte(1.)) + PEIL, 2)), 'telling': telling, 'lampen': [[x, round(Hs(x, z) + .5, 3), z] for x, z in LAMPEN], 'stappen': [[x, round(Hs(x, z) + .05, 3), z] for x, z in STAP],
           'panelen': [[x, PY + PH / 2, z, r] for x, z, r in PANELEN], 'plaats': {k: [[round(float(q), 3) for q in r[:6]] for r in v] for k, v in PLAATS.items()},
           'oever': [[round(float(PX + math.cos(a) * 3.15 * vijverstraal(math.atan2(math.sin(a), math.cos(a)))), 3), round(float(PZ + math.sin(a) * 2.75 * vijverstraal(math.atan2(math.sin(a), math.cos(a)))), 3)] for a in np.linspace(np.pi, 2 * np.pi, 40)]}, open(os.path.join(MODEL, 'tuin.json'), 'w'), separators=(',', ':'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HIER, 'tuin.blend'), compress=True)
tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
print('TELLING', telling); print('DRIEHOEKEN plant', {k: tri(o) for k, o in PLANT.items()}); print('TOTAAL in beeld', sum(tri(BRON[k]) * len(v) for k, v in PLAATS.items()) + sum(tri(o) for o in HARD + SCHILLEN)); print('KLAAR')
