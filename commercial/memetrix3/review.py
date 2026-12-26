"""Automatic multi-pass review of a fight: solve -> check -> fix -> repeat, never fewer than 3 passes.

    blender -b -P review.py -- fights/<fight>.py OUTDIR [--passes N] [--video]

Each pass:
  1. builds the choreography fresh (fights/<fight>.py: build()), with the knobs the earlier passes have turned
  2. solves it (choreo.solve: spacing, contact, footwork, mesh overlap pass) and bakes
  3. checks every frame with qa.check at a strictness that rises each pass (pass 1 normal, pass 2 and 3 stricter):
     facing, pops, floor, floating, knees, sliding feet, skinned-mesh overlap
  4. renders the worst flagged frames from three angles (top, side, front) into OUTDIR/pass<k>_*.jpg
  5. turns knobs to fix what it found (smoothing on popping bones, longer blends, spacing margins, foot steps,
     ground margin, facing tracking) for the next pass
Even a clean pass is followed by the remaining stricter passes: the minimum is 3 full checks. The report
(OUTDIR/review.md, review.json) lists each pass's issues, remedies and sheets. With --video the last pass is
rendered in full (steady side camera) to OUTDIR/fight.mp4.
"""
import importlib.util
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy                                  # noqa: E402
from mathutils import Vector                # noqa: E402
import choreo                               # noqa: E402
import qa                                   # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FIGHT = argv[0] if argv else os.path.join(HERE, 'fights', 'test_duel.py')
OUT = argv[1] if len(argv) > 1 else '/root/mx3_review'
PASSES = max(3, int(argv[argv.index('--passes') + 1]) if '--passes' in argv else 3)
VIDEO = '--video' in argv
os.makedirs(OUT, exist_ok=True)


def load_fight(path):
    spec = importlib.util.spec_from_file_location('fight_mod', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def reset_engine():
    choreo._CACHE.clear()
    choreo.CAPS.clear()
    del choreo.FIGHT[:]


def stage():
    sc = bpy.context.scene
    bpy.ops.object.light_add(type='SUN')
    sun = bpy.context.object
    sun.data.energy = 4
    sun.rotation_euler = (0.8, 0.2, 0.6)
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
    bpy.ops.mesh.primitive_plane_add(size=60)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = 35
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 3
    sc.cycles.use_denoising = False
    return cam


def heads(fighters):
    return [F.arm.matrix_world @ F.arm.pose.bones[choreo.PRE + 'Head'].head for F in fighters]


def render_sheet(fighters, frames, path, cam):
    """Top, side and front views of each frame, one column per frame."""
    sc = bpy.context.scene
    sc.render.resolution_x = sc.render.resolution_y = 300
    tiles = []
    for fr in frames:
        sc.frame_set(fr)
        m = sum(heads(fighters), Vector()) / len(fighters)
        col = []
        for nm, off in (('top', Vector((0, 0.001, 3.2))), ('side', Vector((0, -2.6, 0.0))), ('front', Vector((-2.4, -0.6, 0.1)))):
            cam.location = m + off
            cam.rotation_euler = (m - cam.location).to_track_quat('-Z', 'Y').to_euler()
            fp = os.path.join(OUT, '_t_%s_%04d.png' % (nm, fr))
            sc.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            col.append(fp)
        tiles.append(col)
    if not tiles:
        return None
    # Blender's Python has no PIL: assemble the sheet with the system Python
    code = ('import sys,json;from PIL import Image;t=json.loads(sys.argv[1]);'
            's=Image.new("RGB",(300*len(t),900))\n'
            'for i,c in enumerate(t):\n for j,f in enumerate(c): s.paste(Image.open(f),(i*300,j*300))\n'
            's.save(sys.argv[2],quality=85)')
    subprocess.run(['/usr/local/bin/python3', '-c', code, json.dumps(tiles), path], check=False)
    for col in tiles:
        for fp in col:
            if os.path.exists(fp):
                os.remove(fp)
    return path if os.path.exists(path) else None


def worst_frames(rep, k=8):
    """Pick the most serious flagged frames (overlap > pop > slide > the rest), spread out in time."""
    weight = {'overlap': 5, 'pop': 4, 'facing': 3, 'floor': 3, 'knee': 3, 'slide': 2, 'float': 2}
    scored = []
    for r in rep:
        kind = r[2].split('-')[0]
        v = r[3][1] if isinstance(r[3], tuple) else r[3]
        scored.append((weight.get(kind, 1) * (1 + abs(float(v))), r[0]))
    scored.sort(reverse=True)
    out = []
    for _, fr in scored:
        if all(abs(fr - o) > 8 for o in out):
            out.append(fr)
        if len(out) >= k:
            break
    return sorted(out)


def plan(rep, fighters):
    """Turn knobs for the next pass from what this pass found. Returns a list of human-readable remedies."""
    T = choreo.TUNE
    done = []
    kinds = {}
    for r in rep:
        kinds.setdefault(r[2].split('-')[0], []).append(r)
    seen_pop = set()
    for r in kinds.get('pop', []):
        bone, mv = r[2][4:], (r[4] if len(r) > 4 else '')
        if (bone, mv) in seen_pop:
            continue
        seen_pop.add((bone, mv))
        if bone == 'hips':
            T['blend_min'][mv] = max(T['blend_min'].get(mv, 0.0), 0.3)
            done.append('longer blend into %s (hips jump)' % mv)
            continue
        key = (mv, bone)
        T['smooth'][key] = T['smooth'].get(key, 0.0) + 1.0
        T['blend_min'][mv] = max(T['blend_min'].get(mv, 0.0), 0.22)
        done.append('smooth %s in %s (+1 frame), blend >= 0.22 s' % (bone, mv))
    if kinds.get('overlap'):
        T['mesh_iters'] = min(6, T['mesh_iters'] + 1)
        T['mesh_margin'] = min(0.05, T['mesh_margin'] + 0.01)
        T['radius_scale'] = min(1.25, T['radius_scale'] + 0.05)
        done.append('more spacing: mesh passes %d, mesh margin %.3f, capsules x%.2f' % (
            T['mesh_iters'], T['mesh_margin'], T['radius_scale']))
    if kinds.get('slide'):
        T['step_at'] = max(0.08, T['step_at'] - 0.03)
        done.append('feet step sooner (%.2f m)' % T['step_at'])
        seen = set()
        for r in kinds['slide']:
            F = next((f for f in fighters if f.name == r[1]), None)
            mv = r[4] if len(r) > 4 else ''
            if (r[1], mv) in seen:
                continue
            seen.add((r[1], mv))
            if F is not None and not F.plant and mv:
                base = T['travel'].get(mv, choreo.TRAVEL.get(mv, 1.0))
                T['travel'][mv] = round(base * 0.8, 3)
                done.append('less root travel in %s for %s (no foot IK): x%.2f' % (mv, F.name, T['travel'][mv]))
    if kinds.get('floor'):
        T['ground_margin'] = min(0.04, T['ground_margin'] + 0.01)
        done.append('soles %.2f m higher' % T['ground_margin'])
    if kinds.get('float') and not kinds.get('floor'):
        T['ground_margin'] = max(0.0, T['ground_margin'] - 0.005)
        done.append('soles lower (floating feet)')
    for r in kinds.get('facing', []):
        mv = r[4] if len(r) > 4 else ''
        if mv and mv not in choreo.TRACK:
            choreo.TRACK = tuple(choreo.TRACK) + (mv,)
            done.append('%s now tracks the opponent' % mv)
    return sorted(set(done))


def video(fighters, t1, cam):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 640, 360
    d = os.path.join(OUT, 'frames')
    os.makedirs(d, exist_ok=True)
    cm = None
    for fr in range(1, int(t1 * 30) + 1):
        sc.frame_set(fr)
        hs = [F.arm.matrix_world @ F.arm.pose.bones[choreo.PRE + 'Hips'].head for F in fighters]
        m = sum(hs, Vector()) / len(hs)
        spread = max((a - b).length for a in hs for b in hs) if len(hs) > 1 else 1.0
        cm = m if cm is None else cm.lerp(m, 0.15)
        cam.location = cm + Vector((0, -(2.6 + max(1.6, spread) * 0.8), 0.55))
        cam.rotation_euler = (cm + Vector((0, 0, 0.25)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(d, 'f_%04d.png' % fr)
        bpy.ops.render.render(write_still=True)
    mp4 = os.path.join(OUT, 'fight.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', os.path.join(d, 'f_%04d.png'),
                    '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', mp4], check=False)
    return mp4


def main():
    mod = load_fight(FIGHT)
    if hasattr(mod, 'posed'):                                    # hand-posed anime fight: held drawings, its own checks
        import posed
        posed.run(mod.posed(), OUT, PASSES, stage, render_sheet)
        return
    log = []
    for k in range(1, PASSES + 1):
        reset_engine()
        spec = mod.build()
        fighters, t1 = spec['fighters'], spec['t1']
        choreo.solve(fighters, 0, t1, report=False, **spec.get('solve', {}))
        gaps = [round(st.get('mesh_gap', 9.0), 3) for F in fighters for st in F.strikes]     # real skin-to-skin
        level = min(3, k)
        rep = qa.check(fighters, 1, int(t1 * 30), mesh=True, mesh_every=2 if k < PASSES else 1, level=level)
        counts = {}
        for r in rep:
            key = r[2].split('-')[0]
            counts[key] = counts.get(key, 0) + 1
        bad_gaps = [g for g in gaps if g < -0.012 or g > 0.008]
        cam = stage()
        frames = worst_frames(rep)
        sheet = render_sheet(fighters, frames, os.path.join(OUT, 'pass%d_worst.jpg' % k), cam) if frames else None
        remedies = plan(rep, fighters) if k < PASSES else []
        design = [e for F in fighters for e in getattr(F, 'design_errors', [])]
        entry = dict(pass_=k, level=level, design_errors=design, issues=counts, total=len(rep), strike_gaps=gaps, bad_gaps=bad_gaps,
                     worst_frames=frames, sheet=sheet, remedies=remedies,
                     samples=[list(map(str, r)) for r in rep[:25]])
        log.append(entry)
        print('REVIEW pass %d (level %d): %d issues %s; strike gaps %s; design errors %d; remedies: %s' % (
            k, level, len(rep), counts, gaps, len(design), remedies), flush=True)
        if k == PASSES and VIDEO:
            entry['video'] = video(fighters, t1, cam)
    json.dump(dict(fight=FIGHT, tune=_tune_json(), passes=log), open(os.path.join(OUT, 'review.json'), 'w'), indent=1)
    with open(os.path.join(OUT, 'review.md'), 'w') as f:
        f.write('# Fight review: %s\n\n' % os.path.basename(FIGHT))
        for e in log:
            f.write('## Pass %d (strictness %d): %d issues\n' % (e['pass_'], e['level'], e['total']))
            f.write('- issues: %s\n- strike gaps (m): %s\n' % (e['issues'] or 'none', e['strike_gaps']))
            if e['design_errors']:
                f.write('- CHOREOGRAPHY ERRORS (change the fight, not the solver):\n' +
                        ''.join('  - %s\n' % d for d in e['design_errors']))
            if e['sheet']:
                f.write('- worst frames %s: `%s`\n' % (e['worst_frames'], os.path.basename(e['sheet'])))
            if e['remedies']:
                f.write('- remedies for the next pass:\n' + ''.join('  - %s\n' % r for r in e['remedies']))
            f.write('\n')
        f.write('Final knobs: `%s`\n' % json.dumps(_tune_json()))
    print('REVIEW done ->', OUT, flush=True)


def _tune_json():
    T = dict(choreo.TUNE)
    T['smooth'] = {'%s/%s' % k: v for k, v in T['smooth'].items()}
    return T


main()
