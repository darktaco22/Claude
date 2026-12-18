"""Stills of Zach alone for checking against his photos.
    blender -b --factory-startup -P zach_test.py -- OUTDIR [look]
"""
import math, os, sys
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zach

out = sys.argv[sys.argv.index('--') + 1]
look = sys.argv[sys.argv.index('--') + 2] if len(sys.argv) > sys.argv.index('--') + 2 else 'godspeed'
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
z = zach.build(look)
zach.pose_seated(z, 'lap')
zach.smile(z, 1.0)
zach.build_chair(z)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.55, 0.6, 0.68, 1); bg.inputs[1].default_value = 0.7
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3.5; sun.data.angle = math.radians(8); sun.rotation_euler = (math.radians(55), 0, math.radians(-35))
floor = bpy.data.objects.new('floor', bpy.data.meshes.new('floor'))
floor.data.from_pydata([(-5, -5, 0), (5, -5, 0), (5, 5, 0), (-5, 5, 0)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(floor)
fm = bpy.data.materials.new('fl'); fm.use_nodes = True; fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.35, 0.34, 0.33, 1); floor.data.materials.append(fm)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'
bpy.context.view_layer.update()
head = z['rig'].matrix_world @ z['rig'].pose.bones['Bip01 Head'].head
print('HEAD', head, 'EYE', z['rig'].matrix_world @ z['rig'].pose.bones['Bip01 LEye'].head)
def shot(nm, eye, look_at, lens, rx, ry):
    cam.location = eye; cam.rotation_euler = (Vector(look_at) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens; sc.render.resolution_x = rx; sc.render.resolution_y = ry
    sc.render.filepath = os.path.join(out, f'{look}_{nm}.png'); bpy.ops.render.render(write_still=True)
shot('front', (0.35, -2.6, 1.05), (0, -0.15, 0.85), 50, 600, 800)
shot('face', head + Vector((0.12, -0.75, 0.04)), head + Vector((0, -0.08, 0.06)), 85, 500, 600)
shot('side', (2.4, -0.25, 1.0), (0, -0.15, 0.85), 50, 600, 800)
shot('faceside', head + Vector((0.6, -0.35, 0.03)), head + Vector((0, -0.06, 0.06)), 85, 500, 600)
