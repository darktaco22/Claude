"""Lab: scientists in white coats stare at a chart that only goes up. One scratches his head."""
import bpy

import common as C


def build():
    C.world_color((0.9, 0.95, 1.0), 0.12)
    C.room('lab', 8, 7, 3.0, C.mat('lab_wall', (0.86, 0.88, 0.9), 0.7), C.mat('lab_floor', (0.5, 0.52, 0.55), 0.3),
           C.mat('lab_ceil', (0.92, 0.92, 0.92), 0.9))
    C.plane('lab_screen', 3.2, 1.8, (0, 3.45, 1.75), C.image_mat('lab_scr', f'{C.TEX}/lab_screen.png', emit=1.8), rot=(90, 0, 180))
    C.box('screen_bezel', (3.3, 0.06, 1.9), (0, 3.49, 1.75), C.mat('bezel', (0.03, 0.03, 0.035), 0.4))
    for x in (-2.0, 2.0):
        C.area(f'lab_panel{x}', (x, 0.5, 2.95), (x, 0.5, 0), 1.4, 120.0, (0.95, 0.98, 1.0), size_y=0.6)
    C.area('lab_fill', (0, -3, 2.5), (0, 1, 1.2), 3.0, 120.0, (0.9, 0.95, 1.0))
    bench = C.mat('bench', (0.9, 0.9, 0.9), 0.35)
    C.box('bench', (2.6, 0.75, 0.9), (-2.5, 1.8, 0.45), bench, bevel=0.01)
    C.box('bench_top', (2.64, 0.8, 0.04), (-2.5, 1.8, 0.92), C.mat('bench_top', (0.1, 0.1, 0.11), 0.3))
    for aid, loc, rz in (('industrial_microscope', (-2.9, 1.8, 0.94), 200), ('metal_office_desk', (2.6, 1.6, 0), 180),
                         ('potted_plant_02', (3.4, -2.8, 0), 0)):
        try:
            C.ph(aid, loc, rot_z=rz)
        except Exception as e:
            print('ph', aid, e)
    glass = C.mat('beaker', (0.85, 0.95, 1.0), 0.05)
    for k in range(5):
        C.cyl(f'beaker{k}', 0.04, 0.12 + 0.03 * (k % 2), (-1.7 - k * 0.18, 1.7, 1.0), glass)
    sci1 = C.person('Medical_Male_01', 'sci1')
    sci1.place((-0.7, 1.4), 8)
    C.stand(sci1, 'clipboard', head=(0, -6, 0))
    sci2 = C.person('Medical_Female_01', 'sci2')
    sci2.place((0.35, 1.15), 352)
    sci3 = C.person('Business_Male_01', 'sci3')
    sci3.place((1.25, 1.6), 335)
    sh = {s['id']: s for s in C.shots_for('lab')}
    f0, f1 = sh['b1']['f0'], sh['b2']['f1']
    for k, f in enumerate(range(f0, f1 + 1, 8)):
        C.stand(sci2, 'scratch', head=(4 * (k % 2) - 2, -5, 6 if k % 2 else 2))
        C.key_pose(sci2, f)
    for f, h in ((f0, (0, -6, 0)), (f1, (-6, -4, 3))):
        C.stand(sci1, 'clipboard', head=h)
        C.key_pose(sci1, f)
        C.stand(sci3, 'hips', head=(h[0] + 8, -8, -4))
        C.key_pose(sci3, f)
    actors = {'sci1': sci1, 'sci2': sci2, 'sci3': sci3}
    specs = {
        'b1': dict(subject='sci2', size='WS', angle=8, bearing=150, move='push', amount=0.12, lens=22, frame=(0, -0.2),
                   fstop=5.6, scale=1.25, light_h=1.7, **{'with': ('sci1', 'sci3')}),
        'b2': dict(subject='sci2', size='MCU', angle=2, bearing=-28, lens=50, frame='right', move='push', amount=0.08,
                   fstop=2.2, light_h=1.7),
    }
    C.build_cameras('lab', actors, specs, shake=0.35)
    C.shot_lights('lab', actors, specs, mood='day', power=0.12, key_side=-1)
