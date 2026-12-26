"""The film: Pepe vs Giga Chad, 15 bars of the Meme Royale instrumental. Times in bars; every cut is on the grid."""
import math
import random

BPM = 130.06
BAR = 4 * 60 / BPM                      # 1.8453 s
FPS = 24
TAIL = 0.45                             # bars of ring-out after bar 15


def fr(bar):
    return int(round(bar * BAR * FPS))


# name, first bar, size, subject  (sizes and subjects feed the cutting check)
EDL = [('est', 0, 'EWS', 'both'), ('peyes', .75, 'ECU', 'pepe'), ('gjaw', 1.25, 'CU', 'giga'), ('dashP', 1.625, 'WS', 'pepe'), ('dashG', 2, 'MLS', 'giga'),
       ('leap', 2.25, 'EWS', 'both'), ('clash', 2.5, 'WS', 'both'), ('rush', 3.125, 'MLS', 'both'), ('swing', 3.875, 'WS', 'both'), ('vanish', 4.25, 'MS', 'giga'),
       ('dive', 4.5, 'WS', 'both'), ('bored', 5, 'CU', 'giga'), ('punch', 5.375, 'WS', 'both'), ('fly', 5.875, 'MLS', 'pepe'), ('slide', 6.125, 'WS', 'pepe'),
       ('draw', 6.5, 'MCU', 'pepe'), ('throw', 6.875, 'CU', 'card'), ('circle', 7.125, 'EWS', 'moodeng'), ('charge', 7.5, 'MS', 'moodeng'), ('stop', 7.8, 'WS', 'both'),
       ('glow', 8.6, 'ECU', 'pepe'), ('aura', 9, 'WS', 'pepe'), ('name', 9.7, 'CU', 'pepe'), ('slam', 10, 'MLS', 'pepe'), ('gcu', 10.5, 'MCU', 'giga'),
       ('erupt', 11, 'EWS', 'giga'), ('far', 11.75, 'EWS', 'city'), ('smoke', 12.5, 'MLS', 'giga'), ('shock', 13.5, 'CU', 'pepe'), ('end', 14, 'WS', 'both')]
END = 15 + TAIL
SPAN = {s[0]: (fr(s[1]), fr(EDL[i + 1][1]) if i + 1 < len(EDL) else fr(END)) for i, s in enumerate(EDL)}
TOTAL = fr(END)
PEPE_X, GIGA_X = -6.0, 2.4              # where the two stand after the kick


def ease(u):
    u = min(1, max(0, u))
    return u * u * (3 - 2 * u)


def snap(u, p=4):
    """Anime spacing: most of the move happens at once, then it settles."""
    u = min(1, max(0, u))
    return 1 - (1 - u) ** p


def mix(a, b, w):
    return tuple(x + (y - x) * w for x, y in zip(a, b))


class Shot:
    """setup(A) builds the actors; pose(n) is called with the frame inside the shot held on twos; cam(n) every frame."""
    set_ = True
    lookd = {}
    rate = 3                                            # frames each drawing is held: 3 calm, 2 action (the count anime uses)

    def __init__(self, name):
        self.name = name
        self.f0, self.f1 = SPAN[name]
        self.n = self.f1 - self.f0

    def hold(self, n):
        """The drawing on screen at frame n (its first frame). Camera and characters change together."""
        return n // self.rate * self.rate

    def b(self, bars):
        """Frame inside the shot of an absolute bar."""
        return bars * BAR * FPS - self.f0


# arms as directions in the character's own space: x its left, -y ahead, z up
CROSSED = [('LeftArm', (.10, -.42, -.90)), ('RightArm', (-.10, -.50, -.86)), ('LeftForeArm', (-.90, -.42, .22)), ('RightForeArm', (.92, -.30, .10)),
           ('LeftHand', (-.96, -.05, .30)), ('RightHand', (.96, .10, .12))]
ARMS_BACK = [('LeftArm', (.55, .75, -.35)), ('RightArm', (-.55, .75, -.35)), ('LeftForeArm', (.35, .93, .05)), ('RightForeArm', (-.35, .93, .05)),
             ('LeftHand', (.3, .95, .1)), ('RightHand', (-.3, .95, .1))]


class est(Shot):
    def setup(s, A):
        s.p = A.Toon('pepe', 'pepe', (-2.6, 0, 0), 96, face='angry')
        s.g = A.Toon('giga', 'giga', (2.6, 0, 0), 262, 1.15, face='smirk')
        A.fists(s.g)
        s.A = A

    def pose(s, n):
        A = s.A
        A.put(s.p, A.key(s.p, 'ready', (n * 1.25) % 44))
        A.put(s.g, A.key(s.g, 'idle', 20 + n * 1.25))

    def cam(s, n):
        u = ease(n / (s.n * .62))
        return dict(loc=mix((-3.5, -8.4, 1.5), (-2.7, -7.7, .80), n / s.n), look=mix((1.2, 0, 7.0), (.25, 0, 2.05), u), lens=24)


class peyes(Shot):
    def setup(s, A):
        s.A = A
        s.p = A.Toon('pepe', 'pepe', (-2.6, 0, 0), 90, face='angry')

    def pose(s, n):
        s.p.face('calm' if n < 6 else 'angry')
        s.A.put(s.p, s.A.key(s.p, 'idle', 10 + n, turn={'Head': (6 - 6 * snap((n - 4) / 8), 0, 0)}))

    def cam(s, n):
        u = n / s.n
        return dict(loc=mix((-1.05, -.34, 1.13), (-1.25, -.30, 1.14), u), look=(-2.42, 0, 1.222), lens=88, roll=-3)


class gjaw(Shot):
    def setup(s, A):
        s.A = A
        s.g = A.Toon('giga', 'giga', (2.6, 0, 0), 262, 1.15, face='serious')

    def pose(s, n):
        s.g.face('serious' if n < 8 else 'smirk')
        s.A.put(s.g, s.A.key(s.g, 'idle', 30 + n, turn={'Head': (-6 + 8 * snap((n - 6) / 6), 0, 5)}))

    def cam(s, n):
        return dict(loc=mix((1.52, -.62, 1.42), (1.62, -.55, 1.45), n / s.n), look=(2.52, .06, 1.80), lens=60, roll=7)


class dashP(Shot):
    rate = 2
    set_ = False

    def setup(s, A):
        s.A = A
        s.p = A.Toon('pepe', 'pepe', (0, 0, 0), 90, face='shout')

    def pose(s, n):
        A = s.A
        A.put(s.p, A.key(s.p, 'run', (n * 1.9) % 16.8, aims=ARMS_BACK, turn={'Head': (-20, 0, 0)}))
        A.place(s.p, (mix((-1.6,), (.25,), snap(n / s.n, 2))[0], 0, .10 + .06 * abs(math.sin(n * .9))), 90, pitch=30)

    def cam(s, n):
        return dict(loc=(.45, -3.0, .62), look=(-.05, 0, .86), lens=40, roll=-5)


class dashG(Shot):
    rate = 2
    set_ = False

    def setup(s, A):
        s.A = A
        s.g = A.Toon('giga', 'giga', (3, 0, 0), 270, 1.15, face='smirk')
        A.fists(s.g)

    def pose(s, n):
        A = s.A
        A.put(s.g, A.key(s.g, 'run', (n * 1.7) % 16.8, turn={'Head': (-14, 0, 0)}))
        A.place(s.g, (mix((3.0,), (1.75,), (n / s.n) ** 1.4)[0], 0, 0), 270, pitch=17)

    def cam(s, n):
        return dict(loc=(-.45, -.62, .55), look=(2.2, -.02, 1.32), lens=25, roll=6)


class Duel(Shot):
    """The hand-posed fight (duel.py): one held drawing at a time, then the next. cams: [(from frame, camera)]."""

    def setup(s, A):
        import duel
        s.D, s.X = duel, duel.Actors()

    def hold(s, n):
        import xsheet
        return xsheet.start(s.name, n)

    def pose(s, n):
        s.X.put(s.name, s.D.index(s.name, n))

    def cam(s, n):
        c = [q for f, q in s.cams if f <= n][-1]
        return dict(c)


class leap(Duel):
    cams = [(0, dict(loc=(-.1, -6.3, .55), look=(0, 0, 1.85), lens=29)), (3, dict(loc=(-.1, -5.7, .55), look=(0, 0, 1.95), lens=29)),
            (6, dict(loc=(-.1, -5.0, .55), look=(0, 0, 2.05), lens=29)), (9, dict(loc=(-.1, -4.6, .55), look=(0, 0, 2.05), lens=29))]


class clash(Duel):
    cams = [(0, dict(loc=(-.55, -3.55, .95), look=(.02, 0, 1.72), lens=33, roll=5)), (17, dict(loc=(-.2, -5.0, .6), look=(0, 0, 1.35), lens=30, roll=-3)),
            (23, dict(loc=(-.2, -5.0, .6), look=(0, 0, 1.05), lens=30, roll=0))]


class rush(Duel):
    cams = [(0, dict(loc=(-1.05, -2.85, .70), look=(-.28, 0, 1.12), lens=32, roll=-5)), (14, dict(loc=(-.75, -2.35, .75), look=(-.18, 0, 1.18), lens=32, roll=-7)),
            (27, dict(loc=(-.9, -3.0, .60), look=(-.22, 0, 1.30), lens=32, roll=4))]


class swing(Duel):
    cams = [(0, dict(loc=(-1.0, -3.0, .60), look=(-.18, 0, 1.25), lens=32, roll=6)), (8, dict(loc=(-.6, -3.5, .50), look=(-.38, 0, 1.10), lens=30, roll=-7))]


class vanish(Duel):
    cams = [(0, dict(loc=(-.6, -3.3, .55), look=(-.38, 0, 1.12), lens=30, roll=-7)), (6, dict(loc=(-1.0, -1.7, 1.35), look=(.22, 0, 1.68), lens=40, roll=0))]


class dive(Duel):
    cams = [(0, dict(loc=(.75, -2.7, .60), look=(-1.62, 0, 3.80), lens=30, roll=-8)), (10, dict(loc=(-.6, -4.6, .60), look=(-.35, 0, 2.0), lens=28, roll=6)),
            (11, dict(loc=(-.7, -3.9, .75), look=(-.10, 0, 1.95), lens=30, roll=6))]


class bored(Duel):
    cams = [(0, dict(loc=(-.78, -1.10, 1.80), look=(.29, .03, 1.88), lens=50, roll=0)), (8, dict(loc=(-.74, -1.02, 1.81), look=(.30, .02, 1.88), lens=52, roll=0))]


class punch(Duel):
    cams = [(0, dict(loc=(-.2, -3.4, .60), look=(-.25, 0, 1.35), lens=30, roll=5)), (5, dict(loc=(-.9, -3.0, .60), look=(-.42, 0, 1.22), lens=30, roll=-6)),
            (16, dict(loc=(-1.2, -4.6, .55), look=(-1.5, 0, 1.20), lens=27, roll=-9))]


class fly(Shot):
    rate = 2

    def setup(s, A):
        import duel
        s.A, s.X = A, duel.Actors()

    def pose(s, n):
        A, X = s.A, s.X
        A.put(X.a['pepe'], X.k[('pepe', 'flung')])
        X.a['pepe'].face('shock')
        x = [-1.5, -2.6, -3.8, -5.0, -6.2, -7.2][min(5, n // 2)]
        A.place(X.a['pepe'], (x, 0, 1.15 - .05 * n), 90, pitch=-20 - 3 * n)
        A.put(X.a['giga'], X.k[('giga', 'gut')])
        A.place(X.a['giga'], (.6, 0, 0), 270, pitch=6)

    def cam(s, n):
        return dict(loc=(1.75, -1.15, 1.45), look=(-3.6, .1, 1.35), lens=30, roll=-8)


class slide(Shot):
    rate = 2
    def setup(s, A):
        s.A = A
        s.p = A.Toon('pepe', 'pepe', (-3, 0, 0), 90, face='shock')
        low = [('LeftArm', (.7, -.3, -.6)), ('LeftForeArm', (.35, -.55, -.75)), ('RightArm', (-.8, .4, -.2)), ('RightForeArm', (-.7, .5, .45))]
        s.k0 = A.key(s.p, 'hit', 4, turn={'Spine': (-24, 0, 0)})
        s.k1 = A.key(s.p, 'ready', 10, aims=low, hips=(0, .02, -.10), turn={'Spine': (24, 0, 0), 'Head': (-14, 0, 0)})

    def pose(s, n):
        u = n / s.n
        s.p.face('shock' if n < 6 else 'angry')
        s.A.put(s.p, s.A.blend(s.k0, s.k1, snap((n - 2) / 8, 3)))
        s.x = mix((-3.1,), (PEPE_X,), snap(u, 3))[0]
        s.A.place(s.p, (s.x, 0, 0), 90, pitch=-10 * (1 - snap(u, 2)))

    def cam(s, n):
        return dict(loc=(-3.9, -2.75, .36), look=(s.x * .62 - 1.98, 0, .74), lens=28, roll=-6)


class draw(Shot):
    def setup(s, A):
        s.A = A
        s.p = A.Toon('pepe', 'pepe', (PEPE_X, 0, 0), 90, face='angry')
        s.c = A.quad('card', .24, .336, A.W + '/tex/card.png')
        a0 = [('RightArm', (-.75, -.10, -.75)), ('RightForeArm', (-.30, .10, .95)), ('RightHand', (-.1, 0, 1))]
        a1 = [('RightArm', (-.74, -.62, -.18)), ('RightForeArm', (-.22, -.55, .84)), ('RightHand', (-.10, -.35, .93))]
        tw = {'Spine': (4, 0, 14), 'Head': (0, 0, -12)}
        s.k0 = A.key(s.p, 'idle', 5, aims=a0, turn=tw)
        s.k1 = A.key(s.p, 'idle', 5, aims=a1, turn=tw)

    def pose(s, n):
        A = s.A
        A.put(s.p, A.blend(s.k0, s.k1, snap((n - 2) / 6)))
        import bpy
        bpy.context.view_layer.update()
        h, f = A.joint(s.p, 'RightHand'), A.joint(s.p, 'RightForeArm')
        d = (h - f).normalized()
        s.c.location = (h.x + d.x * .12 - .035, h.y + d.y * .12 + .02, h.z + .30)
        s.c.rotation_euler = (0, A.R(-9), A.R(60 + 300 * (1 - snap((n - 2) / 9))))

    def cam(s, n):
        return dict(loc=mix((-4.62, -1.02, 1.02), (-4.85, -.93, 1.05), n / s.n), look=(-5.93, -.17, 1.31), lens=30, roll=4)


class throw(Shot):
    rate = 2
    set_ = False

    def setup(s, A):
        s.A = A
        s.p = A.Toon('pepe', 'pepe', (PEPE_X, 0, 0), 90, face='shout')
        s.c = A.quad('card', .30, .42, A.W + '/tex/card.png')
        s.k = A.key(s.p, 'idle', 5, aims=[('RightArm', (-.25, -.95, .05)), ('RightForeArm', (.02, -1, .08)), ('RightHand', (0, -1, .1)), ('LeftArm', (.6, .7, -.4)), ('LeftForeArm', (.3, .9, 0))],
                    turn={'Spine': (12, 0, 24), 'Head': (-6, 0, -20)})

    def pose(s, n):
        s.A.put(s.p, s.k)
        u = n / s.n
        a = mix((-5.2, -.30, .92), (-4.20, -.79, 1.03), u ** 1.4)
        s.c.location = a
        s.c.rotation_euler = (s.A.R(8), s.A.R(-20 + 28 * u), s.A.R((258, 296, 128, 62, 84, 90)[min(5, n // 2)]))

    def cam(s, n):
        return dict(loc=(-3.75, -.62, 1.06), look=(-5.9, 0, 1.06), lens=26, roll=-8)


MOO = 1.35


class circle(Shot):
    rate = 2
    def setup(s, A):
        s.A = A
        s.m = A.Toon('moodeng', 'moodeng', (-2.6, 0, -4), 90, MOO)
        s.p = A.Toon('pepe', 'pepe', (PEPE_X, 0, 0), 90, face='shout')
        s.k = A.key(s.p, 'idle', 5, aims=[('RightArm', (-.25, -.95, .15)), ('RightForeArm', (.02, -1, .2)), ('RightHand', (0, -1, .1)), ('LeftArm', (.6, .7, -.4))])

    def pose(s, n):
        A = s.A
        A.put(s.p, s.k)
        t = n - 7
        z = -4 if t < 0 else (-2.9 + 4.1 * snap(t / 9, 2) if t < 9 else 1.2 - 1.2 * min(1, ((t - 9) / 6) ** 2))
        A.put(s.m, A.key(s.m, 'attack2', 8 if t < 9 else min(24, 8 + (t - 9) * 1.5)))
        A.place(s.m, (-2.6, 0, max(z, 0) if t >= 9 else z), 90, pitch=-22 * (1 - ease((t - 7) / 6)))

    def cam(s, n):
        return dict(loc=mix((-1.2, -7.6, .55), (-1.5, -7.2, .65), n / s.n), look=(-3.0, 0, 1.95), lens=25, roll=-3)


class charge(Shot):
    rate = 2
    set_ = False

    def setup(s, A):
        s.A = A
        s.m = A.Toon('moodeng', 'moodeng', (-3, 0, 0), 90, MOO)

    def pose(s, n):
        s.A.put(s.m, s.A.key(s.m, 'run', (n * 2.2) % 12))
        s.A.place(s.m, (mix((-3.2,), (-1.15,), n / s.n)[0], 0, .1 * abs(math.sin(n))), 90)

    def cam(s, n):
        return dict(loc=(1.9, -1.0, .6), look=(-1.4, 0, 1.42), lens=23, roll=8)


class stop(Shot):
    HIT = 8.0

    def setup(s, A):
        s.A = A
        s.m = A.Toon('moodeng', 'moodeng', (-2, 0, 0), 90, MOO)
        s.g = A.Toon('giga', 'giga', (GIGA_X, 0, 0), 270, 1.15, face='serious')
        s.k0 = A.key(s.g, 'idle', 20)
        s.k1 = A.key(s.g, 'idle', 20, aims=[('RightArm', (.05, -.97, -.22)), ('RightForeArm', (.10, -.99, -.06)), ('RightHand', (.10, -.45, .9))], turn={'Head': (3, 0, 0)})
        s.k2 = A.key(s.g, 'idle', 20, aims=[('RightArm', (.05, -.93, .36)), ('RightForeArm', (.10, -.98, .05)), ('RightHand', (.10, -.90, -.42))], turn={'Head': (10, 0, 0)})
        s.k3 = A.key(s.g, 'idle', 20, aims=[('RightArm', (.05, -.90, .42)), ('RightForeArm', (.10, -.94, .30)), ('RightHand', (.10, -.97, -.18))], turn={'Head': (10, 0, 0)})

    def pose(s, n):
        A, h = s.A, s.b(s.HIT)
        x1 = GIGA_X - .62 - 1.42 * MOO
        x = x1 - 1.9 * max(0, 1 - n / h) if n < h else x1
        run = n < h + 14
        A.put(s.m, A.key(s.m, 'run', (n * 2.2) % 12) if run else A.key(s.m, 'emote' if n < h + 18 else 'idle', ((n - h) * 1.3) % 48))
        A.place(s.m, (x, 0, 0), 90)
        s.g.face('serious' if n < h + 13 else 'smirk')
        if n < h + 15:
            k = A.blend(s.k0, s.k1, snap((n - h + 4) / 4))
        else:
            t = n - h - 15
            k = A.blend(s.k1, s.k2, ease(t / 4)) if t < 4 else A.blend(s.k2, s.k3, .5 - .5 * math.cos((t - 4) * math.pi / 3))
        A.put(s.g, k)
        d = .13 * math.exp(-max(0, n - h) / 4) if n >= h else 0
        A.place(s.g, (GIGA_X + d, 0, 0), 270)

    def cam(s, n):
        u = ease((n - s.b(8.05)) / (s.n - s.b(8.05)))
        return dict(loc=mix((.35, -6.6, 1.0), (.65, -5.9, 1.12), u), look=mix((.25, 0, 1.30), (.55, 0, 1.36), u), lens=32)


class glow(Shot):
    def setup(s, A):
        s.A = A
        s.p = A.Toon('pepe', 'pepe', (PEPE_X, 0, 0), 90, face='angry')

    def pose(s, n):
        s.p.face('angry' if n < 7 else 'glow')
        s.A.put(s.p, s.A.key(s.p, 'idle', 10, turn={'Head': (16 - 20 * snap((n - 5) / 7, 3), 0, 0)}))

    def cam(s, n):
        return dict(loc=mix((-4.75, -.52, .98), (-4.95, -.45, 1.0), n / s.n), look=(-5.83, -.01, 1.20), lens=54, roll=5)


class aura(Shot):
    def setup(s, A):
        s.A = A
        s.p = A.Toon('pepe', 'pepe', (PEPE_X, 0, 0), 90, face='glow')
        s.k0 = A.key(s.p, 'idle', 10, aims=[('LeftArm', (.65, -.2, -.72)), ('LeftForeArm', (.45, -.6, -.65)), ('RightArm', (-.65, -.2, -.72)), ('RightForeArm', (-.45, -.6, -.65))], turn={'Spine': (12, 0, 0)})
        s.k1 = A.key(s.p, 'idle', 10, aims=[('LeftArm', (.80, -.15, .55)), ('LeftForeArm', (.22, -.12, .97)), ('LeftHand', (-.1, 0, 1)), ('RightArm', (-.80, -.15, .55)), ('RightForeArm', (-.22, -.12, .97)), ('RightHand', (.1, 0, 1))],
                     turn={'Spine': (-9, 0, 0), 'Head': (-4, 0, 0)})

    def pose(s, n):
        u = n / s.n
        s.A.put(s.p, s.A.blend(s.k0, s.k1, ease((u - .15) / .6)))
        s.A.place(s.p, (PEPE_X, 0, .26 * ease((u - .3) / .6)), 90)

    def cam(s, n):
        u = ease(n / s.n)
        return dict(loc=mix((-3.9, -2.9, .28), (-4.15, -2.0, .22), u), look=mix((-5.95, 0, 1.15), (-5.95, 0, 1.48), u), lens=mix((26,), (28,), u)[0], roll=mix((-6,), (4,), u)[0])


class name(Shot):
    rate = 2
    set_ = False

    def setup(s, A):
        s.A = A
        s.p = A.Toon('pepe', 'pepe', (PEPE_X, 0, .25), 90, face='shout')
        s.k = A.key(s.p, 'idle', 10, aims=[('LeftArm', (.80, -.15, .55)), ('LeftForeArm', (.22, -.12, .97)), ('RightArm', (-.80, -.15, .55)), ('RightForeArm', (-.22, -.12, .97))], turn={'Spine': (-8, 0, 0), 'Head': (4, 0, 0)})

    def pose(s, n):
        s.A.put(s.p, s.k)

    def cam(s, n):
        return dict(loc=(-4.6 - .15 * snap(n / 8), -.72, 1.22), look=(-5.9, .22, 1.50), lens=36, roll=-9)


class slam(Shot):
    rate = 2
    def setup(s, A):
        s.A = A
        s.p = A.Toon('pepe', 'pepe', (PEPE_X, 0, 0), 90, face='shout')
        A.fists(s.p)
        up = [('LeftArm', (.55, -.1, .83)), ('LeftForeArm', (-.25, -.1, .96)), ('RightArm', (-.55, -.1, .83)), ('RightForeArm', (.25, -.1, .96))]
        dn = [('LeftArm', (.30, -.72, -.62)), ('LeftForeArm', (-.05, -.42, -.90)), ('RightArm', (-.30, -.72, -.62)), ('RightForeArm', (.05, -.42, -.90)),
              ('LeftUpLeg', (.55, -.75, -.36)), ('LeftLeg', (.10, .75, -.65)), ('RightUpLeg', (-.55, -.75, -.36)), ('RightLeg', (-.10, .75, -.65)),
              ('LeftFoot', (.2, -.95, -.25)), ('RightFoot', (-.2, -.95, -.25))]
        s.k0 = A.key(s.p, 'idle', 10, aims=up, turn={'Spine': (-10, 0, 0)})
        s.k1 = A.key(s.p, 'idle', 10, aims=dn, hips=(0, .05, -.20), turn={'Spine': (30, 0, 0), 'Head': (-26, 0, 0)})

    def pose(s, n):
        s.A.put(s.p, s.k0 if n < 4 else s.k1)                          # no in-between: up, then down
        s.A.place(s.p, (PEPE_X, 0, .25 if n < 4 else 0), 90)

    def cam(s, n):
        return dict(loc=mix((-3.95, -1.75, .30), (-4.1, -1.62, .33), n / s.n), look=(-5.60, 0, .58), lens=25, roll=5)


class gcu(Shot):
    lookd = dict(tint=(.80, 1.08, .86), shade={2: ('6fa58a', '3f6a62')})

    def setup(s, A):
        s.A = A
        s.g = A.Toon('giga', 'giga', (GIGA_X, 0, 0), 270, 1.15, face='serious')

    def pose(s, n):
        s.g.face('serious' if n < 10 else 'brow')
        s.A.put(s.g, s.A.key(s.g, 'idle', 30 + n, turn={'Head': (24 * snap((n - 2) / 6, 3), 0, 0)}))

    def cam(s, n):
        return dict(loc=mix((1.0, -1.3, 1.1), (1.1, -1.2, 1.05), n / s.n), look=(2.30, 0, 1.68), lens=48, roll=-7)


class erupt(Shot):
    def setup(s, A):
        s.A = A
        s.g = A.Toon('giga', 'giga', (GIGA_X, 0, 0), 270, 1.15, face='wide')
        s.p = A.Toon('pepe', 'pepe', (PEPE_X, 0, 0), 90, face='shout')
        s.kg = A.key(s.g, 'idle', 30)
        s.kp = A.key(s.p, 'idle', 10, aims=[('LeftArm', (.30, -.72, -.62)), ('RightArm', (-.30, -.72, -.62))], hips=(0, .05, -.15), turn={'Spine': (26, 0, 0), 'Head': (-20, 0, 0)})

    def pose(s, n):
        s.A.put(s.g, s.kg)
        s.A.put(s.p, s.kp)

    def cam(s, n):
        return dict(loc=(-2.4, -8.3, .9), look=(-.9, 0, 3.0), lens=19, roll=-4)


class far(Shot):
    def setup(s, A):
        pass

    def pose(s, n):
        pass

    def cam(s, n):
        u = ease(n / s.n)
        return dict(loc=mix((-105, -300, 46), (-112, -322, 58), u), look=mix((0, 0, 40), (0, 0, 62), u), lens=30)


class smoke(Shot):
    def setup(s, A):
        s.A = A
        s.g = A.Toon('giga', 'giga', (GIGA_X, 0, 0), 262, 1.15, face='smirk')
        s.m = A.Toon('moodeng', 'moodeng', (GIGA_X + .7, 2.35, 0), 236, MOO)
        s.k = A.key(s.g, 'idle', 20, aims=CROSSED)

    def pose(s, n):
        A = s.A
        s.g.face('smirk' if n < s.b(13.2) else 'brow')
        A.put(s.g, s.k)
        A.put(s.m, A.key(s.m, 'idle', n * 1.2))

    def cam(s, n):
        u = ease(n / s.n)
        return dict(loc=mix((-.9, -3.3, .72), (-.45, -2.85, .85), u), look=mix((2.35, 0, 1.22), (2.38, 0, 1.34), u), lens=35)


class shock(Shot):
    def setup(s, A):
        s.A = A
        s.p = A.Toon('pepe', 'pepe', (PEPE_X, 0, 0), 90, face='angry')

    def pose(s, n):
        s.p.face('angry' if n < 6 else 'shock')
        s.A.put(s.p, s.A.key(s.p, 'idle', 10, turn={'Head': (-5 * snap((n - 7) / 4), 6 * snap((n - 7) / 4), 0)}))

    def cam(s, n):
        return dict(loc=(-4.62 + .10 * snap((n - 7) / 5), -.62, 1.12), look=(-5.9, 0, 1.19), lens=40 + 5 * snap((n - 7) / 5), roll=0)


class end(Shot):
    HOLD = 14.45                                        # the picture freezes into a painting here

    def setup(s, A):
        s.A = A
        s.p = A.Toon('pepe', 'pepe', (PEPE_X, 0, 0), 90, face='shock')
        s.g = A.Toon('giga', 'giga', (GIGA_X, 0, 0), 262, 1.15, face='brow')
        s.m = A.Toon('moodeng', 'moodeng', (GIGA_X + .5, 2.3, 0), 262, MOO)
        come = [('RightArm', (-.35, -.85, .05)), ('RightForeArm', (.02, -.80, .58)), ('RightHand', (.05, -.60, .80))]
        come2 = [('RightArm', (-.35, -.85, .05)), ('RightForeArm', (.02, -.66, .74)), ('RightHand', (.05, .25, .95))]
        s.k0 = A.key(s.g, 'idle', 20, aims=come)
        s.k1 = A.key(s.g, 'idle', 20, aims=come2)
        s.kp = A.key(s.p, 'ready', 10)

    def pose(s, n):
        A = s.A
        n = min(n, int(s.b(s.HOLD)))
        A.put(s.g, A.blend(s.k0, s.k1, .5 - .5 * math.cos(n * math.pi / 5)))
        A.put(s.p, A.key(s.p, 'ready', 10 + n))
        A.put(s.m, A.key(s.m, 'idle', n * 1.2))

    def cam(s, n):
        u = ease(min(n, s.b(s.HOLD)) / s.b(s.HOLD))
        return dict(loc=mix((-8.35, -4.9, .95), (-8.2, -4.6, .90), u), look=(-1.7, .5, 1.75), lens=27)


def make(nm):
    return globals()[nm](nm)
