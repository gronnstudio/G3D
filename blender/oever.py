# Waterplanten voor dichtbij: lisdodde, kattenstaart, gele lis en waterlelie, opgebouwd uit echte plantdelen.
# Gebruikt het gereedschap van bloemen.py (z omhoog, meters, kleur in de hoekpunten, alfa = tegenlicht).
# Losse proef van dichtbij:  blender -b --factory-startup -P blender/oever.py -- <soort,soort> <breedte> <samples>
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bloemen import Deel, kl, mix, draai, rooster, lint, ss, buis, langs, top, lancet, bladkleur, materiaal, TAU
rng = np.random.default_rng(88)

def band(D, as_, az, breed, dik, kleur, twist=0., nt=22, k=10):
    """lang blad met dikte: lensvormige doorsnede die langs de as draait. kleur(t, s, onder) -> rgb"""
    t0 = np.linspace(0, 1, len(as_)); t = np.linspace(0, 1, nt); p = np.stack([np.interp(t, t0, as_[:, i]) for i in range(3)], 1); tg = np.gradient(p, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-12
    a = az + twist * t; q = np.stack([-np.sin(a), np.cos(a), 0 * a], 1); q -= tg * (q * tg).sum(1, keepdims=True); q /= np.linalg.norm(q, axis=1, keepdims=True); n = np.cross(tg, q)
    h = np.linspace(0, TAU, k, endpoint=False); w, d = breed(t), breed(t) * dik; T, H = np.meshgrid(t, h, indexing='ij'); s = np.cos(H); o = np.sin(H)
    v = p[:, None] + q[:, None] * (s * w[:, None])[..., None] + n[:, None] * ((o - .45 * (1 - s ** 2)) * d[:, None])[..., None]
    i, j = np.meshgrid(np.arange(nt - 1), np.arange(k), indexing='ij'); f = np.stack([i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j], -1).reshape(-1, 4)
    D.erbij(v, np.concatenate([kleur(T, s, o), np.full(T.shape + (1,), .28)], -1).reshape(-1, 4), f)
def zwaai(voet, az, L, uit, boog, knik=0., n=26):
    """as van een lang blad: eerst recht omhoog, dan overhangend; booglengte blijft L"""
    t = np.linspace(0, 1, n); h = math.pi / 2 - uit - boog * t ** 3.2 - knik * ss(.70, .76, t); dt = L / (n - 1); r = np.r_[0, np.cumsum(np.cos((h[1:] + h[:-1]) / 2) * dt)]; z = np.r_[0, np.cumsum(np.sin((h[1:] + h[:-1]) / 2) * dt)]; w = np.sin(t * 4 + az * 7) * L * .010 * t
    return np.asarray(voet) + np.stack([np.cos(az) * r - np.sin(az) * w, np.sin(az) * r + np.cos(az) * w, z], 1)
def zwaardkleur(a, b, dor, punt, nerven=7):
    """blad met evenwijdige nerven en een verdroogde punt"""
    f1, f2 = rng.uniform(0, 9, 2); licht = rng.uniform(.82, 1.18)
    def k(t, s, o):
        c = mix(a, b, np.clip(.25 + .55 * t + .12 * np.sin(t * 23 + f1) + .10 * o, 0, 1)); ner = .5 + .5 * np.cos(s * math.pi * nerven); c = c * (1 - .16 * ner)[..., None] * licht; c = mix(c, kl(.20, .20, .10) * licht, ss(.12, .0, t) * .8)
        return mix(c, dor, np.clip(ss(1 - punt, 1 - punt * .35, t + .05 * np.sin(s * 5 + f2)), 0, 1))
    return k
def pluis(D, as_, straal, n, lang, dun, c0, c1, op=.35):
    """vacht van korte haartjes rond een as: geeft de fluwelen rand van een sigaar"""
    u = rng.random(n); i = u * (len(as_) - 1); j = np.minimum(i.astype(int), len(as_) - 2); p = as_[j] + (as_[j + 1] - as_[j]) * (i - j)[:, None]; tg = as_[j + 1] - as_[j]; tg /= np.linalg.norm(tg, axis=1, keepdims=True); a = rng.uniform(0, TAU, n)
    x = np.cross(tg, kl(.31, .95, .05)); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(tg, x); r = x * np.cos(a)[:, None] + y * np.sin(a)[:, None]; zij = np.cross(tg, r); R = np.interp(u, np.linspace(0, 1, len(straal)), straal)[:, None]; b = p + r * R * .96
    d = r + tg * (op + rng.normal(size=(n, 1)) * .3) + zij * rng.normal(size=(n, 1)) * .3; L = lang * rng.uniform(.5, 1.2, (n, 1)); v = np.stack([b - zij * dun, b + zij * dun, b + d * L], 1).reshape(-1, 3); m = rng.random(n); c = mix(c0, c1, m); D.erbij(v, np.c_[np.repeat(c, 3, 0) * np.tile([.75, .75, 1.15], n)[:, None], np.full(3 * n, .25)], None, np.arange(3 * n).reshape(-1, 3))
def aar(D, as_, straal, c0, c1, z=36, korrel=.05):
    """dicht bezette aar: rond lichaam met fijne korrel in vorm en kleur"""
    n = len(as_); tg = np.gradient(as_, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); x = np.cross(tg, kl(.31, .95, .05)); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(tg, x); h = np.linspace(0, TAU, z, endpoint=False)
    g = rng.normal(size=(n, z)); vlek = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, 9), rng.normal(size=9))[:, None] * .5 + np.cos(h * 2 + rng.uniform(0, 6))[None] * .25; r = straal[:, None] * (1 + korrel * g + .025 * vlek)
    v = as_[:, None] + (np.cos(h)[None, :, None] * x[:, None] + np.sin(h)[None, :, None] * y[:, None]) * r[..., None]; c = mix(c0, c1, np.clip(.45 + .22 * g + .30 * vlek, 0, 1)); i, j = np.meshgrid(np.arange(n - 1), np.arange(z), indexing='ij')
    D.erbij(v, np.concatenate([c, np.full((n, z, 1), .06)], -1).reshape(-1, 4), np.stack([i * z + j, i * z + (j + 1) % z, (i + 1) * z + (j + 1) % z, (i + 1) * z + j], -1).reshape(-1, 4))
def stuk(as_, a, b, n):
    t0 = np.linspace(0, 1, len(as_)); return np.stack([np.interp(np.linspace(a, b, n), t0, as_[:, i]) for i in range(3)], 1)

def lisdodde(voet, tip):
    """Typha: scheuten met bladeren in een waaier. De toppen van de bloeistengels liggen vast (de libel rust erop)."""
    D = Deel(); G = (kl(.050, .105, .045), kl(.105, .175, .070)); dor = kl(.34, .24, .115)
    def scheut(p, m, hoog):
        vlak = rng.uniform(0, TAU)
        for i in range(m):
            u = i / max(1, m - 1); az = vlak + (i % 2) * math.pi + rng.normal() * .16; L = hoog * rng.uniform(.80, 1.08) * (1 - .22 * (1 - u)); w = rng.uniform(.0058, .0086); oud = i < 2
            knik = rng.uniform(.8, 1.5) if rng.random() < .13 else 0
            as_ = zwaai(p + kl(math.cos(az), math.sin(az), 0) * .007 * (1.3 - u), az, L * (.62 if oud and rng.random() < .6 else 1), rng.uniform(.015, .05) + .075 * (1 - u), rng.uniform(.10, .42), knik)
            band(D, as_, az, lambda t: w * (1.25 - .35 * ss(0, .3, t)) * (1 - ss(.55, 1.0, t) * .96), .26, zwaardkleur(*((dor * .8, dor) if oud and rng.random() < .5 else G), dor, rng.uniform(.04, .16)), rng.uniform(-1.5, 1.5), 34)
    for p, e in zip(voet, tip):
        scheut(p, int(rng.integers(5, 8)), 1.30); d = e - p; H_ = np.linalg.norm(d); t = np.linspace(0, 1, 40)[:, None]; zij = kl(-d[1], d[0], 0) * .25; s = p + d * t + zij * np.sin(t * math.pi) * .25
        buis(D, stuk(s, 0, 1 - .02 / H_, 24), np.linspace(.0040, .0022, 24), kl(.075, .13, .045, .1), kl(.13, .17, .065, .1), 9); man, gat, vrouw = rng.uniform(.095, .125), rng.uniform(.018, .034), rng.uniform(.145, .185)
        a = stuk(s, 1 - man / H_, 1, 40); r = .0046 * (1 - .55 * np.linspace(0, 1, 40) ** 2.2); aar(D, a, r, kl(.20, .115, .035), kl(.36, .235, .085), 18, .14); pluis(D, a, r, 1500, .0030, .00022, kl(.24, .145, .045), kl(.50, .36, .15), .5)
        b1 = 1 - (man + gat) / H_; a = stuk(s, b1 - vrouw / H_, b1, 130); u = np.linspace(0, 1, 130); r = .0112 * rng.uniform(.92, 1.08) * (np.clip(1 - (2 * u - 1) ** 14, 0, 1) ** .5 * .93 + .07) * (1 + .03 * np.sin(u * 3)); aar(D, a, r, kl(.028, .011, .005), kl(.070, .029, .011), 44, .022); pluis(D, a, r, 5200, .0013, .00016, kl(.036, .014, .006), kl(.100, .044, .017), .15)
    for _ in range(8): a = rng.uniform(0, TAU); r = rng.uniform(.03, .13); scheut(kl(math.cos(a) * r, math.sin(a) * r, 0), int(rng.integers(5, 8)), rng.uniform(1.0, 1.34))
    return D

ROZE = (kl(.33, .020, .20), kl(.60, .11, .42))
def bloempje(stand):
    """kattenstaartbloem langs +z: geribde kelkbuis, zes gekreukte kroonblaadjes, meeldraden. stand: 0 knop, 1 open, 2 uitgebloeid"""
    D = Deel(); h = np.linspace(0, TAU, 12, endpoint=False); zs = np.array([0, .0018, .0042, .0058]); rr = np.array([.0006, .0012, .0014, .0016]) * (1.1 if stand == 2 else 1); rib = 1 + .12 * np.cos(h * 6); v = np.stack([np.outer(rr, np.cos(h) * rib), np.outer(rr, np.sin(h) * rib), np.outer(zs, np.ones(12))], -1)
    c0, c1 = (kl(.10, .12, .045), kl(.21, .055, .085)) if stand < 2 else (kl(.13, .075, .035), kl(.17, .050, .045)); D.erbij(v, np.c_[np.repeat(mix(c0, c1, zs / .0058), 12, 0) * np.tile(.8 + .25 * np.cos(h * 6), 4)[:, None], np.full(48, .15)], [[i * 12 + j, i * 12 + (j + 1) % 12, (i + 1) * 12 + (j + 1) % 12, (i + 1) * 12 + j] for i in range(3) for j in range(12)])
    if stand == 0: buis(D, [[0, 0, .0050], [0, 0, .0068], [0, 0, .0082]], [.0015, .0014, .0002], kl(.25, .03, .13, .3), kl(.42, .05, .27, .4), 7)
    if stand == 1:
        for i in range(6):
            az = i / 6 * TAU + rng.normal() * .10; toon = rng.uniform(.85, 1.12); fase = rng.uniform(0, 6)
            def kleur(t, s): ner = np.exp(-(s / .16) ** 2) * (1 - .5 * t) + .35 * np.clip(np.cos(s * 9), 0, 1) ** 4 * (1 - t); return np.concatenate([mix(mix(ROZE[1], ROZE[0], .35 * (1 - t)), ROZE[0], np.clip(ner, 0, 1) * .75) * toon, np.full(t.shape + (1,), .55)], -1)
            lint(D, kl(math.cos(az) * .0013, math.sin(az) * .0013, .0056), az, rng.uniform(.35, .75), rng.uniform(-.45, .15), rng.uniform(.0078, .0100), rng.uniform(.0024, .0031), lambda t: (.22 + .78 * ss(.05, .62, t)) * (1 - .62 * ss(.80, 1.0, t)), kleur, 6, 5, gootje=.22, ribbel=.13, nribbel=2, golf=.20 * math.cos(fase), tand=.03, zij=rng.normal() * .25)
        for i in range(6): a = i * 2.4; l = rng.uniform(.0030, .0062); e = kl(math.cos(a) * .0016, math.sin(a) * .0016, .0055 + l); buis(D, [[math.cos(a) * .0007, math.sin(a) * .0007, .005], e], [.00013, .00010], [*ROZE[1], .4], [*ROZE[1], .4], 3); buis(D, [e, e + [0, 0, .0006]], [.00034, .0002], kl(.10, .11, .03, .1), kl(.30, .27, .05, .1), 3)
    if stand == 2 and rng.random() < .8: [lint(D, kl(0, 0, .0055), a, 1.1, 1.6, .0045, .0009, lancet, lambda t, s: np.concatenate([np.broadcast_to(kl(.20, .055, .10), t.shape + (3,)), np.full(t.shape + (1,), .3)], -1), 4, 3, golf=.5) for a in rng.uniform(0, TAU, 3)]
    return D.vast()
def kattenstaart(voet, tip):
    """Lythrum salicaria: kantige stengels, kruiswijs blad, lange aren van bloemkransen die van onder naar boven opengaan"""
    D = Deel(); open_, knop, op = [bloempje(1) for _ in range(6)], [bloempje(0) for _ in range(2)], [bloempje(2) for _ in range(3)]; G = lambda l: bladkleur(kl(.040, .095, .026) * l, kl(.085, .160, .042) * l, kl(.15, .22, .08), 8, door=.42)
    def tak(s, L, lengte, dik, blad=True):
        nk = int(lengte / .0122); begin = 1 - lengte / L
        for m in range(nk):
            h = m / nk; q = langs(s, begin + (1 - begin) * h); d = langs(s, min(1, begin + (1 - begin) * h + .03)) - langs(s, begin + (1 - begin) * h - .03); d /= np.linalg.norm(d); x = np.cross(d, kl(.31, .95, .05)); x /= np.linalg.norm(x); y = np.cross(d, x); maat = dik * (1.05 - .42 * h ** 2); a0 = m * 1.571
            for zz in (0, 1):                                          # schutblad onder elk toefje
                a = a0 + zz * math.pi; r = x * math.cos(a) + y * math.sin(a); lint(D, q, math.atan2(r[1], r[0]), .75, -.1, (.026 * (1 - h) + .006) * dik, (.0046 * (1 - h) + .0015) * dik, lancet, G(1.05), 6, 5, gootje=.25)
                for e in np.linspace(-.70, .70, 4 if h < .80 else 3):
                    if rng.random() < .10: continue
                    b = a + e + rng.normal() * .16; r = x * math.cos(b) + y * math.sin(b) + d * (.30 + .65 * h + rng.normal() * .12); g = h + rng.normal() * .07; kies = knop[int(rng.integers(2))] if g > .84 else op[int(rng.integers(3))] if g < .10 or rng.random() < .10 else open_[int(rng.integers(6))]
                    D.kopie(kies, draai(r, rng.uniform(0, 6)), q + r / np.linalg.norm(r) * .0014 + d * rng.uniform(-.0035, .0035), maat * rng.uniform(.82, 1.18), rng.uniform(.74, 1.18))
    for p, e in zip(voet, tip):
        d = e - p; L = np.linalg.norm(d); t = np.linspace(0, 1, 22)[:, None]; uit = kl(d[0], d[1], 0); s = p + kl(0, 0, d[2]) * t + uit * t ** 1.6 + np.cross(uit, kl(0, 0, 1)) * np.sin(t * 5) * .05
        buis(D, s, np.linspace(.0034, .0011, 22), kl(.13, .060, .030, .1), kl(.10, .115, .045, .1), 4); lengte = rng.uniform(.24, .34); tak(s, L, lengte, 1.)
        for m, h in enumerate(np.arange(.10, 1 - lengte / L - .01, .048)):
            for zz in (0, 1):
                a = m * 1.571 + zz * math.pi + rng.normal() * .14; hoog = 1 - .45 * h; dor = h < .22 and rng.random() < .5; lint(D, langs(s, h), a, rng.uniform(.45, .85), rng.uniform(-.75, -.15), rng.uniform(.060, .088) * hoog, rng.uniform(.0078, .0108) * hoog, lambda t: np.maximum(lancet(t), .55 * ss(.12, .0, t)), bladkleur(kl(.20, .10, .03), kl(.27, .17, .05), kl(.2, .15, .06)) if dor else G(rng.uniform(.85, 1.15)), 11, 7, gootje=.30, golf=.10, zij=rng.normal() * .22)
                if h > .42 and rng.random() < .20:                     # zijtakjes met een kleine aar
                    l = rng.uniform(.10, .17); q = langs(s, h); u = np.linspace(0, 1, 10)[:, None]; z = q + kl(math.cos(a), math.sin(a), 0) * l * .42 * np.sin(u * 1.5) + kl(0, 0, 1) * l * u ** 1.15; buis(D, z, np.linspace(.0014, .0008, 10), kl(.12, .075, .035, .1), kl(.10, .115, .045, .1), 4); tak(z, l, l * .62, .78)
    return D

def iris(voet, tip):
    """gele lis in de zomer: zwaardvormige waaiers en zaaddozen"""
    D = Deel(); G = (kl(.040, .100, .034), kl(.095, .175, .052)); dor = kl(.36, .25, .11); n = 8
    for i in range(n):
        a = i * 2.4; r = .125 * math.sqrt((i + .4) / n); p = kl(math.cos(a) * r, math.sin(a) * r, 0); vlak = rng.uniform(0, TAU); m = int(rng.integers(5, 8))
        for k in range(m):
            u = (k + .5) / m * 2 - 1; az = vlak + (0 if u > 0 else math.pi); L = rng.uniform(.80, 1.08) * (1 - .30 * abs(u)); w = rng.uniform(.0080, .0120); as_ = zwaai(p + kl(math.cos(vlak), math.sin(vlak), 0) * u * .034, az + rng.normal() * .25, L, .03 + .30 * abs(u), rng.uniform(.10, .85), 1.1 if rng.random() < .10 else 0)
            band(D, as_, vlak + math.pi / 2, lambda t: w * (.80 + .30 * np.sin(math.pi * np.clip(t * .9 + .1, 0, 1))) * (1 - ss(.62, 1.0, t) * .97), .13, zwaardkleur(*((dor * .7, dor) if abs(u) > .8 and rng.random() < .35 else G), dor, rng.uniform(.02, .13), 5), rng.uniform(-.5, .5), 28)
    for p, e in zip(voet, tip):
        t = np.linspace(0, 1, 14)[:, None]; e = p + (e - p) * .86; s = p + (e - p) * t; buis(D, s, np.linspace(.0044, .0026, 14), kl(.07, .125, .04, .1), kl(.10, .16, .05, .1), 8)
        for h in (.80, .90, .985):
            a = rng.uniform(0, TAU); q = langs(s, h); u = np.linspace(0, 1, 12); l = rng.uniform(.050, .066); d = kl(math.cos(a), math.sin(a), 0); as_ = q + d * (.012 + l * .62 * np.sin(u * 1.2))[:, None] + kl(0, 0, 1) * (.020 + l * (.55 * u - .55 * u ** 2.2))[:, None]; buis(D, [q, q + d * .008 + [0, 0, .012], as_[0]], .0014, kl(.09, .15, .045, .1), kl(.10, .16, .05, .1), 5)
            buis(D, as_, .0075 * np.sin(math.pi * np.clip(u * .92 + .05, 0, 1)) ** .6, kl(.085, .150, .045, .12), kl(.15, .19, .07, .12), 9); lint(D, q, a, 1.3, .5, .045, .006, lancet, bladkleur(dor * .7, dor, dor), 6, 3, gootje=.6)
    return D

def lelieblad(D, c, R, spin):
    """drijvend blad met spleet, straalnerven en een licht opkrullende, soms rode rand"""
    nr, na = 13, 73; gat = rng.uniform(.10, .20); w = np.linspace(gat, TAU - gat, na); t = np.linspace(0, 1, nr) ** .8; T, W = np.meshgrid(t, w, indexing='ij'); f = rng.uniform(0, 6, 4); rand = 1 + .018 * np.sin(W * 5 + f[0]) + .010 * np.sin(W * 11 + f[1]); spleet = 1 - .16 * np.exp(-((np.minimum(W, TAU - W) - gat) / .10) ** 2); r = T * R * rand * spleet
    krul = ss(.80, 1., T) * (.045 + .055 * np.clip(np.sin(W * 2 + f[2]) + .4 * np.sin(W * 7 + f[3]), 0, 1.4)) * R; v = np.stack([np.cos(W + spin) * r, np.sin(W + spin) * r, .0015 + krul + .0025 * np.sin(W * 3 + f[1]) * T + .0010 * np.cos(W * 17) * T * (1 - T)], -1) + c
    ner = np.clip(np.cos(W * 9.5), 0, 1) ** 26 * (1 - .75 * T) + .5 * np.exp(-(T / .06) ** 2); vlek = np.sin(W * 3 + f[0]) * np.sin(T * 6 + f[1]) * .5 + np.sin(W * 8 + f[3]) * np.sin(T * 13) * .22; oud = rng.random(); a, b = mix(kl(.014, .044, .011), kl(.036, .058, .012), oud ** 2), mix(kl(.034, .086, .019), kl(.078, .098, .020), oud ** 2)
    k = mix(a, b, np.clip(.45 + .5 * vlek + .2 * T, 0, 1)); k = mix(k, kl(.14, .19, .06), np.clip(ner, 0, 1) * .55); k = mix(k, kl(.17, .055, .025), ss(.90, 1., T + .03 * vlek) * (.75 if rng.random() < .6 else .25))
    for _ in range(int(rng.integers(0, 5))): wx, tx, g = rng.uniform(0, TAU), rng.uniform(.4, .98), rng.uniform(.03, .08); k = mix(k, kl(.16, .095, .03), np.exp(-(((W - wx) * T) ** 2 + (T - tx) ** 2) / g ** 2) * .85)
    D.erbij(v, np.concatenate([k, np.full(T.shape + (1,), .10)], -1).reshape(-1, 4), rooster(nr, na))
def lelie(*_):
    """Nymphaea alba: bladeren die om elkaar heen drijven en een bloem met vier kransen spitse bladen"""
    D = Deel()
    for k in range(7): a = k * 2.4 + .3; r = .13 * math.sqrt(k) * 1.25; lelieblad(D, kl(math.cos(a) * r, -math.sin(a) * r, .001 + k * .0022), rng.uniform(.085, .135), rng.uniform(0, 6))
    c = kl(.1, -.05, .020)
    for ring, (m, p0, p1, L, W) in enumerate([(5, .05, .55, .060, .0135), (9, .25, .85, .058, .0125), (8, .60, 1.15, .050, .0115), (7, .95, 1.40, .040, .0090)]):
        for k in range(m):
            def kleur(t, s): wit = mix(kl(.80, .78, .72), kl(.86, .84, .82), t); wit = mix(wit, kl(.62, .70, .40), ss(.30, 0, t) * .6); return np.concatenate([wit * (1 - .07 * np.clip(np.cos(s * 14), 0, 1))[..., None], np.full(t.shape + (1,), .45)], -1) if ring else np.concatenate([mix(wit, kl(.16, .20, .07), .55 * np.exp(-(s / .5) ** 2)), np.full(t.shape + (1,), .3)], -1)
            az = k / m * TAU + ring * .37 + rng.normal() * .06; lint(D, c + kl(math.cos(az), math.sin(az), 0) * .006, az, p0 + rng.normal() * .06, p1 + rng.normal() * .1, L * rng.uniform(.93, 1.07), W, lambda t: np.sin(math.pi * np.clip(t * .90 + .10, 0, 1) ** .85) ** .75, kleur, 12, 7, gootje=.45)
    for i in range(60): a = i * 2.4; u = math.sqrt(i / 60); d = kl(math.cos(a) * (.15 + .65 * u), math.sin(a) * (.15 + .65 * u), 1); l = .013 + .007 * u; b = c + kl(math.cos(a), math.sin(a), 0) * .008 * u; buis(D, [b, b + d * l * .5, b + d * l + kl(-math.cos(a), -math.sin(a), 0) * .002], [.0009, .0008, .0003], kl(.72, .42, .02, .3), kl(.82, .55, .04, .3), 4)
    return D

def wasmateriaal():
    """drijfblad en lelie: gladde waslaag"""
    m = materiaal(); m.name = 'was'; p = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); p.inputs['Roughness'].default_value = .27; p.inputs['Specular IOR Level'].default_value = .5; p.inputs['Sheen Weight'].default_value = 0; return m
SOORTEN = dict(lisdodde=lisdodde, kattenstaart=kattenstaart, iris=iris, lelie=lelie)
def assen(a): a = np.asarray(a, float); return np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1)          # van planten.py (y omhoog) naar Blender
def bouw(soort, i, merk, mat):
    """merk = (voeten, toppen) van de plaatshouder, zodat elke pol even groot blijft en op zijn plek staat"""
    global rng; rng = np.random.default_rng([88, list(SOORTEN).index(soort), i]); import bloemen; bloemen.rng = np.random.default_rng([89, i]); o = SOORTEN[soort](*(assen(q) for q in merk)).maak(f'{soort}.oever.{i}'); o.data.materials.append(mat); return o

if __name__ == '__main__':
    import time, planten; from mathutils import Vector
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; WIE = arg[0].split(',') if arg else list(SOORTEN); B = int(arg[1]) if len(arg) > 1 else 640; HIER = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; T = time.time(); mo, mw = materiaal(), wasmateriaal()
    for k in WIE:
        q = planten.Plant(); getattr(planten, k)(q); o = bouw(k, 0, getattr(q, 'merk', ([[0, 0, 0]], [[0, 1, 0]])), mw if k == 'lelie' else mo); o.location = (list(SOORTEN).index(k) * 5, 0, 0); S.collection.objects.link(o); print('PLANT', k, len(o.data.polygons), [round(x, 2) for x in o.dimensions], round(time.time() - T, 1), flush=True)
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = next(q for q in w.node_tree.nodes if q.type == 'BACKGROUND'); e = w.node_tree.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.join(HIER, 'assets', 'licht', 'evening_meadow.exr')); w.node_tree.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .42
    z = bpy.data.objects.new('zon', bpy.data.lights.new('zon', 'SUN')); z.data.energy = 26; z.data.color = (1, .79, .54); z.data.angle = .014; hg, az = math.radians(33), math.radians(-66); z.rotation_euler = Vector((math.sin(az) * math.cos(hg), math.cos(az) * math.cos(hg), math.sin(hg))).to_track_quat('Z', 'Y').to_euler(); S.collection.objects.link(z)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera = c; c.data.clip_start = .01
    S.render.engine = 'CYCLES'; S.cycles.samples = int(arg[2]) if len(arg) > 2 else 40; S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.render.resolution_x = B; S.render.resolution_y = B; S.view_settings.view_transform = 'AgX'; S.view_settings.exposure = .25; S.view_settings.look = 'AgX - Medium High Contrast'
    BLIK = dict(lisdodde=[(.9, 1.05, 45), (2.2, .7, 45)], kattenstaart=[(.55, .95, 45), (2.0, .65, 45)], iris=[(1.7, .55, 45)], lelie=[(.6, .0, 35)])
    for k in WIE:
        for j, (af, h, lens) in enumerate(BLIK[k]):
            x = list(SOORTEN).index(k) * 5; p = Vector((x + .1, -af, h + (.55 if k == 'lelie' else .18))); c.data.lens = lens; c.location = p; c.rotation_euler = (Vector((x, 0, h)) - p).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = os.path.join(HIER, 'renders', f'oever-{k}-{j}.png'); bpy.ops.render.render(write_still=True); print('BEELD', k, j, round(time.time() - T, 1), flush=True)
