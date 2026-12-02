"""Shot list for THE RAID (sequence 1 action) and its film-frame mapping. Used by scene3_raid.py, or on its own to
re-solve the cameras without rebuilding the scene:

    blender -b W/raid.blend -P shots_raid.py -- edl_raid.json      (reuses the tracks and hit times stored there)

Every shot is fitted to the room first (camera inside the hall, >= 25 cm above the floor, never inside a rack),
then cine.solve() moves it off anything blocking the subject. Characters are small (Anon's eyes at 1.24 m), so
"low" here is -6..-10 degrees and distances are explicit.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import cine  # noqa: E402
from mathutils import Vector  # noqa: E402

FILM_FPS = 24
ROOM = (-11.5, 11.5, -7.5, 7.5, 0.25, 6.5)                # x0 x1 y0 y1 z0 z1 inside the hall
EYES = {'anon': 1.24, 'michi': 1.30, 'bear1': 1.75, 'bear2': 1.75, 'bear3': 1.75, 'shark': 1.55, 'bird1': 1.4,
        'bird2': 1.4, 'cart': 0.7, 'shutter': 1.4, 'pallet': 1.6}    # bears: bots.BEAR_H 1.95 / 1.75 / 1.55 m


def S(subject, s0, s1, slow=(), hold=(), **cam):
    """A shot on `subject` from scene time s0 to s1. slow: [(centre, factor, half-width)] speed ramps; hold: scene
    times frozen for 2 film frames (hit-stops)."""
    return dict(subject=subject, s0=s0, s1=s1, slow=list(slow), hold=list(hold), cam=cam)


def shot_list(H, t1):
    return [
        S('shutter', 0.0, 2.1, cam_at=(-7.4, -6.2, 1.1), cam_at1=(-8.3, -5.6, 1.0), look_at=(-11.6, -4.8, 1.4),
          lens=24, fstop=8.0),                                                         # establishing: the burst
        S('anon', 2.1, 3.3, size='MS', angle=-6, bearing=25, move='push', amount=0.3, lens=40, distance=2.6,
          frame='right'),                                                              # Anon squares up
        S('bear1', 3.3, H['bear1'] - 0.35, cam_at=(-0.2, -3.4, 0.55), cam_at1=(-0.4, -3.0, 0.5), lens=24,
          height=1.95),                                    # low by Anon's feet: the bear charges past the lens
        S('anon', H['bear1'] - 0.35, H['bird1'] - 0.3, angle=-8, bearing=75, lens=35, distance=3.9,
          slow=[(H['bear1'], 0.3, 0.18)], hold=[H['bear1']], clutter_max=0.2),      # the uppercut
        S('michi', H['bird1'] - 0.3, H['bear2'] - 0.25, angle=-8, bearing=-80, move='arc', amount=25, lens=32,
          distance=3.2, slow=[(H['bird1'], 0.25, 0.2)], hold=[H['bird1']], clutter_max=0.2),   # slow-mo shatter
        S('anon', H['bear2'] - 0.25, H['cartkick'] - 0.35, angle=0, bearing=-40, lens=40, distance=2.8, dutch=6,
          hold=[H['bear2']], clutter_max=0.2),                                        # the hook
        S('anon', H['cartkick'] - 0.35, H['bear3'] - 0.12, angle=-5, bearing=95, lens=28, distance=4.2,
          clutter_max=0.2),                                                            # the kick sends the cart
        S('bear3', H['bear3'] - 0.12, H['bird2'] - 0.2, angle=-6, bearing=40, lens=32, distance=3.4, height=1.95,
          slow=[(H['bear3'], 0.4, 0.12)], hold=[H['bear3']], clutter_max=0.2),
        S('michi', H['bird2'] - 0.2, H['shark'] - 0.6, cam_at=(2.5, -2.3, 0.6), lens=26,
          slow=[(H['bird2'], 0.35, 0.15)], hold=[H['bird2']], clutter_max=0.2),
        S('anon', H['shark'] - 0.6, H['shark'] + 0.7, angle=22, bearing=150, move='arc', amount=50, lens=30,
          distance=3.6, slow=[(H['shark'], 0.25, 0.3)], hold=[H['shark']], clutter_max=0.06),  # the long orbit
        S('anon', H['shark'] + 0.7, H['crane'] - 0.55, angle=-4, bearing=200, lens=32, distance=3.2,
          clutter_max=0.2),                                                            # three more bears regroup
        S('pallet', H['crane'] - 0.55, H['crane'] + 0.5, cam_at=(-2.9, -1.5, 0.5), look_at=(-1.0, -0.2, 1.7),
          lens=16, slow=[(H['crane'], 0.4, 0.15)], hold=[H['crane']]),      # low, looking up the drop path
        S('anon', H['crane'] + 0.5, H['blast'] + 1.4, cam_at=(3.4, -2.6, 1.4), cam_at1=(4.0, -3.0, 1.9),
          look_at=(-4.5, 1.2, 1.4), lens=22, fstop=8.0),     # pull back: the crew, and the racks going up in a chain
        S('anon', H['blast'] + 1.4, min(t1 - 0.1, H.get('hatch', t1)), cam_at=(7.3, -6.5, 0.45), lens=26, fstop=4.0,
          frame='center'),                                   # from the hatch: they sprint at us, fire behind them
    ]


def film_frames(shots):
    out = []
    for i, s in enumerate(shots):
        t = s['s0']
        held = set()
        while t < s['s1'] - 1e-6:
            u = (t - s['s0']) / max(1e-6, s['s1'] - s['s0'])
            out.append([i, round(u, 4), round(t, 4)])
            for h in s['hold']:
                if abs(t - h) < 0.5 / 30 and h not in held:
                    held.add(h)
                    out += [[i, round(u, 4), round(t, 4)]] * 2        # 2-frame hit-stop
            speed = 1.0
            for c, f, w in s['slow']:
                if abs(t - c) < w:
                    speed = min(speed, f + (1 - f) * (abs(t - c) / w) ** 2)
            t += speed / FILM_FPS
    return out


def _in_room(p):
    x0, x1, y0, y1, z0, z1 = ROOM
    return x0 < p.x < x1 and y0 < p.y < y1 and z0 < p.z < z1


def _in_rack(p, racks):
    return any(lo.x < p.x < hi.x and lo.y < p.y < hi.y and p.z < hi.z for lo, hi in racks)


def _near_geometry(sc, pos, r=0.3):
    """The camera inside or within r of any solid (props, carts, desks, walls): rays in six directions."""
    import bpy
    dg = bpy.context.evaluated_depsgraph_get()
    for d in (Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)),
              Vector((0, 0, -1))):
        hit = sc.ray_cast(dg, pos, d, distance=r if d.z >= 0 else min(r, max(0.01, pos.z - 0.02)))
        if hit[0]:
            return hit[4].name
    return None


def _in_bear(sc, pos, margin=0.9):
    """A bear's skin within `margin` of the camera at the current frame (a bear running past closer than that fills
    the frame). The bears are fast and big, so fit_room tests them on every frame of a shot."""
    import bpy
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in _in_bear.meshes:
        if ob.hide_render:
            continue
        ev = ob.evaluated_get(dg)
        mw = ev.matrix_world
        pts = [mw @ Vector(c) for c in ev.bound_box]
        lo = Vector([min(p[i] for p in pts) - margin for i in range(3)])
        hi = Vector([max(p[i] for p in pts) + margin for i in range(3)])
        if not all(lo[i] <= pos[i] <= hi[i] for i in range(3)):
            continue
        inv = mw.inverted()
        lp = inv @ pos
        k = margin / max(1e-6, mw.to_scale()[0])
        vs = ev.data.vertices
        if any((vs[i].co - lp).length < k for i in range(0, len(vs), 4)):
            return ob.name
    return None


_in_bear.meshes = []


def fit_room(cam, s, where, aspect, racks, samples=9, sc=None):
    """Shrink the distance (and lift the angle) until every sampled camera position is inside the hall, above the
    floor and outside the racks. Returns (cam, note)."""
    if 'cam_at' in cam:
        return cam, ''
    cam = dict(cam)
    notes = []
    for _ in range(25):
        bad = None
        for i in range(samples):
            u = i / (samples - 1)
            t = s['s0'] + (s['s1'] - s['s0']) * u
            pos = cine.rig(cam, u, t, where, aspect)[0]
            if not _in_room(pos) or _in_rack(pos, racks):
                bad = pos
                break
            if sc is not None:
                if 'frame_set' in dir(sc):
                    sc.frame_set(int(t * 30) + 1)
                hit = _near_geometry(sc, pos)
                if hit:
                    bad = pos
                    notes.append('near %s' % hit)
                    break
        if bad is None and sc is not None and _in_bear.meshes:
            n = max(2, int((s['s1'] - s['s0']) * 30) + 1)
            for i in range(n):
                u = i / (n - 1)
                t = s['s0'] + (s['s1'] - s['s0']) * u
                pos = cine.rig(cam, u, t, where, aspect)[0]
                sc.frame_set(int(t * 30) + 1)
                hit = _in_bear(sc, pos)
                if hit:
                    bad = pos
                    notes.append('bear %s' % hit)
                    break
        if bad is None:
            return cam, ', '.join(notes)
        if notes and notes[-1].startswith('bear '):           # a bear passes the lens: look from elsewhere
            cam['bearing'] = cam.get('bearing', 30) + 25
            notes.append('bearing +25')
            continue
        if bad.z <= ROOM[4]:
            cam['angle'] = cine.elevation_of(cam.get('angle', 'eye')) + 3
            notes.append('angle +3')
        else:
            d0 = cam.get('distance') or 4.0
            cam['distance'] = max(1.2, d0 * 0.88)
            notes.append('dist %.1f' % cam['distance'])
            if cam['distance'] <= 1.2:
                cam['bearing'] = cam.get('bearing', 30) + 25
                cam['distance'] = 3.0
                notes.append('bearing +25')
    return cam, 'UNFIT ' + ', '.join(notes[-3:] if not getattr(fit_room, 'verbose', 0) else notes)


def make(sc, tracks, H, t1, edl_path):
    import bpy

    def where(name, t):
        tr = tracks[name]
        i = max(0, min(len(tr) - 1, int(round(t * 30))))
        x, y, z, h = tr[i]
        return (x, y, z), h

    cine.EYES.update(EYES)
    cine.FRAME_SCALE = 1.0
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    aspect = cine.aspect_of(sc)
    racks = []
    for ob in bpy.data.objects:
        if ob.name.startswith('rack_') and '_' not in ob.name[5:].replace('_', '', 1):
            pts = [ob.matrix_world @ Vector(b) for b in ob.bound_box]
            racks.append((Vector([min(q[i] for q in pts) - 0.15 for i in range(3)]),
                          Vector([max(q[i] for q in pts) + 0.15 for i in range(3)])))
    # tag every character with its script name (cine looks through the subject itself and its partners)
    for rig, nm in (('zcat_rig', 'anon'), ('michi_rig', 'michi')):
        if rig in bpy.data.objects:
            bpy.data.objects[rig]['actor'] = nm
    roots = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.parent is None and 'actor' not in o]
    for nm, tr in tracks.items():
        if nm in ('anon', 'michi', 'shutter') or not roots:
            continue
        f = int(round(H.get(nm, H.get('bear3', 0)) * 30)) if nm != 'cart' else int(round(H['cartkick'] * 30))
        sc.frame_set(f + 1)
        p = Vector(tr[min(f, len(tr) - 1)][:3])
        best = min(roots, key=lambda o: (o.matrix_world.translation - p).length)
        if (best.matrix_world.translation - p).length < 0.3:
            best['actor'] = nm
    cart = bpy.data.objects.get('tool_cart_root')
    if cart is not None:
        cart['actor'] = 'cart'
    # volumetric haze boxes are solid to ray casts: hide them while solving
    _in_bear.meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent is not None
                       and o.parent.get('bear')]
    haze = [o for o in bpy.data.objects if 'haze' in o.name]
    for o in haze:
        o.hide_viewport = True
    out, notes = [], []
    for s in shot_list(H, t1):
        cam = dict(s['cam'], subject=s['subject'])
        cam, fit = fit_room(cam, s, where, aspect, racks, samples=13, sc=sc)
        solved, note = cine.solve(cam, where, sc, s['s0'], s['s1'])
        notes.append('%-8s %5.2f-%5.2f  %s %s' % (s['subject'], s['s0'], s['s1'], note, ('[fit: %s]' % fit) if fit else ''))
        out.append(dict(s, cam=solved))
    for o in haze:
        o.hide_viewport = False
    frames = film_frames(out)
    json.dump(dict(fps=FILM_FPS, scene_fps=30, shots=out, frames=frames, tracks=tracks, eyes=dict(cine.EYES),
                   frame_scale=cine.FRAME_SCALE, hits=H), open(edl_path, 'w'))
    for n in notes:
        print('SHOT', n)
    print('EDL', edl_path, 'film frames', len(frames), '(%.1f s)' % (len(frames) / FILM_FPS))
    return out, frames


if __name__ == '__main__':
    import bpy
    edl = sys.argv[sys.argv.index('--') + 1]
    E = json.load(open(edl))
    t1 = (len(E['tracks']['anon']) - 1) / 30.0
    make(bpy.context.scene, E['tracks'], E['hits'], t1, edl)
