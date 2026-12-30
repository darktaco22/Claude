"""Poster 2, MEME ROYALE: four memes try to get their game past the gate of the mobile store. Cut paper, one world, three croppings.
1. layers:  blender -b -t 1 --factory-startup --python-use-system-env -P poster2.py -- LAYERDIR [names]      env PPU (200), SPP (8), BRAY = folder with look.py, puppets.py ...
2. picture: python3 poster2.py LAYERDIR OUTDIR [poster story wide]     light, rays, shadows, and the real game on the phone (GAME = clip, drawing FRAME)
Render the layers in several runs (scene, memes, then each text layer): one long run once hung before a text layer.
The memes and their things are the ones on the game's own cards: Pepe's magic, Bonk's bat, Apu's shield, Chill Guy with his arms crossed."""
import os
import subprocess
import sys
import numpy as np
PPU = float(os.environ.get('PPU', 200))
GAME, FRAME = os.environ.get('GAME', '/root/bray/game/o1.mov'), 37     # the God Candle goes through a tower
WORLD = (-13.4, -10.6, 5.8, 9.6)
V, SUN = np.array((0, 1.0)), np.array((0, 2.6))                       # where the floor runs to; where the light comes from
TOPSTEP, FE = -1.05, -2.05                                            # the landing in front of the gate; the foot of the steps
SCREEN = (-1.36, -.12, 1.36, 3.50)                                     # the glass the game is laid into
#        x      feet   size
CASTS = dict(BONK=(-3.64, -.80, .97), APU=(3.86, -.80, .98), PEPE=(-2.22, -3.38, 1.26), CHILL=(2.16, -3.38, 1.24))
CW = (-2.1, -.35, 2.1, 4.25)
FORMATS = dict(poster=((-5, -8.12, 5, 6.88), (2000, 3000)), story=((-5.65, -10.55, 5.65, 9.54), (1080, 1920)), wide=((-13.2, -3.72, 5.6, 6.855), (1920, 1080)))
GOLD, CREAM, RED, INK, LILAC, PURPLE = 'fbbd2c', 'f6ecd2', 'd8302a', '1c1036', 'ece4fb', '6a2fb4'


# =============================================================== layers (Blender)
def layers(D, names):
    src = os.environ.get('BRAY') or os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, src)
    import look as K
    import people as E
    import puppets as U
    import clutter as C
    from look import B, N, P, T, bpy, dk, ell, joint, poly, setup, smooth, mat, link, rbox as setup_rbox
    from limb import LEN, limb as limb0, stretch
    os.environ.setdefault('SPP', '8')
    sc, cam = setup()
    r = sc.render
    r.film_transparent, r.image_settings.color_mode = True, 'RGBA'
    sc.cycles.use_auto_tile = False
    BASE = lambda z=0: joint(None, (0, 0, z))
    rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
    hx = lambda c: ''.join(f'{int(np.clip(v, 0, 255)):02x}' for v in c)

    def lit(h, t):
        """The colour of a sheet with this much of the door's light on it."""
        t = float(np.clip(t, 0, 1.3))
        return hx(rgb(h) * (np.array((.21, .17, .36)) * (1 - .35 * min(t, 1)) + np.array((1.10, .78, .42)) * t))

    def pr(x, y, s):                                                    # a point at the foot of the steps, pulled towards us
        return V + (np.array((x, y)) - V) * s

    glow = lambda x, y, k=1.0, r=3.6: k * float(np.exp(-(np.hypot(x - SUN[0], (y - SUN[1]) * .9) / r) ** 2))

    def room():
        """Sky, city, gate, steps, floor."""
        j = BASE()
        g = np.random.default_rng(4)
        B(j, -14, -11, 6.4, 10, '1a1238', 0)
        for i, (y, c) in enumerate(((8.6, '1d1440'), (7.0, '281a52'), (5.4, '37215f'), (3.9, '4c2a68'), (2.5, '6a3a6a'))):     # storm: sheets of cloud
            x, p = -14.4, []
            while x < 6.8:
                w = g.uniform(.9, 1.9)
                p += [(x + w / 2 + np.cos(a) * w * .58, y + g.uniform(-.12, .12) + np.sin(a) * w * .34) for a in np.linspace(np.pi, 0, 9)]
                x += w
            P(j, np.array(p + [(6.8, -3), (-14.4, -3)]), c, .024)
        for q, x0 in ((0, -13.6), (1, -13.2)):                           # office towers, the nearer row darker
            x = x0
            while x < 6.2:
                w, h_ = g.uniform(.85, 1.5), g.uniform(2.6, 5.0) - q * 1.3 - .25 * abs(x + 7) * .35
                c = ('3b2a66', '241a44')[q]
                P(j, poly((x, -2.2), (x, h_), (x + w * g.uniform(.3, .7), h_ + g.uniform(0, .25)), (x + w, h_), (x + w, -2.2)), c, .018)
                if g.uniform() < .4:
                    B(j, x + w * .45, h_, x + w * .52, h_ + g.uniform(.4, .8), c, .008)
                for a in np.arange(x + .14, x + w - .2, .24):
                    for b in np.arange(-.8, h_ - .25, .34):
                        if g.uniform() < (.30, .22)[q]:
                            B(j, a, b, a + .12, b + .17, ('c98a3a', 'e8b050', '8a5a8a')[int(g.integers(3))], 0)
                x += w + g.uniform(.02, .16)
        for x, y, h_, c in ((-12.6, -1.2, 1.5, 0), (-11.8, -.6, 1.9, 1), (-10.95, .1, 1.3, 1), (-10.1, -.5, 1.4, 0), (-9.3, -.1, 1.8, 1), (-8.45, .7, 1.5, 1), (-7.6, .2, 1.4, 0), (-6.75, .8, 1.9, 1), (-5.75, 1.9, 1.7, 1), (5.35, 1.2, 1.6, 0), (-4.93, 3.0, 1.5, 1)):   # the chart
            col = ('c8322c', '3fae4a')[c]
            B(j, x - .035, y - .45, x + .035, y + h_ + .45, dk(col, .8), .008), B(j, x - .24, y, x + .24, y + h_, col, .018), B(j, x - .24, y, x - .13, y + h_, hx(rgb(col) * 1.25), .004)
        # floor
        rows = [1.0]
        while rows[-1] < 4.6:
            rows.append(rows[-1] * 1.16 + .01)
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            for c in range(-14, 14):
                x0, x1 = c * 1.02, (c + 1) * 1.02
                p = [pr(x0, FE, a), pr(x0, FE, b), pr(x1, FE, b), pr(x1, FE, a)]
                if max(v[0] for v in p) < -13.8 or min(v[0] for v in p) > 6.2:
                    continue
                on = np.exp(-(abs((x0 + x1) / 2) / 1.7) ** 4)
                t = float((.26 + .9 * on) * np.exp(-(a - 1) * .62) * np.exp(-(abs(x0) / 9) ** 2))
                P(j, np.array(p), lit(('cbb9c4', '93809e')[(i + c) % 2], (.10 + t) * g.uniform(.93, 1.07)), .010)
        # the gate: two round towers, a wall, two leaves with a crack of light
        def stones(x0, x1, y0, y1, c, w=.62, h_=.34, seed=1):
            q = np.random.default_rng(seed)
            y, n = y0, 0
            while y < y1 - .02:
                x = x0 - (n % 2) * w / 2
                while x < x1:
                    a, b = max(x, x0), min(x + w, x1)
                    if b - a > .06:
                        cx, cy = (a + b) / 2, y + h_ / 2
                        B(j, a + .012, y + .012, b - .012, min(y + h_, y1) - .012, lit(c, (.34 + glow(cx, cy, .62)) * q.uniform(.86, 1.12)), .010)
                    x += w
                y += h_
                n += 1
        B(j, -4.72, TOPSTEP, 4.72, 5.15, '141026', .05)
        stones(-4.6, 4.6, TOPSTEP, 5.10, '9d92b8', seed=5)
        for q in (-1, 1):
            x = q * 4.30
            B(j, x - .78, TOPSTEP, x + .78, 5.55, '141026', .05)
            stones(x - .72, x + .72, TOPSTEP, 5.50, 'a99ec2', w=.52, seed=8 + q)
            B(j, x - .86, 5.42, x + .86, 5.74, lit('8f3a34', .55), .024), B(j, x - .86, 5.42, x + .86, 5.50, lit('e8b84a', .6), .008)
            for i in range(3):
                B(j, x - .86 + i * .64, 5.72, x - .86 + i * .64 + .44, 6.12, lit('d8cde0', .46), .020)
            P(j, poly((x - .26, 5.40), (x + .26, 5.40), (x + .26, 3.95), (x, 4.18), (x - .26, 3.95)), lit('b0302c', .72), .016)
            P(j, ell(x, 4.86, .20, .20), lit('f0c04a', .85), .010), B(j, x - .035, 4.75, x + .035, 4.97, lit('b0302c', .7), .004)
        P(j, np.array([(-3.46, TOPSTEP), (-3.46, 4.70), (3.46, 4.70), (3.46, TOPSTEP)]), lit('2b2342', .5), .03)
        B(j, -.34, TOPSTEP, .34, 4.62, 'fff0b8', 0)                          # light through the crack
        for q in (-1, 1):
            a, b = q * .20, q * 3.36
            P(j, poly((a, TOPSTEP), (a + q * .05, 4.62), (b, 4.62), (b, TOPSTEP)), lit('7d86a8', .42), .034)
            for i in range(4):                                         # plates and rivets
                x0, x1 = a + q * (.10 + i * .77), a + q * (.10 + i * .77 + .70)
                for y0, y1 in ((-.9, 1.5), (1.6, 3.0), (3.1, 4.5)):
                    P(j, poly((x0, y0), (x0, y1), (x1, y1), (x1, y0)), lit('8d97bd', .24 + glow((x0 + x1) / 2, (y0 + y1) / 2, .62, 2.8)), .012)
                    for u in (x0 + q * .09, x1 - q * .09):
                        for v_ in (y0 + .1, y1 - .1):
                            P(j, ell(u, v_, .032, .032), lit('e6e0f2', .5), .004)
            for y in (1.05, 3.05):
                P(j, poly((a + q * .02, y - .13), (a + q * .02, y + .13), (b, y + .13), (b, y - .13)), lit('4a3d6a', .5), .014)
        # steps
        n = 4
        for i in range(n):
            y1, y0 = TOPSTEP + .10 - i * .25, TOPSTEP - .15 - i * .25
            w = 5.0 + i * .22
            for c in range(-7, 8):
                a, b = max(-w, (c - .5) * .82 + (i % 2) * .3), min(w, (c + .5) * .82 + (i % 2) * .3)
                if b - a > .05:
                    on = np.exp(-(abs((a + b) / 2) / 1.7) ** 4)
                    B(j, a, y0 - .02, b, y1, lit('e6d8dc', .26 + .72 * on - i * .03), .010), B(j, a + .01, y0 - .05, b - .01, y0 + .11, lit('7a6a94', .28 + .46 * on), .010)

    def bag(j, x, y, k):
        q = joint(j, (x, y, 0))
        q.scale = (k, k, 1)
        t = [(np.cos(a) * .30, .52 + np.sin(a) * .36) for a in np.linspace(0, np.pi, 16)]
        P(q, np.array(t + [(u * .72, .52 + (v - .52) * .78) for u, v in t[::-1]]), 'c98a1e', .016)
        P(q, poly((-.66, .56), (.66, .56), (.78, -.72), (-.78, -.72)), 'f3ecfb', .024)
        P(q, poly((-.66, .56), (.66, .56), (.68, .38), (-.68, .38)), 'd9c8f0', .008)
        B(q, -.11, -.12, .11, .28, PURPLE, .012), P(q, poly((-.34, -.08), (.34, -.08), (0, -.40)), PURPLE, .012), B(q, -.40, -.58, .40, -.47, PURPLE, .010)

    def padlock(j, x, y, k=1.0, c='f0b83a', a=0):
        q = joint(j, (x, y, 0))
        q.scale = (k, k, 1)
        q.rotation_euler[2] = np.radians(a)
        t = [(np.cos(b) * .27, .20 + np.sin(b) * .34) for b in np.linspace(0, np.pi, 14)]
        t = [(.27, -.05)] + t + [(-.27, -.05)]
        P(q, np.array(t + [(u * .62, .20 + (v - .20) * .74 if v > .2 else v) for u, v in t[::-1]]), 'b9b4c8', .014)
        P(q, setup_rbox(-.38, -.46, .38, .20, .08), c, .020)
        P(q, ell(0, -.08, .085, .085), '3a2410', .005), P(q, poly((-.045, -.10), (.045, -.10), (.07, -.32), (-.07, -.32)), '3a2410', .004)

    def signs():
        """What hangs on the gate; it stays readable in front of the rays."""
        j = BASE()
        for (x0, y0), (x1, y1) in (((-3.5, 2.75), (-1.2, 1.95)), ((3.5, 2.75), (1.2, 1.95)), ((-3.5, 1.75), (-1.2, 3.05)), ((3.5, 1.75), (1.2, 3.05))):    # chains
            n = int(np.hypot(x1 - x0, y1 - y0) / .165)
            a = np.degrees(np.arctan2(y1 - y0, x1 - x0))
            for i in range(n + 1):
                u = i / n
                x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - .16 * np.sin(u * np.pi)
                e = ell(0, 0, .135, .082 if i % 2 else .040)
                r_ = np.radians(a)
                R_ = np.array([(np.cos(r_), np.sin(r_)), (-np.sin(r_), np.cos(r_))])
                P(j, (e @ R_ + (x, y), (e * (.60, .45)) @ R_ + (x, y)) if i % 2 else e @ R_ + (x, y), ('c9c2da', 'a59dbd')[i % 2], .010)
        for q in (-1, 1):
            padlock(j, q * 2.18, 2.66, .84, 'f0b83a', q * -6)
        B(j, -3.05, 4.68, 3.05, 5.62, '43205f', .034), B(j, -2.95, 4.78, 2.95, 5.52, PURPLE, .012)
        for q in (-1, 1):
            for y in (4.90, 5.40):
                P(j, ell(q * 2.86, y, .05, .05), 'f0c04a', .005)
        letters(j, 'MOBILE STORE', 0, 5.18, .82, CREAM, '35184f', '35184f', wild=.5, wide=1.22, gap=.05, grow=(.03, .02))
        bag(j, 0, 6.10, .74)
        q = joint(j, (-3.20, 3.16, 0))                                  # what it costs to get in
        q.rotation_euler[2] = np.radians(5)
        P(q, ell(0, 0, .56, .56), 'f6efe0', .026), P(q, (ell(0, 0, .52, .52), ell(0, 0, .40, .40)), RED, .008)
        T(q, '30%', 0, .07, .44, '241a34'), T(q, 'TOLL', 0, -.23, .21, RED)
        q = joint(j, (3.26, 3.14, 0))                                   # and how long
        q.rotation_euler[2] = np.radians(-4)
        B(q, -.66, -.62, .66, .56, 'f4e6b8', .024)
        T(q, 'PLEASE TAKE', 0, .36, .255, '3a2a4a'), T(q, 'A NUMBER', 0, .10, .255, '3a2a4a')
        P(q, poly((-.52, -.08), (.52, -.08), (.54, -.50), (-.50, -.52)), 'fffaf0', .012), T(q, '4,208,117', 0, -.30, .27, RED)

    def stamp():
        j = BASE()
        q = joint(j, (0, 4.17, 0))
        q.rotation_euler[2] = np.radians(-3.4)
        w, h_ = 2.56, .46
        P(q, rough(setup_rbox(-w, -h_, w, h_, .10), 3), 'fff3ea', .034)
        P(q, (rough(setup_rbox(-w + .06, -h_ + .06, w - .06, h_ - .06, .08), 5), rough(setup_rbox(-w + .15, -h_ + .15, w - .15, h_ - .15, .05), 6)), RED, .004)
        letters(q, 'REJECTED', 0, .0, .98, RED, 'fff3ea', 'fff3ea', wild=.7, wide=1.78, gap=.06, grow=(.004, .002))

    def rough(p, seed):
        g = np.random.default_rng(seed)
        o = []
        for a, b in zip(p, np.roll(p, -1, 0)):
            n = max(1, int(np.hypot(*(b - a)) / .14))
            o += [a + (b - a) * i / n + g.normal(size=2) * .010 for i in range(n)]
        return np.array(o)

    def phone():
        """Taller than all of them. The glass is left dark: the real game goes in."""
        j = BASE()
        x0, y0, x1, y1 = SCREEN
        rb = setup_rbox
        for q, y, h_ in ((1, 2.6, .55), (-1, 2.8, .34), (-1, 2.3, .34)):
            B(j, min(q * 1.55, q * 1.68), y - h_ / 2, max(q * 1.55, q * 1.68), y + h_ / 2, '8a83a4', .012)
        P(j, rb(-1.60, TOPSTEP - .12, 1.60, 3.76, .34), 'b9b2cf', .050)
        P(j, rb(-1.54, TOPSTEP - .06, 1.54, 3.70, .30), '1d1a2b', .016)
        P(j, rb(x0 - .03, TOPSTEP + .10, x1 + .03, y1 + .03, .20), '2c1a52', .008)
        P(j, rb(-.76, -.93, .88, -.36, .14), 'b8741a', .022), P(j, rb(-.76, -.88, .88, -.34, .14), 'ffc93a', .012)
        letters(j, 'INSTALL', -.18, -.61, .44, '3a1a5c', 'ffc93a', 'ffc93a', wild=.5, wide=1.18, gap=.05, grow=(.003, .002))
        padlock(j, .66, -.57, .60, 'd9d4e6', 8)

    def papers():
        """Everything they sent in before."""
        j = BASE()
        g = np.random.default_rng(2)
        for i, (x, y, k, a) in enumerate(((-.30, -1.58, .66, 14), (.50, -1.86, .68, -12), (-.20, -2.30, .74, 6), (.52, -2.52, .68, -20), (-4.32, -2.35, .72, -16), (4.36, -2.40, .74, 15), (-4.36, -3.30, .66, 30), (4.46, -3.30, .62, -26))):
            q = joint(j, (x, y, 0))
            q.scale = (k, k * .80, 1)
            q.rotation_euler[2] = np.radians(a)
            b = [np.array((np.cos(t), np.sin(t))) * (.62 if n % 2 else .74) * g.uniform(.88, 1.1) * (1, .84) for n, t in enumerate(np.linspace(0, 2 * np.pi, 13, endpoint=False))]
            P(q, np.array(b), 'efe8da', .026)
            c = g.uniform(-.12, .12, 2)
            for n in range(0, 13, 2):                                  # folds
                P(q, np.array([b[n], b[(n + 1) % 13], c]) * .97, ('d9d0c2', 'fbf6ea', 'cdc3b8')[n // 2 % 3], .003)
            B(q, -.52, -.17, .52, .17, 'f6f0e2', .004)
            T(q, 'REJECTED', 0, 0, .27, RED)

    def meme(w):
        A = dict(PEPE=(28, -36, 0, 50, -42, 0), CHILL=(24, -84, 0, 24, -80, 0), APU=(26, -64, 0, 26, -64, 0), BONK=(56, 160, 0, 48, -40, 0))[w]
        O = dict(PEPE=dict(emo='mad', look=(0, .03), m='smirk'), CHILL=dict(emo='calm', look=(0, 0), m='shut'), APU=dict(emo='innocent', look=(0, .02), m='smile'), BONK=dict(emo='mad', look=(0, .02), m='smirk'))[w]
        H = dict(PEPE=('open', 'fist'), CHILL=('mitt', 'mitt'), APU=('fist', 'open'), BONK=('fist', 'fist'))[w]
        U.limb = (lambda *a, **k: None) if w == 'CHILL' else lambda b, q, *a, **k: limb0(b, q, *a, **{**k, 'hand': H[q > 0]})

        def hand(q, z=.62):
            u, f = (A[:2], A[3:5])[q > 0]
            st = stretch(u, f, 0)
            return joint(None, (q * .70 + q * st * (np.sin(np.radians(u)) * LEN[0][0] + np.sin(np.radians(f)) * LEN[0][1]), 1.06 - st * (np.cos(np.radians(u)) * LEN[0][0] + np.cos(np.radians(f)) * LEN[0][1]), 2 + z))
        if w == 'BONK':                                                 # one dog, one bat
            q = hand(-1, -.6)
            q.rotation_euler[2] = np.radians(1)
            P(q, smooth((-.055, -.42), (-.06, .0), (-.10, .62), (-.19, 1.20), (-.18, 1.72), (0, 1.88), (.18, 1.72), (.19, 1.20), (.10, .62), (.06, .0), (.055, -.42)), 'f2c078', .026)
            P(q, ell(0, -.44, .10, .06), 'b88448', .010)
            for y in (.86, 1.24, 1.56):
                U.stroke(q, (-.11, y), (.09, y + .06), .02, .018, '9a6a34')
            for y in (-.30, -.18, .20, .32):
                B(q, -.075, y, .075, y + .06, '4a2c1a', .003)
        U.puppet(w, 0, 0, z=2, arms=A, **O)
        if w == 'CHILL':                                                # arms crossed, as on his card
            c, d, sk = U.COAT[w], dk(U.COAT[w], .5), U.SKIN[w]
            j = joint(None, (0, 0, 2.3))
            for q in (-1, 1):
                P(j, smooth((q * .50, 1.26), (q * .74, 1.10), (q * .93, .74), (q * .90, .50), (q * .66, .44), (q * .50, .70)), c, .016)
                U.stroke(j, (q * .80, .98), (q * .66, .90), .02, .015, d)
            f = lambda q, y0, y1: P(j, smooth((q * .90, y0 + .02), (q * .84, y0 - .19), (q * .50, y0 - .22), (-q * .22, y1 - .15), (-q * .34, y1 + .02), (-q * .24, y1 + .15), (q * .40, y0 + .19), (q * .76, y0 + .20)), c, .020)
            f(-1, .62, .80)
            P(j, smooth((.24, .94), (.52, 1.00), (.66, .88), (.58, .74), (.28, .68)), sk, .012)
            P(j, poly((.18, .97), (.30, .98), (.34, .66), (.22, .64)), 'b8b4a4', .010)
            f(1, .60, .74)
            P(j, poly((-.18, .91), (-.30, .92), (-.36, .60), (-.24, .58)), 'b8b4a4', .010)
            P(j, smooth((-.28, .90), (-.54, .98), (-.72, .88), (-.70, .70), (-.32, .62)), sk, .014)
            for i in range(3):
                U.stroke(j, (-.68 + i * .015, .90 - i * .075), (-.50, .88 - i * .075), .006, .014, dk(sk, .5))
            for a, b in (((.62, .56), (.46, .66)), ((.30, .54), (.16, .66)), ((.0, .62), (-.10, .74))):
                U.stroke(j, a, b, .02, .015, d)
        if w == 'PEPE':                                                 # his magic
            q = hand(-1, .30)
            q.location = (q.location[0] - .10, q.location[1] + .16, q.location[2])
            for i, (k, c) in enumerate(((.38, '2f7fd0'), (.30, '56b8f0'), (.21, 'a8ecff'), (.11, 'ffffff'))):
                b = np.linspace(0, 2 * np.pi, 42, endpoint=False)
                P(q, np.stack([np.cos(b) * k * (1 + .035 * np.cos(b * 9 + i * 2)), np.sin(b) * k * (1 + .035 * np.cos(b * 9 + i * 2))], 1), c, .012)
            for b in range(0, 180, 45):                                # it sparks
                a_ = np.radians(b + 12)
                d, n_ = np.array((np.cos(a_), np.sin(a_))), np.array((-np.sin(a_), np.cos(a_)))
                l_ = .54 if b % 90 == 0 else .34
                P(q, np.array([d * l_, n_ * .035, -d * l_, -n_ * .035]), 'eafcff', .004)
            for x, y, k in ((-.46, .30, .06), (.40, .36, .05), (-.42, -.30, .045), (.02, .50, .05)):
                P(q, K.cut.star(x, y, k), 'c8f4ff', .006)
        if w == 'APU':                                                  # shield and healing
            q = joint(None, (.10, .56, 2.34))
            P(q, ell(0, 0, .56, .56), 'b87a16', .022), P(q, ell(0, 0, .50, .50), 'ffcf4a', .010), P(q, ell(0, 0, .39, .39), PURPLE, .010)
            B(q, -.08, -.26, .08, .26, 'ffe9a8', .010), B(q, -.26, -.08, .26, .08, 'ffe9a8', .010)
            for a in range(0, 360, 45):
                P(q, ell(np.cos(np.radians(a)) * .445, np.sin(np.radians(a)) * .445, .03, .03), 'fff3c8', .003)

    def rays():
        j = BASE()
        g = np.random.default_rng(11)
        a, n = -20, 0
        while a < 200:
            w = g.uniform(5.0, 10.0)
            p = lambda d, rr: SUN + np.array((np.cos(np.radians(d)), np.sin(np.radians(d)))) * rr
            P(j, np.array([p(a + w * .34, .9), p(a, 22), p(a + w, 22), p(a + w * .66, .9)]), ('ffd978', 'ffc04a', 'ffe49a')[n % 3], .03)
            a += w + g.uniform(4.0, 8.0)
            n += 1

    # ----------------------------------------------------- lettering
    def letters(j, s, x, y, size, face, edge, back, align='CENTER', wild=1.0, gap=.03, z=0, grow=(.052, .024), wide=1.0):
        """Big letters: three sheets each (a dark card, a coloured card, the face), glued on by hand."""
        import cut
        z, N[0] = z + N[0] * 1e-4 + .001, N[0] + len(s) * 200 + 200
        g = np.random.default_rng(sum(map(ord, s)) * 7 + 5)
        w = [K.ADV.get(c, .4) * size * wide + size * gap for c in s]
        x -= sum(w) * dict(CENTER=.5, LEFT=0, RIGHT=1)[align]
        for i, (c, a) in enumerate(zip(s, w)):
            if c != ' ':
                q = joint(j, (x + a / 2, y + float(g.normal()) * size * .012 * wild, z))
                q.rotation_euler[2] = float(np.clip(g.normal(), -1.4, 1.4)) * .026 * wild
                q.scale = (wide, 1, 1)
                nr = 96 if size > 1 else 40
                ring = lambda rr, n, z0, c_: [(c_, 1, rr * size * np.cos(b), rr * size * np.sin(b), z0 + m * 1e-5) for m, b in enumerate(np.linspace(0, 2 * np.pi, n, endpoint=False))]
                for c_, al, dx, dy, dz in ring(grow[0], nr, .0, back) + ring(grow[1] * 1.35, nr // 2, .004, '070b14') + ring(grow[1], nr // 2, .006, edge) + [('05080f', .42, .012 * size, -.016 * size, .008), (K.LIT(face), 1, -.004 * size, .005 * size, .009), (face, 1, 0, 0, .010)]:
                    t = bpy.data.curves.new('t', 'FONT')
                    t.body, t.size, t.align_x, t.align_y, t.resolution_u = c, size, 'CENTER', 'CENTER', 5
                    cut.FONT.setdefault(cut.ANTON, bpy.data.fonts.load(cut.ANTON, check_existing=True))
                    t.font = cut.FONT[cut.ANTON]
                    t.materials.append(mat(c_, al, .15 if al == 1 else 0))
                    link(bpy.data.objects.new('t', t), q, (dx / wide, dy, dz + i * .02))
            x += a
        return x

    TAG = "FOUR MEMES.  ONE GAME.  ZERO APPROVALS."
    BILL = ("PEPE   BONK   APU   CHILL GUY   AND ONE VERY LARGE PHONE",
            "MAGIC BY PEPE   BAT BY BONK   SHIELD BY APU   CHILL GUY SOAKED THE HITS   THE GAME IS REAL   EVERYTHING ELSE IS PAPER")

    def crown(j, x, y, k, a=0):
        q = joint(j, (x, y, 0))
        q.scale = (k, k, 1)
        q.rotation_euler[2] = np.radians(a)
        o = poly((-.62, 0), (.62, 0), (.84, .72), (.36, .40), (0, .96), (-.36, .40), (-.84, .72))
        for d in range(0, 360, 15):                                    # the dark card behind it
            P(q, o + np.array((np.cos(np.radians(d)), np.sin(np.radians(d)))) * .10, '2a1050', 0)
        P(q, o, 'fbbd2c', .024), P(q, poly((-.62, 0), (.62, 0), (.68, .20), (-.68, .20)), 'e08a18', .010)
        for x_, y_ in ((-.84, .76), (0, 1.0), (.84, .76)):
            P(q, ell(x_, y_, .13, .13), 'ffd65a', .014)
        P(q, poly((0, .26), (.14, .44), (0, .64), (-.14, .44)), '9a3fe0', .010), P(q, poly((0, .45), (.14, .44), (0, .64)), 'c88af6', 0)

    def ribbon(j, x, y, w, h, s, size):
        for q in (-1, 1):
            P(j, poly((x + q * (w - .30), y - h * .80), (x + q * (w + .42), y - h * .80), (x + q * (w + .20), y - h * .22), (x + q * (w + .42), y + h * .30), (x + q * (w - .30), y + h * .30)), '4a1f86', .020)
        B(j, x - w, y - h / 2, x + w, y + h / 2, '7a35c8', .026)
        for q in (-1, 1):
            B(j, x - w, y + q * h * .40 - .014, x + w, y + q * h * .40 + .014, 'fbbd2c', .004)
        letters(j, s, x, y, size, CREAM, '2a1050', '2a1050', wild=.4, gap=.08, wide=1.12, grow=(.012, .008))

    def logo(j, x, y, k, wd=1.0, cr=(0, .60)):
        """The game's own lettering, in paper: lilac over gold, a crown on top."""
        letters(j, 'MEME', x, y, 1.74 * k, LILAC, PURPLE, '2a1050', wide=2.10 * wd, gap=.05, grow=(.060, .034))
        letters(j, 'ROYALE', x, y - 1.48 * k, 2.60 * k, GOLD, 'd9701a', '2a1050', wide=2.02 * wd, gap=.035, grow=(.044, .024))
        crown(j, x + cr[0] * k, y + cr[1] * k, .66 * k, 0 if cr[0] == 0 else 14)

    def text_poster():
        j = BASE()
        logo(j, 0, -4.16, 1.0)
        ribbon(j, -1.56, -6.68, 2.34, .46, 'EPISODE: SAVE BRAYDEN', .37)
        letters(j, 'COMING SOON', 2.90, -6.70, .52, GOLD, 'a4500e', INK, wild=.6, gap=.07, wide=1.16)
        letters(j, TAG, 0, -7.31, .47, CREAM, '6a4a20', INK, wild=.6, gap=.10, wide=1.20)
        for i, s in enumerate(BILL):
            T(j, s, 0, -7.67 - i * .20, .165, 'c2b6d8')

    def text_story():
        j = BASE()
        logo(j, 0, -4.10, .92, 1.06)
        ribbon(j, -1.56, -6.45, 2.34, .42, 'EPISODE: SAVE BRAYDEN', .36)
        letters(j, 'COMING SOON', 2.90, -6.45, .52, GOLD, 'a4500e', INK, wild=.6, gap=.07, wide=1.16)
        letters(j, TAG, 0, -7.02, .46, CREAM, '6a4a20', INK, wild=.6, gap=.10, wide=1.24)

    def text_wide():
        j = BASE()
        logo(j, -9.12, 3.75, 1.10, .70, (-1.55, .56))
        ribbon(j, -9.12, .78, 2.75, .56, 'EPISODE: SAVE BRAYDEN', .46)
        letters(j, "FOUR MEMES.  ONE GAME.", -9.12, -.28, .60, CREAM, '6a4a20', INK, wild=.6, gap=.09, wide=1.18)
        letters(j, "ZERO APPROVALS.", -9.12, -1.08, .84, RED, CREAM, INK, wild=.6, gap=.08, wide=1.22, grow=(.055, .026))
        letters(j, 'COMING SOON', -9.12, -2.42, .74, GOLD, 'a4500e', INK, wild=.6, gap=.08, wide=1.20)

    TODO = dict(room=(room, WORLD), rays=(rays, WORLD), signs=(signs, (-3.8, 1.0, 3.8, 6.9)), stamp=(stamp, (-3.2, 3.2, 3.2, 5.1)), phone=(phone, (-1.9, -1.4, 1.9, 4.4)), papers=(papers, (-5.4, -4.1, 5.4, -1.0)))
    for w in CASTS:
        TODO[w] = ((lambda w=w: meme(w)), CW)
    TODO.update(text_poster=(text_poster, FORMATS['poster'][0]), text_story=(text_story, FORMATS['story'][0]), text_wide=(text_wide, FORMATS['wide'][0]))
    for nm in names or TODO:
        N[0] = 0
        for o in [o for o in bpy.data.objects if o.type != 'CAMERA']:
            bpy.data.objects.remove(o)
        for c in list(bpy.data.curves):
            bpy.data.curves.remove(c)
        f, (x0, y0, x1, y1) = TODO[nm]
        f()
        ppu = PPU * (CASTS[nm][2] if nm in CASTS else 1)
        if nm in ('text_story', 'text_wide'):
            ppu = PPU * (.52 if nm == 'text_story' else .54)
        r.resolution_x, r.resolution_y = round((x1 - x0) * ppu), round((y1 - y0) * ppu)
        cam.location, cam.data.ortho_scale = ((x0 + x1) / 2, (y0 + y1) / 2, 60), max(x1 - x0, y1 - y0)
        r.filepath = f'{D}/{nm}.png'
        bpy.ops.render.render(write_still=True)
        print('LAYER', nm, flush=True)


# =============================================================== picture (numpy)
def compose(D, OUT, which):
    import cv2
    S = PPU
    W, H = round((WORLD[2] - WORLD[0]) * S), round((WORLD[3] - WORLD[1]) * S)
    px = lambda x, y: ((x - WORLD[0]) * S, (WORLD[3] - y) * S)
    HX = lambda h: np.array([int(h[i:i + 2], 16) for i in (4, 2, 0)], np.float32) / 255           # BGR
    load = lambda n: cv2.imread(f'{D}/{n}.png', -1).astype(np.float32) / 255
    blur = lambda im, s: cv2.resize(cv2.GaussianBlur(cv2.resize(im, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA), (0, 0), s * S / 8), (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC) if s * S > 14 else cv2.GaussianBlur(im, (0, 0), s * S)

    img = cv2.resize(load('room'), (W, H))[..., :3]
    sx, sy = px(*SUN)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    R = np.hypot(xx - sx, yy - sy) / S

    def over(box, c, a):
        """Lay a picture on the world at pixel (x0, y0), cut off at the edges."""
        x0, y0 = int(round(box[0])), int(round(box[1]))
        h, w = a.shape
        u0, v0, u1, v1 = max(0, -x0), max(0, -y0), min(w, W - x0), min(h, H - y0)
        if u1 <= u0 or v1 <= v0:
            return
        t = img[y0 + v0:y0 + v1, x0 + u0:x0 + u1]
        a = a[v0:v1, u0:u1, None]
        t[:] = t * (1 - a) + (c[v0:v1, u0:u1] if getattr(c, 'ndim', 1) == 3 else c) * a

    # --- rays: vellum, strong at the crack, orange and thin far away
    img = img * (1 - .25 * np.clip((R - 3) / 5, 0, 1))[..., None]
    r = cv2.resize(load('rays'), (W, H))
    a = r[..., 3] * np.clip(1.18 * np.exp(-R / 5.0) - .06, 0, .66) * np.clip((R - .9) / .8, 0, 1) * np.clip((yy - 0) / S * 0 + 1, 0, 1)
    f = np.clip((R - 1.5) / 6.0, 0, 1)[..., None]
    img = img * (1 - a[..., None] * .60) + r[..., :3] * (1 - f + f * HX('ff8a5a')) * a[..., None] * .98
    del r
    img += (blur(np.exp(-(R / 2.3) ** 2), .05) * .26)[..., None] * HX('ffb040')
    p_ = np.maximum(1, (V[1] - (WORLD[3] - yy / S)) / (V[1] - FE))        # the light on the floor, down the middle
    on = np.exp(-np.abs((xx / S + WORLD[0]) / p_ / 1.5) ** 4) * np.exp(-(p_ - 1) * .9) * (yy > px(0, TOPSTEP)[1])
    img = img * (1 + on[..., None] * HX('ffc070') * .75)

    def figure(n, box, k, dark, rim, cool=.0, warm=.30, feet=None, d=.045):
        """dark: how much of the own colour stays; rim: the edge towards the door."""
        im = load(n)
        h, w = im.shape[:2]
        x0, y0 = px(box[0], box[3])
        a = im[..., 3]
        u, v = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        dx, dy = sx - (u + x0), sy - (v + y0)
        L = np.hypot(dx, dy) + 1e-3
        dx, dy = dx / L, dy / L
        sh = lambda s: cv2.remap(a, (u + dx * s * S).astype(np.float32), (v + dy * s * S).astype(np.float32), cv2.INTER_LINEAR, borderValue=0)
        edge = a * (1 - sh(d))
        broad = a * (1 - blur(sh(d * 5), d * 1.6))
        c = im[..., :3] * dark
        c = c * (1 - cool) + c.mean(2, keepdims=True) * HX('5a86b0') * 1.6 * cool
        if feet:                                                       # darker to the floor, away from the light
            g = np.clip((v / h - .45) / .55, 0, 1)[..., None]
            c = c * (1 - feet * g) + c * HX('4a6a98') * feet * g
        c = c + im[..., :3] * broad[..., None] * warm * HX('ffb850') * 2.0
        c = c * (1 - edge[..., None] * rim) + HX('ffdf95') * edge[..., None] * rim
        return c, a, (x0, y0)

    def soft(a, at, dx, dy, s, o):                                     # the sheet's shadow on what is behind it
        over((at[0] + dx * S, at[1] + dy * S), HX('070b16'), blur(np.pad(a, 0), s) * o)

    def cast(n, a, x, y, k, box, reach, spread, o):
        """The shadow of a figure on the floor: its own outline laid down towards us, away from the door."""
        h, w = a.shape
        s = S
        fx, fy = px(x, y)
        gx, gy = px(0, TOPSTEP - .4)
        vx, vy = (fx - gx), (fy - gy)
        l = np.hypot(vx, vy)
        vx, vy = (vx / l, vy / l) if l > .3 * S else (0, 1)
        vy = max(vy, .35)
        wl, wr, top = (fx - (x + box[0] * k - WORLD[0]) * s), ((x + box[2] * k - WORLD[0]) * s - fx), box[3] * k * s
        base = (-box[1]) * k * s
        q = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
        far = (fx + vx * top * reach, fy + vy * top * reach)
        nb = (fx - vx * base * reach, fy - vy * base * reach * .5)
        t = np.float32([[far[0] - wl * spread, far[1]], [far[0] + wr * spread, far[1]], [nb[0] + wr, nb[1]], [nb[0] - wl, nb[1]]])
        m = cv2.warpPerspective(a, cv2.getPerspectiveTransform(q, t), (W, H), flags=cv2.INTER_AREA)
        floor = np.clip((yy - fy + .10 * S) / (.05 * S), 0, 1)
        m = cv2.GaussianBlur(m, (0, 0), .012 * S) * floor * o * np.clip(1.15 - np.maximum(0, yy - fy) / (top * reach), .25, 1)
        img[:] = img * (1 - m[..., None]) + HX('150c2a') * m[..., None]

    def flat(n, x0, y1, dark=1.0, rim=.0, drop=.10, **k):                 # a thing that hangs or lies there, with its shadow
        c, a, at = figure(n, (x0, 0, 0, y1), 1, dark, rim, **k)
        soft(a, at, .03, drop, .07, .60), soft(a, at, .01, drop * .35, .02, .45)
        over(at, np.clip(c, 0, 1), a)
        return a, at

    flat('signs', -3.8, 6.9, 1.0, .0, warm=.10)
    # --- cards from the game fly out of the light
    g = np.random.default_rng(9)
    # --- the phone, and the real game on it
    c, a, at = figure('phone', (-1.9, -1.4, 1.9, 4.4), 1, 1.0, .0, warm=0)
    m = cv2.dilate(a, np.ones((3, 3)), iterations=max(1, int(.05 * S)))
    over(at, HX('fff3c4'), blur(m, .20) * .75), over(at, HX('fffbe8'), m * .9)
    over(at, np.clip(c, 0, 1), a)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', GAME, '-vf', f'select=eq(n\\,{FRAME})', '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True, check=True).stdout
    g_ = cv2.imdecode(np.frombuffer(raw, np.uint8), 1).astype(np.float32) / 255
    x0, y0, x1, y1 = SCREEN
    g_ = g_[240:]                                                      # below the caption
    h = g_.shape[0]
    w = h * (x1 - x0) / (y1 - y0)
    g_ = g_[:, int(962 - w / 2):int(962 + w / 2)]
    sw, sh_ = round((x1 - x0) * S), round((y1 - y0) * S)
    g_ = cv2.resize(g_, (sw, sh_), interpolation=cv2.INTER_AREA if sw < g_.shape[1] else cv2.INTER_CUBIC)
    g_ = np.clip(g_ + (g_ - cv2.GaussianBlur(g_, (0, 0), 2)) * .4, 0, 1)
    g_ = np.clip(g_ * 1.05, 0, 1)
    m, q = np.zeros((sh_ * 4, sw * 4), np.uint8), int(.20 * S * 4)
    cv2.rectangle(m, (q, 0), (sw * 4 - q, sh_ * 4), 255, -1), cv2.rectangle(m, (0, q), (sw * 4, sh_ * 4), 255, -1)
    for u in (q, sw * 4 - q):
        cv2.circle(m, (u, q), q, 255, -1)
    m = cv2.resize(m, (sw, sh_), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    over(px(x0, y1), g_, m)
    t = np.zeros((sh_, sw), np.float32)                                # the bezel's shadow on the glass
    t[:] = 1
    t = m * (1 - np.clip(blur(np.pad(m, 40), .05)[40:-40, 40:-40] * 1.0, 0, 1)) * .9
    over(px(x0, y1), HX('0a0616'), t)
    gx, gy = px(0, SCREEN[3] - .14)
    for q, c in ((.055, '0c0a16'), (.024, '2c3a6a')):
        cv2.circle(img, (int(gx), int(gy)), max(1, int(q * S)), [float(v) for v in HX(c)], -1, cv2.LINE_AA)
    img += (np.exp(-((np.abs(xx / S + WORLD[0]) / 1.9) ** 4 + (np.abs(WORLD[3] - yy / S - 2.6) / 2.3) ** 4)) * .05)[..., None] * HX('8dff9a')
    flat('stamp', -3.2, 5.1, 1.0, .0, drop=.13, warm=0)
    flat('papers', -5.4, -1.0, .94, .7, drop=.07, warm=.22, d=.03)
    img = np.clip(img, 0, 1.1)
    F = {}
    for row in (('BONK', 'APU'), ('PEPE', 'CHILL')):
        for n in row:
            x, y, k = CASTS[n]
            F[n] = figure(n, (x + CW[0] * k, y + CW[1] * k, x + CW[2] * k, y + CW[3] * k), k, .94, .95, cool=.04, warm=.22, feet=.34)
            cast(n, F[n][1], x, y, k, CW, .55 if n in row and row[0] == 'BONK' else .8, 1.4, .60)
        for n in row:
            c, a, at = F[n]
            soft(a, at, .07 * np.sign(CASTS[n][0]), .10, .08, .62), soft(a, at, .03 * np.sign(CASTS[n][0]), .04, .018, .5)
            over(at, np.clip(c, 0, 1), a)
    x, y, k = CASTS['PEPE']                                            # the glow of his magic
    gx, gy = px(x - 1.0 * k, y + .75 * k)
    d = np.hypot(xx - gx, yy - gy) / S
    img += (np.exp(-(d / .75) ** 2) * .22)[..., None] * HX('58c8ff')
    # --- scraps in the light
    g = np.random.default_rng(5)
    for i in range(170):
        t, d = g.uniform(-.1, np.pi + .1), g.uniform(3.2, 11)
        x, y = SUN + (np.cos(t) * d, np.sin(t) * d)
        q = g.uniform(.014, .040) * S
        gx, gy = px(x, y)
        a = g.uniform(0, 6)
        m = np.int32([(gx + np.cos(a + b) * q * g.uniform(.6, 1.2), gy + np.sin(a + b) * q) for b in (0, 1.6, 3.1, 4.6)])
        if any(abs(x - CASTS[n][0]) < 1.7 * CASTS[n][2] and CASTS[n][1] < y < CASTS[n][1] + 3.6 * CASTS[n][2] for n in CASTS) or (abs(x) < 3.6 and y < 6.7):
            continue
        cv2.fillPoly(img, [m], [float(v) for v in HX(('ffe3a0', 'ffe3a0', 'b58af0', '9af0a0')[i % 4]) * np.exp(-d / 16)], cv2.LINE_AA)
    img = np.clip(img, 0, 1)
    if os.environ.get('SAVEWORLD'):
        cv2.imwrite(f'{D}/world.png', (img * 255).astype(np.uint8))

    for w in which:
        (x0, y0, x1, y1), (rw, rh) = FORMATS[w]
        a, b = px(x0, y1)
        p = img[int(round(b)):int(round(b + (y1 - y0) * S)), int(round(a)):int(round(a + (x1 - x0) * S))].copy()
        h_, w_ = p.shape[:2]
        v, u = np.mgrid[0:h_, 0:w_].astype(np.float32)
        ux, uy = x0 + u / S, y1 - v / S
        if w == 'wide':
            dk_ = np.clip((-4.9 - ux) / 3.0, 0, 1) * .50
        else:                                                          # the floor goes dark under the title, the ceiling under the line on top
            dk_ = np.clip((-3.1 - uy) / 1.4, 0, 1) * .72
        dk_ = np.maximum(dk_, np.clip(np.hypot((u / w_ - .5) * 1.75, (v / h_ - .5) * 1.75) - .62, 0, 1) * .75)
        p = p * (1 - dk_[..., None]) + p * HX('30204e') * dk_[..., None]
        p = cv2.resize(p, (rw, rh), interpolation=cv2.INTER_AREA if rw < w_ else cv2.INTER_CUBIC)
        t = cv2.resize(load('text_' + w), (rw, rh), interpolation=cv2.INTER_AREA)
        q = t[..., 3:]
        z_ = rw / (x1 - x0)
        for dx, dy, s_, o_ in ((.05, .08, .07, .62), (.02, .03, .015, .45)):              # the letters throw a shadow too
            m = cv2.warpAffine(cv2.GaussianBlur(t[..., 3], (0, 0), s_ * z_), np.float32([[1, 0, dx * z_], [0, 1, dy * z_]]), (rw, rh))[..., None] * o_
            p = p * (1 - m) + HX('04070e') * m
        p = p * (1 - q) + t[..., :3] * q
        l = p @ np.array((.114, .587, .299), np.float32)               # a little more contrast, warm lights and blue shadows
        p = p + (p - p * p) * (p - .42) * .55
        p = p + ((1 - l) ** 4)[..., None] * HX('1c0e38') * .16
        o = (np.clip(p, 0, 1) * 255 + .5).astype(np.uint8)
        f = f'{OUT}/' + dict(poster='Meme_Royale_poster.png', story='Meme_Royale_poster_story.jpg', wide='Meme_Royale_poster_wide.jpg')[w]
        cv2.imwrite(f, o, [cv2.IMWRITE_JPEG_QUALITY, 94] if f.endswith('jpg') else [cv2.IMWRITE_PNG_COMPRESSION, 9])
        print(f, o.shape)


if __name__ == '__main__':
    if '--' in sys.argv:
        A = sys.argv[sys.argv.index('--') + 1:]
        layers(A[0], A[1:])
    else:
        compose(sys.argv[1], sys.argv[2], sys.argv[3:] or list(FORMATS))
