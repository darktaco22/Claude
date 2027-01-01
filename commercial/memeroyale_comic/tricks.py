# Acrobatics: a different trick for every jump (the user, 2027-01-01: "during the jumping scenes he could be doing different acrobats for each jump"). Read by film.py after games2.
# name: (somersaults ahead, turns about his own axis, cartwheels, extra height, legs in the air, arms in the air)
TRICK = dict(
    leap=(0, 0, 0, 0, 'run', 'wide'), front=(1, 0, 0, .35, 'tuck', 'tuck'), spin=(0, 1, 0, .1, 'pencil', 'up'), back=(-1, 0, 0, .45, 'tuck', 'wide'), star=(0, 0, 0, .3, 'star', 'star'), wheel=(0, 0, 1, .3, 'star', 'star'),
    double=(2, 0, 0, .75, 'tuck', 'tuck'), cork=(1, 1, 0, .55, 'pencil', 'tuck'), splits=(0, .5, 0, .35, 'splits', 'wide'), twist=(0, 2, 0, .35, 'pencil', 'up'), layout=(-1, 0, 0, .6, 'pencil', 'star'), sit=(0, 0, 0, .2, 'sit', 'proud'), side=(0, 0, -1, .4, 'tuck', 'wide'))
LEGS = dict(run=((-46, 0, 42), (34, 0, 30)), tuck=((-98, 8, 118), (-98, -8, 118)), pencil=((4, 2, 6), (4, -2, 6)), star=((-6, -48, 0), (-6, 48, 0)), splits=((-84, -6, 4), (70, 6, 4)), sit=((-88, -26, 104), (-88, 26, 104)))      # left, right: thigh ahead, thigh out, knee
ARMS = dict(wide=(.66, -.22, 1.16), up=(.20, -.12, 1.86), star=(.62, -.10, 1.62), tuck=(.30, -.46, .78), proud=(.20, -.44, 1.02))


class Tricks:
    """Gives an Act its jumps: [(takes off, lands, trick)]. Sets tilt, legs, arms; the height is for the caller to add: up(f)."""

    def __init__(s, a, J, arms=True, more=.0):
        s.a, s.J = a, J
        old = a.tilt
        a.tilt = lambda f: tuple(x + y for x, y in zip(old(f), s.turn(f)))
        for k, side in enumerate(('Left', 'Right')):
            a.mods.append((side + 'UpLeg', lambda f, k=k: s.leg(f, k)[:2] + (0,)))
            a.mods.append((side + 'Leg', lambda f, k=k: (s.leg(f, k)[2], 0, 0)))
        if arms:
            for side, x in (('Left', 1), ('Right', -1)):
                a.reach.append(dict(side=side, at=lambda f, x=x: s.arm(f, x), w=lambda f: .95 * s.env(f)[1]))

    def at(s, f):
        for t0, t1, k in s.J:
            if t0 <= f <= t1:
                return TRICK[k], (f - t0) / (t1 - t0)
        return None, 0

    def env(s, f):
        t, u = s.at(f)
        return t, (0.0 if t is None else Mo.ease(u / .24) * (1 - Mo.ease((u - .70) / .30)))

    def turn(s, f):
        t, u = s.at(f)
        if t is None:
            return (0, 0, 0)
        w = Mo.ease((u - .06) / .84)
        return (360 * t[0] * w, 360 * t[2] * w, 360 * t[1] * w)

    def up(s, f):
        t, u = s.at(f)
        return 0.0 if t is None else t[3] * 4 * u * (1 - u)

    def leg(s, f, k):
        t, e = s.env(f)
        if t is None:
            return (0, 0, 0)
        x, y, z = LEGS[t[4]][k]
        return (x * e, y * e, z * e)

    def arm(s, f, x):
        t, _ = s.env(f)
        q = ARMS[t[5] if t else 'wide']
        p = Vector((q[0] * x, q[1], q[2]))
        c = Vector((0, 0, s.a.R.hipz))
        p = c + Mo.euler(*s.a.tilt(f)) @ (p - c)
        return s.a.world(f) @ p

    def upside(s, f):
        """How far from upright he is, 0..1: the chick leaves the hat for that long."""
        t, e = s.env(f)
        return 0.0 if t is None or not (t[0] or t[2]) else e


def birdie(C, a, T, f, hop=0.0):
    """The chick on his hat; when he goes head over heels it flutters up, waits above him and comes down on the hat again."""
    w = T.upside(f)
    p = perch(C, a, f, 0, hop)
    if w > 0:
        q = a.joint('Hips', f) + Vector((0, 0, 1.25 + .06 * math.sin(f * 2.2)))
        C.g.sleep(True)
        C.g.place(Vector(p).lerp(q, w), a.to(f) + 12 * math.sin(f * .9), -8, 9 * math.sin(f * 2.2))
        C.g.sleep(False)
