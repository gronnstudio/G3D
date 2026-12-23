# Keuring van de gescande modellen: zet elk model op een rij en maakt er een foto van.
# Draaien: blender -b --factory-startup -t 3 -P blender/keuring.py -- naam1 naam2 ...
import bpy, os, sys, json, math
from mathutils import Vector
HIER = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HIER, 'assets', 'modellen'); UIT = os.path.join(HIER, 'renders', 'keuring')
os.makedirs(UIT, exist_ok=True)
namen = sys.argv[sys.argv.index('--') + 1:] or sorted(os.listdir(A))
for naam in namen:
    pad = os.path.join(A, naam, naam + '.blend')
    if not os.path.exists(pad): print('ONTBREEKT', naam); continue
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
    with bpy.data.libraries.load(pad, link=False) as (van, naar): naar.objects = van.objects
    ob = [o for o in naar.objects if o]
    for o in ob: S.collection.objects.link(o)
    bpy.context.view_layer.update()
    mesh = [o for o in ob if o.type == 'MESH' and not o.hide_render]
    # zet losse varianten zoals de maker ze heeft neergelegd
    P = [o.matrix_world @ Vector(c) for o in mesh for c in o.bound_box]
    if not P: print('LEEG', naam, [o.type for o in ob]); continue
    lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); m = (lo + hi) / 2; d = hi - lo
    print('MODEL', naam, 'maat %.2f x %.2f x %.2f' % tuple(d), '|', '; '.join(f"{o.name}:{len(o.data.polygons)}v {'x'.join('%.2f' % q for q in o.dimensions)}" for o in mesh[:14]), '| mat', [q.name for q in bpy.data.materials], '| overig', [o.type for o in ob if o.type != 'MESH'][:4])
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (.75, .82, .9, 1); b.inputs[1].default_value = .7
    z = bpy.data.objects.new('zon', bpy.data.lights.new('zon', 'SUN')); z.data.energy = 4; z.data.angle = .02; z.rotation_euler = (math.radians(50), 0, math.radians(35)); S.collection.objects.link(z)
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(c); S.camera = c; c.data.lens = 60; c.data.clip_start = .005
    h = Vector((.25, -1, .42)).normalized(); r = max(d.length / 2, .05); c.location = m + h * r * 3.9; c.rotation_euler = (-h).to_track_quat('-Z', 'Y').to_euler()
    S.render.engine = 'CYCLES'; S.cycles.samples = 12; S.cycles.use_denoising = True; S.render.resolution_x = 480; S.render.resolution_y = 320
    S.render.image_settings.file_format = 'JPEG'; S.render.filepath = os.path.join(UIT, naam + '.jpg')
    bpy.ops.render.render(write_still=True)
