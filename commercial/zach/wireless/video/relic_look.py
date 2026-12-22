"""Lookdev stills of the RELIC bust: blender -b --factory-startup -P relic_look.py -- OUTDIR [samples] [only]"""
import math, os, sys
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import relic

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
SPP = int(argv[1]) if len(argv) > 1 else 48
ONLY = argv[2].split(',') if len(argv) > 2 else None
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = SPP
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 10
sc.cycles.transmission_bounces = 10
sc.cycles.glossy_bounces = 4
sc.cycles.diffuse_bounces = 3
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Base Contrast'
b = relic.build(erode_amount=1.0)
relic.studio()
cams = {
    'wide':   ((0.0, -2.2, 1.62), (0, 0, 1.52), 50, 4.0),
    'mcu':    ((0.25, -1.05, 1.66), (0.0, 0, 1.62), 85, 2.8),
    'lips':   ((0.05, -0.42, 1.60), (0.0, -0.1, 1.598), 100, 2.8),
    'cheek':  ((0.28, -0.40, 1.64), (0.055, -0.08, 1.625), 100, 2.8),
    'chain':  ((-0.16, -0.62, 1.47), (0.0, -0.1, 1.40), 90, 4.0),
    'shades': ((-0.30, -0.45, 1.72), (0.0, -0.12, 1.69), 100, 3.5),
}
for name, (loc, at, lens, f) in cams.items():
    if ONLY and name not in ONLY:
        continue
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = f
    co = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(co)
    co.location = loc
    d = Vector(at) - Vector(loc)
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cd.dof.focus_distance = d.length
    sc.camera = co
    sc.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)
    print('RENDERED', name, flush=True)
