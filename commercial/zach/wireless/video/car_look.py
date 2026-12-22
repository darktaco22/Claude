"""Lookdev stills of the GT car under red_hill_curve (hard sun):
    blender -b --factory-startup -P car_look.py -- OUTDIR [spp] [cams]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wkit as K  # noqa: E402
import common as C  # noqa: E402
import gt_car  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:]
out = argv[0]
spp = int(argv[1]) if len(argv) > 1 else 32
want = argv[2].split(',') if len(argv) > 2 else None
os.makedirs(out, exist_ok=True)
sc = K.new_scene(spp)
K.hdri('red_hill_curve', '8k', strength=1.0, rot_deg=float(os.environ.get('ROT', 250.9)))
C.box('ground', (60, 60, 0.1), (0, 0, -0.05), K.pbr('asphalt', (0.07, 0.07, 0.07), 0.8, noise=0.3, noise_scale=40, bump=0.2))
car = gt_car.build('gt', (0, 0, 0), heading=float(os.environ.get('HEAD', -30)))
for b in (car['drl'], car['tail']):
    b.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 6.0
cams = {
    'tq': ((5.2, -3.6, 1.2), (0, 0, 0.6), 50),
    'side': ((0.0, -7.5, 0.9), (0, 0, 0.6), 50),
    'rear': ((-4.8, -2.8, 0.9), (0, 0, 0.6), 50),
    'low': ((3.4, -1.8, 0.25), (0, 0, 0.7), 24),
    'top': ((2.5, -4.0, 4.5), (0, 0, 0.4), 40),
    'light': ((3.0, -0.95, 0.60), (2.25, -0.50, 0.52), 100),
    'wheel': ((1.7, -2.3, 0.45), (1.0, -0.9, 0.36), 85),
}
cam = C.link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam')))
sc.camera = cam
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 4.0
R = car['root'].matrix_world
for k, (p, t, lens) in cams.items():
    if want and k not in want:
        continue
    pw, tw = R @ Vector(p), R @ Vector(t)
    cam.location = pw
    cam.rotation_euler = (tw - pw).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    cam.data.dof.focus_distance = (tw - pw).length
    sc.render.filepath = os.path.join(out, f'car_{k}.jpg')
    sc.render.image_settings.file_format = 'JPEG'
    bpy.ops.render.render(write_still=True)
    print('STILL', k, flush=True)
