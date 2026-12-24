# Hoge borderplanten waarvoor geen vrije scan bestaat (salvia, zonnehoed, verbena, pijpenstrootje ...).
# Elk hoekpunt draagt: r = schaduw in de plant, g = tintverschil, b = deel (0 blad, .5 stengel, 1 bloem), a = meebewegen.
import bpy, math
import numpy as np
rng = np.random.default_rng(2026)
def maak(naam, v, f, kleur=None, normaal=None, anker=None, link=False):
    v = np.asarray(v, float); me = bpy.data.meshes.new(naam)
    me.from_pydata(np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1).tolist(), [], [list(map(int, q)) for q in f]); me.update()
    me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), True))
    a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.asarray(kleur, np.float32).ravel())
    return bpy.data.objects.new(naam, me)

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
    q, w = rondom(30, .1); p.halm(q, w, rng.uniform(.7, 1.1, 30), rng.uniform(.04, .28, 30), .0125, seg=4, boog=2.6, zak=.1); n = 5; q, w = rondom(n, .07); t = p.halm(q, w, rng.uniform(.85, 1.08, n), .07, .006, .5, seg=3, zak=0, tip=.8); p.merk = (q, t)
    for k in range(6): a = k / 6 * 6.283; r = np.array([math.cos(a), -.35 if k % 2 else .9, math.sin(a)]); p.blad(t + r * .034, .038, np.tile([math.cos(a), .8, math.sin(a)], (n, 1)), 1., .55, .15, anker=t, wind=.7, om=np.tile(r, (n, 1)))
def lisdodde(p):                           # Typha angustifolia
    q, w = rondom(24, .1); p.halm(q, w, rng.uniform(1.0, 1.55, 24), rng.uniform(.04, .3, 24), .008, seg=4, boog=2.6, zak=.05); q, w = rondom(5, .08); t = p.halm(q, w, rng.uniform(1.15, 1.45, 5), .05, .004, .5, seg=3, zak=0, tip=.8); p.merk = (q, t)      # voeten en toppen: oever.py bouwt hierop verder
    for e in t: p.buis(e - [0, .19, 0], e, .013, .013, 6, .45, (.9, 1.), tint=0)
def kattenstaart(p):                       # Lythrum salicaria
    n = 13; q, w = rondom(n, .1); t = p.halm(q, w, rng.uniform(.9, 1.2, n), rng.uniform(.05, .22, n), .005, .5, seg=3, zak=.03, tip=.6); p.merk = (q, t)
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
