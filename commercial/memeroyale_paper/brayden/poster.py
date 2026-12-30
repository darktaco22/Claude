"""Teaser poster SAVE BRAYDEN: an over the top disaster film poster in cut paper, played straight. One world, three croppings.
1. layers:  blender -b -t 1 --factory-startup --python-use-system-env -P poster.py -- LAYERDIR [names]      env PPU (200), SPP (10), BRAY = folder with look.py, puppets.py ...
2. picture: python3 poster.py LAYERDIR OUTDIR [poster story wide]     light, rays, long shadows and glow are laid over the flat sheets with numpy
The world: x -13 .. 5.4, y -9 .. 9, the threshold of Room 204 at (0, -.6)."""
import json
import os
import sys
import numpy as np
PPU = float(os.environ.get('PPU', 200))
WORLD = (-13.0, -9.0, 5.4, 9.0)
V, SUN = np.array((0, 1.75)), np.array((0, 1.55))                     # where all lines run to; where the light comes from
WE, FE, CE = 2.75, -.62, 4.75                                          # the far wall: half width, floor, ceiling
DW, DT = 1.22, 3.72                                                    # the door: half width, top
#        x      feet   size   picture window (own units, feet at 0,0)
CASTS = dict(APU=(-3.86, -1.95, .97), BONK=(3.97, -1.95, .95), PEPE=(-1.88, -2.66, 1.20), CHILL=(1.69, -2.66, 1.20))
CW = (-2.1, -.35, 2.1, 4.25)
FORMATS = dict(poster=((-5, -7.75, 5, 7.25), (2000, 3000)), story=((-5, -8.889, 5, 8.889), (1080, 1920)), wide=((-12.55, -3.72, 5.23, 6.28), (1920, 1080)))
GOLD, CREAM, RED, INK = 'f7b733', 'f6ecd2', 'd8402c', '101a2c'


# =============================================================== layers (Blender)
CROWD_ = (((-2.42, 1.10, 'C1', 'side', 1, 1), (-3.02, 1.22, 'C15', 'side', 1, 0), (-3.62, 1.36, 'C10', 'side', 1, 1), (-4.38, 1.52, 'C3', 'side', 1, 0), (-5.25, 1.72, 'C14', 'side', 1, 1)),
          ((2.52, 1.10, 'C13', 'side', -1, 1), (3.12, 1.22, 'C5', 'side', -1, 0), (3.72, 1.36, 'C4', 'side', -1, 1), (4.50, 1.52, 'C17', 'side', -1, 0), (5.35, 1.72, 'C12', 'side', -1, 1)))
ARM = {1: (112, 138), 0: (142, 172)}                                  # 1: a camera at the eye, 0: a phone held up high


TV = ((-4.40, 2.62, .74), (4.55, 2.62, .74))


def crowd_box(side, i):
    x, d = CROWD_[side][i][:2]
    y, k = V[1] + (FE - V[1]) * d, .70 * d
    return x - 1.75 * k, y - .3, x + 1.75 * k, y + 4.75 * k


def crowd_place(i, x, d, w, v, f, up):
    """Feet, size and the thing in the raised hand. Everybody's eyes end up at our own height, like in a real corridor."""
    y, k, st = V[1] + (FE - V[1]) * d, .672 * d * (1, .95, 1.04)[i % 3], 1.05
    a, b = np.radians(ARM[up])
    return y, k, x + f * (.10 + (np.sin(a) * .54 + np.sin(b) * .50) * st) * k, y + (2.38 - (np.cos(a) * .54 + np.cos(b) * .50) * st) * k


def layers(D, names):
    src = os.environ.get('BRAY') or os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, src)
    import look as K
    import people as E
    import puppets as U
    import clutter as C
    from look import B, N, P, T, bpy, dk, ell, joint, poly, setup, smooth, mat, link
    from limb import LEN, limb as limb0, stretch
    os.environ.setdefault('SPP', '10')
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
        return hx(rgb(h) * (np.array((.13, .20, .31)) * (1 - .35 * min(t, 1)) + np.array((1.10, .78, .42)) * t))

    def pr(x, y, s):                                                    # a point of the far wall, pulled towards us along the corridor
        return V + (np.array((x, y)) - V) * s

    fall = lambda s, k=1.0: k * 1.05 * float(np.exp(-(s - 1) * 1.25))

    def room():
        j = BASE()
        B(j, -14, -10, 6, 10, '0b1422', 0)
        S = [1, 1.14, 1.32, 1.55, 1.84, 2.2, 2.7, 3.4, 4.4, 5.8]
        g = np.random.default_rng(3)
        for a, b in list(zip(S, S[1:]))[::-1]:                          # near sheets first: each farther one lies on top of the nearer one's edge
            m, w = (a * b) ** .5, g.uniform(.90, 1.10, 6)
            b2 = b * 1.01
            for q in (-1, 1):
                x = q * WE
                P(j, np.array([pr(x, .62, a), pr(x, .62, b2), pr(x, CE, b2), pr(x, CE, a)]), lit('a9c4c6', fall(m, .62) * w[0]), .016)
                P(j, np.array([pr(x, FE, a), pr(x, FE, b2), pr(x, .62, b2), pr(x, .62, a)]), lit('5f94a0', fall(m, .74) * w[1]), .016)
                P(j, np.array([pr(x, .56, a), pr(x, .56, b2), pr(x, .74, b2), pr(x, .74, a)]), lit('efe2c0', fall(m, .85)), .012)
                P(j, np.array([pr(x, FE, a), pr(x, FE, b2), pr(x, FE + .16, b2), pr(x, FE + .16, a)]), lit('38505c', fall(m, .9)), .010)
            P(j, np.array([pr(-WE, CE, a), pr(-WE, CE, b2), pr(WE, CE, b2), pr(WE, CE, a)]), lit('8fa6ac', fall(m, .50) * w[2]), .016)
        # floor tiles, nearer ones bigger; the ones in the light path are gold
        rows = [1.0]
        while rows[-1] < 5.6:
            rows.append(rows[-1] * 1.115 + .012)
        n = 10
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            for c in range(n):
                x0, x1 = -WE + 2 * WE * c / n, -WE + 2 * WE * (c + 1) / n
                p = [pr(x0, FE, a), pr(x0, FE, b), pr(x1, FE, b), pr(x1, FE, a)]
                if min(v[1] for v in p) < -9.4 and max(v[1] for v in p) < -9.1:
                    continue
                on = np.exp(-(abs((x0 + x1) / 2) / 1.05) ** 4)
                t = float(.30 * np.exp(-(a - 1) * .55) + 1.0 * on * np.exp(-(a - 1) * .40))
                P(j, np.array(p), lit(('d9cfb4', '8fa3a4')[(i + c) % 2], t * g.uniform(.93, 1.07)), .009)
        for i in range(1, len(S) - 2):                                  # beams across the ceiling and lamps that are off
            a = S[i]
            P(j, np.array([pr(-WE, CE, a), pr(WE, CE, a), pr(WE, CE, a * 1.03), pr(-WE, CE, a * 1.03)]), lit('c8d2cc', fall(a, .75)), .014)
        for a in (1.10, 1.42, 1.86, 2.5):
            P(j, np.array([pr(-.75, CE, a), pr(.75, CE, a), pr(.75, CE, a * 1.13), pr(-.75, CE, a * 1.13)]), lit('e8efe6', fall(a, .55) + .06), .012)
        for q in (-1, 1):                                               # other rooms, shut
            for a, b in ((1.16, 1.30), (1.60, 1.80), (2.30, 2.62), (3.3, 3.8)):
                x = q * WE
                t = fall((a + b) / 2, .62)
                f = lambda y0, y1, u, w_, c, e=.012: P(j, np.array([pr(x, y0, a + (b - a) * u), pr(x, y0, a + (b - a) * w_), pr(x, y1, a + (b - a) * w_), pr(x, y1, a + (b - a) * u)]), lit(c, t), e)
                f(FE, 3.05, -.10, 1.10, '6a7c84'), f(FE, 2.92, 0, 1, 'b98a58'), f(1.35, 2.45, .28, .72, '20303c', .008), f(.72, .86, .80, .92, 'e8c860', .006)
        # the far wall
        w0 = lit('b9ccc8', .66)
        P(j, poly((-WE, FE), (-.4, FE), (-.38, CE), (-WE, CE)), w0, .02)
        P(j, poly((-.4, FE), (WE, FE), (WE, CE), (-.4, CE)), lit('b9ccc8', .62), .012)
        B(j, -WE, FE, WE, .62, lit('6fa0a8', .72), .012), B(j, -WE, .58, WE, .72, lit('f2e6c4', .85), .008)
        B(j, -WE, FE, WE, FE + .14, lit('38505c', .9), .008)
        B(j, -DW - .20, FE, DW + .20, DT + .20, lit('70848c', 1.05), .026)
        B(j, -DW, FE, DW, DT, 'fff0b8', .008)
        for q, c in ((1, 'ffe08a'), (.72, 'ffe9a4'), (.46, 'fff3c8')):     # the light itself: sheets, brighter to the middle
            P(j, ell(0, 1.75, DW * q * 1.02, 2.15 * q) if q < 1 else np.array([(-DW, FE), (DW, FE), (DW, DT), (-DW, DT)]), c, .008)
        P(j, poly((DW, FE), (DW, DT), (DW + .62, DT + .42), (DW + .62, FE - .40)), lit('c08a50', .55), .024)      # the open leaf, towards us
        P(j, poly((DW + .16, 1.55), (DW + .16, 2.95), (DW + .47, 3.10), (DW + .47, 1.46)), 'ffe08a', .010)
        P(j, ell(DW + .50, 1.02, .05, .06), 'f0d070', .008)
        B(j, -2.42, 2.95, -1.60, 3.59, 'f8edcc', .018)
        T(j, '204', -2.01, 3.27, .46, 'b8341f')

    def brayden():
        P_ = (10, 8, 0, 18, 142, 0)
        E.person('BRAYWARD', 0, -.60, k=.86, z=2, emo='blank', look=(.115, -.15), tilt=-5, arms=P_, m='flat')
        u, f = P_[3:5]
        st, (L1, L2) = stretch(u, f, 1), LEN[1]
        x = .60 + (np.sin(np.radians(u)) * L1 + np.sin(np.radians(f)) * L2) * st
        y = 2.40 - (np.cos(np.radians(u)) * L1 + np.cos(np.radians(f)) * L2) * st
        q = joint(None, (x * .86, -.60 + y * .86 + .20, 3.5))
        q.rotation_euler[2] = .22
        q.scale = (.86, .86, 1)
        B(q, -.17, -.24, .17, .36, '24262e', .014, .05), P(q, ell(0, .24, .035, .035), '50545e', 0)
        for i in range(3):
            P(q, ell(.13, -.14 + i * .10, .10, .046), 'ecc09c', .008)

    def crowd(side, i):
        """One of those who came to watch, drawn in full; the picture turns the light off on them."""
        x, d, w, v, f, up = CROWD_[side][i]
        y, k, hx_, hy_ = crowd_place(i, x, d, w, v, f, up)
        E.person(w, x, y, view='side', face=f, k=k, emo=('worried', 'sad', 'shock')[i % 3], arms=(*ARM[up], 0) * 2)
        q = joint(None, (hx_, hy_, 3))
        q.scale = (k * f, k, 1)
        if up:                                                          # a photo camera at the eye
            B(q, -.30, .02, .30, .42, '6a7284', .014), P(q, ell(.32, .22, .10, .17), '8a94a8', .010), B(q, -.16, .42, .08, .58, '7a8296', .010)
        else:
            B(q, -.13, -.02, .13, .46, '2a2e38', .012, .04)

    def tv(side):
        x, y, k = TV[side]
        q = joint(None, (x, y, 1))
        q.scale = (k * (1, -1)[side], k, 1)
        for a in (-.62, 0, .55):
            P(q, poly((-.05, 0), (.05, 0), (a + .05, -3.2), (a - .05, -3.2)), '30343e', .010)
        B(q, -.75, .0, .55, .72, '2c313c', .020), P(q, poly((.55, .14), (1.02, .02), (1.02, .70), (.55, .58)), '3c4250', .014)
        for a in (-.42, .22):
            P(q, ell(a, .92, .30, .30), '343a46', .014), P(q, ell(a, .92, .09, .09), '8a94a8', .008)

    def meme(w):
        A = dict(PEPE=(30, -72, 0, 50, -42, 0), CHILL=(9, 5, 0, 9, 5, 0), APU=(14, -46, 0, 14, -46, 0), BONK=(12, 6, 0, 20, -76, 0))[w]
        O = dict(PEPE=dict(emo='mad', look=(.03, .05), hands=('fist', 'fist')), CHILL=dict(emo='calm', look=(0, 0)), APU=dict(emo='sad', look=(.03, .07), cry=1), BONK=dict(emo='smug', look=(-.085, .0)))[w]
        O.pop('hands', None)
        U.limb = (lambda *a, **q: limb0(*a, **{**q, 'hand': 'fist'})) if w in ('PEPE', 'BONK') else limb0
        U.puppet(w, 0, 0, z=2, arms=A, m={'BONK': 'smirk', 'CHILL': 'shut', 'PEPE': 'shut', 'APU': 'shut'}[w], **O)

        def hand(q, z=.62):
            u, f = (A[:2], A[3:5])[q > 0]
            st = stretch(u, f, 0)
            return joint(None, (q * .70 + q * st * (np.sin(np.radians(u)) * LEN[0][0] + np.sin(np.radians(f)) * LEN[0][1]), 1.06 - st * (np.cos(np.radians(u)) * LEN[0][0] + np.cos(np.radians(f)) * LEN[0][1]), 2 + z))
        if w == 'BONK':                                                 # what the drama brought in
            q = hand(1, .095)
            q.location[1] += .02
            for i, a in enumerate((44, 26, 8, -10, -28)):
                n = joint(q, (0, 0, i * .004))
                n.rotation_euler[2] = np.radians(a)
                B(n, -.15, .0, .15, .68, ('7db06a', '93c47e')[i % 2], .012), B(n, -.105, .06, .105, .62, ('93c47e', 'a9d494')[i % 2], .004)
                T(n, '$', 0, .46, .25, '2f6a35')
        if w == 'APU':                                                  # flowers, both hands
            q = joint(None, (0, .50, 2.62))
            P(q, poly((-.10, -.30), (.10, -.30), (.42, .42), (-.42, .42)), 'f4ead0', .018)
            for x, y, c, a in ((-.34, .52, 'e8503c', 0), (.0, .60, 'f6c23c', 0), (.34, .52, 'f08ab0', 0), (-.16, .40, 'f7f2e6', 0), (.18, .40, 'e8503c', 0)):
                for i in range(5):
                    b = np.radians(i * 72 + 20)
                    P(q, ell(x + np.cos(b) * .085, y + np.sin(b) * .085, .075, .055, i * 72 + 20), c, .010)
                P(q, ell(x, y, .05, .05), 'b8741c' if c != 'f6c23c' else 'a04a20', .008)
            P(q, poly((-.24, -.36), (.24, -.36), (.36, .24), (.02, .06), (-.36, .24)), 'e6d6ae', .016)
            for s in (-1, 1):
                h = joint(q, (s * .20, -.16, .01))
                h.rotation_euler[2] = np.radians(s * 24)
                P(h, ell(0, 0, .15, .17), '9ad84e', .014)
                for i in (-1, 0, 1):
                    U.stroke(h, (-s * .13, i * .07), (-s * .02, i * .06), .004, .014, '4c7a26')

    def rays():
        j = BASE()
        g = np.random.default_rng(11)
        a = -14
        n = 0
        while a < 194:
            w = g.uniform(5.5, 10.5)
            p = lambda d, rr: SUN + (0, .3) + np.array((np.cos(np.radians(d)), np.sin(np.radians(d)))) * rr
            P(j, np.array([p(a + w * .34, .9), p(a, 16), p(a + w, 16), p(a + w * .66, .9)]), ('ffd978', 'ffc850')[n % 2], .03)
            a += w + g.uniform(4.0, 8.0)
            n += 1

    # ----------------------------------------------------- lettering
    def letters(j, s, x, y, size, face, edge, back, align='CENTER', wild=1.0, gap=.03, z=0, grow=(.052, .024), wide=1.0):
        """Big letters: three sheets each (a dark card, a coloured card, the face), glued on by hand."""
        import cut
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

    BILL = (("ROOM 204 PRESENTS", "A VERY SMALL LIE BY BONK"), "PEPE   APU   CHILL GUY   BONK   AND BRAYDEN AS THE MAN WHO IS FINE",
            "SCISSORS BY PEPE   GLUE BY APU   REGRETS BY CHILL GUY   ACCOUNTING BY NOBODY   WISDOM TEETH REMOVED BY A DENTIST",
            "GRANDMA ASKED TO BE MENTIONED   NO PATIENTS WERE SAVED BECAUSE NONE NEEDED IT   MADE ENTIRELY OF PAPER")

    def rated(j, x, y, k=1.0):
        B(j, x - .55 * k, y - .36 * k, x + .55 * k, y + .36 * k, CREAM, .012)
        B(j, x - .51 * k, y - .32 * k, x - .13 * k, y + .32 * k, INK, .005)
        T(j, 'F', x - .32 * k, y, .62 * k, CREAM)
        for i, s in enumerate(('FINE', 'HE IS', 'FINE')):
            T(j, ('RATED F', 'FOR', 'FINE')[i], x + .19 * k, y + (.19 - i * .19) * k, .17 * k, INK)

    TOP = "FOUR MEMES.  ONE LAST WISH.  ZERO SYMPTOMS."

    def text_poster():
        j = BASE()
        letters(j, TOP, 0, 6.52, .50, CREAM, '8a5a24', INK, wild=.7, gap=.10, wide=1.12)
        letters(j, 'SAVE', 0, -3.62, 1.75, CREAM, RED, INK, wide=1.35, gap=.05)
        letters(j, 'BRAYDEN', 0, -5.12, 3.35, GOLD, RED, INK, wide=1.32)
        letters(j, "HE'S FINE.", 0, -6.48, .84, CREAM, '7a8a90', INK, wild=.8, wide=1.2, gap=.12)
        T(j, 'A MEME ROYALE EPISODE', -4.55, -6.50, .30, CREAM, 'LEFT'), T(j, 'COMING SOON', 4.55, -6.50, .30, GOLD, 'RIGHT')
        for i, s in enumerate((BILL[1], BILL[2], BILL[3])):
            T(j, s, 0, -7.00 - i * .215, .165, 'b9c6cc')

    def text_story():
        j = BASE()
        letters(j, TOP, 0, 5.98, .50, CREAM, '8a5a24', INK, wild=.7, gap=.10, wide=1.10)
        letters(j, 'SAVE', 0, -3.42, 1.40, CREAM, RED, INK, wide=1.35, gap=.05)
        letters(j, 'BRAYDEN', 0, -4.52, 2.50, GOLD, RED, INK, wide=1.62)
        letters(j, "HE'S FINE.", 0, -5.62, .62, CREAM, '7a8a90', INK, wild=.8, wide=1.2, gap=.12)
        T(j, 'A MEME ROYALE EPISODE', -4.45, -5.62, .34, CREAM, 'LEFT'), T(j, 'COMING SOON', 4.45, -5.62, .34, GOLD, 'RIGHT')

    def text_wide():
        j = BASE()
        letters(j, TOP, -9.0, 5.15, .40, CREAM, '8a5a24', INK, wild=.7, gap=.08, wide=1.08)
        letters(j, 'SAVE', -9.0, 2.92, 2.6, CREAM, RED, INK, wide=1.35, gap=.05)
        letters(j, 'BRAYDEN', -9.0, .95, 2.66, GOLD, RED, INK, wide=1.08)
        letters(j, "HE'S FINE.", -9.0, -1.05, 1.0, CREAM, '7a8a90', INK, wild=.8, wide=1.2, gap=.12)
        T(j, 'A MEME ROYALE EPISODE', -11.95, -2.60, .36, CREAM, 'LEFT'), T(j, 'COMING SOON', -6.05, -2.60, .36, GOLD, 'RIGHT')

    TODO = dict(room=(room, WORLD), rays=(rays, WORLD), brayden=(brayden, (-1.6, -.9, 1.6, 3.7)))
    for q in (0, 1):
        TODO[f'tv_{q}'] = ((lambda q=q: tv(q)), (TV[q][0] - 1, 0, TV[q][0] + 1, 3.8))
        for i in range(5):
            TODO[f'crowd_{q}_{i}'] = ((lambda q=q, i=i: crowd(q, i)), crowd_box(q, i))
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
            ppu = PPU * .54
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

    img = img * (1 - .34 * np.clip((R - 2.2) / 3.5, 0, 1))[..., None]
    # --- rays: vellum, strong at the door, gone at the edges
    r = cv2.resize(load('rays'), (W, H))
    a = r[..., 3] * np.clip(1.32 * np.exp(-R / 4.4) - .05, 0, .72) * np.clip((R - 1.5) / 1.2, 0, 1)
    f = np.clip((R - 1.5) / 5.5, 0, 1)[..., None]
    img = img * (1 - a[..., None] * .62) + r[..., :3] * (1 - f + f * HX('ff9a48')) * a[..., None] * .98
    del r
    p_ = np.maximum(1, (V[1] - (WORLD[3] - yy / S)) / (V[1] - FE))        # the light on the floor, down the middle of the corridor
    on = np.exp(-np.abs((xx / S + WORLD[0]) / p_ / 1.08) ** 6) * np.exp(-(p_ - 1) * .75) * (yy > px(0, FE)[1])
    img = img * (1 + on[..., None] * HX('ffc070') * 1.15)
    img += (blur(np.exp(-(R / 1.9) ** 2), .05) * .22)[..., None] * HX('ffb040')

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

    c, a, at = figure('brayden', (-1.6, -.9, 1.6, 3.7), 1, 1.04, .0)
    over((at[0] - .0 * S, at[1]), HX('fffbe8'), cv2.dilate(a, np.ones((3, 3)), iterations=max(1, int(.05 * S / 1.0))) * .9)       # a halo, cut out of course
    soft(a, at, .03, .04, .03, .5)
    over(at, np.clip(c * HX('fff4e0') * 1.02, 0, 1), a)
    # his shadow falls to us, down the light
    def cast(n, a, x, y, k, box, reach, spread, o):
        """The shadow of a figure on the floor: its own outline laid down towards us, away from the door."""
        h, w = a.shape
        s = S
        fx, fy = px(x, y)
        gx, gy = px(0, -.62)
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
        img[:] = img * (1 - m[..., None]) + HX('0c1526') * m[..., None]

    cast('brayden', a, 0, -.60, 1, (-1.6, -.3, 1.6, 4.3), .55, 1.35, .50)
    FL = []
    for q in (0, 1):                                                   # those at the back first; a phone held up is lit, a camera flashes
        c, a, at = figure(f'tv_{q}', (TV[q][0] - 1, 0, TV[q][0] + 1, 3.8), 1, .30, 1.0, cool=.7, warm=.30, d=.030)
        over(at, np.clip(c, 0, 1), a)
        for i, p in enumerate(CROWD_[q]):
            c, a, at = figure(f'crowd_{q}_{i}', crowd_box(q, i), 1, .30 - .035 * i, .95, cool=.72, warm=.34, d=.034)
            soft(a, at, .05 * p[4], .06, .06, .7)
            over(at, np.clip(c, 0, 1), a)
            y, k, u_, v_ = crowd_place(i, *p)
            if p[5]:
                FL.append((u_ - p[4] * .04 * k, v_ + .62 * k, (.62, .84, .9)[len(FL) % 3]))
                continue
            t = [px(u_ + p[4] * a_ * k, v_ + b_ * k) for a_, b_ in ((-.10, .02), (.10, .02), (.10, .42), (-.10, .42))]
            m = np.zeros((H, W), np.uint8)
            cv2.fillPoly(m, [np.int32(t)], 255, cv2.LINE_AA)
            m = m.astype(np.float32) / 255
            img = img * (1 - m[..., None]) + HX('a8dcf4') * m[..., None] + blur(m, .12)[..., None] * HX('6ab4e0') * .55
    for x, y, k in [FL[1], FL[3], FL[4]]:                       # a white star cut out, and its glow
        gx, gy = px(x, y)
        d = np.hypot(xx - gx, yy - gy) / S
        img += (np.exp(-(d / (k * .95)) ** 2) * .42 + np.exp(-(d / (k * .4)) ** 2) * .4)[..., None] * HX('e8f2ff')
        p = [(gx + np.cos(t) * q * S * k * .52, gy + np.sin(t) * q * S * k * .52) for t, q in ((i * np.pi / 8 + .2, (1, .36, .62, .30)[i % 4]) for i in range(16))]
        for o, c, al in (((.02, .03), '1a2840', .5), ((0, 0), 'ffffff', 1)):
            m = np.zeros((H, W), np.uint8)
            cv2.fillPoly(m, [np.int32([(u + o[0] * S, v + o[1] * S) for u, v in p])], 255, cv2.LINE_AA)
            m = m.astype(np.float32)[..., None] / 255 * al
            img = img * (1 - m) + HX(c) * m
    img = np.clip(img, 0, 1.1)
    # --- the four
    F = {}
    for n in ('APU', 'BONK', 'PEPE', 'CHILL'):
        x, y, k = CASTS[n]
        F[n] = figure(n, (x + CW[0] * k, y + CW[1] * k, x + CW[2] * k, y + CW[3] * k), k, .92, .95, cool=.06, warm=.20, feet=.42)
        cast(n, F[n][1], x, y, k, CW, .82, 1.45, .66)
    for n in ('APU', 'BONK', 'PEPE', 'CHILL'):
        c, a, at = F[n]
        soft(a, at, .07 * np.sign(CASTS[n][0]), .10, .07, .60), soft(a, at, .03 * np.sign(CASTS[n][0]), .04, .018, .5)
        over(at, np.clip(c, 0, 1), a)
    # --- scraps in the light
    g = np.random.default_rng(5)
    for i in range(150):
        t, d = g.uniform(-.25, np.pi + .25), g.uniform(1.6, 9)
        x, y = SUN + (np.cos(t) * d, np.sin(t) * d)
        q = g.uniform(.012, .036) * S
        gx, gy = px(x, y)
        a = g.uniform(0, 6)
        m = np.int32([(gx + np.cos(a + b) * q * g.uniform(.6, 1.2), gy + np.sin(a + b) * q) for b in (0, 1.6, 3.1, 4.6)])
        if any(abs(x - CASTS[n][0]) < 1.5 * CASTS[n][2] and CASTS[n][1] < y < CASTS[n][1] + 4 * CASTS[n][2] for n in CASTS) or (abs(x) < 1.3 and y < 3.8):
            continue
        cv2.fillPoly(img, [m], [float(v) for v in HX('ffe3a0') * np.exp(-d / 14)], cv2.LINE_AA)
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
            dk_ = np.clip((-3.6 - ux) / 5.5, 0, 1) * .52
        else:                                                          # the floor goes dark under the title, the ceiling under the line on top
            dk_ = np.maximum(np.clip((-2.7 - uy) / 1.5, 0, 1) * .66, np.clip((uy - 4.0) / 2.6, 0, 1) * .50)
        dk_ = np.maximum(dk_, np.clip(np.hypot((u / w_ - .5) * 1.75, (v / h_ - .5) * 1.75) - .62, 0, 1) * .75)
        p = p * (1 - dk_[..., None]) + p * HX('2a4060') * dk_[..., None]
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
        p = p + ((1 - l) ** 4)[..., None] * HX('0c1c34') * .16
        o = (np.clip(p, 0, 1) * 255 + .5).astype(np.uint8)
        f = f'{OUT}/' + dict(poster='Save_Brayden_poster.png', story='Save_Brayden_poster_story.jpg', wide='Save_Brayden_poster_wide.jpg')[w]
        cv2.imwrite(f, o, [cv2.IMWRITE_JPEG_QUALITY, 94] if f.endswith('jpg') else [cv2.IMWRITE_PNG_COMPRESSION, 9])
        print(f, o.shape)


if __name__ == '__main__':
    if '--' in sys.argv:
        A = sys.argv[sys.argv.index('--') + 1:]
        layers(A[0], A[1:])
    else:
        compose(sys.argv[1], sys.argv[2], sys.argv[3:] or list(FORMATS))
