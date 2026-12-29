"""Cut-paper look: the Meme Royale memes as paper puppets, animated on threes like stop motion. Real sheets, real shadows (Blender, Cycles).
blender -b --factory-startup --python-use-system-env -P paper.py -- OUTDIR [f0 f1 step]     PART=i/n shares the frames; finished frames are skipped."""
import math
import os
import sys
import wave
import bpy
import numpy as np
from mathutils import Vector
VO = os.environ.get('VO', '/root/ep1/vo')
FPS, HOLD = 24, 3
ANTON = '/home/user/Claude/commercial/memeroyale_song/video/fonts/Anton-Regular.ttf'
JP = os.environ.get('JP', '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
MAT, FONT, COUNT = {}, {}, [0]


# ------------------------------------------------------------ paper
def lin(h):
    c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255
    return tuple(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)) + (1,)


def grain(N=2048):
    """One tile of paper, made once: R brightness (blotches + fibres), G height. A picture is many times faster to render than noise nodes."""
    if 'grain' in bpy.data.images:
        return bpy.data.images['grain']
    g = np.random.default_rng(1)
    f = np.hypot(np.fft.fftfreq(N)[:, None], np.fft.fftfreq(N)[None]) * N      # cycles a tile (a tile is 4 units wide)
    W = np.fft.fft2(g.normal(size=(N, N)))
    band = lambda lo, hi, p: (lambda x: x / x.std())(np.fft.ifft2(W * np.where((f > lo) & (f < hi), np.maximum(f, 1) ** -p, 0)).real)
    fib = np.zeros((N, N))
    for a in np.radians((12, 71, 128, 160)):                    # fibres: noise drawn out along a few directions
        u, v = np.fft.fftfreq(N)[None] * N, np.fft.fftfreq(N)[:, None] * N
        q = np.fft.ifft2(np.fft.fft2(g.normal(size=(N, N))) * np.exp(-((u * math.cos(a) + v * math.sin(a)) / 28) ** 2 - ((-u * math.sin(a) + v * math.cos(a)) / 190) ** 2)).real
        fib += np.maximum(0, q / q.std() - .9)
    fib /= fib.std()
    r, h = band(2, 24, 1.2) * .5 + band(60, 500, .6) * .35 + fib * .35, band(30, 500, 1.0) * .8 + fib * .5
    px = np.ones((N, N, 4), np.float32)
    px[..., 0], px[..., 1], px[..., 2] = np.clip(.5 + r / 5, 0, 1), np.clip(.5 + h / 7, 0, 1), 0
    im = bpy.data.images.new('grain', N, N, float_buffer=True, is_data=True)
    im.pixels.foreach_set(px.ravel())
    im.pack()
    return im


def paper(h, glow=0):
    """Construction paper: fibres, blotches, a rough surface that catches the lamp."""
    if (h, glow) in MAT:
        return MAT[h, glow]
    m = bpy.data.materials.new(h)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N['Principled BSDF']
    b.inputs['Roughness'].default_value = 1
    b.inputs['Specular IOR Level'].default_value = .08
    co = N.new('ShaderNodeNewGeometry')
    mp = N.new('ShaderNodeVectorMath')                         # every colour gets its own part of the sheet
    mp.operation, g = 'MULTIPLY_ADD', np.random.default_rng(int(h, 16))
    mp.inputs[1].default_value, mp.inputs[2].default_value = (.25, .25, 0), (g.uniform(), g.uniform(), 0)
    L.new(co.outputs['Position'], mp.inputs[0])
    im = N.new('ShaderNodeTexImage')
    im.image = grain()
    L.new(mp.outputs[0], im.inputs['Vector'])
    ch = N.new('ShaderNodeSeparateColor')
    L.new(im.outputs['Color'], ch.inputs[0])
    r = N.new('ShaderNodeMapRange')
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = 0, 1
    r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = .80, 1.12
    L.new(ch.outputs[0], r.inputs['Value'])
    hs = N.new('ShaderNodeHueSaturation')
    hs.inputs['Color'].default_value = lin(h)
    L.new(r.outputs[0], hs.inputs['Value'])
    L.new(hs.outputs[0], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = .55, .012
    L.new(ch.outputs[1], bp.inputs['Height'])
    L.new(bp.outputs[0], b.inputs['Normal'])
    if glow:
        L.new(hs.outputs[0], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = glow
    m.cycles.emission_sampling = 'NONE'
    MAT[h, glow] = m
    return m


def link(o, parent=None, at=(0, 0, 0)):
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    o.location = at
    return o


def joint(parent=None, at=(0, 0, 0)):
    return link(bpy.data.objects.new('j', None), parent, at)


def cut(parent, pts, h, z=0, snip=.10, glow=0, thick=.007):
    """A sheet cut with scissors: the outline becomes short straight snips of uneven length."""
    COUNT[0] += 1
    g = np.random.default_rng(COUNT[0])
    P = np.array(pts, float)
    d = np.r_[0, np.cumsum(np.hypot(*(np.roll(P, -1, 0) - P).T))]
    Q, s = np.vstack([P, P[:1]]), 0
    snip = min(snip, d[-1] / 24)                               # small pieces are cut with more care
    z += COUNT[0] % 60 * 5e-5                                  # never two sheets in one plane
    keep = [d[i] for i in range(len(P)) if corner(P, i)]        # true corners stay corners
    at = []
    while s < d[-1] - snip * .4:
        at.append(s)
        s += snip * g.uniform(.6, 1.6)
    at = sorted(set(at + keep))
    c = bpy.data.curves.new('cut', 'CURVE')
    c.dimensions, c.fill_mode, c.extrude, c.bevel_depth = '2D', 'BOTH', thick, .003
    sp = c.splines.new('POLY')
    sp.points.add(len(at) - 1)
    for p, a in zip(sp.points, at):
        x, y = np.interp(a, d, Q[:, 0]), np.interp(a, d, Q[:, 1])
        k = 0 if a in keep else min(.006, d[-1] * .002)
        p.co = (x + g.normal() * k, y + g.normal() * k, 0, 1)
    sp.use_cyclic_u = True
    c.materials.append(paper(h, glow))
    return link(bpy.data.objects.new('cut', c), parent, (0, 0, z))


def corner(P, i):
    a, b = P[i] - P[i - 1], P[(i + 1) % len(P)] - P[i]
    n = np.hypot(*a) * np.hypot(*b)
    return n > 1e-9 and (a @ b) / n < .80


def ell(cx, cy, rx, ry, rot=0, a0=0, a1=360, n=72):
    t = np.radians(np.linspace(a0, a1, n, endpoint=a1 - a0 < 360))
    x, y = np.cos(t) * rx, np.sin(t) * ry
    r = math.radians(rot)
    return np.c_[cx + x * math.cos(r) - y * math.sin(r), cy + x * math.sin(r) + y * math.cos(r)]


def box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def blob(*P, n=10):
    """A closed soft curve through the points."""
    P = np.array(P, float)
    o = []
    for i in range(len(P)):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % len(P)], P[(i + 2) % len(P)]
        for u in np.arange(n) / n:
            o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(o)


def star(x, y, r, n=5, k=.45):
    return [(x + math.sin(i * math.pi / n) * r * (k if i % 2 else 1), y + math.cos(i * math.pi / n) * r * (k if i % 2 else 1)) for i in range(2 * n)]


def text(parent, s, x, y, z, size, h, font=ANTON, thick=.006, border=None):
    for q, col, dz in ((border, 'ffffff', -.022), (0, h, 0)):
        if q is None:
            continue
        c = bpy.data.curves.new('t', 'FONT')
        c.body, c.size, c.align_x, c.align_y, c.extrude, c.offset = s, size, 'CENTER', 'CENTER', thick, q
        FONT.setdefault(font, bpy.data.fonts.load(font, check_existing=True))
        c.font = FONT[font]
        c.materials.append(paper(col if q else h))
        o = link(bpy.data.objects.new('t', c), parent, (x, y, z + dz))
    return o


# ------------------------------------------------------------ puppets. Feet at (0, 0), layers a few hundredths apart so that every sheet throws a shadow.
# Order: body < arms < head. Nothing of a body may lie over a face, its own or a neighbour's.
class Puppet:
    def __init__(s, at, scale=1):
        s.root = joint(None, at)
        s.root.scale = (scale,) * 3
        s.at, s.mouths, s.lids, s.say = at, {}, [], None
        s.body = joint(s.root)

    def mouth(s, **kw):
        for k, objs in kw.items():
            s.mouths[k] = objs

    def set(s, mouth, blink=0):
        for k, objs in s.mouths.items():
            for o in objs:
                o.hide_render = k != mouth
        for o in s.lids:
            o.hide_render = not blink


def hand(j, x, y, h, z=.05):
    return [cut(j, ell(x, y, .21, .19), h, z), cut(j, ell(x + .15, y + .1, .10, .07, 40), h, z + .005)]


def pepe(at, scale=1):
    s = Puppet(at, scale)
    G, D, V, O, W = '5aa63c', '3f7d2b', '4a3aa6', 'e8b23a', 'f4f1e6'
    for x in (-.42, .42):
        cut(s.root, blob((x - .36, 0), (x + .38, 0), (x + .30, .22), (x - .22, .24)), G, .02)
    b = s.body
    cut(b, [(-.62, 1.95), (.62, 1.95), (1.02, .16), (-1.02, .16)], V, .05)
    cut(b, [(-1.0, .30), (1.0, .30), (1.03, .14), (-1.03, .14)], O, .062)
    cut(b, box(-.05, .22, .05, 1.9), O, .066)
    cut(b, [(-.76, 1.12), (.76, 1.12), (.81, .94), (-.81, .94)], '7a4a26', .074)
    cut(b, ell(0, 1.03, .15, .14), O, .088)
    s.armL, s.armR = joint(b, (-.55, 1.80, .10)), joint(b, (.55, 1.80, .10))
    for j, q in ((s.armL, -1), (s.armR, 1)):
        hand(j, q * .42, -.98, G)
        cut(j, [(-.17, .10), (.17, .10), (q * .42 + .25, -.85), (q * .42 - .25, -.85)], V, .07)
        cut(j, [(q * .42 - .26, -.80), (q * .42 + .26, -.80), (q * .42 + .27, -.93), (q * .42 - .27, -.93)], O, .08)
    h = s.head = joint(b, (0, 1.85, .25))
    cut(h, blob((-1.16, .58), (-1.05, .16), (-.5, -.10), (.4, -.12), (1.06, .10), (1.22, .55), (1.05, 1.1), (.3, 1.34), (-.7, 1.28), (-1.08, 1.0)), G)
    cut(h, blob((-.62, .82), (-.62, 1.28), (0, 1.42), (.16, 1.0), (0, .74)), G, .014)
    cut(h, blob((.28, .82), (.30, 1.30), (.86, 1.40), (1.18, 1.05), (1.0, .72)), G, .014)
    for x, w in ((-.28, .42), (.68, .40)):
        cut(h, ell(x, .93, w, .24), W, .030)
        cut(h, ell(x + .08, .90, .16, .18), '1c1a20', .042)
        cut(h, ell(x + .14, .96, .045, .05), 'ffffff', .050, .05)
        cut(h, np.r_[ell(x, .94, w + .05, .32, 0, 0, 180), [(x - w - .02, .93)]], D, .060)         # the tired lid
        s.lids.append(cut(h, ell(x, .93, w + .03, .27), D, .066))
        cut(h, np.r_[ell(x, .72, w * .8, .06)], D, .024)
    L_, R_ = 'b8492f', '7e2a1c'
    lip = lambda dy, z: cut(h, blob((-.86, .36 + dy), (-.2, .44 + dy), (.4, .42 + dy), (1.08, .40 + dy), (1.10, .26 + dy), (.3, .22 + dy), (-.3, .22 + dy), (-.84, .24 + dy)), L_, z)
    s.mouth(shut=[lip(-.02, .04), cut(h, blob((-.80, .29), (.1, .32), (1.02, .32), (1.02, .29), (.1, .275), (-.8, .265)), R_, .052)],
            half=[cut(h, blob((-.84, .30), (.1, .46), (1.06, .34), (.2, .04)), '3a1216', .036), lip(.05, .05), cut(h, blob((-.78, .20), (.1, .05), (1.0, .22), (1.0, .10), (.2, -.10), (-.7, .08)), L_, .052)],
            open=[cut(h, blob((-.80, .30), (.1, .50), (1.02, .34), (.86, -.12), (.1, -.28), (-.66, -.10)), '3a1216', .036), cut(h, blob((-.35, -.08), (.15, .06), (.62, -.08), (.15, -.22)), 'd8566a', .044),
                  lip(.10, .055), cut(h, blob((-.78, .06), (-.3, -.12), (.15, -.18), (.7, -.12), (1.0, .08), (.95, -.14), (.15, -.38), (-.72, -.14)), L_, .057)])
    t = s.hat = joint(h, (0, 1.16, .09))
    cut(t, blob((-.92, .02), (-.80, .85), (-.52, 1.55), (-.30, 1.92), (.24, 2.10), (.62, 1.82), (.22, 1.70), (.52, 1.0), (.98, .02)), V)
    cut(t, [(-.90, .10), (.96, .10), (.88, .36), (-.85, .36)], O, .016)
    cut(t, star(-.02, .84, .30), 'f4c63c', .018)
    cut(t, blob((-1.72, .02), (-1.0, .20), (0, .14), (1.0, .20), (1.80, .04), (1.0, -.14), (0, -.12), (-1.0, -.13)), V, .034)
    return s


def apu(at, scale=.80):
    s = Puppet(at, scale)
    G, D, W, O, M = '8ed13e', '66a527', 'f3d9d2', 'e3a52e', 'a83ab0'
    cut(s.root, [(-.85, 1.9), (.85, 1.9), (1.25, .12), (-1.25, .12)], M, -.02)
    for x in (-.40, .40):
        cut(s.root, blob((x - .34, 0), (x + .36, 0), (x + .28, .24), (x - .22, .26)), G, .02)
    b = s.body
    cut(b, [(-.60, 1.9), (.60, 1.9), (.92, .18), (-.92, .18)], W, .05)
    cut(b, [(-.22, 1.9), (.22, 1.9), (.30, .18), (-.30, .18)], M, .06)
    cut(b, [(-.93, .34), (.93, .34), (.95, .15), (-.95, .15)], O, .07)
    cut(b, [(-.72, 1.02), (.72, 1.02), (.76, .84), (-.76, .84)], O, .072)
    cut(b, star(0, 1.50, .27, 4, .5), O, .084)
    s.armL, s.armR = joint(b, (-.52, 1.72, .10)), joint(b, (.52, 1.72, .10))
    for j, q in ((s.armL, -1), (s.armR, 1)):
        hand(j, q * .40, -.90, G)
        cut(j, [(-.17, .10), (.17, .10), (q * .40 + .25, -.78), (q * .40 - .25, -.78)], W, .07)
        cut(j, [(q * .40 - .26, -.72), (q * .40 + .26, -.72), (q * .40 + .27, -.85), (q * .40 - .27, -.85)], O, .08)
    h = s.head = joint(b, (0, 1.75, .25))
    cut(h, blob((-1.18, .60), (-1.0, .10), (-.4, -.12), (.4, -.12), (1.02, .10), (1.20, .60), (1.10, 1.25), (.55, 1.62), (0, 1.46), (-.5, 1.62), (-1.08, 1.28)), G)
    for x in (-.48, .50):
        cut(h, ell(x, .98, .43, .47), 'ffffff', .020)
        cut(h, ell(x + .07, .94, .27, .32), '4a2616', .032)
        cut(h, ell(x + .16, 1.07, .10, .12), 'ffffff', .042, .08)
        cut(h, ell(x - .02, .80, .055, .06), 'ffffff', .042, .08)
        s.lids.append(cut(h, ell(x, .98, .46, .50), D, .055))
        cut(h, ell(x * 1.72, .44, .19, .10), 'f0966a', .018)
        cut(h, blob((x - .3, 1.62), (x, 1.76), (x + .3, 1.64), (x, 1.69)), '3f7d2b', .024)
    s.mouth(shut=[cut(h, blob((-.30, .32), (0, .22), (.34, .33), (0, .15)), 'b8492f', .03)],
            half=[cut(h, blob((-.32, .36), (.02, .40), (.36, .37), (.20, .10), (-.16, .10)), '3a1216', .03), cut(h, ell(.02, .16, .15, .07), 'd8566a', .038)],
            open=[cut(h, blob((-.44, .44), (.02, .48), (.48, .45), (.34, -.02), (.02, -.12), (-.30, -.02)), '3a1216', .03), cut(h, ell(.02, .02, .24, .12), 'd8566a', .038)])
    for q in (-1, 1):                                          # gold laurel
        for i in range(5):
            a = math.radians(28 + i * 26)
            cut(h, ell(q * (.30 + math.cos(a) * .95), .92 + math.sin(a) * .88, .25, .10, q * (math.degrees(a) + 62)), O, .045 + .004 * (i % 2))
    return s


def chill(at, scale=1):
    s = Puppet(at, scale)
    T, W, J, R = 'd98c3e', 'e6e2da', '6f8fb4', 'c23a35'
    for x in (-.40, .44):
        cut(s.root, blob((x - .52, .0), (x + .36, .0), (x + .32, .30), (x - .10, .34), (x - .50, .18)), R, .03)
        cut(s.root, [(x - .52, .0), (x + .38, .0), (x + .37, .09), (x - .53, .09)], 'f4f1e6', .04)
    b = s.body
    cut(b, [(-.70, 1.02), (.72, 1.02), (.80, .20), (.12, .20), (.02, .62), (-.08, .20), (-.76, .20)], J, .05)
    cut(b, blob((-.66, 1.95), (.66, 1.95), (.86, 1.5), (.84, .94), (0, .88), (-.84, .94), (-.86, 1.5)), W, .07)
    cut(b, [(-.80, 1.04), (.80, 1.04), (.79, .90), (-.79, .90)], 'cfcac0', .082)
    s.armL, s.armR = joint(b, (-.62, 1.74, .10)), joint(b, (.62, 1.74, .10))
    for j, q in ((s.armL, -1), (s.armR, 1)):                   # hands in his pockets
        cut(j, blob((-.14, .14), (.16, .12), (q * .34 + .10, -.42), (q * .10 + .16, -.90), (q * .10 - .16, -.90), (q * .34 - .16, -.40)), W, .07)
    h = s.head = joint(b, (.05, 1.86, .25))
    for x, r in ((.42, 8), (.86, -10)):
        cut(h, ell(x, 1.80, .19, .32, r), T, -.012)
        cut(h, ell(x, 1.76, .10, .20, r), 'a8642a', .0)
    cut(h, blob((-1.72, .62), (-1.70, .22), (-1.1, .06), (-.3, -.06), (.55, -.12), (1.08, .22), (1.14, .95), (.95, 1.52), (.45, 1.66), (0, 1.42), (-.75, 1.05), (-1.4, .92)), T)
    cut(h, blob((-1.75, .66), (-1.74, .30), (-1.42, .22), (-1.22, .50), (-1.28, .86), (-1.52, .90)), '4c4650', .018)
    for x in (-.12, .46):
        cut(h, ell(x, 1.02, .20, .17), 'f4f1e6', .020)
        cut(h, ell(x - .03, .99, .10, .12), '1c1a20', .032)
        cut(h, np.r_[ell(x, 1.04, .23, .20, -4, 0, 180)], 'b06f2b', .042)
        s.lids.append(cut(h, ell(x, 1.02, .22, .19), 'b06f2b', .050))
        cut(h, [(x - .22, 1.31), (x + .22, 1.36), (x + .21, 1.44), (x - .23, 1.38)], '6a4526', .030)
    s.mouth(shut=[cut(h, blob((-.62, .24), (-.1, .20), (.34, .36), (.40, .32), (-.08, .13), (-.62, .19)), '5a2a1c', .03)],
            half=[cut(h, blob((-.70, .26), (-.1, .26), (.32, .36), (.0, .06), (-.5, .08)), '3a1216', .03)],
            open=[cut(h, blob((-.80, .30), (-.1, .30), (.36, .40), (.12, -.06), (-.5, -.04)), '3a1216', .03), cut(h, ell(-.26, .04, .26, .08), 'd8566a', .038)])
    return s


def bonk(at, scale=.92):
    s = Puppet(at, scale)
    A, C = 'ee8a2b', 'f7e2bd'
    cut(s.root, blob((.55, .9), (1.10, .95), (1.32, 1.45), (1.02, 1.72), (.95, 1.38), (.60, 1.25)), A, -.02)
    for x in (-.36, .36):
        cut(s.root, blob((x - .36, 0), (x + .34, 0), (x + .28, .30), (x - .24, .32)), A, .02)
    b = s.body
    cut(b, blob((-.52, 1.95), (.52, 1.95), (.74, 1.1), (.66, .20), (0, .14), (-.66, .20), (-.74, 1.1)), A, .05)
    cut(b, blob((-.30, 1.75), (.30, 1.75), (.44, 1.0), (.32, .34), (-.32, .34), (-.44, 1.0)), C, .062)
    s.armL, s.armR = joint(b, (-.50, 1.70, .10)), joint(b, (.50, 1.70, .10))
    bat = joint(s.armL, (-.30, -.86, .03))                     # in the hand away from the others
    bat.rotation_euler[2] = math.radians(20)
    cut(bat, blob((-.07, -.35), (.07, -.35), (.09, .4), (.20, 1.5), (.14, 1.86), (-.14, 1.86), (-.20, 1.5), (-.09, .4)), 'd9b27c', .02)
    for j, q in ((s.armL, -1), (s.armR, 1)):
        cut(j, blob((-.16, .12), (.16, .12), (q * .34 + .18, -.80), (q * .30, -.98), (q * .30 - .18, -.80)), A, .07)
        cut(j, ell(q * .30, -.88, .20, .18), C, .08)
    h = s.head = joint(b, (0, 1.82, .25))
    for q in (-1, 1):
        cut(h, [(q * .28, 1.28), (q * .98, 1.05), (q * .86, 1.92)], A, -.01)
        cut(h, [(q * .50, 1.32), (q * .82, 1.20), (q * .78, 1.66)], C, .004)
    cut(h, blob((-1.10, .55), (-.86, .05), (0, -.14), (.86, .05), (1.10, .55), (.96, 1.12), (.45, 1.44), (-.45, 1.44), (-.96, 1.12)), A, .016)
    cut(h, blob((-.86, .42), (-.60, .02), (0, -.08), (.60, .02), (.86, .42), (.42, .60), (0, .78), (-.42, .60)), C, .030)
    for x in (-.42, .42):
        cut(h, blob((x - .22, .84), (x, 1.0), (x + .22, .84), (x + .15, .82), (x, .90), (x - .15, .82)), '2a1712', .036)     # happy shut eyes
        cut(h, ell(x, 1.20, .15, .09, x * 20), C, .034)
    cut(h, blob((-.15, .60), (.15, .60), (0, .40)), '2a1712', .044)
    s.mouth(shut=[cut(h, blob((-.26, .28), (0, .34), (.26, .28), (0, .20)), '6a2a1c', .042)])
    return s


def popcat(at, scale=1):
    s = Puppet(at, scale)
    C, B = 'efe0c8', 'b98d62'
    b = s.body
    cut(b, blob((-.80, -.2), (.80, -.2), (.66, 1.1), (-.66, 1.1)), C, .0)
    h = s.head = joint(b, (0, .85, .06))
    for q in (-1, 1):
        cut(h, [(q * .20, 1.22), (q * .92, .90), (q * .80, 1.72)], B if q < 0 else C, -.01)
        cut(h, [(q * .44, 1.22), (q * .78, 1.06), (q * .73, 1.48)], 'e8a8a0', .004)
    cut(h, blob((-1.02, .50), (-.82, .0), (0, -.18), (.82, .0), (1.02, .50), (.90, 1.02), (.4, 1.30), (-.4, 1.30), (-.90, 1.02)), C, .012)
    cut(h, blob((-.92, .98), (-.42, 1.29), (-.06, 1.28), (-.20, .92), (-.60, .72), (-.97, .70)), B, .022)
    for x in (-.42, .42):
        cut(h, ell(x, .72, .17, .17), 'f4f1e6', .030)
        cut(h, ell(x, .70, .11, .13), '1c1a20', .040)
        cut(h, ell(x + .04, .76, .035, .04), 'ffffff', .048, .05)
        cut(h, [(x - .21, .78), (x + .21, .78), (x + .20, .93), (x - .20, .93)], C if x > 0 else B, .052)
        s.lids.append(cut(h, ell(x, .72, .19, .19), C if x > 0 else B, .058))
        for i in (-1, 0, 1):
            cut(h, [(x * 1.7, .38 + i * .10), (x * 2.7, .40 + i * .19), (x * 2.7, .425 + i * .19)], '8a6a4a', .034)
    s.mouth(shut=[cut(h, blob((-.12, .50), (.12, .50), (0, .38)), 'd8808a', .034), cut(h, blob((-.22, .30), (0, .38), (.22, .30), (.16, .26), (0, .32), (-.16, .26)), '6a3a2c', .032)],
            open=[cut(h, blob((-.70, .42), (-.42, .90), (0, 1.0), (.42, .90), (.70, .42), (.56, -.18), (0, -.42), (-.56, -.18)), 'd8808a', .064),
                  cut(h, blob((-.58, .42), (-.34, .80), (0, .88), (.34, .80), (.58, .42), (.46, -.10), (0, -.30), (-.46, -.10)), '4a1018', .078),
                  cut(h, ell(0, -.02, .32, .20), 'c8485a', .090)])
    return s


# ------------------------------------------------------------ Candle City, out of paper
def city():
    g = np.random.default_rng(4)
    cut(None, box(-16, -8, 16, 10), '1f2f63', -3.0)
    for i, (y, h) in enumerate(((5.2, '27407c'), (3.4, '305392'), (1.8, '3d6aa6'))):
        cut(None, [(-16, -8), (16, -8)] + [(16 - x, y + .55 * math.sin(x * .55 + i * 2) + g.uniform(-.1, .1)) for x in np.arange(0, 32.1, .5)], h, -2.9 + i * .1)
    for i in range(38):
        cut(None, star(g.uniform(-11, 11), g.uniform(1.5, 6.6), g.uniform(.04, .11), 4, .35), 'fff0c0', -2.55, glow=.35)
    cut(None, ell(-5.4, 3.6, .95, .95), 'f6e6b0', -2.6, glow=.25)
    cut(None, ell(-5.0, 3.85, .80, .80), '27407c', -2.56)
    x = -10.5                                                  # far row
    while x < 10.5:
        w, t = g.uniform(1.0, 1.7), g.uniform(.6, 3.0)
        cut(None, box(x, -5, x + w, t), ('2b3f78', '263a70')[int(g.integers(2))], -2.2 + g.uniform(0, .05))
        x += w * .92
    cut(None, box(-.62, -5, .62, 3.4), '2fae74', -1.9, glow=.25)                                # the green candle
    cut(None, box(-.10, 3.3, .10, 5.0), '7af0b0', -1.92, glow=.5)
    cut(None, box(-.44, -5, -.24, 3.2), '7af0b0', -1.87, glow=.4)
    for sx, X in ((-1, (-9.4, -7.0, -4.7, -2.7)), (1, (1.0, 3.2, 5.6, 7.8))):                      # near row, with windows
        for i, x in enumerate(X):
            w, t = 2.25 - .25 * (i % 2), 2.7 - .55 * abs(math.sin(x * 1.7)) * 2
            z = -1.5 + .10 * (i % 2)
            cut(None, box(x, -5, x + w, t), ('3b4f8e', '44408a', '35588f', '4a3c80')[i], z)
            cut(None, box(x - .08, t - .05, x + w + .08, t + .16), '2a3468', z + .03)
            for a in range(3):
                for b in range(6):
                    if g.uniform() < .72:
                        wx, wy = x + .26 + a * (w - .5) / 3 + .04, t - .75 - b * .72
                        lit = g.uniform() < .6
                        cut(None, box(wx, wy, wx + .36, wy + .44), 'ffcf6a' if lit else '263063', z + .02, glow=.35 if lit else 0)
    cut(None, box(-16, -8, 16, -1.72), '6d6690', -1.0)                                            # pavement, kerb, road
    cut(None, box(-16, -8, 16, -3.30), '575279', -.92)
    cut(None, box(-16, -3.42, 16, -3.22), '9a93b8', -.88)
    for i in range(7):
        cut(None, [(-9.6 + i * 3, -4.15), (-8.1 + i * 3, -4.15), (-8.3 + i * 3, -4.38), (-9.8 + i * 3, -4.38)], 'e6dfc8', -.90)


def stall():
    j = joint(None, (4.7, -1.95, -.90))
    cut(j, box(-2.35, 0, 2.35, 4.2), '5a3526', -.10)
    for i in range(3):
        cut(j, box(-1.9 + i * 1.32, 2.45, -1.0 + i * 1.32, 3.02), 'f0e2c0', -.07)
        cut(j, box(-1.75 + i * 1.32, 2.72, -1.15 + i * 1.32, 2.80), '5a3526', -.05)
    s = popcat((4.7, -.98, -.87), .92)
    for x in (-2.35, 2.15):
        cut(j, box(x, -.10, x + .20, 4.3), '8a5230', .30)
    cut(j, box(-2.55, -.12, 2.55, 1.02), 'a8642f', .30)
    for i in range(6):
        cut(j, box(-2.40 + i * .82, -.06, -1.66 + i * .82, .84), 'b9743a', .315)
    cut(j, box(-2.70, .98, 2.70, 1.20), 'd39a58', .36)
    cut(j, [(-2.75, 4.2), (2.75, 4.2), (2.95, 3.75), (-2.95, 3.75)], '8a5230', .42)
    s.noren = []
    for i, k in enumerate('ラーメン'):
        q = joint(j, (-2.02 + i * 1.35, 3.85, .46))
        cut(q, box(-.64, -.86, .64, .05), 'cf3a34')
        text(q, k, 0, -.42, .018, 1.15, 'fff4e0', JP)
        s.noren.append(q)
    s.lamp = joint(j, (-2.62, 3.72, .55))
    cut(s.lamp, box(-.02, -.30, .02, .05), '2a1712')
    cut(s.lamp, ell(0, -.78, .42, .52), 'ff8a3a', .01, glow=.7)
    for y in (-.32, -1.24):
        cut(s.lamp, box(-.20, y - .05, .20, y + .05), '2a1712', .025)
    for x in (-1.2, .1):                                       # two bowls
        cut(j, ell(x, 1.45, .42, .10), 'f0b050', .40)
        cut(j, np.r_[ell(x, 1.46, .46, .34, 0, 180, 360)], 'd23a34', .42)
    return s


# ------------------------------------------------------------ the scene
def env(k):
    """Loudness of a line per frame, 0..1."""
    w = wave.open(f'{VO}/{k}.wav')
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)
    q = int(w.getframerate() / FPS * HOLD)
    e = np.array([np.sqrt((a[i:i + q] ** 2).mean()) for i in range(0, len(a), q)])
    return e / e.max()


def flap(e):
    """Mouths for a line: 0 shut, 1 half, 2 open. A dip, or a third equal drawing, closes it a step: a mouth that stays open does not talk."""
    o = []
    for i, v in enumerate(e):
        m = 0 if v < .16 else 1 if v < .55 else 2
        if i and m == 2 and o[-1] == 2 and (v < e[i - 1] or o[-2:] == [2, 2]):
            m = 1
        o.append(m)
    return o


#       line, who, starts (s)
LINES = [('c1', 'chill', .85), ('p1', 'pepe', 2.25), ('p2', 'pepe', 4.35), ('c2', 'chill', 6.0), ('a1', 'apu', 8.0)]
POP = 11.75
END = 14.25
CUTS = [(0, (0, 0, 16), (.10, 0, 15.6)), (2.12, (-.75, .28, 7.4), (-.75, .28, 7.0)), (5.75, (-1.9, .55, 8.6), (-1.9, .55, 8.4)), (7.3, (-.2, -.55, 14.4), (.1, -.40, 13.8)),
        (10.55, (4.7, .20, 4.6), (4.7, .20, 4.2)), (12.05, (.1, 0, 15.6), (.1, 0, 15.6))]


def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    out = argv[0]
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = 'CPU', int(os.environ.get('SPP', 12)), True, 1
    sc.cycles.use_adaptive_sampling = True
    sc.render.resolution_x, sc.render.resolution_y = [int(v) for v in os.environ.get('RES', '1920x1080').split('x')]
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    sc.world = bpy.data.worlds.new('w')
    sc.world.use_nodes = True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = lin('b8c4f0')
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = .62
    sun = link(bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')))        # a lamp over the table, up on the left
    sun.data.energy, sun.data.angle, sun.data.color = 2.7, math.radians(5), (1, .95, .86)
    sun.rotation_euler = Vector((.62, -.80, -1.0)).to_track_quat('-Z', 'Y').to_euler()
    cam = link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam')))
    cam.data.type = 'ORTHO'
    sc.camera = cam
    city()
    pop = stall()
    W = dict(chill=chill((-3.45, -2.65, -.84), .98), pepe=pepe((-.45, -2.75, -.62), .98), apu=apu((-9, -2.95, -.25), .80), bonk=bonk((-6.15, -2.40, -.84), .86), pop=pop)
    card = joint(None, (4.7, 3.05, -.2))
    text(card, 'POP!', 0, 0, 0, 1.9, 'ff5a8a', border=.05)
    card.rotation_euler[2] = math.radians(8)
    E = {k: env(k) for k, _, _ in LINES}
    for q in W.values():
        q.hy = q.head.location[1]
    fr = range(0, int(END * FPS), HOLD) if len(argv) < 3 else range(int(argv[1]), int(argv[2]), int(argv[3]) if len(argv) > 3 else HOLD)
    fr = [f // HOLD * HOLD for f in fr]
    if 'PART' in os.environ:
        i, n = map(int, os.environ['PART'].split('/'))
        fr = fr[i::n]
    for f in fr:
        t, d = f / FPS, f // HOLD
        p = f'{out}/{f:04d}.png'
        if os.path.exists(p):
            continue
        # who talks, how wide
        lvl, lip = {}, {}
        for k, who, t0 in LINES:
            i = int(round((t - t0) * FPS / HOLD))
            if 0 <= i < len(E[k]):
                lvl[who], lip[who] = E[k][i], flap(E[k])[i]
        for j, (nm, q) in enumerate(W.items()):
            e = lvl.get(nm, 0)
            m = ('shut', 'half', 'open')[lip.get(nm, 0)]
            blink = (d + j * 11) % 27 == 0 and e < .5
            if nm == 'pop':
                m = 'open' if t >= POP and (t < POP + .40 or .75 <= t - POP < 1.0 or t - POP > 1.25) else 'shut'
                m = 'shut' if t - POP > 1.5 else m
            q.set(m if m in q.mouths else 'shut', blink)
            r = math.radians
            q.head.rotation_euler[2] = r((3.2 if d % 4 < 2 else -2.4) * (1 if e > .12 else 0))
            q.head.location[1] = q.hy + (.07 if e > .5 else .03 if e > .16 else 0)
            q.root.location = q.at
            q.root.rotation_euler[2] = 0
        a, pe, ch, bo = W['apu'], W['pepe'], W['chill'], W['bonk']
        # Pepe: a sigh, a shrug on "one damage", a slow look at the noise
        pe.armL.rotation_euler[2] = math.radians(-6 - (34 if 4.35 < t < 5.6 else 0))
        pe.armR.rotation_euler[2] = math.radians(6 + (34 if 4.35 < t < 5.6 else 0))
        pe.hat.rotation_euler[2] = math.radians(0)
        pe.hat.location = (0, 1.16, .09)
        # Bonk taps his bat
        bo.armL.rotation_euler[2] = math.radians(-8 if d % 6 < 3 else 0)
        # Apu waddles in, hopping
        u = min(1, max(0, (t - 7.3) / 1.375))
        x = -9 + 11.2 * u
        hop = abs(math.sin(d * math.pi / 3)) if 0 < u < 1 else (abs(math.sin(d * math.pi / 2)) * .5 if 'apu' in lvl else 0)
        low = 1.35 * min(1, (1 - u) / .10)                      # down in the road until he is past Pepe, then a jump up the kerb
        shut = CUTS[4][0] <= t < CUTS[5][0]                     # not half a face at the edge of Pop Cat's close-up
        a.root.location = (x, a.at[1] + (.26 if u < .9 else .42) * hop - low - 50 * shut, a.at[2])
        a.root.rotation_euler[2] = math.radians((7 if d % 2 else -7) * (1 if 0 < u < 1 else .35 if 'apu' in lvl else 0))
        up = 1 if 'apu' in lvl else 0
        a.armL.rotation_euler[2] = math.radians(-8 - up * (92 if d % 2 else 66))        # out to the sides, beside the face
        a.armR.rotation_euler[2] = math.radians(8 + up * (92 if d % 2 else 66))
        # Pop Cat pops: everybody jumps, the hat takes off and comes down crooked
        k = t - POP
        card.hide_render = not 0 <= k < .9
        for c in card.children:
            c.hide_render = card.hide_render
        card.scale = (1 + .35 * max(0, 1 - k / .15),) * 3 if k >= 0 else (1,) * 3
        pop.head.scale = (1.12,) * 3 if 0 <= k < .25 else (1,) * 3
        if 0.28 <= k < .85:
            v = (k - .28) / .57
            for q, h in ((pe, .55), (ch, .30), (a, .75), (bo, .5)):
                q.root.location[1] += h * 4 * v * (1 - v)
                q.root.rotation_euler[2] += math.radians((6 if d % 2 else -6))
        if k >= .28:
            v = min(1, (k - .28) / 1.0)
            pe.hat.location[1] = 1.16 + 1.5 * 4 * v * (1 - v)
            pe.hat.rotation_euler[2] = math.radians(-360 * v + 13 * v)
        for i, q in enumerate(pop.noren):
            q.rotation_euler[2] = math.radians(1.6 * math.sin(d * .55 + i) + (9 if 0 <= k < .8 and d % 2 else 0))
        pop.lamp.rotation_euler[2] = math.radians(2.5 * math.sin(d * .4) + (12 if 0 <= k < .8 and d % 2 else 0))
        i = max(j for j, c in enumerate(CUTS) if c[0] <= t + 1e-6)
        t1 = CUTS[i + 1][0] if i + 1 < len(CUTS) else END
        w = (t - CUTS[i][0]) / (t1 - CUTS[i][0])
        x, y, s = [p0 + (p1 - p0) * w for p0, p1 in zip(CUTS[i][1], CUTS[i][2])]
        if .0 <= k < .3 or .28 <= k < .5:
            x, y = x + .07 * (-1) ** d, y - .05 * (-1) ** d
        cam.location, cam.data.ortho_scale = (x, y, 20), s
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        print('FRAME', f, flush=True)


if __name__ == "__main__":
    main()
