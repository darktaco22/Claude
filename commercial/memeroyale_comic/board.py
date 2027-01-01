"""THE LIVING COMIC, proof: the spread, the panels and every drawing. Page units: 3840 x 2160 is the open double page."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../memeroyale_ep1')
from poses import L as LA, RR as RA, arm  # noqa: E402

PAGE = (3840, 2160)
PROXY = dict(whale=dict(sub=1, smooth=3))


def cut(y, off=0):                                            # the slanted gutter right of panel 1
    return 1480 - 100 * (y - 100) / 1090 + off


PANELS = dict(
    p1=[(100, 100), (cut(100), 100), (cut(1190), 1190), (100, 1190)],
    p2=[(cut(100, 40), 100), (3740, 100), (3740, 740), (cut(740, 40), 740)],
    p3=[(cut(780, 40), 780), (2590, 780), (2530, 1190), (cut(1190, 40), 1190)],
    p4=[(2630, 780), (3740, 780), (3740, 1190), (2570, 1190)],
    p5=[(100, 1230), (3740, 1230), (3740, 2060), (100, 2060)],
)


def rect(p, grow=.0, gx=None):
    q = PANELS[p]
    x0, x1 = min(a for a, _ in q), max(a for a, _ in q)
    y0, y1 = min(b for _, b in q), max(b for _, b in q)
    w, h = x1 - x0, y1 - y0
    gx = grow if gx is None else gx
    return [x0 - w * gx / 2, y0 - h * grow / 2, w * (1 + gx), h * (1 + grow)]


def lens(mm, p, gx):                                         # same view of the panel on a bigger sheet
    return mm / (1 + gx)


CAM = dict(p1=((.35, -6.9, 1.15), (.15, 0, 1.55), 44), p2=((-1.0, -9, 1.0), (1.5, 12, 2.1), 24),
           p3=((-.3, -1.75, 1.2), (-.12, 0, 1.47), 44), p4=((.5, -2.9, 1.0), (.25, 0, 1.38), 40), p5=((-70, -40, 5), (-10, 300, 62), 27))
SUN = dict(p1=(205, 24), p2=(215, 32), p3=(130, 30), p4=(215, 36), p5=(215, 30))

DRAW = {}


def add(name, p, gx=.16, k=1.25, **d):
    """A drawing that shares the camera of panel p; gx: how much bigger than the panel the sheet is; k: pixels a page unit."""
    r = rect(p, gx)
    c = d.pop('cam', CAM[p])
    DRAW[name] = dict(rect=r, res=(r[2] * k, r[3] * k), cam=(c[0], c[1], lens(c[2], p, gx)) + tuple(c[3:]), sun=SUN[p], **d)


def free(name, size=1500, k=1.0, **d):
    DRAW[name] = dict(rect=[0, 0, size, size], res=(size * k, size * k), **d)


for p, st in (('p1', ('roof', 'dawn')), ('p2', ('street', 'night')), ('p5', ('air', 'hope'))):
    add('set_' + p, p, gx=.16, set=st)

# ---- poses
IDLE = arm(LA, (.20, .05, -.98), (.10, -.25, -.95)) + arm(RA, (-.20, .05, -.98), (-.10, -.25, -.95))
KN0 = arm(LA, (.62, -.45, -.50), (.55, -.30, .78)) + arm(RA, (-.20, .05, -.98), (-.10, -.25, -.95))
KN1 = arm(LA, (.80, -.40, -.25), (.92, -.20, .30)) + arm(RA, (-.20, .05, -.98), (-.10, -.25, -.95))
HAT = arm(LA, (.66, -.30, .40), (-.45, -.30, .84)) + arm(RA, (-.66, -.30, .40), (.45, -.30, .84))
P1 = (.74, -4.35, 0)
P2 = (-1.35, -3.6, 0)


def pz(clip, f, aims=(), head=(0, 0, 0), spine=(0, 0, 0), hips=(0, 0, 0)):
    return dict(clip=(clip, f), aims=aims, turn={'Head': head, 'Spine': spine}, hips=hips)


def p1(n, face, pose, pos=P1, **k):
    add(n, 'p1', gx=.3, who='pepe', face=face, pose=pose, pos=pos, floor=True, **k)


p1('a0', 'calm', pz('idle', 10, IDLE))
p1('a1', 'blink', pz('idle', 10, IDLE, (4, 0, 0)))
p1('a2', 'calm', pz('idle', 24, IDLE, (-4, 0, -6)))
p1('b0', 'blink', pz('idle', 16, IDLE, (6, 0, 16)))
p1('b1', 'side', pz('idle', 20, IDLE, (0, 0, 34)))
p1('k0', 'side', pz('idle', 20, KN0, (0, 0, 34), (0, 0, 8)))
p1('k1', 'side', pz('idle', 20, KN1, (4, 0, 38), (0, 0, 16), (.05, 0, 0)))
p1('l0', 'blink', pz('idle', 20, KN1, (0, 0, 30), (0, 0, 10), (.10, 0, 0)), (.86, -4.35, 0), roll=6)
p1('l1', 'side', pz('idle', 20, KN1, (0, 0, 40), (0, 0, 14), (.12, 0, 0)), (1.0, -4.40, 0), roll=13)
p1('l2', 'shock', pz('idle', 20, KN1, (0, 0, 46), (0, 0, 14), (.12, 0, 0)), (1.06, -4.45, 0), roll=15)
p1('l3', 'smile', pz('idle', 24, KN1, (0, 0, 6), (0, 0, 8), (.12, 0, 0)), (1.03, -4.45, 0), roll=13)
p1('h0', 'angry', pz('idle', 10, HAT, (18, 0, 0), (6, 0, 0)))
p1('h1', 'angry', pz('idle', 10, HAT, (8, 0, 0), (2, 0, 0)))
p1('c0', 'angry', 'crouch')
for i in range(6):                                            # the run at the lens
    p1(f'r{i}', 'grit', pz('run', 1 + i * 2.8, (), (-4, 0, 0), (12, 0, 0)), (.70 - .11 * i, -4.45 - .22 * i, 0))
REACH = [arm(LA, (.25, -.93, .05), (.05, -.99, .10)) + arm(RA, (-.45, .85, .1), (-.3, .9, .3)),
         arm(LA, (.15, -.98, .12), (-.05, -.99, .12)) + arm(RA, (-.6, .75, .25), (-.5, .8, .35))]
BIG = dict(LeftHand=1.45, LeftForeArm=1.12)
AIR = dict(sun=(215, 38))
import poses as _p  # noqa: E402
LEGS = _p.POSES['pepe']['dash']['aims'][6:]


def leap(n, face, pose, loc, at, mm, h=165, big=None, **k):
    free(n, 1700, 1.0, who='pepe', face=face, pose=pose, cam=(loc, at, mm), h=h, big=big or {}, **AIR, **k)


leap('j0', 'grit', dict(clip=('run', 8), aims=REACH[0] + LEGS, turn={'Spine': (26, 0, 0), 'Head': (-26, 0, 0)}), (.25, -2.0, .55), (.05, 0, .95), 24)
leap('j1', 'shout', dict(clip=('run', 8), aims=REACH[1] + LEGS, turn={'Spine': (30, 0, 0), 'Head': (-34, 0, 0)}), (.12, -1.75, .70), (.05, 0, .95), 20, 172, BIG, pitch=18)
leap('j2', 'shout', dict(clip=('run', 7), aims=REACH[1] + LEGS, turn={'Spine': (34, 0, 6), 'Head': (-38, 0, 0)}), (.08, -1.62, .78), (.05, 0, .98), 19, 176, BIG, pitch=26)
leap('j3', 'shout', 'airF_m', (-.2, -2.1, .35), (0, 0, .95), 24)
leap('j4', 'grit', 'flung_m', (-.2, -2.3, .45), (0, 0, .95), 26, 150)
leap('j5', 'grit', 'airR_m', (-.2, -2.4, .9), (0, 0, .95), 26, 150)


def p2(n, face, pose, h=165, **k):
    add(n, 'p2', gx=.12, k=.95, who='pepe', face=face, pose=pose, pos=P2, h=h, floor=True, **k)


p2('m0', 'grit', 'land')
p2('m1', 'angry', 'crouch')
p2('m2', 'angry', 'guard')
p2('m3', 'calm', pz('idle', 10, IDLE, (0, 0, 20)))
p2('m4', 'side', pz('idle', 20, IDLE, (16, 0, 26)))
p2('m5', 'shock', pz('idle', 20, IDLE, (20, 0, 20)))
SURF = arm(LA, (.95, -.1, .15), (.9, -.2, .35)) + arm(RA, (-.95, .1, .05), (-.9, -.1, .35))
for i, (f, hd) in enumerate((('shock', 10), ('shout', -8), ('smile_o', -10), ('smile', 0))):
    free(f's{i}', 1300, 1.0, who='pepe', face=f, pose=dict(_p.POSES['pepe']['crouch'], aims=SURF + _p.POSES['pepe']['guard']['aims'][6:], turn={'Spine': (10 - 4 * i, 0, 4 * i), 'Head': (hd, 0, 0)}),
         cam=((.1, -3.0, .55), (0, 0, .85), 32), h=165 + 6 * i, sun=(215, 38))
GA = arm(LA, (.45, -.35, -.82), (-.95, -.45, .02)) + arm(RA, (-.45, -.35, -.82), (.95, -.50, .12))
for i, (f, hd) in enumerate((('serious', (0, 0, 0)), ('serious', (-2, 0, 14)), ('brow', (-10, 0, 20)), ('smirk', (-14, 0, 8)), ('smirk', (-14, 0, -8)))):
    add(f'g{i}', 'p3', gx=.16, who='giga', face=f, pose=dict(clip=('idle', 6 * i), aims=GA, turn={'Head': hd}), pos=(0, 0, 0))
for i, hd in enumerate(((0, 0, 0), (-4, 0, -14), (-14, 0, -18), (-16, 0, 4))):
    add(f'n{i}', 'p4', gx=.16, who='bonk', pose=pz('idle', 10 + 9 * i, (), hd))
for i, hd in enumerate(((16, 0, 0), (13, 0, -6), (8, 0, -14), (2, 0, -18), (-2, 0, -14), (4, 0, -8))):
    add(f'w{i}', 'p5', gx=.1, k=.8, who='whale', scale=420, pose=pz('idle', 10 + 5 * i, (), hd), pos=(0, 640, -385))
