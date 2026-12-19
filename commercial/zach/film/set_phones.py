"""It goes around the world: a wall of phones lighting up one by one with the clip, the camera pulling back."""
import random

import bpy
from mathutils import Vector

import common as C


def build():
    C.world_color((0.02, 0.02, 0.03), 1.0)
    C.plane('phones_wall', 14, 10, (0, 0.03, 2.5), C.mat('phones_bg', (0.03, 0.03, 0.035), 0.6), rot=(90, 0, 0))
    sh = C.shots_for('phones')[0]
    f0, f1 = sh['f0'], sh['f1']
    rnd = random.Random(4)
    cols, rows = 9, 7
    order = list(range(cols * rows))
    rnd.shuffle(order)
    # the centre phone lights first, then the rest in a wave
    centre = (rows // 2) * cols + cols // 2
    order.remove(centre)
    order.insert(0, centre)
    black = C.mat('phone_black', (0.02, 0.02, 0.025), 0.25)
    for idx in range(cols * rows):
        r, c = divmod(idx, cols)
        x = (c - (cols - 1) / 2) * 0.115
        z = 1.5 + (r - (rows - 1) / 2) * 0.205
        tilt = rnd.uniform(-4, 4)
        C.box(f'ph_body{idx}', (0.084, 0.01, 0.174), (x, 0.0, z), black, bevel=0.006, rot=(0, tilt, 0))
        m = C.image_mat(f'ph_scr{idx}', f'{C.TEX}/viral_{idx % 12}.png', emit=0.0)
        C.plane(f'ph_scr{idx}', 0.076, 0.165, (x, -0.0055, z), m, rot=(90, tilt, 0))
        b = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        on = f0 + 2 + int(order.index(idx) * (f1 - f0 - 10) / (cols * rows))
        for f, v in ((f0, 0.0), (on - 1, 0.0), (on, 2.2), (on + 3, 1.4)):
            b.default_value = v
            b.keyframe_insert('default_value', frame=f)
    C.area('phones_soft', (0, -2.0, 2.2), (0, 0, 1.5), 3.0, 40.0, (0.8, 0.85, 1.0))
    C.PROPS['wall'] = ((0, 0, 0), 180)
    look = (0.0, 0.0, 1.5)
    specs = {'p1': dict(subject='wall', look_at=look, cam_at=(0.02, -0.42, 1.52), cam_at1=(0.0, -1.55, 1.5), lens=40,
                        frame=(0, 0), fstop=4.0, focus=0.45, nolights=True, ease='in')}
    C.build_cameras('phones', {}, specs, shake=0.3)
    cam = bpy.data.objects['cam_p1']
    for f in range(f0, f1 + 1):                       # focus follows the pull-back
        bpy.context.scene.frame_set(f)
        cam.data.dof.focus_distance = abs(cam.matrix_world.translation.y)
        cam.data.dof.keyframe_insert('focus_distance', frame=f)
