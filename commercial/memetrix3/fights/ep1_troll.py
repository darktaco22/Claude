"""Meme Royale episode 1: Pepe against the Troll (and Bonk's swing). Checks memeroyale_ep1's Duel shots with posed.py: every key pose, plus the
frames between keys (those are only judged: their positions come from the keys). Settled positions go to memeroyale_ep1/duel_nudges.json."""
import json
import os
import sys
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'memeroyale_ep1')
sys.path.insert(0, H)
SHOTS = os.environ.get('DUELS', 'c05,c5b,c06,c7b,c7c,c9a,cgb,cge,c15,c16').split(',')
PAIR = ('pepe', 'wojak') if SHOTS[0] in ('bfb', 'bff') else ('pepe', 'troll')


def settle(S, nm, N, R, show):
    """Feet on the floor, then every blow driven in along x until the striking limb first meets the other's skin. Poses are rigid here, so one ray cast a hit is exact."""
    import bpy
    import numpy as np
    import poses
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from posed import limb_mask, skin
    low = {}
    for w in S.SHEET:
        for k in S.SHEET[w]:
            if k[1] in poses.GROUNDED[w] and k[2][2] == 0:
                q = (w, k[1], round((k[3] if len(k) > 3 else {}).get('pitch', 0)))
                if q not in low:
                    show(S, k[0])
                    bpy.context.view_layer.update()
                    low[q] = float(skin(R[w].t.o)[0][:, 2].min()) - N[f'{nm}:{k[0]}'][w][2]
                N[f'{nm}:{k[0]}'][w][2] = -low[q]
    for h, (at, limb, de, bone, off) in sorted(S.HITS.items()):
        for w in (at, de):                                     # start well apart, on the side they were staged
            pass
        show(S, h)
        bpy.context.view_layer.update()
        ja, jd = R[at].joints(), R[de].joints()
        v = Vector(jd[bone][1 if 'Hand' in bone else 0]) + Vector(off) - Vector(ja[limb][1 if 'Hand' in limb else 0])
        xa, xd = R[at].t.root.matrix_world.translation.x, R[de].t.root.matrix_world.translation.x
        s = 1 if xd > xa else -1
        dz = v.z if getattr(S, 'AIR', False) or next(e[1] for e in S.SHEET[at] if e[0] == h) in poses.AIRBORNE else 0
        A_, _ = skin(R[at].t.o)
        D_, f = skin(R[de].t.o)
        A_ = A_ + np.array([-s * 3.0, v.y, dz])
        T = BVHTree.FromPolygons([tuple(q) for q in D_], f)
        m = limb_mask(R[at].t.o, limb)
        d = [T.ray_cast(Vector(p), Vector((s, 0, 0)))[3] for p in A_[m]]
        d = [q for q in d if q is not None]
        rest = [T.ray_cast(Vector(p), Vector((s, 0, 0)))[3] for p in A_[~m][::3]]
        rest = min([q for q in rest if q is not None] or [9])
        if not d:
            print('MISS', nm, h, limb, bone, [round(q, 2) for q in v])
            continue
        mv = min(d) - 3.0 + .012                              # how far the attacker has to go in, a touch of squash
        if rest < min(d) - .03:
            print('EARLY', nm, h, limb, 'another part arrives', round(min(d) - rest, 2), 'm before the blow')
        for n, q in N.items():
            z, k = n.split(':')
            if z == nm and h <= int(k) <= h + S.KEEP + 9 and max(j for j in S.HITS if j <= int(k)) == h:
                own = {w: next((e[1] for e in S.SHEET[w] if e[0] == int(k)), None) for w in (at, de)}
                ref = {w: next(e[1] for e in S.SHEET[w] if e[0] == h) for w in (at, de)}
                if own[at] == ref[at] and at in q:
                    q[at][0] += s * mv / 2
                    q[at][1] += v.y
                    q[at][2] += dz
                if own[de] == ref[de] and de in q:
                    q[de][0] -= s * mv / 2


def posed():
    os.environ.setdefault('ACTS', 'act_c,act_x,act_v3')
    import bpy
    import core
    import ekit as E
    import poses
    from mathutils import Vector
    A = E.A
    core.load()
    sc = A.scene((320, 320))
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'
    core._nud = N = {}
    first = core.make(SHOTS[0])
    R = {w: E.Rig(first.fighter(w, id=i + 1), i) for i, w in enumerate(PAIR)}
    for r in R.values():                                      # plain colour for the sheets
        for o in r.t.meshes:
            for m in o.data.materials:
                nt = m.node_tree
                d = next((n for n in nt.nodes if n.type == 'BSDF_DIFFUSE'), None)
                for l in list(nt.links):
                    if d and l.to_node.type == 'OUTPUT_AOV' and l.to_node.aov_name == 'alb':
                        nt.links.new(l.from_socket, d.inputs['Color'])
    out = []

    def show(S, n):
        for p in (S.fighter(w) for w in S.SHEET):
            r = R[p['uid']]
            r.p = p
            r.pose(n)

    for nm in SHOTS:
        S = core.make(nm)
        ks = sorted({k[0] for w in S.SHEET for k in S.SHEET[w]})
        for w in S.SHEET:                                     # every key owns its position
            for k in S.SHEET[w]:
                N.setdefault(f'{nm}:{k[0]}', {})[w] = [0.0, 0.0, 0.0]
        if hasattr(S, 'KEEP'):                                 # the fast fights: exact, from the skins
            settle(S, nm, N, R, show)
        else:
            for h, (at, limb, de, bone, off) in S.HITS.items():   # bring the blow to its mark
                show(S, h)
                bpy.context.view_layer.update()
                ja, jd = R[at].joints(), R[de].joints()
                v = Vector(jd[bone][1 if 'Hand' in bone else 0]) + Vector(off) - Vector(ja[limb][1 if 'Hand' in limb else 0])
                g = poses.GROUNDED[at]
                pose = next(k[1] for k in S.SHEET[at] if k[0] == h)
                for f, q in N.items():
                    s, k = f.split(':')
                    if s == nm and at in q and h <= int(k) < h + getattr(S, 'KEEP', 8) + 1 and S.HITS.get(int(k), S.HITS[h]) is S.HITS[h]:
                        q[at][0] += v.x
                        q[at][1] += v.y
                        if pose not in g and (v.z > 0 or getattr(S, 'AIR', False)):
                            q[at][2] += v.z
        for n in range(0, S.n, 2):
            key = n in ks
            at = lambda w: max((k for k in S.SHEET[w] if k[0] <= n), key=lambda k: k[0])
            pose = {w: at(w)[1] for w in S.SHEET}
            own = {w: at(w)[0] == n for w in S.SHEET}
            hit = S.HITS.get(n)
            gr = [w for w in S.SHEET if own[w] and pose[w] in poses.GROUNDED[w] and at(w)[2][2] == 0]
            nud = {w: (N[f'{nm}:{n}'][w] if own[w] else [0.0, 0.0, 0.0]) for w in S.SHEET}
            out.append(dict(id=f'{nm}:{n}', apply=(lambda S=S, n=n: show(S, n)), nudge=nud, contact=hit[:3] if hit else None, fixed=hasattr(S, 'KEEP'), ground=gr, face=[]))
        for h in S.HITS:
            if h % 2:
                at = lambda w: max((k for k in S.SHEET[w] if k[0] <= h), key=lambda k: k[0])
                out.append(dict(id=f'{nm}:{h}', apply=(lambda S=S, n=h: show(S, n)), nudge={w: N.get(f'{nm}:{h}', {}).get(w, [0.0, 0.0, 0.0]) for w in S.SHEET}, contact=S.HITS[h][:3], fixed=hasattr(S, 'KEEP'),
                                ground=[w for w in S.SHEET if at(w)[0] == h and at(w)[1] in poses.GROUNDED[w] and at(w)[2][2] == 0], face=[]))
        for k in ks:                                          # odd keys that are no hits
            if k % 2 and k not in S.HITS and k < S.n:
                at = lambda w: max((q for q in S.SHEET[w] if q[0] <= k), key=lambda q: q[0])
                own = {w: at(w)[0] == k for w in S.SHEET}
                out.append(dict(id=f'{nm}:{k}', apply=(lambda S=S, n=k: show(S, n)), nudge={w: (N[f'{nm}:{k}'][w] if own[w] else [0.0, 0.0, 0.0]) for w in S.SHEET}, contact=None,
                                ground=[w for w in S.SHEET if own[w] and at(w)[1] in poses.GROUNDED[w] and at(w)[2][2] == 0], face=[]))
    order = {s: i for i, s in enumerate(SHOTS)}
    out.sort(key=lambda d: (order[d['id'].split(':')[0]], 0 if any(d['nudge'][w] is N.get(d['id'], {}).get(w) for w in d['nudge']) else 1, int(d['id'].split(':')[1])))

    def save():
        p = os.path.join(H, 'duel_nudges.json')
        old = json.load(open(p)) if os.path.exists(p) else {}
        old = {k: q for k, q in old.items() if k.split(':')[0] not in SHOTS and k.split(':')[0] != 'c09'}
        old.update({k: {w: [round(x, 4) for x in v] for w, v in q.items()} for k, q in N.items()})
        json.dump(old, open(p, 'w'), indent=0)
    import atexit
    atexit.register(save)
    return dict(bodies={k: (r.arm, r.t.o, r.t.root) for k, r in R.items()}, drawings=out)
