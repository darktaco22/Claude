"""Film 2's own look: every location film 1 also used gets a new palette, time of day and light, so the two films never
look alike (the user asked for different locations and atmospheres). build.py calls apply(set_name) after the set is
built: cameras and animation are untouched; materials, lights, windows and the world change.

    living   golden hour: low orange sun through the window, deep teal walls, walnut floor
    bedroom  night: purple LED glow behind the bed, a warm bedside lamp, the city through the window
    hotel    night: burgundy walls, a warm lamp, a city skyline in the window
    or       a dark theatre: black walls, one hard surgical light from above, red accents
    lab      dark mission control: blue screen glow, light strips
    hall     a dark event hall: coloured stage spots, blue ceiling tubes, glossy floor
    kitchen  evening: navy cabinets, terracotta walls, a pendant lamp, dusk in the window
    clinic   storm at night (green-grey walls, cold light)
    coin     a green-and-gold "money city" (film 1's was magenta and cyan)
    night    blue hour with sodium-orange street light
    street   sunset (new sky), race: a blazing hot day (new sky)
"""
import math

import bpy
from mathutils import Vector

import common as C

MOODS = {   # key, key_soft, fill, rim (for the per-shot light rigs, lights named L_<shot>.<part>)
    'golden': ((1.0, 0.66, 0.36), (1.0, 0.74, 0.5), (0.35, 0.55, 0.78), (1.0, 0.58, 0.28)),
    'led': ((1.0, 0.9, 0.86), (0.85, 0.72, 1.0), (0.45, 0.25, 0.85), (0.6, 0.3, 1.0)),
    'lamp': ((1.0, 0.7, 0.45), (1.0, 0.76, 0.52), (0.3, 0.4, 0.8), (0.55, 0.65, 1.0)),
    'lamp_warm': ((1.0, 0.74, 0.5), (1.0, 0.8, 0.6), (0.52, 0.46, 0.6), (0.6, 0.7, 1.0)),
    'surgical': ((0.92, 0.96, 1.0), (0.85, 0.92, 1.0), (0.15, 0.25, 0.5), (1.0, 0.18, 0.12)),
    'screen': ((0.55, 0.75, 1.0), (0.6, 0.8, 1.0), (0.1, 0.15, 0.32), (0.3, 0.85, 1.0)),
    'stage': ((1.0, 0.9, 0.86), (0.9, 0.75, 1.0), (0.35, 0.2, 0.75), (0.2, 0.6, 1.0)),
    'storm': ((0.75, 0.85, 1.0), (0.75, 0.85, 1.0), (0.2, 0.26, 0.4), (0.6, 0.75, 1.0)),
    'money': ((1.0, 0.85, 0.55), (1.0, 0.86, 0.62), (0.15, 0.5, 0.3), (0.35, 1.0, 0.5)),
    'sodium': ((1.0, 0.62, 0.3), (1.0, 0.7, 0.42), (0.25, 0.35, 0.7), (0.4, 0.55, 1.0)),
    'hot': ((1.0, 0.9, 0.72), (1.0, 0.9, 0.75), (0.7, 0.78, 0.95), (1.0, 0.85, 0.6)),
    'sunset': ((1.0, 0.6, 0.32), (1.0, 0.7, 0.45), (0.35, 0.45, 0.8), (1.0, 0.5, 0.22)),
}
PART = {'key': 0, 'key_soft': 1, 'fill': 2, 'rim': 3, 'rim2': 3}


# ---------------------------------------------------------------- helpers
def bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def recolor(name, color=None, rough=None, emit=None, strength=None, metal=None):
    m = bpy.data.materials.get(name)
    if not m:
        print('LOOK: no material', name)
        return
    b = bsdf(m)
    if color is not None and not b.inputs['Base Color'].is_linked:
        b.inputs['Base Color'].default_value = (*color, 1)
    if rough is not None:
        b.inputs['Roughness'].default_value = rough
    if metal is not None:
        b.inputs['Metallic'].default_value = metal
    if emit is not None and not b.inputs['Emission Color'].is_linked:
        b.inputs['Emission Color'].default_value = (*emit, 1)
    if strength is not None:
        _scale_or_set(b.inputs['Emission Strength'], strength, m.node_tree)


def _scale_or_set(sock, value, owner):
    """Set a socket value; if it is keyed, scale its keys by value / current instead (keeps the animation)."""
    ad = owner.animation_data
    fcs = [fc for fc in (ad.action.fcurves if ad and ad.action else []) if sock.path_from_id() in fc.data_path]
    if fcs:
        k = value / max(1e-6, sock.default_value) if sock.default_value else 1.0
        for fc in fcs:
            for p in fc.keyframe_points:
                p.co.y *= k
                p.handle_left.y *= k
                p.handle_right.y *= k
    sock.default_value = value


def relight(name, scale=None, color=None, loc=None, target=None, size=None):
    o = bpy.data.objects.get(name)
    if not o or o.type != 'LIGHT':
        print('LOOK: no light', name)
        return
    d = o.data
    if scale is not None:
        ad = d.animation_data
        keyed = False
        if ad and ad.action:
            for fc in ad.action.fcurves:
                if fc.data_path == 'energy':
                    keyed = True
                    for p in fc.keyframe_points:
                        p.co.y *= scale
                        p.handle_left.y *= scale
                        p.handle_right.y *= scale
        d.energy *= scale
    if color is not None:
        d.color = color
    if loc is not None:
        o.location = loc
    if target is not None:
        o.rotation_euler = (Vector(target) - o.location).to_track_quat('-Z', 'Y').to_euler()
    if size is not None and d.type == 'AREA':
        d.size = size


def shot_moods(mood, scale=1.0):
    kc = MOODS[mood]
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.name.startswith('L_') and '.' in o.name:
            part = o.name.split('.', 1)[1]
            if part in PART:
                o.data.color = kc[PART[part]]
                if scale != 1.0:
                    relight(o.name, scale)


def world(color, strength):
    w = bpy.context.scene.world
    bg = w.node_tree.nodes['Background']
    if not bg.inputs['Color'].is_linked:
        bg.inputs['Color'].default_value = (*color, 1)
    bg.inputs['Strength'].default_value = strength


def window_view(obj_name, image, strength):
    o = bpy.data.objects.get(obj_name)
    if not o:
        print('LOOK: no window', obj_name)
        return
    m = C.image_mat(f'{obj_name}_view', f'{C.TEX}/{image}', emit=strength)
    o.data.materials.clear()
    o.data.materials.append(m)


def swap_hdri(name, strength, rot_deg=0.0, tint=(1, 1, 1), light=None):
    """light: a separate strength for the light the sky casts (camera rays keep `strength`). A sunset HDRI has its sun
    baked in and floods close-up faces even with the scene sun off."""
    w = bpy.context.scene.world
    env = next(n for n in w.node_tree.nodes if n.type == 'TEX_ENVIRONMENT')
    env.image = bpy.data.images.load(f'{C.PH}/{name}/{name}_2k.exr', check_existing=True)
    mp = next(n for n in w.node_tree.nodes if n.type == 'MAPPING')
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot_deg))
    mix = next(n for n in w.node_tree.nodes if n.type == 'MIX')
    mix.inputs[7].default_value = (*tint, 1)
    bg = w.node_tree.nodes['Background']
    bg.inputs['Strength'].default_value = strength
    if light is not None:
        nt = w.node_tree
        lp = nt.nodes.new('ShaderNodeLightPath')
        mx = nt.nodes.new('ShaderNodeMath')
        mx.operation = 'MULTIPLY_ADD'                     # strength = light + is_camera * (strength - light)
        nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0])
        mx.inputs[1].default_value = strength - light
        mx.inputs[2].default_value = light
        nt.links.new(mx.outputs[0], bg.inputs['Strength'])


def tint_facade(name, tint):
    """Multiply a facade material's window texture by a colour (the lit windows take the city's palette)."""
    m = bpy.data.materials.get(name)
    if not m:
        return
    nt = m.node_tree
    b = bsdf(m)
    link = next((l for l in nt.links if l.to_socket == b.inputs['Emission Color']), None)
    if not link:
        return
    hs = nt.nodes.new('ShaderNodeHueSaturation')          # mostly one colour, a little variety left
    hs.inputs['Saturation'].default_value = 0.25
    nt.links.new(link.from_socket, hs.inputs['Color'])
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    mix.inputs[7].default_value = (*tint, 1)
    nt.links.new(hs.outputs['Color'], mix.inputs[6])
    nt.links.new(mix.outputs[2], b.inputs['Emission Color'])


def strip(name, size, loc, color, strength=8.0, rot=(0, 0, 0)):
    o = C.box(name, size, loc, C.mat(name + '_m', emit=color, emit_strength=strength), rot=rot)
    o['cine_ignore'] = True
    return o


def spot(name, loc, target, energy, color, angle=30, blend=0.3, radius=0.05):
    d = bpy.data.lights.new(name, 'SPOT')
    d.energy = energy
    d.color = color
    d.spot_size = math.radians(angle)
    d.spot_blend = blend
    d.shadow_soft_size = radius
    o = C.link(bpy.data.objects.new(name, d))
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def face_light(name, head, loc, energy, color, size=0.6):
    """A soft area light close to a face: under the darker restyles the far rig keys left faces grey on close-ups."""
    d = bpy.data.lights.new(name, 'AREA')
    d.energy, d.color, d.size = energy, color, size
    o = C.link(bpy.data.objects.new(name, d))
    o.location = loc
    o.rotation_euler = (Vector(head) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


# ---------------------------------------------------------------- per set
def living():
    recolor('living_wall', (0.09, 0.26, 0.28), 0.8)
    recolor('living_ceil', (0.85, 0.8, 0.72))
    recolor('wood_floor', (0.2, 0.11, 0.06), 0.35)
    recolor('rug', (0.72, 0.48, 0.14))
    recolor('side_wood', (0.3, 0.17, 0.09))
    window_view('living_window', 'win_golden.png', 2.4)
    relight('living_sun', 2.2, (1.0, 0.6, 0.3), loc=(3.1, 0.2, 1.15), target=(0, 0.2, 0.3))
    relight('living_fill', 0.6, (0.45, 0.65, 0.85))
    relight('night_lamp', 1.3, (1.0, 0.62, 0.32))
    world((1.0, 0.75, 0.5), 0.1)
    shot_moods('golden')


def bedroom():
    recolor('bed_wall', (0.07, 0.08, 0.13), 0.85)
    recolor('bed_ceil', (0.25, 0.25, 0.3))
    recolor('headboard_g', (0.12, 0.1, 0.16))
    window_view('bed_window', 'win_city_night.png', 0.9)
    relight('bed_sun', 0.35, (0.45, 0.55, 1.0))
    relight('bed_fill', 0.4, (0.35, 0.3, 0.7))
    # purple LED strip behind the headboard washing the wall, a warm lamp on the nightstand
    strip('led_strip', (1.8, 0.02, 0.03), (0, 1.11, 1.36), (0.65, 0.2, 1.0), 25.0)
    strip('led_cove', (5.4, 0.02, 0.03), (0, 2.72, 2.62), (0.45, 0.25, 1.0), 20.0)
    C.area('led_wash', (0, 1.2, 1.4), (0, 2.75, 2.0), 1.8, 220.0, (0.6, 0.2, 1.0), size_y=0.15)
    C.area('led_wash2', (0, 2.5, 2.55), (0, 2.75, 1.0), 4.0, 160.0, (0.35, 0.3, 1.0), size_y=0.1)
    C.point('bed_lamp', (1.25, 0.8, 1.12), 60.0, (1.0, 0.6, 0.3), 0.08)
    lamp = C.cyl('bed_lamp_shade', 0.11, 0.16, (1.25, 0.8, 0.95), C.mat('bed_lamp_m', (0.9, 0.8, 0.6), 0.8,
                 emit=(1, 0.65, 0.35), emit_strength=3.0))
    lamp['cine_ignore'] = True
    world((0.03, 0.03, 0.08), 0.3)
    shot_moods('led')


def hotel():
    recolor('hotel_wall', (0.33, 0.1, 0.11), 0.8)
    recolor('hotel_carpet', (0.08, 0.08, 0.12), 0.9)
    recolor('hotel_ceil', (0.35, 0.3, 0.28))
    recolor('curtain', (0.55, 0.35, 0.12))
    recolor('shade', emit=(1.0, 0.62, 0.3), strength=4.0)
    window_view('hotel_window', 'win_city_night.png', 1.3)
    relight('hotel_sun', 0.3, (0.4, 0.5, 1.0))
    relight('lamp_bulb', 2.5, (1.0, 0.6, 0.3))
    world((0.03, 0.04, 0.08), 0.3)
    shot_moods('lamp_warm', 3.0)
    # the rig keys are far away and the blue rim wins on the close-ups: a soft warm light near his face (lamp side)
    face_light('face_warm', (0.3, 0.2, 1.25), (-0.45, -0.55, 1.6), 20.0, (1.0, 0.72, 0.48))


def or_():
    recolor('or_wall', (0.025, 0.03, 0.045), 0.6)
    recolor('or_floor', (0.04, 0.04, 0.05), 0.15)
    recolor('or_ceil', (0.03, 0.03, 0.04))
    recolor('robot_led', emit=(1.0, 0.1, 0.08), strength=8.0)
    relight('or_fill', 0.3, (0.3, 0.45, 1.0))
    # one hard surgical light straight down on him, red accent strips on the walls
    spot('surgical', (0, -0.1, 3.0), (0, 0, 1.2), 1600.0, (0.95, 0.97, 1.0), angle=34, blend=0.25)
    for k, (x, y, rz) in enumerate(((-3.47, 0, 90), (3.47, 0, 90), (0, 3.47, 0))):
        strip(f'or_red{k}', (5.5, 0.02, 0.04), (x, y, 0.9), (1.0, 0.08, 0.05), 12.0, rot=(0, 0, rz))
        strip(f'or_blue{k}', (5.5, 0.02, 0.03), (x, y, 2.6), (0.15, 0.4, 1.0), 10.0, rot=(0, 0, rz))
    world((0.02, 0.03, 0.05), 0.3)
    shot_moods('surgical', 0.7)


def lab():
    recolor('lab_wall', (0.04, 0.05, 0.08), 0.6)
    recolor('lab_floor', (0.05, 0.05, 0.07), 0.38)
    recolor('lab_ceil', (0.03, 0.03, 0.04))
    recolor('bench', (0.25, 0.27, 0.3))
    relight('lab_fill', 0.35, (0.3, 0.5, 1.0))
    for k, y in enumerate((-2.0, 0.0, 2.0)):
        strip(f'lab_strip{k}', (0.03, 1.6, 0.03), (-3.97, y, 2.2), (0.2, 0.7, 1.0), 14.0)
        strip(f'lab_stripr{k}', (0.03, 1.6, 0.03), (3.97, y, 2.2), (0.2, 0.7, 1.0), 14.0)
    C.area('lab_screen_glow', (0, 3.2, 1.75), (0, 0, 1.4), 3.0, 420.0, (0.35, 0.65, 1.0), size_y=1.6)
    world((0.02, 0.03, 0.06), 0.3)
    shot_moods('screen', 0.8)


def hall():
    recolor('hall_wall', (0.05, 0.05, 0.07), 0.7)
    recolor('hall_floor', (0.07, 0.07, 0.08), 0.18)
    recolor('hall_ceil', (0.03, 0.03, 0.04))
    recolor('hall_tube', emit=(0.25, 0.45, 1.0), strength=3.0)
    recolor('booth_white', (0.85, 0.85, 0.9))
    relight('hall_top', 0.18, (0.5, 0.55, 1.0))
    relight('hall_side', 0.8, (1.0, 0.2, 0.7))
    w = bpy.context.scene.world
    w.node_tree.nodes['Background'].inputs['Strength'].default_value *= 0.25
    cols = ((1.0, 0.15, 0.6), (0.1, 0.7, 1.0), (1.0, 0.6, 0.1), (0.5, 0.2, 1.0))
    for k, (x, y) in enumerate(((-7, 8), (7.5, 9), (-9, -1), (9, 2), (-4, 0), (4, -2), (-2, 9), (5, 6))):
        spot(f'stage_spot{k}', (x * 0.6, y * 0.6, 9.5), (x, y, 0), 6000.0, cols[k % 4], angle=22, blend=0.4)
    spot('booth_spot', (0, 1.0, 8.5), (0, 4.4, 1.2), 9000.0, (1.0, 0.95, 0.9), angle=20, blend=0.3)
    spot('zach_spot', (-1.5, 0.0, 8.5), (0, 2.75, 0.8), 5000.0, (1.0, 0.85, 0.7), angle=16, blend=0.35)
    shot_moods('stage')


def kitchen():
    recolor('kit_wall', (0.6, 0.33, 0.22), 0.85)
    recolor('cabinet_k', (0.07, 0.11, 0.24), 0.45)
    recolor('kit_floor', (0.28, 0.22, 0.18), 0.4)
    recolor('kit_ceil', (0.6, 0.55, 0.5))
    window_view('kit_window', 'win_dusk.png', 1.6)
    relight('kit_sun', 0.55, (1.0, 0.5, 0.32))
    relight('kit_fill', 0.5, (0.4, 0.45, 0.9))
    C.cyl('pendant_cord', 0.004, 0.8, (0.0, -0.3, 2.3), C.mat('cord', (0.02, 0.02, 0.02), 0.5))
    shade = C.cyl('pendant', 0.2, 0.18, (0.0, -0.3, 1.82), C.mat('pendant_m', (0.08, 0.08, 0.08), 0.4, metal=0.6))
    shade['cine_ignore'] = True
    C.point('pendant_bulb', (0.0, -0.3, 1.72), 140.0, (1.0, 0.62, 0.32), 0.06)
    world((0.4, 0.3, 0.35), 0.1)
    shot_moods('lamp')


def clinic():
    recolor('clinic_wall', (0.4, 0.48, 0.43), 0.8)
    recolor('clinic_floor', (0.3, 0.32, 0.31), 0.3)
    shot_moods('storm', 0.8)
    face_light('face_cool', (-0.45, 0.4, 1.25), (0.3, -0.2, 1.6), 18.0, (0.9, 0.95, 1.0))


def coin():
    recolor('neon_magenta', emit=(1.0, 0.68, 0.08), strength=18)
    recolor('neon_cyan', emit=(0.1, 1.0, 0.35), strength=18)
    relight('neon_left', 1.0, (1.0, 0.7, 0.15))
    relight('neon_right', 1.0, (0.15, 1.0, 0.4))
    relight('street_glow', 1.0, (0.35, 0.65, 0.45))
    tint_facade('facade', (1.0, 0.85, 0.45))
    world((0.01, 0.035, 0.025), 1.0)
    shot_moods('money')


def night():
    recolor('neon_magenta', emit=(1.0, 0.5, 0.12), strength=14)
    recolor('neon_cyan', emit=(0.9, 0.92, 1.0), strength=10)
    relight('neon_left', 0.7, (1.0, 0.55, 0.2))
    relight('neon_right', 0.7, (1.0, 0.6, 0.25))
    relight('street_glow', 1.0, (0.3, 0.42, 0.8))
    tint_facade('facade', (1.0, 0.72, 0.42))
    recolor('wet_asphalt', rough=0.08)
    world((0.05, 0.09, 0.22), 1.2)
    shot_moods('sodium')


def street():
    swap_hdri('kiara_8_sunset', 1.1, rot_deg=0.0, tint=(1.0, 0.92, 0.85), light=0.3)
    sun = bpy.data.objects.get('sun')
    if sun:
        sun.data.energy = 2.0
        sun.data.color = (1.0, 0.55, 0.25)
        sun.rotation_euler = (math.radians(80), 0, math.radians(35))
    shot_moods('sunset', 0.7)   # faces blew out in s4/s6 at full strength


def race():
    swap_hdri('citrus_orchard_road', 1.3, rot_deg=180, tint=(1.05, 0.95, 0.82))
    sun = bpy.data.objects.get('sun')
    if sun:
        sun.data.energy = 5.0
        sun.data.color = (1.0, 0.9, 0.7)
    shot_moods('hot')


SETS = {'living': living, 'bedroom': bedroom, 'hotel': hotel, 'or': or_, 'lab': lab, 'hall': hall, 'kitchen': kitchen,
        'clinic': clinic, 'coin': coin, 'night': night, 'street': street, 'race': race}


def apply(set_name):
    fn = SETS.get(set_name)
    if fn:
        fn()
        print('LOOK', set_name)
