"""Car lookdev: blender -b --factory-startup -P carlook.py -- OUT [samples]   (RV_ONLY=1,3 to pick shots)
Wet asphalt, night street HDRI, an overhead light bank and magenta/blue rims; renders hero angles + jewelry masks."""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import blingmask  # noqa: E402
import polyhaven  # noqa: E402
import slabcar  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:]
out = argv[0]
samples = int(argv[1]) if len(argv) > 1 else 32
ONLY = os.environ.get('RV_ONLY', '').split(',') if os.environ.get('RV_ONLY') else None
os.makedirs(out, exist_ok=True)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = samples
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Punchy'
PH = '/root/zach_work/ph'
w = bpy.data.worlds.new('w')
sc.world = w
w.use_nodes = True
nt = w.node_tree
env = nt.nodes.new('ShaderNodeTexEnvironment')
env.image = bpy.data.images.load(polyhaven.fetch(PH, 'hdri', 'cobblestone_street_night', '2k'))
nt.links.new(env.outputs['Color'], nt.nodes['Background'].inputs['Color'])
nt.nodes['Background'].inputs['Strength'].default_value = 0.35

car = slabcar.build(trunk_open=True, interior=True)
# wet asphalt ground
bpy.ops.mesh.primitive_plane_add(size=60)
ground = bpy.context.active_object
ground.name = 'ground'
mat = polyhaven.append_material(PH, 'asphalt_02', '2k')
for l in ground.data.uv_layers[0].data:
    l.uv = l.uv * 30
ground.data.materials.append(mat)
pb = [n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
rin = pb.inputs['Roughness']
if rin.is_linked:
    src = rin.links[0].from_socket
    mul = mat.node_tree.nodes.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = 0.3
    mat.node_tree.links.new(src, mul.inputs[0])
    mat.node_tree.links.new(mul.outputs[0], rin)
else:
    rin.default_value = 0.15
pb.inputs['Coat Weight'].default_value = 0.6          # a film of water
pb.inputs['Coat Roughness'].default_value = 0.03


def area(name, loc, target, power, size, color, sy=None):
    L = bpy.data.lights.new(name, 'AREA')
    L.energy, L.color = power, color
    if sy:
        L.shape, L.size, L.size_y = 'RECTANGLE', size, sy
    else:
        L.size = size
    o = bpy.data.objects.new(name, L)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False
    return o


area('bank', (0, 0, 4.2), (0, 0, 0), 900, 1.6, (1.0, 0.95, 0.9), sy=6.5)       # the long overhead light bank
area('rim_m', (-4.5, 3.5, 1.6), (0, 0, 0.7), 2200, 1.5, (1.0, 0.2, 0.7))
area('rim_b', (4.5, -3.0, 1.6), (0, 0, 0.7), 2200, 1.5, (0.2, 0.5, 1.0))
area('sodium', (-3.5, -5, 5), (0, 0, 0.5), 1200, 1.0, (1.0, 0.6, 0.25))
blingmask.setup(sc)
cam_d = bpy.data.cameras.new('cam')
cam = bpy.data.objects.new('cam', cam_d)
sc.collection.objects.link(cam)
sc.camera = cam


def shot(name, loc, target, lens=35, fisheye=False, fstop=None):
    if ONLY and name.split('_')[0] not in ONLY:
        return
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if fisheye:
        cam_d.type, cam_d.panorama_type = 'PANO', 'FISHEYE_EQUISOLID'
        cam_d.fisheye_lens, cam_d.fisheye_fov, cam_d.sensor_width = 7.0, math.radians(170), 18
    else:
        cam_d.type, cam_d.lens, cam_d.sensor_width = 'PERSP', lens, 36
    cam_d.dof.use_dof = fstop is not None
    if fstop:
        cam_d.dof.focus_distance = (Vector(target) - Vector(loc)).length
        cam_d.dof.aperture_fstop = fstop
    sc.render.filepath = os.path.join(out, name + '.png')
    blingmask.target(sc, out, name)
    bpy.ops.render.render(write_still=True)


shot('1_hero', (3.4, -6.4, 0.5), (0.2, -0.4, 0.62), 28)                  # low 3/4 front, wide
shot('2_side', (9.0, -0.3, 0.9), (0, 0, 0.75), 35)
shot('3_trunk', (-2.4, 6.0, 1.3), (0, 1.8, 0.95), 28)                     # 3/4 rear, trunk popped
shot('4_wheel', (1.55, -1.95, 0.40), (0.9, -1.56, 0.33), fisheye=True)    # fisheye on the front swanga
shot('5_grille', (0.5, -4.0, 0.55), (0, -2.8, 0.62), 50, fstop=2.8)
shot('6_inside', (-0.35, 0.75, 1.05), (0.35, -1.0, 0.95), 18)             # from the back seat to the chain wheel
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'carlook.blend'))
