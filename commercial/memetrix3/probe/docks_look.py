"""Look-dev for the Sky Docks: the airship from outside, its deck, the course wide.
    blender -b --factory-startup -P probe/docks_look.py -- OUTDIR"""
import bpy, math, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import docks3
out = sys.argv[sys.argv.index('--') + 1]
os.makedirs(out, exist_ok=True)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
ship = docks3.build_airship()
docks3.engines(ship, 20, 1, 60)
world = docks3.build_sky_docks()
sc = bpy.context.scene
sc.frame_set(40)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.clip_end = 5000
sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.cycles.use_denoising = True
for nm, at, look, lens in (('ship', (18, 22, 6), (0, 0, 3), 28), ('deck', (0, -8.5, 2.6), (0, 6, 0.8), 22),
                           ('wide', (25, -45, 12), (0, 120, 0), 24), ('dock', (10, -25, 4), (-12, 5, 0), 24)):
    cam.location = at
    cam.rotation_euler = (Vector(look) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    sc.render.filepath = os.path.join(out, nm + '.png')
    bpy.ops.render.render(write_still=True)
