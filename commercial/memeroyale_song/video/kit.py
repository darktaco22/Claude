"""Scene kit for the "Meme Royale" video: black-and-white, high contrast, 16:9, 24 fps, Blender Cycles.

Every shot builds its own small scene in memory (no shared set), so each light is placed for one camera. Light rules
(StudioBinder): small hard sources, 8:1 key to fill or no fill at all, side and back light, cut patterns, background lit
on its own. Tone rules (RedShark): black behind white or the reverse, separate greys per element, a subject mask for
the grade, and a colour channel mix chosen per shot (see grade.py).
World frame: characters face -Y at heading 180 (cine: heading 0 looks along +Y).
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
COMM = os.path.dirname(os.path.dirname(HERE))
TOOLS = os.path.join(COMM, 'tools')
for p in (HERE, TOOLS):
    if p not in sys.path:
        sys.path.insert(0, p)
import assets  # noqa: E402
import cine  # noqa: E402
import shakify  # noqa: E402

FPS = 24
MW = os.environ.get('MRV', '/root/mrv')
LIB = MW + '/lib/chars.blend'
ARENAS = os.path.dirname(os.path.abspath(__file__)) + '/assets/arenas'
T0, BEAT = 0.297, 60 / 130.06
BAR = 4 * BEAT
R = math.radians
ACTORS = {}
# where a chain sits: neck height and half width (m) of each character, read off the probe sheet
NECK = dict(pepe=(0.98, 0.15), giga=(1.40, 0.095), whale=(1.12, 0.22), troll=(1.36, 0.085), baton=(1.27, 0.10), cate=(1.13, 0.17),
            thisisfine=(1.06, 0.09), goat=(1.20, 0.17), slerf=(1.02, 0.20), bonk=(1.10, 0.10), walter=(1.04, 0.13),
            lmao=(1.17, 0.09), triplet=(1.13, 0.17), zcat=(0.92, 0.15), swordcat=(1.22, 0.12), pudgy=(0.94, 0.24),
            toshi=(1.03, 0.14), popcat=(1.12, 0.15), chillguy=(1.00, 0.16), ket=(1.08, 0.16), apu=(1.03, 0.18),
            floki=(1.0, 0.2), farter=(1.20, 0.12), michi=(1.04, 0.13), wojak=(1.30, 0.08), chillhouse=(0.86, 0.17))
ONE_SHOT = ('attack1', 'attack2', 'attack3', 'emote', 'hit', 'die', 'win', 'lose')

# eye heights (m) read off an orthographic height grid (probe.py cast); characters are ~1.7 m tall
EYES = dict(pepe=1.17, apu=1.31, giga=1.53, slerf=1.18, moodeng=1.40, whale=1.31, thisisfine=1.32, troll=1.56, lmao=1.46,
            triplet=1.38, bonk=1.38, pnut=0.75, cate=1.38, chillguy=1.35, chillhouse=1.10, ket=1.33, zcat=1.19, baton=1.47,
            popcat=1.45, pudgy=1.05, swordcat=1.42, walter=1.28, floki=1.20, goat=1.39, michi=1.27, pippin=1.23, farter=1.38,
            toshi=1.27, nyancat=0.90, wojak=1.45, dope=1.29, useless=1.11, bome=1.13, jeanphil=1.40)


def fbar(b):
    """Frame number (float) of a bar position."""
    return (T0 + b * BAR) * FPS + 1


def scene(samples=16, res=(1920, 1080)):
    ACTORS.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    r = sc.render
    r.engine = 'CYCLES'
    c = sc.cycles
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = float(os.environ.get('NOISE', 0.03))
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 5, 1, 2
    c.transmission_bounces, c.transparent_max_bounces, c.volume_bounces = 5, 10, 0
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 4.0
    r.use_persistent_data = True
    r.resolution_x, r.resolution_y = res
    r.fps = FPS
    r.motion_blur_shutter = 0.5
    r.threads_mode = 'AUTO'
    sc.view_settings.view_transform = 'Raw'
    r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'
    r.image_settings.color_depth = '16'
    r.image_settings.exr_codec = 'DWAA'
    sc.view_layers[0].use_pass_object_index = True
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    world(0.0)
    return sc


def world(v):
    b = bpy.context.scene.world.node_tree.nodes['Background']
    b.inputs['Color'].default_value = (v, v, v, 1)
    b.inputs['Strength'].default_value = 1.0


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def empty(name, loc=(0, 0, 0)):
    o = link(bpy.data.objects.new(name, None))
    o.location = loc
    return o


# ------------------------------------------------------------------ materials
def mat(name, grey=0.5, rough=0.5, metal=0.0, emit=0.0, coat=0.0, trans=0.0, ior=1.45, bump=0.0, bscale=20.0, spec=0.5):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (grey, grey, grey, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Transmission Weight'].default_value = trans
    b.inputs['IOR'].default_value = ior
    b.inputs['Specular IOR Level'].default_value = spec
    if emit:
        b.inputs['Emission Color'].default_value = (1, 1, 1, 1)
        b.inputs['Emission Strength'].default_value = emit
    if bump:
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = bscale
        nz.inputs['Detail'].default_value = 8
        tc = nt.nodes.new('ShaderNodeTexCoord')
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        bu = nt.nodes.new('ShaderNodeBump')
        bu.inputs['Strength'].default_value = bump
        nt.links.new(nz.outputs['Fac'], bu.inputs['Height'])
        nt.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    return m


def wet(name='wet', grey=0.012, puddle=0.55, scale=0.35):
    """Black street/stage floor: rough dry patches and mirror-smooth puddles."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = mat(name, grey, 0.5, spec=0.6)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = 5
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = puddle - 0.09
    mr.inputs['From Max'].default_value = puddle + 0.05
    mr.inputs['To Min'].default_value = 0.42
    mr.inputs['To Max'].default_value = 0.04
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    fine = nt.nodes.new('ShaderNodeTexNoise')
    fine.inputs['Scale'].default_value = 60
    nt.links.new(tc.outputs['Object'], fine.inputs['Vector'])
    bu = nt.nodes.new('ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.004
    inv = nt.nodes.new('ShaderNodeMapRange')
    inv.inputs['From Max'].default_value = 0.42
    inv.inputs['To Max'].default_value = 0.35
    nt.links.new(mr.outputs['Result'], inv.inputs['Value'])
    nt.links.new(inv.outputs['Result'], bu.inputs['Strength'])
    nt.links.new(fine.outputs['Fac'], bu.inputs['Height'])
    nt.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    return m


def emis(name, strength=1.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    e = nt.nodes.new('ShaderNodeEmission')
    e.name = 'E'
    e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], out.inputs['Surface'])
    return m


def pave(name='pave', gain=1.0, scale=130, dark=False):
    """Iced jewellery. A black set gives stones nothing to reflect, so each voronoi facet looks up a painted studio
    (a few hard light strips on black) by its own reflection vector and emits that: stones flash one by one as the piece
    or the camera moves, with no extra lights and no noise. dark=True makes black diamonds for the white world."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = mat(name, 0.02 if dark else 0.55, 0.15, 1.0)
    nt = m.node_tree
    N, Lk = nt.nodes.new, nt.links.new
    b = nt.nodes['Principled BSDF']
    tc = N('ShaderNodeTexCoord')
    vo = N('ShaderNodeTexVoronoi')
    vo.inputs['Scale'].default_value = scale
    Lk(tc.outputs['Object'], vo.inputs['Vector'])
    sub = N('ShaderNodeVectorMath')
    sub.operation = 'SUBTRACT'
    sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    Lk(vo.outputs['Color'], sub.inputs[0])
    sc = N('ShaderNodeVectorMath')
    sc.operation = 'SCALE'
    sc.inputs['Scale'].default_value = 1.3
    Lk(sub.outputs[0], sc.inputs[0])
    ge = N('ShaderNodeNewGeometry')
    ad = N('ShaderNodeVectorMath')
    Lk(ge.outputs['Normal'], ad.inputs[0])
    Lk(sc.outputs[0], ad.inputs[1])
    no = N('ShaderNodeVectorMath')
    no.operation = 'NORMALIZE'
    Lk(ad.outputs[0], no.inputs[0])
    rf = N('ShaderNodeVectorMath')
    rf.operation = 'REFLECT'
    Lk(ge.outputs['Incoming'], rf.inputs[0])
    Lk(no.outputs[0], rf.inputs[1])
    wv = N('ShaderNodeTexNoise')
    wv.inputs['Scale'].default_value = 2.6
    wv.inputs['Detail'].default_value = 0
    Lk(rf.outputs[0], wv.inputs['Vector'])
    rp = N('ShaderNodeValToRGB')
    cr = rp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.40, (0.02, 0.02, 0.02, 1)
    cr.elements[1].position, cr.elements[1].color = 0.66, (1, 1, 1, 1)
    e = cr.elements.new(0.52)
    e.color = (0.16, 0.16, 0.16, 1)
    Lk(wv.outputs['Fac'], rp.inputs['Fac'])
    edge = N('ShaderNodeTexVoronoi')               # dark metal prongs between the stones
    edge.feature = 'DISTANCE_TO_EDGE'
    edge.inputs['Scale'].default_value = scale
    Lk(tc.outputs['Object'], edge.inputs['Vector'])
    mr = N('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0.02, 0.10
    mr.inputs['To Min'].default_value = 0.12
    Lk(edge.outputs['Distance'], mr.inputs['Value'])
    mu = N('ShaderNodeMath')
    mu.operation = 'MULTIPLY'
    Lk(rp.outputs['Color'], mu.inputs[0])
    Lk(mr.outputs['Result'], mu.inputs[1])
    g = N('ShaderNodeMath')
    g.name = 'gain'
    g.operation = 'MULTIPLY'
    g.inputs[1].default_value = gain * (0.35 if dark else 1.7)
    Lk(mu.outputs[0], g.inputs[0])
    b.inputs['Emission Color'].default_value = (1, 1, 1, 1)
    Lk(g.outputs[0], b.inputs['Emission Strength'])
    return m


# ------------------------------------------------------------------ geometry
def mesh_obj(name, bm, m=None, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = link(bpy.data.objects.new(name, me))
    if m:
        me.materials.append(m)
    return o


def box(name, size, loc, m=None, rot=(0, 0, 0), bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=3, affect='EDGES', profile=0.5)
    o = mesh_obj(name, bm, m)
    o.location = loc
    o.rotation_euler = [R(a) for a in rot]
    return o


def cyl(name, r, h, loc, m=None, rot=(0, 0, 0), seg=48, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    o = mesh_obj(name, bm, m)
    for p in o.data.polygons:
        p.use_smooth = len(p.vertices) == 4
    o.location = loc
    o.rotation_euler = [R(a) for a in rot]
    return o


def ball(name, r, loc, m=None, seg=48):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    o = mesh_obj(name, bm, m, True)
    o.location = loc
    return o


def floor(m, size=120, z=0.0):
    o = box('floor', (size, size, 0.2), (0, 0, z - 0.1), m)
    return o


def torus(name, r, r2, loc, m, rot=(0, 0, 0), seg=48, seg2=16):
    bm = bmesh.new()
    vs = [[bm.verts.new(((r + r2 * math.cos(b)) * math.cos(a), (r + r2 * math.cos(b)) * math.sin(a), r2 * math.sin(b)))
           for b in [2 * math.pi * j / seg2 for j in range(seg2)]] for a in [2 * math.pi * i / seg for i in range(seg)]]
    for i in range(seg):
        for j in range(seg2):
            bm.faces.new((vs[i][j], vs[(i + 1) % seg][j], vs[(i + 1) % seg][(j + 1) % seg2], vs[i][(j + 1) % seg2]))
    o = mesh_obj(name, bm, m, True)
    o.location = loc
    o.rotation_euler = [R(a) for a in rot]
    return o


def candlestick(name, loc, body=(0.6, 0.6, 1.6), wick=0.5, m=None, wm=None, low=None, glow=0.0):
    """The game's god-candle shape: a square body with a thin wick above (and below). Base of the body at loc."""
    m = m or mat('candle_w', 0.85, 0.35)
    root = empty(name, loc)
    b = box(name + '_body', body, (0, 0, body[2] / 2), m, bevel=min(body[:2]) * 0.04)
    b.parent = root
    t = body[0] * 0.13
    up = box(name + '_wick', (t, t, wick), (0, 0, body[2] + wick / 2), wm or m)
    up.parent = root
    if low:
        d = box(name + '_low', (t, t, low), (0, 0, -low / 2), wm or m)
        d.parent = root
    return root


def coin(name, r, loc, m=None, rot=(0, 0, 0), icon=True):
    m = m or mat('coin', 0.78, 0.22, 1.0)
    root = empty(name, loc)
    root.rotation_euler = [R(a) for a in rot]
    c = cyl(name + '_c', r, r * 0.16, (0, 0, 0), m, seg=64)
    c.parent = root
    for s in (1, -1):
        t = torus(name + '_r', r * 0.9, r * 0.07, (0, 0, s * r * 0.08), m, seg=64, seg2=10)
        t.parent = root
        if icon:        # a little candlestick as the coin's mark
            for sz, z in (((r * 0.42, r * 0.7), 0), ((r * 0.09, r * 1.25), 0)):
                k = box(name + '_i', (sz[0], sz[1], r * 0.05), (0, 0, s * r * 0.095), m, bevel=r * 0.012)
                k.parent = root
    return root


def text(name, body, loc, size, m, rot=(90, 0, 0), font='Anton-Regular.ttf', extrude=0.02, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body, cu.size, cu.extrude = body, size, extrude
    cu.align_x, cu.align_y = align, 'CENTER'
    p = os.path.join(HERE, 'fonts', font)
    if os.path.exists(p):
        cu.font = bpy.data.fonts.load(p, check_existing=True)
    o = link(bpy.data.objects.new(name, cu))
    o.location = loc
    o.rotation_euler = [R(a) for a in rot]
    cu.materials.append(m)
    return o


def prop(arena, name, loc=(0, 0, 0), rz=0.0, s=1.0, height=None):
    """A model from the game's arenas under one empty, standing on loc. height rescales it to that many metres."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{ARENAS}/{arena}/props/{name}.glb')
    new = [o for o in bpy.data.objects if o not in before]
    root = empty(f'P-{name}')
    for o in new:
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == 'MESH' for c in o.bound_box]
    z0, z1 = min(p.z for p in pts), max(p.z for p in pts)
    if height:
        s = height / (z1 - z0)
    root['h'] = (z1 - z0) * s
    root.scale = (s, s, s)
    root.location = Vector(loc) + Vector((0, 0, -z0 * s))
    root.rotation_euler = (0, 0, R(rz))
    root['meshes'] = [o.name for o in new if o.type == 'MESH']
    return root


def children(o):
    out = []
    for c in o.children:
        out += [c] + children(c)
    return out


def recolor(root, m):
    for o in children(root) + [root]:
        if o.type == 'MESH':
            o.data = o.data.copy()
            o.data.materials.clear()
            o.data.materials.append(m)


def index(root, i=1):
    """Subject mask for the grade (object index pass)."""
    for o in children(root) + [root]:
        o.pass_index = i


# ------------------------------------------------------------------ light
def spot(name, loc, target, energy, cone=35, blend=0.15, radius=0.03, parent=None):
    """Hard source: a small radius far away gives a crisp shadow edge."""
    d = bpy.data.lights.new(name, 'SPOT')
    d.energy, d.spot_size, d.spot_blend, d.shadow_soft_size = energy, R(cone), blend, radius
    o = link(bpy.data.objects.new(name, d))
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False
    return o


def sun(direction, energy=4.0, angle=0.3):
    """direction = the way the light travels."""
    d = bpy.data.lights.new('sun', 'SUN')
    d.energy, d.angle = energy, R(angle)
    o = link(bpy.data.objects.new('sun', d))
    o.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler()
    return o


def area(name, loc, target, size, energy, size_y=None, glossy=True, spread=180):
    d = bpy.data.lights.new(name, 'AREA')
    d.shape, d.size, d.size_y, d.energy, d.spread = 'RECTANGLE', size, size_y or size, energy, R(spread)
    o = link(bpy.data.objects.new(name, d))
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False
    o.visible_glossy = glossy
    return o


def point(name, loc, energy, radius=0.05):
    d = bpy.data.lights.new(name, 'POINT')
    d.energy, d.shadow_soft_size = energy, radius
    o = link(bpy.data.objects.new(name, d))
    o.location = loc
    o.visible_camera = False
    return o


def around(p, az, el, dist):
    """Point at azimuth az (0 = in front of a character facing -Y, 90 = its left / screen right) and elevation el."""
    a, e = R(az), R(el)
    return Vector(p) + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist


def noir(p, key=(-65, 25), rim=(150, 25), power=1.0, ratio=8.0, dist=6.0, rimgain=1.6, fill=True, cone=30, facing=0.0):
    """Key / fill / rim around a face point. ratio = key : fill (8:1 is StudioBinder's noir figure). Azimuths are
    relative to the character's front (facing turns the whole rig)."""
    out = [spot('key', around(p, key[0] + facing, key[1], dist), p, 1100 * power, cone, 0.2)]
    if rim:
        out.append(spot('rim', around(p, rim[0] + facing, rim[1], dist), p, 1100 * power * rimgain, cone, 0.3, 0.05))
    if fill and ratio:
        out.append(area('fill', around(p, -key[0] * 0.6 + facing, 5, dist), p, 2.5, 1100 * power / ratio * 0.55, glossy=False))
    return out


def blinds(light, target, n=14, gap=0.13, width=3.0, at=0.35, tilt=0.0, duty=0.5):
    """Venetian-blind cookie: slats across the beam at fraction `at` of the way to the target."""
    a, b = light.location.copy(), Vector(target)
    d = (b - a).normalized()
    q = d.to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    q = q @ Matrix.Rotation(R(tilt), 4, 'Z')
    m = mat('flag', 0.0, 1.0, spec=0)
    root = empty('blinds')
    root.matrix_world = Matrix.Translation(a.lerp(b, at)) @ q
    for i in range(n):
        s = box('slat', (width, gap * duty, 0.002), (0, (i - (n - 1) / 2) * gap, 0), m)
        s.parent = root
        s.visible_camera = s.visible_glossy = False
    return root


# ------------------------------------------------------------------ characters
def weld(me):
    """glTF splits vertices along UV seams; subdividing them opens cracks. Merge them (UVs live on the loops)."""
    if me.get('welded'):
        return
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    if me.has_custom_normals:
        me.attributes.remove(me.attributes['custom_normal']) if 'custom_normal' in me.attributes else None
    me['welded'] = 1


class Actor:
    def __init__(self, name, uid, pos=(0, 0, 0), heading=180.0, scale=1.0, data=None):
        sc = bpy.context.scene
        d = data or assets.load_many(LIB, [uid], sc.collection)[0]
        self.name, self.uid, self.d = name, uid, d
        self.arm, self.clips = d['armature'], d['clips']
        self.root = empty('A-' + name, pos)
        self.lean = empty('L-' + name)
        self.lean.parent = self.root
        self.root.scale = (scale,) * 3
        self.scale = scale
        self.root.rotation_euler = (0, 0, R(180 - heading))
        for r in d['roots']:
            r.parent = self.lean
            r.location = (0, 0, 0)
            r.rotation_euler = (0, 0, 0)
        self.meshes = [o for o in d['collection'].objects if o.type == 'MESH']
        self.root['actor'] = name
        for o in self.meshes:
            weld(o.data)
            o.pass_index = 1
            o.cycles.shadow_terminator_offset = 0.12
            o.cycles.shadow_terminator_geometry_offset = 0.25
            sub = o.modifiers.new('sub', 'SUBSURF')          # render only: the viewport (camera solver) stays light
            sub.levels, sub.render_levels, sub.show_viewport = 0, 1, False
            sub.use_limit_surface, sub.quality = False, 1        # the limit surface cost 750 MB a character
        self.arm.animation_data_create()
        ACTORS[name] = self
        self.end = 0
        cine.EYES[name] = EYES.get(uid, 1.45) * scale

    def play(self, clip, f0, f1, beats=None, speed=1.0, at=None, hold=False):
        """Clip over f0..f1. beats: one loop lasts that many beats, locked to the song's grid. at: phase 0..1 to
        start from (or the frame when hold=True freezes that pose)."""
        act = self.clips.get(clip) or self.clips['idle']
        a0, a1 = act.frame_range
        tr = self.arm.animation_data.nla_tracks.new()
        st = tr.strips.new(f'{clip}{len(self.arm.animation_data.nla_tracks)}', int(f0) - 60, act)
        L = a1 - a0
        if hold:
            h = a0 + L * (at or 0)
            st.action_frame_start, st.action_frame_end = h, h + 0.5
            st.scale = (f1 - f0 + 200) / 0.5
        elif clip in ONE_SHOT and beats is None:
            st.frame_start = f0 - (at or 0) * L * (FPS / 30) / speed
            st.scale = (FPS / 30) / speed
        else:
            sc = (beats * BEAT * FPS / L) if beats else (FPS / 30) / speed
            cyc = L * sc
            start = fbar(0) - (at or 0) * cyc            # phase locked to the downbeat grid
            start += math.floor((f0 - start) / cyc) * cyc - cyc
            st.frame_start = start
            st.scale = sc
            st.repeat = (f1 - start) / cyc + 2
        st.extrapolation = 'HOLD'
        st.blend_type = 'REPLACE'
        st.use_auto_blend = False
        return self

    def key(self, f, pos=None, heading=None, interp='BEZIER'):
        if pos is not None:
            self.root.location = pos
            self.root.keyframe_insert('location', frame=f)
        if heading is not None:
            self.root.rotation_euler = (0, 0, R(180 - heading))
            self.root.keyframe_insert('rotation_euler', frame=f)
        for fc in self.root.animation_data.action.fcurves:
            fc.keyframe_points[-1].interpolation = interp
        return self

    def groove(self, f0, f1, amp=1.0, seed=0, every=2):
        """Rap-video bounce: down on the kick beats, a lean that swaps side each half bar, locked to the grid."""
        b0 = int((((f0 - 1) / FPS) - T0) / BEAT) - 2
        b1 = int((((f1 - 1) / FPS) - T0) / BEAT) + 3
        side = 1 if seed % 2 else -1
        L = self.lean
        for b in range(b0, b1):
            f = (T0 + b * BEAT) * FPS + 1
            k = 1 if (b // every) % 2 else -1
            for df, dz, sq in ((0.0, -0.035, 1.0), (BEAT * FPS * 0.45, 0.0, 0.2)):
                L.location = (0.02 * k * side * amp, 0, dz * amp)
                L.rotation_euler = (R(2.2 * sq * amp), R(3.0 * k * side * amp * (0.6 + 0.4 * sq)), R(4 * k * side * amp))
                L.keyframe_insert('location', frame=f + df)
                L.keyframe_insert('rotation_euler', frame=f + df)
        return self

    def where(self, t):
        f = t * FPS + 1
        ad = self.root.animation_data
        act = ad.action if ad else None

        def val(path, i, cur):
            fc = act.fcurves.find(path, index=i) if act else None
            return fc.evaluate(f) if fc else cur
        loc = tuple(val('location', i, self.root.location[i]) for i in range(3))
        return loc, 180 - math.degrees(val('rotation_euler', 2, self.root.rotation_euler.z))

    def points(self):
        """Evaluated world-space skin vertices, their normals (x, y, z, nx, ny, nz) at the current frame."""
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        P = []
        for o in self.meshes:
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            mw = ev.matrix_world
            P.append((o, [mw @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]))
            ev.to_mesh_clear()
        return P

    def bvh(self):
        """The torso as a ray-cast tree: arms and hands are left out, so jewellery never fits itself to a raised arm."""
        V, F = [], []
        for o, vs, fs in self.points():
            n = len(V)
            V += vs
            names = [g.name for g in o.vertex_groups]
            arm = [False] * len(vs)
            for v in o.data.vertices:
                if v.groups:
                    g = max(v.groups, key=lambda q: q.weight)
                    arm[v.index] = any(k in names[g.group] for k in ('Arm', 'Hand'))
            F += [tuple(i + n for i in f) for f in fs if not any(arm[i] for i in f)]
        return BVHTree.FromPolygons(V, F)

    def bone_at(self, p):
        """The deform bone that moves the skin nearest to world point p."""
        best = None
        for o, vs, _ in self.points():
            i = min(range(len(vs)), key=lambda k: (vs[k] - p).length_squared)
            d = (vs[i] - p).length
            if best is None or d < best[0]:
                gs = sorted(((g.weight, o.vertex_groups[g.group].name) for g in o.data.vertices[i].groups), reverse=True)
                gs = [g for g in gs if g[1] in self.arm.pose.bones]
                if gs:
                    best = (d, gs[0][1])
        return best[1]

    def stick(self, obj, bone):
        """Parent a prop to a bone where it stands now."""
        bpy.context.view_layer.update()
        mw = obj.matrix_world.copy()
        pb = self.arm.pose.bones[bone]
        pm = self.arm.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.length, 0))
        obj.parent, obj.parent_type, obj.parent_bone = self.arm, 'BONE', bone
        obj.matrix_parent_inverse = pm.inverted()
        obj.matrix_basis = mw
        return obj


def cast(specs):
    """Load several characters in one pass. specs: [(name, uid, pos, heading, scale)]."""
    ds = assets.load_many(LIB, [s[1] for s in specs], bpy.context.scene.collection)
    return [Actor(s[0], s[1], s[2], s[3] if len(s) > 3 else 180.0, s[4] if len(s) > 4 else 1.0, data=d)
            for s, d in zip(specs, ds)]


def chain(a, z=None, drop=0.24, link_r=0.022, pendant=True, m=None, frame=None):
    """An iced Cuban chain fitted to a character's body: points round the neck at height z (m, character scale 1) are
    ray-cast onto the skin, the front hangs in a U by `drop`, and links are laid along it. One mesh, stuck to the chest
    bone. Fitted in the REST pose (chest square and centred); posed, the bone carries it: fitting to a turned or leaning
    pose left chains hanging beside the body."""
    sc = bpy.context.scene
    a.arm.data.pose_position = 'REST'
    if frame is not None:
        sc.frame_set(int(frame))
    m = m or pave()
    bpy.context.view_layer.update()
    s = a.scale
    M = a.lean.matrix_world.copy()
    inv = M.inverted()
    tree = a.bvh()
    zn, hw = NECK.get(a.uid, (z or 1.05, 0.17))
    z = z or zn
    Mr = M.to_3x3()
    nb = a.arm.pose.bones.get('mixamorig:Neck')
    c0 = inv @ (a.arm.matrix_world @ nb.matrix.translation) if nb else Vector((0, 0, z))
    C = Vector((c0.x, c0.y * 0.6, 0))

    def skin(o, d):
        h, _, _, _ = tree.ray_cast(M @ (Vector(o) + Vector((C.x, 0, 0))), (Mr @ Vector(d)).normalized(), 2.2 * s)
        return inv @ h if h else None
    n, loop = 96, []
    for i in range(n):
        t = 2 * math.pi * i / n                          # 0 = front centre (-Y), pi = nape
        x = hw * math.sin(t)
        if math.cos(t) > -0.05:                          # the front hangs straight down in a U, resting on the chest
            u = x / hw
            zz = z - drop * (1 - abs(u) ** 2.4)
            p = skin((x, -2.0, zz), (0, 1, 0))
            y = p.y if p else -0.15
            loop.append(Vector((x, y - link_r * 0.95, zz)))
        else:                                            # the back lies on the nape
            y = -math.cos(t) * hw
            d = Vector((x, y, 0)).normalized()
            p = skin((d.x * 2, d.y * 2, z + 0.02), (-d.x, -d.y, 0))
            r = min(hw * 1.25, Vector((p.x, p.y, 0)).length if p else hw)
            loop.append(Vector((d.x * (r + link_r), d.y * (r + link_r), z + 0.02)))
    for q in loop:
        q.x += C.x
    for _ in range(5):                                   # smooth depth steps (collars, lapels), never into the skin
        ys = [q.y for q in loop]
        for i in range(n):
            sm = (ys[i - 1] + 2 * ys[i] + ys[(i + 1) % n]) / 4
            loop[i].y = min(ys[i], sm) if math.cos(2 * math.pi * i / n) > 0 else sm
    # resample by arc length
    L = [0.0]
    for i in range(n):
        L.append(L[-1] + (loop[(i + 1) % n] - loop[i]).length)
    cnt = max(12, int(L[-1] / (link_r * 1.45)))
    bm = bmesh.new()

    def at(u):
        u = (u % 1.0) * L[-1]
        for i in range(n):
            if L[i + 1] >= u:
                k = (u - L[i]) / max(1e-6, L[i + 1] - L[i])
                return loop[i].lerp(loop[(i + 1) % n], k)
        return loop[0]
    for k in range(cnt):
        c, nx = at(k / cnt), at((k + 0.5) / cnt)
        tan = (nx - at((k - 0.5) / cnt)).normalized()
        out = Vector((c.x - C.x, c.y, 0)).normalized()
        side = tan.cross(out).normalized()
        rot = Matrix((tan, side, out)).transposed().to_4x4()
        tw = Matrix.Rotation(R(28), 4, 'X')
        ring = 14
        vs = []
        for i in range(ring):
            t = 2 * math.pi * i / ring
            q = []
            for j in range(6):
                b = 2 * math.pi * j / 6
                rr = 1 + 0.36 * math.cos(b)
                q.append(bm.verts.new(Matrix.Translation(c) @ rot @ tw @ Vector((
                    math.cos(t) * link_r * 1.25 * rr, math.sin(t) * link_r * 0.95 * rr, math.sin(b) * link_r * 0.36))))
            vs.append(q)
        for i in range(ring):
            for j in range(6):
                bm.faces.new((vs[i][j], vs[(i + 1) % ring][j], vs[(i + 1) % ring][(j + 1) % 6], vs[i][(j + 1) % 6]))
    o = mesh_obj('chain_' + a.name, bm, m, True)
    o.matrix_world = M
    o['actor'] = a.name
    o.pass_index = 2
    front = at(0.0)
    bone = 'mixamorig:Spine2' if 'mixamorig:Spine2' in a.arm.pose.bones else a.bone_at(M @ front)
    a.stick(o, bone)
    pend = None
    if pendant:
        r = link_r * 3.6
        pend = coin('pend_' + a.name, r, (0, 0, 0), m)
        # rest it on the belly: push out until the disc clears the skin
        c = front + Vector((0, 0, -r * 1.05))
        y = c.y
        for dx in (-r, 0, r):
            for dz in (-r, 0, r):
                h, _, _, _ = tree.ray_cast(M @ Vector((c.x + dx * 0.8, -1.6, c.z + dz * 0.8)), (M.to_3x3() @ Vector((0, 1, 0))).normalized(), 2.0 * s)
                if h:
                    y = min(y, (inv @ h).y)
        pend.matrix_world = M @ Matrix.Translation((c.x, y - r * 0.12, c.z)) @ Matrix.Rotation(R(90), 4, 'X')
        pend['actor'] = a.name
        index(pend, 2)
        a.stick(pend, bone)
    a.arm.data.pose_position = 'POSE'
    bpy.context.view_layer.update()
    return o, pend


# ------------------------------------------------------------------ camera
def camera(shot, f0, f1, shake=0.18, step=1):
    """cine camera for the shot: solved once against the scene, placed on every frame, recorded handheld on top."""
    sc = bpy.context.scene
    cam = link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam')))
    sc.camera = cam
    cam.data.clip_start, cam.data.clip_end = 0.02, 3000
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_blades = 0
    shot = dict(shot)
    shot.setdefault('height', 1.7)
    cine.FRAME_SCALE = 1.2

    def where(name, t):
        if name in ACTORS:
            return ACTORS[name].where(t)
        return tuple(shot.get('at', (0, 0, 0))), 180.0
    t0, t1 = (f0 - 1) / FPS, (f1 - 1) / FPS
    note = 'free camera'
    if shot['subject'] in ACTORS and 'cam_at' not in shot and not shot.get('nosolve'):
        sc.frame_set(int(f0))
        shot, note = cine.solve(shot, where, sc, t0, t1, ignore=tuple(shot.pop('ignore', ())))
    print('SOLVE', shot.get('id', ''), note, flush=True)
    for f in range(int(f0), int(f1) + 1, step):
        sc.frame_set(f)
        u = (f - f0) / max(1, f1 - f0)
        cine.place(cam, shot, u, (f - 1) / FPS, where, sc)
        if shake and not shot.get('locked'):
            bpy.context.view_layer.update()
            shakify.apply(cam, shot.get('shake', 'INVESTIGATION'), f, fps=FPS, influence=shot.get('shake_amt', shake))
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_quaternion', frame=f)
        cam.data.keyframe_insert('lens', frame=f)
        cam.data.dof.keyframe_insert('focus_distance', frame=f)
        cam.data.dof.keyframe_insert('aperture_fstop', frame=f)
    return cam


def keyv(o, path, kv, index=-1, interp='BEZIER'):
    """Key a property: kv = [(frame, value), ...]."""
    for f, v in kv:
        if index >= 0:
            getattr(o, path)[index] = v
        else:
            setattr(o, path, v)
        o.keyframe_insert(path, frame=f, index=index)
    act = o.id_data.animation_data.action
    for fc in act.fcurves:
        if fc.data_path.endswith(path) and (index < 0 or fc.array_index == index):
            for k in fc.keyframe_points:
                k.interpolation = interp


rnd = random.Random


# ------------------------------------------------------------------ set pieces
def nodes(m):
    nt = m.node_tree
    return nt, nt.nodes.new, nt.links.new


def globe(name, loc, r, image, emit=None, spin=0.0):
    """A planet from an equirectangular map, its centre longitude facing -Y. emit = self-lit strength (the moon as a
    light in the sky); None = lit by the set's sun."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, N, Lk = nodes(m)
    tc = N('ShaderNodeTexCoord')
    sp = N('ShaderNodeSeparateXYZ')
    Lk(tc.outputs['Object'], sp.inputs[0])
    neg = []
    for k in ('Y', 'X'):
        q = N('ShaderNodeMath')
        q.operation = 'MULTIPLY'
        q.inputs[1].default_value = -1
        Lk(sp.outputs[k], q.inputs[0])
        neg.append(q)
    cb = N('ShaderNodeCombineXYZ')
    Lk(neg[0].outputs[0], cb.inputs['X'])
    Lk(neg[1].outputs[0], cb.inputs['Y'])
    Lk(sp.outputs['Z'], cb.inputs['Z'])
    im = N('ShaderNodeTexEnvironment')
    im.image = bpy.data.images.load(image, check_existing=True)
    Lk(cb.outputs[0], im.inputs['Vector'])
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 1.0
    if emit:
        gm = N('ShaderNodeGamma')
        gm.inputs['Gamma'].default_value = 1.5
        Lk(im.outputs['Color'], gm.inputs['Color'])
        b.inputs['Base Color'].default_value = (0, 0, 0, 1)
        b.inputs['Specular IOR Level'].default_value = 0
        Lk(gm.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = emit
    else:
        Lk(im.outputs['Color'], b.inputs['Base Color'])
    o = ball(name, r, loc, m, seg=128)
    o.rotation_euler = (0, 0, R(spin))
    return o


def stars(strength=1.0, density=260.0, size=0.045):
    """Star field in the world shader, seen by the camera only (it must not light or grey the set)."""
    nt = bpy.context.scene.world.node_tree
    N, Lk = nt.nodes.new, nt.links.new
    bg = nt.nodes['Background']
    tc = N('ShaderNodeTexCoord')
    vo = N('ShaderNodeTexVoronoi')
    vo.inputs['Scale'].default_value = density
    Lk(tc.outputs['Generated'], vo.inputs['Vector'])
    lt = N('ShaderNodeMapRange')
    lt.inputs['From Min'].default_value, lt.inputs['From Max'].default_value = size, size * 0.4
    Lk(vo.outputs['Distance'], lt.inputs['Value'])
    sp = N('ShaderNodeSeparateColor')
    Lk(vo.outputs['Color'], sp.inputs[0])
    pw = N('ShaderNodeMath')
    pw.operation = 'POWER'
    pw.inputs[1].default_value = 5.0
    Lk(sp.outputs[0], pw.inputs[0])
    mu = N('ShaderNodeMath')
    mu.operation = 'MULTIPLY'
    Lk(lt.outputs['Result'], mu.inputs[0])
    Lk(pw.outputs[0], mu.inputs[1])
    lp = N('ShaderNodeLightPath')
    m2 = N('ShaderNodeMath')
    m2.operation = 'MULTIPLY'
    Lk(mu.outputs[0], m2.inputs[0])
    Lk(lp.outputs['Is Camera Ray'], m2.inputs[1])
    m3 = N('ShaderNodeMath')
    m3.operation = 'MULTIPLY'
    m3.inputs[1].default_value = strength * 3
    Lk(m2.outputs[0], m3.inputs[0])
    bg.inputs['Color'].default_value = (1, 1, 1, 1)
    Lk(m3.outputs[0], bg.inputs['Strength'])


def flame(name, loc, w, h, f0, f1, seed=0.0, strength=3.0, rz=0.0):
    """A tongue-of-fire card: rising noise eats a tapered shape; emission with a transparent edge."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, l in enumerate(me.loops):
        uv.data[i].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
    o = link(bpy.data.objects.new(name, me))
    o.location, o.rotation_euler = loc, (0, 0, R(rz))
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, N, Lk = nodes(m)
    nt.nodes.clear()

    def M(op, a, b=None, clamp=False):
        n = N('ShaderNodeMath')
        n.operation, n.use_clamp = op, clamp
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                Lk(v, n.inputs[i])
        return n.outputs[0]
    tc = N('ShaderNodeTexCoord')
    sp = N('ShaderNodeSeparateXYZ')
    Lk(tc.outputs['UV'], sp.inputs[0])
    x, y = sp.outputs['X'], sp.outputs['Y']
    t = N('ShaderNodeValue')
    t.outputs[0].default_value = seed
    t.outputs[0].keyframe_insert('default_value', frame=f0)
    t.outputs[0].default_value = seed + (f1 - f0) / FPS * 1.7
    t.outputs[0].keyframe_insert('default_value', frame=f1)
    for k in nt.animation_data.action.fcurves[0].keyframe_points:
        k.interpolation = 'LINEAR'
    cb = N('ShaderNodeCombineXYZ')
    Lk(M('ADD', M('MULTIPLY', x, 2.2 * w), seed * 7.1), cb.inputs[0])
    Lk(M('SUBTRACT', M('MULTIPLY', y, 1.3 * h), t.outputs[0]), cb.inputs[1])
    Lk(M('MULTIPLY', t.outputs[0], 0.35), cb.inputs[2])
    nz = N('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value, nz.inputs['Distortion'].default_value = 1.5, 5, 0.6
    Lk(cb.outputs[0], nz.inputs['Vector'])
    edge = M('SUBTRACT', 1.0, M('POWER', M('ABSOLUTE', M('SUBTRACT', M('MULTIPLY', x, 2), 1)), 2.5))
    body = M('SUBTRACT', M('ADD', M('MULTIPLY', nz.outputs['Fac'], 1.9), M('MULTIPLY', edge, 0.55)), M('ADD', M('MULTIPLY', y, 1.35), 0.72))
    a = M('MULTIPLY', body, 3.2, True)
    em = N('ShaderNodeEmission')
    Lk(M('MULTIPLY', M('POWER', a, 1.6), strength), em.inputs['Strength'])
    tr = N('ShaderNodeBsdfTransparent')
    mx = N('ShaderNodeMixShader')
    out = N('ShaderNodeOutputMaterial')
    Lk(a, mx.inputs[0])
    Lk(tr.outputs[0], mx.inputs[1])
    Lk(em.outputs[0], mx.inputs[2])
    Lk(mx.outputs[0], out.inputs[0])
    me.materials.append(m)
    o.visible_shadow = False
    o['cine_ignore'] = 1
    return o


def curves(o, data):
    """Fast keys: data = {path: [(frame, (x, y, z)), ...]} written straight into F-curves (linear)."""
    o.animation_data_create()
    act = bpy.data.actions.new(o.name)
    o.animation_data.action = act
    for path, kv in data.items():
        for i in range(3):
            fc = act.fcurves.new(path, index=i)
            fc.keyframe_points.add(len(kv))
            fc.keyframe_points.foreach_set('co', [c for f, v in kv for c in (f, v[i])])
            for k in fc.keyframe_points:
                k.interpolation = 'LINEAR'
            fc.update()


def ballistic(o, fh, v, w, f1, g=9.8, slow=1.0, ground=None, step=2):
    """Throw an object at frame fh with velocity v and spin w (rad/s); optional floor with a dead bounce."""
    p, r = Vector(o.location), Vector(o.rotation_euler)
    v = Vector(v)
    L, Q = [(fh - 1, tuple(p))], [(fh - 1, tuple(r))]
    dt = step / FPS * slow
    f = fh
    while f <= f1 + step:
        L.append((f, tuple(p)))
        Q.append((f, tuple(r)))
        p = p + v * dt
        v = v + Vector((0, 0, -g)) * dt
        r = r + Vector(w) * dt
        if ground is not None and p.z < ground and v.z < 0:
            p.z = ground
            v = Vector((v.x * 0.5, v.y * 0.5, -v.z * 0.28))
            w = Vector(w) * 0.4
        f += step
    curves(o, {'location': L, 'rotation_euler': Q})


def brick_tower(name, loc, r=1.0, courses=20, n=14, h=0.22, m=None, cap=True):
    """A round tower of separate bricks with battlements. Returns the bricks (each can be thrown)."""
    m = m or mat('brick', 0.62, 0.8, bump=0.25, bscale=9)
    out = []
    w = 2 * math.pi * r / n * 0.955
    proto = None
    for c in range(courses + (1 if cap else 0)):
        for i in range(n):
            if c == courses and i % 2:
                continue
            rr = r * (1.12 if c >= courses - 1 else 1.0)
            a = 2 * math.pi * (i + 0.5 * (c % 2)) / n
            p = Vector(loc) + Vector((math.cos(a) * rr, math.sin(a) * rr, h * (c + 0.5)))
            if proto is None:
                proto = box(name, (0.30, w, h * 0.93), p, m, bevel=0.018)
                o = proto
            else:
                o = link(bpy.data.objects.new(name, proto.data))
                o.location = p
            o.rotation_euler = (0, 0, a)
            out.append(o)
    return out


def coin_mesh(r=0.11, m=None):
    """One light coin mesh for rains and piles (instances share it)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=r, radius2=r, depth=r * 0.17)
    for s in (1, -1):
        for sz in ((r * 0.5, r * 0.85), (r * 0.12, r * 1.4)):
            g = bmesh.ops.create_cube(bm, size=1.0)['verts']
            for v in g:
                v.co = Vector((v.co.x * sz[0], v.co.y * sz[1], v.co.z * r * 0.05 + s * r * 0.1))
    me = bpy.data.meshes.new('coin')
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m or mat('coin', 0.80, 0.22, 1.0))
    return me


def fall(n, me, box_, f0, f1, speed=5.0, seed=1, spin=9.0):
    """Instances falling through a box ((x0,x1),(y0,y1),(z0,z1)), looping, for rain of coins, cards, ash."""
    rd = random.Random(seed)
    (x0, x1), (y0, y1), (z0, z1) = box_
    H = z1 - z0
    for i in range(n):
        o = link(bpy.data.objects.new('fall', me))
        o['cine_ignore'] = 1
        x, y, u, sp = rd.uniform(x0, x1), rd.uniform(y0, y1), rd.random(), speed * rd.uniform(0.8, 1.25)
        r0, w = [rd.uniform(0, 6.3) for _ in range(3)], [rd.uniform(-spin, spin) for _ in range(3)]
        L, Q, last = [], [], None
        for f in range(int(f0) - 1, int(f1) + 2):
            t = (f - f0) / FPS
            d = (u * H + sp * t)
            k = int(d // H)
            z = z1 - (d % H)
            if last is not None and k != last:
                L.append((f - 0.02, (x, y, z0 - 5)))
                L.append((f - 0.01, (x, y, z1 + 5)))
            last = k
            L.append((f, (x, y, z)))
            Q.append((f, tuple(r0[j] + w[j] * t for j in range(3))))
        curves(o, {'location': L, 'rotation_euler': Q})


def pile(me, centre, r, h, n, seed=2, floor_z=0.0):
    """A heap of coins: instances on a noisy cone."""
    rd = random.Random(seed)
    core = cyl('heap', r * 0.96, h * 0.95, (centre[0], centre[1], floor_z + h * 0.47), mat('coin_d', 0.35, 0.4, 1.0), seg=40, r2=0.05)
    for i in range(n):
        q = math.sqrt(rd.random())
        a = rd.uniform(0, 6.283)
        z = floor_z + h * (1 - q) + rd.uniform(-0.01, 0.03)
        o = link(bpy.data.objects.new('p', me))
        o.location = (centre[0] + math.cos(a) * q * r, centre[1] + math.sin(a) * q * r, z)
        tilt = math.atan2(h, r)
        o.rotation_euler = (rd.uniform(-0.5, 0.5), tilt * rd.uniform(0.6, 1.3), a)
    return core


def crater_ground(size=60, n=220, craters=90, seed=3, m=None, flat=2.5, amp=0.25):
    """Lunar ground: rolling noise plus round craters with raised rims, kept level near the origin."""
    from mathutils import noise
    rd = random.Random(seed)
    C = []
    for _ in range(craters):
        rr = 0.35 + 3.2 * rd.random() ** 4
        C.append((rd.uniform(-size / 2, size / 2), rd.uniform(-size / 2, size / 2), rr))
    vs, fs = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = (i / n - 0.5) * size, (j / n - 0.5) * size
            z = amp * noise.fractal(Vector((x * 0.16, y * 0.16, 1.3)), 1.0, 2.0, 5) + 0.02 * noise.noise(Vector((x * 2.2, y * 2.2, 0)))
            for cx, cy, r in C:
                d = math.hypot(x - cx, y - cy) / r
                if d < 1.6:
                    z += r * 0.20 * ((d * d - 1) if d < 1 else 0) + r * 0.09 * math.exp(-((d - 1) / 0.22) ** 2)
            k = min(1.0, max(0.0, (math.hypot(x, y) - flat) / 3.0))
            vs.append((x, y, z * (0.12 + 0.88 * k)))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            fs.append((a, a + 1, a + n + 2, a + n + 1))
    me = bpy.data.meshes.new('lunar')
    me.from_pydata(vs, [], fs)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m or mat('regolith', 0.42, 1.0, bump=0.5, bscale=7, spec=0.1))
    return link(bpy.data.objects.new('lunar', me))


def picture(name, path, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, N, Lk = nodes(m)
    b = nt.nodes['Principled BSDF']
    im = N('ShaderNodeTexImage')
    im.image = bpy.data.images.load(path, check_existing=True)
    Lk(im.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.35
    if emit:
        Lk(im.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = emit
    return m


def card_mesh(uid, w=0.62):
    """A Meme Royale card: the game's art on the front, a white border, a black back."""
    h = w * 1.25
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    def quad(w, h, z, flip, mi):
        c = [(-w / 2, -h / 2, z), (w / 2, -h / 2, z), (w / 2, h / 2, z), (-w / 2, h / 2, z)]
        t = [(0, 0), (1, 0), (1, 1), (0, 1)]
        if flip:
            c, t = c[::-1], t[::-1]
        f = bm.faces.new([bm.verts.new(v) for v in c])
        f.material_index = mi
        for l, q in zip(f.loops, t):
            l[uv].uv = q
    quad(w * 0.92, h * 0.93, 0.0045, False, 0)
    quad(w, h, 0.003, False, 1)
    quad(w, h, -0.003, True, 1)
    quad(w * 0.9, h * 0.92, -0.0045, True, 2)
    me = bpy.data.meshes.new('card_' + uid)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(picture('art_' + uid, os.path.dirname(os.path.abspath(__file__)) + f'/assets/cards/{uid}.jpg'))
    me.materials.append(mat('cardedge', 0.9, 0.4))
    me.materials.append(mat('cardback', 0.02, 0.25))
    return me
