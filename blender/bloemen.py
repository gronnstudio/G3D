# Borderbloemen voor dichtbij: opgebouwd uit echte bloemdelen (lintbloemen met nerven, stekelige kegel,
# lipbloemen in kransen, schermen van knopjes). Assen: z omhoog, maten in meters. Kleur zit in de hoekpunten.
import bpy, math
import numpy as np
rng = np.random.default_rng(424)
TAU = 2 * math.pi
def kl(*c): return np.array(c, float)
def mix(a, b, t): t = np.asarray(t, float)[..., None]; return a * (1 - t) + b * t

class Deel:
    """verzamelt hoekpunten, vlakken en kleuren; doorlaat = hoeveel tegenlicht erdoor komt"""
    def __init__(s): s.v, s.c, s.f3, s.f4, s.n = [], [], [], [], 0
    def erbij(s, v, c, f4=None, f3=None):
        v = np.asarray(v, float).reshape(-1, 3); s.v.append(v); s.c.append(np.broadcast_to(c, (len(v), 4)).astype(float))
        if f4 is not None and len(f4): s.f4.append(np.asarray(f4) + s.n)
        if f3 is not None and len(f3): s.f3.append(np.asarray(f3) + s.n)
        s.n += len(v)
    def vast(s):
        z = lambda l, k: np.concatenate(l) if l else np.zeros((0, k), int)
        return np.concatenate(s.v), np.concatenate(s.c), z(s.f4, 4), z(s.f3, 3)
    def kopie(s, deel, R, p, schaal=1., licht=1.):
        v, c, f4, f3 = deel; c = c.copy(); c[:, :3] *= licht; s.erbij(v * schaal @ R.T + p, c, f4, f3)
    def maak(s, naam):
        v, c, f4, f3 = s.vast(); me = bpy.data.meshes.new(naam); nl = len(f4) * 4 + len(f3) * 3
        me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(nl); me.loops.foreach_set('vertex_index', np.r_[f4.ravel(), f3.ravel()].astype(np.int32))
        st = np.r_[np.arange(len(f4)) * 4, len(f4) * 4 + np.arange(len(f3)) * 3]; me.polygons.add(len(st)); me.polygons.foreach_set('loop_start', st.astype(np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(st), bool)); me.update(calc_edges=True); me.validate()
        a = me.color_attributes.new('Kleur', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', c.astype(np.float32).ravel()); return bpy.data.objects.new(naam, me)

def draai(naar, spin=0.):
    """rotatie die z naar 'naar' brengt"""
    z = np.asarray(naar, float); z = z / np.linalg.norm(z); h = kl(1, 0, 0) if abs(z[0]) < .9 else kl(0, 1, 0); x = np.cross(h, z); x /= np.linalg.norm(x); y = np.cross(z, x); c, s = math.cos(spin), math.sin(spin)
    return np.stack([x * c + y * s, -x * s + y * c, z], 1)
def rooster(nt, ns):
    i, j = np.meshgrid(np.arange(nt - 1), np.arange(ns - 1), indexing='ij'); b = (i * ns + j).ravel(); return np.stack([b, b + 1, b + ns + 1, b + ns], 1)
def lint(D, basis, az, p0, p1, L, W, vorm, kleur, nt=8, ns=5, gootje=.0, ribbel=0., nribbel=3, tand=0., golf=0., bocht=1., zij=0.):
    """gebogen blad of bloemblad. p0,p1: hellingshoek aan basis en top. vorm(t) = halve breedte 0..1. kleur(t,s) -> rgba"""
    t = np.linspace(0, 1, nt); s = np.linspace(-1, 1, ns); hoek = p0 + (p1 - p0) * t ** bocht; dt = L / (nt - 1)
    r = np.r_[0, np.cumsum(np.cos((hoek[1:] + hoek[:-1]) / 2) * dt)]; z = np.r_[0, np.cumsum(np.sin((hoek[1:] + hoek[:-1]) / 2) * dt)]
    a = az + zij * t ** 2; d = np.stack([np.cos(a), np.sin(a), 0 * a], 1); q = np.stack([-np.sin(a), np.cos(a), 0 * a], 1); nm = -np.sin(hoek)[:, None] * d + np.cos(hoek)[:, None] * kl(0, 0, 1); tg = np.cos(hoek)[:, None] * d + np.sin(hoek)[:, None] * kl(0, 0, 1)
    as_ = basis + kl(math.cos(az), math.sin(az), 0) * r[:, None] + kl(0, 0, 1) * z[:, None] + q * (zij * t ** 2 * r * .4)[:, None]
    w = W * vorm(t); S_, T_ = np.meshgrid(s, t); diep = w[:, None] * gootje * S_ ** 2 + ribbel * W * np.cos(S_ * math.pi * nribbel) * np.sin(math.pi * np.clip(T_ * .9 + .08, 0, 1)) + golf * W * np.sin(T_ * 17 + az * 5) * np.abs(S_) ** 2 * np.sign(S_)
    v = as_[:, None] + q[:, None] * (S_ * w[:, None])[..., None] + nm[:, None] * diep[..., None]
    if tand: v += tg[:, None] * (tand * L * np.cos(S_ * math.pi * 3) * ss(.8, 1, T_))[..., None]
    D.erbij(v, kleur(T_, S_).reshape(-1, 4), rooster(nt, ns))
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def buis(D, punten, stralen, c0, c1, z=7):
    p = np.asarray(punten, float); n = len(p); tg = np.gradient(p, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-12; h = kl(.31, .95, .05); u = np.cross(tg, h); u /= np.linalg.norm(u, axis=1, keepdims=True); w = np.cross(tg, u)
    k = np.linspace(0, TAU, z, endpoint=False); v = p[:, None] + (np.cos(k)[None, :, None] * u[:, None] + np.sin(k)[None, :, None] * w[:, None]) * np.broadcast_to(stralen, n)[:, None, None]
    i, j = np.meshgrid(np.arange(n - 1), np.arange(z), indexing='ij'); f = np.stack([i * z + j, i * z + (j + 1) % z, (i + 1) * z + (j + 1) % z, (i + 1) * z + j], -1).reshape(-1, 4); D.erbij(v, np.repeat(mix(c0, c1, np.linspace(0, 1, n)), z, 0), f)
def stengel(voet, az, L, uit, seg=9, boog=1.8):
    t = np.linspace(0, 1, seg); r = uit * t ** boog; wieg = np.sin(t * 5 + az * 3) * L * .008
    return np.asarray(voet) + np.stack([np.cos(az) * r - np.sin(az) * wieg, np.sin(az) * r + np.cos(az) * wieg, L * t * (1 - .12 * (uit / L) * t)], 1)
def langs(p, t): k = np.clip(t, 0, 1) * (len(p) - 1); i = min(int(k), len(p) - 2); return p[i] + (p[i + 1] - p[i]) * (k - i)
def top(p): d = p[-1] - p[-2]; return d / np.linalg.norm(d)
def voeten(n, r): a = rng.uniform(0, TAU, n); q = r * np.sqrt(rng.random(n)); return np.c_[np.cos(a) * q, np.sin(a) * q, np.zeros(n)], a + rng.normal(size=n) * .5
def lancet(t): return np.sin(math.pi * np.clip(t, 0, 1) ** .72) ** .85 * (1 - .15 * t) + .03 * (1 - t)
def eirond(t): return np.sin(math.pi * np.clip(t, 0, 1) ** .55) ** .8 + .02
def bladkleur(a, b, nerf, n=7, licht=1., door=.45):
    def k(t, s):
        ner = np.exp(-(s / .10) ** 2) * (1 - t * .5) + .30 * np.clip(np.cos((t * n * 2 - np.abs(s) * 2.2) * math.pi), 0, 1) ** 6; c = mix(a, b, np.clip(.25 + t * .45 + .25 * np.abs(s) + rng.uniform(-.15, .15), 0, 1)) * licht
        return np.concatenate([mix(c, nerf * licht, np.clip(ner, 0, 1) * .6), np.full(t.shape + (1,), door)], -1)
    return k
STEEL = kl(.10, .16, .05, .1)

def kop_echinacea(ouder):
    D = Deel(); n = int(rng.integers(14, 20)); R = .0165 * rng.uniform(.92, 1.08); H_ = R * (.85 + .45 * ouder); roze = mix(kl(.40, .045, .19), kl(.52, .10, .29), rng.random()); licht = kl(.64, .22, .42)
    for ring in range(2):
        for i in range(n if ring == 0 else 5):
            az = (i + rng.uniform(-.22, .22)) / (n if ring == 0 else 5) * TAU + ring * .2; val = rng.uniform(-.75, -.25) - .75 * ouder; tn = rng.uniform(.9, 1.1)
            def kleur(t, s):
                ner = np.clip(np.cos(s * math.pi * 4.5), 0, 1) ** 3; c = mix(mix(roze * .62, roze, ss(0, .35, t)), licht, .55 * ss(.45, 1, t)); c = c * (1 - .20 * ner * (1 - .4 * t))[..., None] * tn; return np.concatenate([c, np.full(t.shape + (1,), .55)], -1)
            lint(D, kl(math.cos(az) * R * .82, math.sin(az) * R * .82, -.001 - ring * .001), az, .10 - .35 * ouder + rng.normal() * .10, val, rng.uniform(.040, .050), rng.uniform(.0058, .0072), lambda t: (.36 + .64 * ss(0, .45, t)) * (1 - .55 * ss(.80, 1.02, t)), kleur, 13, 11, gootje=-.22, ribbel=.055, nribbel=3, tand=.030, golf=.05, bocht=1.2, zij=rng.normal() * .12)
    m = 260; g = np.arange(m) + .5; y = 1 - g / m; ph = g * 2.39996; q = np.sqrt(1 - y ** 2 * .98)                      # kegel in goudenhoek
    o = np.stack([np.cos(ph) * q * R, np.sin(ph) * q * R, y * H_], 1); d = np.stack([np.cos(ph) * q * .8, np.sin(ph) * q * .8, .35 + y], 1); d /= np.linalg.norm(d, axis=1, keepdims=True)
    k = np.linspace(0, TAU, 16, endpoint=False); hs = np.linspace(0, math.pi / 2, 7); vv = np.stack([np.outer(np.cos(hs), np.cos(k)) * R * .96, np.outer(np.cos(hs), np.sin(k)) * R * .96, np.outer(np.sin(hs), np.ones(16)) * H_ * .96], -1); i, j = np.meshgrid(np.arange(6), np.arange(16), indexing='ij'); D.erbij(vv, [.07, .022, .012, 0], np.stack([i * 16 + j, i * 16 + (j + 1) % 16, (i + 1) * 16 + (j + 1) % 16, (i + 1) * 16 + j], -1).reshape(-1, 4))
    for e in range(m):
        L = (.0052 + .0018 * q[e]) * rng.uniform(.85, 1.15) * (.55 + .45 * ss(0., .5, q[e])); Rm = draai(d[e] + rng.normal(size=3) * .07, rng.uniform(0, 6)); w = .00062; b = np.array([[w, 0, 0], [0, w, 0], [-w, 0, 0], [0, -w, 0]]); v = np.r_[b, b * .85 + [0, 0, L * .55], [[0, 0, L]]]
        jong = ss(.62, .1, q[e]); on, bo = mix(kl(.16, .035, .015), kl(.10, .11, .02), jong), mix(kl(.72, .20, .030), kl(.34, .32, .05), jong); c = np.r_[np.tile(on, (4, 1)), np.tile(mix(on, bo, .75), (4, 1)), [bo]]; D.erbij(v @ Rm.T + o[e], np.c_[c, np.full(9, .1)], [[a, (a + 1) % 4, (a + 1) % 4 + 4, a + 4] for a in range(4)], [[a + 4, (a + 1) % 4 + 4, 8] for a in range(4)])
    for i in range(22): az = i * 2.4; lint(D, kl(math.cos(az) * R * .45, math.sin(az) * R * .45, -.005), az, -.05, -.7, .013, .0021, lancet, bladkleur(kl(.06, .12, .03), kl(.12, .2, .05), kl(.15, .24, .08)), 5, 3)
    return D.vast()
def echinacea():
    D = Deel(); koppen = [kop_echinacea(o) for o in (.1, .45, .8, 1.)]; G = bladkleur(kl(.030, .085, .018), kl(.065, .145, .032), kl(.12, .21, .06), 6)
    for p, az in zip(*voeten(26, .10)): lint(D, p, az, rng.uniform(.9, 1.3), rng.uniform(-.5, .1), rng.uniform(.16, .27), rng.uniform(.020, .033), lambda t: np.where(t < .32, .10, 0) + ss(.22, .5, t) * lancet(np.clip((t - .2) / .8, 0, 1)), G, 14, 7, gootje=.28, golf=.10, bocht=1.1, zij=rng.normal() * .25)
    n = int(rng.integers(9, 13))
    for p, az in zip(*voeten(n, .09)):
        L = rng.uniform(.58, .92); s = stengel(p, az, L, rng.uniform(.03, .20)); buis(D, s, np.linspace(.0034, .0024, 9), kl(.07, .13, .03, .1), kl(.13, .15, .06, .1), 8)
        for h in np.arange(.18, .75, .15): a = rng.uniform(0, TAU); lint(D, langs(s, h), a, rng.uniform(.5, .9), rng.uniform(-.8, -.1), rng.uniform(.08, .15) * (1.15 - h * .7), rng.uniform(.013, .022) * (1.15 - h * .6), lancet, G, 11, 7, gootje=.3, golf=.09)
        D.kopie(koppen[int(rng.integers(4))], draai(top(s) + rng.normal(size=3) * [.16, .16, 0], rng.uniform(0, 6)), s[-1] + [0, 0, .003], rng.uniform(.88, 1.12), rng.uniform(.88, 1.1))
    return D

def lipbloem(open_):
    """één salviabloem: donkere kelk, gebogen helm, uitstaande onderlip. Wijst naar +x."""
    D = Deel(); k = np.linspace(0, TAU, 7, endpoint=False); xs = [0, .0025, .0052]; rr = [.0007, .0016, .0021]; kelk, kelk2 = kl(.045, .018, .060, .15), kl(.13, .035, .15, .2)
    v = np.array([[x, math.cos(a) * r, math.sin(a) * r + x * .25] for x, r in zip(xs, rr) for a in k]); D.erbij(v, np.repeat([kelk, mix(kelk, kelk2, .5), kelk2], 7, 0), [[i * 7 + j, i * 7 + (j + 1) % 7, (i + 1) * 7 + (j + 1) % 7, (i + 1) * 7 + j] for i in range(2) for j in range(7)])
    if open_:
        blauw, licht = kl(.065, .022, .27), kl(.17, .075, .47)
        def c(t, s): return np.concatenate([mix(blauw, licht, np.clip(t * .7 + .25 * np.abs(s), 0, 1)), np.full(t.shape + (1,), .5)], -1)
        o = kl(.0035, 0, .0012); lint(D, o, 0, .65, -.55, .0098, .0019, lambda t: .5 + .5 * np.sin(math.pi * np.clip(t * .9 + .05, 0, 1)), c, 7, 5, gootje=-1.1); lint(D, o - [0, 0, .0006], 0, .15, -1.25, .0088, .0034, lambda t: .35 + .75 * ss(.35, .8, t) * (1 - .55 * ss(.86, 1, t)), c, 7, 5, gootje=.35)
        for z in (-1, 1): lint(D, o + [.003, z * .001, 0], z * .75, .1, -.7, .0045, .0011, lambda t: np.sin(math.pi * (t * .85 + .1)), c, 4, 3)
    else: lint(D, kl(.003, 0, .001), 0, .5, .2, .0035, .0011, lambda t: np.sin(math.pi * (t * .9 + .07)), lambda t, s: np.concatenate([mix(kl(.08, .03, .28), kl(.16, .08, .45), t), np.full(t.shape + (1,), .3)], -1), 4, 3, gootje=-.8)
    return D.vast()
def salvia():
    D = Deel(); open_, knop = [lipbloem(True) for _ in range(1)][0], lipbloem(False); G = bladkleur(kl(.050, .100, .035), kl(.095, .165, .060), kl(.14, .21, .10), 8); n = 21
    for p, az in zip(*voeten(34, .13)): lint(D, p, az, rng.uniform(.7, 1.35), rng.uniform(-.5, .2), rng.uniform(.08, .15), rng.uniform(.012, .020), lancet, G, 11, 7, gootje=.25, golf=.12, zij=rng.normal() * .2)
    for p, az in zip(*voeten(n, .11)):
        L = rng.uniform(.42, .64); s = stengel(p, az, L, rng.uniform(.05, .21), 11); buis(D, s, np.linspace(.0022, .0010, 11), kl(.07, .10, .04, .1), kl(.07, .022, .085, .1), 6); aar = rng.uniform(.34, .44)
        for m, h in enumerate(np.arange(.10, 1 - aar - .03, .095)):
            for zz in (0, 1): lint(D, langs(s, h), az + m * 1.57 + zz * math.pi, rng.uniform(.4, .9), rng.uniform(-.7, 0), rng.uniform(.045, .080) * (1.2 - h), rng.uniform(.009, .014) * (1.2 - h * .8), lancet, G, 9, 5, gootje=.3, golf=.1)
        nk = int(aar * L / .0095); d = top(s)
        for m in range(nk):
            h = m / nk; q = langs(s, 1 - aar + aar * h); jong = h > .80 + rng.normal() * .05; aantal = 6 if h < .85 else 5
            for e in range(aantal): a = m * .55 + e / aantal * TAU + rng.normal() * .12; op = .30 + .55 * h; r = kl(math.cos(a), math.sin(a), op); x = r / np.linalg.norm(r); y = np.cross(d, x); y /= np.linalg.norm(y); D.kopie(knop if jong or rng.random() < .16 else open_, np.stack([x, y, np.cross(x, y)], 1), q + x * .0012, rng.uniform(.72, .98) * (1.12 - .5 * h ** 2), rng.uniform(.8, 1.2))
    return D

def knopje():
    """bloemhoofdje van duizendblad: bol hartje met vijf ronde lintbloempjes"""
    D = Deel(); g1, g2 = kl(.52, .25, .004), kl(.78, .47, .012)
    for a in np.arange(5) / 5 * TAU: lint(D, kl(math.cos(a) * .0008, math.sin(a) * .0008, .0016), a, .35, -.55, .0021, .0011, lambda t: .6 + .5 * np.sin(math.pi * t * .8), lambda t, s: np.concatenate([mix(g1, g2, t), np.full(t.shape + (1,), .4)], -1), 4, 3)
    for i in range(12): r = .0011 * math.sqrt(i / 12); a = i * 2.4; o = kl(math.cos(a) * r, math.sin(a) * r, .0022 - r * .5); w = .00042; D.erbij(np.array([[w, 0, 0], [0, w, 0], [-w, 0, 0], [0, -w, 0], [0, 0, .0007]]) + o, np.r_[np.tile([*g1 * .75, .2], (4, 1)), [[*g2, .2]]], None, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]])
    k = np.arange(6) / 6 * TAU; D.erbij(np.r_[np.c_[np.cos(k) * .0007, np.sin(k) * .0007, 0 * k - .0012], np.c_[np.cos(k) * .0013, np.sin(k) * .0013, 0 * k + .0017]], [.13, .18, .05, .1], [[j, (j + 1) % 6, (j + 1) % 6 + 6, j + 6] for j in range(6)]); return D.vast()
def veerblad(D, p, az, L, p0, p1, breed=.018):
    """varenachtig duizendblad: hoofdnerf met geveerde slipjes"""
    t = np.linspace(0, 1, 9); h = p0 + (p1 - p0) * t; dt = L / 8; r = np.r_[0, np.cumsum(np.cos(h[1:]) * dt)]; z = np.r_[0, np.cumsum(np.sin(h[1:]) * dt)]; as_ = p + np.stack([np.cos(az) * r, np.sin(az) * r, z], 1); buis(D, as_, np.linspace(.0011, .0004, 9), kl(.13, .18, .08, .2), kl(.14, .2, .09, .3), 4); G = bladkleur(kl(.070, .115, .045), kl(.125, .185, .080), kl(.16, .22, .11), 3)
    for u in np.linspace(.12, .99, 17):
        b = breed * math.sin(math.pi * u ** .8) ** .7 + .003; q = langs(as_, u); hz = p0 + (p1 - p0) * u
        for zz in (-1, 1): lint(D, q, az + zz * 1.05, hz * .45 + .15, hz * .4 - .25, b, .0016, lambda t: (1 - t) ** .6 * (.75 + .25 * np.cos(t * 19)) + .08, G, 6, 3)
def achillea():
    D = Deel(); kn = knopje(); n = int(rng.integers(8, 12))
    for p, az in zip(*voeten(30, .12)): veerblad(D, p, az, rng.uniform(.13, .24), rng.uniform(.8, 1.35), rng.uniform(-.4, .3), .021)
    for p, az in zip(*voeten(n, .10)):
        L = rng.uniform(.66, .92); s = stengel(p, az, L, rng.uniform(.03, .20)); buis(D, s, np.linspace(.0032, .0022, 9), kl(.10, .15, .06, .1), kl(.15, .19, .09, .1), 7); R = draai(top(s) + rng.normal(size=3) * [.08, .08, 0]); Rs = rng.uniform(.036, .052); m = int(170 * (Rs / .045) ** 2)
        for h in np.arange(.15, .85, .11): veerblad(D, langs(s, h), rng.uniform(0, TAU), rng.uniform(.06, .11) * (1.2 - h * .6), .8, -.2, .012)
        tak = [];
        for i in range(17): a = i * 2.4; r = Rs * .80 * math.sqrt((i + .4) / 17); e = kl(math.cos(a) * r, math.sin(a) * r, .034 - r * r * 1.6); b = kl(math.cos(a) * r * .22, math.sin(a) * r * .22, -.012); tak.append(e); buis(D, (np.array([b, (b + e) / 2 + [0, 0, -.004], e]) - [0, 0, .008]) @ R.T + s[-1], [.0010, .0008, .0006], kl(.15, .19, .09, .1), kl(.17, .2, .08, .1), 4)
        for i in range(m): a = i * 2.39996; r = Rs * math.sqrt((i + .5) / m); o = kl(math.cos(a) * r, math.sin(a) * r, .034 - r * r * 1.6 + rng.normal() * .0009) + rng.normal(size=3) * [.0005, .0005, 0]; D.kopie(kn, R @ draai(kl(math.cos(a) * r * 7, math.sin(a) * r * 7, 1) + rng.normal(size=3) * .12, a), R @ o + s[-1], rng.uniform(1.05, 1.4), rng.uniform(.78, 1.12))
    return D

def ster():
    """bloempje van verbena: kelkbuisje met vijf ingesneden slippen"""
    D = Deel(); a1, a2 = kl(.22, .07, .42), kl(.38, .19, .62)
    for a in np.arange(5) / 5 * TAU: lint(D, kl(0, 0, .006), a, .25, -.25, .0032, .0013, lambda t: .35 + .75 * ss(0, .7, t) * (1 - .25 * ss(.85, 1, t)), lambda t, s: np.concatenate([mix(a1 * .7, a2, t), np.full(t.shape + (1,), .5)], -1), 4, 5, tand=-.06)
    buis(D, [[0, 0, 0], [0, 0, .003], [0, 0, .0062]], [.0006, .0008, .0006], kl(.10, .04, .10, .1), kl(.28, .10, .42, .3), 5); return D.vast()
def verbena():
    D = Deel(); st = ster(); G = bladkleur(kl(.04, .09, .025), kl(.08, .15, .04), kl(.12, .2, .07), 7); n = 8
    def tros(p, d, R):
        m = int(52 * (R / .014) ** 2)
        for i in range(m): y = 1 - (i + .5) / m * 1.05; a = i * 2.39996; q = math.sqrt(max(0, 1 - y * y)); r = kl(math.cos(a) * q, math.sin(a) * q, max(y, -.1) * .75 + .15); D.kopie(st, draai(r + d * .5 + rng.normal(size=3) * .12, a), p + r * R * .62, rng.uniform(.85, 1.15), rng.uniform(.75, 1.15))
    for p, az in zip(*voeten(12, .07)): lint(D, p, az, 1., -.1, rng.uniform(.08, .14), .013, lancet, G, 10, 5, gootje=.3, golf=.14)
    for p, az in zip(*voeten(n, .055)):
        L = rng.uniform(.85, 1.25); s = stengel(p, az, L, rng.uniform(.06, .26), 11); buis(D, s, np.linspace(.0026, .0013, 11), kl(.06, .11, .03, .1), kl(.09, .13, .05, .1), 4); tros(s[-1], top(s), rng.uniform(.011, .016))
        for h in (.25, .45, .62): [lint(D, langs(s, h), az + h * 9 + zz * math.pi, .7, -.3, .07, .0065, lancet, G, 8, 3, gootje=.3, golf=.12) for zz in (0, 1)]
        for h, l in ((.72, .20), (.84, .12), (.93, .06)):
            for zz in (0, 1): a = az + h * 14 + zz * math.pi; q = langs(s, h); t = np.linspace(0, 1, 6)[:, None]; e = q + kl(math.cos(a), math.sin(a), 0) * l * .55 * np.sin(t * 1.4) + kl(0, 0, 1) * l * t ** 1.25 * rng.uniform(.95, 1.15); buis(D, e, np.linspace(.0013, .0008, 6), kl(.08, .12, .04, .1), kl(.09, .13, .05, .1), 4); tros(e[-1], top(e), rng.uniform(.008, .013))
    return D

def alchemilla():
    D = Deel(); st = ster(); st = (st[0], np.c_[np.tile(kl(.40, .46, .045), (len(st[0]), 1)) * (.6 + .5 * st[0][:, 2:3] / .007), np.full(len(st[0]), .45)], st[2], st[3]); nr, na = 7, 55
    for i in range(46):                                                # rond, geplooid blad met negen lobben
        a = i * 2.4 + rng.normal() * .2; afst = .27 * math.sqrt((i + .5) / 46); h = .20 - afst * .42 + rng.uniform(-.025, .03); R = rng.uniform(.032, .058); w = np.linspace(-2.75, 2.75, na); t = np.linspace(0, 1, nr)
        lob = 1 + .10 * np.cos(w * 9 / 5.5 * math.pi * 2 / 1.0 * .5) + .022 * np.cos(w * 34); T, W = np.meshgrid(t, w, indexing='ij'); rr = T * R * lob; plooi = np.cos(W * 9 / 5.5 * TAU * .5) * .10 * T * R; v = np.stack([np.cos(W) * rr, np.sin(W) * rr, plooi + T ** 2 * R * .32], -1).reshape(-1, 3)
        nerf = np.clip(np.cos(W * 9 / 5.5 * TAU * .5), 0, 1) ** 12; c = mix(mix(kl(.060, .125, .035), kl(.105, .190, .055), T), kl(.17, .26, .10), nerf * .6) * rng.uniform(.8, 1.15); q = kl(math.cos(a) * afst, math.sin(a) * afst, h); D.erbij(v @ draai(kl(math.cos(a) * afst * 2.6, math.sin(a) * afst * 2.6, 1) + rng.normal(size=3) * .18, a).T + q, np.concatenate([c, np.full(T.shape + (1,), .4)], -1).reshape(-1, 4), rooster(nr, na)); buis(D, [q * [.15, .15, 0], q * [.7, .7, .6], q], .0011, kl(.10, .15, .05, .1), kl(.12, .18, .06, .1), 4)
    for i in range(34):                                                # schuimige bloei
        a = i * 2.4; u = rng.uniform(.06, .30); e = kl(math.cos(a) * u, math.sin(a) * u, .31 - u * .45 + rng.uniform(-.03, .04)); buis(D, [e * [.2, .2, 0], e * [.6, .6, .7], e], [.0010, .0008, .0005], kl(.12, .17, .05, .1), kl(.2, .25, .06, .1), 4)
        for _ in range(26): o = rng.normal(size=3) * [.017, .017, .011]; D.kopie(st, draai(o * 30 + [0, 0, .8], rng.uniform(0, 6)), e + o, rng.uniform(.55, .85), rng.uniform(.75, 1.15))
    return D

def materiaal():
    m = bpy.data.materials.new('bloem'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = next(q for q in n if q.type == 'BSDF_PRINCIPLED'); uit = next(q for q in n if q.type == 'OUTPUT_MATERIAL')
    a = n.new('ShaderNodeAttribute'); a.attribute_name = 'Kleur'; oi = n.new('ShaderNodeObjectInfo'); h = n.new('ShaderNodeHueSaturation'); mr = n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .82; mr.inputs['To Max'].default_value = 1.15; l.new(oi.outputs['Random'], mr.inputs[0]); l.new(mr.outputs[0], h.inputs['Value']); mh = n.new('ShaderNodeMapRange'); mh.inputs['To Min'].default_value = .488; mh.inputs['To Max'].default_value = .512; l.new(oi.outputs['Random'], mh.inputs[0]); l.new(mh.outputs[0], h.inputs['Hue']); l.new(a.outputs['Color'], h.inputs['Color'])
    l.new(h.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .52; p.inputs['Specular IOR Level'].default_value = .3; p.inputs['Sheen Weight'].default_value = .12
    t = n.new('ShaderNodeBsdfTranslucent'); l.new(h.outputs[0], t.inputs[0]); x = n.new('ShaderNodeMixShader'); l.new(a.outputs['Alpha'], x.inputs[0]); l.new(p.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], uit.inputs['Surface']); return m
SOORTEN = dict(echinacea=echinacea, salvia=salvia, achillea=achillea, verbena=verbena, alchemilla=alchemilla)
def bouw(soort, aantal, mat):
    uit = []
    for i in range(aantal): o = SOORTEN[soort]().maak(f'{soort}.{i}'); o.data.materials.append(mat); uit.append(o)
    return uit

if __name__ == '__main__':                 # proefopstelling: vier soorten naast elkaar, kop op 40 cm van de lens
    import sys, os, time; from mathutils import Vector
    HIER = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; m = materiaal(); T = time.time()
    for i, k in enumerate(SOORTEN): o = bouw(k, 1, m)[0]; o.location = (i * 2, 0, 0); S.collection.objects.link(o); print(k, len(o.data.polygons), round(time.time() - T, 1), flush=True)
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = next(q for q in w.node_tree.nodes if q.type == 'BACKGROUND'); e = w.node_tree.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.join(HIER, 'assets', 'licht', 'evening_meadow.exr')); w.node_tree.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .5
    z = bpy.data.objects.new('zon', bpy.data.lights.new('zon', 'SUN')); z.data.energy = 14; z.data.color = (1, .82, .6); z.data.angle = .014; z.rotation_euler = (.9, .2, -.9); S.collection.objects.link(z)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera = c; c.data.lens = 50; c.data.clip_start = .01
    S.render.engine = 'CYCLES'; S.cycles.samples = 40; S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.render.resolution_x = 640; S.render.resolution_y = 640; S.view_settings.view_transform = 'AgX'; S.view_settings.exposure = .2
    try: S.view_settings.look = 'AgX - Medium High Contrast'
    except TypeError as f_: print(f_)
    for i, (k, h) in enumerate(dict(echinacea=.68, salvia=.44, achillea=.74, verbena=1.0, alchemilla=.16).items()):
        p = Vector((i * 2 + .10, -.62, h + .16)); d = Vector((i * 2, 0, h)) - p; c.location = p; c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = os.path.join(HIER, 'renders', f'bloem-{k}.png'); bpy.ops.render.render(write_still=True); print('BEELD', k, round(time.time() - T, 1), flush=True)
