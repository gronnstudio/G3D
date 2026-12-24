# De tekentafel op de vlonder: schragentafel met het beplantingsplan, fotokaarten en gereedschap. Potten met borderplanten aan beide zijden.
# Papierwerk komt uit gereedschap-tafel.mjs. Alle maten in meters; het blad helt naar de vijver, waar de camera vandaan komt.
import bpy, os, math
import numpy as np
from mathutils import Matrix, Vector
MIDDEN, HOOG, HELT, BLAD = Vector((7.46, 9.32, .176)), .80, math.radians(11), (1.80, 1.00)     # plek op de vlonder, hoogte van het blad, helling, breedte en diepte


def bouw(A, S, Bouw, obj, fotomat, haal, zet, LIB):
    eigen = np.random.default_rng(41); nieuw = []; pen = Matrix.Translation(MIDDEN + Vector((0, 0, HOOG))) @ Matrix.Rotation(HELT, 4, 'X')
    eik, *_ = fotomat('eik', 'oak_wood_planks', 1.3, True, (.74, .80, .56), .45, .25, .12)

    def leg(naam, b, m, glad=False): obj(naam, b.v, b.f, m, glad); o = bpy.data.objects[naam]; nieuw.append(o); return o

    # blad van vijf delen met smalle naden, en een lijst onderaan die het papier tegenhoudt
    b = Bouw(); d = BLAD[1] / 5
    for k in range(5): b.blok((0, -BLAD[1] / 2 + d * (k + .5), -.016), (BLAD[0] + eigen.uniform(-.006, .006), d - .003, .032), 0, .003)
    b.blok((0, -BLAD[1] / 2 - .009, .004), (BLAD[0], .018, .052), 0, .003)
    leg('tafelblad', b, eik).matrix_world = pen
    # twee schragen: schuine poten met een dwarsregel, bovenaan tegen het blad
    for kant in (-1, 1):
        b = Bouw(); x = kant * .62
        for y in (-1, 1):
            for z in (-1, 1):
                boven, onder = Vector((x + z * .035, y * .30, -.06 + y * .30 * math.tan(HELT))), Vector((x + z * .035 + kant * .05, y * .43, -HOOG)); as_ = onder - boven
                q = Bouw(); q.blok((0, 0, 0), (.042, .058, as_.length), 0, .004); R = as_.to_track_quat('Z', 'Y').to_matrix(); m_ = (boven + onder) / 2
                b.f += [[i + b.n for i in f] for f in q.f]; b.v += [tuple(R @ Vector(v) + m_) for v in q.v]; b.n += q.n
        b.blok((x + kant * .034, 0, -HOOG * .66), (.03, .76, .05), 0, .004)
        leg('schraag', b, eik).matrix_world = Matrix.Translation(MIDDEN + Vector((0, 0, HOOG)))
        b = Bouw(); b.blok((x, 0, -.057), (.07, .86, .05), 0, .004); leg('ligger', b, eik).matrix_world = pen
    b = Bouw(); b.blok((0, .30, -HOOG * .64), (1.36, .035, .06), 0, .004); leg('dwars', b, eik).matrix_world = Matrix.Translation(MIDDEN + Vector((0, 0, HOOG)))

    def verf(naam, kleur, ruw=.5, metaal=0.):
        m = bpy.data.materials.new(naam); m.use_nodes = True; p = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value = (*kleur, 1); p.inputs['Roughness'].default_value = ruw; p.inputs['Metallic'].default_value = metaal; return m

    def papier(naam, bestand, x, y, br, ho, draai, laag, krul=.004):
        nx, ny = 24, 18; v, f, uv = [], [], []
        for j in range(ny + 1):
            for i in range(nx + 1):
                a, c = i / nx, j / ny; hoek = max(0, abs(a - .5) * 2 - .72) * max(0, abs(c - .5) * 2 - .60) * 9
                v.append(((a - .5) * br, (c - .5) * ho, laag + krul * hoek + .0006 * math.sin(a * 9 + c * 5 + x * 7))); uv.append((a, c))
        for j in range(ny):
            for i in range(nx): q = j * (nx + 1) + i; f.append([q, q + 1, q + nx + 2, q + nx + 1])
        me = bpy.data.meshes.new(naam); me.from_pydata(v, [], f); laagje = me.uv_layers.new(name='UV')
        for lus in me.loops: laagje.data[lus.index].uv = uv[lus.vertex_index]
        for g in me.polygons: g.use_smooth = True
        m = bpy.data.materials.new(naam); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = next(q for q in n if q.type == 'BSDF_PRINCIPLED'); t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(A, 'tafel', bestand)); h = n.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value = .50 if bestand.endswith('png') else .72; h.inputs['Saturation'].default_value = 1.25; l.new(t.outputs[0], h.inputs['Color']); l.new(h.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .62 if bestand.endswith('png') else .34
        me.materials.append(m); o = bpy.data.objects.new(naam, me); S.collection.objects.link(o); o.matrix_world = pen @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(draai), 4, 'Z'); nieuw.append(o); return o

    papier('plan', 'plan.png', -.02, .015, .84, .594, -1.2, .0022, .010)                      # A1
    for naam, x, y, hoek, laag in (('elsloo1', -.70, .27, 5, .002), ('plant1', -.64, .05, -7, .004), ('elsloo2', -.71, -.19, 3, .002), ('geulle', .68, .29, -4, .002), ('plant3', .72, .06, 6, .004), ('beek', .66, -.17, -3, .002), ('plant2', .60, -.37, 8, .0035)):
        papier('kaart-' + naam, f'kaart-{naam}.jpg', x, y, .264, .193, hoek, laag, .006)

    def staaf(naam, r, l, x, y, z, draai, m, kant=6, punt=0.):                               # potlood en papierrol liggen op het blad
        v, f = [], []
        for z_, q in ((0, r), (l, r)) + (((l + punt, r * .12),) if punt else ()): v += [(z_ - l / 2, math.cos(i / kant * 6.2832) * q, math.sin(i / kant * 6.2832) * q) for i in range(kant)]
        n = len(v) // kant; f = [[a * kant + i, a * kant + (i + 1) % kant, (a + 1) * kant + (i + 1) % kant, (a + 1) * kant + i] for a in range(n - 1) for i in range(kant)] + [list(range(kant))[::-1], list(range((n - 1) * kant, n * kant))]
        obj(naam, v, f, m, kant > 8); o = bpy.data.objects[naam]; o.matrix_world = pen @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(draai), 4, 'Z'); nieuw.append(o); return o
    oranje, zwart, wit, staal = verf('potlood', (1., .093, .001), .35), verf('zwart', (.012, .012, .012), .4), verf('rol', (.80, .77, .69), .7), verf('staal', (.62, .62, .60), .28, 1.)
    staaf('potlood', .0042, .165, .15, -.20, .0075, 28, oranje, 6); p_ = pen @ Matrix.Translation((.15, -.20, .0075)) @ Matrix.Rotation(math.radians(28), 4, 'Z')
    staaf('punt', .0040, .001, 0, 0, 0, 0, wit, 6, .016).matrix_world = p_ @ Matrix.Translation((.083, 0, 0)); staaf('stift', .0042, .010, 0, 0, 0, 0, zwart, 6).matrix_world = p_ @ Matrix.Translation((-.088, 0, 0))
    staaf('papierrol', .026, .66, -.08, .43, .028, 1.5, wit, 28); staaf('band', .0266, .03, -.08, .43, .028, 1.5, oranje, 28)
    b = Bouw(); b.blok((0, 0, .003), (.31, .030, .004), 0, .001); leg('liniaal', b, staal).matrix_world = pen @ Matrix.Translation((-.16, -.335, 0)) @ Matrix.Rotation(math.radians(-4), 4, 'Z')
    for bron, x, y, s, draai in (('garden_gloves_01', .36, .41, .62, 25), ('trowel_01', -.50, -.41, .85, 78)):                      # gescand gereedschap
        o0 = max(haal(bron, r'.'), key=lambda q: len(q.data.polygons)); o = bpy.data.objects.new(bron, o0.data); c = np.array([tuple(q) for q in o0.bound_box]); laagst = c.min(0)[2]; mid = (c.min(0) + c.max(0)) / 2; print('GEREEDSCHAP', bron, np.round(c.max(0) - c.min(0), 2))
        o.matrix_world = pen @ Matrix.Translation((x, y, .002)) @ Matrix.Rotation(math.radians(draai), 4, 'Z') @ Matrix.Scale(s, 4) @ Matrix.Translation((-mid[0], -mid[1], -laagst)); S.collection.objects.link(o); nieuw.append(o)

    # potten met borderplanten aan weerszijden: achter hoog, voor laag
    pot = LIB['pot'][0]; maat = np.array([tuple(q) for q in pot.bound_box]) * np.array(pot.scale); pw, ph = float(np.ptp(maat[:, 0])), float(np.ptp(maat[:, 2])); print('POT', round(pw, 2), round(ph, 2))
    for x, y, br, soort, s, n in ((3.30, 5.38, .46, 'molinia', .72, 3), (3.22, 4.86, .40, 'salvia', .85, 5), (3.42, 4.42, .30, 'alchemilla', .8, 3), (5.84, 5.32, .46, 'echinacea', .86, 6), (5.92, 4.80, .40, 'salvia', .85, 5), (5.72, 4.38, .30, 'carex', .85, 3)):
        x += 2.9; y += 4.3; k = br / pw; nieuw.append(zet('pot', x, y, k, .176, helling=0, kies=0))
        for i in range(n): h = i / n * 6.283 + eigen.uniform(0, .6); q = br * (.17 if n > 1 else 0); nieuw.append(zet(soort, x + math.cos(h) * q, y + math.sin(h) * q, s * eigen.uniform(.88, 1.1), .176 + ph * k * .82, helling=.10))
    bpy.context.view_layer.update()
    return nieuw
