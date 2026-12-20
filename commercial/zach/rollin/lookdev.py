"""Look development stills for Zach's 2005 look: blender -b -P lookdev.py -- OUT_DIR [samples]"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import look05  # noqa: E402
import zach  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:]
ONLY = os.environ.get('RV_ONLY', '').split(',') if os.environ.get('RV_ONLY') else None
out = argv[0]
samples = int(argv[1]) if len(argv) > 1 else 16
os.makedirs(out, exist_ok=True)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = samples
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Punchy'
w = bpy.data.worlds.new('w')
sc.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.006, 0.006, 0.01, 1)

import slabchair  # noqa: E402
z = look05.build()
slabchair.pose_legs(z)
parts = look05.dress(z)
look05.grill_grin(z, 1.0)
bpy.context.view_layer.update()
person = [z['mesh']] + [o for o in parts if o.type == 'MESH' and o.name in ('rv_tee', 'rv_jeans', 'rv_shoes')]
chair = slabchair.build(person)
bpy.context.view_layer.update()
eye = (zach._world_head(z['rig'], 'Bip01 LEye') + zach._world_head(z['rig'], 'Bip01 REye')) / 2
mouth = (zach._world_head(z['rig'], 'Bip01 LMouthCorner') + zach._world_head(z['rig'], 'Bip01 RMouthCorner')) / 2
chest = zach._world_head(z['rig'], 'Bip01 Spine2')
wrist = bpy.data.objects['rv_watch_case'].matrix_world.translation.copy()
import qa_clip  # noqa: E402
solids = [o for o in chair if o.type == 'MESH' and not any(k in o.name for k in ('sign', 'neon', 'spk'))]
med = bpy.data.objects['rv_med_disc'].matrix_world.translation.copy()
ch = bpy.data.objects['rv_chain']
cv = [ch.matrix_world @ v.co for v in ch.data.vertices]
print('CHAIN_W', round(max(v.x for v in cv) - min(v.x for v in cv), 3), 'm across')
qa_clip.report(qa_clip.check([ch], [z['mesh']], tol=0.002), 'chain')
print('FIT', dict(bpy.data.objects['rv_chair']['fit']))
qa_clip.report(qa_clip.check(person, solids), 'lookdev')
print('EYE', tuple(round(c, 3) for c in eye), 'MOUTH', tuple(round(c, 3) for c in mouth))


def area(name, loc, target, power, size, color):
    L = bpy.data.lights.new(name, 'AREA')
    L.energy = power
    L.size = size
    L.color = color
    o = bpy.data.objects.new(name, L)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False
    return o


area('key', eye + Vector((-0.9, -1.2, 0.5)), eye, 90, 0.8, (1.0, 0.92, 0.82))
area('fill', eye + Vector((1.0, -1.0, -0.4)), eye, 18, 1.2, (0.75, 0.82, 1.0))
area('rimL', eye + Vector((-0.8, 1.0, 0.6)), eye, 120, 0.4, (1.0, 0.25, 0.75))
area('rimR', eye + Vector((0.9, 1.0, 0.4)), eye, 120, 0.4, (0.25, 0.55, 1.0))
area('top', chest + Vector((0, -0.3, 1.2)), chest, 40, 0.6, (1, 1, 1))

import blingmask  # noqa: E402
blingmask.setup(sc)
cam_d = bpy.data.cameras.new('cam')
cam = bpy.data.objects.new('cam', cam_d)
sc.collection.objects.link(cam)
sc.camera = cam


def shot(name, loc, target, lens=50, fisheye=False, fstop=None):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if fisheye:
        cam_d.type = 'PANO'
        cam_d.panorama_type = 'FISHEYE_EQUISOLID'
        cam_d.fisheye_lens = 7.0
        cam_d.fisheye_fov = math.radians(170)
        cam_d.sensor_width = 18
    else:
        cam_d.type = 'PERSP'
        cam_d.lens = lens
        cam_d.sensor_width = 36
    cam_d.dof.use_dof = fstop is not None
    if fstop:
        cam_d.dof.focus_distance = (Vector(target) - Vector(loc)).length
        cam_d.dof.aperture_fstop = fstop
    if ONLY and name.split('_')[0] not in ONLY:
        return
    sc.render.filepath = os.path.join(out, name + '.png')
    blingmask.target(sc, out, name)
    bpy.ops.render.render(write_still=True)


shot('1_mcu', eye + Vector((0.25, -1.5, -0.15)), eye - Vector((0, 0, 0.18)), 50, fstop=2.8)
shot('2_grill', mouth + Vector((0.08, -0.42, 0.0)), mouth, 85, fstop=4)
shot('3_fisheye', mouth + Vector((0.05, -0.32, -0.12)), mouth + Vector((0, 0, -0.05)), fisheye=True)
shot('4_side', chest + Vector((-2.6, -0.4, -0.35)), chest - Vector((0, 0, 0.45)), 35)
shot('5_back34', chest + Vector((1.5, 1.9, 0.2)), chest - Vector((0, 0, 0.2)), 35)
shot('6_bling', med + Vector((0.12, -0.55, 0.05)), med, 85, fstop=5.6)
shot('7_watch', wrist + Vector((-0.1, -0.30, 0.25)), wrist, 85, fstop=5.6)
shot('8_chair34', chest + Vector((-1.6, -1.9, -0.1)), chest - Vector((0, 0, 0.45)), 35)
shot('9_trunk', chest + Vector((0.9, 2.3, -0.3)), chest - Vector((0, -0.2, 0.4)), 35)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'lookdev.blend'))
