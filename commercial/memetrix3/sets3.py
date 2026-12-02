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


def import_ph(name, loc, rot=(0, 0, 0), scale=1.0, c=None, keep=None, height=None):
    """Import a Poly Haven glTF model; returns its parent empty (all parts parented under it).
    keep: name substrings - multi-variant assets (e.g. flood_lights holds ~10 lamp variants laid out side by side):
    only matching parts are kept, re-centred on the root (x, y) and stood on the floor.
    height: scale so the model is this tall (some assets import at the wrong scale: shelves_01 came in 10x)."""
    d = os.path.join(EXT, 'polyhaven', name)
    gl = [f for f in os.listdir(d) if f.endswith('.gltf')] if os.path.isdir(d) else []
    if not gl:
        print('SETS3 missing asset', name)
        return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(d, gl[0]))
    new = [o for o in bpy.data.objects if o not in before]
    if keep:
        for o in list(new):
            if o.type == 'MESH' and not any(k in o.name for k in keep):
                new.remove(o)
                bpy.data.objects.remove(o)
    root = bpy.data.objects.new(name + '_root', None)
    bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(b) for o in new if o.type == 'MESH' for b in o.bound_box]
    if pts and (keep or height):
        lo = Vector([min(p[i] for p in pts) for i in range(3)])
        hi = Vector([max(p[i] for p in pts) for i in range(3)])
        if keep:                                       # re-centre the kept variant on the root, on the floor
            shift = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
            for o in new:
                if o.parent is root:
                    o.location -= shift
        if height:
            scale *= height / max(1e-6, hi.z - lo.z)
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
    rack = mat('rack_steel', (0.07, 0.075, 0.085), rough=0.42, metal=0.9, noise=0.4)
    door = mat('rack_mesh', (0.02, 0.022, 0.026), rough=0.5, metal=0.8)
    w, d, h = 0.6, 1.0, 2.0
    body = box(name, (w, d, h), (loc[0], loc[1], h / 2), rack, c, rot=(0, 0, rot_z), bevel=0.01)
    # front door with a grid of vent slots (an array of thin bars)
    fwd = Vector((math.sin(rot_z), -math.cos(rot_z), 0))     # rack front faces fwd
    side = Vector((math.cos(rot_z), math.sin(rot_z), 0))
    front = Vector(loc[:2] + (0,)) + fwd * (d / 2 + 0.012)
    open_rack = rng.random() < 0.3              # door removed: the 1U servers and mining boards show
    if open_rack:
        bez = mat('server_bezel', (0.42, 0.43, 0.45), rough=0.35, metal=0.7, noise=0.3)
        bez_dark = mat('server_bezel_dk', (0.12, 0.12, 0.13), rough=0.4, metal=0.6, noise=0.3)
        z = 0.12
        while z < 1.86:
            u = rng.choice((1, 1, 1, 2, 2, 4))
            hh = u * 0.0445
            if rng.random() > 0.12:                 # a few empty slots
                box(name + '_srv%d' % int(z * 1000), (w * 0.82, 0.03, hh - 0.004),
                    (front.x - fwd.x * 0.02, front.y - fwd.y * 0.02, z + hh / 2),
                    bez if rng.random() < 0.6 else bez_dark, c, rot=(0, 0, rot_z), bevel=0.003)
            z += hh
    else:
        for k in range(9):
            z = 0.2 + k * 0.2
            box(name + '_vent%d' % k, (w * 0.86, 0.012, 0.012), (front.x, front.y, z), door, c, rot=(0, 0, rot_z))
        # door handle, an asset-tag label and the vendor strip on top
        hp = front + side * (-w * 0.4) + fwd * 0.02
        box(name + '_handle', (0.02, 0.025, 0.22), (hp.x, hp.y, 1.05), mat('chrome', (0.6, 0.6, 0.62), rough=0.2,
            metal=1.0), c, rot=(0, 0, rot_z), bevel=0.005)
    lp = front + side * (w * 0.05) + fwd * 0.004
    box(name + '_label', (0.12, 0.003, 0.05), (lp.x, lp.y, 1.88), mat('label_white', (0.75, 0.75, 0.72),
        rough=0.8), c, rot=(0, 0, rot_z))
    box(name + '_vendor', (w * 0.9, 0.004, 0.06), (front.x, front.y, 1.95), mat('vendor_strip', (0.02, 0.02, 0.022),
        rough=0.3, metal=0.5), c, rot=(0, 0, rot_z))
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
        import_ph('flood_lights', (ox + x, oy + y, oz), rot=(0, 0, r), c=c,
                  keep=('standing_double_a',) if k != 1 else ('standing_single_',))
    P['gen'] = import_ph('portable_generator', (ox + 9.5, oy + 5.5, oz), rot=(0, 0, 1.2), c=c)
    P['cart'] = import_ph('tool_cart', (ox + 1.2, oy - 2.6, oz), rot=(0, 0, 0.4), c=c)
    import_ph('industrial_storage_cart', (ox + 4.5, oy + 4.0, oz), rot=(0, 0, -0.3), c=c)
    sh = import_ph('steel_frame_shelves_01', (ox - 11.3, oy - 1.6, oz), rot=(0, 0, math.pi / 2), c=c, height=2.1)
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
    import_ph('classic_laptop', (ox + 3.6, oy - 0.55, oz + 0.76), rot=(0, 0, math.pi), c=c, scale=0.55)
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
    import atmos                                          # a real morning sky outside the windows, dust in the shafts
    atmos.day_sky(w, 'kloppenheim_06', strength=0.35)
    atmos.dust_motes((o.x, o.y, o.z + 2.2), (22.0, 14.0, 4.0), count=6000, coll=c)
    atmos.tune(sc, step=2.0)
    if 'bay' in info:                                    # the loading bay behind the shutter: thicker haze
        b_ = info['bay']
        box('bay_haze', (3.9, 4.2, 3.5), (b_.x, b_.y, b_.z + 1.8), vm, c)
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
            a.data.energy = 260
            a.data.color = (0.85, 0.95, 1.0)
    sc.view_settings.exposure = 0.5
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
    # every other blue emissive in the room too (the GPU rigs' LEDs)
    for nm in ('gpu_led',):
        m = bpy.data.materials.get(nm)
        if m is None or m in info['leds']:
            continue
        sock = m.node_tree.nodes['Principled BSDF'].inputs['Emission Color']
        c0 = tuple(sock.default_value)
        sock.keyframe_insert('default_value', frame=t_frame - 1)
        sock.default_value = (1.0, 0.06, 0.03, 1)
        sock.keyframe_insert('default_value', frame=t_frame + ramp)
    # rotating red beacons: above the shutter, the desk and the rack rows; they sweep the room from the alarm on
    o = info['origin']
    c = coll('SET_server_farm')
    glass = mat('beacon_glass', (0.3, 0.0, 0.0), emit=(1.0, 0.05, 0.02), strength=0.0, rough=0.2)
    em = glass.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    em.default_value = 0.0
    em.keyframe_insert('default_value', frame=t_frame - 1)
    em.default_value = 25.0
    em.keyframe_insert('default_value', frame=t_frame + 2)
    end = bpy.context.scene.frame_end or 400
    for k, (x, y, z) in enumerate(((-11.55, -4.8, 3.2), (3.6, -0.2, 2.4), (-5.6, 7.6, 3.0), (-5.6, -7.6, 3.0))):
        cyl('beacon_base', 0.07, 0.05, (o.x + x, o.y + y, o.z + z - 0.06), steel_dark(), c, verts=16)
        cyl('beacon_dome', 0.06, 0.12, (o.x + x, o.y + y, o.z + z + 0.03), glass, c, verts=16)
        bpy.ops.object.light_add(type='SPOT', location=(o.x + x, o.y + y, o.z + z + 0.03))
        sp = link(bpy.context.object, c)
        sp.name = 'beacon_spot%d' % k
        sp.data.color = (1.0, 0.06, 0.02)
        sp.data.spot_size = math.radians(40)
        sp.data.spot_blend = 0.6
        sp.data.energy = 0.0
        sp.data.keyframe_insert('energy', frame=t_frame - 1)
        sp.data.energy = 900.0
        sp.data.keyframe_insert('energy', frame=t_frame + 2)
        sp.rotation_mode = 'XYZ'
        for f in range(t_frame, end + 1, 3):                  # 1.5 turns a second, beam tilted 15 deg down
            sp.rotation_euler = (math.radians(75), 0, (f - t_frame) / 30.0 * 2 * math.pi * 1.5 + k)
            sp.keyframe_insert('rotation_euler', frame=f)
        for fc in sp.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'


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
        zr = 1.12
        # monitors curve around the chair (at y - 1.4): each one turns to face it
        ang = math.atan2((x - (ox + 3.6)), 1.2) * 0.8
        nrm = Vector((math.sin(ang), -math.cos(ang), 0))                # screen normal toward the chair
        cen = Vector((x, oy - 0.22, oz + zr))
        box('mon_bezel%d' % k, (0.5, 0.035, 0.31), tuple(cen), bez, c, rot=(0, 0, ang))
        sp = cen + nrm * 0.019
        plane('mon_screen%d' % k, (0.47, 0.28), tuple(sp), (math.pi / 2, 0, ang),
              img_mat('scr_' + shots[k], shots[k], emit=2.2, rough=0.15), c)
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
    for name, loc, r in [('korean_fire_extinguisher_01', (-11.6, -2.75, 0.0), 1.57), ('korean_fire_extinguisher_01', (11.6, 2.4, 0.0), -1.57),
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
        import_ph(name, (ox + loc[0], oy + loc[1], oz + loc[2]), rot=(0, 0, r), c=c,
                  scale={'gamepad': 0.38}.get(name, 1.0))     # gamepad imports ~2.5x too big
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
    cloth_mesh('sleeping_bag', sleeping_bag_shape(ox + 1.0, oy + 1.12, oz + 0.515),
               mat('sleeping_bag', (0.42, 0.06, 0.04), rough=0.5, noise=0.3, noise_scale=12.0), c, rumple=0.012)
    cloth_mesh('bag_flap', bag_flap_shape(ox + 1.0, oy + 1.12, oz + 0.515),
               mat('bag_lining', (0.55, 0.42, 0.24), rough=0.95, noise=0.3), c, rumple=0.008)
    dress_walls(info, rng)
    story_props(info, rng)
    return info


def corrugated(name, color):
    """Corrugated steel cladding: a wave bump plus grime noise."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = mat(name + '_base', color, rough=0.6, metal=0.7, noise=0.45, noise_scale=1.5).copy()
    m.name = name
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    wv = nt.nodes.new('ShaderNodeTexWave')
    wv.wave_profile = 'SIN'
    wv.inputs['Scale'].default_value = 7.0
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.6
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    nt.links.new(wv.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def dress_walls(info, rng):
    """Break up the bare walls: corrugated cladding bays, conduit runs with junction boxes, vents, an electrical
    panel bank, graffiti and posters, and drop cables for every hanging lamp."""
    o = info['origin']
    ox, oy, oz = o.x, o.y, o.z
    c = coll('SET_server_farm')
    clad = corrugated('farm_cladding', (0.16, 0.18, 0.2))
    conduit = mat('conduit', (0.45, 0.46, 0.47), rough=0.35, metal=1.0, noise=0.2)
    jbox = mat('jbox', (0.5, 0.52, 0.5), rough=0.5, metal=0.6, noise=0.3)
    # cladding bays on the north and south walls (between pilasters)
    for side, y, ry in (('n', 7.83, math.pi), ('s', -7.83, 0.0)):
        for k in range(6):
            x = -10 + k * 4
            plane('clad_%s%d' % (side, k), (3.6, 3.8), (ox + x, oy + y + (-0.02 if side == 'n' else 0.02), oz + 2.6),
                  (math.pi / 2, 0, ry), clad, c)
            box('pilaster_%s%d' % (side, k), (0.3, 0.25, 6.9), (ox + x + 2.0, oy + y, oz + 3.45),
                mat('farm_steel', (0.05, 0.055, 0.06)), c)
    # conduit runs at 3 m along three walls, with junction boxes every few metres
    for (a, b) in (((-11.8, -7.6), (-11.8, 7.6)), ((-11.6, 7.8), (11.6, 7.8)), ((-11.6, -7.8), (11.6, -7.8))):
        A, B = Vector((ox + a[0], oy + a[1], oz + 3.0)), Vector((ox + b[0], oy + b[1], oz + 3.0))
        for dz in (0.0, 0.09, 0.18):
            d = B - A
            ang = math.atan2(d.y, d.x)
            cyl('conduit', 0.025, d.length, tuple((A + B) / 2 + Vector((0, 0, dz))), conduit, c,
                rot=(0, math.pi / 2, ang), verts=12)
        for k in range(int((B - A).length // 3)):
            p = A + (B - A).normalized() * (1.5 + k * 3)
            box('jbox', (0.18, 0.18, 0.24), tuple(p + Vector((0, 0, 0.09))), jbox, c)
    # vents high on the west wall
    vent = mat('vent', (0.08, 0.085, 0.09), rough=0.4, metal=0.8)
    for k in range(4):
        y = oy - 6 + k * 4
        box('vent%d' % k, (0.06, 1.0, 0.6), (ox - 11.82, y, oz + 5.2), vent, c)
        for j in range(6):
            box('vent_slat', (0.07, 0.95, 0.03), (ox - 11.8, y, oz + 4.95 + j * 0.1), steel_dark(), c)
    # an electrical panel bank on the west wall next to the power box (Poly Haven utility boxes)
    for k in range(3):
        import_ph('utility_box_01' if k % 2 else 'utility_box_02', (ox - 11.65, oy + 5.0 + k * 0.9, oz + 0.9),
                  rot=(0, 0, math.pi / 2), c=c)
    # graffiti / posters: reuse the sign and screen textures as torn posters at odd angles
    for k, (png, x, y, rz, z) in enumerate([('screen_chart3.png', -9.0, 7.81, math.pi, 1.9),
                                            ('screen_alert.png', 6.0, -7.81, 0.0, 1.8),
                                            ('whiteboard.png', 9.5, 7.81, math.pi, 2.2)]):
        plane('poster%d' % k, (0.8, 0.5), (ox + x, oy + y, oz + z), (math.pi / 2, rng.uniform(-0.08, 0.08), rz),
              img_mat('poster_' + png, png, rough=0.7), c)
    # drop cables for the hanging lamps
    for ob in [o_ for o_ in bpy.data.objects if o_.name.startswith('caged_hanging_light')]:
        if ob.parent is None and ob.type == 'EMPTY':
            p = ob.location
            cyl('lamp_cable', 0.006, 7.0 - p.z, (p.x, p.y, p.z + (7.0 - p.z) / 2 + 0.25), mat('cable_black', (0.01, 0.01, 0.01)), c, verts=8)




def cloth_mesh(name, grid, m, c, thick=0.006, rumple=0.01, smooth=2):
    """A cloth surface from a grid of points (rows of equal length): solidified, subdivided, lightly rumpled."""
    rows = len(grid)
    cols = len(grid[0])
    verts = [p for row in grid for p in row]
    faces = [(i * cols + j, i * cols + j + 1, (i + 1) * cols + j + 1, (i + 1) * cols + j)
             for i in range(rows - 1) for j in range(cols - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    uvl = me.uv_layers.new(name='UVMap')
    for p_ in me.polygons:
        p_.use_smooth = True
        for li in p_.loop_indices:
            k = me.loops[li].vertex_index
            uvl.data[li].uv = ((k % cols) / (cols - 1), (k // cols) / (rows - 1) * 2.0)
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(m)
    so = ob.modifiers.new('thick', 'SOLIDIFY')
    so.thickness = thick
    if rumple:
        tx = bpy.data.textures.get('cloth_rumple') or bpy.data.textures.new('cloth_rumple', 'CLOUDS')
        tx.noise_scale = 0.09
        dm = ob.modifiers.new('rumple', 'DISPLACE')
        dm.texture, dm.texture_coords, dm.strength = tx, 'GLOBAL', rumple
    sb = ob.modifiers.new('sub', 'SUBSURF')
    sb.levels = sb.render_levels = smooth
    return link(ob, c)


def sleeping_bag_shape(cx, cy, z0, L=1.55, W=0.74, H=0.11, open_frac=0.3):
    """A slept-in mummy bag lying on the mattress, foot toward -y: puffy cross-section, quilted channels every
    18 cm, a tapered foot box; the top 30 % is unzipped and thrown open (that part is the flap)."""
    rows = []
    nu, nv = 40, 18
    for i in range(nu + 1):
        u = i / nu                                       # 0 = foot, 1 = shoulders
        if u > 1 - open_frac:
            u = 1 - open_frac + (u - (1 - open_frac)) * 0.25   # the shell stops where it is unzipped
        y = cy - L / 2 + u * L
        w = W * (0.62 + 0.38 * min(1.0, u / 0.35) ** 0.5)       # foot taper
        quilt = 1 - 0.22 * (0.5 + 0.5 * math.cos(2 * math.pi * (u * L) / 0.18)) ** 4
        hh = H * quilt * (0.7 + 0.3 * min(1.0, u / 0.15))
        row = []
        for j in range(nv + 1):
            v = j / nv * 2 - 1
            prof = max(0.0, 1 - abs(v) ** 2.4) ** 0.5          # flat sides, round top
            row.append((cx + v * w / 2 + 0.03 * math.sin(u * 5.0), y, z0 + hh * prof + 0.004))
        rows.append(row)
    return rows


def bag_flap_shape(cx, cy, z0, L=1.55, W=0.74, open_frac=0.3):
    """The unzipped top of the bag, folded back diagonally over the side (lining up): it hangs off the +x edge."""
    rows = []
    nu, nv = 14, 16
    y0 = cy - L / 2 + (1 - open_frac) * L
    for i in range(nu + 1):
        u = i / nu
        y = y0 + u * open_frac * L * 0.95
        row = []
        for j in range(nv + 1):
            v = j / nv
            x = cx - W / 2 + v * W * 1.05 + 0.12 * u
            # lies on the mattress, then rolls over the +x edge and droops
            edge = cx + 0.36
            z = z0 + 0.02 + 0.03 * math.sin(math.pi * v) * (1 - u)
            if x > edge:
                d = x - edge
                x = edge + d * 0.35
                z = z0 + 0.02 - d * 0.9
            row.append((x, y, z))
        rows.append(row)
    return rows


def story_props(info, rng):
    """The things the raid needs: the roll-up shutters the Liquidators burst through (one object per slat, so the
    scene can bulge and scatter them), Slerf's hammock between two racks, Michi's folding chair by the bed, the
    crane's pallet of mining rigs on chains, and the crane's dangling control pendant (Mensa's "lever")."""
    o = info['origin']
    ox, oy, oz = o.x, o.y, o.z
    c = coll('SET_server_farm')
    steel = steel_dark()
    galv = mat('shutter_galv', (0.38, 0.39, 0.4), rough=0.45, metal=1.0, noise=0.45, noise_scale=4.0)
    yellow = mat('farm_yellow', (0.75, 0.55, 0.05), rough=0.55, metal=0.3, noise=0.3)
    # --- roll-up shutter in the west wall: 2.8 m wide, 2.7 m high, 18 ribbed slats
    sy, sw, sh = oy - 4.8, 2.8, 2.7
    box('shutter_frame_l', (0.16, 0.12, sh + 0.25), (ox - 11.78, sy - sw / 2 - 0.06, oz + (sh + 0.25) / 2), steel, c)
    box('shutter_frame_r', (0.16, 0.12, sh + 0.25), (ox - 11.78, sy + sw / 2 + 0.06, oz + (sh + 0.25) / 2), steel, c)
    box('shutter_housing', (0.42, sw + 0.3, 0.32), (ox - 11.66, sy, oz + sh + 0.12), steel, c, bevel=0.02)
    slats = []
    n = 18
    for k in range(n):
        z = oz + (k + 0.5) * sh / n
        sl = box('shutter_slat%02d' % k, (0.05, sw, sh / n - 0.006), (ox - 11.74, sy, z), galv, c, bevel=0.012)
        slats.append(sl)
    box('shutter_bottom', (0.08, sw, 0.05), (ox - 11.73, sy, oz + 0.025), steel, c)
    # cut the opening in the west wall (three pieces around it) and put a loading bay behind it, lit by a warm
    # sodium light through haze: once the shutter bursts, the bots charge in silhouetted against it
    ww = bpy.data.objects.get('farm_wall_w')
    if ww is not None:
        bpy.data.objects.remove(ww)
    wallm = mat('farm_wall', (0.22, 0.23, 0.24), rough=0.9, noise=0.4, noise_scale=2.0)
    y_lo, y_hi = sy - sw / 2 - 0.12, sy + sw / 2 + 0.12
    box('farm_wall_w_s', (0.3, y_lo - (oy - 8.0), 7.0), (ox - 12.0, (oy - 8.0 + y_lo) / 2, oz + 3.5), wallm, c)
    box('farm_wall_w_n', (0.3, oy + 8.0 - y_hi, 7.0), (ox - 12.0, (y_hi + oy + 8.0) / 2, oz + 3.5), wallm, c)
    box('farm_wall_w_top', (0.3, y_hi - y_lo, 7.0 - sh), (ox - 12.0, sy, oz + sh + (7.0 - sh) / 2), wallm, c)
    bay = mat('bay_concrete', (0.25, 0.24, 0.23), rough=0.9, noise=0.5, noise_scale=3.0)
    box('bay_floor', (4.0, 4.4, 0.2), (ox - 14.15, sy, oz - 0.1), bay, c)
    box('bay_ceiling', (4.0, 4.4, 0.2), (ox - 14.15, sy, oz + 3.6), bay, c)
    clad = corrugated('bay_cladding', (0.3, 0.28, 0.25))      # ribbed, grimy steel walls, not flat paint
    for dy in (-2.3, 2.3):
        box('bay_wall', (4.0, 0.2, 3.8), (ox - 14.15, sy + dy, oz + 1.8), clad, c)
    box('bay_back', (0.2, 4.4, 3.8), (ox - 16.2, sy, oz + 1.8), clad, c)
    bpy.ops.object.light_add(type='AREA', location=(ox - 15.6, sy, oz + 2.6))
    lt = link(bpy.context.object, c)
    lt.name = 'bay_sodium'
    lt.data.shape, lt.data.size, lt.data.size_y = 'RECTANGLE', 3.0, 1.2
    lt.data.energy, lt.data.color = 300.0, (1.0, 0.5, 0.2)
    lt.rotation_euler = Euler((0, math.radians(-70), 0))     # aimed into the hall through the opening
    info['bay_light'] = lt
    info['bay'] = Vector((ox - 14.15, sy, oz))
    # dress the bay (seen through the opening and in silhouette behind the bots): pallets, crates, a tyre,
    # jerrycans, trash, yellow bollards, rubber dock bumpers, a caged work light, tyre marks
    bx = ox - 14.15
    wood = mat('pallet_wood', (0.42, 0.3, 0.18), rough=0.85, noise=0.5)
    def pallet(x, y, z, rz):
        R = Euler((0, 0, rz)).to_matrix()
        for k in range(5):
            d_ = R @ Vector((0, -0.5 + k * 0.25, 0))
            box('bay_pallet_board', (1.2, 0.14, 0.025), (x + d_.x, y + d_.y, z + 0.13), wood, c, rot=(0, 0, rz))
        for k in range(3):
            d_ = R @ Vector((0, -0.5 + k * 0.5, 0))
            box('bay_pallet_runner', (1.2, 0.1, 0.1), (x + d_.x, y + d_.y, z + 0.05), wood, c, rot=(0, 0, rz))
    for k in range(4):                                   # a leaning stack of empty pallets against the back wall
        pallet(bx - 1.3, sy + 1.3, oz + k * 0.145, 0.05 * (k % 2) - 0.02)
    pallet(bx - 1.2, sy - 1.2, oz, 0.3)
    for (dx, dy, dz, r_, nm) in ((-1.25, -1.2, 0.145, 0.25, 'wooden_crate_01'), (-1.3, -1.3, 0.5, 0.4, 'cardboard_box_01'),
                                 (0.2, -1.75, 0.0, 0.1, 'wooden_crate_01'), (0.9, 1.75, 0.0, 0.0, 'plastic_crate_01'),
                                 (0.6, 1.8, 0.0, 0.6, 'metal_jerrycan'), (0.2, 1.85, 0.0, -0.4, 'metal_jerrycan'),
                                 (-0.3, 1.6, 0.0, 0.0, 'old_tyre'), (1.3, -1.8, 0.0, 0.8, 'trashbag'),
                                 (1.1, -1.4, 0.0, 2.0, 'trashbag')):
        import_ph(nm, (bx + dx, sy + dy, oz + dz), rot=(0, 0, r_), c=c)
    bol = mat('bollard_yellow', (0.8, 0.6, 0.05), rough=0.5, metal=0.2, noise=0.4)
    for dy in (-1.65, 1.65):                             # bollards guarding the door frame
        cyl('bay_bollard', 0.08, 1.0, (ox - 12.55, sy + dy, oz + 0.5), bol, c, verts=16)
        box('bay_bumper', (0.12, 0.3, 0.45), (ox - 16.05, sy + dy * 0.6, oz + 0.9), mat('rubber', (0.02, 0.02, 0.02), rough=0.8), c)
    import_ph('caged_hanging_light', (bx + 0.6, sy, oz + 3.0), c=c)
    for k in range(3):                                   # tyre marks / grime on the bay floor
        st_ = img_mat('stain%d' % k, 'stain%d.png' % k, rough=0.25, alpha=True)
        plane('bay_stain%d' % k, (1.6, 1.0), (bx - 0.6 + k * 0.7, sy + (k - 1) * 0.6, oz + 0.004), (0, 0, 0.3 * k), st_, c)
    for k in range(9):                               # hazard stripes on the floor in front of it
        box('shutter_hazard%d' % k, (0.5, 0.12, 0.004), (ox - 11.3, sy - sw / 2 + 0.15 + k * 0.32, oz + 0.002),
            yellow, c, rot=(0, 0, 0.7))
    info['shutters'] = slats
    # --- Slerf's hammock between the ends of rack rows 2 and 3 (hot aisle, y 2.0..4.0, x -3.45)
    rope = mat('hammock_rope', (0.55, 0.48, 0.36), rough=0.9)
    cloth = mat('hammock_cloth', (0.12, 0.3, 0.38), rough=0.9, noise=0.35)
    hx, y0, y1, zt, sag = ox - 3.4, oy + 2.15, oy + 3.85, oz + 1.55, 0.55
    grid = []
    for i in range(25):
        u = i / 24
        y = y0 + (y1 - y0) * u
        drop = sag * (1 - (2 * u - 1) ** 2)
        half = 0.06 + 0.3 * math.sin(math.pi * u) ** 0.7       # gathered at the ends, wide in the middle
        row = []
        for j in range(13):
            v = j / 12 * 2 - 1
            curl = 0.2 * v * v * math.sin(math.pi * u) ** 0.7  # the sides curl up around the sag
            dent = -0.06 * math.exp(-((u - 0.5) / 0.18) ** 2) * (1 - v * v)   # where Slerf lies
            row.append((hx + v * half, y, zt - drop + curl + dent))
        grid.append(row)
    cloth_mesh('hammock', grid, img_mat('hammock_stripes', 'hammock_stripes.png', rough=0.9), c, thick=0.004,
               rumple=0.006)
    for ye in (y0, y1):                                   # wooden spreader bars at the gathered ends
        box('hammock_bar', (0.2, 0.025, 0.025), (hx, ye + (0.04 if ye == y0 else -0.04), zt - 0.01),
            mat('hammock_wood', (0.45, 0.3, 0.16), rough=0.7), c)
    for ye, yr in ((y0, oy + 1.95), (y1, oy + 4.05)):
        cable('hammock_rope', [(hx, ye, zt), (hx, (ye + yr) / 2, zt + 0.2), (hx, yr, oz + 1.92)], 0.012, rope, c)
    info['hammock'] = Vector((hx, (y0 + y1) / 2, zt - sag + 0.05))
    # --- Michi's folding chair by the bed, turned toward it
    alu = mat('chair_alu', (0.5, 0.5, 0.52), rough=0.35, metal=1.0, noise=0.2)
    seatm = mat('chair_canvas', (0.08, 0.09, 0.12), rough=0.9, noise=0.3)
    cx, cy, rz = ox + 2.0, oy + 1.25, math.radians(100)
    R = Euler((0, 0, rz)).to_matrix()
    def CP(dx, dy, dz):
        v = R @ Vector((dx, dy, dz))
        return (cx + v.x, cy + v.y, oz + v.z)
    box('chair_seat', (0.44, 0.42, 0.03), CP(0, 0, 0.45), seatm, c, rot=(0, 0, rz), bevel=0.01)
    box('chair_back', (0.44, 0.03, 0.34), CP(0, 0.22, 0.78), seatm, c, rot=(math.radians(-12), 0, rz), bevel=0.01)
    for sx in (-0.21, 0.21):
        for a_ in (0.35, -0.35):                     # crossed legs (the folding X)
            cyl('chair_leg', 0.012, 0.56, CP(sx, 0.0, 0.25), alu, c, rot=(a_, 0, rz), verts=8)
        cyl('chair_upright', 0.011, 0.62, CP(sx, 0.2, 0.68), alu, c, rot=(math.radians(-12), 0, rz), verts=8)
    info['chair'] = Vector(CP(0, 0, 0.45))
    # --- the crane: control pendant on a cable, and a pallet of mining rigs hanging on chains
    hook = Vector((ox + 2.0, oy - 1.2, oz + 5.4))
    cable('pendant_cable', [tuple(hook), (hook.x + 0.05, hook.y + 0.02, oz + 3.0), (hook.x + 0.1, hook.y, oz + 1.55)],
          0.007, mat('cable_black', (0.01, 0.01, 0.01)), c)
    box('crane_pendant', (0.09, 0.07, 0.3), (hook.x + 0.1, hook.y, oz + 1.4), yellow, c, bevel=0.01)
    for k in range(4):
        cyl('pendant_btn', 0.014, 0.02, (hook.x + 0.1, hook.y - 0.04, oz + 1.5 - k * 0.06),
            mat('btn_red' if k == 0 else 'btn_black', (0.7, 0.03, 0.02) if k == 0 else (0.02, 0.02, 0.02), rough=0.4), c,
            rot=(math.pi / 2, 0, 0), verts=10)
    px, py, pz = ox - 1.0, oy - 0.2, oz + 4.1
    wood = mat('pallet_wood', (0.42, 0.3, 0.18), rough=0.85, noise=0.5)
    for k in range(5):
        box('pallet_board', (1.2, 0.14, 0.025), (px, py - 0.5 + k * 0.25, pz + 0.12), wood, c)
    for k in range(3):
        box('pallet_runner', (1.2, 0.1, 0.1), (px, py - 0.5 + k * 0.5, pz + 0.05), wood, c)
    gpu_rig('pallet_rig_a', (px - 0.3, py, pz + 0.135), 0.0, c, rng)
    gpu_rig('pallet_rig_b', (px + 0.3, py, pz + 0.135), 0.0, c, rng)
    chain = mat('chain', (0.3, 0.3, 0.3), rough=0.5, metal=1.0)
    top = Vector((px, py, oz + 5.6))
    for dx in (-0.55, 0.55):
        for dy in (-0.5, 0.5):
            a_ = Vector((px + dx, py + dy, pz + 0.14))
            cable('pallet_chain', [tuple(a_), tuple(top)], 0.008, chain, c)
    info['pallet'] = Vector((px, py, pz))


def steel_dark():
    return mat('steel_dark', (0.03, 0.032, 0.035), rough=0.45, metal=0.9)


def burst_shutter(info, frame, bulge_frames=12, power=6.0, seed=3, fps=30, floor=0.0):
    """The raid's entrance: the roll-up shutter bulges into the room (dents growing from the centre, 0.4 s), then
    its slats burst inward - each flies in, tumbles, bounces on the concrete and slides to rest. Keyed physics,
    no rigid-body cache. Returns the frame the slats come to rest."""
    rng = random.Random(seed)
    slats = info['shutters']
    o = info['origin']
    zc = o.z + 1.2                                 # the impact centre (where the lead bear hits it)
    yc = slats[0].location.y
    end = frame
    bpy.context.view_layer.update()
    boxes = []                                     # rack bodies: slats bounce off them instead of passing through
    for rk in info.get('racks', []):
        pts = [rk.matrix_world @ Vector(b) for b in rk.bound_box]
        boxes.append((Vector([min(q[i] for q in pts) - 0.06 for i in range(3)]),
                      Vector([max(q[i] for q in pts) + 0.06 for i in range(3)])))
    for k, sl in enumerate(slats):
        # box() bakes the transform into the mesh: move the origin to the slat's centre so it can tumble and fall
        cen = sum((v.co for v in sl.data.vertices), Vector()) / max(1, len(sl.data.vertices))
        if cen.length > 1e-4:
            for v in sl.data.vertices:
                v.co -= cen
            sl.location = sl.matrix_world @ cen
        p0 = sl.location.copy()
        r0 = sl.rotation_euler.copy()
        dz = (p0.z - zc)
        for f in range(frame - bulge_frames, frame + 1):
            u = (f - (frame - bulge_frames)) / bulge_frames
            dent = 0.28 * u * u * math.exp(-(dz / 0.9) ** 2)            # inward (+x) dent, deepest at the centre
            sl.location = p0 + Vector((dent, 0, 0))
            sl.rotation_euler = (r0.x + 0.25 * u * u * math.copysign(1, dz) * math.exp(-(dz / 0.9) ** 2), r0.y, r0.z)
            sl.keyframe_insert('location', frame=f)
            sl.keyframe_insert('rotation_euler', frame=f)
        # burst: the slats near the impact go fastest; the bottom ones skid along the floor
        near = math.exp(-(dz / 1.1) ** 2)
        v = Vector((power * (0.45 + 0.55 * near) * rng.uniform(0.8, 1.15), rng.uniform(-1.6, 1.6),
                    rng.uniform(0.5, 2.8) * near + 0.3))
        w = Vector((rng.uniform(-9, 9), rng.uniform(-4, 4), rng.uniform(-7, 7))) * (0.4 + near)
        p, rot = Vector(sl.location), Vector(sl.rotation_euler)
        half = 0.08
        f = frame
        rest = 0
        while f < frame + 90 and rest < 6:
            f += 1
            v.z -= 9.81 / fps
            p = p + v / fps
            rot = rot + w / fps
            if p.z < floor + half:
                p.z = floor + half
                if v.z < 0:
                    v.z = -v.z * 0.25
                v.x *= 0.72
                v.y *= 0.72
                w *= 0.55
                rot.x *= 0.7                         # settle flat on the floor
                rot.y *= 0.7
            for lo, hi in boxes:
                if lo.x < p.x < hi.x and lo.y < p.y < hi.y and p.z < hi.z:
                    pen = {0: min(p.x - lo.x, hi.x - p.x), 1: min(p.y - lo.y, hi.y - p.y)}
                    ax = min(pen, key=pen.get)          # push out along the shallowest side, bounce, lose energy
                    if ax == 0:
                        p.x = lo.x if v.x > 0 else hi.x
                        v.x = -v.x * 0.3
                    else:
                        p.y = lo.y if v.y > 0 else hi.y
                        v.y = -v.y * 0.3
                    w *= 0.6
            rest = rest + 1 if v.length < 0.15 else 0
            sl.location = p
            sl.rotation_euler = rot
            sl.keyframe_insert('location', frame=f)
            sl.keyframe_insert('rotation_euler', frame=f)
        end = max(end, f)
    info['shutter_burst'] = (frame, end)
    return end


def drop_pallet(info, frame, fps=30):
    """The crane lets go: the pallet of mining rigs (boards, runners, both rigs) falls as one, lands with a short
    bounce and a tilt toward the heavier side, and the chains vanish at the release. Returns the impact frame."""
    p = info['pallet']
    parts = [o for o in bpy.data.objects if o.name.startswith(('pallet_board', 'pallet_runner', 'pallet_rig'))]
    chains = [o for o in bpy.data.objects if o.name.startswith('pallet_chain')]
    root = bpy.data.objects.new('pallet_drop', None)
    bpy.context.scene.collection.objects.link(root)
    root.location = p
    bpy.context.view_layer.update()
    for o in parts:
        mw = o.matrix_world.copy()
        o.parent = root
        o.matrix_parent_inverse = root.matrix_world.inverted()
        o.matrix_world = mw
    z0 = p.z
    for f in (0, frame):
        root.location = p
        root.keyframe_insert('location', frame=f)
    # free fall from z0 to the floor (the pallet's underside is ~0 below its origin)
    t_fall = math.sqrt(2 * (z0 - info['origin'].z) / 9.81)
    impact = frame + int(round(t_fall * fps))
    for f in range(frame, impact + 1):
        t = (f - frame) / fps
        root.location = (p.x, p.y, max(info['origin'].z, z0 - 0.5 * 9.81 * t * t))
        root.keyframe_insert('location', frame=f)
    # bounce 6 cm, tilt 4 degrees, settle
    for k, (dz, rx) in enumerate(((0.06, 0.05), (0.02, 0.07), (0.0, 0.07), (0.0, 0.07))):
        root.location = (p.x, p.y, info['origin'].z + dz)
        root.rotation_euler = (rx, 0, 0)
        root.keyframe_insert('location', frame=impact + 3 * (k + 1))
        root.keyframe_insert('rotation_euler', frame=impact + 3 * (k + 1))
    root.rotation_euler = (0, 0, 0)
    root.keyframe_insert('rotation_euler', frame=impact)
    for ch in chains:
        ch.hide_render = False
        ch.keyframe_insert('hide_render', frame=frame - 1)
        ch.hide_render = True
        ch.keyframe_insert('hide_render', frame=frame)
    info['pallet_impact'] = impact
    return impact


def _fire_material():
    m = bpy.data.materials.get('blast_fire')
    if m:
        return m
    m = bpy.data.materials.new('blast_fire')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    vol = nt.nodes.new('ShaderNodeVolumePrincipled')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3.5
    nz.inputs['Detail'].default_value = 6.0
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')                # breaks the sphere into licks of flame
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[1].position = 0.7
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    grad = nt.nodes.new('ShaderNodeTexGradient')            # soft spherical falloff: no visible ball edge
    grad.gradient_type = 'SPHERICAL'
    nt.links.new(tc.outputs['Object'], grad.inputs['Vector'])
    fall = nt.nodes.new('ShaderNodeMath')
    fall.operation = 'MULTIPLY'
    nt.links.new(ramp.outputs['Color'], fall.inputs[0])
    nt.links.new(grad.outputs['Fac'], fall.inputs[1])
    dens = nt.nodes.new('ShaderNodeMath')
    dens.operation = 'MULTIPLY'
    dens.inputs[1].default_value = 8.0
    nt.links.new(fall.outputs['Value'], dens.inputs[0])
    nt.links.new(dens.outputs['Value'], vol.inputs['Density'])
    vol.inputs['Color'].default_value = (0.05, 0.03, 0.02, 1)
    vol.inputs['Blackbody Intensity'].default_value = 8.0
    nt.links.new(ramp.outputs['Color'], vol.inputs['Temperature'])
    vol.inputs['Temperature'].default_value = 1800.0
    mul = nt.nodes.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = 2700.0
    nt.links.new(ramp.outputs['Color'], mul.inputs[0])
    nt.links.new(mul.outputs['Value'], vol.inputs['Temperature'])
    nt.links.new(vol.outputs['Volume'], nt.nodes['Material Output'].inputs['Volume'])
    return m


def _smoke_material():
    m = bpy.data.materials.get('blast_smoke')
    if m:
        return m
    m = bpy.data.materials.new('blast_smoke')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    vol = nt.nodes.new('ShaderNodeVolumePrincipled')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 2.2
    nz.inputs['Detail'].default_value = 5.0
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.48
    ramp.color_ramp.elements[1].position = 0.66
    nz.inputs['Scale'].default_value = 3.2
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    grad = nt.nodes.new('ShaderNodeTexGradient')            # billows, not a ball: density fades to the edge
    grad.gradient_type = 'SPHERICAL'
    nt.links.new(tc.outputs['Object'], grad.inputs['Vector'])
    fall = nt.nodes.new('ShaderNodeMath')
    fall.operation = 'MULTIPLY'
    nt.links.new(ramp.outputs['Color'], fall.inputs[0])
    nt.links.new(grad.outputs['Fac'], fall.inputs[1])
    dens = nt.nodes.new('ShaderNodeMath')
    dens.operation = 'MULTIPLY'
    dens.inputs[1].default_value = 3.0
    nt.links.new(fall.outputs['Value'], dens.inputs[0])
    nt.links.new(dens.outputs['Value'], vol.inputs['Density'])
    vol.inputs['Color'].default_value = (0.08, 0.075, 0.07, 1)
    nt.links.new(vol.outputs['Volume'], nt.nodes['Material Output'].inputs['Volume'])
    return m


def explode_racks(info, racks, frame0, interval=5, seed=5, fps=30):
    """A chain of rack explosions starting at frame0, one every `interval` frames: per rack a flash (keyed light),
    a fireball (noise-broken blackbody volume swelling and burning out in ~0.6 s), a smoke column that keeps
    rising and spreading, and a spray of circuit boards (ballistic, tumbling, bouncing). Returns the last frame."""
    rng = random.Random(seed)
    c = coll('SET_server_farm')
    fire, smoke = _fire_material(), _smoke_material()
    pcb = mat('pcb_green', (0.03, 0.25, 0.08), rough=0.4, metal=0.3, noise=0.4, noise_scale=40.0)
    last = frame0
    for k, rk in enumerate(racks):
        f0 = frame0 + k * interval + rng.randint(-1, 1)
        bpy.context.view_layer.update()
        pts = [rk.matrix_world @ Vector(b) for b in rk.bound_box]
        cen = sum(pts, Vector()) / 8
        top = max(p.z for p in pts)
        row = int(rk.name.split('_')[1]) if rk.name.count('_') >= 2 else 0
        fwd = Vector((0, -1, 0)) if row % 2 == 0 else Vector((0, 1, 0))     # rack fronts alternate per row
        front = cen + fwd * 0.75
        # flash
        bpy.ops.object.light_add(type='POINT', location=(front.x, front.y, top * 0.6))
        lt = link(bpy.context.object, c)
        lt.name = 'blast_light%d' % k
        lt.data.color = (1.0, 0.45, 0.12)
        lt.data.shadow_soft_size = 0.6
        for f, e in ((f0 - 1, 0.0), (f0, 20000.0), (f0 + 3, 12000.0), (f0 + 10, 5000.0), (f0 + 24, 1000.0), (f0 + 40, 0.0)):
            lt.data.energy = e
            lt.data.keyframe_insert('energy', frame=f)
        # fireball
        for jj, (base, push, sz) in enumerate(((front, fwd * 0.5, 1.0), (Vector((cen.x, cen.y, top)), Vector((0, 0, 0.6)), 0.8))):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(base.x, base.y, top * 0.55))
            fb = link(bpy.context.object, c)
            fb.name = 'blast_fire%d_%d' % (k, jj)
            fb.data.materials.append(fire)
            z0 = top * 0.55 if jj == 0 else top
            for f, s_, u in ((f0 - 1, 0.01, 0.0), (f0, 0.3, 0.0), (f0 + 4, 0.95, 0.4), (f0 + 10, 1.3, 0.8),
                             (f0 + 18, 1.4, 1.0), (f0 + 21, 0.01, 1.1)):
                fb.scale = (s_ * sz, s_ * sz, s_ * sz * 1.2)
                fb.location = Vector((base.x, base.y, z0)) + push * u + Vector((0, 0, 0.5 * u))
                fb.keyframe_insert('scale', frame=f)
                fb.keyframe_insert('location', frame=f)
            fb.rotation_euler = (0, 0, 0)
            fb.keyframe_insert('rotation_euler', frame=f0)
            fb.rotation_euler = (0.3, 0.2, 1.4)               # churn the noise inside it
            fb.keyframe_insert('rotation_euler', frame=f0 + 20)
        # smoke column: rises and spreads for the rest of the shot
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(cen.x, cen.y, top))
        sm = link(bpy.context.object, c)
        sm.name = 'blast_smoke%d' % k
        sm.data.materials.append(smoke)
        for f, s_, z in ((f0 + 2, 0.01, 0.0), (f0 + 8, 0.8, 0.3), (f0 + 30, 1.6, 1.4), (f0 + 90, 2.4, 3.2)):
            sm.scale = (s_, s_, s_ * 0.8)
            sm.location.z = top + z
            sm.keyframe_insert('scale', frame=f)
            sm.keyframe_insert('location', frame=f)
        # circuit boards
        for j in range(10):
            bd = box('blast_pcb', (rng.uniform(0.12, 0.3), rng.uniform(0.08, 0.2), 0.008),
                     (0, 0, 0), pcb, c)
            v = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)).normalized() * rng.uniform(2.0, 5.5)
            v.z = rng.uniform(2.0, 6.0)
            w = Vector((rng.uniform(-15, 15), rng.uniform(-15, 15), rng.uniform(-10, 10)))
            p = Vector((cen.x, cen.y, top * rng.uniform(0.3, 0.9)))
            rot = Vector((0, 0, 0))
            bd.hide_render = True
            bd.keyframe_insert('hide_render', frame=f0 - 1)
            bd.hide_render = False
            bd.keyframe_insert('hide_render', frame=f0)
            for f in range(f0, f0 + 60):
                bd.location = p
                bd.rotation_euler = rot
                bd.keyframe_insert('location', frame=f)
                bd.keyframe_insert('rotation_euler', frame=f)
                v.z -= 9.81 / fps
                p = p + v / fps
                rot = rot + w / fps
                if p.z < 0.01:
                    p.z = 0.01
                    v = Vector((v.x * 0.5, v.y * 0.5, -v.z * 0.3))
                    w *= 0.5
        # the rack itself: scorched
        if rk.data.materials:
            pass
        last = max(last, f0 + 90)
    info['explosions'] = (frame0, last)
    return last


def open_hatch(info, frame, dur=10):
    """The floor hatch swings open on its -y hinge (110 degrees, eased, a small bounce), showing the dark shaft below
    with the top rungs of a ladder."""
    lid = info['hatch']
    o = info['origin']
    cx, cy = o.x + 6.0, o.y - 5.5
    c = coll('SET_server_farm')
    # the frame was a solid slab: replace it with a hazard-yellow border around an open, black shaft
    fr = bpy.data.objects.get('hatch_frame')
    if fr is not None:
        bpy.data.objects.remove(fr)
    yellow = mat('farm_yellow', (0.75, 0.55, 0.05), rough=0.55, metal=0.3, noise=0.3)
    for dx, dy, sx, sy in ((0, 0.6, 1.3, 0.1), (0, -0.6, 1.3, 0.1), (0.6, 0, 0.1, 1.1), (-0.6, 0, 0.1, 1.1)):
        box('hatch_border', (sx, sy, 0.04), (cx + dx, cy + dy, o.z + 0.02), yellow, c)
    plane('hatch_pit', (1.1, 1.1), (cx, cy, o.z + 0.006), (0, 0, 0), mat('pit_black', (0.0, 0.0, 0.0), rough=1.0), c)
    rung = mat('ladder_steel', (0.4, 0.4, 0.4), rough=0.4, metal=1.0)
    for k in range(3):
        box('hatch_rung', (0.5, 0.025, 0.025), (cx, cy - 0.42 + 0.12 * k, o.z + 0.008), rung, c)
    # hinge: re-origin the lid (box() bakes transforms) on its -y edge, then rotate about x
    hinge = Vector((cx, cy - 0.6, o.z + 0.04))          # near (-y) edge: flung all the way open, it lies flat on the
    for v in lid.data.vertices:                           # floor and blocks nothing (standing up, it hid the runners)
        v.co -= hinge
    lid.location = hinge
    for f, a in ((frame - 1, 0.0), (frame + int(dur * 0.6), 160.0), (frame + dur, 176.0), (frame + dur + 3, 172.0),
                 (frame + dur + 6, 175.0)):
        lid.rotation_euler = (math.radians(a), 0, 0)
        lid.keyframe_insert('rotation_euler', frame=f)
    info['hatch_open'] = frame
    return frame + dur


# ---------------------------------------------------------------- B. the maglev
def lofted_nose(name, W, H, length, base, m, c, rows=14, cols=24):
    """A bullet nose lofted from superellipse sections: full car section at the base, narrowing, dropping and
    rounding to a blunt tip `length` ahead (+y). Base = (x, y, z) of the bottom centre of the rear section."""
    verts, faces = [], []
    bx, by, bz = base
    for i in range(rows + 1):
        u = i / rows
        w = W / 2 * (1 - 0.62 * u ** 1.7)
        top = H * (1 - 0.72 * u ** 1.25)                     # the roof line sweeps down to the tip
        bot = 0.05 + 0.22 * u ** 2                            # the chin lifts a little
        hh = (top - bot) / 2
        zc = bz + bot + hh
        n = 4.0 - 1.6 * u                                     # boxier at the car, rounder at the tip
        for j in range(cols):
            a = 2 * math.pi * j / cols
            ca, sa = math.cos(a), math.sin(a)
            x = w * math.copysign(abs(ca) ** (2 / n), ca)
            z = hh * math.copysign(abs(sa) ** (2 / n), sa)
            verts.append((bx + x, by + u * length, zc + z))
    for i in range(rows):
        for j in range(cols):
            a, b = i * cols + j, i * cols + (j + 1) % cols
            faces.append((a, b, b + cols, a + cols))
    tip = len(verts)
    verts.append((bx, by + length + 0.12, bz + 0.05 + 0.22 + (H * 0.28 - 0.27) / 2))
    for j in range(cols):
        faces.append((rows * cols + j, rows * cols + (j + 1) % cols, tip))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    for p_ in me.polygons:
        p_.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(m)
    sb = ob.modifiers.new('sub', 'SUBSURF')
    sb.levels = sb.render_levels = 2
    return link(ob, c)


def build_train(origin=(0, 0, 0), cars=3, name='maglev', c=None):
    """A sleek three-car maglev sized for the cast (cats ~1.2 m): cars 15 m long, 3.1 m wide, 3.1 m tall, a flat
    walkable roof (the roof fight), rounded edges, glossy white paint with a red livery stripe, a dark window band
    with lit interiors, door outlines, emissive running strips, skirts over a 12 cm hover gap, roof vents and fins,
    a tapered nose with headlights on the lead car, bellows between cars. The train runs along +y. Returns
    {'root': empty (animate it), 'cars': [...], 'roof_z': world z of the roof walking surface}."""
    c = c or coll('SET_maglev')
    ox, oy, oz = origin
    root = bpy.data.objects.new(name + '_root', None)
    link(root, c)
    root.location = origin
    paint = mat('train_paint', (0.82, 0.84, 0.86), rough=0.18, metal=0.2, noise=0.08)
    red = mat('train_red', (0.55, 0.03, 0.03), rough=0.25, metal=0.2)
    glass = mat('train_glass', (0.004, 0.005, 0.008), rough=0.04, metal=0.8, emit=(0.95, 0.75, 0.45), strength=0.04)
    strip = mat('train_strip', (0.0, 0.0, 0.0), emit=(0.3, 0.85, 1.0), strength=6.0)
    dark = mat('train_dark', (0.03, 0.03, 0.035), rough=0.5, metal=0.6)
    head = mat('train_head', (0.0, 0.0, 0.0), emit=(1.0, 0.95, 0.85), strength=20.0)
    L, Wd, H, gap = 15.0, 3.1, 3.1, 0.12
    parts = []

    def P(o):
        o.parent = root
        parts.append(o)
        return o

    for k in range(cars):
        cy = -k * (L + 0.9)                                   # cars trail toward -y
        body = box('%s_car%d' % (name, k), (Wd, L, H - 0.35), (0, cy, gap + 0.35 + (H - 0.35) / 2), paint, c, bevel=0.0)
        bv = body.modifiers.new('round', 'BEVEL')
        bv.width, bv.segments = 0.45, 6
        P(body)
        P(box('%s_skirt%d' % (name, k), (Wd - 0.25, L - 0.6, 0.4), (0, cy, gap + 0.2), dark, c))
        for sx in (-1, 1):
            x = sx * (Wd / 2 + 0.003)
            P(box('%s_win%d' % (name, k), (0.02, L - 1.6, 0.75), (x, cy, gap + 2.05), glass, c, bevel=0.01))
            P(box('%s_stripe%d' % (name, k), (0.02, L - 0.6, 0.16), (x, cy, gap + 1.45), red, c))
            P(box('%s_run%d' % (name, k), (0.02, L - 0.8, 0.04), (x, cy, gap + 0.55), strip, c))
            for dy in (-L / 2 + 2.2, L / 2 - 2.2):              # door outlines (dark grooves)
                P(box('%s_door%d' % (name, k), (0.025, 1.3, 0.02), (x, cy + dy, gap + 2.7), dark, c))
                for e in (-0.65, 0.65):
                    P(box('%s_doorside%d' % (name, k), (0.025, 0.02, 2.3), (x, cy + dy + e, gap + 1.55), dark, c))
        # roof: flat walking surface with vents, fins and a grab rail (the fight happens up here)
        rz = gap + H
        for j in range(4):
            P(box('%s_vent%d' % (name, k), (1.1, 0.9, 0.08), (0.0, cy - L / 2 + 2.5 + j * 3.4, rz + 0.04), dark, c,
                  bevel=0.02))
        for sx in (-1, 1):
            P(box('%s_fin%d' % (name, k), (0.06, 1.4, 0.22), (sx * 1.05, cy + L / 2 - 1.4, rz + 0.11), red, c))
        if k < cars - 1:                                      # bellows to the next car
            for j in range(5):
                P(box('%s_bellow%d' % (name, k), (Wd - 0.5 - 0.06 * (j % 2), 0.14, H - 0.9),
                      (0, cy - L / 2 - 0.1 - j * 0.15, gap + 0.45 + (H - 0.9) / 2), dark, c))
    # nose on the lead car: a tapered, rounded wedge with headlights and a red chin
    nose = lofted_nose('%s_nose' % name, Wd, H - 0.35, 4.6, (0, L / 2 - 0.05, gap + 0.35), paint, c)
    P(nose)
    P(box('%s_windscreen' % name, (Wd - 1.2, 1.3, 0.03), (0, L / 2 + 1.05, gap + 2.62), glass, c, rot=(-0.5, 0, 0)))
    for sx in (-1, 1):
        P(cyl('%s_headlight' % name, 0.12, 0.04, (sx * 1.05, L / 2 + 2.6, gap + 0.95), head, c,
              rot=(math.pi / 2, 0, sx * 0.5)))
    P(box('%s_chin' % name, (Wd - 0.6, 2.4, 0.16), (0, L / 2 + 1.6, gap + 0.42), red, c, bevel=0.04))
    return {'root': root, 'parts': parts, 'roof_z': oz + gap + H, 'car_len': L, 'width': Wd, 'cars': cars}


def facade_material(k):
    """Dusk window facade, box-projected in object space: 2.5 m bays, 3.2 m storeys, lit windows glowing."""
    name = 'facade_%d' % k
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / 20.0, 1 / 20.0, 1 / 76.8)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    tx = nt.nodes.new('ShaderNodeTexImage')
    tx.image = bpy.data.images.load(os.path.join(TEX, 'facade%d.png' % (k % 4)), check_existing=True)
    tx.projection = 'BOX'
    tx.projection_blend = 0.1
    nt.links.new(mp.outputs['Vector'], tx.inputs['Vector'])
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
    nt.links.new(tx.outputs['Color'], bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value = 1.6
    bs.inputs['Roughness'].default_value = 0.35
    bs.inputs['Metallic'].default_value = 0.3
    return m


def _scroll(ob, y0, speed, f0, f1, half, fps=30):
    """Key `ob` sliding along -y at `speed` (m/s) through a loop of length 2*half, wrapping instantly."""
    period = 2 * half / speed * fps                       # frames per loop
    y = lambda f: ((y0 - speed * (f - f0) / fps + half) % (2 * half)) - half
    f = f0
    keys = [(f0, y(f0))]
    while f < f1:
        to_wrap = (y(f) + half) / speed * fps             # frames until this object passes -half
        fw = f + to_wrap
        if fw >= f1:
            keys.append((f1, y(f1)))
            break
        keys.append((fw - 0.01, -half))
        keys.append((fw, half))
        f = fw + 1e-3
    ob.animation_data_create()
    act = bpy.data.actions.new(ob.name + '_scroll')
    ob.animation_data.action = act
    fc = act.fcurves.new('location', index=1)
    for fr, v in keys:
        kp = fc.keyframe_points.insert(fr, v, options={'FAST'})
        kp.interpolation = 'LINEAR'
    fc.update()


def build_maglev_run(origin=(0, 0, 0), speed=45.0, f0=1, f1=900, half=180.0, seed=4):
    """The roof-fight world: the train stays put at the origin (track level z=0 here, 9 m above the street) and the
    city streams past along -y at `speed` m/s, wrapping in a 2*half loop. Track modules on stilts, towers on both
    sides with dusk window facades, sponsor rings over the track, a street grid far below, dusk sky.
    Returns info with 'train' (from build_train) and the scrolling objects."""
    rng = random.Random(seed)
    c = coll('SET_maglev')
    ox, oy, oz = origin
    info = {'origin': Vector(origin), 'scroll': []}
    # sky
    sc = bpy.context.scene
    w = bpy.data.worlds.new('maglev_world')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    env = nt.nodes.new('ShaderNodeTexEnvironment')
    env.image = bpy.data.images.load(os.path.join(EXT, 'hdri', 'qwantani_dusk_2_puresky_2k.hdr'), check_existing=True)
    nt.links.new(env.outputs['Color'], nt.nodes['Background'].inputs['Color'])
    nt.nodes['Background'].inputs['Strength'].default_value = 1.0
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 50))
    sun = link(bpy.context.object, c)
    sun.data.energy, sun.data.color, sun.data.angle = 3.5, (1.0, 0.62, 0.38), math.radians(1.5)
    sun.rotation_euler = Euler((math.radians(78), 0, math.radians(-120)))      # low, from ahead-left
    # cool rim from behind-right and a soft top light along the cars: dark fur and gunmetal read against the night
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 50))
    rim = link(bpy.context.object, c)
    rim.name = 'rim_sun'
    rim.data.energy, rim.data.color, rim.data.angle = 2.2, (0.55, 0.72, 1.0), math.radians(3.0)
    rim.rotation_euler = Euler((math.radians(70), 0, math.radians(60)))
    rim.data.cycles.cast_shadow = True
    roof_z = oz + 0.12 + 3.1
    bpy.ops.object.light_add(type='AREA', location=(ox, oy - 16.0, roof_z + 4.0))
    top = link(bpy.context.object, c)
    top.name = 'roof_toplight'
    top.data.shape, top.data.size, top.data.size_y = 'RECTANGLE', 4.0, 50.0
    top.data.energy, top.data.color = 2500.0, (0.7, 0.82, 1.0)
    # the train, standing still at the origin; track level = oz
    info['train'] = build_train((ox, oy, oz), c=c)
    steel = mat('pylon_concrete', (0.35, 0.34, 0.33), rough=0.8, noise=0.4)
    rail = mat('rail_steel', (0.55, 0.56, 0.58), rough=0.3, metal=1.0, noise=0.2)
    street = mat('street_asphalt', (0.05, 0.05, 0.055), rough=0.85, noise=0.3)
    # a guideway beam (procedural: the PM track is a ground rail) and pylons every 24 m, scrolling
    for k in range(int(2 * half / 24)):
        y0 = -half + k * 24
        beam = box('guideway%d' % k, (3.0, 24.2, 0.9), (ox, oy + 0, oz - 0.45), steel, c)
        r1 = box('guiderail%d' % k, (0.25, 24.2, 0.12), (ox - 0.9, oy, oz + 0.06), rail, c)
        r2 = box('guiderail%db' % k, (0.25, 24.2, 0.12), (ox + 0.9, oy, oz + 0.06), rail, c)
        py = box('pylon%d' % k, (1.4, 1.4, 9.0), (ox, oy, oz - 0.9 - 4.5), steel, c)
        for ob in (beam, r1, r2, py):
            _scroll(ob, y0, speed, f0, f1, half)
            info['scroll'].append(ob)
    # the street grid far below (one big plane is enough: it reads as speed through the motion blur of its lines)
    plane('street', (400, 2 * half + 60), (ox, oy, oz - 9.9), (0, 0, 0), street, c)
    # towers: both sides, 12-70 m off the track, 20-120 m tall
    for k in range(70):
        sd = rng.choice((-1, 1))
        y0 = rng.uniform(-half, half)
        wdt, dep, hgt = rng.uniform(10, 26), rng.uniform(10, 26), rng.uniform(20, 120)
        x = sd * (12.0 + wdt / 2 + rng.uniform(0, 55))     # a 12 m clear corridor each side: room for the cameras
        tw = box('tower%d' % k, (wdt, dep, hgt), (ox + x, oy, oz - 10 + hgt / 2), facade_material(k), c)
        _scroll(tw, y0, speed, f0, f1, half)
        info['scroll'].append(tw)
    # sponsor rings arching over the track every ~60 m (a torus standing across the guideway)
    ringm = [mat('ring_pink', (0.0, 0.0, 0.0), emit=(1.0, 0.25, 0.6), strength=6.0),
             mat('ring_yellow', (0.0, 0.0, 0.0), emit=(1.0, 0.8, 0.2), strength=6.0)]
    for k in range(int(2 * half / 60)):
        bpy.ops.mesh.primitive_torus_add(major_radius=6.5, minor_radius=0.35, location=(ox, oy, oz + 1.5),
                                         rotation=(math.pi / 2, 0, 0))
        rg = link(bpy.context.object, c)
        rg.name = 'sponsor_ring%d' % k
        rg.data.materials.append(ringm[k % 2])
        _scroll(rg, -half + 30 + k * 60, speed, f0, f1, half)
        info['scroll'].append(rg)
    # atmosphere: starry night sky with the city's glow on the horizon, street fog thinning with height (aerial
    # perspective: far towers fade, which also hides the loop's wrap), a low cloud deck lit from below, blinking
    # aviation beacons and sweeping rooftop searchlights. The fog and clouds drift with the city (-y at speed).
    import atmos
    atmos.night_sky(sc.world, strength=0.55, glow_strength=1.1, rotation=1.2)
    street_z = oz - 9.9
    atmos.height_fog((ox, oy, street_z + 90), (440, 2 * half + 80, 180), street_z, density=0.0055, falloff=28.0,
                     ground=5.0, drift=(0.0, -speed, 0.0), coll=c)
    atmos.mist_wisps((ox, oy - 15.0, oz + 2.0), (60.0, 200.0, 16.0), speed=speed, coll=c)   # the train tears through
    atmos.cloud_deck(street_z + 135, street_z + 185, (600, 2 * half + 300), (ox, oy), density=0.035, cover=0.45,
                     drift=(0.0, -speed * 0.6, 0.0), coll=c)
    towers = [o for o in info['scroll'] if o.name.startswith('tower')]
    info['beacons'] = atmos.aviation_lights(towers, coll=c)
    info['searchlights'] = atmos.searchlights(towers, n=5, f0=f0, f1=f1, coll=c)
    atmos.tune(sc)
    info['speed'] = speed
    return info


def rail_sparks(info, f0, f1, every=2, per=8, seed=9, fps=30):
    """Sparks spraying off the guideway under the moving train: every `every` frames, `per` sparks leave a random
    point under the cars' skirts, thrown back along -y (the world streams past at speed) with a little outward and
    upward kick, falling, dying in 0.2-0.4 s. Stretched emissive streaks sharing one mesh (cheap); motion blur does
    the rest. Returns the number of sparks."""
    rng = random.Random(seed)
    c = coll('SET_maglev')
    tr = info['train']
    base_z = tr['roof_z'] - 3.1 - 0.12 + 0.05             # the skirt bottom
    m = mat('spark', (0.0, 0.0, 0.0), emit=(1.0, 0.55, 0.15), strength=90.0)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.02, depth=0.4, vertices=6)
    proto = bpy.context.object
    proto.data.materials.append(m)
    me = proto.data
    bpy.data.objects.remove(proto)
    n_cars, L = tr['cars'], tr['car_len']
    n = 0
    for f in range(f0, f1, every):
        for _ in range(per):
            k = rng.randrange(n_cars)
            y = -k * (L + 0.9) + rng.uniform(-L / 2 + 0.5, L / 2 - 0.5)
            x = rng.choice((-1, 1)) * rng.uniform(1.3, 1.6)      # the skirt edges: they spray out past the beam
            ob = bpy.data.objects.new('spark', me)
            c.objects.link(ob)
            v = Vector((math.copysign(rng.uniform(2.0, 5.0), x), -info['speed'] * rng.uniform(0.25, 0.6),
                        rng.uniform(1.0, 4.0)))
            life = int(rng.uniform(0.2, 0.4) * fps)
            p = Vector((x, y, base_z))
            ob.rotation_mode = 'QUATERNION'
            ob.hide_render = True
            ob.keyframe_insert('hide_render', frame=f - 1)
            ob.hide_render = False
            ob.keyframe_insert('hide_render', frame=f)
            for i in range(life + 1):
                ob.location = p
                ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(v.normalized())
                ob.keyframe_insert('location', frame=f + i)
                ob.keyframe_insert('rotation_quaternion', frame=f + i)
                v.z -= 9.81 / fps
                p = p + v / fps
            ob.hide_render = True
            ob.keyframe_insert('hide_render', frame=f + life + 1)
            n += 1
    return n
