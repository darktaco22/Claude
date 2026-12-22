"""Lookdev stills of Zach's new outfits in the GT chair: blender -b --factory-startup -P drip_look.py -- OUT look [spp] [cams]"""
import math, os, sys
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drip

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, LOOK = argv[0], argv[1]
SPP = int(argv[2]) if len(argv) > 2 else 32
ONLY = argv[3].split(',') if len(argv) > 3 else None
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = SPP
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Base Contrast'
a = drip.zach_drip(LOOK)
# golden hour: low warm sun behind-left, sky fill, warm stone terrace
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
nt = w.node_tree
sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'
sky.sun_elevation = math.radians(7); sky.sun_rotation = math.radians(float(os.environ.get('SUNROT', 330))); sky.sun_size = math.radians(1.5)
sky.air_density = 1.4; sky.dust_density = 3.0
nt.links.new(sky.outputs[0], nt.nodes['Background'].inputs[0])
nt.nodes['Background'].inputs['Strength'].default_value = 0.35
bpy.ops.mesh.primitive_plane_add(size=30)
g = bpy.context.object
m = bpy.data.materials.new('terrace'); m.use_nodes = True
m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.42, 0.33, 0.25, 1)
m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.7
g.data.materials.append(m)
if LOOK == 'noir':
    nt.nodes['Background'].inputs['Strength'].default_value = 0.2
cams = {
    'ms':    ((0.9, -2.4, 1.15), (0, -0.15, 0.95), 50, 2.0),
    'mcu':   ((0.35, -1.25, 1.45), (0, -0.1, 1.38), 65, 2.0),
    'low':   ((-0.8, -1.6, 0.35), (0, -0.1, 0.9), 28, 2.8),
    'side':  ((-2.2, -0.6, 0.9), (0, -0.15, 0.7), 50, 2.8),
    'chain': ((0.12, -0.85, 1.18), (0, -0.14, 1.16), 70, 4.0),
    'pend':  ((0.04, -0.55, 1.10), (0, -0.15, 1.08), 100, 5.6),
}
for name, (loc, at, lens, f) in cams.items():
    if ONLY and name not in ONLY:
        continue
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36
    cd.dof.use_dof = True; cd.dof.aperture_fstop = f
    co = bpy.data.objects.new(name, cd); sc.collection.objects.link(co)
    co.location = loc
    d = Vector(at) - Vector(loc)
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cd.dof.focus_distance = d.length
    sc.camera = co
    sc.render.filepath = os.path.join(OUT, f'{LOOK}_{name}.png')
    bpy.ops.render.render(write_still=True)
    print('RENDERED', name, flush=True)
