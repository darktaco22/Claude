"""Grown-ups as sets of cut-outs (same faces, same acting as puppets.py, a taller body). person(who, x, y, view, ...) ; only=... draws one loose part like puppets.puppet.
The bosses are paper caricatures: glasses, hair, clothes; no photograph is used."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look as K
from look import B, P, dk, ell, joint, np, poly, rbox, smooth, tears, turn_
from puppets import EMO, eye, mouth, strip
V = dict(hair='short', legs='2a2d38', shoe='222026')
WHO = dict(
    NURSE=dict(skin='c68f66', col='33241f', hair='bun', top='5fae a8'.replace(' ', ''), legs='5fae a8'.replace(' ', ''), vneck=1, badge=1, shoe='f0f0ee', lid=.22),
    DAD=dict(skin='eec4a0', col='7a4e2e', hair='short', top='b04a34', legs='3f5f8a', collar='b04a34', seam=1, tache=1, k=(1.06, 1)),
    DUMMYDAD=dict(skin='eec4a0', col='7a4e2e', hair='short', top='1d1e24', legs='3f5f8a', turtle=1, tache=1, jaw=1),
    MOM=dict(skin='f0caa6', col='b8622e', hair='bob', top='dca640', legs='5c4c70', lash=1),
    GRANDMA=dict(skin='ecd2bc', col='e4e2e6', hair='curly', top='a9c8da', legs='a9c8da', glasses='8a7a9a', wrinkle=1, lid=.26),
    DOCTOR=dict(skin='94623f', col='221d1b', hair='short', top='f1f0ea', legs='4a5260', collar='9fc4de', tie='2c4f86', coat=1, steth=1),
    COOK=dict(skin='f0ccb0', col='d9d8d6', hair='neat', top='1f222c', legs='262b38', glasses='4c545e', collar='1f222c', wrinkle=1, lid=.18),
    TERNUS=dict(skin='eabf98', col='7a624e', hair='neat', top='2f6ec0', legs='2b2f3a', jaw=1),
    SUNDAR=dict(skin='b77f56', col='2a2624', hair='neat', top='2c3a5c', legs='3a3d46', glasses='23242a', beard=('6f6a68', 1.0), collar='c9d6e4'),
    TOLY=dict(skin='e6b590', col='4e3626', hair='flop', top='23212c', legs='3a4a66', beard=('5a3e2b', 1.35), hood=1, stripe=1),
    GUY=dict(skin='eec09a', col='d8a848', hair='flop', top='46505c', legs='b8a47c', vest='c9d8ea'),
    BRO=dict(skin='f0c6a2', col='9a6a34', hair='swoop', top='3d4650', legs='b8a47c', vest='bcd0ea', headset=1),
    BRO2=dict(skin='e2b088', col='3a2a20', hair='short', top='5a6470', legs='b8a47c', vest='f0e4e4', headset=1),
    BRO3=dict(skin='f2cdb0', col='c8502a', hair='flop', top='2f4a44', legs='8a8272', vest='d8e2f0', headset=1, beard=('b8482a', .8)),
    BRO4=dict(skin='a8744c', col='1f1a18', hair='short', top='474a66', legs='b8a47c', vest='e6e6ee', headset=1),
    MASSEUR=dict(skin='e8b48c', col='2c2320', hair='bun', top='e8e6de', legs='e8e6de', vneck=1),
    MAN=dict(skin='eec4a4', col='4a3426', hair='short', top='7c8c5c', legs='3a4a66', glasses='33363e'),
    WOMAN=dict(skin='c08a62', col='1f1a1c', hair='long', top='c85a78', legs='3a3f55', lash=1),
    C1=dict(skin='f0c8a8', col='c89a48', hair='bob', top='4f8fb0', legs='3a3f55', lash=1), C2=dict(skin='7a4e34', col='1c1817', hair='short', top='d8a83c', legs='3a3f55'),
    C3=dict(skin='eebf98', col='6a4a34', hair='cap', cap='3a78c8', top='8a4a8a', legs='4a5a44'), C4=dict(skin='e6b48e', col='2a221e', hair='long', top='4aa080', legs='2f3038', lash=1),
    C5=dict(skin='f2d0b6', col='b0aeb0', hair='bald', top='b8683c', legs='4a4a56', glasses='4a4a50'), C6=dict(skin='a06a44', col='241c19', hair='bun', top='e0dcd0', legs='5a4a6a', lash=1),
    C7=dict(skin='eec4a0', col='8a3a22', hair='flop', top='3f4f7a', legs='3a3a42', beard=('8a3a22', 1.0)), C8=dict(skin='f0c8a6', col='3a3a40', hair='cap', cap='c8302a', top='6f8a4a', legs='3f5f8a'))
WHO['DIANE'] = dict(skin='eec4a0', col='e8c24a', hair='long', top='c23a6a', legs='3a3f55', collar='f6f4f0', lash=1)
CROWD = ['C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8', 'MAN', 'WOMAN']


def sleeve(b, q, x, y, a, coat, skin, cuff=None, thumb=1, ln=1.02, w=.36):
    r = joint(b, (x * q, y, .002))
    turn_(r, a * q)
    if thumb:
        P(r, ell(-q * w * .42, -ln + .02, w * .15, w * .30, -q * 24), skin)
    P(r, ell(0, -ln - .06, w * .44, w * .52), skin)
    P(r, smooth((-w * .46, 0), (0, w * .4), (w * .46, 0), (w * .50, -ln), (-w * .50, -ln)), coat)
    if cuff:
        P(r, poly((-w * .51, -ln + .02), (w * .51, -ln + .02), (w * .50, -ln - .06), (-w * .50, -ln - .06)), cuff, .008)


def hair(h, S, view, face=1):
    c, s = S['col'], S['hair']
    if view == 'back':
        if s == 'bald':
            P(h, smooth((-.88, -.30), (-.90, .10), (-.62, .20), (0, .12), (.62, .20), (.90, .10), (.88, -.30), (0, -.52)), c)
            return
        low = dict(long=-1.0, bob=-.78, curly=-.62, bun=-.50).get(s, -.42)
        P(h, smooth((-.90, low * .7), (-.95, .40), (-.60, .92), (0, 1.06), (.60, .92), (.95, .40), (.90, low * .7), (.45, low), (-.45, low)), S.get('cap', c) if s == 'cap' else c)
        if s == 'bun':
            P(h, ell(0, .98, .36, .30), c)
        for a in (-.5, -.2, .15, .45):
            B(h, a, -.2, a + .02, .5, dk(c, .72), 0)
        return
    if s == 'bald':
        for q in (-1, 1):
            P(h, smooth((q * .72, -.10), (q * .96, .02), (q * .94, .38), (q * .78, .34)), c)
        return
    if s == 'cap':
        P(h, smooth((-.86, .34), (-.78, .84), (0, 1.10), (.78, .84), (.86, .34), (0, .46)), S['cap'])
        P(h, ell(0, .42, .78, .14), dk(S['cap'], .8))
        return
    if s == 'curly':
        for a in range(20, 175, 19):
            P(h, ell(np.cos(np.radians(a)) * .82, .22 + np.sin(np.radians(a)) * .72, .27, .25), c, .012)
        for q in (-1, 1):
            P(h, ell(q * .90, .08, .22, .24), c, .012)
        return
    t = dict(flop=.16, swoop=.20).get(s, 0)
    if s in ('bob', 'long'):
        P(h, smooth((-.96, -.10), (-1.0, .46), (-.62, .96), (0, 1.12), (.62, .96), (1.0, .46), (.96, -.10), (.80, .22), (.40, .62), (-.10, .50), (-.62, .40), (-.82, .16)), c)
    elif s == 'bun':
        P(h, ell(0, 1.10, .34, .28), c)
        P(h, smooth((-.90, .0), (-.92, .50), (-.58, .92), (0, 1.02), (.58, .92), (.92, .50), (.90, .0), (.74, .42), (.36, .62), (-.36, .62), (-.74, .42)), c)
    elif s == 'neat':
        P(h, smooth((-.88, -.02), (-.92, .44), (-.66, .86), (-.10, 1.02), (.50, .94), (.90, .52), (.88, -.02), (.78, .36), (.56, .60), (-.10, .66), (-.58, .54), (-.76, .34)), c)
    elif s == 'swoop':
        P(h, smooth((-.88, -.05), (-.98, .5), (-.70, 1.02), (.0, 1.28), (.72, 1.12), (1.02, .60), (.88, -.02), (.76, .40), (.30, .56), (-.36, .74), (-.70, .40)), c)
    else:
        P(h, smooth((-.90, -.02), (-.93, .46), (-.62, .88 + t), (-.05, 1.05 + t), (.55, .94 + t), (.92, .50), (.90, -.02), (.76, .34), (.46, .56), (-.30, .60), (-.70, .40)), c)
    for a in (-.45, -.15, .18, .5):
        q = [(a + .30 * u, .70 + (.22 + t) * np.sin(u * 2.6) - abs(a) * .14) for u in np.linspace(0, 1, 8)]
        P(h, np.array(q + [(x, y - .022) for x, y in q[::-1]]), dk(c, .74), 0)


EGG = np.array([(x * (.86 + .05 * y), y * .88) for x, y in ell(0, 0, 1, 1)])


def person(who, x, y, view='front', face=1, k=1.0, z=2, m='shut', emo='calm', look=(0, 0), blink=0, arms=(8, 8), tilt=0, hx=0, nod=0, lean=0, rot=0, lift=0, step=0, cry=None, turn=0, seed=0, sit=0, only=None):
    if only:
        x = y = lift = rot = lean = hx = nod = tilt = 0
        k = 1
    has = lambda p: only in (None, p)
    W, E = {**V, **WHO[who]}, EMO[emo]
    skin, top, legs = W['skin'], W['top'], W['legs']
    m = E['shut'] if m == 'shut' else m
    r = joint(None, (x, y + lift, z))
    K.FLIP = face if view == 'side' else 1
    r.scale = (k, k, 1)
    turn_(r, rot)
    S = view == 'side'
    if has('legs'):
        if sit:                                                  # on a stool, thighs towards us (Cook)
            for a, b in ((-.42, -.72), (.42, .66)):
                P(r, poly((a, .95), (a + .09, .95), (b + .09, -.02), (b, -.02)), '9aa4ae')
            P(r, ell(0, .98, .78, .13), '5a6470')
            for q in (.42, -.50):
                P(r, ell(q - .50, .05, .34, .10), W['shoe'], 0)
                P(r, smooth((q + .26, 1.42), (q - .48, 1.38), (q - .70, 1.06), (q - .72, .06), (q - .32, .06), (q - .30, .90), (q + .24, .96)), legs)
        elif S:
            for q, d in ((-1, step), (1, -step)):
                P(r, ell(.10 + d * .24, .06 + (.07 if d * q < 0 else 0) * abs(step), .42, .11), W['shoe'], 0)
            for d in ((step, -step) if step else (0,)):
                P(r, smooth((-.30, 1.50), (.30, 1.50), (.28 + d * .24, .06), (-.24 + d * .24, .06)), legs)
        else:
            for q in (-1, 1):
                P(r, ell(q * .34, .05 + (.09 if q == step else 0), .38, .11), W['shoe'], 0)
            P(r, smooth((-.46, .04), (-.55, .30), (-.56, 1.50), (.56, 1.50), (.55, .30), (.46, .04), (0, .02)), legs)
            B(r, -.008, .04, .008, 1.3, dk(legs, .35), 0)
    b = joint(r, (0, 1.30, .1))
    turn_(b, lean)
    j = joint(b, (0, -1.30, 0))
    if has('body'):
        if S:
            P(j, smooth((-.42, 1.28), (-.46, 2.0), (-.34, 2.52), (-.16, 2.68), (.20, 2.68), (.36, 2.44), (.44, 1.9), (.40, 1.28), (0, 1.26)), top)
        else:
            P(j, smooth((-.58, 1.28), (-.62, 2.0), (-.56, 2.50), (-.34, 2.68), (.34, 2.68), (.56, 2.50), (.62, 2.0), (.58, 1.28), (0, 1.25)), top)
        if W.get('hood'):
            P(j, smooth((-.46, 2.60), (0, 2.82), (.46, 2.60), (.40, 2.40), (0, 2.46), (-.40, 2.40)), dk(top, 1.0) if view == 'back' else '2f2c3a')
        if W.get('stripe') and view == 'front':
            for i, c in enumerate(('8a4ae0', '4a8ae0', '35d0a0')):
                P(j, poly((-.26, 1.98 - i * .13), (.20, 1.98 - i * .13), (.26, 2.06 - i * .13), (-.20, 2.06 - i * .13)), c, .006)
        if W.get('turtle'):
            P(j, smooth((-.32, 2.56), (-.30, 2.80), (.30, 2.80), (.32, 2.56), (0, 2.50)), dk(top, 1.0) if 0 else '2a2c34')
        if view == 'front':
            if W.get('vest'):
                P(j, poly((-.22, 2.70), (.22, 2.70), (.12, 1.30), (-.12, 1.30)), W['vest'], .010)
                B(j, -.007, 1.3, .007, 2.6, dk(W['vest'], .7), 0)
                B(j, .24, 2.12, .44, 2.20, 'f4f4f4', .004)
            if W.get('collar'):
                P(j, poly((-.24, 2.70), (.24, 2.70), (0, 1.86)), W['collar'], .010)
                for s in (-1, 1):
                    P(j, poly((s * .24, 2.70), (s * .40, 2.38), (s * .24, 2.20), (0, 1.80)), top, .010)
            if W.get('vneck'):
                P(j, poly((-.22, 2.70), (.22, 2.70), (0, 2.34)), skin, .010)
            if W.get('tie'):
                P(j, poly((-.07, 2.6), (.07, 2.6), (.09, 2.02), (0, 1.84), (-.09, 2.02)), W['tie'], .01)
            if W.get('coat') or W.get('seam'):
                B(j, -.008, 1.28, .008, 1.85, dk(top, .5), 0)
            if W.get('steth'):
                q = [(-.24 + u * .48, 2.62 - .62 * np.sin(u * 3.1416)) for u in np.linspace(0, 1, 13)]
                P(j, np.array(q + [(a, c - .05) for a, c in q[::-1]]), '33363e', .006)
                P(j, ell(.10, 1.98, .08, .08), 'b8bec6', .008)
            if W.get('badge'):
                B(j, .16, 1.86, .42, 2.14, 'f4f2ea', .008)
                B(j, .20, 2.0, .30, 2.10, 'c68f66', 0)
        if view == 'back' and not W.get('hood'):
            B(j, -.006, 1.28, .006, 1.7, dk(top, .7), 0)
    sl = W['vest'] if W.get('vest') else top
    for q in ((1,) if S else (-1, 1)):
        if has('arm' + '-+'[q > 0]):
            a = arms if isinstance(arms, (int, float)) else arms[0 if S else q > 0]
            if S:
                sleeve(j if not only else r, 1, 0 if only else .10, 0 if only else 2.36, a, dk(sl, .88), skin, thumb=0)
            else:
                sleeve(j if not only else r, q, 0 if only else .60, 0 if only else 2.40, a, sl, skin, thumb=view == 'front')
    if not has('head'):
        K.FLIP = 1
        return r
    h = joint(j, (hx, 3.26 + nod, .4)) if not only else joint(r, (0, 0, .4))
    turn_(h, tilt)
    lid, mad = min(.42, E['lid'] + W.get('lid', 0) * .8), E['mad']
    if view == 'back':
        for s in (-1, 1):
            P(h, ell(s * .84, -.02, .13, .20, s * -12), skin)
        P(h, EGG, skin)
        hair(h, W, view)
    elif S:
        if W['hair'] in ('long', 'bob'):
            P(h, smooth((-.86, -.90 if W['hair'] == 'long' else -.62), (-.98, .1), (-.60, .92), (.1, 1.06), (.30, .4), (-.20, -.74)), W['col'])
        P(h, EGG * (.96, 1), skin)
        P(h, poly((.72, -.02), (.98, -.24), (.74, -.30)), skin, .010)
        if W.get('beard'):
            P(h, smooth((-.10, -.46), (.30, -.30), (.74, -.34), (.62, -.80), (.18, -.94 * W['beard'][1] ** .3), (-.16, -.74)), W['beard'][0], .012)
        eye(h, .44, .12, .92 * E['big'], -1, (.10 + look[0], look[1]), lid, mad, skin, .055 * E['pup'], blink, rx=.25, ry=.35, tilt=6)
        P(h, strip(.44, .55 + E['brow'][1], .18, -E['brow'][0], W['col']), dk(W['col'], .8), 0)
        mouth(h, .50, -.54, m, .20, seed=seed)
        P(h, ell(-.12, -.04, .13, .20), dk(skin, .9))
        c = W.get('cap', W['col'])
        if W['hair'] != 'bald':
            P(h, smooth((-.10, .20), (-.30, -.30), (-.80, -.36), (-.96, .30), (-.66, .92), (0, 1.10), (.58, .98), (.80, .58), (.40, .60), (.06, .52)), c)
        if W['hair'] == 'bun':
            P(h, ell(-.62, .98, .30, .27), c)
        if W['hair'] == 'cap':
            P(h, ell(.86, .50, .40, .08), dk(c, .8))
        if W.get('glasses'):
            P(h, (rbox(.16, -.24, .74, .46, .10), rbox(.20, -.20, .70, .42, .08)), W['glasses'], 0)
            B(h, -.14, .14, .18, .18, W['glasses'], 0)
    else:
        t = turn * .10
        if W['hair'] in ('long', 'bob'):
            lo = -.96 if W['hair'] == 'long' else -.58
            P(h, smooth((-.84, lo), (-1.02, .0), (-.80, .86), (0, 1.12), (.80, .86), (1.02, .0), (.84, lo), (0, lo + .24)), W['col'])
        for s in (-1, 1):
            P(h, ell(s * .84, -.02, .13, .20, s * -12), skin)
        P(h, EGG, skin)
        if W.get('beard'):
            c, kk = W['beard']
            lo = np.array([p for p in EGG if p[1] < -.12])
            lo = lo[np.argsort(np.arctan2(lo[:, 1], lo[:, 0]) % (2 * np.pi))]
            lo[:, 1] = np.where(lo[:, 1] < -.5, -.5 + (lo[:, 1] + .5) * kk, lo[:, 1])
            P(h, np.r_[lo, poly((.60, -.24), (.32, -.30), (0, -.32), (-.32, -.30), (-.60, -.24))], c, .012)
        hair(h, W, view)
        K_ = .92 * E['big']
        for q in (-1, 1):
            eye(h, t + q * .315 * K_ * .97, .10, K_, q, look, lid, mad, skin, .055 * E['pup'], blink)
            if W.get('lash') and not blink:
                for a in (0, .07):
                    P(h, poly((t + q * (.60 + a * .2), .26 + a), (t + q * (.72 + a * .3), .34 + a), (t + q * (.61 + a * .2), .30 + a)), '2a2020', 0)
            P(h, strip(t + q * .31, .56 + E['brow'][1] + (E.get('one', 0) if q > 0 else 0), .18, q * E['brow'][0], W['col']), dk(W['col'], .8) if W['col'] > '3' else W['col'], 0)
        if W.get('wrinkle'):
            for q in (-1, 1):
                P(h, strip(t + q * .46, -.34, .10, -q * 28, skin, .02), dk(skin, .8), 0)
        if cry is not None:
            tears(h, t, .10, cry)
        if W.get('glasses'):
            for s in (-1, 1):
                P(h, (rbox(t + s * .31 - .32, -.26, t + s * .31 + .32, .45, .10), rbox(t + s * .31 - .28, -.22, t + s * .31 + .28, .41, .08)), W['glasses'], 0)
        P(h, poly((t, -.14), (t + .018, -.14), (t - .02, -.32), (t + .10, -.35), (t + .11, -.30), (t + .128, -.30), (t + .115, -.375), (t - .045, -.34)), dk(skin, .5), 0)
        if W.get('tache'):
            P(h, smooth((t - .30, -.48), (t - .16, -.37), (t, -.40), (t + .16, -.37), (t + .30, -.48), (t, -.46)), W['col'], .008)
        mouth(h, t * 1.2, -.58, m, .24, seed=seed)
        if W.get('jaw'):
            for q in (-1, 1):
                B(h, q * .30 - .011, -.86, q * .30 + .011, -.42, '5a3a28', 0)
        if W.get('headset'):
            q = [(np.cos(a) * .92, .10 + np.sin(a) * .98) for a in np.linspace(.15, 2.99, 20)]
            P(h, np.array(q + [(x_ * .93, .10 + (y_ - .10) * .93) for x_, y_ in q[::-1]]), '2a2c34', .008)
            for s in (-1, 1):
                P(h, ell(s * .90, .02, .15, .24), '2a2c34')
            q = [(-.90 + u * .56, -.14 - .42 * np.sin(u * 1.57)) for u in np.linspace(0, 1, 8)]
            P(h, np.array(q + [(x_, y_ - .04) for x_, y_ in q[::-1]]), '2a2c34', .004)
            P(h, ell(-.32, -.58, .08, .06), '2a2c34', .004)
    K.FLIP = 1
    return r


if __name__ == '__main__':
    from look import joint_, setup, snap
    sc, cam = setup()
    j = joint_(None, (0, 0, -6))
    B(j, -30, -30, 30, 30, '7f9fa2', 0)
    for i, w in enumerate(WHO):
        a, b = i % 14, i // 14
        person(w, -14.3 + a * 2.2, 4.3 - b * 5.2, k=.95, emo=('calm', 'mad', 'happy', 'worried', 'calm', 'smug')[i % 6], m=('shut', 'talk')[i % 2], sit=w == 'COOK', arms=(8, 8) if i % 3 else (60, 8))
    for i, w in enumerate(('SUNDAR', 'DOCTOR', 'MOM', 'TOLY', 'BRO', 'COOK')):
        person(w, -14.3 + i * 2.2, -6.1, k=.95, view='side', step=i % 2)
        person(w, 1.1 + i * 2.2, -6.1, k=.95, view='back')
    snap(sc, cam, sys.argv[-1] + '/people.png', 0, 1.0, 32)
