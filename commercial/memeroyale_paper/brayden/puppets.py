"""The memes as sets of cut-outs, like the real thing: a front, a side and a back view each, separate brows, lids, mouths, sleeves, an upper body that leans on the legs and shoes that step.
puppet(who, x, y, ...) draws one drawing. Side views face right; face=-1 cuts the whole puppet the other way round (the light stays where it is)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look as K
from look import B, P, dk, ell, joint, np, poly, smooth, tears, turn_

# what a face does. lid: how far shut; mad: slant (+ angry, - worried); brow: (angle, height); pup: pupil size; big: eye size; shut: the mouth when it is closed
EMO = dict(
    calm=dict(lid=0, mad=0, brow=(0, 0), pup=1, big=1, shut='shut'),
    mad=dict(lid=.10, mad=.52, brow=(24, -.05), pup=.9, big=1, shut='frown'),
    furious=dict(lid=.06, mad=.74, brow=(34, -.07), pup=.75, big=1.04, shut='snarl'),
    worried=dict(lid=.08, mad=-.46, brow=(-24, .07), pup=1, big=1, shut='frown'),
    sad=dict(lid=.20, mad=-.56, brow=(-28, .03), pup=1.05, big=1, shut='sad'),
    shock=dict(lid=0, mad=0, brow=(-8, .17), pup=.62, big=1.10, shut='o'),
    smug=dict(lid=.36, mad=.08, brow=(6, .02), pup=1, big=1, shut='smirk', one=.13),
    sus=dict(lid=.44, mad=.16, brow=(14, -.04), pup=.9, big=1, shut='flat', one=.10),
    blank=dict(lid=.34, mad=0, brow=(0, -.02), pup=.85, big=1, shut='flat'),
    happy=dict(lid=0, mad=0, brow=(-6, .10), pup=1.1, big=1.03, shut='smile'),
    proud=dict(lid=.18, mad=-.10, brow=(-10, .10), pup=1, big=1, shut='smile'),
    innocent=dict(lid=0, mad=-.18, brow=(-20, .14), pup=1.1, big=1.03, shut='flat'))
SKIN = dict(PEPE='5fae3e', APU='9ad84e', BONK='f59330', CHILL='c4843e', BRAY='e8c2a0')
LIDS = dict(PEPE=.26, APU=0, BONK=.04, CHILL=.40, BRAY=0)                 # everybody's own laziness
BROW = dict(APU='4c7a26', BONK='8a4a14', CHILL='6a4018', PEPE='2f6a1e', BRAY='5c3a20')
COAT = dict(PEPE='6a45b8', APU='c2449c', BONK='34507e', CHILL='d4d0c4', BRAY='8ad0ea')
PANTS = dict(PEPE='3a3f55', APU='3a3f55', BONK='283e62', CHILL='4a78b4', BRAY='8ad0ea')
SHOE = dict(PEPE='222026', APU='222026', BONK='222026', CHILL='d13a2c', BRAY='e8c2a0')


def strip(x, y, w, a, h, t=.052):
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    q = np.array([(-w, -t * .5), (0, t * .1), (w, -t * .5), (w, t * .5), (0, t * 1.1), (-w, t * .5)])
    return np.array([(x + u * c - v * s, y + u * s + v * c) for u, v in q])


def eye(j, c, y, k, q, look, lid, mad, skin, pup, shut, rx=.315, ry=.355, tilt=24):
    """One eye; q: which side of the nose (-1, 1). The lid is a straight cut that slants towards the nose when angry."""
    rx, ry = rx * k, ry * k
    o = ell(c, y, rx, ry, q * tilt)
    P(j, o, 'f6f5f0', .012)
    if shut:
        P(j, o, skin, .012)
        B(j, c - rx * .8, y - .06 * k, c + rx * .8, y - .035 * k, dk(skin), 0)
        return
    cut_ = lambda px: y + ry * (1 - 2 * (lid + mad * (.5 - q * (px - c) / (2 * rx)) - (.0 if mad >= 0 else mad)))
    lidded = lid > .02 or abs(mad) > .02
    if lidded:
        m = np.array([p for p in o if p[1] > cut_(p[0])])
        if len(m) > 2:
            i = int(np.argmax(np.abs(np.diff(np.r_[m, m[:1]], axis=0)).sum(1)))
            P(j, np.roll(m, -i - 1, 0), skin, .012)
    # the pupil lies on top and always clear of the lid (the user: "Pepe's little dotted eyes are not seen because of his eyelids")
    px, py, r = c - q * (.11 if mad < .3 else .05) * k + look[0], y - .01 + look[1], pup * k
    if lidded:
        py = min([py] + [min(cut_(q_ - r), cut_(q_ + r)) - r * 1.25 for q_ in (px, c - q * (.11 if mad < .3 else .05) * k - look[0])])   # both eyes the same height
    py = max(py, y - ry * .72)
    P(j, ell(px, py, r, r * 1.08), '1c1a1f', 0)


def mouth(j, x, y, m, w, lip=None, side=0, seed=0):
    """Small and a little crooked. side: in profile it sits against the edge of the face."""
    d = .035 * (-1, 1)[seed % 2]                                 # one corner higher, never the same twice
    if lip:
        h = dict(talk=.17, yell=.30, oh=.20, ee=.17, snarl=.17, o=.17, small=.12, wide=.17).get(m, .088)
        P(j, smooth((x - w, y - d), (x - w * .5, y + h * .9), (x + w * .5, y + h * .9), (x + w, y + d), (x + w * .5, y - h), (x - w * .5, y - h)), lip, .014)
        w *= .80
    ink = lambda pts, t=.030: P(j, np.array(pts + [(a, b - t) for a, b in pts[::-1]]), '33181a', 0)
    U = np.linspace(-1, 1, 13)
    if m in ('shut', 'flat', 'frown', 'sad', 'smile', 'smirk'):
        c = dict(shut=0, flat=0, frown=-.055, sad=-.085, smile=.075, smirk=.02)[m] * (.6 if lip else 1)
        s = dict(smirk=.055, shut=.012, flat=0).get(m, 0)
        f = dict(flat=.62, frown=.72, shut=.8).get(m, .9)
        ink([(x + u * w * f, y + c * (u * u) + s * u * abs(u)) for u in U])
        return
    if m in ('ee', 'snarl'):
        a, b = w * (.86 if m == 'ee' else .80), .10
        if m == 'ee':
            o = ell(x, y, a, b)
        else:                                                    # teeth in a frown
            o = np.array([(x + u * a, y + .055 * (1 - u * u) + b * .75) for u in U] + [(x + u * a, y + .055 * (1 - u * u) - b * .75) for u in U[::-1]]) - (0, .03)
        P(j, o, '33131a', .008)
        ce = np.array([x, y + (.0 if m == 'ee' else .008)])
        P(j, (o - ce) * (.92, .74) + ce, 'f4f2ea', 0)
        for u in (-.5, -.17, .17, .5):
            B(j, x + u * a - .005, y - b * .55, x + u * a + .005, y + b * .6, '4a3434', 0)
        if m == 'ee':
            B(j, x - a * .9, y - .006, x + a * .9, y + .006, '4a3434', 0)
        return
    a, b = dict(talk=(.60, .11), yell=(.78, .25), oh=(.34, .13), o=(.22, .075), small=(.40, .065), wide=(.85, .13))[m]
    o = ell(x, y, w * a, b, d * 160 if m in ('talk', 'wide') else 0)
    P(j, o, '33131a', .008)
    if m in ('talk', 'yell', 'wide'):
        P(j, np.array([p for p in o if p[1] > y + b * .38]), 'f4f2ea', 0)
    if m in ('yell', 'wide'):
        t = [p for p in ell(x, y - b * .74, w * a * .55, b * .5) if p[1] > y - b * .95]
        P(j, np.array(t), 'b4454f', 0)


def arm(b, q, x, y, a, coat, skin, ln=.46, w=.34, thumb=1, cuff=None, ribs=0):
    r = joint(b, (x * q, y, .002))
    turn_(r, a * q)
    if thumb:
        P(r, ell(-q * w * .42, -ln + .02, w * .15, w * .30, -q * 24), skin)
    P(r, ell(0, -ln - .06, w * .44, w * .52), skin)
    P(r, smooth((-w * .46, 0), (0, w * .4), (w * .46, 0), (w * .50, -ln), (-w * .50, -ln)), coat)
    if cuff:
        B(r, -w * .53, -ln - .035, w * .53, -ln + .065, cuff, .010)
    if ribs:
        for i in range(5):
            B(r, -w * .40 + i * w * .19, -ln - .03, -w * .385 + i * w * .19, -ln + .06, dk(cuff or coat, .66), 0)
    for i in (-1, 0, 1):                                         # fingers
        stroke(r, (i * w * .19, -ln - .245), (i * w * .16, -ln - .15), .006, .015, dk(skin, .50))
    stroke(r, (q * w * .40, -.16), (q * w * .10, -.21), .02, .017, dk(coat, .50))
    stroke(r, (q * w * .36, -.24), (q * w * .16, -.26), .01, .014, dk(coat, .50))


def stroke(j, a, b, bow=.02, w=.016, c='2a2630'):
    """A crease, a hair, a seam: dark, thin, thinner at the ends."""
    a, b, u = np.array(a, float), np.array(b, float), np.linspace(0, 1, 7)[:, None]
    d = b - a
    n = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-9)
    m = a + d * u + n * bow * np.sin(u * np.pi)
    t = n * w / 2 * np.sin(u * np.pi * .9 + .16)
    P(j, np.r_[m + t, (m - t)[::-1]], c, 0)


CUFF = dict(PEPE=('d8b13e', 0), BONK=('eceae4', 0), CHILL=('b8b4a4', 1), APU=('9a3078', 0), BRAY=(None, 0))


def dress_legs(r, who, view, pants, shoe, step):
    d = dk(pants, .50)
    if view == 'side':
        stroke(r, (.10, .38), (.14, .12), .02, .016, d)
        for x in (-.05, .02):
            P(r, ell(.10, .0, .001, .001), shoe, 0) if 0 else None
        return
    for q in (-1, 1):
        stroke(r, (q * .22, .36), (q * .28, .14), q * .03, .015, d), stroke(r, (q * .52, .34), (q * .50, .16), 0, .013, d)
        B(r, min(q * .06, q * .56), .095, max(q * .06, q * .56), .108, d, 0)                    # hem
        up = .075 if q == step else 0
        if who == 'CHILL' and view == 'front':
            B(r, q * .40 - .30, .0 + up, q * .40 + .30, .028 + up, 'f0ece0', 0)
            for i in range(3):
                B(r, q * .40 - .08 + i * .07, .055 + up, q * .40 - .05 + i * .07, .125 + up, 'f4f0e6', 0)
        elif who in ('PEPE', 'BONK', 'APU') and view == 'front':
            stroke(r, (q * .40 - .20, .08 + up), (q * .40 + .10, .11 + up), .02, .022, '5c5a66')


def dress_body(j, who, view, coat, skin):
    d, S = dk(coat, .50), view == 'side'
    if S:
        stroke(j, (-.34, 1.06), (-.42, .74), -.03, .017, d), stroke(j, (.40, .62), (.24, .56), .02, .016, d)
        if who == 'PEPE':
            B(j, -.53, .30, .49, .375, 'd8b13e', .008)
        if who == 'CHILL':
            for i in range(8):
                B(j, -.36 + i * .10, .28, -.348 + i * .10, .37, dk(coat, .62), 0)
        return
    for q in (-1, 1):                                            # under the arms, at the waist
        stroke(j, (q * .52, .98), (q * .60, .70), q * .03, .018, d), stroke(j, (q * .66, .50), (q * .48, .44), q * .02, .016, d)
    if who == 'PEPE':
        P(j, smooth((-.75, .30), (-.76, .385), (0, .345), (.76, .385), (.75, .30), (0, .245)), 'd8b13e', .008)
        for x, y, r_ in ((-.40, 1.02, .07), (.44, .92, .06), (-.52, .84, .045), (.30, 1.14, .045), (-.36, .46, .05), (.42, .46, .06)):
            P(j, K.cut.star(x, y, r_), 'e8c85a', .005)
        if view == 'front':
            P(j, poly((-.09, 1.30), (.09, 1.30), (.05, .73), (-.05, .73)), 'd8b13e', .008)
            B(j, -.12, .535, .12, .745, 'f0d068', .012, .02), B(j, -.065, .59, .065, .69, '8a6a20', 0)
            stroke(j, (-.10, .52), (-.16, .36), .01, .016, d), stroke(j, (.12, .52), (.20, .38), .01, .016, d)
    if who == 'APU':
        if view == 'front':
            for q in (-1, 1):
                P(j, poly((q * .10, 1.31), (q * .36, 1.30), (q * .22, 1.08)), dk(coat, .80), .010)
                P(j, smooth((q * .28, .60), (q * .56, .64), (q * .56, .42), (q * .30, .38)), dk(coat, .86), .010), B(j, min(q * .28, q * .56), .585, max(q * .28, q * .56), .615, d, 0)
            for i in range(4):
                P(j, ell(0, 1.10 - i * .20, .030, .030), 'b8a488', .005)
        else:
            stroke(j, (-.3, 1.2), (-.34, .5), .02, .015, d), stroke(j, (.3, 1.2), (.34, .5), -.02, .015, d)
    if who == 'CHILL':
        for i in range(12):
            B(j, -.60 + i * .108, .27, -.588 + i * .108, .37, dk(coat, .62), 0)
        P(j, smooth((-.34, 1.33), (0, 1.20), (.34, 1.33), (.28, 1.38), (0, 1.27), (-.28, 1.38)), dk(coat, .84), .008) if view == 'front' else None
        for x, y in ((-.3, .95), (.05, .78), (.34, .98), (-.12, .56), (.42, .62), (-.46, .60)):
            for s in (-1, 1):
                stroke(j, (x, y), (x + s * .05, y + .07), 0, .013, dk(coat, .72))
    if who == 'BONK' and view == 'front':
        for q in (-1, 1):
            P(j, poly((q * .20, 1.33), (q * .40, 1.30), (q * .42, 1.02), (q * .30, 1.0), (q * .34, .93), (0, .50)), dk(coat, .80), .010)
            P(j, poly((q * .02, 1.32), (q * .22, 1.32), (q * .13, 1.14)), 'fbf9f2', .008)
            B(j, min(q * .36, q * .60), .50, max(q * .36, q * .60), .56, dk(coat, .72), .006)
        for i in range(4):
            P(j, poly((-.065, 1.16 - i * .13), (.065, 1.22 - i * .13), (.068, 1.19 - i * .13), (-.068, 1.13 - i * .13)), 'f0c838', 0)
        for y in (.45, .35):
            P(j, ell(.03, y, .028, .028), 'c8b070', .004)
        P(j, poly((.44, .98), (.60, 1.0), (.58, 1.10), (.52, 1.05), (.47, 1.11)), 'f0ece0', .006)
        P(j, ell(-.50, 1.02, .045, .045), 'e8c040', .005)
    if who == 'BRAY':
        B(j, -.70, .32, .70, .338, dk(coat, .62), 0)
        if view == 'front':
            P(j, smooth((-.26, 1.33), (0, 1.17), (.26, 1.33), (.20, 1.38), (0, 1.25), (-.20, 1.38)), 'f4f6f4', .008), stroke(j, (0, 1.18), (.02, .90), .01, .015, d)
    if view == 'back':
        stroke(j, (-.12, 1.0), (-.18, .6), .03, .015, d)


def dress_head(h, who, view, t, skin, robe=0):
    """Fur, folds, wrinkles. Never across the eyes."""
    d = dk(skin, .55)
    if view == 'back':
        if who in ('BONK', 'CHILL'):
            for x, y in ((-.4, .2), (-.1, .0), (.25, .25), (.5, -.15), (-.55, -.25), (.05, -.45)):
                stroke(h, (x, y), (x + .04, y - .12), .01, .016, d)
        if who == 'BRAY':
            for x in (-.6, -.25, .1, .45, .75):
                stroke(h, (x * .9, .75 - abs(x) * .3), (x * 1.1, -.25), .04, .018, '4a2c14')
        return
    f = 1 if view == 'front' else .82
    if who == 'PEPE':
        for q in ((-1, 1) if view == 'front' else (-1,)):
            stroke(h, (q * .84 * f, -.18), (q * .72 * f, -.34), q * .03, .018, d)
        for x, y, r_ in ((-.80, -.02, .045), (-.86, .12, .03), (.84, .02, .04), (-.70, -.50, .035)):
            if view == 'front' or x < 0:
                P(h, ell(x * f, y, r_, r_ * .9), dk(skin, .86), 0)
        stroke(h, (-.16 + t, -.74), (.16 + t, -.74), -.03, .017, d)
    if who == 'APU':
        for q in ((-1, 1) if view == 'front' else (-1,)):
            P(h, ell(q * .74 * f, -.30, .13, .08), 'e8a078' if q else skin, 0)
        stroke(h, (-.10 + t, -.75), (.10 + t, -.75), -.02, .015, d)
    if who == 'BONK':
        for q in ((-1, 1) if view == 'front' else (-1,)):
            for i in range(3):
                stroke(h, (q * (1.0 - .03 * i) * f, -.02 - i * .13), (q * (.86 - .02 * i) * f, -.08 - i * .13), 0, .018, d)
            if view == 'front':
                for i in range(3):
                    P(h, ell(t + q * (.30 + .09 * i), -.40 - .05 * (i % 2), .014, .014), '6a4a30', 0)
        for x in (-.14, 0, .14):
            stroke(h, (x, .90), (x * 1.3 + .02, .76), .01, .020, d)
        if view == 'front':
            stroke(h, (t, -.30), (t, -.42), 0, .016, '6a4a3a')
    if who == 'CHILL':
        for i in range(3):
            stroke(h, (-1.0 * f + i * .02, -.05 - i * .14), (-.86 * f + i * .02, -.12 - i * .14), 0, .018, d)
        for x in (-.18, -.04, .10):
            stroke(h, (x, .90), (x + .03, .76), .01, .020, d)
        if view == 'front':
            for x, y in ((.62, -.44), (.72, -.50), (.80, -.42), (-.08, -.42), (.0, -.50)):
                P(h, ell(x + .05, y + .02, .013, .013), '5a3a1c', 0)
            P(h, ell(.97, -.05, .06, .03, 20), '6a5650', 0)
        else:
            P(h, ell(1.30, -.05, .05, .03, 20), '6a5650', 0)
    if who == 'BRAY' and not robe:                               # what the hospital put on him: a hose under the nose, a plaster on the forehead's edge
        for q in ((-1, 1) if view == 'front' else (1,)):
            for x, y in ((.60, -.34), (.70, -.28), (.68, -.40)):
                P(h, ell(q * x, y, .018, .016), dk(skin, .74), 0)


def tube(h, t):
    """Oxygen, by the minute."""
    U = np.linspace(-1, 1, 25)
    q = np.array([(u * 1.0 + t * (1 - u * u), -.345 + .22 * abs(u) ** 3 - .02 * (1 - u * u)) for u in U])
    P(h, np.r_[q + (0, .020), (q - (0, .020))[::-1]], 'bfe6f0', .006)
    for s in (-1, 1):
        B(h, t + s * .06 - .016, -.37, t + s * .06 + .016, -.30, 'dff4fa', .003)


def leaves(h, back=0, side=0):
    for a in (40, 58, 76, 94, 112, 130, 146) if back else (52, 72, 92, 112, 132) if not side else (70, 88, 106, 124, 142, 158):
        c, n = np.cos(np.radians(a)), np.sin(np.radians(a))
        P(h, ell(c * 1.04, n * .90, .17, .075, a + (60 if a > 90 else 120)), 'cfa336', .012)
        e = np.radians(a + (60 if a > 90 else 120))
        stroke(h, (c * 1.04 - .13 * np.cos(e), n * .90 - .13 * np.sin(e)), (c * 1.04 + .13 * np.cos(e), n * .90 + .13 * np.sin(e)), .004, .016, '8a6a1c')
    if back:
        for i, x in enumerate((-.66, -.33, 0, .33, .66)):
            P(h, ell(x, .50 - .10 * np.cos(x * 2) + .06 * (i % 2), .17, .075, (-24, 20)[i % 2]), 'cfa336', .012)


def hat(h, back=0):
    c = COAT['PEPE']
    P(h, poly((-.74, .62), (.74, .62), (.24, 1.56), (.52, 1.60), (.06, 2.02), (-.26, 1.62)), c)
    P(h, poly((-.66, .70), (.66, .70), (.545, .90), (-.565, .90)), 'd8b13e', .008)
    P(h, ell(0, .64, 1.20, .15), c)
    stroke(h, (-1.0, .63), (1.0, .63), -.05, .018, dk(c, .5))
    stroke(h, (-.22, 1.52), (.10, 1.60), .04, .022, dk(c, .5)), stroke(h, (-.20, 1.40), (.02, 1.46), .03, .018, dk(c, .5)), stroke(h, (.36, 1.02), (.26, 1.36), .03, .018, dk(c, .5))
    for x, y, r_ in ((-.40, 1.02, .07), (.30, 1.06, .06), (.16, 1.38, .05), (.08, 1.78, .05)):
        P(h, K.cut.star(x, y, r_), 'e8c85a', .005) if back or x != 9 else None
    if not back:
        P(h, K.cut.star(-.04, 1.10, .20), 'd8b13e', .012)


def puppet(who, x, y, view='front', face=1, k=1.0, z=2, m='shut', emo='calm', look=(0, 0), blink=0, arms=(8, 8), tilt=0, hx=0, nod=0, lean=0, rot=0, lift=0, step=0, cry=None, turn=0, seed=0, sit=0, out=None, beard=0, made=0, only=None):
    """step: -1, 0, 1 = which shoe is forward. tilt, hx, nod: the head on the body. lean: the upper body on the legs. rot, lift: everything (rocking, hopping).
    only: one loose part, laid with its own pin at 0, 0: legs, body (both pinned at the feet), arm- arm+ (shoulder), head (its middle)."""
    if only:
        x = y = lift = rot = lean = hx = nod = tilt = 0
        k = 1
    has = lambda p: only in (None, p)
    E, skin, coat, pants, shoe = EMO[emo], SKIN[who], COAT[who], PANTS[who], SHOE[who]
    robe = out == 'robe'
    if robe:                                                     # Google gave everybody one
        coat, pants, shoe = 'f3efe4', skin, 'f3efe4'
    m = E['shut'] if m == 'shut' else m
    lid = E['lid'] + LIDS[who] * dict(calm=1, blank=1, smug=.6, sus=.5, proud=.8, innocent=.5, mad=.35, happy=.3, worried=.35, sad=.15).get(emo, 0)
    lid, mad = min(lid, .40), E['mad'] or (.22 if who == 'BONK' and emo == 'calm' else 0)
    r = joint(None, (x, y + lift, z))
    K.FLIP = face if view == 'side' else 1
    r.scale = (k, k, 1)
    turn_(r, rot)
    S = view == 'side'
    # ------------------------------------------------ shoes and trousers
    if sit and has('legs'):                                      # on the kerb: the soles towards us
        for q in (-1, 1):
            P(r, smooth((q * .10, .40), (q * .62, .44), (q * .72, .10), (q * .52, -.12), (q * .16, -.08)), pants)
            P(r, ell(q * .44, -.02, .27, .33, -q * 10), shoe)
            P(r, ell(q * .44, .0, .19, .25, -q * 10), dk(shoe, 1.6) if shoe == '222026' else dk(shoe, .85), .006)
    elif S and has('legs'):
        for q, d in ((-1, step), (1, -step)):
            P(r, ell(.10 + d * .20, .07 + (.07 if d * q < 0 else 0) * abs(step), .50, .12), shoe, 0)
        P(r, smooth((-.42, .08), (-.46, .42), (.44, .42), (.44, .08), (0, .05)), pants)
        dress_legs(r, who, view, pants, shoe, step)
    elif has('legs'):
        for q in (-1, 1):
            P(r, ell(q * .40, .06 + (.075 if q == step else 0), .44, .13), shoe, 0)
        P(r, smooth((-.60, .08), (-.66, .40), (.66, .40), (.60, .08), (0, .05)), pants)
        B(r, -.008, .06, .008, .36, '24242c', 0)
        dress_legs(r, who, view, pants, shoe, step)
    # ------------------------------------------------ upper body
    b = joint(r, (0, .30, .1))
    turn_(b, lean)
    j = joint(b, (0, -.30, 0))
    aa = (arms, arms) if isinstance(arms, (int, float)) else arms
    if has('body'):
        if S:
            if who == 'BONK':                                     # the tail
                P(j, smooth((-.42, .52), (-.80, .62), (-.98, .95), (-.80, 1.22), (-.58, 1.08), (-.70, .92), (-.60, .80), (-.40, .78)), skin)
            P(j, smooth((-.50, .30), (-.58, .70), (-.36, 1.30), (.36, 1.30), (.52, .72), (.48, .30), (0, .26)), coat)
        else:
            P(j, smooth((-.74, .30), (-.80, .70), (-.56, 1.30), (.56, 1.30), (.80, .70), (.74, .30), (0, .25)), coat)
        X0 = .52 if S else .76
        if robe:
            if view == 'front':
                P(j, poly((-.26, 1.3), (.26, 1.3), (.03, .66), (-.03, .66)), skin, .010)
                for q in (-1, 1):
                    P(j, poly((q * .22, 1.32), (q * .42, 1.30), (q * .06, .56), (-q * .06, .60)), 'dcd6c6', .010)
            B(j, -X0, .52, X0 - (.02 if S else 0), .66, 'cfc8b6', .010)
            if view == 'front':
                P(j, poly((-.02, .56), (.12, .56), (.20, .28), (.06, .26)), 'cfc8b6', .008)
        if who == 'BRAY' and not S:
            for a, b_ in ((-.5, .5), (-.2, .85), (.15, .55), (.5, .8), (.35, 1.1), (-.42, 1.1)):
                P(j, ell(a, b_, .05, .05), '5d8ea0', 0)
        if who == 'PEPE' and not robe:
            B(j, -X0, .56, X0 - (.02 if S else 0), .72, 'e0b83c', .010)
        if who == 'CHILL' and not robe:
            P(j, poly((-X0 + .12, .26), (X0 - .12, .26), (X0 - .12, .38), (-X0 + .12, .38)), dk(coat, .86), .012)
        if who == 'APU' and not S and view == 'front' and not robe:
            P(j, poly((-.17, .27), (.17, .27), (.13, 1.28), (-.13, 1.28)), 'f7e8d8', .012)
        if who == 'BONK' and view == 'front' and not robe:
            P(j, poly((-.22, 1.3), (.22, 1.3), (0, .55)), 'eceae4', .012)
            P(j, poly((-.06, 1.28), (.06, 1.28), (.08, .68), (0, .55), (-.08, .68)), 'd8322c', .01)
        if not robe:
            dress_body(j, who, view, coat, skin)
        if view == 'back':
            if who in ('BONK', 'APU') and not robe:
                B(j, -.007, .28, .007, .80 if who == 'BONK' else 1.28, dk(coat, .55), 0)
            if who == 'BONK':
                P(j, smooth((-.10, .34), (.20, .36), (.46, .62), (.40, .98), (.10, 1.06), (-.06, .86), (.12, .78), (.18, .66), (.0, .58), (-.14, .50)), skin)
                P(j, smooth((.02, .90), (.18, .96), (.30, .84), (.20, .78), (.10, .84)), 'fbe6c0', .010)
    cf, rb = ('dcd6c6', 0) if robe else CUFF[who]
    for q in ((1,) if S else (-1, 1)):
        if has('arm' + '-+'[q > 0]):
            if S:
                arm(j if not only else r, 1, 0 if only else .20, 0 if only else 1.02, aa[0], dk(coat, .86), skin, thumb=0, cuff=cf, ribs=rb)
            else:
                arm(j if not only else r, q, 0 if only else .70, 0 if only else 1.06, aa[q > 0], coat, skin, thumb=view == 'front', cuff=cf, ribs=rb)
    # ------------------------------------------------ head
    if not has('head'):
        K.FLIP = 1
        return r
    h = joint(j, (hx, 1.94 + nod, .4) if not only else (0, .0, .4))
    turn_(h, tilt)
    br = lambda x_, y_, q, w=.20, kk=1: P(h, strip(x_, y_ + E['brow'][1] + (E.get('one', 0) if q > 0 else 0), w * kk, q * E['brow'][0], BROW[who]), BROW[who], 0)
    pup = E['pup']
    if view == 'back':
        for s in (-1, 1):
            if who == 'BONK':
                P(h, poly((s * .30, .74), (s * .96, .30), (s * .94, 1.26)), skin)
            if who == 'CHILL':
                P(h, ell(s * .78, .74, .24, .30, -s * 20), skin)
        P(h, ell(0, 0, 1.06, .92), skin)
        if who == 'BRAY':
            P(h, smooth((-1.05, -.30), (-1.08, .4), (-.6, 1.0), (.1, 1.08), (.7, .92), (1.08, .4), (1.05, -.30), (.5, -.52), (-.5, -.50)), '7a4d28')
        dress_head(h, who, view, 0, skin)
        if who == 'PEPE':
            hat(h, 1)
        if who == 'APU':
            leaves(h, back=1)
    elif S:
        if who == 'BONK':
            P(h, poly((.12, .78), (.62, .50), (.62, 1.22)), dk(skin, .88))
        if who == 'CHILL':
            P(h, ell(.20, .84, .20, .27, -8), dk(skin, .88))
        P(h, ell(0, 0, .99, .92), skin)
        if who == 'BONK':
            P(h, poly((-.62, .60), (.02, .74), (-.36, 1.34)), skin)
            P(h, poly((-.46, .72), (-.10, .80), (-.33, 1.12)), 'c99a80', .01)
            P(h, smooth((.18, -.40), (.46, -.12), (.86, -.08), (1.24, -.22), (1.26, -.52), (.96, -.78), (.44, -.82)), 'fbe6c0', .012)
        if who == 'CHILL':
            P(h, ell(-.40, .78, .24, .30, 16), skin)
            P(h, ell(-.40, .76, .12, .17, 16), dk(skin, .7), 0)
        dress_head(h, who, view, 0, skin)
        ex, ey, ek, w = dict(BRAY=(.52, .04, 1.10, .22), PEPE=(.56, .16, 1.12, .40), APU=(.54, .08, 1.14, .22), BONK=(.50, .22, 1.0, .24), CHILL=(.46, .26, .96, .30))[who]
        eye(h, ex, ey, ek * E['big'], -1, (.10 + look[0], look[1]), lid, mad, skin, (.10 if who == 'APU' else .062) * pup, blink, rx=.27, ry=.37, tilt=6)
        if who != 'PEPE':
            br(ex, ey + .47 * ek, -1, .20)
        if cry is not None:
            for i in range(3):
                v = (i * .33 + cry * .11) % 1
                P(h, ell(ex - .02 - .06 * v, ey - .34 - .62 * v, .055, .085), '8fd0f0', .010)
        if who == 'CHILL':
            P(h, smooth((.02, -.12), (.46, .0), (1.10, -.04), (1.40, -.24), (1.32, -.58), (.70, -.70), (.10, -.60)), 'dca25a', .014)
            P(h, ell(1.34, -.10, .18, .14), '2c2220', 0)
            P(h, ell(1.30, -.05, .05, .03, 20), '6a5650', 0)
            mouth(h, .84, -.42, m, w, seed=seed)
        elif who == 'BONK':
            P(h, ell(1.20, -.22, .12, .10), '2c2020', 0)
            mouth(h, .86, -.52, m, w, seed=seed)
        elif who == 'PEPE':
            mouth(h, .68, -.48, m, w, 'c4614a', seed=seed)
            hat(h, 1)
        elif who == 'BRAY':
            mouth(h, .60, -.52, m, w, seed=seed)
            P(h, smooth((.10, .30), (-.10, -.20), (-.70, -.36), (-1.02, .20), (-.70, .92), (0, 1.08), (.66, .86), (.90, .46), (.50, .52)), '7a4d28')
        else:
            mouth(h, .62, -.52, m, w, seed=seed)
            leaves(h, side=1)
    else:
        t = turn * .14
        ek, ey = dict(BRAY=(1.12, .02), PEPE=(1.12, .16), APU=(1.14, .08), BONK=(1.0, .20), CHILL=(.92, .24))[who]
        if who == 'BONK':
            for s in (-1, 1):
                P(h, poly((s * .30, .74), (s * .96, .30), (s * .94, 1.26)), skin)
                P(h, poly((s * .52, .76), (s * .84, .52), (s * .83, 1.04)), 'c99a80', .01)
        if who == 'CHILL':
            t = .05
            for s in (-1, 1):
                P(h, ell(s * .78, .74, .24, .30, -s * 20), skin)
                P(h, ell(s * .78, .72, .12, .17, -s * 20), dk(skin, .7), 0)
        P(h, ell(0, 0, 1.06, .92), skin)
        if made:                                                 # Mom has been at it with the eye pencil
            for q in (-1, 1):
                P(h, ell(t + q * .36, ey - .06, .50, .52, q * 20), '5a4a62', .008)
                P(h, ell(t + q * .60, -.42, .16, .12), 'b9a6b4', .004)
        if beard:                                                # two weeks
            c_ = dict(PEPE='3f6a2a', APU='6a7a34', BONK='a85a18', CHILL='6e4520', BRAY='7a4d28')[who]
            a_ = np.radians(np.linspace(196, 344, 23))
            low = [(1.07 * np.cos(a), .93 * np.sin(a) - (.16 if i % 2 else .02) - .10 * np.sin((i / 22) * np.pi)) for i, a in enumerate(a_)]
            P(h, np.array(low + [(.80, -.18), (.52, -.30), (0, -.34), (-.52, -.30), (-.80, -.18)]), c_, .012)
        if who == 'BONK':
            P(h, smooth((t - .70, -.42), (t - .36, -.16), (t, -.10), (t + .36, -.16), (t + .70, -.42), (t + .42, -.80), (t, -.88), (t - .42, -.80)), 'fbe6c0', .012)
        dress_head(h, who, view, t, skin)
        K_ = ek * E['big']
        for q in (-1, 1):
            eye(h, t + q * .315 * K_ * .97, ey, K_, q, look, lid, mad, skin, (.10 if who == 'APU' else .062) * pup, blink)
        if who != 'PEPE':
            for q in (-1, 1):
                br(t + q * .33 * ek, ey + .47 * ek, q)
        if cry is not None:
            tears(h, t, ey, cry)
        if who == 'BONK':
            P(h, ell(t * 1.3, -.22, .13, .085), '2c2020', 0)
            mouth(h, t * 1.2, -.52, m, .30, seed=seed)
        elif who == 'CHILL':
            P(h, smooth((-.36, -.12), (.10, .0), (.80, -.02), (1.12, -.22), (1.02, -.58), (.3, -.70), (-.30, -.60)), 'dca25a', .014)
            P(h, ell(1.02, -.10, .19, .14), '2c2220', 0)
            mouth(h, .42, -.42, m, .32, seed=seed)
        elif who == 'PEPE':
            mouth(h, t * 1.2, -.50, m, .60, 'c4614a', seed=seed)
            hat(h)
        elif who == 'BRAY':
            tube(h, t)
            mouth(h, t * 1.2, -.55, m, .26, seed=seed)
            P(h, smooth((-1.04, .16), (-1.02, .62), (-.52, 1.0), (.2, 1.06), (.8, .8), (1.08, .3), (1.02, .12), (.72, .56), (.3, .46), (-.1, .60), (-.6, .48)), '7a4d28')
            for a, b in (((-.72, .56), (-.42, .90)), ((-.18, .66), (-.02, .98)), ((.34, .56), (.36, .92)), ((.74, .60), (.66, .80))):
                stroke(h, a, b, .05, .020, '4a2c14')
        else:
            mouth(h, t * 1.2, -.55, m, .28, seed=seed)
            leaves(h)
    K.FLIP = 1
    return r


if __name__ == '__main__':                                       # model sheet
    from look import joint_, setup, snap
    O = sys.argv[sys.argv.index('--') + 1]
    sc, cam = setup()
    j = joint_(None, (0, 0, -6))
    B(j, -30, -30, 30, 30, '7f9fa2', 0)
    W = ('CHILL', 'PEPE', 'APU', 'BONK')
    for i, w in enumerate(W):
        for n, a in enumerate((dict(view='front'), dict(view='side', arms=(8, 8)), dict(view='side', face=-1, step=1, rot=5, m='talk'), dict(view='back'), dict(view='back', arms=(8, 80), tilt=8, step=1))):
            puppet(w, -11 + n * 2.7, 5.2 - i * 3.9, **a)
        for n, (e, m) in enumerate((('mad', 'ee'), ('furious', 'yell'), ('worried', 'shut'), ('shock', 'shut'), ('smug', 'shut'), ('sad', 'talk'))):
            puppet(w, 3.2 + n * 2.7, 5.2 - i * 3.9, emo=e, m=m, arms=((8, 70), (75, 75), (8, 8), (40, 40), (8, 48), (-20, -20))[n], tilt=(6, -7, 3, 0, -5, 4)[n], lean=(2, -3, 0, 0, 0, 2)[n], cry=1 if e == 'sad' else None)
    snap(sc, cam, f'{O}/sheet.png', 2.6, 1.0, 32)
    print('OK')
