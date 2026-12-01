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
    vol.inputs['Density'].default_value = 0.032
    vol.inputs['Anisotropy'].default_value = 0.55
    nt.links.new(vol.outputs['Volume'], nt.nodes['Material Output'].inputs['Volume'])
    box('farm_haze', (23.4, 15.4, 6.8), (o.x, o.y, o.z + 3.45), vm, c)
    # morning sun through the slats (east, low)
    bpy.ops.object.light_add(type='SUN', location=(o.x + 20, o.y, o.z + 12))
    sun = link(bpy.context.object, c)
    sun.data.energy = 12.0 if morning else 0.0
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


# ---------------------------------------------------------------- dressing helpers
TEX = os.path.join(W, 'tex3')


def img_mat(name, png, emit=0.0, rough=0.5, alpha=False, metal=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tx = nt.nodes.new('ShaderNodeTexImage')
    p = os.path.join(TEX, png)
    if os.path.exists(p):
        tx.image = bpy.data.images.load(p, check_existing=True)
    nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit > 0:
        nt.links.new(tx.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = emit
    if alpha:
        nt.links.new(tx.outputs['Alpha'], b.inputs['Alpha'])
        m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
    return m


def plane(name, size, loc, rot, m, c):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    ob = bpy.context.object
    ob.name = name
    ob.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    ob.data.materials.append(m)
    return link(ob, c)


def cyl(name, r, h, loc, m, c, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=loc, rotation=rot)
    ob = bpy.context.object
    ob.name = name
    ob.data.materials.append(m)
    return link(ob, c)


def cable(name, pts, r, m, c):
    """A floor cable: a smooth curve through pts with a round profile."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(m)
    c.objects.link(ob)
    return ob


def gpu_rig(name, loc, rot_z, c, rng):
    """An open-frame GPU mining rig: aluminium rails, six graphics cards with twin fans, a PSU, a riser mess."""
    alu = mat('rig_alu', (0.55, 0.56, 0.58), rough=0.35, metal=1.0, noise=0.2)
    pcb = mat('gpu_shroud', (0.06, 0.06, 0.07), rough=0.4, metal=0.5, noise=0.3)
    fan = mat('gpu_fan', (0.02, 0.02, 0.02), rough=0.6)
    led = mat('gpu_led', (0.0, 0.0, 0.0), emit=(0.2, 0.9, 1.0), strength=4.0)
    x0, y0, z0 = loc
    rz = Euler((0, 0, rot_z))
    def P(dx, dy, dz):
        v = rz.to_matrix() @ Vector((dx, dy, dz))
        return (x0 + v.x, y0 + v.y, z0 + v.z)
    for dy in (-0.2, 0.2):
        for dz in (0.0, 0.42):
            box(name + '_rail', (0.9, 0.025, 0.025), P(0, dy, dz + 0.02), alu, c, rot=(0, 0, rot_z))
    for dx in (-0.44, 0.44):
        for dy in (-0.2, 0.2):
            box(name + '_post', (0.025, 0.025, 0.44), P(dx, dy, 0.22), alu, c, rot=(0, 0, rot_z))
    for k in range(6):
        dx = -0.36 + k * 0.145
        g = box(name + '_gpu%d' % k, (0.045, 0.3, 0.13), P(dx, 0.0, 0.52), pcb, c, rot=(0, 0, rot_z))
        for fy in (-0.07, 0.07):
            cyl(name + '_fan', 0.05, 0.008, P(dx + 0.026, fy, 0.52), fan, c, rot=(0, math.pi / 2, rot_z))
        box(name + '_ledstrip', (0.005, 0.26, 0.006), P(dx - 0.024, 0.0, 0.585), led, c, rot=(0, 0, rot_z))
    box(name + '_psu', (0.16, 0.14, 0.09), P(0.3, -0.12, 0.08), pcb, c, rot=(0, 0, rot_z))


def dress_server_farm(info, seed=11):
    """Make the farm feel used: rack details, mining rigs, live screens, signs, a whiteboard, cables everywhere,
    the crew's mess (cans, pizza boxes, papers), stains, a proper camp bed, and a lot of Poly Haven props."""
    rng = random.Random(seed)
    o = info['origin']
    ox, oy, oz = o.x, o.y, o.z
    c = coll('SET_server_farm')
    steel = mat('farm_steel', (0.05, 0.055, 0.06), rough=0.5, metal=0.9, noise=0.3)
    black = mat('cable_black', (0.01, 0.01, 0.01), rough=0.4)
    # --- rack backs: fan grilles and cable bundles on the hot-aisle side
    fanm = mat('rack_fan', (0.015, 0.015, 0.018), rough=0.5, metal=0.6)
    for row in range(4):
        y = oy - 4.5 + row * 3.0
        back = 1 if row % 2 == 0 else -1
        for k in range(8):
            x = ox - 8.0 + k * 0.62
            for fz in (0.6, 1.1, 1.6):
                cyl('rackfan_%d_%d' % (row, k), 0.11, 0.02, (x, y + back * 0.51, oz + fz), fanm, c,
                    rot=(math.pi / 2, 0, 0))
            if rng.random() < 0.5:
                cable('rackcab_%d_%d' % (row, k), [(x, y + back * 0.52, oz + 2.0), (x + 0.1, y + back * 0.6, oz + 2.3),
                                                    (x + 0.05, y + back * 0.5, oz + 2.58)], 0.015, black, c)
    # --- floor cable runs: from every row end to the power box and the desk, plus strays
    pw = Vector((ox - 11.6, oy + 3.8, oz + 0.01))
    for row in range(4):
        y = oy - 4.5 + row * 3.0
        a = Vector((ox - 3.3, y, oz + 0.012))
        pts = [a, a + Vector((1.2, rng.uniform(-0.6, 0.6), 0)), Vector((ox + 2.0, oy - 0.2 + rng.uniform(-0.5, 0.5), oz + 0.012)),
               Vector((ox + 3.4, oy - 0.4, oz + 0.012))]
        cable('floorcab_desk%d' % row, pts, 0.012, black, c)
        b = Vector((ox - 8.4, y, oz + 0.012))
        cable('floorcab_pw%d' % row, [b, b + Vector((-1.0, rng.uniform(-0.5, 0.5), 0)),
                                       Vector((ox - 11.0, pw.y + rng.uniform(-0.4, 0.4), oz + 0.012)), pw], 0.014, black, c)
    for k in range(10):
        s = Vector((ox + rng.uniform(-10, 10), oy + rng.uniform(-7, 7), oz + 0.01))
        pts = [s]
        for j in range(4):
            pts.append(pts[-1] + Vector((rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2), 0)))
        cable('stray%d' % k, pts, rng.choice((0.006, 0.009, 0.012)),
              mat('cable_%d' % (k % 3), [(0.01, 0.01, 0.01), (0.6, 0.45, 0.05), (0.5, 0.05, 0.04)][k % 3], rough=0.45), c)
    # --- mining rigs: on the shelves and on the floor by the west wall
    for k, (x, y, z, r) in enumerate([(-10.9, -2.0, 0.3, math.pi / 2), (-10.9, -2.0, 1.15, math.pi / 2),
                                       (-10.9, 0.2, 0.3, math.pi / 2), (-10.9, 0.2, 1.15, math.pi / 2),
                                       (-9.6, 5.8, 0.0, 0.2), (-8.3, 6.1, 0.0, -0.1), (-9.4, -6.6, 0.0, 0.0)]):
        gpu_rig('rig%d' % k, (ox + x, oy + y, oz + z), r, c, rng)
    # --- the desk: real screens (charts, terminals) with bezels and stands
    bez = mat('bezel', (0.02, 0.02, 0.022), rough=0.35)
    shots = ['screen_chart0.png', 'screen_term0.png', 'screen_chart2.png', 'screen_chart1.png', 'screen_term1.png']
    for k in range(5):
        x = ox + 2.55 + k * 0.52
        zr = 1.12 if k in (1, 2, 3) else 1.12
        ang = (k - 2) * 0.22
        box('mon_bezel%d' % k, (0.5, 0.035, 0.31), (x, oy - 0.22, oz + zr), bez, c, rot=(0, 0, ang))
        plane('mon_screen%d' % k, (0.47, 0.28), (x - math.sin(ang) * 0.019, oy - 0.24 - 0.0, oz + zr),
              (math.pi / 2, 0, ang), img_mat('scr_' + shots[k], shots[k], emit=2.2, rough=0.15), c)
        box('mon_stand%d' % k, (0.04, 0.04, 0.28), (x, oy - 0.2, oz + 0.9), bez, c)
    for k in ('monitor0', 'monitor1', 'monitor2'):          # the old flat placeholders
        ob = bpy.data.objects.get(k)
        if ob:
            bpy.data.objects.remove(ob)
    # a wall of old CRT-style TVs stacked on crates showing the alert, by the desk
    tv = import_ph('Television_01', (ox + 5.6, oy - 0.3, oz + 0.62), rot=(0, 0, -2.6), c=c)
    import_ph('wooden_crate_01', (ox + 5.6, oy - 0.3, oz), rot=(0, 0, 0.3), c=c)
    # --- whiteboard with the charts Mensa draws
    import_ph('standing_chalkboard_01', (ox + 7.2, oy + 1.6, oz), rot=(0, 0, 2.6), c=c)
    plane('whiteboard', (1.2, 0.8), (ox + 2.3, oy + 7.84, oz + 1.6), (math.pi / 2, 0, 0), img_mat('wb', 'whiteboard.png', rough=0.3), c)
    box('wb_frame', (1.28, 0.03, 0.88), (ox + 2.3, oy + 7.86, oz + 1.6), mat('alu_frame', (0.7, 0.7, 0.72), rough=0.3, metal=1.0), c)
    # --- signs on the walls
    for k, (png, loc, rot) in enumerate([('sign_voltage.png', (-11.83, 3.8, 2.2), (math.pi / 2, 0, math.pi / 2)),
                                          ('sign_auth.png', (11.83, -6.0, 2.0), (math.pi / 2, 0, -math.pi / 2)),
                                          ('sign_nosmoke.png', (-4.0, 7.83, 2.1), (math.pi / 2, 0, math.pi)),
                                          ('sign_hearing.png', (-7.5, -7.83, 2.1), (math.pi / 2, 0, 0)),
                                          ('sign_voltage.png', (-6.0, 7.83, 2.1), (math.pi / 2, 0, math.pi))]):
        plane('sign%d' % k, (0.6, 0.42), (ox + loc[0], oy + loc[1], oz + loc[2]), rot, img_mat('sign_' + png, png, rough=0.5), c)
    # --- props everywhere they would end up
    for name, loc, r in [('korean_fire_extinguisher_01', (-11.6, -4.6, 0.0), 1.57), ('korean_fire_extinguisher_01', (11.6, 2.4, 0.0), -1.57),
                         ('WetFloorSign_01', (-1.5, -6.8, 0.0), 0.4), ('metal_toolbox', (1.25, -2.6, 0.9), 0.2),
                         ('cardboard_box_01', (9.9, -6.6, 0.0), 0.3), ('cardboard_box_01', (10.4, -6.7, 0.0), -0.4),
                         ('cardboard_box_01', (10.1, -6.6, 0.42), 0.1), ('ladder_sectioned_01', (11.4, -1.2, 0.0), -1.57),
                         ('old_tyre', (9.0, 4.4, 0.0), 0.0), ('metal_jerrycan', (10.2, 3.4, 0.0), 0.5),
                         ('desk_lamp_arm_01', (4.45, -0.65, 0.76), 2.8), ('vintage_radio_transceiver', (2.7, -0.75, 0.76), 3.0),
                         ('retro_multimeter', (4.2, -0.4, 0.76), 2.0), ('office_notepads', (3.2, -0.85, 0.76), 0.3),
                         ('stationery_supplies', (3.9, -0.8, 0.76), 0.0), ('clipboard', (1.3, -2.4, 0.9), 0.5),
                         ('boombox', (1.6, 2.6, 0.0), -0.5), ('gamepad', (0.95, 1.9, 0.56), 0.7),
                         ('spray_paint_bottles', (-10.6, 6.9, 0.0), 0.0), ('plastic_bottle_gallon', (8.9, 6.9, 0.0), 0.0),
                         ('fire_alarm', (11.83, 0.6, 1.6), -1.57), ('drill_press_01', (10.8, -4.6, 0.0), -1.2),
                         ('trashbag', (-2.6, -7.1, 0.0), 0.3), ('trashbag', (-2.0, -7.3, 0.0), 1.9), ('street_rat', (-2.4, -6.6, 0.0), 2.0),
                         ('can_rusted', (6.8, 6.6, 0.0), 0.0), ('industrial_wall_lamp', (-11.8, -1.0, 3.2), 1.57),
                         ('industrial_wall_lamp', (11.8, 4.0, 3.2), -1.57), ('caged_hanging_light', (2.2, -0.4, 4.2), 0.0),
                         ('caged_hanging_light', (-5.2, 0.0, 4.2), 0.0)]:
        import_ph(name, (ox + loc[0], oy + loc[1], oz + loc[2]), rot=(0, 0, r), c=c)
    # --- the crew's mess: energy drinks, pizza boxes, papers, mugs
    cans = [img_mat('can_' + n, n, rough=0.25, metal=0.6) for n in ('can_green.png', 'can_blue.png', 'can_red.png')]
    spots = [(2.8, -0.6, 0.77), (3.3, -0.4, 0.77), (4.6, -0.95, 0.77), (0.7, 2.2, 0.0), (1.9, 2.0, 0.0), (5.2, 0.4, 0.0),
             (-1.0, -1.2, 0.0), (-2.3, 1.7, 0.0), (6.9, -2.1, 0.0), (0.4, 0.6, 0.0), (8.5, 6.2, 0.55)]
    for k, (x, y, z) in enumerate(spots):
        fallen = z == 0.0 and rng.random() < 0.6
        cyl('can%d' % k, 0.033, 0.12, (ox + x, oy + y, oz + z + (0.033 if fallen else 0.06)), cans[k % 3], c,
            rot=((math.pi / 2, 0, rng.uniform(0, 6.28)) if fallen else (0, 0, rng.uniform(0, 6.28))), verts=20)
    lid = img_mat('pizza', 'pizza_lid.png', rough=0.8)
    card = mat('cardboard', (0.55, 0.42, 0.28), rough=0.9, noise=0.3)
    for k, (x, y, z, rz_) in enumerate([(5.0, -0.8, 0.0, 0.3), (5.05, -0.78, 0.045, 0.1), (5.0, -0.8, 0.09, 0.5),
                                         (1.8, 1.0, 0.0, 1.2), (-0.4, 2.7, 0.0, 2.0)]):
        box('pizza_base%d' % k, (0.4, 0.4, 0.04), (ox + x, oy + y, oz + z + 0.02), card, c, rot=(0, 0, rz_))
        plane('pizza_lid%d' % k, (0.4, 0.4), (ox + x, oy + y, oz + z + 0.0405), (0, 0, rz_), lid, c)
    paper = mat('paper', (0.85, 0.85, 0.82), rough=0.8)
    for k in range(26):
        x, y = rng.uniform(-6, 8), rng.uniform(-6.5, 6.5)
        plane('paper%d' % k, (0.21, 0.297), (ox + x, oy + y, oz + 0.002 + k * 0.0002), (0, 0, rng.uniform(0, 6.28)), paper, c)
    mug = mat('mug', (0.85, 0.82, 0.78), rough=0.3)
    for (x, y) in ((3.05, -0.85), (4.0, -0.5)):
        cyl('mug', 0.04, 0.1, (ox + x, oy + y, oz + 0.81), mug, c)
    # --- oil stains and scuffs on the concrete
    for k in range(9):
        x, y = rng.uniform(-10, 10), rng.uniform(-7, 7)
        s_ = rng.uniform(0.8, 2.2)
        st = img_mat('stain%d' % (k % 3), 'stain%d.png' % (k % 3), rough=0.25, alpha=True)
        plane('stain%d' % k, (s_, s_), (ox + x, oy + y, oz + 0.003), (0, 0, rng.uniform(0, 6.28)), st, c)
    # --- a proper camp bed: mattress, pillow, rumpled sleeping bag
    for nm in ('camp_bed', 'blanket'):
        ob = bpy.data.objects.get(nm)
        if ob:
            bpy.data.objects.remove(ob)
    box('cot_frame', (0.78, 1.95, 0.04), (ox + 1.0, oy + 1.4, oz + 0.4), steel, c, bevel=0.01)
    box('mattress', (0.72, 1.86, 0.1), (ox + 1.0, oy + 1.4, oz + 0.47), mat('mattress', (0.35, 0.36, 0.33), rough=0.95, noise=0.3), c, bevel=0.04)
    box('pillow', (0.5, 0.32, 0.1), (ox + 1.0, oy + 2.15, oz + 0.56), mat('pillow', (0.78, 0.76, 0.7), rough=0.95), c, bevel=0.045)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(ox + 1.0, oy + 1.05, oz + 0.56))
    bag = bpy.context.object
    bag.name = 'sleeping_bag'
    bag.scale = (0.74, 1.2, 0.09)
    bpy.ops.object.transform_apply(scale=True)
    sub = bag.modifiers.new('sub', 'SUBSURF')
    sub.levels = sub.render_levels = 3
    tx = bpy.data.textures.new('rumple', 'CLOUDS')
    tx.noise_scale = 0.18
    dm = bag.modifiers.new('rumple', 'DISPLACE')
    dm.texture = tx
    dm.strength = 0.05
    bag.data.materials.append(mat('sleeping_bag', (0.45, 0.1, 0.06), rough=0.85, noise=0.35))
    link(bag, c)
    return info
