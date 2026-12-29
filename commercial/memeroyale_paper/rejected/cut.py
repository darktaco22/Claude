"""The engine of the paper episode (rules: STYLE.md). Flat sheets, no lamps: every sheet is its own colour and carries its own hard shadow card. Poses, mouths and brows are swapped, never eased."""
import math
import os
import sys
import bpy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paper import ANTON, JP, blob, box, ell, grain, joint, lin, link, star      # noqa: F401  (shapes and the baked paper)
MAT, FONT, N = {}, {}, [0]
MARKER = '/home/user/Claude/commercial/memeroyale_song/video/fonts/Anton-Regular.ttf'
R = math.radians


def mat(h, a=1.0, g=.10):
    """A sheet of coloured paper: colour x grain, no light on it. a < 1: a shadow or a glass."""
    if (h, a, g) in MAT:
        return MAT[h, a, g]
    m = bpy.data.materials.new(h)
    m.use_nodes = True
    T, L = m.node_tree.nodes, m.node_tree.links
    T.clear()
    out, em = T.new('ShaderNodeOutputMaterial'), T.new('ShaderNodeEmission')
    em.inputs[0].default_value = lin(h)
    if a < 1:
        mx, tr = T.new('ShaderNodeMixShader'), T.new('ShaderNodeBsdfTransparent')
        mx.inputs[0].default_value = a
        L.new(tr.outputs[0], mx.inputs[1])
        L.new(em.outputs[0], mx.inputs[2])
        L.new(mx.outputs[0], out.inputs[0])
    else:
        co, mp, im, ch, r, mu = (T.new('ShaderNode' + k) for k in ('TexCoord', 'VectorMath', 'TexImage', 'SeparateColor', 'MapRange', 'VectorMath'))
        q = np.random.default_rng(int(h, 16))
        mp.operation, mu.operation = 'MULTIPLY_ADD', 'SCALE'
        mp.inputs[1].default_value, mp.inputs[2].default_value = (.22, .22, 0), (q.uniform(), q.uniform(), 0)
        L.new(co.outputs['Object'], mp.inputs[0])
        im.image = grain()
        L.new(mp.outputs[0], im.inputs['Vector'])
        L.new(im.outputs[0], ch.inputs[0])
        r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = 1 - g * 2.1, 1 + g * 1.5
        ad = T.new('ShaderNodeMix')                              # little cloud, more fibre
        ad.inputs[0].default_value = .68
        L.new(ch.outputs[0], ad.inputs[2])
        L.new(ch.outputs[1], ad.inputs[3])
        L.new(ad.outputs[0], r.inputs['Value'])
        mu.inputs[0].default_value = lin(h)[:3]
        L.new(r.outputs[0], mu.inputs['Scale'])
        L.new(mu.outputs[0], em.inputs[0])
        L.new(em.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = 'NONE'
    MAT[h, a, g] = m
    return m


def sheet(j, pts, h, z=None, sh=.030, a=1.0):
    """One sheet on a joint. Later sheets lie on top. sh: how far its shadow falls (0: none)."""
    N[0] += 1
    z = (z or 0) + N[0] * 1e-4
    o = []
    for k in ((0, 1) if sh else (1,)):
        c = bpy.data.curves.new('c', 'CURVE')
        c.dimensions, c.fill_mode = '2D', 'BOTH'
        rings = pts if isinstance(pts, tuple) else (pts,)       # (outline, hole, ...)
        for P in rings:
            s = c.splines.new('POLY')
            s.points.add(len(P) - 1)
            for q, (x, y) in zip(s.points, P):
                q.co = (x, y, 0, 1)
            s.use_cyclic_u = True
        c.materials.append(mat(h, a) if k else mat('0a0814', .34))
        o.append(link(bpy.data.objects.new('c', c), j, (0, 0, z) if k else (sh, -sh * 1.25, z - 5e-5)))
    return o


def word(j, s, x, y, size, h, z=None, font=ANTON, sh=.02, align='CENTER', a=1.0):
    N[0] += 1
    z = (z or 0) + N[0] * 1e-4
    o = []
    for k in ((0, 1) if sh else (1,)):
        c = bpy.data.curves.new('t', 'FONT')
        c.body, c.size, c.align_x, c.align_y = s, size, align, 'CENTER'
        FONT.setdefault(font, bpy.data.fonts.load(font, check_existing=True))
        c.font = FONT[font]
        c.materials.append(mat(h, a) if k else mat('0a0814', .34))
        o.append(link(bpy.data.objects.new('t', c), j, (x, y, z) if k else (x + sh, y - sh * 1.25, z - 5e-5)))
    return o


def show(objs, on):
    for o in objs:
        o.hide_render = not on


def tree(o):
    return [o] + [q for c in o.children for q in tree(c)]


rbox = lambda x0, y0, x1, y1, r=.1: np.vstack([ell(cx, cy, r, r, 0, a, a + 90, 8) for cx, cy, a in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270))])
arc = lambda x, y, w, d, t=.05: np.r_[[(x + u * w, y + d * (1 - u * u)) for u in np.linspace(-1, 1, 15)], [(x + u * w, y + d * (1 - u * u) - t) for u in np.linspace(1, -1, 15)]]     # a bent strip


# ------------------------------------------------------------ puppets: feet at (0, 0)
class Doll:
    """root > body (torso, feet) , arms , head > face (moves sideways to look) > eyes, brows, mouths"""

    def __init__(s, neck, face=(0, 0)):
        s.root = joint(None)
        s.body = joint(s.root, (0, 0, .0))
        s.head = joint(s.root, (0, neck, .30))
        s.face = joint(s.head, (*face, .10))
        s.f0, s.neck = face, neck
        s.arms, s.mouths, s.lids, s.pup, s.brow, s.legs = [], {}, [], [], [], {}

    def arm(s, sx, sy, sleeve, skin, ln=.72, w=.34):
        for q in (-1, 1):
            j = joint(s.root, (q * sx, sy, .20))
            sheet(j, ell(0, -ln - .06, w * .52, w * .50), skin)
            sheet(j, [(-w * .42, .06), (w * .42, .06), (w * .52, -ln), (-w * .52, -ln)], sleeve)
            s.arms.append(j)

    def eyes(s, xs, y, rx, ry, pr, skin, white='fbfaf2', pc='14121a', half=0, tilt=0):
        for x in xs:
            sheet(s.face, ell(x, y, rx, ry, tilt * np.sign(x)), white, sh=.018)
            p = joint(s.face, (x, y, .03))
            sheet(p, ell(0, 0, pr, pr * 1.08), pc, sh=0)
            s.pup.append(p)
            s.lids.append(sheet(s.face, ell(x, y, rx + .02, ry + .02, tilt * np.sign(x)), skin, .05, sh=0) + sheet(s.face, arc(x, y - ry * .35, rx * .85, -.05, .035), '2a1c1c', .05, sh=0))
            if half:                                            # a heavy lid: the top of the eye, cut straight
                e = ell(x, y, rx + .025, ry + .025, tilt * np.sign(x))
                sheet(s.face, e[e[:, 1] > y + ry * half], skin, .045, sh=.015)

    def brows(s, xs, y, w, h, c):
        for x in xs:
            j = joint(s.face, (x, y, .06))
            sheet(j, rbox(-w, -h, w, h, h * .9), c, sh=.012)
            s.brow.append((j, x, y))

    def mouth(s, x, y, w, lip=None, line='3a1418', t=.045):
        m, f = s.mouths, s.face
        L = lambda p, k=1.0: sheet(f, p, lip, .02, sh=.015) if lip else []
        g = .085
        m['shut'] = (sheet(f, rbox(x - w * 1.15, y - g, x + w * 1.15, y + g, g * .95), lip, .02, sh=.015) if lip else []) + sheet(f, rbox(x - w * (1.05 if lip else .8), y - t / 2, x + w * (1.05 if lip else .8), y + t / 2, t * .45), line, .025, sh=0)
        for k, a, b, dy in (('mid', .62, .11, -.02), ('open', .85, .27, -.10), ('ee', .98, .13, -.02), ('oo', .36, .19, -.04)):
            o = L(ell(x, y + dy, w * a + g * 1.2, b + g))
            o += sheet(f, ell(x, y + dy, w * a, b), '4a0f18', .025, sh=0)
            if k == 'open':
                o += sheet(f, ell(x, y + dy - b * .62, w * a * .55, b * .34), 'd9576a', .03, sh=0)
                o += sheet(f, np.r_[ell(x, y + dy, w * a * .93, b * .93, 0, 32, 148)], 'fbfaf2', .031, sh=0)
            if k == 'ee':
                o += sheet(f, ell(x, y + dy + .01, w * a * .90, b * .62), 'fbfaf2', .03, sh=0)
            m[k] = o

    # ---- state -> drawing
    def pose(s, st, d):
        """st: x y dir mood arms(l, r) mouth blink nod rock hide scale rot z. d: number of the drawing."""
        on = not st.get('hide', False)
        for o in s.all if hasattr(s, 'all') else []:
            o.hide_render = not on
        if not on:
            return
        k = st.get('scale', 1)
        s.root.location = (st['x'], st['y'], st.get('z', 1))
        s.root.scale = (k * (-1 if st.get('flip') else 1), k, 1)
        s.root.rotation_euler[2] = R(st.get('rot', 0))
        q = st.get('dir', 0)
        q = -q if st.get('flip') else q
        s.face.location = (s.f0[0] + q * s.turn, s.f0[1] + st.get('nody', 0), .10)
        for p, (x, y) in zip(s.pup, s.p0):
            p.location = (x + q * s.look, y + st.get('lookup', 0) * s.look, .03)
            p.scale = (.62, .62, 1) if st.get('mood') == 'shock' else (1, 1, 1)
        s.head.location = (0, s.neck + .05 * st.get('nod', 0), .30)
        s.head.rotation_euler[2] = R(st.get('tilt', 0))
        a, dy = dict(n=(0, 0), angry=(-20, -.05), sad=(18, .03), shock=(4, .13), up=(6, .09), flat=(0, -.05)).get(st.get('mood', 'n'), (0, 0))
        for i, (j, x, y) in enumerate(s.brow):
            j.location = (x, y + dy, .06)
            j.rotation_euler[2] = R(a * (1 if i == 0 else -1))
        for i, j in enumerate(s.arms):
            v = st.get('arms', (6, 6))[i]
            j.rotation_euler[2] = R(v if i else -v)
            j.location[2] = .20 if v < 118 else -.02              # raised arms go behind the head, never over a face
        if hasattr(s, 'bat'):                                    # held upright whatever the arm does
            s.bat.rotation_euler[2] = R(st.get('arms', (6, 6))[0] + 24)
        for k_, o in s.mouths.items():
            show(o, st.get('mouth', 'shut') == k_)
        for o in s.lids:
            show(o, st.get('blink', 0))
        for k_, o in s.legs.items():
            show(o, (k_ == 'peg') == bool(st.get('peg')) if k_ in ('peg', 'leg') else True)

    def done(s, turn=.16, look=.06):
        s.turn, s.look, s.p0 = turn, look, [tuple(p.location[:2]) for p in s.pup]
        s.all = [o for o in tree(s.root) if o.type != 'EMPTY']
        return s


def setup(res=None, spp=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    c = sc.cycles
    c.device, c.samples, c.use_denoising, c.max_bounces, c.transparent_max_bounces = 'CPU', int(spp or os.environ.get('SPP', 6)), False, 0, 16
    c.use_adaptive_sampling = False
    c.pixel_filter_type = 'BLACKMAN_HARRIS'
    c.filter_width = 1.4
    sc.render.resolution_x, sc.render.resolution_y = [int(v) for v in (res or os.environ.get('RES', '1920x1080')).split('x')]
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.compression = 15
    cam = link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam')), None, (0, 0, 60))
    cam.data.type, cam.data.ortho_scale, cam.data.clip_end = 'ORTHO', 16, 200
    sc.camera = cam
    return sc, cam


def snap(sc, cam, p, x=0, y=0, w=16):
    cam.location, cam.data.ortho_scale = (x, y, 60), w
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
