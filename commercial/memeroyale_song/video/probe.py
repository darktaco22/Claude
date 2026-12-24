"""Contact sheets: blender -b --factory-startup -P probe.py -- cast|props OUTDIR"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import bpy
from mathutils import Vector
what, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
def setup():
    sc = K.scene(8, (270, 330) if what == 'cast' else (240, 200))
    sc.view_settings.view_transform = 'AgX'
    sc.render.image_settings.file_format = 'JPEG'
    K.world(0.25)
    cam = K.link(bpy.data.objects.new('c', bpy.data.cameras.new('c')))
    sc.camera = cam
    return sc, cam
if what == 'cast':
    g = None
    for uid in 'pepe apu giga slerf moodeng whale thisisfine troll lmao triplet bonk pnut cate chillguy chillhouse ket zcat baton popcat pudgy swordcat walter floki goat michi pippin farter toshi nyancat wojak dope useless bome jeanphil'.split():
        sc, cam = setup()
        a = K.Actor(uid, uid)
        a.play('idle', 1, 10)
        sc.frame_set(3)
        cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.2
        cam.location = (0, -8, 1.0); cam.rotation_euler = (K.R(90), 0, 0)
        for i in range(0, 20):       # rulers every 10 cm, long ones at 0.5 and 1.0
            K.box('g', (0.12 if i % 5 else 0.35, 0.005, 0.006), (-0.85, 0, i * 0.1), K.emis('r', 1))
        K.sun((0.4, 1, -0.7), 3)
        sc.render.filepath = f'{out}/{uid}.jpg'
        bpy.ops.render.render(write_still=True)
else:
    import glob
    for f in sorted(glob.glob(K.ARENAS + '/*/props/*.glb')):
        ar, n = f.split('/')[-3], f.split('/')[-1][:-4]
        if n.startswith('edge_') or n == 'bridge' or n.endswith('_frame'):
            continue
        sc, cam = setup()
        p = K.prop(ar, n)
        bpy.context.view_layer.update()
        pts = [o.matrix_world @ Vector(c) for o in K.children(p) if o.type == 'MESH' for c in o.bound_box]
        lo = Vector([min(q[i] for q in pts) for i in range(3)]); hi = Vector([max(q[i] for q in pts) for i in range(3)])
        c = (lo + hi) / 2; r = (hi - lo).length / 2
        cam.location = c + Vector((0.5, -1, 0.35)).normalized() * r * 4.2
        cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 60
        K.sun((0.6, 0.8, -0.8), 4)
        d = hi - lo
        sc.render.filepath = f'{out}/{ar}__{n}__{d.x:.1f}x{d.y:.1f}x{d.z:.1f}.jpg'
        bpy.ops.render.render(write_still=True)
print('PROBE-DONE')
