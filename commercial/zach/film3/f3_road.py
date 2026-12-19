"""The open road at sunrise (film 3, godspeed look). The last scene.
e1  "Next up: driving his wheelchair with his mind."  side MS on an empty two-lane road: hands in his lap, the joystick
    twitches by itself, then the chair peels out (tyre smoke, two skid marks) and leaves frame.
e2  "Dead Man Rollin'."  low hero shot on the centre line: he rolls straight at the lens out of the sunrise, long shadow.
e3  "Technically, a cyborg."  he stops; eyes glow; the camera cranes up and away over the endless road; hold."""
import math

import bpy
from mathutils import Vector

import common as C
import f3kit as K


def build():
    # the sun in this sky sits 2 degrees over the horizon; rotated to +Y, he rolls toward -Y out of it
    C.world_hdri('qwantani_sunrise_puresky', 1.0, rot_deg=54)
    C.sun(3.5, rot=(-82, 0, 0), color=(1.0, 0.72, 0.45), angle=1.5)
    sh = {s['id']: s for s in C.shots_for('road')}
    e = sh
    # ground, road, lines, posts
    C.plane('rd_ground', 800, 800, (0, 0, -0.02), C.mat('rd_grass', (0.32, 0.26, 0.14), 0.95))
    C.plane('rd_asphalt', 7.0, 800, (0, 0, 0.0), C.mat('rd_asphalt', (0.06, 0.06, 0.065), 0.55))
    white = C.mat('rd_white', (0.85, 0.85, 0.82), 0.5)
    yellow = C.mat('rd_yellow', (0.85, 0.62, 0.05), 0.5)
    for sx in (-3.2, 3.2):
        C.box(f'rd_edge{sx}', (0.12, 800, 0.004), (sx, 0, 0.002), white)
    for k in range(-60, 60):
        C.box(f'rd_dash{k}', (0.12, 3.0, 0.004), (0.0, k * 7.0, 0.002), yellow)
    post = C.mat('rd_post', (0.25, 0.2, 0.15), 0.8)
    for k in range(-30, 30):
        C.box(f'rd_post{k}', (0.1, 0.1, 1.1), (4.6, k * 12.0, 0.55), post)
        C.cyl(f'rd_pole{k}', 0.12, 9.0, (-6.0, k * 45.0 + 10.0, 4.5), post, verts=10)
        C.box(f'rd_xarm{k}', (2.0, 0.1, 0.1), (-6.0, k * 45.0 + 10.0, 8.6), post)
    for k in range(-30, 30):          # sagging wires between poles
        y0 = k * 45.0 + 10.0
        for dx in (-0.8, 0.8):
            C.box(f'rd_wire{k}{dx}', (0.012, 45.0, 0.012), (-6.0 + dx, y0 + 22.5, 8.4), C.mat('rd_wire', (0.02, 0.02, 0.02), 0.5))
    # Zach: parked, then peels out (e1); rolls at the lens (e2); stops (e3)
    z = C.zach_actor('godspeed', hands='lap')
    go = e['e1']['f0'] + 34
    z.key_place(1, (0.0, 0.0), 180)
    z.key_place(go, (0.0, 0.0), 180)
    z.key_place(go + 8, (0.0, -0.7), 180)
    z.key_place(e['e1']['f1'], (0.0, -14.0), 180)
    z.key_place(e['e2']['f0'], (0.0, -40.0), 180)
    z.key_place(e['e2']['f1'], (0.0, -46.5), 180)
    z.key_place(e['e3']['f0'], (0.0, -47.0), 180)
    z.key_place(e['e3']['f0'] + 10, (0.0, -47.6), 180)
    z.key_place(e['e3']['f1'], (0.0, -47.6), 180)
    for fc in z.root.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'
            if int(k.co.x) in (e['e1']['f1'], e['e2']['f1']):
                k.interpolation = 'CONSTANT'
            if int(k.co.x) == e['e3']['f0']:
                k.interpolation = 'BEZIER'
    # the joystick twitches by itself before he goes
    stick = next((o for o in bpy.data.objects if o.name.endswith('joystick')), None)
    if stick:
        base = stick.rotation_euler.copy()
        wig = [(1, (0, 0)), (e['e1']['f0'] + 10, (0, 0)), (e['e1']['f0'] + 13, (12, 0)), (e['e1']['f0'] + 16, (-10, 0)),
               (e['e1']['f0'] + 19, (0, 14)), (e['e1']['f0'] + 22, (0, -12)), (e['e1']['f0'] + 25, (0, 0)), (go - 2, (0, 0)),
               (go, (-25, 0)), (go + 20, (-25, 0)), (go + 26, (0, 0))]
        for f, (rx, ry) in wig:
            stick.rotation_euler = (base.x + math.radians(rx), base.y + math.radians(ry), base.z)
            stick.keyframe_insert('rotation_euler', frame=f)
    # peel-out: tyre smoke and two skid marks
    skid = C.mat('rd_skid', (0.005, 0.005, 0.005), 0.8)
    for sx in (-0.27, 0.27):
        sk = C.box(f'rd_skid{sx}', (0.07, 1.4, 0.003), (sx, 0.1, 0.0045), skid)
        C.key_vis(sk, [(go + 2, e['e3']['f1'] + 4)], scale=(1, 1, 1))
        K.puffs(f'rd_smoke{sx}', (sx, 0.25, 0.12), go, go + 14, n=16, color=(0.82, 0.8, 0.78), spread=0.35, rise=0.6,
                size=(0.08, 0.45), seed=int(50 + sx * 10), dirn=(0, 1, 0.25), alpha=0.75)
    # face: deadpan in e1, a hint of a grin in e2, glow in e3
    K.zpose(z, 1, head=(0, -6, 0), smile=0.0, hands='lap')
    K.zpose(z, go - 4, head=(0, -10, 0), smile=0.0, hands='lap')            # glances down at the stick
    K.zpose(z, go + 2, head=(0, 0, 0), smile=0.1, hands='lap', squint=0.2)
    K.zpose(z, e['e2']['f0'], head=(0, -2, 0), smile=0.35, hands='lap', squint=0.3)
    K.zpose(z, e['e3']['f0'] + 10, head=(0, 2, 0), smile=0.5, hands='lap')
    K.zpose(z, e['e3']['f1'], head=(0, 4, 0), smile=0.6, hands='lap')
    C.glow_eyes(z, [(1, 0.0), (e['e3']['f0'] + 12, 0.0), (e['e3']['f0'] + 18, 0.7), (e['e3']['f1'], 0.7)])
    actors = {'zach': z}
    zf = Vector((0.0, -47.6, 0.0))
    specs = {
        'e1': dict(subject='zach', cam_at=(3.4, -1.2, 1.05), cam_at1=(3.3, -1.5, 1.05), look_at=(0.0, -0.6, 0.9), lens=32,
                   frame=(0, 0), fstop=4.0, mood='dawn', light=0.35, light_at=(0, 0, 0), key_side=1),
        'e2': dict(subject='zach', cam_at=(0.25, -50.5, 0.28), cam_at1=(0.25, -50.3, 0.3), look_at=(0.0, -44.0, 0.9), lens=24,
                   frame=(0, 0), fstop=2.8, focus='zach', mood='dawn', light=0.35, light_at=(0, -46.0, 0),
                   key_side=1),
        'e3': dict(subject='zach', cam_at=tuple(zf + Vector((0.6, -1.6, 1.3))), cam_at1=tuple(zf + Vector((4.0, -9.0, 16.0))),
                   look_at=tuple(zf + Vector((0, 0, 1.0))), lens=32, frame=(0, 0), fstop=5.6, mood='dawn', light=0.35,
                   light_at=tuple(zf), key_side=1, ease='inout'),
    }
    C.build_cameras('road', actors, specs, shake=0.2)
    C.shot_lights('road', actors, specs, mood='dawn', power=0.35, key_side=1)
