"""Pepe vs Giga Chad in the Meme Royale anime test: hand-posed drawings (memeroyale_anime/duel.py), checked by posed.py.
The settled positions are written to memeroyale_anime/duel_nudges.json, which the film render reads."""
import json
import os
import sys
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'memeroyale_anime')
sys.path.insert(0, H)


def posed():
    import akit as A
    import duel
    sc = A.scene((320, 320))
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'
    X = duel.Actors(use_nudges=False)
    for t in X.a.values():                              # plain clay view for the sheets
        m = t.o.data.materials[0]
        nt = m.node_tree
        d = next(n for n in nt.nodes if n.type == 'BSDF_DIFFUSE')
        for l in list(nt.links):
            if l.to_node.type == 'OUTPUT_AOV' and l.to_node.aov_name == 'alb':
                nt.links.new(l.from_socket, d.inputs['Color'])
    out = []
    for shot, sh in duel.SHEET.items():
        for i, (n, p, g, c) in enumerate(sh):
            if abs(p[1][0]) > 10 or (i and sh[i - 1][1:] == sh[i][1:]):
                continue
            key = f'{shot}:{n}'
            X.n[key] = dict(pepe=[0.0, 0.0, 0.0], giga=[0.0, 0.0, 0.0])
            gr = [w for w, q in (('pepe', p), ('giga', g)) if q[0] in duel.GROUNDED and (q[1][2] == 0)]
            fc = [w for w, q in (('pepe', p), ('giga', g)) if q[0] in ('fist', 'leapback', 'off', 'punchR', 'punchL', 'upR', 'gut', 'stand', 'duck')]
            out.append(dict(id=key, apply=(lambda s=shot, j=i: X.put(s, j)), nudge=X.n[key], contact=c, ground=gr, face=fc))
    return dict(bodies={k: (t.arm, t.o, t.root) for k, t in X.a.items()}, drawings=out)
