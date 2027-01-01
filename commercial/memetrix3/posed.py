"""Review for hand-posed (anime) fights: held drawings, no in-betweens, so qa.py's motion checks (pops, sliding) do not apply.
review.py calls run() when the fight file provides posed(). Same contract: 3 passes or more, each stricter, each fixes what it
finds, worst drawings rendered from three angles.

posed() -> dict(bodies={name: (arm, mesh, root)}, drawings=[dict(id, apply(), nudge, contact, ground, face)]), where
  apply()   poses both fighters for that drawing (it must add nudge[name] to each root position)
  contact   (attacker, limb, defender) : this drawing is a landed blow, the limb's skin must touch the defender's skin
  ground    names whose lowest skin must stand on z = 0         face: names that must face the other
"""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

LEVEL = {1: dict(depth=.055, gap=.040, floor=.040, face=75), 2: dict(depth=.040, gap=.025, floor=.030, face=65), 3: dict(depth=.030, gap=.015, floor=.020, face=60)}


UE = dict(LeftArm='upperarm_l', RightArm='upperarm_r', Hips='pelvis', Spine1='spine_02')


def joint(arm, bn):
    b = arm.pose.bones
    return arm.matrix_world @ (b.get('mixamorig:' + bn) or b.get(UE[bn]) or b[dict(LeftArm='L_arm', RightArm='R_arm', Hips='hips', Spine1='chest')[bn]]).head


def skin(mesh):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = mesh.evaluated_get(dg)
    me = ev.to_mesh()
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get('co', co)
    M = np.array(ev.matrix_world)
    co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    f = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    return co, f


def limb_mask(mesh, limb):
    """Vertices ruled by a limb's end bone (Hand, or Foot with its toes)."""
    want = [limb] + ([limb.replace('Foot', 'ToeBase')] if 'Foot' in limb else [])
    idx = {g.index for g in mesh.vertex_groups if g.name.split(':')[-1] in want}
    m = np.array([bool(v.groups) and max(v.groups, key=lambda q: q.weight).group in idx for v in mesh.data.vertices])
    if not m.any() and 'Hand' in limb:                       # a rig without hand bones: the outer end of the forearm (rest pose, arms out)
        m = limb_mask(mesh, limb.replace('Hand', 'ForeArm'))
        x = np.abs(np.array([v.co.x for v in mesh.data.vertices]))
        m &= x > np.quantile(x[m], .55)
    return m


def arm_mask(mesh, limb):
    side = 'Left' if limb.startswith('Left') else 'Right'
    keys = ('Arm', 'ForeArm', 'Hand') if 'Hand' in limb or 'Arm' in limb else ('UpLeg', 'Leg', 'Foot', 'ToeBase') if limb.endswith('Leg') else ('Leg', 'Foot', 'ToeBase')
    want = ['Head', 'Neck', 'HeadTop_End'] if limb == 'Head' else [side + k for k in keys]
    idx = {g.index for g in mesh.vertex_groups if g.name.split(':')[-1] in want}
    return np.array([bool(v.groups) and max(v.groups, key=lambda q: q.weight).group in idx for v in mesh.data.vertices])


RAYS = [Vector(v).normalized() for v in ((.31, .84, .44), (-.77, .21, .60), (.12, -.53, -.84), (.93, -.29, .21), (-.40, -.68, .61))]


def inside(p, tree):
    """Odd crossings on most of five rays. The nearest face's normal alone lies near open cloth (sleeves, robe hems)."""
    odd = 0
    for d in RAYS:
        o, n = p, 0
        while n < 40:
            loc, _, _, _ = tree.ray_cast(o, d)
            if loc is None:
                break
            n, o = n + 1, loc + d * 1e-4
        odd += n % 2
    return odd >= 3


def depths(pts, tree):
    """Signed distance of points to a skin: negative is inside."""
    out = []
    for p in pts:
        p = Vector(p)
        loc, n, _, d = tree.find_nearest(p)
        out.append(9.0 if loc is None else (-d if (p - loc).dot(n) < 0 and inside(p, tree) else d))
    return np.array(out)


def measure(spec, d):
    B = spec['bodies']
    d['apply']()
    bpy.context.view_layer.update()
    S = {k: skin(b[1]) for k, b in B.items()}
    T = {k: BVHTree.FromPolygons([tuple(q) for q in S[k][0]], S[k][1]) for k in B}
    r = dict(gap=None, floor={}, depth=0.0, face={})
    a, b = list(B)
    skip = {k: np.zeros(len(S[k][0]), bool) for k in B}
    if d.get('contact'):
        at, limb, de = d['contact'][:3]
        hit = skin(B[at][3])[0] if limb == 'prop' else S[at][0][limb_mask(B[at][1], limb)]           # a weapon is a mesh of its own (4th entry of the body)
        r['gap'] = float(depths(hit, T[de]).min())
        skip[at] = arm_mask(B[at][1], 'RightHand' if limb == 'prop' else limb)
    lo = {k: S[k][0].min(0) for k in B}
    hi = {k: S[k][0].max(0) for k in B}
    if all(lo[a][i] < hi[b][i] and lo[b][i] < hi[a][i] for i in range(3)):
        for k, o in ((a, b), (b, a)):
            q = S[k][0][~skip[k]]
            q = q[((q > lo[o]) & (q < hi[o])).all(1)][::2]
            if len(q) and not (d.get('contact') and d['contact'][0] == o):
                z = depths(q, T[o])
                z = z[z > -.35]
                if len(z):
                    r['depth'] = max(r['depth'], float(-z.min()))
    for k in d.get('ground', ()):
        r['floor'][k] = float(lo[k][2])
    for k in d.get('face', ()):
        o = b if k == a else a
        P = lambda q, bn: joint(B[q][0], bn)
        ac = P(k, 'LeftArm') - P(k, 'RightArm')
        f = Vector((ac.y, -ac.x, 0))
        to = P(o, 'Hips') - P(k, 'Hips')
        to.z = 0
        if to.length > .2 and f.length > 1e-3:
            r['face'][k] = math.degrees(f.angle(to))
    return r


def run(spec, out, passes, stage, render_sheet, tune=None):
    B, log = spec['bodies'], []
    for p in range(1, passes + 1):
        L = LEVEL[min(3, p)]
        issues, fixes = [], []
        for d in spec['drawings']:
            for it in range(14 if p < passes else 1):                              # the last pass only judges
                r = measure(spec, d)
                bad = []
                if r['gap'] is not None and not (-L['gap'] <= r['gap'] <= L['gap']):
                    bad.append(('contact', round(r['gap'], 3)))
                for k, z in r['floor'].items():
                    if abs(z) > L['floor']:
                        bad.append(('floor-' + k, round(z, 3)))
                for n, v, lim in (d['extra']() if d.get('extra') else ()):        # a fight's own checks (steel against steel)
                    if v > lim * (1.6, 1.25, 1.0)[min(3, p) - 1]:
                        bad.append((n, round(v, 3)))
                if r['depth'] > L['depth']:
                    bad.append(('overlap', round(r['depth'], 3)))
                for k, a in r['face'].items():
                    if a > L['face']:
                        bad.append(('facing-' + k, round(a)))
                if it == 0:
                    issues += [(d['id'],) + x for x in bad]
                if not bad or p == passes:
                    break
                moved = False
                for k, z in r['floor'].items():
                    if abs(z) > L['floor'] * .3:
                        d['nudge'][k][2] -= z
                        moved = True
                if d.get('fixed') and r['gap'] is not None:                      # settled exactly beforehand
                    pass
                elif r['gap'] is not None and abs(r['gap']) > L['gap'] * .5:
                    at, _, de = d['contact'][:3]
                    s = 1 if B[de][2].matrix_world.translation.x > B[at][2].matrix_world.translation.x else -1
                    d['nudge'][at][0] += s * max(-.04, min(.04, (r['gap'] + .002) * (.9 if it < 3 else .5)))
                    moved = True
                elif r['depth'] > L['depth']:
                    a, b = list(B)
                    s = 1 if B[b][2].matrix_world.translation.x > B[a][2].matrix_world.translation.x else -1
                    if d.get('contact'):                                          # the blow stays put: the bodies slide apart, arm included
                        break
                    d['nudge'][a][0] -= s * (r['depth'] * .5)
                    d['nudge'][b][0] += s * (r['depth'] * .5)
                    moved = True
                if not moved:
                    break
                fixes.append('%s: %s' % (d['id'], ', '.join('%s %s' % x for x in bad)))
        cnt = {}
        for i in issues:
            cnt[i[1].split('-')[0]] = cnt.get(i[1].split('-')[0], 0) + 1
        worst = list(dict.fromkeys(i[0] for i in issues))[:5] or [d['id'] for d in spec['drawings'] if d.get('contact')][:5] or [d['id'] for d in spec['drawings'][::max(1, len(spec['drawings']) // 5)]][:5]
        sheet = sheet_of(spec, worst, os.path.join(out, 'pass%d_worst.jpg' % p), stage() if p == 1 else bpy.context.scene.camera)
        log.append(dict(pass_=p, issues=issues, counts=cnt, fixes=sorted(set(fixes)), sheet=sheet, drawings=len(spec['drawings'])))
        print('REVIEW posed pass %d: %d drawings, %d issues %s' % (p, len(spec['drawings']), len(issues), issues[:14]), flush=True)
    nud = {d['id']: {k: list(map(float, v)) for k, v in d['nudge'].items()} for d in spec['drawings']}
    json.dump(dict(passes=log, nudges=nud), open(os.path.join(out, 'review.json'), 'w'), indent=1)
    with open(os.path.join(out, 'review.md'), 'w') as f:
        f.write('# Posed fight review\n\n')
        for e in log:
            f.write('## Pass %d: %d drawings, %d issues %s\n- %s\n- fixes: %s\n- sheet: %s\n\n' % (e['pass_'], e['drawings'], len(e['issues']), e['counts'], e['issues'], e['fixes'], e['sheet']))
    print('REVIEW done ->', out)
    return nud


def sheet_of(spec, ids, path, cam):
    """Columns: drawings; rows: top, side, front."""
    import subprocess
    sc = bpy.context.scene
    sc.render.resolution_x = sc.render.resolution_y = 320
    sc.render.image_settings.file_format = 'PNG'
    D = {d['id']: d for d in spec['drawings']}
    tiles = []
    for c, i in enumerate(ids):
        D[i]['apply']()
        bpy.context.view_layer.update()
        m = sum((joint(b[0], 'Spine1') for b in spec['bodies'].values()), Vector()) / 2
        for r, off in enumerate(((0, -.3, 4.2), (0, -4.0, .1), (-3.4, -1.6, .4))):
            cam.location = m + Vector(off)
            cam.rotation_euler = (m - cam.location).to_track_quat('-Z', 'Y').to_euler()
            q = path + '_%d_%d.png' % (c, r)
            sc.render.filepath = q
            bpy.ops.render.render(write_still=True)
            tiles.append([q, c * 320, r * 320, str(i) if r == 0 else ''])
    code = ('import sys,json,os;from PIL import Image,ImageDraw;t=json.loads(sys.argv[1]);'
            's=Image.new("RGB",(max(a[1] for a in t)+320,960));d=ImageDraw.Draw(s);'
            '[(s.paste(Image.open(a[0]).convert("RGB"),(a[1],a[2])),d.text((a[1]+6,a[2]+6),a[3],fill=(255,255,0)),os.remove(a[0])) for a in t];s.save(sys.argv[2],quality=88)')
    subprocess.run(['/usr/local/bin/python3', '-c', code, json.dumps(tiles), path], check=False)
    return path
