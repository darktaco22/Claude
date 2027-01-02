"""The sword duel of A Hundred Blades: the old samurai against Kagehira, captain of the hundred. One choreography, used by the film (games8.py) and by the review (../memetrix3/fights/imagine_blades.py).
Every stroke is told by the sword: where the hand is and where the blade points, seen from the fighter; at a clash both blades are laid through the same point, so steel meets steel.

Own space of a fighter: x to his left, y behind him, z up."""
import bpy
import math
import os
from mathutils import Matrix, Vector
import guests as Gu
import motion as Mo

N = 106
K_ = .92                                                             # size of the katana: blade from the guard (.05) to the tip (.95)
ST = {                                                               # hand, blade
    'guard': ((-.10, -.44, 1.08), (.02, -.78, .62)),
    'high': ((-.16, -.16, 1.74), (.05, .55, .83)),
    'down': ((-.06, -.52, 1.10), (.05, -.97, -.22)),
    'right': ((-.44, -.14, 1.36), (-.22, .30, .93)),
    'left': ((.16, -.30, 1.36), (.52, .28, .80)),
    'lowL': ((.20, -.42, .92), (.62, -.60, -.50)),
    'lowR': ((-.46, -.24, .92), (-.55, .10, -.83)),
    'flatL': ((.18, -.40, 1.22), (.93, -.30, .10)),
    'block': ((-.14, -.46, 1.18), (.35, -.45, .82)),
    'earth': ((-.04, -.56, .78), (.04, -.86, -.50)),
    'flatR': ((-.44, -.26, .98), (-.93, -.36, .06)),
    'trail': ((-.40, -.12, .96), (-.72, .69, .06)),
    'over': ((-.05, -.46, 1.62), (.0, -1.0, .02)),
    'overR': ((-.44, -.20, 1.58), (-.90, -.40, .12)),
    'overL': ((.20, -.34, 1.56), (.90, -.40, .02)),
    'win': ((-.50, -.06, 1.60), (-.30, -.10, .95)),                  # up and out to his own side: never across the face
    'press': ((-.06, -.40, 1.26), (.10, -.52, .85)),
}
SW = {'A': [(-20, 'right'), (0, 'right'), (6, 'high'), (11, 'down', 1), (14, 'down'), (18, 'left'), (22, 'block', 1), (24, 'block'), (28, 'lowL', 1), (30, 'lowL'), (34, 'right'), (37, 'press', 1), (50, 'press', 1), (53, 'down'),
            (59, 'guard'), (66, 'guard'), (70, 'left'), (73, 'left'), (77, 'flatR'), (80, 'trail'), (84, 'trail'), (92, 'flatR'), (97, 'lowR'), (106, 'lowR')],
      'B': [(-20, 'high'), (5, 'high'), (11, 'down', 1), (14, 'press'), (18, 'right'), (22, 'down', 1), (24, 'lowL'), (28, 'block', 1), (30, 'block'), (33, 'high'), (37, 'press', 1), (50, 'press', 1), (54, 'lowR'),
            (60, 'right'), (65, 'high'), (71, 'high'), (74, 'earth'), (78, 'earth'), (106, 'earth')]}
#       frame: (along, towards the lens, height) of the point where the steel meets, measured from the middle between them
CL = {11: (0, .02, 1.56), 22: (.02, -.10, 1.22), 28: (0, .12, 1.05), 37: (0, 0, 1.52)}
BIND = (37, 50)
CLASH = (11, 22, 28, 37)
LAND, CUT, GONE = 74, 78, 91
# the line they fight on is x; he stands at +x and looks at -x
AX = Mo.keys((-20, 7.6), (-8, 5.0), (0, 3.3), (8, 1.15), (11, .84), (16, .96), (22, .84), (25, .92), (28, .84), (33, .92), (38, .62), (44, .78), (50, .50), (54, .42), (62, .55), (68, .62), (73, .42), (76, -.10), (80, -1.45), (85, -2.05), (106, -2.12))
AY = Mo.keys((-20, 0), (64, 0), (69, -.50), (73, -.84), (80, -.80), (86, -.70), (106, -.70))
BX = Mo.keys((-20, -7.6), (-8, -5.0), (0, -3.3), (8, -1.15), (11, -.84), (16, -1.00), (22, -.86), (25, -.96), (28, -.84), (33, -.96), (38, -.62), (44, -.46), (50, -.76), (54, -1.45), (60, -2.25), (64, -2.25), (74, -.40), (106, -.40))
BZ = lambda f: Mo.arc(63, 74, 1.25)(f)
HA = Mo.keys((-20, 270), (50, 270), (64, 270), (69, 252), (73, 262), (80, 274), (84, 276), (106, 276))     # he turns out of the line and comes past
HB = Mo.keys((-20, 90), (76, 90), (106, 90))
MID = lambda f: (AX(f) + BX(f)) / 2


def katana(name, idm=27):
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{Gu.CAST}/katana.glb')
    new = [o for o in bpy.data.objects if o not in old]
    o = next(q for q in new if q.type == 'MESH')
    M = o.matrix_world.copy()
    o.parent = None
    o.data.transform(M)
    o.matrix_world = Matrix.Identity(4)
    o.name = 'katana_' + name
    for q in new:
        if q is not o:
            bpy.data.objects.remove(q)
    return o


def curve(K, i):
    """One stroke after the other; the wind-up eases, the cut itself speeds up into the blow."""
    H = [Mo.keys(*[(k[0], ST[k[1]][0][a]) for k in K]) for a in range(3)]
    D = [Mo.keys(*[(k[0], ST[k[1]][1][a]) for k in K]) for a in range(3)]
    g = H if i == 0 else D
    return lambda f: Vector([c(f) for c in g])


class Sword:
    """One fighter. D: path, to (functions of f), strokes [(frame, pose)], meet {frame: (point(f), last frame it holds)}, and optional air, dip, spine, plays, look, tilt, feet, k (weapon's size), reach (arm's length against the samurai's), two (both hands)."""

    def __init__(s, guest, kat, D, n=N, seed=0):
        s.g, s.k, s.D, s.n = guest, kat, D, n
        z = D.get('floor', 0.0)                                      # where the soles of this model really are
        a = s.a = Mo.Act(Mo.Rig(guest), n, ground=lambda x, y: z, seed=seed)
        s.q = D.get('reach', 1.0)
        s.h, s.d = curve(D['strokes'], 0), curve(D['strokes'], 1)
        a.path, a.to, a.drag, a.curl = D['path'], D['to'], .25, dict(Right=62, Left=62)
        for k in ('air', 'dip', 'tilt', 'feet', 'sq', 'solid', 'lock'):
            if k in D:
                setattr(a, k, D[k])
        for t, c, bl in D['plays'](a):
            a.play(t, c, bl)
        if 'spine' in D:
            a.mods.append(('Spine', Mo3(*D['spine'])))
        a.mods += D.get('mods', [])
        a.reach.append(dict(side='Right', at=s.hilt, w=D.get('w', lambda f: 1.0)))
        if D.get('two', True):
            a.reach.append(dict(side='Left', at=lambda f: s.hilt(f) - s.want(f) * .20, w=D.get('w', lambda f: 1.0)))
        a.reach += D.get('more', [])
        if 'look' in D:
            a.look = D['look']

    def touch(s, f):
        """(point, how much) the steel meets at this frame."""
        best = (None, 0.0)
        for c, (pt, end) in s.D['meet'].items():
            w = 1.0 if c <= f <= end else Mo.ease(1 - (c - f) / 4) if c - 4 < f < c else Mo.ease(1 - (f - end - 1) / 4) if end < f < end + 5 else 0.0
            if w > best[1]:
                best = (Vector(pt(f)), w)
        return best

    def hilt(s, f):
        h = s.h(f) * 1.0
        h.z *= s.D.get('tall', s.q if s.q > .97 else .5 + .5 * s.q)
        h.x, h.y = h.x * s.q, h.y * s.q
        W = s.a.world(f)
        if any(s.a.tilt(f)):                                         # head over heels: the hands go with the body, about the hips
            p, r, y = s.a.tilt(f)
            c = Vector((0, 0, s.a.R.hipz))
            h = c + Mo.euler(p, r, y) @ (h - c)
        return W @ h

    def want(s, f, H=None):
        d = s.a.world(f).to_3x3() @ (Mo.euler(*s.a.tilt(f)) @ s.d(f))
        X, w = s.touch(f)
        d.normalize()
        if w > 0:
            d = d.slerp((X - (H or s.hilt(f))).normalized(), w)
        return d.normalized()

    def bake(s):
        s.a.bake()
        return s

    def sword(s, f):
        """Hand and blade direction as they really are at frame f."""
        H = s.a.hand('Right', f)
        return H, s.want(f, H)

    def frame(s, f):
        H, d = s.sword(f)
        u = Vector((0, 0, 1)) if abs(d.z) < .95 else Vector((1, 0, 0))
        e = s.sword(f + 1)[1] - s.sword(f - 1)[1]                    # the edge leads
        u = -e.normalized() if e.length > .05 else u
        x = d.cross(u).normalized() if d.cross(u).length > 1e-3 else Vector((1, 0, 0))
        return H, d, Matrix.Translation(H) @ Matrix((x, d, x.cross(d))).transposed().to_4x4()

    def lay(s, f):
        H, d, M = s.frame(f)
        if callable(s.k):
            s.k(H, d)
        elif s.k:
            s.k.matrix_world = M @ Matrix.Scale(K_, 4) @ Matrix.Translation((0, .12, 0))      # his right hand close under the guard
        return H, d

    def show(s, f, face=None):
        s.a.show(f, face)
        return s.lay(f)


def Mo3(*K):
    c = [Mo.keys(*[(k[0], k[i]) for k in K]) for i in (1, 2, 3)]
    return lambda f: (c[0](f), c[1](f), c[2](f))


def gap(A, B, f):
    """How far apart the two blades are (metres), and where they are nearest."""
    (p, d), (q, e) = A.sword(f), B.sword(f)
    best = (9, None)
    for i in range(60):
        a = p + d * (.06 + .0155 * i) * K_
        t = min(.98 * K_, max(.06, (a - q).dot(e)))
        b = q + e * t
        if (a - b).length < best[0]:
            best = ((a - b).length, (a + b) / 2)
    return best


def duel(ga, gb, ka, kb):
    pt = lambda c: (lambda f: (MID(f) + CL[c][0], CL[c][1], CL[c][2] + (.03 * math.sin(f * 1.7) if c == 37 else 0)))
    meet = {c: (pt(c), BIND[1] if c == 37 else c) for c in CLASH}
    idle = lambda t: Mo.clip('Sword_Idle', 1.0, t0=t, loop=True)
    a = dict(path=lambda f: (AX(f), AY(f)), to=HA, strokes=SW['A'], meet=meet,
             dip=Mo.keys((-20, .10), (6, .06), (11, .30), (16, .16), (22, .26), (28, .34), (33, .16), (38, .26), (50, .34), (58, .22), (66, .24), (74, .46), (80, .46), (88, .40), (106, .34)),
             spine=[(-20, 16, 0, 0), (4, -6, 0, 0), (11, 24, 0, 8), (17, 8, 0, -12), (22, 12, 0, 8), (28, 18, 0, 20), (33, 6, 0, -14), (38, 20, 0, 0), (50, 26, 0, 0), (58, 8, 0, 0), (71, 18, 0, 34), (74, 20, 0, 26), (78, 20, 0, -28), (84, 20, 0, -34), (94, 12, 0, -14), (106, 8, 0, -8)],
             plays=lambda q: [(-14, q.gait('Sprint_Loop'), 6), (8, idle(0), 4)],
             look=dict(at=lambda f: Vector((BX(f), 0, 1.45 + BZ(f))), w=lambda f: .8 if f < 78 else .8 * (1 - Mo.ease((f - 78) / 6))))
    b = dict(path=lambda f: (BX(f), 0), to=HB, strokes=SW['B'], meet=meet, air=BZ, feet=lambda f: 0.0 if 64 < f < 74 else 1.0, reach=.902,
             dip=Mo.keys((-20, .10), (6, .06), (11, .30), (16, .14), (22, .32), (28, .22), (33, .10), (38, .30), (44, .24), (50, .20), (55, .10), (61, .44), (64, .10), (70, 0), (74, .34), (77, .56), (84, .52), (106, .52)),
             spine=[(-20, 16, 0, 0), (4, -8, 0, 0), (11, 24, 0, -4), (17, 6, 0, -14), (22, 20, 0, 12), (28, 8, 0, 4), (33, -4, 0, 0), (38, 22, 0, 0), (50, 10, 0, 0), (54, -14, 0, -8), (61, 24, 0, -10), (67, -16, 0, 0), (74, 30, 0, 0), (106, 26, 0, 0)],
             plays=lambda q: [(-14, q.gait('Sprint_Loop', .3), 6), (8, idle(.4), 4), (52, q.gait('Jog_Fwd_Loop', 0, -1), 3), (57, idle(.4), 3), (64, Mo.clip('NinjaJump_Idle_Loop', 1, loop=True), 3), (74, idle(.4), 1)],
             look=dict(at=lambda f: Vector((AX(f), AY(f), 1.45)), w=lambda f: .8))
    A, B = Sword(ga, ka, a).bake(), Sword(gb, kb, b, seed=1).bake()
    print(A.a.report('samurai')), print(B.a.report('kagehira'), flush=True)
    return A, B


# ------------------------------------------------------------------------------------------------ Pepe and two of the hooded ones
N2 = 106
BLOCK, UNDER, BONK, SLASH, WHACK = 10, 17, 27, 41, 56                # he blocks, ducks, hits; a second one comes from behind: over him, and hits again
JUMP = (37, 50)
PX = Mo.keys((-20, .1), (8, .05), (11, -.12), (20, -.10), (24, .05), (27, .22), (33, .15), (36, .15), (50, -1.95), (53, -1.90), (56, -1.55), (62, -1.45), (97, -1.45), (106, -1.05))
PZ = lambda f: Mo.arc(21, 29, .30)(f) + Mo.arc(*JUMP, 2.35)(f)
OX = Mo.keys((-20, 7.0), (-8, 4.5), (0, 2.5), (7, 1.35), (10, 1.10), (14, 1.16), (18, 1.06), (27, 1.10), (33, 1.9), (40, 2.4), (84, 2.4))
TX = Mo.keys((-20, -11.5), (10, -8.0), (30, -3.4), (37, -1.75), (41, -1.02), (46, -.55), (56, -.42), (61, .9), (68, 2.2), (84, 2.4))
PP = [(-20, 'guard'), (4, 'guard'), (8, 'pblock'), (10, 'pblock'), (13, 'pblock'), (16, 'pduck'), (19, 'pduck'), (23, 'phigh'), (25, 'phigh'), (27, 'pbonk'), (30, 'pbonk'), (35, 'guard'), (40, 'pduck'), (48, 'pduck'), (52, 'phigh'), (54, 'phigh'), (56, 'pbonk'), (60, 'pbonk'), (68, 'guard'), (86, 'guard'), (95, 'phigh'), (99, 'phigh'), (104, 'pblock'), (106, 'pblock')]
ST.update(pblock=((-.10, -.50, 1.52), (.90, -.30, .30)), pduck=((-.42, -.20, .80), (-.55, -.35, .75)), phigh=((-.36, .02, 1.66), (-.10, .62, .78)), pbonk=((-.10, -.60, 1.34), (.05, -.96, .25)))
ONE = [(-20, 'high'), (6, 'high'), (10, 'down'), (12, 'down'), (15, 'overR'), (17, 'over'), (19, 'overL'), (22, 'flatL'), (26, 'left'), (30, 'high'), (84, 'high')]
TWO = [(-20, 'right'), (36, 'right'), (38, 'high'), (41, 'down'), (44, 'earth'), (52, 'lowL'), (57, 'high'), (84, 'high')]


def scuffle(P, g1, g2, bat, k1, k2, HEAD=(1.68, 1.55)):
    """P: film.Pepe (or the like); bat(hand, direction) lays the baton."""
    idle = lambda t: Mo.clip('Sword_Idle', 1.1, t0=t, loop=True)
    hit = lambda o, z: (lambda f: (o(f) - .05 * (1 if o(f) > PX(f) else -1), 0, z))
    flip = lambda f: (-360 * Mo.ease((f - JUMP[0] - 1) / (JUMP[1] - JUMP[0] - 2)) if f < JUMP[1] else 0.0, 0, 0)
    p = dict(path=lambda f: (PX(f), 0), to=lambda f: 90.0, strokes=PP, air=PZ, tilt=flip, two=False, reach=.80, tall=.86,
             feet=lambda f: 0.0 if JUMP[0] < f < JUMP[1] or 21 < f < 29 else 1.0,
             meet={BLOCK: (lambda f: ((PX(f) + OX(f)) / 2 - .05, 0, 1.52), BLOCK + 1), BONK: (hit(OX, HEAD[0]), BONK), WHACK: (hit(TX, HEAD[1]), WHACK)},
             dip=Mo.keys((-20, .10), (6, .14), (10, .34), (13, .26), (16, .95), (19, .95), (21, .55), (24, 0), (29, .30), (33, .40), (36, .70), (39, .05), (48, .05), (50, .55), (53, .25), (56, .30), (62, .16), (84, .18), (95, .30), (99, .26), (104, .12)),
             spine=[(-20, 6, 0, 0), (6, 2, 0, 0), (10, 8, 0, 0), (16, 34, 0, 0), (19, 34, 0, 0), (24, -14, 0, -12), (27, 24, 0, 10), (32, 10, 0, 0), (36, 18, 0, 0), (39, 10, 0, 0), (43, 46, 0, 0), (47, 10, 0, 0), (50, 20, 0, 0), (53, -10, 0, -16), (56, 24, 0, 14), (64, 4, 0, 0), (84, 4, 0, 0), (96, -6, 0, -14), (104, 14, 0, 8)],
             plays=lambda a: [(-14, idle(0), 6), (22, Mo.clip('NinjaJump_Idle_Loop', 1, loop=True), 3), (28, idle(0), 3), (38, Mo.clip('NinjaJump_Idle_Loop', 1, loop=True), 3), (49, idle(0), 3)],
             more=[dict(side='Left', at=lambda f: A.world(f) @ Vector((.46, -.30, .95)), w=lambda f: .7 * (1 - Mo.ease((f - 36) / 3) * (1 - Mo.ease((f - 49) / 4))))],
             look=dict(at=lambda f: Vector((OX(f) if f < 32 else TX(f), 0, 1.4)), w=lambda f: .8 * (1 - Mo.ease((f - 36) / 3) * (1 - Mo.ease((f - 49) / 4)))))
    o1 = dict(path=lambda f: (OX(f), 0), to=lambda f: 270.0, strokes=ONE, reach=.96, floor=-.036, meet={BLOCK: p['meet'][BLOCK]}, air=lambda f: Mo.arc(BONK + 1, BONK + 9, .35)(f), feet=lambda f: 0.0 if f > BONK else 1.0,
              dip=Mo.keys((-20, .1), (6, .04), (10, .28), (14, .08), (17, .06), (20, .12), (22, .18), (26, .10), (29, .1), (84, .1)), tilt=lambda f: (-38 * Mo.ease((f - BONK) / 7), 0, 0),
              spine=[(-20, 16, 0, 0), (6, -6, 0, 0), (10, 22, 0, 0), (15, 2, 0, -24), (17, 6, 0, 0), (20, 12, 0, 28), (26, 0, 0, 6), (30, -24, 0, 0), (84, -24, 0, 0)],
              plays=lambda a: [(-14, a.gait('Sprint_Loop'), 6), (7, idle(.3), 4)], look=dict(at=lambda f: Vector((PX(f), 0, 1.2)), w=lambda f: .7 if f < BONK else 0.0))
    o2 = dict(path=lambda f: (TX(f), 0), to=lambda f: 90.0, strokes=TWO, reach=.96, floor=-.036, meet={}, air=lambda f: Mo.arc(WHACK + 1, WHACK + 14, .55)(f), feet=lambda f: 0.0 if f > WHACK else 1.0,
              dip=Mo.keys((-20, .1), (36, .06), (41, .34), (46, .58), (52, .40), (55, .30), (58, .05), (84, 0)), tilt=lambda f: (62 * Mo.ease((f - WHACK) / 9), 0, 0),
              spine=[(-20, 16, 0, 0), (36, 0, 0, 0), (41, 26, 0, 0), (45, 34, 0, 0), (52, 14, 0, 0), (56, 10, 0, 0), (60, -18, 0, 0), (84, -10, 0, 0)],
              plays=lambda a: [(-14, a.gait('Sprint_Loop', .4), 6), (41, idle(.2), 4)], look=dict(at=lambda f: Vector((PX(f), 0, 1.2 + PZ(f))), w=lambda f: .7 if f < 44 else 0.0))
    S = Sword(P, bat, p, N2)
    A = S.a
    S.bake()
    U, V = Sword(g1, k1, o1, N2, 1).bake(), Sword(g2, k2, o2, N2, 2).bake()
    print(S.a.report('scuffle pepe')), print(U.a.report('ninja 1')), print(V.a.report('ninja 2'), flush=True)
    return S, U, V
