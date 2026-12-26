"""The hand-posed fight. Every drawing is a held pose (an anime X-sheet): (frame it appears, Pepe, Giga, landed blow).
Pepe / Giga = (pose name, position, pitch, face [, heading]). No in-betweens anywhere; frames count inside the shot, 24 fps."""
import json
import os

import akit as A

L, RR = 'Left', 'Right'


def arm(side, up, fore, hand=None):
    return [(side + 'Arm', up), (side + 'ForeArm', fore), (side + 'Hand', hand or fore)]


def leg(side, up, low, foot):
    return [(side + 'UpLeg', up), (side + 'Leg', low), (side + 'Foot', foot)]


# directions are in the fighter's own space: x its left, -y ahead, z up.  big: bone scales for foreshortening
GUARD_L = arm(L, (.45, -.45, -.75), (-.15, -.75, .65))
GUARD_R = arm(RR, (-.45, -.45, -.75), (.15, -.75, .65))
STR = lambda side, k=1.35, h=1.45: {side + 'ForeArm': (1, k, 1), side + 'Hand': (h, h / k, h)}           # a punching arm drawn long, its fist drawn big
POSES = dict(
    pepe=dict(
        leapback=dict(clip=('attack2', 16), aims=arm(RR, (-.45, .75, .45), (-.35, .20, .90)) + arm(L, (.30, -.90, .10), (.05, -.98, .15)) + leg(L, (.25, -.80, -.45), (.10, .55, -.80), (.1, -.5, -.85)) + leg(RR, (-.25, .35, -.90), (-.05, .85, -.45), (-.05, .5, -.85)), turn={'Spine': (12, 0, 26), 'Head': (-28, 0, -16)}),
        fist=dict(clip=('attack2', 16), aims=arm(RR, (-.10, -.97, .12), (.10, -.99, .04)) + arm(L, (.60, .70, -.15), (.45, .60, .55)) + leg(L, (.25, -.55, -.75), (.05, .70, -.70), (.1, .2, -.95)) + leg(RR, (-.25, .70, -.65), (-.05, .92, -.30), (-.05, .8, -.6)), turn={'Spine': (10, 0, -24), 'Head': (-26, 0, 14)}, big=STR(RR, 1.3)),
        off=dict(clip=('hit', 6), aims=arm(RR, (-.80, -.40, .40), (-.55, -.70, .45)) + arm(L, (.80, -.35, .40), (.60, -.65, .45)) + leg(L, (.30, -.85, -.35), (.1, -.55, -.80), (.1, -.95, .2)) + leg(RR, (-.30, -.75, -.55), (-.1, -.45, -.88), (-.1, -.95, .2)), turn={'Spine': (-14, 0, 0)}),
        punchR=dict(clip=('attack1', 12), aims=arm(RR, (-.05, -.98, .10), (.12, -.98, .16)) + arm(L, (.62, .62, -.40), (.10, -.35, .90)), turn={'Spine': (10, 0, -30), 'Head': (-20, 0, 22)}, big=STR(RR, 1.45, 1.5)),
        punchL=dict(clip=('attack1', 12), aims=arm(L, (.05, -.98, .10), (-.12, -.98, .16)) + arm(RR, (-.62, .62, -.40), (-.10, -.35, .90)), turn={'Spine': (10, 0, 30), 'Head': (-20, 0, -22)}, big=STR(L, 1.45, 1.5)),
        upR=dict(clip=('attack1', 12), aims=arm(RR, (-.05, -.86, .45), (.10, -.80, .58)) + arm(L, (.62, .62, -.40), (.10, -.35, .90)), turn={'Spine': (2, 0, -34), 'Head': (-22, 0, 24)}, big=STR(RR, 1.5, 1.6)),
        duck=dict(clip=('attack2', 21), hips=(0, .06, -.17), aims=arm(L, (.75, -.25, -.55), (.35, -.80, -.45)) + arm(RR, (-.75, .15, -.60), (-.45, -.55, -.70)) + leg(L, (.60, -.72, -.32), (.05, .60, -.78), (.15, -.95, -.2)) + leg(RR, (-.60, -.72, -.32), (-.05, .60, -.78), (-.15, -.95, -.2)), turn={'Spine': (40, 0, 0), 'Head': (-18, 0, 0)}),
        spin=dict(clip=('die', 26), aims=arm(L, (.35, -.70, -.60), (-.30, -.55, .75)) + arm(RR, (-.35, -.70, -.60), (.30, -.55, .75)) + leg(L, (.20, -.95, .10), (.05, .50, -.85), (0, -.4, -.9)) + leg(RR, (-.20, -.95, .10), (-.05, .50, -.85), (0, -.4, -.9)), turn={'Spine': (34, 0, 0), 'Head': (16, 0, 0)}),
        kickR=dict(clip=('attack3', 14), aims=arm(L, (.70, .55, .45), (.65, .50, .55)) + arm(RR, (-.70, .55, .35), (-.65, .55, .50)) + leg(RR, (-.10, -.97, -.20), (-.02, -.98, -.16), (0, -.75, .65)) + leg(L, (.35, -.55, -.75), (.10, .80, -.60), (.1, .4, -.9)), turn={'Spine': (-16, 0, 0), 'Head': (16, 0, 0)}, big={'RightFoot': 1.35}),
        folded=dict(clip=('hit', 6), aims=arm(L, (.80, -.55, .10), (.55, -.80, .25)) + arm(RR, (-.80, -.55, .10), (-.55, -.80, .25)) + leg(L, (.25, -.93, -.25), (.08, -.90, -.42), (.1, -.9, .4)) + leg(RR, (-.25, -.93, -.25), (-.08, -.90, -.42), (-.1, -.9, .4)), turn={'Spine': (30, 0, 0), 'Head': (-34, 0, -20)}),
        flung=dict(clip=('hit', 6), aims=arm(L, (.62, -.70, .35), (.45, -.80, .40)) + arm(RR, (-.62, -.70, .35), (-.45, -.80, .40)) + leg(L, (.35, -.90, .10), (.15, -.88, -.35), (.1, -.85, .5)) + leg(RR, (-.35, -.90, -.10), (-.15, -.80, -.55), (-.1, -.85, .5)), turn={'Spine': (22, 0, 0), 'Head': (-8, 0, -20)})),
    giga=dict(
        leapback=dict(clip=('run', 8), aims=arm(RR, (-.55, .75, .30), (-.30, .10, .95)) + arm(L, (.40, -.85, .15), (.10, -.97, .15)) + leg(L, (.10, -.92, -.35), (.02, .60, -.80), (0, -.3, -.95)) + leg(RR, (-.12, .50, -.85), (-.05, .92, -.35), (0, .6, -.8)), turn={'Spine': (8, 0, 24)}),
        fist=dict(clip=('run', 8), aims=arm(RR, (.02, -.98, -.10), (.14, -.98, -.08)) + arm(L, (.65, .68, .05), (.55, .55, .60)) + leg(L, (.10, -.70, -.68), (.02, .78, -.62), (0, .1, -1)) + leg(RR, (-.12, .72, -.68), (-.05, .95, -.30), (0, .75, -.65)), turn={'Spine': (10, 0, -26), 'Head': (0, 0, 16)}, big=STR(RR, 1.2, 1.35)),
        off=dict(clip=('ready', 10), aims=GUARD_L + GUARD_R + leg(L, (.25, -.75, -.60), (.05, .30, -.95), (0, -.9, -.4)) + leg(RR, (-.25, -.10, -.98), (-.05, .55, -.83), (0, -.6, -.8)), turn={'Spine': (6, 0, 0)}),
        stand=dict(clip=('idle', 20), aims=arm(L, (.32, .02, -.95), (.18, -.18, -.97)) + arm(RR, (-.32, .02, -.95), (-.18, -.18, -.97)), turn={'Head': (-4, 0, 0)}),
        rock1=dict(clip=('idle', 20), aims=arm(L, (.34, .10, -.93), (.20, -.10, -.97)) + arm(RR, (-.34, -.05, -.94), (-.20, -.25, -.95)), turn={'Spine': (-3, 0, 5), 'Head': (14, 0, -4)}),
        rock2=dict(clip=('idle', 20), aims=arm(L, (.34, -.05, -.94), (.20, -.25, -.95)) + arm(RR, (-.34, .10, -.93), (-.20, -.10, -.97)), turn={'Spine': (-3, 0, -5), 'Head': (14, 0, 4)}),
        wind=dict(clip=('attack2', 4), aims=arm(RR, (-.75, .62, .22), (-.30, .45, .84)) + arm(L, (.45, -.80, -.20), (-.20, -.80, .55)), turn={'Spine': (6, 0, 42), 'Head': (6, 0, -34)}, big={'RightHand': 1.2}),
        swing=dict(clip=('attack2', 14), aims=arm(RR, (.38, -.92, -.10), (.80, -.60, -.05)) + arm(L, (.70, .60, -.35), (.45, .30, .80)), turn={'Spine': (12, 0, -46), 'Head': (6, 0, 34)}, big=STR(RR, 1.25, 1.4)),
        cheek=dict(clip=('idle', 20), aims=arm(L, (.32, .02, -.95), (.18, -.18, -.97)) + arm(RR, (-.32, .02, -.95), (-.18, -.18, -.97)), turn={'Head': (-2, 0, -14), 'Spine': (-4, 0, 0)}),
        gutwind=dict(clip=('attack2', 4), aims=arm(RR, (-.45, .85, -.28), (-.10, -.25, .30)) + arm(L, (.40, -.80, -.35), (-.10, -.75, .65)), turn={'Spine': (16, 0, 36), 'Head': (4, 0, -28)}, big={'RightHand': 1.25}),
        gut=dict(clip=('attack1', 18), aims=arm(RR, (.0, -.95, -.22), (.10, -.99, .06)) + arm(L, (.60, .68, -.40), (.25, .10, .96)), turn={'Spine': (4, 0, -40), 'Head': (4, 0, 34)}, big=STR(RR, 1.6, 1.5))))
GSCALE = 1.15

from xsheet import SHEET  # noqa: E402
GROUNDED = {'punchR', 'punchL', 'duck', 'stand', 'rock1', 'rock2', 'wind', 'swing', 'cheek', 'gutwind', 'gut'}
NUDGE = os.path.join(A.HERE, 'duel_nudges.json')


class Actors:
    """Both fighters with every key pose solved once."""

    def __init__(self, use_nudges=True):
        self.a = dict(pepe=A.Toon('pepe', 'pepe', (0, 0, 0), 90, face='angry'), giga=A.Toon('giga', 'giga', (0, 0, 0), 270, GSCALE, face='smirk'))
        for t in self.a.values():
            A.fists(t)
        self.k, self.snap = {}, {}
        for who, d in POSES.items():
            for nm, p in d.items():
                k = A.key(self.a[who], p['clip'][0], p['clip'][1], aims=p.get('aims', ()), hips=p.get('hips', (0, 0, 0)), turn=p.get('turn'))
                for b, s in p.get('big', {}).items():
                    l, q = k[A.PRE + b]
                    k[A.PRE + b] = (l, q, s if isinstance(s, tuple) else (s, s, s))
                self.k[(who, nm)] = k
        self.n = json.load(open(NUDGE)) if use_nudges and os.path.exists(NUDGE) else {}

    def put(self, shot, i):
        n, p, g, c = SHEET[shot][i]
        nud = self.n.get(f'{shot}:{n}') or {}
        base = {w: d[1] for w, d in (('pepe', p), ('giga', g))}
        if c:                                            # a landed blow: slide the airborne or attacking body until the limb is on its mark
            sk = (shot, n)
            if sk not in self.snap:
                self.snap[sk] = self._snap(p, g, c)
            base[self.snap[sk][0]] = self.snap[sk][1]
        for who, d in (('pepe', p), ('giga', g)):
            t = self.a[who]
            A.put(t, self.k[(who, d[0])])
            dn = nud.get(who, (0, 0, 0))
            A.place(t, tuple(a + b for a, b in zip(base[who], dn)), 90 if who == 'pepe' else 270, pitch=d[2])
            t.face(d[3])
            if d[0] == 'spin':                               # a tumble turns about the body, not the feet: its position is the hips
                import bpy
                from mathutils import Vector
                bpy.context.view_layer.update()
                v = Vector(d[1]) - A.joint(t, 'Hips')
                A.place(t, tuple(a + b for a, b in zip(d[1], v)), 90 if who == 'pepe' else 270, pitch=d[2])

    def _snap(self, p, g, c):
        import bpy
        from mathutils import Vector
        for who, d in (('pepe', p), ('giga', g)):
            A.put(self.a[who], self.k[(who, d[0])])
            A.place(self.a[who], d[1], 90 if who == 'pepe' else 270, pitch=d[2])
        bpy.context.view_layer.update()
        at, limb, de, bone, off = c
        mv = at if at == 'pepe' else de                   # Pepe is the one who gets moved, Giga stands his ground
        have, want = A.joint(self.a[at], limb), A.joint(self.a[de], bone) + Vector(off)
        v = (want - have) if mv == at else (have - want)
        d = p if mv == 'pepe' else g
        air = d[1][2] > 0
        return mv, (d[1][0] + v.x, d[1][1] + v.y, d[1][2] + (v.z if air else 0))


def index(shot, n):
    """Which drawing of the sheet is on screen at frame n."""
    return max(i for i, d in enumerate(SHEET[shot]) if d[0] <= n)
