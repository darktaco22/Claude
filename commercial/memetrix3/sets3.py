"""Sets for THE MEMETRIX III (all new). Dressed with open-licensed assets fetched by fetch_assets.py into $W/ext3.

    import sets3
    sets3.build_server_farm(origin=(0, 0, 0))      # the crew's new hideout (sequence 1: the raid)

Each builder returns a dict with handles the scene script animates (e.g. 'leds' for the red alarm, 'shutters').
"""
import math
import os
import random

import bpy
from mathutils import Euler, Vector

W = os.environ.get('W', os.path.expanduser('~/mx_work'))
EXT = os.path.join(W, 'ext3')


# ---------------------------------------------------------------- helpers
def coll(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c


def link(ob, c):
    for u in list(ob.users_collection):
        u.objects.unlink(ob)
    c.objects.link(ob)
    return ob


def mat(name, color=(0.5, 0.5, 0.5), rough=0.6, metal=0.0, emit=None, strength=0.0, noise=0.0, noise_scale=6.0):
    """Principled material with optional emission and a grime/variation noise on base colour and roughness."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit is not None:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = strength
    if noise > 0:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        n = nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = noise_scale
        n.inputs['Detail'].default_value = 8
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color = (*[c * (1 - noise) for c in color], 1)
        ramp.color_ramp.elements[1].color = (*color, 1)
        nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
        nt.links.new(n.outputs['Fac'], ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
        mr = nt.nodes.new('ShaderNodeMapRange')
        mr.inputs['To Min'].default_value = max(0.0, rough - 0.2)
        mr.inputs['To Max'].default_value = min(1.0, rough + 0.2)
        nt.links.new(n.outputs['Fac'], mr.inputs['Value'])
        nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    return m


def box(name, size, loc, m, c, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    ob = bpy.context.object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        md = ob.modifiers.new('bev', 'BEVEL')
        md.width = bevel
        md.segments = 2
    ob.data.materials.append(m)
    return link(ob, c)


def import_ph(name, loc, rot=(0, 0, 0), scale=1.0, c=None):
    """Import a Poly Haven glTF model; returns its parent empty (all parts parented under it)."""
    d = os.path.join(EXT, 'polyhaven', name)
    gl = [f for f in os.listdir(d) if f.endswith('.gltf')] if os.path.isdir(d) else []
    if not gl:
        print('SETS3 missing asset', name)
        return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(d, gl[0]))
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name + '_root', None)
    bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    root.location = loc
    root.rotation_euler = Euler(rot)
    root.scale = (scale, scale, scale)
    if c is not None:
        link(root, c)
        for o in new:
            link(o, c)
    return root


def dupli(root, loc, rot=(0, 0, 0), c=None):
    """Linked duplicate of an imported model (shares meshes: cheap on memory and disk)."""
    new_root = bpy.data.objects.new(root.name + '_dup', None)
    (c or bpy.context.scene.collection).objects.link(new_root)
    for ch in root.children:
        d = ch.copy()
        d.parent = new_root
        (c or bpy.context.scene.collection).objects.link(d)
    new_root.location = loc
    new_root.rotation_euler = Euler(rot)
    new_root.scale = root.scale
    return new_root


# ---------------------------------------------------------------- A. the server farm
def server_rack(name, loc, rot_z, c, rng, leds_out):
    """A 42U rack: steel frame, perforated front door, a column of blinking status LEDs (blue, later red)."""
    rack = mat('rack_steel', (0.035, 0.038, 0.045), rough=0.45, metal=0.9, noise=0.35)
    door = mat('rack_mesh', (0.02, 0.022, 0.026), rough=0.5, metal=0.8)
    w, d, h = 0.6, 1.0, 2.0
    body = box(name, (w, d, h), (loc[0], loc[1], h / 2), rack, c, rot=(0, 0, rot_z), bevel=0.01)
    # front door with a grid of vent slots (an array of thin bars)
    fwd = Vector((math.sin(rot_z), -math.cos(rot_z), 0))     # rack front faces fwd
    side = Vector((math.cos(rot_z), math.sin(rot_z), 0))
    front = Vector(loc[:2] + (0,)) + fwd * (d / 2 + 0.012)
    for k in range(9):
        z = 0.2 + k * 0.2
        box(name + '_vent%d' % k, (w * 0.86, 0.012, 0.012), (front.x, front.y, z), door, c, rot=(0, 0, rot_z))
    # status LEDs: one emissive material per rack, so a driver/keyframe can blink or turn them red
    led_m = bpy.data.materials.new(name + '_led')
    led_m.use_nodes = True
    bs = led_m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (0.0, 0.02, 0.05, 1)
    bs.inputs['Emission Color'].default_value = (0.1, 0.45, 1.0, 1)
    bs.inputs['Emission Strength'].default_value = 6.0 + rng.random() * 6
    for k in range(14):
        z = 0.25 + k * 0.12 + rng.random() * 0.02
        o = side * (w * 0.36) + fwd * 0.006
        box(name + '_led%d' % k, (0.018, 0.006, 0.01), (front.x + o.x, front.y + o.y, z), led_m, c, rot=(0, 0, rot_z))
        if rng.random() < 0.6:
            o2 = side * (w * 0.30)
            box(name + '_ledb%d' % k, (0.018, 0.006, 0.01), (front.x + o2.x, front.y + o2.y, z + 0.03), led_m, c,
                rot=(0, 0, rot_z))
    leds_out.append(led_m)
    return body


def build_server_farm(origin=(0, 0, 0), seed=7):
    """Decommissioned crypto-mining farm, 24 x 16 m, 7 m high. Rows of racks with blue LEDs, cable trays,
    an overhead gantry crane, slatted high windows on the east wall (morning sun shafts through haze), a camp
    corner where the crew sleeps (camp bed, folding chair, hammock), a monitor desk, a floor hatch."""
    rng = random.Random(seed)
    ox, oy, oz = origin
    c = coll('SET_server_farm')
    out = {'leds': [], 'origin': Vector(origin)}
    L, Wd, H = 24.0, 16.0, 7.0
    concrete = mat('farm_concrete', (0.32, 0.31, 0.3), rough=0.85, noise=0.45, noise_scale=3.0)
    wallm = mat('farm_wall', (0.22, 0.23, 0.24), rough=0.9, noise=0.4, noise_scale=2.0)
    steel = mat('farm_steel', (0.05, 0.055, 0.06), rough=0.5, metal=0.9, noise=0.3)
    yellow = mat('farm_yellow', (0.75, 0.55, 0.05), rough=0.55, metal=0.3, noise=0.3)
    # floor, ceiling, walls (east wall with a band of slatted windows high up)
    box('farm_floor', (L, Wd, 0.2), (ox, oy, oz - 0.1), concrete, c)
    box('farm_ceiling', (L, Wd, 0.3), (ox, oy, oz + H + 0.15), wallm, c)
    box('farm_wall_w', (0.3, Wd, H), (ox - L / 2, oy, oz + H / 2), wallm, c)
    box('farm_wall_n', (L, 0.3, H), (ox, oy + Wd / 2, oz + H / 2), wallm, c)
    box('farm_wall_s', (L, 0.3, H), (ox, oy - Wd / 2, oz + H / 2), wallm, c)
    # east wall: solid below 4.6 m, slats 4.6-6.4 m, solid above
    box('farm_wall_e_lo', (0.3, Wd, 4.6), (ox + L / 2, oy, oz + 2.3), wallm, c)
    box('farm_wall_e_hi', (0.3, Wd, 0.6), (ox + L / 2, oy, oz + 6.7), wallm, c)
    for k in range(22):
        y = oy - Wd / 2 + 0.4 + k * (Wd - 0.8) / 21
        box('farm_slat%d' % k, (0.32, 0.22, 1.8), (ox + L / 2, y, oz + 5.5), steel, c)
    # steel roof beams
    for k in range(7):
        x = ox - L / 2 + 2 + k * (L - 4) / 6
        box('farm_beam%d' % k, (0.3, Wd, 0.5), (x, oy, oz + H - 0.25), steel, c)
    # rows of racks: 4 rows x 8, aisles between, facing alternate ways (hot/cold aisles)
    racks = []
    for row in range(4):
        y = oy - 4.5 + row * 3.0
        face = 0.0 if row % 2 == 0 else math.pi
        for k in range(8):
            x = ox - 8.0 + k * 0.62
            racks.append(server_rack('rack_%d_%d' % (row, k), (x, y), face, c, rng, out['leds']))
        # cable tray above the row
        box('tray_%d' % row, (5.2, 0.4, 0.06), (ox - 8.0 + 3.5 * 0.62, y, oz + 2.55), steel, c)
        for k in range(6):
            cx = ox - 8.0 + k * 0.9
            box('cable_%d_%d' % (row, k), (0.9, 0.05, 0.05), (cx + 0.45, y + rng.uniform(-0.12, 0.12), oz + 2.62),
                mat('cable_black', (0.01, 0.01, 0.01), rough=0.4), c)
    out['racks'] = racks
    # floor hatch (the escape route) with yellow hazard frame
    box('hatch_frame', (1.3, 1.3, 0.04), (ox + 6.0, oy - 5.5, oz + 0.02), yellow, c)
    out['hatch'] = box('hatch_lid', (1.1, 1.1, 0.06), (ox + 6.0, oy - 5.5, oz + 0.04), steel, c)
    # props from Poly Haven
    P = {}
    P['crane'] = import_ph('overhead_crane', (ox + 2.0, oy, oz + H - 1.6), c=c)
    for k, (x, y, r) in enumerate([(-11, -7, 0.6), (11, 7, 3.6), (-11, 7, -0.6)]):
        import_ph('flood_lights', (ox + x, oy + y, oz), rot=(0, 0, r), c=c)
    P['gen'] = import_ph('portable_generator', (ox + 9.5, oy + 5.5, oz), rot=(0, 0, 1.2), c=c)
    P['cart'] = import_ph('tool_cart', (ox + 1.2, oy - 2.6, oz), rot=(0, 0, 0.4), c=c)
    import_ph('industrial_storage_cart', (ox + 4.5, oy + 4.0, oz), rot=(0, 0, -0.3), c=c)
    sh = import_ph('steel_frame_shelves_01', (ox - 11.3, oy - 2.0, oz), rot=(0, 0, math.pi / 2), c=c)
    if sh:
        dupli(sh, (ox - 11.3, oy + 0.2, oz), (0, 0, math.pi / 2), c)
    import_ph('steel_frame_shelves_02', (ox + 11.3, oy - 3.0, oz), rot=(0, 0, -math.pi / 2), c=c)
    duct = import_ph('modular_airduct_rectangular_01', (ox - 2.0, oy + 6.5, oz + H - 1.2), rot=(0, 0, 0), c=c)
    if duct:
        for k in range(1, 5):
            dupli(duct, (ox - 2.0 - k * 2.0, oy + 6.5, oz + H - 1.2), (0, 0, 0), c)
    fl = import_ph('mounted_fluorescent_lights', (ox - 6.0, oy - 3.0, oz + H - 0.6), c=c)
    if fl:
        for x in (-6.0, -1.0, 4.0):
            for y in (-3.0, 3.0):
                if (x, y) != (-6.0, -3.0):
                    dupli(fl, (ox + x, oy + y, oz + H - 0.6), (0, 0, 0), c)
    import_ph('modular_industrial_pipes_01', (ox - 11.6, oy - 6.0, oz + 3.0), rot=(0, 0, math.pi / 2), c=c)
    import_ph('power_box_01', (ox - 11.7, oy + 3.8, oz + 1.3), rot=(0, 0, math.pi / 2), c=c)
    import_ph('security_camera_01', (ox + 11.6, oy + 7.6, oz + 5.8), rot=(0, 0, 2.4), c=c)
    import_ph('propane_tank', (ox + 10.8, oy + 3.2, oz), c=c)
    cr = import_ph('old_military_crate', (ox + 8.6, oy + 6.6, oz), rot=(0, 0, 0.2), c=c)
    if cr:
        dupli(cr, (ox + 8.4, oy + 6.4, oz + 0.55), (0, 0, -0.15), c)
    import_ph('plastic_crate_01', (ox - 10.2, oy - 6.8, oz), c=c)
    # the crew's corner: monitor desk, laptop, camp bed, folding stool, hammock between two racks
    desk = import_ph('metal_office_desk', (ox + 3.6, oy - 0.6, oz), rot=(0, 0, math.pi), c=c)
    import_ph('classic_laptop', (ox + 3.6, oy - 0.55, oz + 0.76), rot=(0, 0, math.pi), c=c)
    import_ph('folding_wooden_stool', (ox + 3.4, oy - 1.4, oz), c=c)
    for k in range(3):                                  # wall of monitors on the desk (glowing charts)
        scr = mat('monitor_glow%d' % k, (0.0, 0.0, 0.0), rough=0.2, emit=(0.15, 0.9, 0.35) if k != 1 else (0.9, 0.15, 0.1),
                  strength=3.5)
        box('monitor%d' % k, (0.55, 0.04, 0.34), (ox + 3.0 + k * 0.6, oy - 0.25, oz + 1.12), scr, c)
    cot = mat('cot_canvas', (0.18, 0.22, 0.14), rough=0.9, noise=0.3)
    box('camp_bed', (0.75, 1.9, 0.12), (ox + 1.0, oy + 1.4, oz + 0.42), cot, c)
    for dx in (-0.33, 0.33):
        for dy in (-0.9, 0.9):
            box('camp_leg', (0.03, 0.03, 0.42), (ox + 1.0 + dx, oy + 1.4 + dy, oz + 0.21), steel, c)
    blanket = mat('blanket', (0.35, 0.08, 0.06), rough=0.95, noise=0.4)
    box('blanket', (0.78, 1.1, 0.06), (ox + 1.0, oy + 1.0, oz + 0.5), blanket, c, bevel=0.02)
    out['bed'] = Vector((ox + 1.0, oy + 1.4, oz + 0.48))
    out['desk'] = Vector((ox + 3.6, oy - 0.6, oz))
    out['P'] = P
    return out


def light_server_farm(info, morning=True):
    """Cold blue LED fill, warm-white fluorescents, a low morning sun raking through the east slats, and a
    volumetric haze so the shafts read. Returns the world."""
    sc = bpy.context.scene
    o = info['origin']
    c = coll('SET_server_farm')
    w = bpy.data.worlds.new('farm_world')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.01, 0.012, 0.016, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.3
    # haze: a principled volume in a box filling the hall
    vm = bpy.data.materials.new('farm_haze')
    vm.use_nodes = True
    nt = vm.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    vol = nt.nodes.new('ShaderNodeVolumePrincipled')
    vol.inputs['Density'].default_value = 0.018
    vol.inputs['Anisotropy'].default_value = 0.55
    nt.links.new(vol.outputs['Volume'], nt.nodes['Material Output'].inputs['Volume'])
    box('farm_haze', (23.4, 15.4, 6.8), (o.x, o.y, o.z + 3.45), vm, c)
    # morning sun through the slats (east, low)
    bpy.ops.object.light_add(type='SUN', location=(o.x + 20, o.y, o.z + 12))
    sun = link(bpy.context.object, c)
    sun.data.energy = 9.0 if morning else 0.0
    sun.data.color = (1.0, 0.86, 0.68)
    sun.data.angle = math.radians(0.8)
    sun.rotation_euler = Euler((math.radians(62), 0, math.radians(90)))
    # LED bounce: a few low blue area lights along the rack aisles
    for k in range(4):
        bpy.ops.object.light_add(type='AREA', location=(o.x - 5.8, o.y - 4.5 + k * 3.0 + 1.5, o.z + 1.2))
        a = link(bpy.context.object, c)
        a.data.shape = 'RECTANGLE'
        a.data.size, a.data.size_y = 5.0, 0.4
        a.data.energy = 120
        a.data.color = (0.25, 0.5, 1.0)
        a.rotation_euler = Euler((math.radians(90), 0, 0))
        info.setdefault('led_lights', []).append(a)
    # fluorescent practicals
    for x in (-6.0, -1.0, 4.0):
        for y in (-3.0, 3.0):
            bpy.ops.object.light_add(type='AREA', location=(o.x + x, o.y + y, o.z + 6.2))
            a = link(bpy.context.object, c)
            a.data.shape = 'RECTANGLE'
            a.data.size, a.data.size_y = 1.4, 0.2
            a.data.energy = 90
            a.data.color = (0.85, 0.95, 1.0)
    return w


def alarm(info, t_frame, ramp=6):
    """Every LED snaps from blue to red at t_frame (with a short flicker), the LED fill lights too."""
    for m in info['leds']:
        bs = m.node_tree.nodes['Principled BSDF']
        sock = bs.inputs['Emission Color']
        sock.default_value = (0.1, 0.45, 1.0, 1)
        sock.keyframe_insert('default_value', frame=t_frame - 1)
        sock.default_value = (1.0, 0.05, 0.02, 1)
        sock.keyframe_insert('default_value', frame=t_frame + ramp)
    for a in info.get('led_lights', []):
        a.data.color = (0.25, 0.5, 1.0)
        a.data.keyframe_insert('color', frame=t_frame - 1)
        a.data.color = (1.0, 0.08, 0.05)
        a.data.keyframe_insert('color', frame=t_frame + ramp)
