"""Look renders of the Exchange interior: blender -b --factory-startup -P probe/exchange_look.py -- OUTDIR"""
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import exchange3  # noqa: E402

out = sys.argv[sys.argv.index('--') + 1]
os.makedirs(out, exist_ok=True)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
info = exchange3.build_exchange()
print('EXCHANGE bricks', len(info['bricks']), 'top', round(info['wall_top'], 2), 'objects', len(bpy.data.objects))
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 16
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Punchy'
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.frame_set(60)
views = {'entrance': ((0, -26, 1.7), (0, 9, 4), 22), 'wall_low': ((3, -2, 0.6), (0, 9, 5), 24),
         'side_high': ((-17, -20, 12), (4, 12, 2), 24), 'dome': ((2, -6, 1.7), (0, 0, 22), 18)}
cam = bpy.data.objects.new('look_cam', bpy.data.cameras.new('look_cam'))
sc.collection.objects.link(cam)
cam.data.clip_end = 500
sc.camera = cam
for nm, (p, t, lens) in views.items():
    cam.location = p
    cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    sc.render.filepath = os.path.join(out, nm + '.png')
    bpy.ops.render.render(write_still=True)
