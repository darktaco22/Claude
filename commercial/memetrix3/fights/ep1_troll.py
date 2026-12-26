"""Meme Royale episode 1: Pepe against the Troll (and Bonk's swing). Checks memeroyale_ep1's Duel shots with posed.py: every key pose, plus the
frames between keys (those are only judged: their positions come from the keys). Settled positions go to memeroyale_ep1/duel_nudges.json."""
import json
import os
import sys
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'memeroyale_ep1')
sys.path.insert(0, H)
SHOTS = os.environ.get('DUELS', 'c05,c06,c09,c15,c16').split(',')
PAIR = ('pepe', 'troll')


def posed():
    os.environ.setdefault('ACTS', 'act_c')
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
    R = {p['uid']: E.Rig(p, i) for i, p in enumerate(first.cast())}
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
        for p in S.cast():
            r = R[p['uid']]
            r.p = p
            r.pose(n)

    for nm in SHOTS:
        S = core.make(nm)
        ks = sorted({k[0] for w in S.SHEET for k in S.SHEET[w]})
        for w in S.SHEET:                                     # every key owns its position
            for k in S.SHEET[w]:
                N.setdefault(f'{nm}:{k[0]}', {})[w] = [0.0, 0.0, 0.0]
        for h, (at, limb, de, bone, off) in S.HITS.items():   # bring the blow to its mark
            show(S, h)
            bpy.context.view_layer.update()
            ja, jd = R[at].joints(), R[de].joints()
            v = Vector(jd[bone][0]) + Vector(off) - Vector(ja[limb][1 if 'Hand' in limb else 0])
            g = poses.GROUNDED[at]
            pose = next(k[1] for k in S.SHEET[at] if k[0] == h)
            for f, q in N.items():
                s, k = f.split(':')
                if s == nm and at in q and h <= int(k) < h + 9 and S.HITS.get(int(k), S.HITS[h]) is S.HITS[h]:
                    q[at][0] += v.x
                    q[at][1] += v.y
                    if pose not in g and v.z > 0:
                        q[at][2] += v.z
        for n in range(0, S.n, 2):
            key = n in ks
            at = lambda w: max((k for k in S.SHEET[w] if k[0] <= n), key=lambda k: k[0])
            pose = {w: at(w)[1] for w in S.SHEET}
            own = {w: at(w)[0] == n for w in S.SHEET}
            hit = S.HITS.get(n)
            gr = [w for w in S.SHEET if own[w] and pose[w] in poses.GROUNDED[w] and at(w)[2][2] == 0]
            nud = {w: (N[f'{nm}:{n}'][w] if own[w] else [0.0, 0.0, 0.0]) for w in S.SHEET}
            out.append(dict(id=f'{nm}:{n}', apply=(lambda S=S, n=n: show(S, n)), nudge=nud, contact=hit[:3] if hit else None, ground=gr, face=[]))
        for h in S.HITS:
            if h % 2:
                at = lambda w: max((k for k in S.SHEET[w] if k[0] <= h), key=lambda k: k[0])
                out.append(dict(id=f'{nm}:{h}', apply=(lambda S=S, n=h: show(S, n)), nudge={w: N.get(f'{nm}:{h}', {}).get(w, [0.0, 0.0, 0.0]) for w in S.SHEET}, contact=S.HITS[h][:3],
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
        json.dump({k: {w: [round(x, 4) for x in v] for w, v in q.items()} for k, q in N.items()}, open(os.path.join(H, 'duel_nudges.json'), 'w'), indent=0)
    import atexit
    atexit.register(save)
    return dict(bodies={k: (r.arm, r.t.o, r.t.root) for k, r in R.items()}, drawings=out)
