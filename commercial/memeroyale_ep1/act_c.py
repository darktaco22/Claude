"""Act C: Pepe against the Troll, on the roof under the neon sign."""
import math

import numpy as np

from core import Duel, P, Shot, ease, mix, plate, shot, snap
from talk import talk

SUN = dict(sun=(262, 22))                                     # low light from the west: long shadows that will give him away


def X():
    import ecomp
    return ecomp


def F():
    import efx
    return efx


def neon(c, img, a=.4):
    return c.glow(img, (-1.9, 8.1, 4.3), 5.5, 'ff4a90', a, matte=c.chars)


def noshadow(s, names):
    for n in names:
        for o in s.rigs[n].t.meshes:
            o.visible_shadow = False


def copies(n, r, spin=0.0, a0=0.0, real=2, pose=('cool', 'laugh1', 'cool2', 'laugh2', 'cool'), sp=1.0, **k):
    """A ring of Trolls round the origin, facing in. Only t<real> throws a shadow (see prep)."""
    import poses
    o = []
    for i in range(n):
        a = lambda f, i=i: a0 + i / n * 360 + spin * f
        A_, B_ = pose[i % len(pose)], {'cool': 'cool2', 'cool2': 'cool', 'laugh1': 'laugh2', 'laugh2': 'laugh1'}.get(pose[i % len(pose)], pose[i % len(pose)])
        keys = [(j * 9, poses.key('troll', (A_, B_)[j % 2])) for j in range(12)]
        o.append(P('troll', lambda f, a=a: (math.sin(math.radians(a(f))) * r, math.cos(math.radians(a(f))) * r, 0), lambda f, a=a: a(f) + 180, name=f't{i}', keys=keys, id=[2, 10, 11, 12, 13, 14][i], **k))
    return o


@shot
class c01(Duel):
    """The roof. Pepe drops in."""
    bars, size, subj, rate = 1.25, 'EWS', 'both', 2
    look = SUN
    CAM = [(0, (-8.4, -15.5, 5.6), (-.6, 1.5, 2.5), 28, -3), (1, (-7.2, -14.2, 4.9), (-.6, 1.5, 2.4), 28, -3, 'lin')]
    SHEET = dict(pepe=[(0, 'fall', (-6.2, 0, 9), dict(pitch=10)), (14, 'fall', (-3.0, 0, .5), dict(pitch=0), 'in_'), (16, 'land', (-2.8, 0, 0), {}, 'lin'), (34, 'land', (-2.8, 0, 0)), (46, 'guard', (-2.8, 0, 0))],
                 troll=[(0, 'cool', (2.6, 0, 0), dict(h=200)), (26, 'cool2', (2.6, 0, 0), dict(h=230)), (40, 'cool', (2.6, 0, 0), dict(h=270))])

    def fx(s, c):
        E = X()
        img = neon(c, c.base(), .32)
        k = c.n - 16
        if k >= 0:
            x, y = c.cam((-2.8, 0, 0))
            L = E.Layer()
            E.smoke(L.c, E.dust(4, x, y, 260, 60, k / 22, 11), lit='ffd8c8', mid='c87a88', ink='4a1a38')
            E.ring(L.c, x, y, 40 + 34 * k, 14 * max(0, 1 - k / 10), 'fff0e0', 1, .30)
            img = E.over(img, L, c.m[..., 1] if k < 14 else None)
        c.bump(16, 0, 30)
        return c.finish(c.motes(img, 'ember', 36, 11))


@shot
class c02(Shot):
    """He knows who this is. It is the funniest thing he has ever seen."""
    bars, size, subj, set, light, rate = 1.25, 'MS', 'troll', 'roof', 'red', 2
    look = dict(sun=(200, 34), rim=('ff7ab0', 60, 7))
    CAM = [(0, (-1.5, -1.9, 1.15), (.10, 0, 1.38), 40, -6), (1, (-1.25, -1.6, 1.12), (.12, 0, 1.40), 40, -6, 'lin')]

    def cast(s):
        import poses
        K = lambda q: poses.key('troll', q)
        return [P('troll', (0, 0, 0), 262, id=1, fist=False, keys=[(0, K('cool')), (5, K('point'), 'out2'), (22, K('point'))] + [(26 + 5 * i, K('laugh2' if i % 2 == 0 else 'laugh1'), 'io') for i in range(8)])]

    def fx(s, c):
        E = X()
        img = neon(c, c.base(), .5)
        L = E.Layer()
        for i, (x, y, z, r) in enumerate(((330, 260, 150, -12), (1650, 330, 170, 10), (300, 720, 130, 6), (1660, 760, 140, -8))):
            k = E.V.pop(c.n, 24 + i * 4)
            if k:
                E.big(L, 'ハハ', x + 6 * math.sin(c.t + i), y, z * k, 'fff3cf', out2='4a1238', rot=r)
        return c.finish(E.over(img, L, c.chars))


class _eyes(Shot):
    size, subj, set, light, rate, bars = 'ECU', 'eyes', None, 'red', 2, .5


@shot
class c03(_eyes):
    """Eyes against eyes."""
    look = dict(sun=(60, 36), rim=('ff5a4a', 100, 7))
    CAM = [(0, (1.05, .30, 1.26), (0, 0, 1.24), 74, 0), (1, (1.0, .22, 1.26), (0, 0, 1.24), 78, 0, 'lin')]

    def cast(s):
        return [P('pepe', (0, 0, 0), 78, sp=.4, face='angry', turn={'Head': (-4, 0, 0)})]

    def fx(s, c):
        E, f = X(), F()
        q = c.alt('c03t')
        out = E.np.zeros((E.H, E.W, 3), E.np.float32) + E.hexc('17131f')
        u = E.snap((c.n + 1) / 6)
        for i, (p, cols) in enumerate(((c, [(0, '1a6a4a'), (1, '0c2a3a')]), (q, [(0, '7a1a3a'), (1, '2a0a24')]))):
            bg = E.V.speedbg(p, cols, ['ffffff', cols[0][1]], 0, 26)
            im = p.finish(p.behind(None, bg), vig=0)
            im = E.np.roll(im, -270 if i == 0 else 270, 0)
            dx = int((1 - u) * 1900) * (1 if i else -1)
            im = E.np.roll(im, dx, 1)
            pts = [(-20, -20), (1940, -20), (1940, 470), (-20, 590)] if i == 0 else [(-20, 606), (1940, 486), (1940, 1100), (-20, 1100)]
            m, _ = f.panel(None, pts)
            out = out * (1 - m) + im * m
        return out


@plate('c03')
class c03t(_eyes):
    look = dict(sun=(300, 36), rim=('ff5a4a', 60, 7))
    CAM = [(0, (-1.05, -.05, 1.52), (0, 0, 1.55), 64, 0), (1, (-1.0, .02, 1.52), (0, 0, 1.55), 68, 0, 'lin')]

    def cast(s):
        return [P('troll', (0, 0, 0), 270, sp=.4)]


@shot
class c04(Duel):
    """Launch: straight down the lens."""
    bars, size, subj = .75, 'WS', 'both'
    look = SUN
    CAM = [(0, (2.6, -1.0, .42), (-3, .1, .9), 20, 6), (.45, (2.5, -.95, .40), (-3, .1, .9), 20, 6), (1, (2.3, -.85, .45), (-.5, 0, 1.15), 18, -8, 'in_')]
    SHEET = dict(pepe=[(0, 'guard', (-4.4, 0, 0)), (9, 'crouch', (-4.5, 0, 0), {}, 'out2'), (13, 'crouch', (-4.55, 0, 0)), (16, 'dash', (-3.6, 0, .22), dict(pitch=14), 'in_'), (32, 'hookwind_m', (1.35, 0, .25), dict(pitch=6), 'lin')],
                 troll=[(0, 'dodge0', (3.9, .75, 0)), (33, 'dodge0', (3.9, .75, 0))])

    def fx(s, c):
        E = X()
        img = neon(c, c.base(), .3)
        k = c.n - 14
        L = E.Layer()
        if k >= 0:
            x, y = c.cam((-4.5, 0, 0))
            E.smoke(L.c, E.dust(9, x, y, 460, 100, k / 20, 12), lit='ffd8c8', mid='c87a88', ink='4a1a38')
            img = E.over(img, L, c.chars)
            L = E.Layer()
            x, y = c.px('pepe', 'Spine1')
            E.focus(L.c, x, y, c.slow, 'ffffff', 70, 420 + 10 * k, 240, a=min(.75, k / 8))
            img = E.over(img, L, c.chars)
        c.bump(14, -20, 18)
        c.shake(2 + max(0, k) * .5)
        return c.finish(img)


@shot
class c05(Duel):
    """Six punches. Hands behind his back."""
    bars, size, subj = 1.25, 'MS', 'both'
    look = dict(sun=(150, 34))
    CAM = [(0, (-.15, -4.0, 1.05), (-.05, 0, 1.08), 34, -4), (1, (.75, -3.7, .95), (.65, 0, 1.12), 34, 5, 'lin')]
    N = [6, 14, 21, 28, 35, 43]
    SHEET = dict(pepe=[(0, 'hookwind_m', (-1.25, 0, 0)), (6, 'punchL', (-.92, 0, 0), {}, 'out'), (9, 'punchL', (-.90, 0, 0)), (14, 'punchR', (-.72, 0, 0), {}, 'out'), (17, 'punchR', (-.70, 0, 0)), (21, 'upR_m', (-.52, 0, 0), {}, 'out'), (24, 'upR_m', (-.50, 0, 0)),
                       (28, 'punchR', (-.30, 0, 0), {}, 'out'), (31, 'punchR', (-.28, 0, 0)), (35, 'punchL', (-.12, 0, 0), {}, 'out'), (38, 'punchL', (-.10, 0, 0)), (43, 'upR_m', (.10, 0, 0), {}, 'out'), (54, 'upR_m', (.13, 0, 0))],
                 troll=[(0, 'dodge0', (.30, 0, 0)), (5, 'dodgeR', (.42, -.24, 0), {}, 'out'), (9, 'dodgeR', (.42, -.24, 0)), (13, 'dodgeL', (.62, .24, 0), {}, 'out'), (17, 'dodgeL', (.62, .24, 0)), (20, 'dodgeB', (.92, 0, 0), {}, 'out'), (24, 'dodgeB', (.92, 0, 0)),
                        (27, 'dodgeR', (1.05, -.24, 0), {}, 'out'), (31, 'dodgeR', (1.05, -.24, 0)), (34, 'dodgeL', (1.25, .24, 0), {}, 'out'), (38, 'dodgeL', (1.25, .24, 0)), (42, 'dodgeB', (1.56, 0, 0), {}, 'out'), (54, 'dodgeB', (1.60, 0, 0))])

    def fx(s, c):
        E = X()
        bg = E.V.speedbg(c, [(0, '3a1040'), (.55, 'a82a50'), (1, 'ff7a5a')], ['ffb0a0', 'ffffff', '7a1a48'], -4, 60)
        k = E.np.clip(c.n / 6, 0, 1)
        img = c.behind(None, c.sky() * (1 - k) + bg * k) if k < 1 else c.rgb * c.chars[..., None] + bg * (1 - c.chars[..., None])
        L = E.Layer()
        for i, f in enumerate(s.N):
            q = c.n - f
            if -2 <= q < 5:
                side = 'Right' if i in (1, 3) else 'Left'
                E.V.smear(c, L, 'pepe', side, 'fff3d8', '8cff8a', prev=max(0, f - 5), w=.10, back=1.15) if q < 3 else None
                x, y = c.px('pepe', side + 'Hand')
                E.ring(L.c, x + 40, y, 60 + q * 60, 22 * max(0, 1 - q / 5), 'ffffff', .9, 1.4)
        img = E.over(img, L, c.m[..., 2])
        for i, f in enumerate(s.N):                            # where he just was
            q = c.n - f
            if 0 <= q < 6:
                p, m = c.load(max(0, f - 6))[1::2] if False else (c.rgb, c.m[..., 2])
                img = E.V.ghost(c, img, p * m[..., None], m, (60 if i % 2 else -60) * (1 - q / 6), -10, 'ff5a8a', .5 * (1 - q / 6))
        L = E.Layer()
        for i, f in enumerate(s.N):
            z = E.V.pop(c.n, f, 6)
            if z:
                E.big(L, 'スッ', (1500, 1620, 1450, 1640, 1500, 1580)[i], (250, 420, 200, 330, 500, 240)[i], 130 * z, 'fff3cf', out2='4a1238', rot=(-8, 6)[i % 2])
        c.shake(4)
        return c.finish(E.over(img, L))


@shot
class c06(Duel):
    """The big one hits nothing. Then the foot, from behind."""
    bars, size, subj = 1.0, 'MS', 'both'
    look = dict(sun=(155, 32))
    GONE, HIT = 13, 27
    CAM = [(0, (.4, -4.5, 1.0), (.35, 0, 1.05), 32, 4), (.36, (.45, -4.4, 1.0), (.40, 0, 1.05), 32, 4), (.52, (-.15, -4.6, .85), (-.25, 0, 1.0), 30, -5, 'io'), (1, (.5, -4.2, .8), (.5, 0, 1.0), 30, -7, 'out2')]
    SHEET = dict(pepe=[(0, 'hookwind_m', (-.35, 0, 0)), (8, 'hookwind_m', (-.42, 0, 0)), (12, 'hook_m', (.12, 0, 0), {}, 'out'), (22, 'hook_m', (.16, 0, 0), dict(face='shock')), (27, 'backhit', (.18, 0, .06), dict(face='shock'), 'lin'), (30, 'backhit', (.22, 0, .10), dict(face='hurt')), (43, 'backhit', (3.4, 0, .55), dict(face='hurt', pitch=30), 'out2')],
                 troll=[(0, 'cool', (.95, 0, 0)), (13, 'cool2', (.98, 0, 0)), (14, 'kickwind', (-1.25, 0, 0), dict(h=90), 'hold'), (22, 'kickwind', (-1.25, 0, 0), dict(h=90)), (27, 'kick', (-.80, 0, 0), dict(h=90), 'in_'), (43, 'kick', (-.74, 0, 0), dict(h=90))])
    HITS = {27: ('troll', 'RightFoot', 'pepe', 'Spine1', (-.16, 0, -.06))}

    def fx(s, c):
        E, f = X(), F()
        k = c.n - s.HIT
        if k in (0, 1, 2):
            x, y = c.px('troll', 'RightFoot')
            return E.V.impact(c, x, y, hot=('ffffff', 'ffffff', 'ff5a8a')[k], seed=k // 2)
        img = neon(c, c.base(), .4)
        g = c.n - s.GONE
        if 0 <= g < 7:
            p = c.load(s.GONE - 1)
            if s.hold(s.GONE - 1) == s.GONE - 1:
                m = p[3][..., 2]
                img = E.V.slices(c, img, p[1] * m[..., None], m, g + 1, 5, 'ff7ab0')
        L = E.Layer()
        if 12 <= c.n < 17:
            E.V.smear(c, L, 'pepe', 'Left', 'fff3d8', '8cff8a', prev=8, w=.12)
        z = E.V.pop(c.n, s.GONE + 1, 9)
        if z:
            E.big(L, 'フッ', 1560, 330, 170 * z, 'fff3cf', out2='4a1238', rot=8)
        if k > 2:
            x, y = c.cam((-.05, 0, 1.0))
            E.ring(L.c, x, y, 120 + 80 * k, 46 * max(0, 1 - k / 13), 'ffffff', 1, 1.0)
            E.sparks(L.c, x, y, 8, k / 15, 16, 620, 'ffd0e0', 13)
            E.focus(L.c, x, y, c.slow, 'ffffff', 60, 560, 200, a=max(0, .8 - k / 14))
            z = E.V.pop(c.n, s.HIT + 3)
            E.big(L, 'ドガッ', 1530, 880, 230 * min(z, 1.2), 'fff3cf', out2='e8433f', rot=-10)
        img = E.over(img, L, c.chars if k < 0 else None)
        c.bump(s.HIT, 60, 10, 4)
        if k > 0:
            c.shake(16 * math.exp(-k / 7))
        return c.finish(img)


@shot
class c07(Shot):
    """Across the roof on his face."""
    bars, size, subj, set, light, rate = .75, 'WS', 'pepe', 'roof', 'red', 1
    look = SUN
    CAM = [(0, (7.4, -4.6, .5), (1.2, -1.0, .8), 26, 5), (1, (7.1, -4.7, .45), (4.4, -2.2, .5), 26, -3, 'out2')]

    def cast(s):
        import poses
        K = lambda q: poses.key('pepe', q)
        X0 = lambda n: (mix(-2.5, 4.4, snap(n / 24, 2.2)), mix(.4, -2.3, snap(n / 24, 2.2)), max(0, .55 - n * .075) + (.16 * math.sin(math.pi * min(1, max(0, (n - 8) / 7))) if n > 8 else 0))
        return [P('pepe', X0, lambda n: 111, fist=True, face=lambda n: 'hurt' if n < 26 else 'grit', pitch=lambda n: mix(38, 0, ease((n - 14) / 10)),
                  keys=[(0, K('backhit')), (9, K('fall')), (18, K('land'), 'io'), (33, K('land'))])]

    def fx(s, c):
        E = X()
        img = c.base()
        L = E.Layer()
        for i in range(8):
            f0 = 6 + i * 2.4
            if c.n >= f0:
                p = s.cast_pos(f0)
                x, y = c.cam((p[0], p[1], 0))
                z = c.cam.scale((p[0], p[1], 0))
                E.smoke(L.c, E.dust(20 + i, x, y, z * .7, z * .20, (c.n - f0) / 20, 6), lit='ffd8c8', mid='c87a88', ink='4a1a38')
        img = E.over(img, L, c.chars)
        L = E.Layer()
        if c.n < 14:
            E.streaks(L.c, c.slow, ['ffffff', 'ffb0a0'], 30, 8, a=.5 * (1 - c.n / 14))
        x, y = c.px('pepe', 'Hips')
        E.V.debris(L, 9, x - 100, y + 60, c.u, 14, 700, 420, 24)
        z = E.V.pop(c.n, 7)
        if z:
            E.big(L, 'ズザァァ', 620, 230, 190 * z, 'fff3cf', out2='e8433f', rot=5)
        c.shake(9 * math.exp(-c.n / 12))
        return c.finish(E.over(img, L))

    def cast_pos(s, n):
        return (mix(-2.5, 4.4, snap(n / 24, 2.2)), mix(.4, -2.3, snap(n / 24, 2.2)))


class Ring(Shot):
    set, light = 'roof', 'red'
    look = SUN
    REAL = 't2'

    def prep(s, E):
        noshadow(s, [n for n in s.rigs if n[0] == 't' and n != s.REAL])


@shot
class c08(Ring):
    """One becomes five. The camera goes round with them."""
    bars, size, subj, rate = 1.25, 'WS', 'pepe+trolls', 1

    def cam(s, n):
        u = n / max(1, s.n - 1)
        a = math.radians(205 - 95 * u)
        return dict(loc=(math.sin(a) * 4.7, math.cos(a) * 4.7, 3.1 - .4 * u), look=(0, 0, .80), lens=23, roll=-6 + 10 * u)

    def cast(s):
        import poses
        K = lambda q: poses.key('pepe', q)
        return [P('pepe', (0, 0, 0), lambda n: 90 + 70 * math.sin(n * .11), id=1, fist=True, face='grit', keys=[(0, K('land')), (12, K('guard'), 'out2'), (30, K('guard2')), (55, K('guard'))])] + copies(5, 2.7, 1.1, 20)

    def fx(s, c):
        E = X()
        img = neon(c, c.base(), .4)
        if c.n < 12:                                           # they split off from one another
            for q in (-1, 1):
                img = E.V.ghost(c, img, c.rgb * c.chars[..., None], c.chars, q * 260 * (1 - c.n / 12), 0, 'ff7ab0', .45 * (1 - c.n / 12))
        L = E.Layer()
        for i in range(5):
            p = c.px(f't{i}', 'Head', 1)
            if c.cam.z(c.j(f't{i}', 'Head')) > .4 and c.n > 10 + i * 6:
                E.big(L, 'ハハ', p[0] + 70, p[1] - 60, 74, 'fff3cf', out2='4a1238', rot=(-10, 8, -5, 12, -8)[i])
        return c.finish(E.over(img, L))


@shot
class c09(Duel):
    """From the right, from behind, from the left. Quarter bars."""
    bars, size, subj = 1.0, 'MS', 'both'
    look = dict(sun=(155, 32))
    CUT = [0, 15, 30]
    SHEET = dict(pepe=[(0, 'guard', (0, 0, 0), dict(face='grit')), (5, 'guard', (0, 0, 0), dict(face='grit')), (7, 'facehit', (-.05, 0, 0), dict(face='hurt'), 'lin'), (14, 'facehit', (-.42, 0, 0), dict(face='hurt')),
                       (15, 'guard2', (0, 0, 0), dict(face='grit'), 'hold'), (20, 'guard2', (0, 0, 0), dict(face='grit')), (22, 'backhit', (.05, 0, .04), dict(face='hurt'), 'lin'), (29, 'backhit', (.42, 0, .12), dict(face='hurt')),
                       (30, 'guard', (0, 0, 0), dict(face='grit'), 'hold'), (35, 'guard', (0, 0, 0), dict(face='grit')), (37, 'belly', (-.04, 0, 0), dict(face='shock'), 'lin'), (43, 'belly', (-.12, 0, .04), dict(face='hurt'))],
                 troll=[(0, 'kickwind', (1.9, 0, 0)), (7, 'punch', (.95, 0, 0), {}, 'in_'), (14, 'punch', (.88, 0, 0)), (15, 'kickwind', (-1.9, 0, 0), dict(h=90), 'hold'), (22, 'kick', (-1.0, 0, 0), dict(h=90), 'in_'), (29, 'kick', (-.94, 0, 0), dict(h=90)),
                        (30, 'kickwind', (1.8, 0, 0), dict(h=270), 'hold'), (37, 'kick', (1.05, 0, 0), dict(h=270), 'in_'), (43, 'kick', (1.02, 0, 0), dict(h=270))])
    HITS = {7: ('troll', 'RightHand', 'pepe', 'Head', (.13, 0, .17)), 22: ('troll', 'RightFoot', 'pepe', 'Spine1', (-.16, 0, -.06)), 37: ('troll', 'RightFoot', 'pepe', 'Spine', (.24, 0, .06))}

    def cam(s, n):
        i = sum(n >= q for q in s.CUT) - 1
        u = (n - s.CUT[i]) / 14
        L_, K_, l, r = [((-1.7, -2.4, .75), (.10, 0, 1.12), 30, 10), ((1.9, -2.7, 1.55), (-.15, 0, .95), 32, -12), ((-.35, -2.7, .60), (.10, 0, .92), 34, 5)][i]
        return dict(loc=tuple(a + (b - a) * .10 * u for a, b in zip(L_, K_)), look=K_, lens=l, roll=r)

    def fx(s, c):
        E = X()
        i = sum(c.n >= q for q in s.CUT) - 1
        h = list(s.HITS)[i]
        k = c.n - h
        x, y = c.px('troll', s.HITS[h][1])
        if k == 0 or (k == 1 and i == 1):
            return E.V.impact(c, x, y, hot='ffffff', seed=i)
        img = neon(c, c.base(), .3)
        L = E.Layer()
        E.streaks(L.c, c.slow, ['ffffff', 'ff9ab0'], 26, (-8, 12, 4)[i], a=.45)
        img = E.over(img, L, c.chars)
        L = E.Layer()
        if k > 0:
            if k < 5:
                E.burst(L.c, x, y, 250 * E.snap(k / 4), c.seed, n=11)
            E.sparks(L.c, x, y, 5 + i, k / 9, 13, 460, 'ffe0b0', 11)
            z = E.V.pop(c.n, h + 1)
            E.big(L, ('バキッ', 'ドゴッ', 'ドスッ')[i], (1500, 430, 1500)[i], (260, 270, 820)[i], 190 * z, 'fff3cf', out2='e8433f', rot=(9, -9, -6)[i])
        c.bump(h, (-46, 46, -30)[i], (8, 8, -24)[i], 3)
        if k >= 0:
            c.shake(12 * math.exp(-k / 5))
        return c.finish(E.over(img, L))


@shot
class c10(Ring):
    """Down on one knee, in the middle of all that laughter."""
    bars, size, subj, rate = .75, 'MLS', 'pepe', 2
    CAM = [(0, (1.80, -1.52, .50), (.12, -.10, .86), 27, 6), (1, (1.68, -1.42, .48), (.12, -.10, .88), 27, 6, 'lin')]

    def cast(s):
        import poses
        K = lambda q: poses.key('pepe', q)
        return [P('pepe', (0, 0, 0), 120, id=1, fist=True, face='hurt', keys=[(0, K('belly')), (6, K('knee'), 'out2'), (20, K('knee2')), (33, K('knee'))])] + copies(5, 2.2, 0, 20, pose=('laugh1', 'laugh2', 'laugh1', 'laugh2', 'laugh1'))

    def fx(s, c):
        E = X()
        img = neon(c, c.base(), .3)
        L = E.Layer()
        for i, (x, y, z, r) in enumerate(((280, 220, 150, -12), (1640, 240, 170, 10), (260, 760, 130, 8), (1660, 800, 150, -8), (960, 150, 120, 3))):
            E.big(L, 'ゲラ', x + 7 * math.sin(c.t * 1.3 + i), y + 5 * math.cos(c.t + i), z, 'fff3cf', out2='4a1238', rot=r)
        img = E.over(img, L)
        L = E.Layer()
        E.focus(L.c, 960, 560, c.slow, '1c0818', 50, 640, 200, a=.6)
        return c.finish(E.over(img, L, c.chars))


@shot
class c11(Shot):
    """Silence. His eyes go to the floor."""
    bars, size, subj, set, light, rate = 1.0, 'ECU', 'pepe', 'roof', 'red', 3
    look = dict(sun=(250, 24), stint=(.42, .40, .62), rim=('ffb0a0', 60, 5))
    CAM = [(0, (-.86, -1.02, .36), (-.44, -.40, .52), 50, -4), (1, (-.80, -.93, .32), (-.45, -.41, .47), 50, -4, 'lin')]

    def cast(s):
        import poses
        a, b = poses.key('pepe', 'knee2'), poses.key('pepe', 'knee')
        return [P('pepe', (0, 0, 0), 215, id=1, face=lambda n: 'hurt' if n < 9 else 'grit' if n < 20 else 'calm', keys=[(0, a), (16, a), (28, b), (44, b)])]

    def fx(s, c):
        E = X()
        img = c.finish(c.base(), bloom=.2)
        g = (img @ E.np.array([.3, .59, .11], E.np.float32))[..., None]
        k = E.ease(c.n / 8) * .55                             # the noise drops out, and so does the colour round him
        m = c.chars[..., None]
        img = img * (1 - k * (1 - m * .7)) + g * E.np.array([.72, .78, 1.0], E.np.float32) * k * (1 - m * .7)
        L = E.Layer()
        f = c.n - 6
        if f >= 0:                                             # one drop of sweat
            x, y = c.px('pepe', 'Head', 1)
            y = y + 210 + f * f * .9
            L.c.drawPath(E.poly([(x + 236, y - 34), (x + 252, y), (x + 236, y + 16), (x + 220, y)]), E.fill('dff4ff'))
        return E.over(img, L)


@shot
class c12(Ring):
    """From straight above. Five of them. One shadow."""
    bars, size, subj, rate = 1.25, 'TOP', 'trolls', 2
    look = dict(sun=(262, 17), sset='3a1c48')
    CAM = [(0, (0, -.4, 10.5), (0, 0, 0), 32, 0), (.4, (0, -.4, 10.0), (.1, 0, 0), 32, 6, 'lin'), (.62, (1.7, -2.6, 5.6), (1.6, -2.2, 0), 34, 10, 'io'), (1, (1.7, -2.6, 5.2), (1.6, -2.2, 0), 34, 12, 'lin')]

    def cast(s):
        import poses
        K = lambda q: poses.key('pepe', q)
        return [P('pepe', (0, 0, 0), 120, id=1, keys=[(0, K('knee')), (54, K('knee2'))])] + copies(5, 2.4, 0, 0)

    def fx(s, c):
        E, f = X(), F()
        img = c.base()
        k = E.snap((c.n - 24) / 8)
        if k > 0:
            p = E.np.array(c.j('t2', 'Hips')) * (1, 1, 0)
            x, y = c.cam(p + (.75, .10, 0))
            d = E.np.zeros((E.H, E.W), E.np.float32)
            E.cv2.circle(d, (int(x), int(y)), int(1.75 * c.cam.scale(p) + 1400 * (1 - k)), 1.0, -1)
            d = E.cv2.GaussianBlur(d, (0, 0), 30)[..., None]
            img = img * (1 - .62 * k * (1 - d))
        img = c.finish(img)
        L = E.Layer()
        if c.n >= 24:
            z = E.V.pop(c.n, 24)
            E.big(L, '！', 1660, 330, 330 * z, 'fff3cf', out2='e8433f', rot=8)
        return E.over(img, L)


@shot
class c13(Shot):
    """'Found you.'"""
    bars, size, subj, set, light, rate = .75, 'CU', 'pepe', 'roof', 'red', 2
    look = dict(sun=(230, 30), rim=('8dff9a', 90, 8))
    CAM = [(0, (.34, -1.34, .50), (.0, -.46, .75), 44, -8), (1, (.29, -1.18, .48), (.0, -.46, .77), 44, -8, 'out2')]

    def cast(s):
        import poses
        a, b = poses.key('pepe', 'knee'), poses.key('pepe', 'kneeup')
        return [P('pepe', (0, 0, 0), 165, id=1, fist=True, face=talk('c13', 'PEPE', 'smile', {0: 'calm', 7: 'smile'}), keys=[(0, a), (3, a), (12, b, 'out2'), (33, b)])]

    def fx(s, c):
        E, f = X(), F()
        img = neon(c, c.base(), .3)
        img = E.X.aura(c.chars, c.t, 90, 26) if False else img
        img = c.finish(c.motes(img, 'spark', 34, 4, None, 1.3))
        e = c.eye('pepe')
        if e and 10 <= c.n < 26:
            img = f.glint(img, *e[0], (c.n - 10) / 16, .8, '9affb0')
        return img


@shot
class c14(Ring):
    """Straight through the ones that are not there."""
    bars, size, subj, rate = .75, 'WS', 'pepe+trolls', 1
    CAM = [(0, (-4.2, .55, .95), (2, 0, 1.0), 20, -7), (.3, (-4.0, .5, .9), (2, 0, 1.0), 20, -7), (1, (-.5, .45, .85), (4, 0, 1.1), 20, 6, 'in_')]
    XS = (-.2, 1.2, 2.4)

    def cast(s):
        import poses
        K = lambda q: poses.key('pepe', q)
        T = lambda q: poses.key('troll', q)
        px = lambda n: mix(-2.2, 3.4, ease((n - 7) / 27) ** 1.3)
        o = [P('pepe', lambda n: (px(n), 0, .05 if n > 8 else 0), 90, id=1, fist=True, face='angry', keys=[(0, K('kneeup')), (6, K('crouch')), (9, K('dash'), 'in_'), (28, K('dash')), (33, K('upwind_m'), 'io')])]
        for i, x in enumerate(s.XS):
            o.append(P('troll', (x, (.5, -.55, .45)[i], 0), 270, name=f't{i + (0 if i < 2 else 1)}', id=10 + i, keys=[(0, T('laugh1')), (8, T('laugh2')), (16, T('laugh1')), (24, T('laugh2'))], hide=lambda n, x=x: px(n) > x - .45))
        return o + [P('troll', (4.6, 0, 0), 270, name='t2', id=2, keys=[(0, T('laugh1')), (8, T('laugh2')), (16, T('cool')), (22, T('shocked'), 'out')])]

    def fx(s, c):
        E = X()
        img = neon(c, c.base(), .3)
        L = E.Layer()
        px = lambda n: mix(-2.2, 3.4, ease((n - 7) / 27) ** 1.3)
        for i, x in enumerate(s.XS):
            n0 = next((q for q in range(40) if px(q) > x - .45), 99)
            k = c.n - n0
            p = (x, (.5, -.55, .45)[i], 1.0)
            if 0 <= k < 14 and c.cam.z(p) > .3:
                q, z = c.cam(p), min(700, c.cam.scale(p))
                g = E.np.random.default_rng(i)
                E.smoke(L.c, [(q[0] + g.uniform(-.4, .4) * z * (1 + k * .08), q[1] + g.uniform(-.7, .6) * z - k * 5, z * g.uniform(.20, .34) * (1 - k / 15)) for _ in range(9)], lit='fff0f4', mid='e8a8c0', ink='5a1a48')
        E.streaks(L.c, c.slow, ['ffffff', 'ff9ab0'], 30, 2, a=.5 * E.ease((c.n - 6) / 6))
        img = E.over(img, L, c.m[..., 1])
        L = E.Layer()
        x, y = c.px('t2', 'Head')
        E.focus(L.c, x, y, c.slow, 'ffffff', 60, 460, 200, a=.6 * E.ease((c.n - 12) / 8))
        c.shake(3 + 6 * c.u)
        return c.finish(E.over(img, L, c.chars))


@shot
class c15(Duel):
    """Right in front of him. Very low. Smiling."""
    bars, size, subj, rate = .5, 'MCU', 'both', 2
    look = dict(sun=(200, 34), rim=('8dff9a', 90, 8))
    CAM = [(0, (-1.35, -1.75, .42), (.12, 0, 1.0), 24, 11), (1, (-1.25, -1.6, .40), (.12, 0, 1.02), 24, 11, 'lin')]
    SHEET = dict(pepe=[(0, 'dash', (-1.2, 0, 0), dict(face='angry')), (5, 'upwind_m', (-.44, 0, 0), dict(face='smile'), 'out'), (21, 'upwind_m', (-.42, 0, 0), dict(face='smile'))], troll=[(0, 'cool', (.42, 0, 0)), (7, 'shocked', (.46, 0, 0), {}, 'out'), (21, 'shocked', (.48, 0, 0))])

    def fx(s, c):
        E, f = X(), F()
        img = neon(c, c.base(), .3)
        x, y = c.px('pepe', 'LeftHand')
        img = c.glow(img, (x, y), 260 + 60 * c.u, '5cff8a', .8, False)
        L = E.Layer()
        for i in range(4):
            a = c.t * 1.1 + i * 1.57
            E.X.bolt(L.c, (x, y), (x + math.cos(a) * 200, y + math.sin(a) * 170), c.seed + i, 9)
        img = c.finish(E.over(img, L))
        return f.glint(img, x, y, c.n / 18, .8, '9affb0')


@shot
class c16(Duel):
    """The uppercut."""
    bars, size, subj = 1.25, 'MS', 'both'
    look = dict(sun=(150, 34), rim=('8dff9a', 90, 8))
    HIT = 7
    CAM = [(0, (.95, -3.2, .55), (.05, 0, 1.05), 28, 4), (.12, (.95, -3.1, .5), (.05, 0, 1.15), 28, 4), (.55, (.85, -2.6, .42), (.05, 0, 1.45), 28, 9, 'lin'), (1, (.6, -3.6, .35), (0, 0, 2.4), 24, -6, 'in_')]
    SHEET = dict(pepe=[(0, 'upwind_m', (-.42, 0, 0), dict(face='angry')), (4, 'upwind_m', (-.42, 0, 0), dict(face='angry')), (7, 'upperhit_m', (-.25, 0, 0), dict(face='angry'), 'in_'), (12, 'upperhit_m', (-.24, 0, 0), dict(face='angry')), (30, 'upper_m', (-.18, 0, .10), dict(face='angry'), 'io'), (38, 'upper_m', (-.12, 0, .75), dict(face='shout'), 'out2'), (54, 'upper_m', (-.10, 0, .85), dict(face='shout'))],
                 troll=[(0, 'shocked', (.46, 0, 0)), (4, 'shocked', (.46, 0, 0)), (7, 'uphit', (.42, 0, .02), {}, 'in_'), (12, 'uphit', (.43, 0, .05)), (30, 'uphit', (.52, 0, .30), {}, 'io'), (54, 'flung', (1.5, 1.2, 7.5), dict(pitch=-160), 'in_')])
    HITS = {7: ('pepe', 'LeftHand', 'troll', 'Head', (-.05, 0, -.02))}

    def fx(s, c):
        E, f = X(), F()
        k = c.n - s.HIT
        x, y = c.px('pepe', 'LeftHand')
        if k in (0, 1, 2, 3):
            im = E.V.impact(c, x, y, hot='ffffff' if k < 2 else '8cff8a', seed=k // 2)
            return im if k < 3 else im * .0 + E.V.impact(c, x, y, hot='8cff8a', seed=1)
        bg = E.V.speedbg(c, [(0, '0c2a3a'), (.6, '1a7a5a'), (1, '9affa0')], ['ffffff', '9affb0', '1a5a4a'], 88, 70)
        w = E.np.clip((k - 3) / 3, 0, 1) if k > 0 else 0
        m = c.chars[..., None]
        img = c.base() if w == 0 else c.base() * (1 - w) * (1 - m) + bg * w * (1 - m) + c.rgb * m
        L = E.Layer()
        if k > 3:
            hx, hy = c.cam(E.np.array(c.j('troll', 'Head')) if k < 24 else (.2, 0, 1.9))
            if k < 24:
                E.burst(L.c, x, y - 20, 200 + 5 * k, c.seed, cols=('1f9a4c', '8cff8a', 'ffffff'), n=13)
            E.V.swoosh(L, c.cam((-.9, 0, .3)), (x, y + 20), 90 * max(0, 1 - k / 26), -.28, 'd8ffc8', 'ffffff', c.seed) if k < 24 else None
            for i in range(3):
                q = k - 3 - i * 5
                if q > 0:
                    E.ring(L.c, x, y, 120 + 70 * q, 40 * max(0, 1 - q / 16), 'ffffff', .9, .8, i)
            E.sparks(L.c, x, y, 2, min(1, k / 40), 26, 900, 'd8ffb0', 15, 60)
            img = E.over(img, L, c.m[..., 1] * .0 + c.chars * (k < 24))
        L = E.Layer()
        z = E.V.pop(c.n, s.HIT + 5)
        if z:
            E.big(L, 'ドゴォォン！', 960, 905, 210 * z, 'fff3cf', out2='1f9a4c', rot=-4)
        c.bump(s.HIT, 0, -70, 5)
        c.shake(18 * math.exp(-max(0, k) / 9) if k >= 0 else 0)
        if k < 0:
            img = c.glow(img, (x, y), 280, '5cff8a', .8, False)
        return c.finish(E.over(img, L))


@shot
class c17(Shot):
    """Through the sign."""
    bars, size, subj, set, light, rate = 1.0, 'WS', 'troll', 'roof', 'red', 1
    look = SUN
    HIT = 16
    CAM = [(0, (-3.6, -4.6, 1.3), (-.8, 6, 4.0), 27, -6), (.35, (-3.5, -4.4, 1.3), (-.6, 6, 4.2), 27, -6), (1, (-3.0, -3.6, 1.3), (-.4, 7, 4.4), 29, 3, 'out2')]

    def cast(s):
        import poses
        H = s.HIT
        return [P('troll', lambda n: (mix(-1.6, .55, min(1.9, n / H)), mix(-1.5, 8.2, min(1.9, n / H)), 1.2 + 3.0 * min(1.9, n / H) + 1.2 * math.sin(math.pi * min(1, n / H)) - (.02 * max(0, n - H) ** 2)), 10, id=1, fist=False,
                  keys=[(0, poses.key('troll', 'flung')), (44, poses.key('troll', 'flung'))], pitch=lambda n: -n * 26, roll=lambda n: n * 4)]

    def move(s, E, n):
        import bpy
        for o in bpy.data.objects:
            if o.name.startswith('let2') and n >= s.HIT:
                o.hide_render = True

    def fx(s, c):
        E, f = X(), F()
        k = c.n - s.HIT
        img = neon(c, c.base(), .55 if k < 0 else (.2 + .4 * (c.t % 2)))
        L = E.Layer()
        x, y = c.cam((.80, 8.1, 4.3))
        if k < 0:
            E.V.swoosh(L, c.cam((-1.6, -1.5, 1.2)), c.px('troll', 'Hips'), 60, .10, 'fff0e0', None, 1)
            return c.finish(E.over(img, L, c.chars))
        if k < 2:
            return c.finish(img * .3 + E.hexc('ffd0e8') * .75)
        if k < 22:
            f.blast(L, x, y, 330 * E.snap(k / 9) * (1 if k < 12 else 1 - (k - 12) / 10), c.seed, ('5a1048', 'ff4a90', 'ffa0d0', 'ffffff'))
        g = E.np.random.default_rng(3)
        for i in range(30):                                    # glass and tube
            a, v = g.uniform(0, 6.28), g.uniform(.3, 1) * 900
            u = k / 28
            px, py = x + math.cos(a) * v * E.snap(u, 2), y + math.sin(a) * v * .8 * E.snap(u, 2) + 700 * u * u
            r, t = g.uniform(8, 30), g.uniform(0, 6) + k * .4
            q = [(px + math.cos(t + j * 2.1) * r, py + math.sin(t + j * 2.1) * r) for j in range(3)]
            L.c.drawPath(E.poly(q), E.stroke('5a1048', 5))
            L.c.drawPath(E.poly(q), E.fill(('ff8ac0', 'ffffff', 'ffd0e8')[i % 3]))
        for i in range(3):
            if (c.t + i) % 3 and k < 24:
                E.X.bolt(L.c, (x, y), (x + g.uniform(-420, 420), y + g.uniform(-300, 340)), c.seed + i, 9, 'ff9ad0')
        z = E.V.pop(c.n, s.HIT + 2)
        E.big(L, 'ガシャーン', 1360, 880, 190 * z, 'fff3cf', out2='c8206a', rot=-5)
        c.bump(s.HIT, 20, -36, 4)
        c.shake(14 * math.exp(-k / 8))
        return c.finish(E.over(img, L))


@shot
class c18(Shot):
    """He won. The light changes. Something behind him opens its mouth."""
    bars, size, subj, set, light, rate = 1.5, 'MS', 'pepe', 'roof', 'red', 2
    look = dict(sun=(200, 30), rim=('ff4a3a', 90, 8), haze=('6a1430', 210, .80), far=.62)
    setk = dict(broken=True)
    CAM = [(0, (-.75, -3.0, .85), (.10, 0, 1.22), 30, 0), (.42, (-.74, -2.95, .85), (.10, 0, 1.22), 30, 0, 'lin'), (1, (-.95, -4.4, .55), (.0, 3, 2.35), 26, -5, 'io')]

    def cast(s):
        import poses
        K = lambda q: poses.key('pepe', q)
        w = [(9 * i, K('pant' if i % 2 else 'pant2')) for i in range(5)]
        return [P('pepe', (0, 0, 0), lambda n: 168 - 150 * ease((n - 38) / 12), id=1, face=lambda n: 'grit' if n < 20 else 'smile' if n < 33 else 'shock', keys=w + [(48, {**K('pant2'), 'turn': {'Head': (-16, 0, 0)}}), (66, {**K('pant2'), 'turn': {'Head': (-20, 0, 0)}})]),
                P('whale', lambda n: (30, 640, mix(-560, -330, ease((n - 20) / 36))), 180, scale=420, id=19, sp=.4)]

    def fx(s, c):
        E = X()
        img = c.base()
        k = E.ease((c.n - 34) / 10)
        img = c.eyeglow(img, 'whale', 'ff3020', 2.0 * k, matte=c.m[..., 1]) if k > .1 else img
        img = c.motes(img, 'ember', 40, 13)
        r = E.ease((c.n - 28) / 16)
        img = img * (1 - r * .30) + img * E.hexc('ff3a30') * r * .30
        c.shake(5 * r)
        return c.finish(img)
