"""Into Imagine, the Moon Brawl: Pepe against the Glitch in the Troll's shape. Blows of Episode 1's duels c7c, c9a, c16 (positions as settled there). Judges EVERY frame the film shows."""
import os
import sys
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
sys.path[:0] = [os.path.join(C, 'memeroyale_ep1'), os.path.join(C, 'memeroyale_comic')]


def posed():
    os.environ.setdefault('ACTS', 'act_c,act_x,act_v3')
    import core
    import ekit as E
    import poses
    import duelmap as D
    core.load()
    sc = E.A.scene((320, 320))
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'
    Sh = {n: core.make(n) for n in (os.environ.get('DUELS') or 'c7c,c9a,c16').split(',')}
    S0 = next(iter(Sh.values()))
    R = {w: E.Rig(S0.fighter(w, id=i + 1), i) for i, w in enumerate(('pepe', 'troll'))}
    for r in R.values():                                      # plain colour for the sheets
        for o in r.t.meshes:
            for m in o.data.materials:
                nt = m.node_tree
                d = next((n for n in nt.nodes if n.type == 'BSDF_DIFFUSE'), None)
                for l in list(nt.links):
                    if d and l.to_node.type == 'OUTPUT_AOV' and l.to_node.aov_name == 'alb':
                        nt.links.new(l.from_socket, d.inputs['Color'])

    def show(S, n):
        for p in (S.fighter(w) for w in S.SHEET):
            R[p['uid']].p = p
            R[p['uid']].pose(n)
    out = []
    for nm, S in Sh.items():
        for f in range(D.FILM[nm] + 1):
            n = D.drawing(f, nm)
            at = {w: max((k for k in S.SHEET[w] if k[0] <= n), key=lambda k: k[0]) for w in S.SHEET}
            out.append(dict(id=f'{nm}:{f}={n}', apply=(lambda n=n, S=S: show(S, n)), nudge={w: [0.0, 0.0, 0.0] for w in S.SHEET}, contact=S.HITS[n][:3] if n in S.HITS else None, fixed=True,
                            ground=[w for w in S.SHEET if at[w][0] == n and at[w][1] in poses.GROUNDED[w] and at[w][2][2] == 0], face=[]))
    return dict(bodies={k: (r.arm, r.t.o, r.t.root) for k, r in R.items()}, drawings=out)
