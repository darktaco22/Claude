"""Grown-ups as sets of cut-outs (same faces, same acting as puppets.py, a taller body). person(who, x, y, view, ...) ; only=... draws one loose part like puppets.puppet.
The bosses are paper caricatures: glasses, hair, clothes; no photograph is used."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look as K
from look import LIT, B, P, dk, ell, joint, np, poly, rbox, smooth, tears, turn_
from limb import limb, segment
from puppets import EMO, eye, mouth, strip, stroke
V = dict(hair='short', legs='2a2d38', shoe='222026')
WHO = dict(
    NURSE=dict(skin='c68f66', col='33241f', hair='bun', top='5fae a8'.replace(' ', ''), legs='5fae a8'.replace(' ', ''), vneck=1, badge=1, shoe='f0f0ee', lid=.22),
    DAD=dict(skin='eec4a0', col='7a4e2e', hair='short', top='b04a34', legs='3f5f8a', collar='b04a34', seam=1, tache=1, k=(1.06, 1)),
    DUMMYDAD=dict(skin='eec4a0', col='7a4e2e', hair='short', top='1d1e24', legs='3f5f8a', turtle=1, tache=1, jaw=1),
    MOM=dict(skin='f0caa6', col='b8622e', hair='bob', top='dca640', legs='5c4c70', lash=1),
    GRANDMA=dict(skin='ecd2bc', col='e4e2e6', hair='curly', top='a9c8da', legs='a9c8da', glasses='8a7a9a', wrinkle=1, lid=.26),
    DOCTOR=dict(skin='94623f', col='221d1b', hair='short', top='f1f0ea', legs='4a5260', collar='9fc4de', tie='2c4f86', coat=1, steth=1),
    COOK=dict(skin='f0ccb0', col='d9d8d6', hair='neat', top='1f222c', legs='262b38', glasses='4c545e', collar='1f222c', wrinkle=1, lid=.18),
    TERNUS=dict(skin='eabf98', col='7a624e', hair='neat', top='2f6ec0', legs='2b2f3a', polo=1),
    SUNDAR=dict(skin='b77f56', col='2a2624', hair='neat', top='2c3a5c', legs='3a3d46', glasses='23242a', beard=('6f6a68', 1.0), collar='c9d6e4'),
    TOLY=dict(skin='e6b590', col='4e3626', hair='flop', top='23212c', legs='3a4a66', beard=('5a3e2b', 1.35), hood=1, stripe=1),
    GUY=dict(skin='eec09a', col='d8a848', hair='flop', top='46505c', legs='b8a47c', vest='c9d8ea'),
    BRO=dict(skin='f0c6a2', col='ecd06a', hair='swoop', top='3d4650', legs='b8a47c', vest='bcd0ea', headset=1),
    BRO2=dict(skin='f0c09a', col='e0bc50', hair='part', top='5a6470', legs='b8a47c', vest='f0e4e4', headset=1),
    BRO3=dict(skin='f2cdb0', col='f0dc8c', hair='flop', top='2f4a44', legs='8a8272', vest='d8e2f0', headset=1, beard=('d8b85c', .8)),
    BRO4=dict(skin='eab890', col='d8ac40', hair='swoop', top='474a66', legs='b8a47c', vest='e6e6ee', headset=1),
    MASSEUR=dict(skin='e8b48c', col='2c2320', hair='bun', top='e8e6de', legs='e8e6de', vneck=1),
    MAN=dict(plaid='5c6c40', skin='eec4a4', col='4a3426', hair='short', top='7c8c5c', legs='3a4a66', glasses='33363e'),
    WOMAN=dict(skin='c08a62', col='1f1a1c', hair='long', top='c85a78', legs='3a3f55', lash=1),
    C1=dict(stripes='e8e4d8', skin='f0c8a8', col='c89a48', hair='bob', top='4f8fb0', legs='3a3f55', lash=1), C2=dict(skin='7a4e34', col='1c1817', hair='short', top='d8a83c', legs='3a3f55'),
    C3=dict(skin='eebf98', col='6a4a34', hair='cap', cap='3a78c8', top='8a4a8a', legs='4a5a44'), C4=dict(skin='e6b48e', col='2a221e', hair='long', top='4aa080', legs='2f3038', lash=1),
    C5=dict(belt=1, plaid='8a4a28', skin='f2d0b6', col='b0aeb0', hair='bald', top='b8683c', legs='4a4a56', glasses='4a4a50'), C6=dict(stripes='b84a5a', skin='a06a44', col='241c19', hair='bun', top='e0dcd0', legs='5a4a6a', lash=1),
    C7=dict(skin='eec4a0', col='8a3a22', hair='flop', top='3f4f7a', legs='3a3a42', beard=('8a3a22', 1.0)), C8=dict(belt=1, skin='f0c8a6', col='3a3a40', hair='cap', cap='c8302a', top='6f8a4a', legs='3f5f8a'))
WHO['BRAYDEN'] = dict(skin='ecc09c', col='6a4228', hair='flop', top='8fc4dc', legs='8fc4dc', vneck=1, beard=('6a4228', .95), shoe='ecc09c', lid=.10)      # 27, has a job; the hospital's shirt
WHO['BRAYHOME'] = dict(skin='ecc09c', col='6a4228', hair='flop', top='5a7a5c', legs='3a4a66', beard=('6a4228', .95), hood=1, lid=.10)                       # at home, in his own clothes
WHO['TURTLE'] = dict(skin='e6bc98', col='2c2622', hair='part', top='1d1e24', legs='3f4e68', turtle=1, glasses='c8ccd0', shoe='e8e8e6')
WHO['TURTLE2'] = dict(skin='8a5a3c', col='1c1817', hair='short', top='1d1e24', legs='3f4e68', turtle=1, shoe='e8e8e6')
WHO['BRAYWARD'] = dict(WHO['BRAYDEN'], wrap=1)                                          # wisdom teeth: a cloth round the jaw, ice on both sides
WHO['DIANE'] = dict(skin='eec4a0', col='e8c24a', hair='long', top='c23a6a', legs='3a3f55', collar='f6f4f0', lash=1)
WHO.update(                                                     # no two heads in a crowd are the same
    C9=dict(skin='e8bc96', col='e8cc5a', hair='spiky', top='6a5aa8', legs='3a3f55', stripes='8a7ac8'), C10=dict(skin='6a4430', col='1b1718', hair='afro', top='d86a3a', legs='3a4a66', lash=1),
    C11=dict(skin='f2ceb0', col='8a8c92', hair='fringe', top='8fb0d0', legs='4a4438', belt=1, tie='7a2a3a', collar='8fb0d0', tache=1), C12=dict(skin='dca878', col='20191a', hair='bowl', top='c8d0b0', legs='5a3a34', glasses='2a2c34'),
    C13=dict(skin='f0c4a2', col='c8541e', hair='pigs', top='58a888', legs='6a4a7a', lash=1), C14=dict(skin='eac0a0', col='3a3a42', hair='beanie', cap='7a3a8a', top='b84a3a', legs='46505c', plaid='7a2a24', beard=('3a3436', 1.1)),
    C15=dict(skin='8a5a3c', col='2a2020', hair='bald', top='3a3f4c', legs='2c303c', tie='c8a030', collar='f0ede2', beard=('2a2020', .7)), C16=dict(skin='f4d4bc', col='a87a4a', hair='part', top='d0a0b8', legs='4a5a6a', belt=1),
    C17=dict(skin='c89468', col='4a2c1c', hair='pony', top='4a78b0', legs='c0b090', stripes='e8e4d8', lash=1))
CROWD = ['C1', 'C9', 'C2', 'C13', 'C11', 'C3', 'C10', 'C4', 'C14', 'C5', 'C17', 'C12', 'C6', 'C15', 'C7', 'WOMAN', 'C16', 'C8', 'MAN']


def dress_person(j, r, W, view, top, legs, part):
    """Seams, pockets, belts, buttons, creases."""
    d, e, S = dk(top, .50), dk(legs, .48), view == 'side'
    if part == 'body' and not S:
        if W.get('stripes'):
            for y in np.arange(1.44, 2.5, .22):
                B(j, -.585, y, .585, y + .085, W['stripes'], .004)
        if W.get('plaid'):
            for y in np.arange(1.42, 2.6, .20):
                B(j, -.58, y, .58, y + .035, W['plaid'], 0)
            for x in np.arange(-.48, .5, .19):
                B(j, x, 1.30, x + .03, 2.60, W['plaid'], 0)
        if W.get('belt'):
            B(j, -.585, 1.26, .585, 1.39, '3a2a22', .008)
            B(j, -.09, 1.25, .09, 1.40, 'd8b850', .008), B(j, -.045, 1.285, .045, 1.365, '3a2a22', 0) if view == 'front' else None
    if part == 'legs':
        if S:
            stroke(r, (.10, 1.36), (.12, .20), .02, .016, e), stroke(r, (.24, .82), (.02, .78), .02, .016, e)
            return
        for q in (-1, 1):
            stroke(r, (q * .28, 1.10), (q * .27, .24), q * .015, .015, e), stroke(r, (q * .50, .84), (q * .32, .80), q * .02, .016, e), stroke(r, (q * .10, .74), (q * .24, .70), .01, .014, e)
            B(r, min(q * .05, q * .47), .115, max(q * .05, q * .47), .130, e, 0)
        return
    if S:
        stroke(j, (-.30, 2.10), (-.36, 1.66), -.03, .017, d), stroke(j, (.36, 1.62), (.20, 1.56), .02, .016, d)
        B(j, -.42, 1.33, .40, 1.345, d, 0)
        return
    for q in (-1, 1):
        stroke(j, (q * .44, 2.10), (q * .50, 1.74), q * .03, .018, d), stroke(j, (q * .56, 1.56), (q * .36, 1.48), q * .02, .016, d)
    if not W.get('coat'):
        B(j, -.575, 1.335, .575, 1.35, d, 0)
    if view == 'back':
        P(j, smooth((-.40, 2.62), (0, 2.52), (.40, 2.62), (.30, 2.72), (-.30, 2.72)), dk(top, .82), .008) if not W.get('hood') else None
        return
    if W.get('vest'):
        v = W['vest']
        for i in range(6):
            P(j, ell(.035, 2.36 - i * .17, .016, .016), dk(v, .6), 0)
        for q in (-1, 1):
            P(j, poly((q * .02, 2.66), (q * .22, 2.74), (q * .17, 2.50)), dk(v, 1.08) if v < 'e' else v, .008)
            stroke(j, (q * .24, 1.80), (q * .44, 1.60), 0, .020, d)
            for y in (2.34, 2.02, 1.70):
                stroke(j, (q * .16, y), (q * .54, y - .02), .02, .014, d)
    elif W.get('coat'):
        for q in (-1, 1):
            B(j, min(q * .20, q * .46), 1.62, max(q * .20, q * .46), 1.655, dk(top, .72), 0), stroke(j, (q * .20, 1.64), (q * .22, 1.40), 0, .014, d), stroke(j, (q * .46, 1.64), (q * .45, 1.40), 0, .014, d)
        for y in (1.74, 1.56, 1.38):
            P(j, ell(.05, y, .024, .024), 'c8c6bc', .004)
        B(j, -.44, 2.06, -.22, 2.08, dk(top, .72), 0), B(j, -.38, 2.05, -.35, 2.24, '2c4f86', .004), B(j, -.32, 2.05, -.29, 2.21, 'd0342c', .004)
    elif W.get('hood'):
        P(j, smooth((-.36, 1.70), (-.28, 1.86), (.28, 1.86), (.36, 1.70), (.38, 1.42), (-.38, 1.42)), dk(top, 1.0), .010), stroke(j, (-.30, 1.84), (-.37, 1.62), 0, .02, dk(top, .4)), stroke(j, (.30, 1.84), (.37, 1.62), 0, .02, dk(top, .4))
        for q in (-1, 1):
            B(j, q * .13 - .012, 2.14, q * .13 + .012, 2.46, 'e8e6de', .004)
    elif W.get('vneck'):
        for q in (-1, 1):
            stroke(j, (q * .25, 2.68), (0, 2.30), 0, .026, d)
            B(j, min(q * .18, q * .46), 1.72, max(q * .18, q * .46), 1.74, d, 0), B(j, q * .18 - .006, 1.44, q * .18 + .006, 1.73, d, 0), B(j, q * .46 - .006, 1.44, q * .46 + .006, 1.73, d, 0)
    elif W.get('collar') and W.get('seam'):
        for y in (1.72, 1.52):
            P(j, ell(.05, y, .024, .024), 'e8dcc8', .004)
        B(j, .22, 2.06, .44, 2.075, d, 0), B(j, .22, 1.86, .235, 2.07, d, 0), B(j, .425, 1.86, .44, 2.07, d, 0)
        for y in (1.42, 1.62, 1.82, 2.02, 2.22):
            for q in (-1, 1):
                B(j, min(q * .06, q * .56), y, max(q * .06, q * .56), y + .02, dk(top, .78), 0)
    elif W.get('collar'):
        for y in (1.70, 1.54, 1.40):
            P(j, ell(0, y, .022, .022), dk(top, .55) if top > '3' else '5a6078', .004)
    else:
        P(j, smooth((-.30, 2.68), (0, 2.52), (.30, 2.68), (.24, 2.74), (0, 2.60), (-.24, 2.74)), dk(top, .80), .008)
        if (W.get('jaw') or W.get('polo')) and not W.get('turtle'):
            stroke(j, (0, 2.52), (0, 2.20), 0, .02, d), P(j, ell(.03, 2.38, .018, .018), 'f0ece0', 0)
            B(j, .22, 2.06, .42, 2.075, d, 0), B(j, .22, 1.88, .235, 2.07, d, 0), B(j, .405, 1.88, .42, 2.07, d, 0)


def hair(h, S, view, face=1):
    c, s = S['col'], S['hair']
    if s == 'afro':
        P(h, smooth(*[(1.12 * np.cos(a) * (1 + .03 * (i % 2)), .42 + .86 * np.sin(a) * (1 + .03 * (i % 2))) for i, a in enumerate(np.radians(np.arange(-14, 195, 13)))], *([(-.80, .12), (-.60, .46), (0, .60), (.60, .46), (.80, .12)] if view != 'back' else [(-.9, -.5), (0, -.62), (.9, -.5)])), c)
        for x, y in ((-.7, .8), (-.3, 1.05), (.1, .85), (.5, 1.0), (.8, .65), (-.05, 1.15)):
            stroke(h, (x, y), (x + .10, y + .04), .04, .020, LIT(c))
        return
    if s == 'spiky' and view != 'back':
        P(h, poly((-.88, .0), (-1.02, .30), (-.92, .42), (-1.04, .66), (-.80, .74), (-.80, 1.04), (-.50, .98), (-.36, 1.28), (-.10, 1.06), (.12, 1.34), (.32, 1.04), (.62, 1.22), (.68, .92), (.96, .94), (.88, .62), (1.04, .42), (.88, .0), (.74, .42), (.52, .36), (.40, .58), (.14, .40), (-.06, .62), (-.30, .42), (-.48, .60), (-.72, .38)), c)
        for a, b in (((-.6, .62), (-.66, .90)), ((-.16, .66), (-.24, 1.02)), ((.22, .62), (.28, .98)), ((.6, .60), (.70, .84))):
            stroke(h, a, b, .03, .020, dk(c, .55))
        return
    if s == 'fringe':
        for q in (-1, 1):
            P(h, smooth((q * .74, -.12), (q * .95, .0), (q * .95, .44), (q * .74, .66), (q * .68, .40)), c)
            stroke(h, (q * .82, .50), (q * .88, .08), q * .02, .020, dk(c, .55))
        for i, a in enumerate((-.42, -.22, 0, .22, .44)) if view != 'back' else ():
            stroke(h, (-.62, .74 + .02 * i), (a * .6 + .30, .84 - .02 * i), .10, .030, dk(c, .8))
        if view == 'back':
            P(h, smooth((-.88, -.30), (-.90, .20), (0, .30), (.90, .20), (.88, -.30), (0, -.52)), c)
        return
    if s == 'pigs':
        for q in (-1, 1):
            P(h, smooth((q * .82, .30), (q * 1.30, .46), (q * 1.36, -.06), (q * 1.14, -.52), (q * 1.02, -.10)), c), P(h, ell(q * .92, .32, .09, .11), 'd0342c', .008)
            stroke(h, (q * 1.06, .30), (q * 1.16, -.30), q * .05, .020, dk(c, .55))
        s = 'neat'
    if s == 'pony' and view != 'front':
        P(h, smooth((-.70, .55), (-1.20, .50), (-1.30, -.20), (-1.12, -.70), (-1.0, -.10)) if view == 'side' else smooth((-.20, .6), (-.26, -.4), (0, -.95), (.26, -.4), (.20, .6)), c)
    if s == 'beanie':
        P(h, smooth((-.88, .36), (-.80, .92), (0, 1.22), (.80, .92), (.88, .36), (0, .50)) if view != 'back' else smooth((-.90, -.05), (-.90, .60), (-.5, 1.08), (0, 1.20), (.5, 1.08), (.90, .60), (.90, -.05)), S['cap'])
        P(h, smooth((-.93, .28), (-.92, .52), (0, .68), (.92, .52), (.93, .28), (0, .44)), dk(S['cap'], .78))
        for i in range(11):
            stroke(h, (-.80 + i * .16, .36 + .10 * np.cos((i - 5) * .3)), (-.80 + i * .16, .54 + .10 * np.cos((i - 5) * .3)), 0, .018, dk(S['cap'], .5))
        P(h, ell(0, 1.24, .15, .14), 'f0ead8', .012)
        return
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
    elif s == 'bowl':
        P(h, smooth((-.98, .02), (-1.02, .50), (-.62, 1.0), (0, 1.12), (.62, 1.0), (1.02, .50), (.98, .02), (.80, .06), (.74, .44), (0, .50), (-.74, .44), (-.80, .06)), c)
    elif s == 'part':
        P(h, smooth((-.92, -.10), (-1.0, .46), (-.72, .92), (-.36, 1.06), (.30, 1.08), (.86, .78), (1.02, .30), (.92, -.10), (.80, .20), (.52, .52), (-.05, .56), (-.44, .86), (-.60, .44), (-.80, .20)), c)
        stroke(h, (-.42, .84), (-.34, 1.06), .02, .026, dk(c, .5))
    elif s == 'swoop':
        P(h, smooth((-.88, -.05), (-.98, .5), (-.70, 1.02), (.0, 1.28), (.72, 1.12), (1.02, .60), (.88, -.02), (.76, .40), (.30, .56), (-.36, .74), (-.70, .40)), c)
    else:
        P(h, smooth((-.90, -.02), (-.93, .46), (-.62, .88 + t), (-.05, 1.05 + t), (.55, .94 + t), (.92, .50), (.90, -.02), (.76, .34), (.46, .56), (-.30, .60), (-.70, .40)), c)
    if s != 'curly':
        for q in (-1, 1):
            stroke(h, (q * .84, .52), (q * .87, .16), q * .03, .020, dk(c, .55)), stroke(h, (q * .76, .66), (q * .80, .40), q * .02, .016, dk(c, .55))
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
                P(r, smooth((-.30, 1.50), (.30, 1.50), (.29 + d * .20, .34), (.27 + d * .24, .07), (.02 + d * .24, .05), (-.23 + d * .24, .07), (-.25 + d * .20, .34)), legs)      # a hem, not a sagging curve: it hid the shoes
        else:
            for q in (-1, 1):
                P(r, ell(q * .34, .05 + (.09 if q == step else 0), .38, .11), W['shoe'], 0)
            P(r, smooth((-.46, .04), (-.55, .30), (-.56, 1.50), (.56, 1.50), (.55, .30), (.46, .04), (0, .02)), legs)
            B(r, -.008, .04, .008, 1.3, dk(legs, .35), 0)
    if has('legs') and not sit:
        dress_person(r, r, W, view, top, legs, 'legs')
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
        dress_person(j, r, W, view, top, legs, 'body')
        if view == 'back' and not W.get('hood'):
            B(j, -.006, 1.28, .006, 1.7, dk(top, .7), 0)
    sl = W['vest'] if W.get('vest') else top
    for q in ((1,) if S else (-1, 1)):
        if not only and arms is not None:
            a = arms if isinstance(arms, (int, float)) else arms[0 if S else q > 0] if len(arms) == 2 else arms[:3] if S or q < 0 else arms[3:]
            limb(j, q, .10 if S else .60, 2.36 if S else 2.40, a, dk(sl, .88) if S else sl, skin, 1, back=view == 'back')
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
        stroke(h, (-.13, .07), (-.13, -.14), .04, .020, dk(skin, .5))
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
            stroke(h, (s * .885, .08), (s * .90, -.12), s * .035, .020, dk(skin, .55))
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
        stroke(h, (t - .10, -.79), (t + .10, -.79), -.02, .015, dk(skin, .6)) if not W.get('beard') else None
        if W.get('wrap'):
            for s in (-1, 1):
                P(h, smooth((s * .70, -.56), (s * .93, -.20), (s * .90, .40), (s * .56, .98), (s * .40, 1.00), (s * .74, .40), (s * .76, -.16), (s * .56, -.52)), 'f4f2ea', .010)
                P(h, rbox(min(s * .60, s * 1.08), -.62, max(s * .60, s * 1.08), -.10, .14), '9ad0e8', .016), P(h, ell(s * .78, -.28, .09, .06), 'e4f4fa', 0), P(h, ell(s * .92, -.46, .07, .05), 'e4f4fa', 0)
            P(h, smooth((-.60, -.66), (-.30, -.88), (.30, -.88), (.60, -.66), (.34, -1.02), (-.34, -1.02)), 'f4f2ea', .010)
            for s in (-1, 1):
                P(h, smooth((0, 1.10), (s * .22, 1.40), (s * .42, 1.30), (s * .34, 1.10)), 'f4f2ea', .012)
            P(h, ell(0, 1.12, .11, .09), 'e4e2d8', .010)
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


def piece(who, seg, q, ang, view='front', out=None, hand='mitt', mir=0):
    W = WHO[who]
    c = W.get('vest') or W['top']
    segment(joint(None, (0, 0, 2)), seg, q, dk(c, .88) if view == 'side' else c, W['skin'], 1, a=ang * q, hand=hand, mir=mir, back=view == 'back')
