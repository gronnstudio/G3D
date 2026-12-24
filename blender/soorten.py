# Extra borderplanten, met dezelfde bouwstenen als bloemen.py: vingerhoedskruid, zonnehoed, lavendel, hortensia, hosta, ooievaarsbek, duizendknoop, schildblad en prachtriet.
# Assen: z omhoog, maten in meters. Kleur zit in de hoekpunten, de vierde waarde is hoeveel tegenlicht erdoor komt.
import bpy, math, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from bloemen import Deel, kl, mix, draai, rooster, lint, buis, stengel, langs, top, voeten, lancet, eirond, bladkleur, ss, TAU, ster, materiaal
rng = np.random.default_rng(811)
def rgba(c, a): return np.concatenate([c, np.full(c.shape[:-1] + (1,), a)], -1)
def verloop(a, b, door=.5): return lambda t, s: rgba(mix(a, b, np.clip(t * .8 + .2 * np.abs(s), 0, 1)), door)

def klok():                                                            # bloem van vingerhoedskruid, wijst naar +z: buikige buis met lichte, gespikkelde keel
    D = Deel(); z = 14; t = np.linspace(0, 1, 8); k = np.linspace(0, TAU, z, endpoint=False); r = .0028 + .0062 * ss(.05, .7, t) + .0022 * ss(.86, 1, t); T, K = np.meshgrid(t, k, indexing='ij'); R = np.repeat(r[:, None], z, 1) * (1 + .10 * np.cos(K * 5) * ss(.8, 1, T)); L = .036
    v = np.stack([np.cos(K) * R, np.sin(K) * R, T * L + .004 * np.cos(K) * ss(.75, 1, T)], -1); c = mix(mix(kl(.50, .20, .36), kl(.46, .07, .26), ss(0, .5, T)), kl(.66, .34, .50), ss(.82, 1, T)); i, j = np.meshgrid(np.arange(7), np.arange(z), indexing='ij')
    D.erbij(v, rgba(c, .5).reshape(-1, 4), np.stack([i * z + j, i * z + (j + 1) % z, (i + 1) * z + (j + 1) % z, (i + 1) * z + j], -1).reshape(-1, 4))
    for a in np.arange(5) / 5 * TAU: lint(D, kl(math.cos(a) * .0022, math.sin(a) * .0022, -.002), a, .9, .5, .009, .0028, lancet, bladkleur(kl(.05, .11, .03), kl(.10, .18, .05), kl(.14, .22, .08)), 4, 3)
    return D.vast()
def digitalis():
    D = Deel(); b = klok(); G = bladkleur(kl(.045, .100, .028), kl(.090, .165, .050), kl(.15, .23, .10), 9)
    for p, az in zip(*voeten(24, .07)): lint(D, p, az, rng.uniform(.5, 1.1), rng.uniform(-.6, 0), rng.uniform(.20, .34), rng.uniform(.035, .052), lancet, G, 13, 7, gootje=.22, golf=.10, zij=rng.normal() * .2)
    for p, az in zip(*voeten(int(rng.integers(4, 6)), .10)):
        L = rng.uniform(.95, 1.35); s = stengel(p, az, L, rng.uniform(.02, .12), 12, 2.2); buis(D, s, np.linspace(.0055, .0018, 12), kl(.09, .14, .05, .1), kl(.13, .17, .07, .1), 8); voor = rng.uniform(0, TAU)
        for h in np.arange(.12, .48, .06): lint(D, langs(s, h), h * 41, .5, -.6, .16 * (1 - h), .030 * (1 - h), lancet, G, 9, 5, gootje=.25, golf=.1)
        m = 46
        for e in range(m):                                             # open klokken onderaan, knoppen in de top, vooral aan één kant
            h = e / m; a = voor + (e * 2.4 % TAU - math.pi) * .52; g = (1.05 - .25 * h) if h < .62 else max(.12, 1.0 - (h - .62) * 2.6); q = langs(s, .48 + .52 * h); d = kl(math.cos(a), math.sin(a), -.62 + .75 * h); D.kopie(b, draai(d, e), q + kl(math.cos(a), math.sin(a), 0) * .005, g, rng.uniform(.85, 1.12) * (1 if h < .8 else .8))
    return D

def rudbeckia():
    D = Deel(); G = bladkleur(kl(.030, .085, .020), kl(.065, .140, .032), kl(.12, .20, .06), 6); koppen = []
    for o in (.0, .3, .6):
        K = Deel(); n = 13
        for i in range(n): lint(K, kl(math.cos(i / n * TAU) * .007, math.sin(i / n * TAU) * .007, 0), i / n * TAU + rng.normal() * .06, .22 - .3 * o + rng.normal() * .08, -.25 - .7 * o, rng.uniform(.030, .036), .0068, lambda t: (.42 + .58 * ss(0, .5, t)) * (1 - .75 * ss(.72, 1.02, t)), lambda t, s: rgba(mix(mix(kl(.66, .22, .004), kl(.80, .42, .008), ss(0, .4, t)), kl(.86, .54, .03), ss(.5, 1, t) * .5) * (1 - .12 * np.cos(s * 9) ** 2)[..., None], .5), 9, 7, gootje=-.2, ribbel=.05)
        for e in range(120): y = 1 - (e + .5) / 120; a = e * 2.39996; q = math.sqrt(1 - y * y); w = .0009; c_ = kl(math.cos(a) * q * .0085, math.sin(a) * q * .0085, y * .0090); K.erbij(np.array([[w, 0, 0], [0, w, 0], [-w, 0, 0], [0, -w, 0], [0, 0, .0022]]) @ draai(kl(math.cos(a) * q, math.sin(a) * q, y + .3), a).T + c_, np.r_[np.tile([.028, .012, .008, .05], (4, 1)), [[.12, .055, .02, .05]]], None, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]])
        koppen.append(K.vast())
    for p, az in zip(*voeten(34, .13)): lint(D, p, az, rng.uniform(.6, 1.25), rng.uniform(-.5, .1), rng.uniform(.12, .20), rng.uniform(.018, .030), lancet, G, 11, 5, gootje=.25, golf=.1, zij=rng.normal() * .2)
    for p, az in zip(*voeten(int(rng.integers(18, 24)), .12)):
        L = rng.uniform(.42, .68); s = stengel(p, az, L, rng.uniform(.04, .20)); buis(D, s, np.linspace(.0024, .0015, 9), kl(.06, .11, .03, .1), kl(.09, .13, .04, .1), 6); D.kopie(koppen[int(rng.integers(3))], draai(top(s) + rng.normal(size=3) * [.25, .25, 0], rng.uniform(0, 6)), s[-1], rng.uniform(.9, 1.15), rng.uniform(.88, 1.1))
        for h in (.25, .45, .65): lint(D, langs(s, h), rng.uniform(0, TAU), .7, -.4, rng.uniform(.06, .10) * (1.2 - h), .013, lancet, G, 8, 5, gootje=.3)
    return D

def lavendel():
    D = Deel(); st = ster(); st = (st[0], np.c_[st[1][:, :3] * [.55, .62, .92], st[1][:, 3]], st[2], st[3]); G = bladkleur(kl(.115, .155, .095), kl(.175, .220, .140), kl(.22, .27, .18), 2)
    for i in range(260): a = i * 2.4; u = math.sqrt(rng.random()); p = kl(math.cos(a) * u * .15, math.sin(a) * u * .15, rng.uniform(.02, .20) * (1.1 - u * .6)); lint(D, p, a + rng.normal() * .6, rng.uniform(.6, 1.4), rng.uniform(.2, 1.2), rng.uniform(.035, .065), .0019, lancet, G, 5, 3, gootje=.3)
    for p, az in zip(*voeten(62, .11)):
        L = rng.uniform(.36, .52); s = stengel(p, az, L, rng.uniform(.06, .24), 7, 1.4); buis(D, s, np.linspace(.0011, .0008, 7), kl(.12, .17, .09, .1), kl(.16, .20, .12, .1), 4); d = top(s)
        for k in range(8):
            if k == 1 and rng.random() < .6: continue
            q = s[-1] - d * (.052 - k * .0072) - (d * .012 if k == 0 else 0)
            for e in range(6): a = e / 6 * TAU + k * .5; r = draai(d) @ kl(math.cos(a), math.sin(a), .55); D.kopie(st, draai(r, a), q + r * .0010, rng.uniform(.72, .95) * (1 - .045 * k), rng.uniform(.7, 1.15))
    return D

def hortensia():                                                       # Hydrangea arborescens 'Annabelle'
    D = Deel(); B = Deel(); G = bladkleur(kl(.040, .100, .022), kl(.085, .170, .038), kl(.15, .25, .08), 8)
    for a in np.arange(4) / 4 * TAU: lint(B, kl(0, 0, 0), a, .35, -.1, .0092, .0055, lambda t: .15 + np.sin(math.pi * np.clip(t * .82 + .06, 0, 1)) ** .8, lambda t, s: rgba(mix(kl(.50, .58, .30), kl(.78, .78, .68), ss(0, .45, t)), .45), 5, 5, gootje=.15)
    b = B.vast()
    for p, az in zip(*voeten(15, .20)):
        L = rng.uniform(.62, .98); s = stengel(p, az, L, rng.uniform(.10, .42), 9, 1.5); buis(D, s, np.linspace(.0050, .0030, 9), kl(.13, .11, .06, .05), kl(.13, .18, .07, .1), 6); d = top(s); R = rng.uniform(.062, .098); m = int(190 * (R / .08) ** 2)
        for i in range(m): y = 1 - (i + .5) / m * 1.55; a = i * 2.39996; q = math.sqrt(max(0, 1 - y * y)); r = kl(math.cos(a) * q, math.sin(a) * q, y); D.kopie(b, draai(r + rng.normal(size=3) * .16, a), s[-1] + d * R * .45 + r * R * [1, 1, .82] * rng.uniform(.93, 1.03), rng.uniform(.85, 1.15), rng.uniform(.80, 1.08) * (.82 + .18 * ss(-.4, .6, y)))
        for h in np.arange(.22, .95, .125):
            for z in (0, 1): lint(D, langs(s, h), az + h * 12.6 + z * math.pi, rng.uniform(.2, .7), rng.uniform(-.8, -.3), rng.uniform(.10, .155), rng.uniform(.036, .052), eirond, G, 10, 7, gootje=.18, golf=.05, ribbel=.02)
    return D

def hosta(blauw=None):
    D = Deel(); blauw = rng.random() < .5 if blauw is None else blauw; a_, b_, nerf = (kl(.050, .105, .062), kl(.105, .175, .115), kl(.16, .24, .17)) if blauw else (kl(.060, .135, .022), kl(.125, .230, .040), kl(.21, .32, .09))
    def G(t, s): r = np.clip(np.cos(s * math.pi * 6), 0, 1) ** 3 * .35; c = mix(mix(a_, b_, np.clip(.2 + .5 * t + .2 * np.abs(s), 0, 1)), nerf, r); rand = ss(.80, .92, np.abs(s)); return rgba(mix(c, kl(.50, .52, .26), rand * (0 if blauw else .8)), .4)
    for i in range(38):
        f = (i + .5) / 38; a = i * 2.4 + rng.normal() * .15; steel = .10 + .17 * f; e = kl(math.cos(a) * (.04 + .19 * f), math.sin(a) * (.04 + .19 * f), .27 - .15 * f + rng.normal() * .012); buis(D, [kl(0, 0, 0), e * [.45, .45, .62], e], [.0045, .0040, .0032], kl(.10, .17, .06, .2), kl(.13, .21, .08, .2), 5)
        lint(D, e, a, .45 - .5 * f, -.45 - .75 * f, rng.uniform(.17, .24), rng.uniform(.062, .088), lambda t: np.sin(math.pi * np.clip(t, 0, 1) ** .62) ** .75 * (1 - .1 * t) + .02, G, 13, 13, gootje=.20, ribbel=.022, nribbel=6, golf=.03)
    for p, az in zip(*voeten(3, .04)):
        L = rng.uniform(.50, .64); s = stengel(p, az, L, .10); buis(D, s, .0024, kl(.10, .15, .07, .1), kl(.15, .17, .12, .1), 5)
        for k in range(14): a = k * 2.4; lint(D, langs(s, .66 + k * .024), a, .1, -1.0, .030, .0062, eirond, verloop(kl(.40, .32, .52), kl(.62, .55, .72)), 5, 5, gootje=-.7)
    return D

def geranium():                                                        # ooievaarsbek 'Rozanne'
    D = Deel(); B = Deel(); G = bladkleur(kl(.040, .095, .022), kl(.085, .160, .038), kl(.16, .24, .08), 4)
    for a in np.arange(5) / 5 * TAU: lint(B, kl(math.cos(a) * .001, math.sin(a) * .001, 0), a, .45, .05, .0175, .0088, lambda t: .10 + .9 * ss(0, .72, t) * (1 - .30 * ss(.88, 1, t)), lambda t, s: rgba(mix(mix(kl(.62, .60, .80), kl(.13, .085, .50), ss(.08, .45, t)), kl(.24, .06, .46), np.clip(np.cos(s * 14), 0, 1) ** 4 * .45), .5), 7, 7, gootje=.1)
    b = B.vast()
    for i in range(120):
        a = i * 2.4 + rng.normal() * .2; u = .30 * math.sqrt((i + .5) / 120); e = kl(math.cos(a) * u, math.sin(a) * u, .27 - u * .55 + rng.uniform(-.05, .02)); buis(D, [e * [.3, .3, 0], e * [.8, .8, .6], e], .0009, kl(.12, .14, .05, .1), kl(.12, .16, .06, .1), 3)
        for k in np.linspace(-2.1, 2.1, 5): lint(D, e, a + k, .15, -.25, .034 * (1 - .06 * abs(k)), .0105, lambda t: ss(0, .55, t) * (1 - .6 * ss(.7, 1.02, t)) + .1, G, 6, 5, gootje=.12, tand=.10)
    for i in range(32): a = i * 2.4; u = .31 * math.sqrt((i + .5) / 32); e = kl(math.cos(a) * u, math.sin(a) * u, .35 - u * .5 + rng.uniform(-.02, .04)); buis(D, [e * [.6, .6, .5], e], .0009, kl(.12, .15, .05, .1), kl(.13, .16, .06, .1), 3); D.kopie(b, draai(kl(math.cos(a) * .4, math.sin(a) * .4, 1) + rng.normal(size=3) * .2, a), e, rng.uniform(.9, 1.15), rng.uniform(.88, 1.12))
    return D

def persicaria():                                                      # duizendknoop 'Firetail': smalle rode kaarsen
    D = Deel(); st = ster(); st = (st[0], np.c_[np.tile(kl(.50, .035, .10), (len(st[0]), 1)) * (.65 + .6 * st[0][:, 2:3] / .007), np.full(len(st[0]), .4)], st[2], st[3]); G = bladkleur(kl(.040, .095, .022), kl(.090, .165, .040), kl(.17, .24, .09), 9)
    for i in range(74): a = i * 2.4; u = .22 * math.sqrt((i + .5) / 74); e = kl(math.cos(a) * u, math.sin(a) * u, rng.uniform(.10, .44) * (1.15 - u * 2)); buis(D, [e * [.4, .4, 0], e], .0012, kl(.14, .12, .06, .1), kl(.13, .16, .06, .1), 3); lint(D, e, a + rng.normal() * .4, rng.uniform(.2, .8), rng.uniform(-.7, -.2), rng.uniform(.11, .18), rng.uniform(.024, .036), lancet, G, 10, 5, gootje=.22, golf=.08)
    for p, az in zip(*voeten(26, .16)):
        L = rng.uniform(.72, 1.08); s = stengel(p, az, L, rng.uniform(.05, .28), 9); buis(D, s, np.linspace(.0021, .0012, 9), kl(.14, .10, .05, .1), kl(.22, .07, .07, .1), 5); lang = rng.uniform(.075, .115); d = top(s); m = int(lang / .0018)
        for i in range(m): h = i / m; a = i * 2.39996; r = draai(d) @ kl(math.cos(a), math.sin(a), .5); D.kopie(st, draai(r, a), s[-1] - d * lang * (1 - h) + r * .0022, rng.uniform(.55, .72) * (1 - .5 * h ** 3), rng.uniform(.75, 1.2))
    return D

def schildblad():                                                      # Darmera peltata: grote ronde bladeren aan de waterkant
    D = Deel(); nr, na = 9, 73
    for i in range(17):
        a = i * 2.4 + rng.normal() * .2; f = (i + .5) / 17; h = rng.uniform(.62, .84) * (1.05 - .45 * f); afst = .10 + .42 * f; R = rng.uniform(.13, .205); w = np.linspace(-math.pi, math.pi, na); T, W = np.meshgrid(np.linspace(0, 1, nr), w, indexing='ij')
        rr = T * R * (1 + .075 * np.cos(W * 11) + .025 * np.cos(W * 44)); v = np.stack([np.cos(W) * rr, np.sin(W) * rr, R * (.42 * T ** 1.6 - .10) + np.cos(W * 11) * .045 * R * T], -1).reshape(-1, 3); nerf = np.clip(np.cos(W * 11), 0, 1) ** 18
        c = mix(mix(kl(.095, .180, .045), kl(.055, .125, .028), T), kl(.20, .30, .11), nerf * .65) * rng.uniform(.85, 1.15); q = kl(math.cos(a) * afst, math.sin(a) * afst, h); D.erbij(v @ draai(kl(math.cos(a) * .55 * f, math.sin(a) * .55 * f, 1) + rng.normal(size=3) * .12, a).T + q, rgba(c, .42).reshape(-1, 4), rooster(nr, na)); buis(D, [q * [.12, .12, 0], q * [.55, .55, .55], q * [.92, .92, .88], q - [0, 0, R * .10]], [.0085, .0075, .0062, .005], kl(.16, .13, .07, .1), kl(.15, .20, .08, .1), 7)
    return D

def miscanthus():                                                      # prachtriet: hoge fontein met zilverroze pluimen
    D = Deel(); G = lambda t, s: rgba(mix(mix(kl(.075, .130, .030), kl(.150, .205, .055), t), kl(.38, .40, .24), np.exp(-(s / .16) ** 2) * .7), .45)
    for p, az in zip(*voeten(150, .12)): lint(D, p, az, rng.uniform(1.25, 1.52), rng.uniform(-1.1, .5), rng.uniform(.9, 1.55), rng.uniform(.0050, .0078), lambda t: (1 - t ** 3) * (.6 + .4 * ss(0, .2, t)) + .02, G, 12, 3, gootje=.35, bocht=1.9, zij=rng.normal() * .15)
    for p, az in zip(*voeten(13, .10)):
        L = rng.uniform(1.55, 1.95); s = stengel(p, az, L, rng.uniform(.06, .32), 10, 2.2); buis(D, s, np.linspace(.0036, .0018, 10), kl(.13, .17, .06, .1), kl(.26, .20, .11, .1), 5)
        for k in range(15):
            q = langs(s, .90 + .0065 * k); a = k * 2.4; lint(D, q, a, 1.25, .35, rng.uniform(.15, .23), .0034, lambda t: .6 + .5 * np.sin(math.pi * t), verloop(kl(.34, .20, .15), kl(.62, .48, .40), .6), 9, 3, golf=.9, bocht=1.6, zij=rng.normal() * .3)
    return D

SOORTEN = dict(digitalis=(digitalis, 1.0), rudbeckia=(rudbeckia, .55), lavendel=(lavendel, .42), hortensia=(hortensia, .85), hosta=(hosta, .30), geranium=(geranium, .28), persicaria=(persicaria, .85), schildblad=(schildblad, .65), miscanthus=(miscanthus, 1.1))
def bouw(soort, aantal, mat):
    uit = []
    for i in range(aantal): o = SOORTEN[soort][0]().maak(f'{soort}.{i}'); o.data.materials.append(mat); uit.append(o)
    return uit

if __name__ == '__main__':                                             # proefopstelling: alle soorten, elk apart in beeld
    import sys, os, time; from mathutils import Vector
    HIER = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; m = materiaal(); T = time.time()
    kies = [q for q in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) if q in SOORTEN] or list(SOORTEN)
    for i, k in enumerate(kies): o = bouw(k, 1, m)[0]; o.location = (i * 4, 0, 0); S.collection.objects.link(o); print('PLANT', k, len(o.data.polygons), [round(q, 2) for q in o.dimensions], round(time.time() - T, 1), flush=True)
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = next(q for q in w.node_tree.nodes if q.type == 'BACKGROUND'); e = w.node_tree.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.join(HIER, 'assets', 'licht', 'evening_meadow.exr')); w.node_tree.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .5
    z = bpy.data.objects.new('zon', bpy.data.lights.new('zon', 'SUN')); z.data.energy = 14; z.data.color = (1, .82, .6); z.data.angle = .014; z.rotation_euler = (.9, .2, -.9); S.collection.objects.link(z)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera = c; c.data.lens = 50; c.data.clip_start = .01
    S.render.engine = 'CYCLES'; S.cycles.samples = 20; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.render.resolution_x = 420; S.render.resolution_y = 420; S.view_settings.view_transform = 'AgX'; S.view_settings.exposure = .2
    try: S.view_settings.look = 'AgX - Medium High Contrast'
    except TypeError as f_: print(f_)
    os.makedirs(os.path.join(HIER, 'renders', 'soorten'), exist_ok=True)
    for i, k in enumerate(kies):
        h = SOORTEN[k][1]; p = Vector((i * 4 + .25, -h * 2.0 - .35, h * 1.15 + .15)); d = Vector((i * 4, 0, h * .62)) - p; c.location = p; c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = os.path.join(HIER, 'renders', 'soorten', k + '.png'); bpy.ops.render.render(write_still=True); print('BEELD', k, round(time.time() - T, 1), flush=True)
