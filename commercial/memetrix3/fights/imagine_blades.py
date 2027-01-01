"""env FIGHT=duel (default), one or two: Pepe against the first / the second ninja (blades.scuffle).
Into Imagine, A Hundred Blades: the samurai against Kagehira (memeroyale_comic/blades.py). Judges EVERY frame of the choreography, and the swords too: they must touch at each clash and never pass through a body before the cut."""
import os
import sys
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
sys.path[:0] = [os.path.join(C, 'memeroyale_ep1'), os.path.join(C, 'memeroyale_comic')]


def posed():
    import bpy
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from posed import depths, skin
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    import guests as Gu
    import blades as Bl
    if os.environ.get('FIGHT', 'duel') != 'duel':
        return scuffle(os.environ['FIGHT'])
    ga, gb = Gu.Guest('samurai', h=1.95, idm=5, smooth=2), Gu.Guest('kagehira', h=2.0, idm=6, smooth=2)
    ka, kb = Bl.katana('a'), Bl.katana('b')
    A, B = Bl.duel(ga, gb, ka, kb)
    J = {}
    for k, g in (('samurai', ga), ('kagehira', gb)):                 # one skin a fighter, without cords and cape-like plates: what may not pass through the other
        bpy.ops.object.select_all(action='DESELECT')
        L = [o for o in g.meshes if any(q in o.name for q in ('Body', 'Do_Upper', 'Do_Lower', 'Kabuto', 'Hakama_', 'HakamaLow', 'Kote_', 'Glove', 'Suneate', 'Tabi', 'Waraji_', 'Kimono'))]
        for o in L:
            o.select_set(True)
        bpy.context.view_layer.objects.active = L[0]
        g.meshes = [o for o in g.meshes if o not in L[1:]]
        bpy.ops.object.join()
        J[k] = L[0]
    out = []

    def steel(f):
        def go():
            r = []
            if f in Bl.CLASH or Bl.BIND[0] <= f <= Bl.BIND[1]:
                r.append(('steel apart', Bl.gap(A, B, f)[0], .012))
            for n, S, other in (('samurai', A, 'kagehira'), ('kagehira', B, 'samurai')):
                if n == 'samurai' and Bl.CUT - 4 <= f:                # the cut itself goes through him: that is the story
                    continue
                H, d = S.sword(f)
                D, fc = skin(J[other])
                t = BVHTree.FromPolygons([tuple(p) for p in D], fc)
                z = depths([H + d * (.10 + .05 * i) * Bl.K_ for i in range(18)], t)
                r.append((f'blade of {n} in the other', float(max(0, -z.min())), .03))
                r.append((f'tip of {n} under the ground', max(0, -(H + d * .95 * Bl.K_).z), .25 if n == 'kagehira' and f > Bl.LAND - 2 else .02))
            return r
        return go

    def show(f):
        A.show(f), B.show(f)
    for f in range(0, Bl.N + 1):
        g = ['samurai'] + (['kagehira'] if not (63 <= f <= 75 or 52 <= f <= 57) else [])      # he leaps; before it he runs backwards, both feet off the ground between steps
        out.append(dict(id=f'f{f}', apply=(lambda f=f: show(f)), nudge={k: [0., 0., 0.] for k in J}, contact=None, fixed=True, ground=g if f % 2 == 0 and f > 12 else [], face=['samurai', 'kagehira'] if f < 64 else [], extra=steel(f)))
    return dict(bodies={'samurai': (ga.arm, J['samurai'], ga.root), 'kagehira': (gb.arm, J['kagehira'], gb.root)}, drawings=out)


def scuffle(which):
    import bpy
    import blades as Bl
    import ekit as E
    import guests as Gu
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from posed import depths, limb_mask, skin

    class P_:
        def __init__(s):
            s.t = E.Toon('pepe', (0, 0, 0), 180, 1, face='grit', idm=1)
    P = P_()
    g = [Gu.Guest('v_spearman', h=1.9, idm=5 + i, smooth=2) for i in (0, 1)]
    k = [Bl.katana('a'), Bl.katana('b')]
    W = Bl.scuffle(P, *g, None, *k)
    i = 0 if which == 'one' else 1
    S, O = W[0], W[1 + i]
    F = range(0, Bl.BONK + 4) if i == 0 else range(30, Bl.WHACK + 5)
    hit = Bl.BONK if i == 0 else Bl.WHACK

    def extra(f):
        def go():
            r = []
            H, d = S.sword(f)
            D, fc = skin(g[i].meshes[0])
            z = depths([H + d * (.05 + .05 * n) for n in range(14)], BVHTree.FromPolygons([tuple(p) for p in D], fc)) - .05      # the baton is 5 cm thick
            if f == hit:
                r += [('baton does not touch him', float(max(0, z.min())), .015), ('baton too deep in him', float(max(0, -z.min())), .10)]
            elif abs(f - hit) > 1:
                r.append(('baton in him', float(max(0, -z.min())), .05))
            if i == 0 and f == Bl.BLOCK:
                (p, a), (q, b) = S.sword(f), O.sword(f)
                m = min(((p + a * (.05 + .01 * x)) - (q + b * (.06 + .02 * y))).length for x in range(70) for y in range(45))
                r.append(('steel apart', max(0, m - .05), .02))
            H, d = O.sword(f)
            if f < hit:
                for o in (P.t.o,):
                    D, fc = skin(o)
                    z = depths([H + d * (.10 + .05 * n) * Bl.K_ for n in range(18)], BVHTree.FromPolygons([tuple(p) for p in D], fc))
                    r.append(('sword through Pepe', float(max(0, -z.min())), .02))
            if f % 2 == 0 and f >= 12 and not (Bl.JUMP[0] - 1 <= f <= Bl.JUMP[1] + 1 or 20 < f < 31):
                Z = skin(P.t.o)[0]
                r += [(f'{k_} off the ground', abs(float(Z[FT[k_]][:, 2].min())), .03) for k_ in FT]
            return r
        return go
    FT = {k_: limb_mask(P.t.o, k_) for k_ in ('LeftFoot', 'RightFoot')}

    def show(f):
        S.show(f), O.show(f)
    out = []
    for f in F:
        up = Bl.JUMP[0] - 1 <= f <= Bl.JUMP[1] + 1 or 20 < f < 31
        n = [] if f % 2 or f < 12 else (['ninja'] if (i == 0 and f < Bl.BONK) or (i == 1 and 44 < f < Bl.WHACK) else [])            # Pepe by his feet, below: the hem of his robe may lie on the ground
        out.append(dict(id=f'f{f}', apply=(lambda f=f: show(f)), nudge=dict(pepe=[0., 0., 0.], ninja=[0., 0., 0.]), contact=None, fixed=True, ground=n, face=[], extra=extra(f)))
    return dict(bodies=dict(pepe=(P.t.arm, P.t.o, P.t.root), ninja=(g[i].arm, g[i].meshes[0], g[i].root)), drawings=out)
