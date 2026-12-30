"""Second look (the user: the first "doesn't look anything like South Park"). blender -b ... -P look.py -- OUTDIR [frame names]
What changed: one build for all small characters (a ball for a head, a lump of coat, a dark strip for shoes), one pair of eyes for everybody (two white ovals that meet, dots for pupils), thin dark edge
instead of a drop shadow, almost no grain, duller colours, plain rooms at eye level, characters small and in a row."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rejected'))
import cut
from cut import N, bpy, ell, joint as joint_, link, mat, np, rbox, setup, snap, word as word_
G = .19


def dk(h, k=.42):
    return ''.join(f'{int(int(h[i:i + 2], 16) * k):02x}' for i in (0, 2, 4))


EDGE = [.62, .60]                                                # width factor, how dark


def snip(pts, tol=None):
    """Cut by hand: a curve becomes short straight cuts, none of them exactly where it should be. The same shape is always cut the same way."""
    p = np.asarray(pts, float)
    a, b = p.min(0), p.max(0)
    size = float(max(b - a))
    if size < .10 or len(p) < 3:
        return p
    g = np.random.default_rng(int(abs(size * 977 + (b - a)[1] * 3391 + len(p) * 17)) % 99991)
    if len(p) > 8:                                              # drop points the scissors would not bother with
        tol = tol or min(.0065, .0055 * size)

        def dp(a_, b_):                                         # Douglas-Peucker
            if b_ - a_ < 2:
                return []
            c, v = p[a_], p[b_] - p[a_]
            L_ = np.hypot(*v)
            d = np.abs((p[a_ + 1:b_] - c) @ np.array([-v[1], v[0]])) / L_ if L_ > 1e-6 else np.hypot(*(p[a_ + 1:b_] - c).T)
            m = int(np.argmax(d))
            return dp(a_, a_ + 1 + m) + [a_ + 1 + m] + dp(a_ + 1 + m, b_) if d[m] > tol else []
        h_ = len(p) // 2
        p = p[[0] + dp(0, h_) + [h_] + dp(h_, len(p) - 1) + [len(p) - 1]]
    return p + g.normal(size=p.shape) * min(.007, .005 * size)


LIT = lambda h: ''.join(f'{int(v + (255 - v) * .42):02x}' for v in (int(h[i:i + 2], 16) for i in (0, 2, 4)))


FLIP = 1                                                        # -1: everything inside a puppet is cut the other way round


def joint(p, loc):
    return joint_(p, (loc[0] * FLIP, *loc[1:]))


def turn_(r, deg):
    r.rotation_euler[2] = np.radians(deg) * FLIP


def P(j, pts, h, e=.013, z=0):
    """One piece of construction paper: a tight shadow, the cut edge (lit from the top left), then the sheet. e=0: a scrap (pupil, mouth, line): paper too, but thin; only whole backgrounds lie flat."""
    N[0] += 1
    z += N[0] * 1e-4
    rings = pts if isinstance(pts, tuple) else (pts,)
    if FLIP < 0:
        rings = tuple(np.asarray(q, float) * (-1, 1) for q in rings)
    if e:
        rings = tuple(snip(q) for q in rings)
    size = float(np.ptp(np.asarray(rings[0], float), axis=0).max())
    s = min(1, .35 + size * .55) * min(2.2, max(.55, e / .013))                                # small pieces lie closer
    lay = [('100c18', .20, .040 * s, -.052 * s, 0), ('100c18', .30, .018 * s, -.025 * s, 1e-5), (dk(h, .66), 1, .006 * s, -.009 * s, 2e-5), (LIT(h), 1, -.006 * s, .008 * s, 3e-5)] if e >= .0095 else [('100c18', .38, .016 * s, -.022 * s, 1e-5), (LIT(h), 1, -.004 * s, .005 * s, 3e-5)] if size < 9 else []
    for c_, a, dx, dy, dz in lay + [(h, 1, 0, 0, 5e-5)]:
        c = bpy.data.curves.new('c', 'CURVE')
        c.dimensions, c.fill_mode = '2D', 'BOTH'
        for ring in rings:
            q_ = c.splines.new('POLY')
            q_.points.add(len(ring) - 1)
            for q, (x, y) in zip(q_.points, ring):
                q.co = (x, y, 0, 1)
            q_.use_cyclic_u = True
        c.materials.append(mat(c_, a, G if a == 1 else 0))
        link(bpy.data.objects.new('c', c), j, (dx, dy, z + dz))
    return j


B = lambda j, x0, y0, x1, y1, h, e=.016, r=0: P(j, rbox(x0, y0, x1, y1, r) if r else np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float), h, e)
ADV = __import__('json').load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'anton.json')))      # letter widths, measured in Blender


def T(j, s, x, y, size, h, align='CENTER', **k):
    """Lettering: every letter is cut out and glued on by hand, a little crooked."""
    g = np.random.default_rng(sum(map(ord, s)) + len(s))
    w = [ADV.get(c, .4) * size + size * .022 for c in s]
    x -= sum(w) * dict(CENTER=.5, LEFT=0, RIGHT=1)[align]
    d = min(1, .30 + size * .6)
    for c, a in zip(s, w):
        if c != ' ':
            q = joint(j, (x + a / 2, y + float(g.normal()) * size * .020, 0))
            q.rotation_euler[2] = float(g.normal()) * .038
            for c_, al, dx, dy in (('100c18', .32, .026 * d, -.036 * d), ('100c18', .30, .011 * d, -.016 * d), (LIT(h), 1, -.006 * d, .008 * d)):
                word_(q, c, dx, dy, size, c_, sh=0, a=al, **k)
            word_(q, c, 0, 0, size, h, sh=0, **k)
        x += a


def torn(j, x0, x1, y, y0, h, amp=.05, seed=1):
    """A sheet torn, not cut, along its top: the white core shows."""
    g = np.random.default_rng(seed)
    n = int((x1 - x0) / .11)
    w = np.cumsum(g.normal(size=n)) * amp * .5
    w = w - np.linspace(w[0], w[-1], n) + g.normal(size=n) * amp * .35
    X_ = np.linspace(x0, x1, n)
    up = np.stack([X_, y + w], 1)
    core = up + np.stack([np.zeros(n), .035 + np.abs(g.normal(size=n)) * .035], 1)
    for q, c, e in ((core, 'f1ece0', .026), (up, h, 0)):
        P(j, np.r_[q, [(x1, y0), (x0, y0)]], c, e)

poly = lambda *p: np.array(p, float)
half = lambda x, y, rx, ry, a=0, b=180: ell(x, y, rx, ry, 0, a, b)


def smooth(*p):
    """A closed soft outline through the points."""
    p = np.array(p, float)
    n, o = len(p), []
    for i in range(n):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % n], p[(i + 2) % n]
        for t in np.linspace(0, 1, 10, endpoint=False):
            o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o)


# ---------------------------------------------------------------- the face everybody has
def eyes(j, x, y, k=1.0, look=(0, 0), lid=None, lidh=.0, mad=0, shut=None, pup=.062):
    rx, ry = .315 * k, .355 * k
    for q in (-1, 1):
        c = x + q * rx * .97
        o = ell(c, y, rx, ry, q * 24)
        P(j, o, 'f6f5f0', .012)
        P(j, ell(c - q * .11 * k + look[0], y - .01 + look[1], pup * k, pup * 1.08 * k), '1c1a1f', 0)
        if shut:
            P(j, o, shut, .012)
            B(j, c - rx * .8, y - .06 * k, c + rx * .8, y - .035 * k, dk(shut), 0)
        elif lid and (lidh or mad):                             # a straight cut: bored, or slanting: angry
            cut_ = lambda px: y + ry * (1 - 2 * (lidh + mad * (.5 - q * (px - c) / (2 * rx))))
            m = np.array([p for p in o if p[1] > cut_(p[0])])
            if len(m) > 2:
                i = int(np.argmax(np.abs(np.diff(np.r_[m, m[:1]], axis=0)).sum(1)))
                P(j, np.roll(m, -i - 1, 0), lid, .012)


def mouth(j, x, y, k='shut', w=.3, lip=None):
    k = dict(flat='shut', smile='grin', wide='yell', o='oh', snarl='ee').get(k, k)     # the newer shapes of puppets.py
    if lip:                                                     # the frog's lips
        h = dict(shut=.085, talk=.17, yell=.30, grin=.15, sad=.09, oh=.19, ee=.16, small=.14, fv=.13)[k]
        P(j, smooth((x - w, y), (x - w * .5, y + h * .9), (x + w * .5, y + h * .9), (x + w, y), (x + w * .5, y - h), (x - w * .5, y - h)), lip, .014)
        w *= .82
    if k in ('shut', 'sad'):
        c = .0 if k == 'shut' else -.07
        pts = [(x + u * w, y + c * (u * u)) for u in np.linspace(-1, 1, 13)]
        P(j, np.array(pts + [(a, b - .028) for a, b in pts[::-1]]), '33181a', 0)
    else:
        a, b = dict(talk=(.62, .11), yell=(.80, .25), grin=(1.0, .12), oh=(.36, .13), ee=(.86, .10), small=(.46, .08), fv=(.52, .065))[k]
        o = ell(x, y, w * a, b)
        P(j, o, '33131a', .008)
        if k == 'ee':                                           # clenched teeth
            P(j, ell(x, y, w * a * .92, b * .74), 'f4f2ea', 0)
            B(j, x - w * a * .85, y - .007, x + w * a * .85, y + .007, '4a3434', 0)
            for u in (-.45, -.15, .15, .45):
                B(j, x + u * w - .005, y - b * .62, x + u * w + .005, y + b * .62, '4a3434', 0)
        elif k != 'oh':
            P(j, np.array([p for p in o if p[1] > y + b * .35]), 'f4f2ea', 0)
        if k == 'yell':
            P(j, np.array([p for p in ell(x, y - b * .72, w * .42, b * .5) if p[1] > y - b * .97]), 'b4454f', 0)


def limb(j, q, x, y, how, coat, skin, ln, w, prop=None):
    """An arm is a sleeve and a ball. how: down, up, out, front."""
    a = dict(down=8, out=78, up=128, front=-34, half=48)[how] if isinstance(how, str) else how
    r = joint(j, (x * q, y, .002 if how != 'up' else -.2))
    turn_(r, a * q)
    if prop:
        prop(joint(r, (0, -ln - .03, 0)), a * q)
    P(r, ell(-q * w * .42, -ln + .02, w * .15, w * .30, -q * 24), skin)
    P(r, ell(0, -ln - .06, w * .44, w * .52), skin)
    P(r, smooth((-w * .46, 0), (0, w * .4), (w * .46, 0), (w * .50, -ln), (-w * .50, -ln)), coat)


def kid(j, x, y, coat, skin, shoes='222026', arms=('down', 'down'), front=None, k=1.0, props=(None, None), z=2, seam=1, rot=0, nod=0, tilt=0, lift=0):
    """Everybody small has this body. Returns the head joint; the head is a ball 2.1 wide."""
    r = joint(j, (x, y + lift, z))
    r.scale = (k, k, 1)
    r.rotation_euler[2] = np.radians(rot)
    P(r, ell(0, .06, .82, .13), shoes, 0)
    P(r, smooth((-.60, .06), (-.66, .40), (.66, .40), (.60, .06), (0, .03)), front or '3a3f55')
    B(r, -.008, .05, .008, .36, '24242c', 0)
    for q in (-1, 1):
        if arms[q > 0] == 'up':
            limb(r, q, .66, 1.02, 'up', coat, skin, .62, .34, props[q > 0])
    P(r, smooth((-.74, .30), (-.80, .70), (-.56, 1.30), (.56, 1.30), (.80, .70), (.74, .30), (0, .25)), coat)
    if seam:
        B(r, -.008, .28, .008, 1.3, dk(coat, .45), 0)
        for y_ in (.45, .68, .91):
            P(r, ell(.09, y_, .028, .028), dk(coat, .35), 0)
    for q in (-1, 1):
        if arms[q > 0] != 'up':
            limb(r, q, .70, 1.06, arms[q > 0], coat, skin, .46, .34, props[q > 0])
    h = joint(r, (0, 1.94 + nod, .4))
    h.rotation_euler[2] = np.radians(tilt)
    return h, r


def tears(j, x, y, n):
    """Two streams; n picks the drawing."""
    for q in (-1, 1):
        for i in range(3):
            v = ((i * .33 + n * .11) % 1)
            P(j, ell(x + q * (.34 + .10 * v), y - .30 - .62 * v, .055, .085), '8fd0f0', .010)


BALL = lambda j, h, kx=1.0, ky=1.0: P(j, ell(0, 0, 1.06 * kx, .92 * ky), h)


# ---------------------------------------------------------------- the memes
def pepe(j, x, y, m='shut', look=(0, 0), arms=('down', 'down'), k=1.0, lidh=.30, mad=0, turn=0, blink=0, **q):
    g = '5fae3e'
    h, r = kid(j, x, y, '6a45b8', g, seam=0, arms=arms, k=k, **q)
    B(r, -.76, .56, .76, .72, 'e0b83c', .010)
    BALL(h, g)
    eyes(h, turn * .14, .16, 1.12, look, g, lidh, mad, shut=g if blink else None)
    mouth(h, turn * .17, -.50, m, .62, 'c4614a')
    P(h, poly((-.74, .62), (.74, .62), (.24, 1.56), (.52, 1.60), (.06, 2.02), (-.26, 1.62)), '6a45b8')
    P(h, ell(0, .64, 1.20, .15), '6a45b8')
    P(h, cut.star(-.04, 1.10, .20), 'd8b13e', .012)
    return h


def apu(j, x, y, m='shut', look=(0, 0), arms=('down', 'down'), k=1.0, turn=0, blink=0, cry=None, **q):
    g = '9ad84e'
    h, r = kid(j, x, y, 'c2449c', g, seam=0, arms=arms, k=k, **q)
    P(r, poly((-.17, .27), (.17, .27), (.13, 1.28), (-.13, 1.28)), 'f7e8d8', .012)
    BALL(h, g)
    eyes(h, turn * .14, .08, 1.14, look, pup=.10, shut=g if blink else None)
    if cry is not None:
        tears(h, turn * .14, .08, cry)
    mouth(h, turn * .17, -.55, m, .30)
    for s in (-1, 1):
        for a in (52, 72, 92, 112, 132):
            c, n = np.cos(np.radians(a)), np.sin(np.radians(a))
            if (s < 0) == (a > 90) or a == 92:
                P(h, ell(c * 1.04, n * .90, .17, .075, a + (60 if a > 90 else 120)), 'cfa336', .012)
    return h


def bat(j, a):
    r = joint(j, (0, 0, -.001))
    r.rotation_euler[2] = -np.radians(a) + .12
    P(r, smooth((-.05, -.24), (.05, -.24), (.07, .4), (.13, 1.2), (0, 1.36), (-.13, 1.2), (-.07, .4)), 'b98d58')


def bonk(j, x, y, m='shut', look=(0, 0), arms=('down', 'down'), k=1.0, mad=.30, lidh=.06, suit=None, tie=None, turn=0, blink=0, cry=None, **q):
    o, c = 'f59330', 'fbe6c0'
    h, r = kid(j, x, y, suit or o, o, arms=arms, seam=0, k=k, front=suit and dk(suit, .8) or o, **q)
    if suit:
        P(r, poly((-.22, 1.3), (.22, 1.3), (0, .55)), 'eceae4', .012)
        P(r, poly((-.06, 1.28), (.06, 1.28), (.08, .68), (0, .55), (-.08, .68)), tie or 'd8322c', .01)
    else:
        P(r, ell(0, .68, .40, .40), c, .012)
    for s in (-1, 1):
        P(h, poly((s * .30, .74), (s * .96, .30), (s * .94, 1.26)), o)
        P(h, poly((s * .52, .76), (s * .84, .52), (s * .83, 1.04)), 'c99a80', .01)
    BALL(h, o)
    f = joint(h, (turn * .14, 0, 0))
    P(f, smooth((-.70, -.42), (-.36, -.16), (0, -.10), (.36, -.16), (.70, -.42), (.42, -.80), (0, -.88), (-.42, -.80)), c, .012)
    eyes(f, 0, .20, 1.0, look, o, lidh, mad, shut=o if blink else None)
    if cry is not None:
        tears(f, 0, .20, cry)
    P(f, ell(turn * .04, -.22, .13, .085), '2c2020', 0)
    mouth(f, turn * .03, -.52, m, .30)
    return h


def chill(j, x, y, m='shut', look=(0, 0), arms=('down', 'down'), k=1.0, lidh=.42, turn=0, blink=0, **q):
    b, g = 'c4843e', 'd4d0c4'
    h, r = kid(j, x, y, g, b, seam=0, shoes='d13a2c', arms=arms, k=k, front='4a78b4', **q)
    P(r, poly((-.60, .26), (.60, .26), (.62, .38), (-.62, .38)), dk(g, .86), .012)
    for s in (-1, 1):
        P(h, ell(s * .78, .74, .24, .30, -s * 20), b)
        P(h, ell(s * .78, .72, .12, .17, -s * 20), dk(b, .7), 0)
    BALL(h, b)
    eyes(h, .05, .24, .92, look, b, lidh, shut=b if blink else None)
    P(h, smooth((-.36, -.12), (.10, .0), (.80, -.02), (1.12, -.22), (1.02, -.58), (.3, -.70), (-.30, -.60)), 'dca25a', .014)
    P(h, ell(1.02, -.10, .19, .14), '2c2220', 0)
    mouth(h, .42, -.42, m, .34)
    return h


# ---------------------------------------------------------------- people
def adult(j, x, y, skin, hair, top, legs='2a2d38', m='shut', look=(0, 0), arms=('down', 'down'), k=1.0, style='short', tie=None, collar=None, glasses=None, beard=None, coat=None, lidh=0, mad=0, props=(None, None), z=2, cut_at=None, face=None, grey=None, blink=0, nod=0, turn=0):
    r = joint(j, (x, y, z))
    r.scale = (k, k, 1)
    if not cut_at:
        P(r, ell(0, .05, .80, .11), '222026', 0)
        P(r, smooth((-.42, .04), (-.55, .30), (-.56, 1.50), (.56, 1.50), (.55, .30), (.42, .04), (0, .02)), legs)
        B(r, -.008, .04, .008, 1.3, dk(legs, .35), 0)
    for s in (-1, 1):
        if arms[s > 0] == 'up':
            limb(r, s, .56, 2.36, 'up', top, skin, 1.05, .36, props[s > 0])
    P(r, smooth((-.58, 1.30), (-.62, 2.0), (-.56, 2.50), (-.34, 2.68), (.34, 2.68), (.56, 2.50), (.62, 2.0), (.58, 1.30), (0, 1.27)), top)
    if collar:
        P(r, poly((-.24, 2.70), (.24, 2.70), (0, 1.80)), collar, .010)
        for s in (-1, 1):
            P(r, poly((s * .24, 2.70), (s * .40, 2.38), (s * .24, 2.20), (0, 1.76)), top, .010)
    if tie:
        P(r, poly((-.07, 2.6), (.07, 2.6), (.09, 2.0), (0, 1.80), (-.09, 2.0)), tie, .01)
    if coat:
        B(r, -.008, 1.28, .008, 1.85, dk(top, .4), 0)
    for s in (-1, 1):
        if arms[s > 0] != 'up':
            limb(r, s, .60, 2.40, arms[s > 0], top, skin, 1.02, .36, props[s > 0])
    h = joint(r, (0, 3.26 + nod, .4))
    if style == 'long':
        P(h, smooth((-.80, -.78), (-.98, .1), (-.74, .86), (0, 1.10), (.74, .86), (.98, .1), (.80, -.78), (0, -.60)), hair)
    for s in (-1, 1):
        P(h, ell(s * .84, -.02, .13, .20, s * -12), skin)
    egg = np.array([(x_ * (.86 + .05 * y_), y_ * .88) for x_, y_ in ell(0, 0, 1, 1)])       # wide on top, a narrow chin
    P(h, egg, skin)
    if beard:
        lo = np.array([p for p in egg if p[1] < -.12])
        lo = lo[np.argsort(np.arctan2(lo[:, 1], lo[:, 0]) % (2 * np.pi))]
        k_ = beard[1]
        lo[:, 1] = np.where(lo[:, 1] < -.5, -.5 + (lo[:, 1] + .5) * k_, lo[:, 1])
        P(h, np.r_[lo, poly((.60, -.24), (.32, -.30), (0, -.34), (-.32, -.30), (-.60, -.24))], beard[0], .012)
    if style in ('short', 'long', 'flop'):
        t = .16 if style == 'flop' else 0
        P(h, smooth((-.90, -.02), (-.93, .46), (-.62, .88 + t), (-.05, 1.05 + t), (.55, .94 + t), (.92, .50), (.90, -.02), (.76, .34), (.46, .56), (-.30, .60), (-.70, .40)), hair)
        for a_ in (-.45, -.15, .18, .5):                          # a few combed lines
            q_ = [(a_ + .30 * u, .66 + (.26 + t) * np.sin(u * 2.6) - abs(a_) * .16) for u in np.linspace(0, 1, 8)]
            P(h, np.array(q_ + [(x_, y_ - .022) for x_, y_ in q_[::-1]]), dk(hair, .72), 0)
    if style == 'cap':
        P(h, smooth((-.86, .34), (-.78, .84), (0, 1.08), (.78, .84), (.86, .34), (0, .46)), hair)
    eyes(h, turn * .1, .10, .92, look, skin, lidh, max(0, mad), pup=.055, shut=skin if blink else None)
    for s in (-1, 1):                                           # brows: two strokes
        q_ = [(s * (.12 + .38 * u), .52 + .07 * np.sin(u * 2.4) + (.10 * (1 - u) if m == 'sad' or mad < 0 else -.10 * (1 - u) if mad else 0)) for u in np.linspace(0, 1, 8)]
        P(h, np.array(q_ + [(x_, y_ - .045) for x_, y_ in q_[::-1]]), dk(grey or hair, .75), 0)
    if glasses:
        for s in (-1, 1):
            P(h, (rbox(s * .31 - .32, -.26, s * .31 + .32, .45, .10), rbox(s * .31 - .28, -.22, s * .31 + .28, .41, .08)), glasses, 0)
    P(h, poly((.0, -.12), (.018, -.12), (-.02, -.32), (.10, -.35), (.11, -.30), (.128, -.30), (.115, -.375), (-.045, -.34)), dk(skin, .5), 0)
    mouth(h, turn * .12, -.56, m, .20)
    return h, r


def boy(j, x, y, m='shut', look=(0, 0), **q):
    s = 'e6bf9c'
    h, r = kid(j, x, y, '8ad0ea', s, front='8ad0ea', **q)
    for a in (-.4, -.1, .25):
        P(r, ell(a, .7 + a * a, .05, .05), '5d8ea0', 0)
    BALL(h, s)
    P(h, smooth((-1.04, .16), (-1.02, .62), (-.52, 1.0), (.2, 1.06), (.8, .8), (1.08, .3), (1.02, .12), (.72, .50), (.3, .40), (-.1, .56), (-.6, .42)), '7a4d28')
    eyes(h, 0, .02, 1.12, look)
    mouth(h, 0, -.55, m, .26)
    return h


def duo(j, x, y, mt='yell', mc='grin', k=1.0, stool=True, lt=(0, 0), lc=(-.10, -.03), arms=('up', 'down')):
    """Tim Cook on a stool, John Ternus on the knee, one hand up his back."""
    r = joint(j, (x, y, 0))
    r.scale = (k, k, 1)
    if stool:
        for a, b in ((-.1, -.35), (.9, 1.15)):
            P(r, poly((a, 1.0), (a + .09, 1.0), (b + .09, 0), (b, 0)), '9aa4ae')
        P(r, ell(.45, 1.0, .75, .12), '5a6470')
    c = '262b38'
    adult(r, .45, -.15, 'f0ccb0', 'd6d6d4', c, m=mc, look=lc, glasses='5a626c', collar='f4f4f2', lidh=.16, z=1, cut_at=1, arms=(62, 'down'), coat=1)
    b = joint(r, (0, 0, 2))
    if stool:
        for q in (.95, .0):                                      # thighs and shins
            P(b, ell(q - .55, .05, .34, .10), '222026', 0)
            P(b, smooth((q + .22, 1.36), (q - .52, 1.32), (q - .74, 1.02), (q - .76, .06), (q - .36, .06), (q - .34, .86), (q + .20, .92)), c)
    h, t = adult(r, -1.02, .55, 'eabf98', '7a624e', '2f6ec0', '2b2f3a', m=mt, look=lt, z=3, k=.74, arms=arms)
    for q in (-1, 1):                                            # a dummy's jaw
        B(h, q * .27 - .009, -.86, q * .27 + .009, -.40, '6a4630', 0)
    return r


# ---------------------------------------------------------------- places: a wall, a floor, a few flat things
def room(wall, floor, y=-1.3, skirt=None):
    j = joint(None, (0, 0, -6))
    B(j, -12, y, 12, 8, wall, 0)
    B(j, -12, -8, 12, y, floor, 0)
    if skirt:
        B(j, -12, y, 12, y + .22, skirt, .012)
    return j


def f_office(o):
    j = room('c8c07c', 'a06c42', -1.0, '6a4426')
    for i in range(13):                                          # panelling
        B(j, -12 + i * 1.9, -.78, -11.975 + i * 1.9, 8, 'aea766', 0)
    B(j, -2.9, 1.5, .9, 3.9, 'd9d5c8')
    B(j, -2.7, 1.7, .7, 3.7, '8fd6ec')
    P(j, poly((-2.7, 1.7), (-2.7, 2.5), (-2.1, 2.5), (-2.1, 2.9), (-1.5, 2.9), (-1.5, 2.3), (-.9, 2.3), (-.9, 3.1), (-.3, 3.1), (-.3, 2.6), (.7, 2.6), (.7, 1.7)), '4f9ab4', .012)
    B(j, -1.04, 1.7, -.96, 3.7, 'd9d5c8', 0)
    B(j, 1.9, 1.7, 4.2, 3.6, 'e4e1d6')
    T(j, 'PLAYERS ONLINE', 3.05, 3.2, .30, '3a3a3a')
    T(j, '3', 3.05, 2.4, 1.0, '9a2f2a')
    B(j, 5.6, -1.0, 7.4, 3.2, '94582c')
    P(j, ell(5.9, .9, .09, .09), 'b59a4a')
    B(j, -7.2, -1.0, -5.4, 2.6, '50606c')
    for i in range(5):
        B(j, -7.0, -.5 + i * .6, -5.6, -.15 + i * .6, '2f3a44', .01)
        P(j, ell(-5.85, -.32 + i * .6, .05, .05), ('a33a30', '5a9a50')[i % 2], 0)
    f = joint(None, (0, 0, 0))
    pepe(f, -2.3, -2.9, 'talk', look=(.05, .0), arms=('down', 'half'), mad=.0)
    apu(f, .1, -2.9, 'grin', look=(-.06, .02), arms=('up', 'up'))
    chill(f, -4.8, -2.95, look=(.04, -.03))
    bonk(f, 3.4, -2.8, 'yell', look=(-.05, 0), suit='34507e', arms=('out', 'up'))
    return 0, .1, 13.4


def f_hospital(o):
    j = room('a4dccc', 'c4ccc8', -1.0, '5cb09c')
    B(j, -12, .4, 12, .62, '5cb09c', 0)
    B(j, -6.9, .9, -4.3, 3.7, 'dfe4e0')
    B(j, -6.7, 1.1, -4.5, 3.5, '8fd6ec')
    B(j, 4.9, -1.0, 7.0, 3.3, 'd0a468')
    B(j, 5.4, 1.4, 6.5, 2.8, 'bcd0d2')
    T(j, '204', 5.95, 2.98, .30, '3a4a46')
    f = joint(None, (0, 0, 0))
    b = joint(f, (0, 0, 1))                                      # the bed, seen from its foot
    B(b, -1.5, .1, 1.5, 1.5, 'c9ced0', r=.1)
    B(b, -1.05, .55, 1.05, 1.45, 'eef0ee', r=.18)
    boy(f, 0, -.55, 'grin', arms=('down', 'half'), k=.82, z=2)
    q = joint(f, (0, 0, 3))
    P(q, smooth((-1.45, -1.9), (-1.4, .35), (0, .5), (1.4, .35), (1.45, -1.9)), '4fa0cc')
    B(q, -1.35, .12, 1.35, .42, 'e6eae8', .014, .08)
    for x in (-1.6, 1.5):
        B(q, x, -2.5, x + .1, .7, 'aab0b2')
    B(q, -1.6, -2.1, 1.6, -1.8, 'aab0b2')
    m = joint(f, (2.6, 0, .5))
    B(m, -.04, -1.6, .04, 1.6, '8a9294')
    B(m, -.55, 1.1, .55, 2.0, '30363a')
    P(m, poly((-.45, 1.5), (-.15, 1.5), (-.05, 1.8), (.06, 1.25), (.14, 1.5), (.45, 1.5), (.45, 1.46), (.16, 1.46), (.06, 1.16), (-.05, 1.68), (-.13, 1.46), (-.45, 1.46)), '6fd07a', 0)
    adult(f, -2.75, -1.9, 'dfb594', '5a4030', '4e9a4a', 'b89a68', look=(.05, -.05), m='shut', style='short', z=.9)
    adult(f, -4.6, -1.9, 'e6c3a4', '8a5a34', 'd85a6c', '3c5a9a', look=(.05, -.05), m='sad', style='long', z=.8)
    apu(f, -6.0, -3.7, 'yell', arms=('up', 'up'), z=4, look=(.08, .03))
    pepe(f, 5.7, -3.7, 'shut', look=(-.07, 0), z=4)
    bonk(f, 3.2, -3.7, 'talk', look=(-.05, .02), arms=('half', 'down'), suit='34507e', z=4)
    return 0, -.35, 14.2


def f_apple(o):
    j = room('2c3444', '4a5468', -1.35)
    B(j, -6.4, .0, 6.4, 4.8, 'e8ecee')
    T(j, 'IPHONE NOTHING', 0, 4.05, .95, '2c3444')
    T(j, 'OUR THINNEST EVER', 0, 3.42, .34, '6d7278')
    B(j, -8, -2.0, 8, -1.05, '8a94a4')
    f = joint(None, (0, 0, 0))
    s = joint(f, (0, 0, .4))
    duo(f, .5, -1.65)
    c = joint(None, (0, 0, 5))
    S = ('d9b08c', '9a6a44', 'e6c3a4', '6b452c', 'caa07a')
    H = ('4a3424', '1e1a1a', 'a8803c', '1e1a1a', '7a3a22')
    C = ('3f78c8', 'd2463c', '58a848', '8a54b4', 'eeb22e')
    for i in range(9):                                           # the crowd from behind
        x, b = -7.4 + i * 1.85, i % 5
        h = joint(c, (x, -2.95 + .18 * (i % 3), .02 * i))
        for q in (-1, 1):
            limb(joint(h, (0, 0, -.6)), q, .74, -.9, 150, C[b], S[b], 1.35, .36)
        P(h, smooth((-.9, -2.4), (-.86, -1.0), (-.5, -.62), (.5, -.62), (.86, -1.0), (.9, -2.4)), C[b])
        P(h, ell(0, 0, .80, .80), H[b])
    return 0, .62, 13.2


def f_cook(o):
    j = room('e4ebee', 'b4c0c8', -1.2, 'b4b8bb')
    B(j, -7.6, -.2, 7.6, 4.4, '8fd6ec')
    P(j, poly((-7.6, -.2), (-7.6, 1.1), (-5, 1.9), (-2.4, 1.0), (.8, 2.0), (4, 1.1), (7.6, 1.7), (7.6, -.2)), '4faa50', .012)
    for x in (-3.8, 0, 3.8):
        B(j, x - .05, -.2, x + .05, 4.4, 'e6e8e9', 0)
    f = joint(None, (0, 0, 0))
    duo(f, 3.0, -1.5, 'grin', 'shut', stool=False, arms=('half', 'down'), lt=(-.07, -.04))
    d = joint(f, (2.5, 0, 6))
    B(d, -2.6, -3.0, 2.8, -.75, 'dcdedf')
    B(d, -2.8, -.85, 3.0, -.6, 'd8a45c')
    pepe(f, -2.4, -3.35, 'yell', look=(.08, .03), arms=('out', 'out'), mad=.22, lidh=.05, z=5)
    bonk(f, -4.8, -3.35, 'shut', look=(.07, .02), suit='34507e', z=5)
    apu(f, -7.0, -3.35, look=(.08, .03), z=5)
    return -1.2, -.2, 13.0


def f_google(o):
    j = joint(None, (0, 0, -6))
    B(j, -12, -8, 12, 8, '8fd8ee', 0)
    for x, y, k in ((-4.6, 3.5, 1.0), (5.6, 3.9, .8)):
        P(j, smooth((x - k, y), (x - .5 * k, y + .35 * k), (x, y + .5 * k), (x + .6 * k, y + .3 * k), (x + 1.1 * k, y), (x, y - .06)), 'fbfcfc', 0)
    B(j, -12, -8, 12, -.9, '6cc24a')
    B(j, -8, -.9, 2.6, 2.7, 'f0f2f2')
    for i in range(5):
        for q in range(2):
            B(j, -7.6 + i * 2.05, -.3 + q * 1.35, -6.0 + i * 2.05, .65 + q * 1.35, '58a8d0')
    for i, (c, h) in enumerate(zip('GOOGLE', ('3f78e0', 'e0402f', 'f2b71e', '3f78e0', '35a04a', 'e0402f'))):
        T(j, c, -4.7 + i * .78, 3.12, 1.0, h)
    # the slide comes out of the second floor
    q = joint(None, (0, 0, -3))
    for x in (-2.55, -.2):
        B(q, x, -2.2, x + .12, .9 if x < -1 else -.6, '9aa4ae')
    up = [(-3.6, 2.0), (-2.6, 1.4), (-1.6, .2), (-.6, -1.1), (.4, -1.75), (1.6, -1.9)]
    P(q, smooth(*up, (1.65, -2.25), (.3, -2.2), (-.95, -1.55), (-2.0, -.2), (-3.0, .95), (-3.75, 1.45)), 'f2b71e')
    P(q, smooth((-2.3, 1.02), (-1.75, .62), (-1.15, -.2), (-1.45, -.45), (-1.95, .3), (-2.5, .72)), '7a4a26')           # Apu was here
    P(q, smooth((.0, -1.52), (.7, -1.72), (1.4, -1.84), (1.2, -2.08), (.4, -2.02), (-.2, -1.76)), '7a4a26')
    f = joint(None, (0, 0, 0))
    adult(f, 4.3, -3.2, 'c08a5c', '1e1a1c', '39465c', '2a2d3a', m='grin', look=(-.07, -.03), glasses='24242c', collar='f4f4f2', beard=('8a6a50', 1.0), arms=('half', 'down'), z=4)
    B(f, 2.9, -1.75, 3.0, -1.7, 'ffffff', 0)
    d = joint(f, (3.12, -1.75, 6))
    B(d, -.55, -.35, .45, .45, 'e2bf72')
    T(d, 'BONK', -.05, .05, .30, '4a3414')
    bonk(f, .9, -3.75, 'yell', look=(.08, .03), arms=('down', 'out'), suit='34507e', mad=.1, lidh=0, z=5)
    apu(f, -1.6, -3.8, 'grin', look=(-.03, .04), arms=('down', 'down'), z=5)
    pepe(f, -4.1, -3.75, 'shut', look=(.09, .02), lidh=.12, z=5)
    chill(f, -6.4, -3.7, look=(.05, .0), z=5)
    return 0, .0, 14.4


def f_solana(o):
    j = room('3c2a78', '5a4a9a', -1.2, '281a58')
    B(j, -6.4, .35, 2.6, 4.2, 'f4f6f6')
    k = '2b2f4a'
    for a, (x, w) in enumerate(((-5.9, 2.2), (-2.6, 2.2))):      # cat in a box, twice
        B(j, x, .95, x + w, 2.35, 'd8a45c')
        P(j, poly((x, 2.35), (x - .35, 2.75), (x + .75, 2.75), (x + 1.1, 2.35)), 'c08a48')
        y = 2.62
        c = x + 1.45
        for q in (-1, 1):
            P(j, poly((c + q * .14, y + .3), (c + q * .44, y + .1), (c + q * .42, y + .62)), 'f2f0ea')
        P(j, ell(c, y, .48, .40), 'f2f0ea')
        for q in (-1, 1):
            if a:
                for u in (-1, 1):
                    P(j, poly((c + q * .18 - .09, y + .02 - u * .09), (c + q * .18 - .06, y + .05 - u * .09), (c + q * .18 + .09, y + .08 + u * .09), (c + q * .18 + .06, y + .05 + u * .09)), k, 0)
            else:
                P(j, ell(c + q * .18, y + .05, .055, .07), k, 0)
        B(j, c - .1, y - .17, c + .1, y - .14, k, 0)
        T(j, ('ALIVE', 'DEAD')[a], x + w / 2, 1.55, .52, ('2f8a3a', 'c0302a')[a])
    T(j, '+', -3.18, 1.7, .9, k)
    T(j, '= EASY', 1.35, 1.7, .62, k)
    f = joint(None, (0, 0, 0))
    h, _ = adult(f, 4.5, -3.0, 'f0c49c', '4a3022', '1d1b26', '46587a', m='yell', look=(-.06, .0), beard=('4a3022', 1.55), style='long', arms=('out', 'up'), z=4)
    pepe(f, .9, -3.75, 'shut', look=(.09, .04), lidh=.2, z=5)
    apu(f, -1.5, -3.8, 'sad', look=(-.02, .10), z=5)
    bonk(f, -3.9, -3.75, 'shut', look=(.08, .05), suit='34507e', z=5)
    chill(f, -6.3, -3.7, look=(.06, .04), z=5)
    return -.3, .1, 14.0


def f_door(o):
    j = room('a4dccc', 'c4ccc8', -1.0, '5cb09c')
    B(j, -12, .4, 12, .62, '5cb09c', 0)
    B(j, -1.35, -1.0, 1.35, 3.6, 'd0a468')
    B(j, -.6, 1.3, .6, 2.7, '2c3444')
    T(j, '204', 0, 3.1, .40, '3a4a46')
    B(j, -5.9, 1.5, -2.3, 3.3, 'f4f2ea')
    T(j, 'PRAY FOR', -4.1, 2.75, .52, 'd8322c')
    T(j, 'BRAYDEN', -4.1, 2.10, .72, 'd8322c')
    f = joint(None, (0, 0, 0))
    adult(f, 4.9, -2.3, 'b87a4c', '1e1a1a', 'f4f6f6', '4a78b4', m='talk', look=(-.08, -.04), collar='8fd0e0', arms=('half', 'down'), z=2, coat=1)
    pepe(f, 1.25, -3.3, 'yell', look=(.09, .04), arms=('out', 'out'), lidh=.04, mad=.22, z=5)
    apu(f, -1.25, -3.35, 'yell', look=(.08, .04), arms=('up', 'down'), z=4.6)
    bonk(f, -3.8, -3.3, 'yell', look=(.08, .04), arms=('down', 'up'), suit='34507e', z=4.4)
    chill(f, -6.1, -3.25, look=(.05, .0), z=4.2)
    return -.4, -.05, 14.0


F = dict(office=f_office, hospital=f_hospital, apple=f_apple, cook=f_cook, google=f_google, solana=f_solana, door=f_door)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for n in a[1:] or F:
        N[0] = 0
        cut.MAT.clear(), cut.FONT.clear()
        sc, cam = setup()
        x, y, w = F[n](0)
        snap(sc, cam, f'{a[0]}/{n}.png', x, y, w)
        print('OK', n)
