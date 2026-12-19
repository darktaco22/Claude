"""Bedroom office (film 2): "only to livestream" (b1), live from bed (b2, b3), zero-foot commute (b4), dress code
blanket (b5). Same room as film 1."""
import math

import bpy
from mathutils import Vector

import common as C

BED_TOP = 0.62


def build():
    C.world_color((0.9, 0.9, 1.0), 0.06)
    bpy.context.scene.view_settings.exposure = -0.8
    C.room('bed', 5.5, 5.5, 2.7, C.mat('bed_wall', (0.42, 0.47, 0.52), 0.85), C.mat('bed_floor', (0.38, 0.27, 0.18), 0.45),
           C.mat('bed_ceil', (0.9, 0.9, 0.9), 0.9))
    C.plane('bed_window', 1.6, 1.3, (2.74, 0.2, 1.5), C.mat('b_win', emit=(1, 0.97, 0.92), emit_strength=1.4), rot=(90, 0, -90))
    C.area('bed_sun', (2.6, 0.2, 1.6), (0, 0.2, 0.8), 1.6, 110.0, (1, 0.95, 0.88), size_y=1.3)
    C.area('bed_fill', (-1.5, -2.4, 2.6), (0, 0, 0.8), 2.5, 45.0, (0.85, 0.9, 1.0))
    C.box('bed_frame', (1.75, 2.3, 0.4), (0, -0.1, 0.2), C.mat('bed_frame', (0.15, 0.12, 0.1), 0.6), bevel=0.02)
    C.box('mattress', (1.65, 2.2, 0.22), (0, -0.1, BED_TOP - 0.11), C.mat('sheet', (0.9, 0.9, 0.88), 0.9), bevel=0.05)
    C.box('headboard', (1.85, 0.08, 1.2), (0, 1.07, 0.75), C.mat('headboard_g', (0.25, 0.27, 0.3), 0.8), bevel=0.03)
    wedge = C.box('wedge', (0.9, 0.25, 0.75), (0, 0.42, BED_TOP + 0.3), C.mat('pillow', (0.93, 0.93, 0.9), 0.9), bevel=0.08,
                  rot=(-40, 0, 0))
    C.box('pillow_l', (0.6, 0.3, 0.16), (-0.48, 0.85, BED_TOP + 0.12), C.mat('pillow', (0.93, 0.93, 0.9), 0.9), bevel=0.07)
    C.box('pillow_r', (0.6, 0.3, 0.16), (0.5, 0.85, BED_TOP + 0.12), C.mat('pillow', (0.93, 0.93, 0.9), 0.9), bevel=0.07)
    C.box('blanket', (1.7, 1.3, 0.24), (0, -0.62, BED_TOP + 0.1), C.mat('blanket', (0.1, 0.15, 0.28), 0.95), bevel=0.08)
    # the feet tent the blanket (his shoes poked straight through the flat one)
    C.box('blanket_feet', (1.7, 0.5, 0.44), (0, -1.06, BED_TOP + 0.2), C.mat('blanket', (0.1, 0.15, 0.28), 0.95), bevel=0.16)
    for aid, loc, rz in (('ClassicNightstand_01', (1.25, 0.8, 0), 180), ('potted_plant_02', (-2.4, 2.3, 0), 0)):
        try:
            C.ph(aid, loc, rot_z=rz)
        except Exception as e:
            print('ph', aid, e)
    C.box('dresser', (1.4, 0.5, 0.85), (-1.9, -2.4, 0.425), C.mat('dresser', (0.55, 0.42, 0.3), 0.6), bevel=0.01)
    C.box('tv', (1.2, 0.05, 0.7), (-1.9, -2.6, 1.4), C.mat('tv_black', (0.02, 0.02, 0.02), 0.2))
    z = C.zach_actor('stream', chair=False)
    z.place((0, 0.05), 180, z=BED_TOP)
    sh = {s['id']: s for s in C.shots_for('bedroom')}
    def pose(f, h, smile=0.85, jaw=0.0):
        C.zach_pose(z, f, head=h, smile=smile, jaw=jaw, bed=True)
    pose(1, (0, 0, 0))
    z.measure()
    import zach as ZM
    zach_eye = (ZM._world_head(z.rig, 'Bip01 LEye') + ZM._world_head(z.rig, 'Bip01 REye')) / 2
    print('BED EYE', tuple(round(v, 3) for v in zach_eye))
    # phone on a tripod with a ring light at the foot of the bed
    steel = C.mat('tripod', (0.05, 0.05, 0.05), 0.4)
    tp = Vector((0.3, -1.5))
    head_z = 1.3
    for k in range(3):
        a = math.radians(90 + k * 120)
        foot = Vector((tp.x + 0.3 * math.cos(a), tp.y + 0.3 * math.sin(a), 0))
        top = Vector((tp.x, tp.y, head_z - 0.25))
        mid = (foot + top) / 2
        leg = C.cyl(f'tripod_leg{k}', 0.012, (top - foot).length, mid, steel)
        leg.rotation_mode = 'QUATERNION'
        leg.rotation_quaternion = (top - foot).to_track_quat('Z', 'Y')
    C.cyl('tripod_post', 0.015, 0.3, (tp.x, tp.y, head_z - 0.12), steel)
    to = (zach_eye - Vector((tp.x, tp.y, head_z))).normalized()
    ring = C.link(bpy.data.objects.new('ring_root', None))
    import bmesh
    me = bpy.data.meshes.new('ring')
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=False, radius=0.2, segments=64)
    bm.to_mesh(me)
    bm.free()
    ro = C.link(bpy.data.objects.new('ring_light', me))
    ro.modifiers.new('skin', 'SKIN')
    sk = ro.modifiers.new('sub', 'SUBSURF')
    sk.levels = sk.render_levels = 1
    for v in ro.data.skin_vertices[0].data:
        v.radius = (0.018, 0.018)
    ro.data.materials.append(C.mat('ring_glow', emit=(1, 0.98, 0.95), emit_strength=2.2))
    ro.parent = ring
    ro.rotation_euler = (math.radians(90), 0, 0)
    ring.location = (tp.x, tp.y - 0.02, head_z)
    ring.rotation_mode = 'QUATERNION'
    ring.rotation_quaternion = (-to).to_track_quat('Y', 'Z')
    ph = C.link(bpy.data.objects.new('bphone_root', None))
    C.box('bphone', (0.074, 0.008, 0.154), (0, 0, 0), C.mat('phone_black', (0.02, 0.02, 0.025), 0.25), bevel=0.006).parent = ph
    C.plane('bphone_scr', 0.067, 0.146, (0, -0.0042, 0), C.mat('bscr', emit=(0.6, 0.7, 0.9), emit_strength=1.0),
            rot=(90, 0, 0)).parent = ph
    ph.location = (tp.x, tp.y, head_z)
    ph.rotation_mode = 'QUATERNION'
    ph.rotation_quaternion = (-to).to_track_quat('Y', 'Z')
    C.area('ring_key', (tp.x, tp.y - 0.05, head_z), tuple(zach_eye), 0.4, 25.0, (1, 0.98, 0.95), shape='DISK')

    # talking to chat: small head moves and a few laughs, in both stretches
    for (f0, f1) in ((sh['b1']['f0'], sh['b1']['f1']), (sh['b2']['f0'], sh['b5']['f1'])):
        for k, f in enumerate(range(f0, f1 + 1, 9)):
            laugh = (k % 7) in (2, 3)
            pose(f, (3 * math.sin(k * 0.9), 2 * math.cos(k * 0.7) - (3 if laugh else 0), 2 * math.sin(k * 0.5)),
                 smile=1.15 if laugh else 0.8, jaw=5 if laugh else 0.6 * (k % 2))
    scr_c = Vector((tp.x, tp.y, head_z))
    pov = dict(subject='zach', look_at=tuple(zach_eye + Vector((0, 0, -0.08))), cam_at=tuple(scr_c + to * 0.03),
               lens=32, frame=(0, 0.12), fstop=5.6, focus=(zach_eye - scr_c).length, light_at=(0, 0.05, BED_TOP),
               ignore=('bphone', 'bphone_scr', 'ring_light'), locked=True)
    # b3 looks past the ring: hide the glowing ring mesh for that shot only (its key light stays on)
    C.key_vis(ro, [(1, sh['b2']['f1']), (sh['b4']['f0'], sh['b5']['f1'] + 1)])
    blanket = Vector((0, -0.62, BED_TOP + 0.22))
    actors = {'zach': z}
    specs = {
        'b1': dict(pov),
        'b2': dict(pov),
        # the reverse: from beside his head toward the phone on the tripod (his chat on its screen)
        'b3': dict(subject='zach', look_at=tuple(scr_c), cam_at=tuple(zach_eye + Vector((0.42, 0.18, 0.12))),
                   cam_at1=tuple(zach_eye + Vector((0.38, 0.1, 0.1))), lens=35, frame=(0.1, 0.0), fstop=2.8,
                   focus=(scr_c - zach_eye).length, light_at=(0, 0.05, BED_TOP)),
        'b4': dict(subject='zach', size='WS', angle=84, bearing=0, lens=20, frame=(0, 0), move='crane', amount=4, fstop=8.0,
                   scale=0.9, light_at=(0, 0.05, BED_TOP)),
        # up the blanket from the foot of the bed, over the hump of his feet
        'b5': dict(subject='zach', look_at=tuple(blanket + Vector((0, 0.55, 0.3))),
                   cam_at=tuple(blanket + Vector((-0.45, -1.15, 0.44))), cam_at1=tuple(blanket + Vector((-0.35, -0.95, 0.42))),
                   lens=28, frame=(0, 0), fstop=4.0, focus=1.2, light_at=(0, -0.3, BED_TOP), light_h=0.6),
    }
    C.build_cameras('bedroom', actors, specs, shake=0.25)
    C.shot_lights('bedroom', actors, specs, mood='day', power=0.06, key_side=1)
