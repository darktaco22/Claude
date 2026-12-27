"""Meme Royale episode 1, the relays (act_brawl.py): one drawing a blow, each hero against a Paper Hand. Settles where the blow lands (limb or weapon against skin) into
memeroyale_ep1/reach.json, which the relays and their targets are built on. env WHO=uid (pepe: all his blows)."""
import json
import os
import sys
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'memeroyale_ep1')
sys.path.insert(0, H)
WHO = os.environ.get('WHO', 'pepe')
LIMB = dict(bonk='prop', swordcat='prop', toshi='prop', floki='prop', popcat=None, moodeng='Head', pudgy='LeftHand', thisisfine='LeftHand')
PL = dict(airDn='LeftHand', roundR='RightFoot', airUp='RightHand', hookR='RightHand', airR='RightHand', heelR='RightFoot', jabR='RightHand', kneeR='RightLeg')


def posed():
    import bpy
    import core
    import ekit as E
    import numpy as np
    import poses
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from posed import limb_mask, skin
    core.load()
    import act_b as B
    import act_brawl as R
    sc = E.A.scene((320, 320))
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'
    if WHO == 'pepe':
        spec = core.P('pepe', (0, 0, 0), 90, fist=True, face='shout')
        T = {k: (poses.key('pepe', k), v, PL[k]) for k, v in R.PEPE.items()}
    else:
        c, h1, _, v = R.REACH[WHO]
        spec = core.P(WHO, (0, 0, 0), 90, clip=c)
        T = {WHO: (dict(clip=c, ph=h1), v, LIMB.get(WHO, 'RightHand'))}
    A = {'hero': E.Rig(spec, 0), 'wojak': E.Rig(core.P('wojak', (0, 0, 0), 270, aims=B.REACH), 1)}
    for r in A.values():
        for o in r.t.meshes:
            for m in o.data.materials:
                nt = m.node_tree
                d = next((n for n in nt.nodes if n.type == 'BSDF_DIFFUSE'), None)
                for l in list(nt.links):
                    if d and l.to_node.type == 'OUTPUT_AOV' and l.to_node.aov_name == 'alb':
                        nt.links.new(l.from_socket, d.inputs['Color'])
    out, N, W = [], {}, {}
    prop = next((o for q in ('prop_blade', 'prop_bat', 'prop_head') for o in A['hero'].t.meshes if o.name.startswith(q)), None)

    def show(k):
        q, v, _ = T[k]
        E.A.put(A['hero'].t, A['hero'].spec(q))
        E.A.place(A['hero'].t, (0, 0, .6), 90)
        p = R.turn(v, 90)
        z = 1.0 if v[2] < 1.25 else v[2] - .15                 # the relays bring the middle of the body to the blow
        E.A.put(A['wojak'].t, A['wojak'].spec(dict(clip='hit', ph=4, aims=())))
        E.A.place(A['wojak'].t, tuple(np.array([p[0], p[1], .6 + v[2] - 1.0]) + N[k]['wojak']), 270)
        del z
    for k, (q, v, limb) in T.items():
        N[k] = dict(hero=[0., 0., 0.], wojak=[0., 0., 0.])
        if limb is None:
            out.append(dict(id=k, apply=lambda k=k: show(k), nudge=N[k], contact=None, fixed=True, ground=[], face=[]))
            continue
        show(k)
        bpy.context.view_layer.update()
        D, f = skin(A['wojak'].t.o)
        t = BVHTree.FromPolygons([tuple(p) for p in D], f)
        S = skin(prop)[0] if limb == 'prop' else skin(A['hero'].t.o)[0][limb_mask(A['hero'].t.o, limb)]
        y = float(S[S[:, 0] > np.quantile(S[:, 0], .8), 1].mean())
        z = float(S[S[:, 0] > np.quantile(S[:, 0], .8), 2].mean())
        c = np.array([0, y, 0])
        N[k]['wojak'][1] = float(y - R.turn(v, 90)[1])          # in line with the limb
        show(k)
        bpy.context.view_layer.update()
        D, f = skin(A['wojak'].t.o)
        t = BVHTree.FromPolygons([tuple(p) for p in D], f)
        d = [t.ray_cast(Vector(p) - Vector((3, 0, 0)), Vector((1, 0, 0)))[3] for p in S]
        d = [e for e in d if e is not None]
        if not d:
            print('MISS', k, limb, 'at height', round(z, 2))
        else:
            N[k]['wojak'][0] = -(min(d) - 3.0) - .010
        W[k] = [float(v[0]), float(v[1]), float(v[2])]
        o = R.turn(v, 90) + np.array(N[k]['wojak'])
        W[k] = [round(float(-o[1]), 3), round(float(o[0]), 3), round(float(v[2]), 3)]
        del c
        out.append(dict(id=k, apply=lambda k=k: show(k), nudge=N[k], contact=('hero', limb, 'wojak'), fixed=True, ground=[], face=[]))
    import atexit

    def save():
        p = os.path.join(H, 'reach.d')
        os.makedirs(p, exist_ok=True)
        json.dump(W, open(os.path.join(p, WHO + '.json'), 'w'))
    atexit.register(save)
    B_ = {k: (r.arm, r.t.o, r.t.root) for k, r in A.items()}
    B_['hero'] = (*B_['hero'], prop)
    return dict(bodies=B_, drawings=out)
