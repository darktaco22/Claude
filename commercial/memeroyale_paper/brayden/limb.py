"""Arms with elbows and wrists, like the ones in the user's clips: an upper arm, a forearm and a hand, three loose cut-outs on two pins; the hand is one of six shapes.
Angles are where a piece points, seen from the shoulder: 0 hangs down, 90 straight out, 180 up, below 0 across the body. An arm = (upper, fore, wrist); the wrist is added to the forearm.
bend(a) turns the old single swing a into an arm whose hand ends up in the same place. The top half needs no Blender (act.py uses it)."""
import numpy as np
A_ = (-45, -20, 0, 8, 20, 40, 66, 92, 116, 140, 156)
U_ = (24, 18, 12, 15, 23, 29, 36, 45, 62, 96, 122)
F_ = (-92, -58, -14, -7, 14, 60, 92, 124, 155, 166, 173)
LEN = {0: (.27, .27), 1: (.54, .50)}                              # memes, grown-ups
WD = {0: (.335, .315), 1: (.37, .345)}
WINS = {0: dict(u=(-.55, -.60, .55, .55), f=(-.55, -.60, .55, .55), h=(-.55, -.60, .55, .60)), 1: dict(u=(-.90, -.90, .90, .90), f=(-.90, -.90, .90, .90), h=(-.60, -.65, .60, .65))}
HANDS = ('mitt', 'flat', 'open', 'fist', 'point', 'thumb')


def bend(a):
    if isinstance(a, (tuple, list, np.ndarray)):
        return tuple(a)
    return float(np.interp(a, A_, U_)), float(np.interp(a, A_, F_)), 0.0


def hand_for(f, hold=0):
    return 'fist' if hold else 'open' if f > 112 else 'flat' if f > 34 or f < -40 else 'mitt'


def stretch(u, f, g):
    """A raised arm is cut a little longer than a hanging one (they all cheat)."""
    return float(np.interp(max(abs(f), abs(u)), (15, 80), (.96, 1.05 if g else 1.16)))


# ------------------------------------------------------------ drawing (Blender)
def segment(j, seg, q, coat, skin, g, x=0, y=0, a=0, hand='mitt', mir=0, back=0, cuff=None, ribs=0, st=1.0):
    """One piece pinned at x, y and turned to a (for the arm on side q)."""
    from look import B, P, dk, ell, joint, poly, smooth, turn_
    from puppets import stroke
    r = joint(j, (x, y, .002))
    r.scale = (st, st, 1)
    turn_(r, a * q)
    L, w, d = LEN[g][seg == 'f'], WD[g][seg != 'u'], dk(coat, .50)
    if seg == 'u':
        P(r, smooth((-w * .47, .0), (-w * .30, w * .36), (w * .30, w * .36), (w * .47, 0), (w * .48, -L * .6), (w * .40, -L - w * .30), (0, -L - w * .45), (-w * .40, -L - w * .30), (-w * .48, -L * .6)), coat)
        stroke(r, (q * w * .42, -L * .30), (q * w * .10, -L * .42), .02, .015, d)
    if seg == 'f':
        P(r, smooth((-w * .46, 0), (-w * .34, w * .34), (0, w * .46), (w * .34, w * .34), (w * .46, 0), (w * .47, -L * .55), (w * .56, -L), (0, -L - .01), (-w * .56, -L), (-w * .47, -L * .55)), coat)
        for s in (-1, 1):                                        # folds in the crook of the elbow
            stroke(r, (s * w * .44, .00), (s * w * .10, w * .06), s * -.02, .016, d), stroke(r, (s * w * .44, -w * .18), (s * w * .20, -w * .10), s * -.01, .013, d)
        if cuff:
            P(r, poly((-w * .58, -L + .055), (w * .58, -L + .055), (w * .60, -L - .035), (-w * .60, -L - .035)), cuff, .010)
        else:
            B(r, -w * .53, -L + .045, w * .53, -L + .058, d, 0)
        for i in range(5 if ribs else 0):
            B(r, -w * .42 + i * w * .20, -L - .025, -w * .405 + i * w * .20, -L + .048, dk(cuff or coat, .66), 0)
    if seg == 'h':
        t, l = (1 if mir else -1) * q, dk(skin, .50)
        k = 1.0 if g else .97
        F = lambda x_, y_, a_, b_=.052, c=.115: P(r, ell(x_ * k, y_ * k, b_ * k, c * k, a_), skin, .010)
        if hand == 'mitt':
            if not back:
                F(t * .125, -.12, t * 34, .050, .11)
            P(r, smooth((-.075 * k, .06), (-.15 * k, -.10), (-.145 * k, -.26), (-.02 * t * k, -.345), (.145 * k, -.26), (.15 * k, -.10), (.075 * k, .06)), skin)
            for i in (-1, 0, 1):
                stroke(r, (i * .062 * k, -.315 + abs(i) * .02), (i * .052 * k, -.215), .006, .014, l)
        elif hand == 'flat':                                     # the mitten with the thumb out, palm up
            F(t * .165, -.10, t * 52, .048, .125)
            P(r, smooth((-.075 * k, .06), (-.145 * k, -.09), (-.135 * k, -.28), (.0, -.375), (.135 * k, -.28), (.145 * k, -.09), (.075 * k, .06)), skin)
            for i in (-1, 0, 1):
                stroke(r, (i * .058 * k, -.345 + abs(i) * .025), (i * .050 * k, -.215), .006, .014, l)
            stroke(r, (t * .10 * k, -.05), (t * .02 * k, -.15), t * .02, .014, l)
        elif hand == 'open':                                     # five fingers
            F(t * .175, -.11, t * 56, .047, .115)
            for i, (a_, c) in enumerate(((-24, .100), (-8, .118), (8, .118), (24, .100))):
                F(np.sin(np.radians(a_)) * .27, -.02 - np.cos(np.radians(a_)) * .255, a_, .046, c)
            P(r, ell(0, -.115 * k, .140 * k, .145 * k), skin)
            if not back:
                stroke(r, (t * .10 * k, -.05), (t * .01 * k, -.16), t * .025, .014, l), stroke(r, (-.07 * k, -.15), (.07 * k, -.165), .012, .012, l)
        else:
            if hand == 'point':
                F(-t * .075, -.33, -t * 4, .050, .150)
            if hand == 'thumb':
                F(t * .15, -.17, t * 82, .052, .150)
            P(r, smooth((-.10 * k, .04), (-.155 * k, -.08), (-.150 * k, -.23), (0, -.275), (.150 * k, -.23), (.155 * k, -.08), (.10 * k, .04)), skin)
            for i in (-1, 0, 1):
                stroke(r, (i * .075 * k, -.255), (i * .070 * k, -.150), .008, .015, l)
            if hand != 'thumb' and not back:
                F(t * .075, -.105, t * 78, .043, .100)
    return r


def limb(b, q, x, y, arm, coat, skin, g, hand=None, cuff=None, ribs=0, back=0):
    """The whole arm at once, for crowds and model sheets."""
    u, f, w = bend(arm)
    st, (L1, L2) = stretch(u, f, g), LEN[g]
    o = dict(coat=coat, skin=skin, g=g, st=st)
    D = lambda a, l: (np.sin(np.radians(a)) * q * l * st, -np.cos(np.radians(a)) * l * st)
    e = np.add((x * q, y), D(u, L1))
    h = np.add(e, D(f, L2))
    segment(b, 'u', q, x=x * q, y=y, a=u, **o)
    segment(b, 'h', q, x=h[0], y=h[1], a=f + w, hand=hand or hand_for(f), mir=f > 40, back=back, **o)
    segment(b, 'f', q, x=e[0], y=e[1], a=f, cuff=cuff, ribs=ribs, **o)
