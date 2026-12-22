"""RELIC: the stone bust of Zach on a grey sweep (intro, hook 1, hook 2, inserts later). relic.py builds the bust.

Actions: light_rise (r1, the key comes up from black), glint (a hard light sweeps across), warm (the light turns
gold), erode (hook 2: cracks spread and the crystals grow), eroded (later shots hold the grown state), flare (the
crystals flare on "mine"), fade (the last shot fades to black).
"""
import math

import bpy
from mathutils import Vector

import wkit as K
import common as C
import edl
import relic

SET = 'relic'
ERODE0, ERODE1 = 1.0, 1.9          # spread of the damaged stone around each patch, before and after hook 2
GROW0, GROW1 = 1.0, 1.45           # crystal cluster scale


def centre_origin(o):
    me = o.data
    c = sum((v.co for v in me.vertices), Vector()) / max(1, len(me.vertices))
    for v in me.vertices:
        v.co -= c
    o.location = c


def crystal_glow(mat):
    """Add a keyed emission to the crystal material (for the flare)."""
    b = mat.node_tree.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value = (0.75, 0.88, 1.0, 1)
    b.inputs['Emission Strength'].default_value = 0.0
    return b.inputs['Emission Strength']


def _verts(o):
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg)
    me = e.to_mesh()
    pts = [e.matrix_world @ v.co for v in me.vertices]
    e.to_mesh_clear()
    return pts


def centroid(o):
    if o.type != 'MESH':
        return o.matrix_world.translation.copy()
    pts = _verts(o)
    return sum(pts, Vector()) / max(1, len(pts))


def nearest_vert(o, p):
    return min(_verts(o), key=lambda v: (v - p).length)


def bust_points(b):
    bpy.context.view_layer.update()
    rig = b['rig']
    head = rig.matrix_world @ rig.pose.bones['Bip01 Head'].head
    P = {}
    P['bust_face'] = Vector((0, -0.09, 1.66))
    P['bust_lips'] = Vector((0, -0.112, 1.60))
    P['bust_chip'] = centroid(b['chip'])
    P['bust_pendant'] = centroid(b['pendant']) + Vector((0, 0, 0.005))
    P['bust_chain'] = nearest_vert(b['chain'], Vector((0.07, -0.13, 1.46)))
    P['bust_chain1'] = nearest_vert(b['chain'], Vector((-0.07, -0.13, 1.46)))
    P['bust_cheek'] = next(e for e, r in b['spots'] if e.name.endswith('cheek')).location.copy()
    P['bust_shoulder'] = next(e for e, r in b['spots'] if e.name.endswith('shoulder')).location.copy()
    cams = {
        'r_ews': ((0.0, -3.3, 1.55), (0.0, -2.5, 1.6)),
        'r_lips': ((0.12, -0.42, 1.61), (-0.10, -0.42, 1.60)),
        'r_chip': ((-0.36, -0.42, 1.74), (-0.28, -0.33, 1.72)),
        'r_chain': ((0.16, -0.58, 1.50), (0.10, -0.50, 1.42)),
        'r_prof': ((-0.95, -0.10, 1.68), (-0.88, -0.38, 1.68)),
        'r_tq': ((0.62, -0.80, 1.45), (0.50, -0.70, 1.52)),
        'r_cheek': ((0.32, -0.40, 1.64), (0.25, -0.33, 1.62)),
        'r_low': ((0.32, -1.25, 1.08), (0.22, -1.0, 1.16)),
        'r_links': ((0.20, -0.36, 1.47), (-0.18, -0.36, 1.49)),
        'r_front': ((0.0, -1.45, 1.70), (0.0, -1.12, 1.70)),
        'r_temple': ((-0.26, -0.26, 1.73), (-0.21, -0.21, 1.71)),
        'r_back': ((0.75, 0.62, 1.78), (0.58, 0.78, 1.72)),
        'r_pull': ((0.0, -1.5, 1.62), (0.0, -2.7, 1.55)),
        'r_arc': ((0.75, -0.85, 1.66), (-0.75, -0.85, 1.66)),
        'r_sh': ((0.48, -0.32, 1.50), (0.44, -0.22, 1.56)),
        'r_wide': ((0.65, -2.5, 1.30), (0.42, -2.25, 1.36)),
    }
    for k, (p0, p1) in cams.items():
        P[k + '0'], P[k + '1'] = Vector(p0), Vector(p1)
    return P


def build():
    sc = bpy.context.scene
    b = relic.build(erode_amount=ERODE0)
    cyc, lights = relic.studio()
    for o in b['crystals']:
        centre_origin(o)
    C.PROPS['bust'] = ((0, 0, 0), 180)
    cine_eye = 1.69
    import cine
    cine.EYES['bust'] = cine_eye
    glow = crystal_glow(bpy.data.materials['relic_crystal'])
    erode = b['stone'].node_tree.nodes['erode'].outputs[0]
    top = bpy.data.objects['relic_top']
    # a hard sweep light for glints
    sw = bpy.data.lights.new('relic_sweep', 'SPOT')
    sw.energy, sw.spot_size, sw.spot_blend, sw.shadow_soft_size = 0.0, math.radians(14), 0.8, 0.02
    swo = C.link(bpy.data.objects.new('relic_sweep', sw))
    base = {o.name: o.data.energy for o in lights}
    warm = (1.0, 0.78, 0.5)
    shots = edl.shots_of(SET)
    hook2 = [s for s in shots if 'erode' in s['act']]
    hf0, hf1 = (hook2[0]['f0'], hook2[-1]['f1']) if hook2 else (0, 1)
    for s in shots:
        f0, f1, act = s['f0'], s['f1'], s['act']
        grown = 'eroded' in act or s['beat'] > 190
        # erosion and growth
        if 'erode' in act:
            for f in (f0, f1):
                u = (f - hf0) / max(1, hf1 - hf0)
                erode.default_value = ERODE0 + (ERODE1 - ERODE0) * u
                erode.keyframe_insert('default_value', frame=f)
                for o in b['crystals']:
                    o.scale = (GROW0 + (GROW1 - GROW0) * u,) * 3
                    o.keyframe_insert('scale', frame=f)
        else:
            erode.default_value = ERODE1 if grown else ERODE0
            erode.keyframe_insert('default_value', frame=f0)
            for o in b['crystals']:
                o.scale = ((GROW1 if grown else GROW0),) * 3
                o.keyframe_insert('scale', frame=f0)
        # light levels and colour
        for o in lights:
            e0 = base[o.name]
            col = warm if ('warm' in act or s['beat'] >= 168 and s['beat'] < 192) else (1.0, 0.99, 0.97)
            if o is top or o.name == 'relic_back':
                o.data.color = col
                o.data.keyframe_insert('color', frame=f0)
            if 'light_rise' in act:
                for f, k in ((f0, 0.0), (f0 + (f1 - f0) // 2, 0.5), (f1, 1.0)):
                    o.data.energy = e0 * k
                    o.data.keyframe_insert('energy', frame=f)
            elif 'fade' in act:
                for f, k in ((f0, 1.0), (f1, 0.0)):
                    o.data.energy = e0 * k
                    o.data.keyframe_insert('energy', frame=f)
            else:
                o.data.energy = e0
                o.data.keyframe_insert('energy', frame=f0)
        # glint: a spot sweeps over the face
        if 'glint' in act or 'flare' in act:
            for f, x in ((f0, -1.2), (f1, 1.2)):
                swo.location = (x, -1.6, 2.2)
                swo.rotation_euler = (Vector((0, -0.05, 1.62)) - Vector((x, -1.6, 2.2))).to_track_quat('-Z', 'Y').to_euler()
                swo.keyframe_insert('location', frame=f)
                swo.keyframe_insert('rotation_euler', frame=f)
            sw.energy = 420.0
        else:
            sw.energy = 0.0
        sw.keyframe_insert('energy', frame=f0)
        # flare: the crystals light up on the beat of "mine" and decay
        glow.default_value = 0.0
        glow.keyframe_insert('default_value', frame=f0)
        if 'flare' in act or 'glint' in act:
            fb = edl.frame_of(edl.B(s['beat'] + (4 if 'flare' in act else 2)))
            for f, v in ((fb - 1, 0.0), (fb, 6.0), (fb + 10, 0.6), (f1, 0.0)):
                if f0 <= f <= f1:
                    glow.default_value = v
                    glow.keyframe_insert('default_value', frame=f)
    # inside a shot keys ramp linearly; the last key of a shot holds until the next shot
    ends = {}
    for s_ in shots:
        ends[s_['f0']] = s_['f1']
    for idb in [b['stone'].node_tree, bpy.data.materials['relic_crystal'].node_tree, sw, swo] + [o.data for o in lights] + b['crystals']:
        ad = idb.animation_data
        if not (ad and ad.action):
            continue
        for fc in ad.action.fcurves:
            ks = sorted(fc.keyframe_points, key=lambda k: k.co[0])
            for i, k in enumerate(ks):
                f = int(round(k.co[0]))
                shot = next((s_ for s_ in shots if s_['f0'] <= f <= s_['f1']), None)
                nxt = ks[i + 1].co[0] if i + 1 < len(ks) else None
                same = shot is not None and nxt is not None and nxt <= shot['f1']
                k.interpolation = 'LINEAR' if same else 'CONSTANT'
    P = bust_points(b)
    return dict(actors={}, points=lambda s: P, shake=0.0)
