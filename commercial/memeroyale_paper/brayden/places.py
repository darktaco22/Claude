"""Paper sets for scenes 2-9. Every function draws one plate; names ending in _f lie in front of the puppets. The three headquarters follow PLACES.md (real photographs, looked at, never traced).
Feet of the small ones stand around y -3.35, the wide camera sees about 14.2 x 8 around (0, -.15)."""
from look import B, P, T, dk, ell, joint, np, poly, rbox, smooth, torn
from people import CROWD, WHO, person
from puppets import puppet
from rooms import box_, screen, tone
BASE = lambda z=-6: joint(None, (0, 0, z))


def grid(j, rows, F, cx=0, w=.78, x0=-9, x1=9, seed=4, chk=1.06, side=11.0, lines=.305):
    """A floor of single tiles running away from you."""
    g = np.random.default_rng(seed)
    P(j, poly((-side, rows[0]), (side, rows[0]), (side + 3, -9), (-side - 3, -9)), tone(F, .72), .012)
    for a, b in zip(rows, rows[1:]):
        ka, kb = 1 + (rows[0] - a) * lines, 1 + (rows[0] - b) * lines
        for i in range(-14, 14):
            xa, xb, xc, xd = cx + (i * w + .02) * ka, cx + (i * w + w) * ka, cx + (i * w + w) * kb, cx + (i * w + .02) * kb
            if min(xa, xd) < side and max(xb, xc) > -side:
                P(j, poly((xa, a), (xb, a), (xc, b + .025), (xd, b + .025)), tone(F, (1.0 if (i + rows.index(a)) % 2 else chk) * float(g.uniform(.975, 1.025))), .010)


def sheets(j, W, y0, y1, cuts=(-13, -5.1, -.4, 4.6, 13)):
    """A wall is several sheets, never quite the same batch."""
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        P(j, poly((a - .1, y0), (b + .12, y0), (b + .15, y1), (a - .13, y1)), tone(W, (1.0, .965, 1.03, .985)[i % 4]), .020)


ROWS = [-.93, -1.32, -1.86, -2.62, -3.68, -5.2, -7.4]


def cloud(j, x, y, k, c='f8fbfb'):
    P(j, smooth((x - k, y), (x - .55 * k, y + .32 * k), (x - .1 * k, y + .30 * k), (x + .2 * k, y + .52 * k), (x + .7 * k, y + .25 * k), (x + 1.2 * k, y), (x, y - .05)), c, .010)


def tree(j, x, y, k=1.0, c='6f9a3a', trunk='7a5a3a'):
    P(j, poly((x - .09 * k, y), (x + .09 * k, y), (x + .06 * k, y + .9 * k), (x - .06 * k, y + .9 * k)), trunk)
    for a, b, r, q in ((-.34, .95, .42, .9), (.34, 1.0, .40, 1.08), (0, 1.35, .50, 1.0)):
        P(j, smooth(*[(x + (a + r * (1 + .10 * (i % 2)) * np.cos(t)) * k, y + (b + r * .85 * np.sin(t)) * k) for i, t in enumerate(np.linspace(0, 2 * np.pi, 9, endpoint=False))]), tone(c, q))


def sticker(j, x, y, k=1.0, c='f4f4f0', a=0):
    """Ternus' and Cook's fruit: a round fruit with a bite and a leaf, cut by hand (nobody's traced logo)."""
    q = joint(j, (x, y, 0))
    q.rotation_euler[2] = np.radians(a)
    o = [(np.cos(t) * .46 * k, np.sin(t) * .48 * k) for t in np.linspace(np.radians(38), np.radians(322), 20)]
    bite = [(.42 * k + .26 * k * np.cos(t), .03 * k + .24 * k * np.sin(t)) for t in np.linspace(np.radians(245), np.radians(115), 8)]
    P(q, np.array(o + bite), c, .012)
    P(q, smooth((.0, .52 * k), (.10 * k, .74 * k), (.30 * k, .80 * k), (.22 * k, .58 * k)), c, .010)


# ================================================================ 2, 4, 8: the hospital
def hospital_out():
    j = BASE()
    B(j, -13, -9, 13, 9, '8fd4ec', 0)
    for q in ((-5.4, 3.0, 1.1), (4.2, 3.3, 1.3), (.6, 3.6, .7)):
        cloud(j, *q)
    torn(j, -13, 13, .2, -3, '6f9ab0', .16, 2)
    torn(j, -13, 13, -.9, -3, '5fae48', .08, 5)
    B(j, -5.4, -2.0, 5.4, 2.2, 'ddd3bd', .030)
    B(j, -1.9, -2.0, 1.9, 3.2, 'e9e1cd', .030)
    B(j, -5.6, 2.2, -1.9, 2.42, 'b9ad92')
    B(j, 1.9, 2.2, 5.6, 2.42, 'b9ad92')
    B(j, -2.1, 3.2, 2.1, 3.42, 'b9ad92')
    for x in (-5.05, -3.95, -2.85, 2.15, 3.25, 4.35):
        for y in (-.95, .15, 1.25):
            B(j, x, y, x + .72, y + .74, '6fa8bc', .012)
            B(j, x + .34, y, x + .38, y + .74, 'e9e1cd', 0)
            if (int(x * 10) + int(y * 10)) % 3 == 0:
                P(j, poly((x, y + .74), (x + .72, y + .74), (x + .72, y + .40), (x, y + .52)), 'f2e6b8', .004)
    P(j, poly((-.18, 2.1), (.18, 2.1), (.18, 2.44), (.52, 2.44), (.52, 2.78), (.18, 2.78), (.18, 3.1), (-.18, 3.1), (-.18, 2.78), (-.52, 2.78), (-.52, 2.44), (-.18, 2.44)), 'd0342c')
    B(j, -5.2, 2.55, -2.2, 3.05, 'd0342c') if 0 else None
    B(j, -4.6, .92 + .9, 4.6, 1.98 - .9, '2c6a8a', .028)
    T(j, "ST. INVOICE HOSPITAL", 0, 1.45, .56, 'f6f2dc')
    B(j, -1.2, -2.0, 1.2, .55, '4a5a64')
    for a in (-1.1, .04):
        B(j, a, -1.95, a + 1.06, .42, '9fd0de', .008)
    T(j, 'EMERGENCY', 0, .72, .30, 'd0342c')
    B(j, -13, -2.7, 13, -1.95, 'c8c6bc', .024)
    torn(j, -13, 13, -2.6, -9, '5a5c62', .03, 8)
    for i in range(-5, 6):
        B(j, i * 2.4, -3.45, i * 2.4 + 1.2, -3.30, 'e8d880', .012)
    P(j, poly((5.9, -2.3), (6.02, -2.3), (6.02, .2), (5.9, .2)), '7c8288')
    B(j, 5.0, -.45, 6.95, .75, '2c5a9a', .024)
    T(j, 'PARKING', 5.97, .42, .38, 'ffffff')
    T(j, '$45 / BREATH', 5.97, -.06, .30, 'f6d83c')
    q = joint(None, (-4.6, -3.55, -3))                            # the ambulance
    P(q, poly((-1.7, .32), (-1.7, 1.75), (.75, 1.75), (.75, 1.55), (1.30, 1.50), (1.72, .95), (1.80, .32)), 'f2f0ea')
    B(q, -1.7, .78, 1.78, .98, 'd0342c', .006)
    P(q, poly((.86, .98), (.86, 1.42), (1.24, 1.38), (1.54, .98)), '8fc4d6', .008)
    B(q, -.1, 1.75, .3, 1.90, '3a78c8', .010)
    T(q, 'AMBULANCE', -.55, 1.50, .30, 'd0342c')
    T(q, 'RETURNS ONLY', -.55, 1.16, .22, '4a4a50')
    for x in (-1.05, 1.15):
        P(q, ell(x, .30, .34, .34), '1c1c20')
        P(q, ell(x, .30, .15, .15), 'a8acb0', .006)
    return j


def reception():
    j = BASE()
    sheets(j, 'a9c4b4', -1.0, 9)
    B(j, -13, -.95, 13, -.35, '7fa08c', .012)
    B(j, -13, -.35, 13, -.25, 'e8e4d4', .006)
    P(j, poly((-13, 9), (-13, 3.55), (13, 3.55), (13, 9)), 'dfe2da', .024)
    for x in (-5, -.4, 4.4):
        P(j, poly((x - 1.1, 4.3), (x + 1.1, 4.3), (x + .85, 3.85), (x - .85, 3.85)), 'fbfbee', .010)
    grid(j, ROWS, 'cfcab4', chk=.93)
    B(j, 1.0, 1.25, 5.6, 2.35, 'f4efe0', .024)                    # what hangs behind the nurse
    T(j, 'PLEASE TAKE A NUMBER', 3.3, 2.02, .40, '2c6a8a')
    T(j, 'AND A LOAN', 3.3, 1.55, .40, 'd0342c')
    B(j, -6.6, .0, -4.9, 2.6, 'f2ead6', .022)
    T(j, 'HOW BAD', -5.75, 2.25, .32, '3a3f55')
    T(j, 'IS IT?', -5.75, 1.92, .32, '3a3f55')
    for i, c in enumerate(('6ab04a', 'e8c83c', 'e8892c', 'd0342c')):
        P(j, ell(-5.75, 1.52 - i * .40, .17, .17), c, .008)
        for s in (-1, 1):
            P(j, ell(-5.75 + s * .06, 1.55 - i * .40, .02, .03), '2a2020', 0)
        B(j, -5.82, 1.44 - i * .40, -5.68, 1.46 - i * .40, '2a2020', 0)
    P(j, ell(-.9, 2.45, .46, .46), 'f6f4ec', .024)
    B(j, -.92, 2.43, -.88, 2.78, '2a2a2e', 0)
    B(j, -.92, 2.43, -.66, 2.47, '2a2a2e', 0)
    B(j, -3.9, -.95, -2.1, 2.35, '8a7a60', .024)                  # double doors
    for a in (-3.8, -2.96):
        B(j, a, -.95, a + .76, 2.22, 'c8b48a', .010)
        B(j, a + .20, .7, a + .56, 1.8, '8fc4d6', .006)
    P(j, poly((6.3, -2.6), (7.2, -2.6), (7.1, -1.85), (6.4, -1.85)), 'b0623c')
    for a in range(-60, 61, 24):
        P(j, smooth((6.75, -1.85), (6.75 + a * .008 - .1, -1.1), (6.75 + a * .016, -.45 - abs(a) * .006), (6.75 + a * .010 + .1, -1.2)), ('4a8a3c', '5a9a48')[a % 48 == 0], .012)
    return j


def reception_f():
    j = BASE(4)
    P(j, poly((.9, -1.60), (6.9, -1.60), (7.1, -1.98), (.7, -1.98)), 'ece6d2', .026)
    B(j, .8, -4.3, 7.0, -1.98, 'b98a58', .030)
    for x in (1.0, 3.05, 5.1):
        B(j, x, -4.1, x + 1.85, -2.2, 'c99a68', .010)
    T(j, 'WE CARE*', 3.95, -2.95, .74, 'f6f2dc')
    T(j, '*FEES MAY APPLY', 3.95, -3.62, .24, 'f0dcb8')
    B(j, 5.35, -1.75, 6.55, -.75, '3a3e46', .024, .05)            # her screen, from behind
    B(j, 5.85, -1.85, 6.05, -1.7, '3a3e46')
    P(j, ell(1.75, -1.72, .20, .07), 'c8ccd0')
    P(j, smooth((1.57, -1.70), (1.60, -1.50), (1.75, -1.42), (1.90, -1.50), (1.93, -1.70)), 'e8c84c')
    for i in range(3):
        B(j, 2.3 + .03 * i, -1.76 + i * .06, 3.0 + .03 * i, -1.71 + i * .06, 'f2f0e6', .006)
    return j


def ward(later=0, bare=0):
    """Room 204: Brayden's bed left of the middle, Grandma's right, her machine beside it."""
    j = BASE()
    sheets(j, '9caa90', -1.0, 9, (-13, -4.2, .8, 5.6, 13))
    B(j, -13, -.95, 13, .10, '74866e', .012)
    B(j, -13, .10, 13, .22, 'dcdccc', .008)
    P(j, poly((-13, 9), (-13, 3.65), (13, 3.65), (13, 9)), 'dfe2da', .024)
    for x in (-5, 0, 5):
        P(j, poly((x - 1.1, 4.4), (x + 1.1, 4.4), (x + .85, 3.95), (x - .85, 3.95)), 'fbfbee', .010)
    grid(j, ROWS, '7f8aa6', chk=1.05)
    B(j, -4.6, .75, -1.9, 3.15, 'f0ecdc', .026)                    # window
    B(j, -4.44, .9, -2.06, 3.0, '8fd4ec', .006)
    cloud(j, -3.5, 2.3, .5)
    torn(j, -4.44, -2.06, 1.25, .9, '5fae48', .05, 3)
    B(j, -3.28, .9, -3.22, 3.0, 'f0ecdc', .006)
    if not bare:
        for x0, x1 in ((-5.0, -4.3), (-2.2, -1.5)):                 # its curtains
            P(j, poly((x0, 3.3), (x1, 3.3), (x1 - .05, .55), (x0 + .04, .50)), 'c98a60')
        B(j, -5.2, 3.24, -1.3, 3.36, '8a6a44')
        B(j, -.95, 1.75, 1.0, 3.1, 'fbf7e6', .020)                  # what hangs over everybody
        T(j, 'ASK ABOUT OUR', .03, 2.72, .24, '2c6a8a'), T(j, 'PAYMENT PLAN', .03, 2.40, .30, 'd0342c'), T(j, '(IT IS ALL OF IT)', .03, 2.02, .16, '3a3f55')
    else:                                                          # what hung here left a lighter patch and two nails
        for x0, y0, x1, y1 in ((-.95, 1.75, 1.0, 3.1), (-7.95, -.9, -5.65, 2.75), (-4.95, -.9, -1.2, -.05)):
            B(j, x0, y0, x1, y1, 'aab8a0', 0)
        for x in (-.7, .75, -5.1, -1.4):
            P(j, ell(x, 3.2 if x in (-5.1, -1.4) else 2.98, .035, .035), '4a5048', .004)
    for x in (1.35, 5.75):                                         # sockets, gas and other things that cost money
        B(j, x, 1.0, x + 1.5, 1.34, 'eeeadb', .014)
        for i in range(3):
            P(j, ell(x + .28 + i * .46, 1.17, .09, .09), ('4a90c0', 'e0b83c', 'd0342c')[i], .006)
    P(j, poly((3.62, 4.1), (5.05, 4.1), (4.9, -.55), (3.75, -.60)), '2f6e54', .022)   # the curtain between the beds
    for i in range(5):
        B(j, 3.80 + i * .25, -.45, 3.84 + i * .25, 4.0, '1f4c3a', 0)
    if later:
        B(j, 2.0, 2.2, 3.4, 3.2, 'f6e27a', .020)
        T(j, 'BALANCE DUE', 2.7, 2.93, .20, 'd0342c')
        T(j, 'LOTS', 2.7, 2.52, .42, '3a3f55')
    q = joint(j, (8.05, 0, .5))                                    # Grandma's machine
    B(q, -.10, -2.5, .10, .2, '7c8288')
    P(q, poly((-.7, -2.7), (.7, -2.7), (.45, -2.42), (-.45, -2.42)), '5a6066')
    B(q, -.92, .15, .92, 1.75, 'd6dad6', .028, .08)
    B(q, -.78, .52, .78, 1.62, '14251e', .008)
    for i, c in enumerate(('d0342c', 'e0b83c', '4aa850')):
        P(q, ell(-.5 + i * .34, .33, .09, .09), c, .008)
    return j


ECG = (7.27, .52, 8.83, 1.62)


def ecg(n=0, flat=0, big=0, batt=0):
    """What is on the machine; n = how far the dot has got (0-7)."""
    j = BASE(3)
    x0, y0, x1, y1 = ECG
    B(j, x0, y0, x1, y1, '14251e', 0)
    for i in range(1, 6):
        B(j, x0 + i * (x1 - x0) / 6 - .003, y0, x0 + i * (x1 - x0) / 6 + .003, y1, '1f3a2e', 0)
    for i in range(1, 4):
        B(j, x0, y0 + i * (y1 - y0) / 4 - .003, x1, y0 + i * (y1 - y0) / 4 + .003, '1f3a2e', 0)
    c, m = '5cf08a', (y0 + y1) / 2 - .06
    w = x1 - x0 - .16
    pts = [(0, 0)]
    if flat:
        pts += [(1, 0)]
    else:
        for b in (.18, .62):
            pts += [(b, 0), (b + .04, .07), (b + .07, -.05), (b + .10, .36), (b + .14, -.16), (b + .17, 0)]
        pts += [(1, 0)]
        lim = (n + 1) / 8
        pts = [p for p in pts if p[0] <= lim] + [(lim, 0)]
    q = [(x0 + .08 + u * w, m + v) for u, v in pts]
    for (a, b), (c_, d) in zip(q, q[1:]):
        t = np.array([-(d - b), c_ - a], float)
        t = t / (np.hypot(*t) + 1e-9) * .014
        P(j, np.array([(a + t[0], b + t[1]), (c_ + t[0], d + t[1]), (c_ - t[0], d - t[1]), (a - t[0], b - t[1])]), c, 0)
    T(j, '0' if flat else '41', x1 - .20, y1 - .20, .26, 'ff5a4a' if flat else c)
    if batt:                                                       # somebody needed the charger
        B(j, x0 + .08, y1 - .30, x0 + .50, y1 - .10, 'ff5a4a', 0), B(j, x0 + .10, y1 - .28, x0 + .48, y1 - .12, '14251e', 0), B(j, x0 + .50, y1 - .24, x0 + .54, y1 - .16, 'ff5a4a', 0), B(j, x0 + .12, y1 - .26, x0 + .17, y1 - .14, 'ff5a4a', 0)
        T(j, f'{batt}%', x0 + .76, y1 - .20, .22, 'ff5a4a')
    return j


def bed_b(c='e8e4d8'):
    """Headboard and pillow, behind whoever lies there. The bed stands around 0, 0 = where the patient's puppet stands."""
    j = BASE(1)
    B(j, -1.47, -.35, 1.70, 2.62, '77848e', .028, .16)
    B(j, -1.55, -.35, 1.55, 2.55, '9aa8b0', .010, .16)
    B(j, -1.38, -.20, 1.38, 2.38, 'b8c4ca', .010, .12)
    P(j, smooth((-1.25, .75), (-1.30, 1.75), (-.9, 2.15), (.9, 2.15), (1.30, 1.75), (1.25, .75), (0, .55)), 'f6f4ec', .022)
    return j


def bed_f(c='7ab0d8', n=0):
    """Blanket, turned-down sheet, foot board and wheels, in front of the patient."""
    j = BASE(4)
    P(j, smooth((-1.30, .80), (-1.62, -.4), (-1.80, -1.25), (1.80, -1.25), (1.62, -.4), (1.30, .80), (.6, .92), (0, .80), (-.6, .92)), c, .030)
    P(j, smooth((-1.33, .98), (-1.42, .62), (0, .50), (1.42, .62), (1.33, .98), (.6, 1.04), (0, .93), (-.6, 1.04)), 'f6f4ec', .018)
    for x, y in ((-.9, .1), (.2, .25), (.95, -.1), (-.35, -.45), (.55, -.65), (-1.15, -.75)):
        if n == 0:
            P(j, ell(x, y, .13, .11), 'f0d860', .008)
        else:
            B(j, x - .10, y - .10, x + .10, y + .10, 'e6dcea', .008)
    B(j, -1.95, -1.75, 1.95, -.85, 'a8b6be', .030, .10)
    B(j, -1.80, -1.62, 1.80, -.98, 'c4d0d6', .010, .08)
    B(j, -.55, -1.52, .55, -1.08, 'f6f4ec', .014)
    for i in range(3):
        B(j, -.45, -1.22 - i * .10, .38 - .2 * (i % 2), -1.19 - i * .10, '8a8a8a', 0)
    for s in (-1, 1):
        P(j, ell(s * 1.6, -1.88, .17, .17), '2a2a2e')
    return j


def chair(apple=1):
    """Where Dad sat."""
    j = BASE(1)
    for x in (-.62, .50):
        B(j, x, -.05, x + .12, 1.1, '7a5a3a')
    P(j, poly((-.72, .95), (.72, .95), (.62, 1.22), (-.62, 1.22)), '9a7248')
    P(j, poly((-.62, 1.22), (.62, 1.22), (.66, 2.75), (-.66, 2.75)), '9a7248', .026)
    B(j, -.50, 1.40, .50, 2.60, 'b8905c', .010)
    if apple:
        sticker(j, 0, 1.95, .80, a=-9)
    return j


def ward_door():
    """The other side of the room: the door, where everybody comes in."""
    j = BASE()
    sheets(j, '9caa90', -1.0, 9, (-13, -6.0, -.8, 3.8, 13))
    B(j, -13, -.95, 13, .10, '74866e', .012)
    B(j, -13, .10, 13, .22, 'dcdccc', .008)
    P(j, poly((-13, 9), (-13, 3.65), (13, 3.65), (13, 9)), 'dfe2da', .024)
    grid(j, ROWS, '7f8aa6', chk=1.05, seed=9)
    B(j, 2.6, -.95, 5.4, 3.05, '8a9a9c', .026)
    B(j, 2.78, -.95, 5.22, 2.9, 'd9e0d6', .008)                   # corridor
    P(j, poly((2.78, -.95), (5.22, -.95), (4.6, -.25), (3.3, -.25)), 'a8a690', .006)
    B(j, 3.3, -.25, 4.6, 2.4, 'c8d2ca', .008)
    T(j, 'CASHIER', 3.95, 1.75, .28, 'd0342c')
    P(j, poly((3.55, 1.35), (4.15, 1.35), (4.15, 1.45), (4.4, 1.30), (4.15, 1.15), (4.15, 1.25), (3.55, 1.25)), 'd0342c', .006)
    P(j, poly((5.22, -.95), (6.35, -1.6), (6.35, 3.4), (5.22, 2.9)), 'b98a58', .028)
    P(j, poly((5.45, 1.0), (6.05, .95), (6.05, 2.6), (5.45, 2.4)), '9fd0de', .008)
    B(j, 1.55, 1.1, 2.3, 1.75, 'f6f4ec', .016)
    T(j, '204', 1.92, 1.42, .40, '2c6a8a')
    B(j, -.6, .8, .1, 1.7, 'eceff0', .020, .06)                    # soap
    B(j, -.45, .62, -.05, .82, '6aa0c0', .008)
    T(j, 'SOAP $9', -.25, 1.35, .18, 'd0342c')
    B(j, -6.2, .9, -3.4, 3.0, 'c8a468', .026)                      # a painting of a clown who means well
    B(j, -6.02, 1.08, -3.58, 2.82, 'f0e2c4', .008)
    P(j, ell(-4.8, 1.92, .52, .56), 'fbf4ea', .012)
    for s in (-1, 1):
        P(j, ell(-4.8 + s * .60, 2.15, .28, .30), 'e0602c', .012)
        P(j, ell(-4.8 + s * .19, 2.05, .07, .10), '2a2430', 0)
        P(j, poly((-4.8 + s * .19 - .05, 1.92), (-4.8 + s * .19 + .05, 1.92), (-4.8 + s * .19, 1.74)), '4a90c0', 0)
    P(j, ell(-4.8, 1.88, .11, .11), 'd0342c', .008)
    P(j, smooth((-5.05, 1.68), (-4.8, 1.60), (-4.55, 1.68), (-4.8, 1.50)), 'd0342c', .006)
    T(j, 'GET WELL OR ELSE', -4.8, 1.22, .20, '3a3f55')
    for x, k in ((-2.4, 1.0), (-1.75, 1.15)):                       # drip stands
        B(j, x - .03, -2.2, x + .03, 1.5 * k, '9aa2aa')
        P(j, poly((x - .4, -2.3), (x + .4, -2.3), (x, -2.1)), '7c8288')
        B(j, x - .26, .75 * k, x + .16, 1.42 * k, 'cfe6ea', .010, .06)
    return j


# ================================================================ 3: Apple Park, Cupertino
def apple_out():
    """The Ring behind, the theater in front: a silver disc lying on nothing but glass."""
    j = BASE()
    B(j, -13, -9, 13, 9, '9fd8f0', 0)
    for q in ((-5.6, 3.4, 1.0), (5.0, 3.0, 1.3)):
        cloud(j, *q)
    torn(j, -13, 13, 1.55, -3, 'b9a874', .22, 4)                   # dry hills
    torn(j, -13, 13, 1.05, -3, 'a89a62', .16, 9)
    for i in range(23):
        tree(j, -9.4 + i * .84, .18 + .22 * np.sin(i * 1.7), .52, ('7a9a3c', '94a848', '5f8a3a')[i % 3])
    # the ring: four floors of glass between long white fins
    U = np.linspace(-1, 1, 41)
    for f in range(4):
        y = .10 + f * .40 - 1.0
        up = [(9.6 * u, y + .27 + .60 * (1 - u * u) * .35) for u in U]
        dn = [(9.6 * u, y + .60 * (1 - u * u) * .35 - .04) for u in U[::-1]]
        P(j, np.array(up + dn), ('5f8f9c', '6b9ca8')[f % 2], .012)
        lid = [(9.8 * u, y + .40 + .60 * (1 - u * u) * .35) for u in U]
        lo = [(9.8 * u, y + .25 + .60 * (1 - u * u) * .35) for u in U[::-1]]
        P(j, np.array(lid + lo), 'f4f4f0', .022)
        for x in np.arange(-9, 9.2, .62):
            B(j, x, y + .22 * (1 - (x / 9.6) ** 2), x + .03, y + .24 + .21 * (1 - (x / 9.6) ** 2), 'e8eef0', 0)
    torn(j, -13, 13, -1.02, -9, '7fae48', .09, 6)
    P(j, smooth((-13, -3.2), (-6, -2.5), (0, -2.35), (6, -2.5), (13, -3.2), (13, -9), (-13, -9)), 'e4ded0', .020)
    for x, y, k in ((-7.4, -2.6, 1.5), (-5.9, -2.2, 1.0), (7.2, -2.6, 1.6), (5.7, -2.1, 1.05)):
        tree(j, x, y, k, '8aa83c')
    P(j, ell(0, -2.35, 4.2, .42), 'c9c2b2', .016)                  # the theater
    P(j, poly((-3.75, -2.2), (3.75, -2.2), (3.75, -1.12), (-3.75, -1.12)), 'a6d4de', .014)
    for x in np.arange(-3.75, 3.8, .42):
        B(j, x, -2.2, x + .025, -1.12, 'e6f2f4', 0)
    for x, c in ((-1.2, '3a3f55'), (.4, 'a04a3a'), (1.7, '3a3f55')):   # people, for scale
        B(j, x, -2.2, x + .10, -1.86, c, .004)
        P(j, ell(x + .05, -1.80, .055, .06), 'e8c2a0', 0)
    P(j, ell(0, -1.02, 4.5, .27), 'b9c2c8', .030)
    P(j, ell(0, -.95, 4.5, .24), 'e2e8ea', .012)
    P(j, ell(0, -.90, 2.6, .10), 'f4f6f6', 0)
    B(j, -3.0, -3.65, 3.0, -2.95, 'fbfaf4', .030)
    T(j, 'APPLE PARK', 0, -3.30, .52, '3a3a40')
    T(j, 'VISITORS $30', 5.6, -3.55, .32, '6a6a70')
    return j


def hall_people(j, seats, pose, back):
    """Rows of the crowd. pose 0: sitting, 1: gasping, 2 and 3: going mad."""
    n = 0
    for r, (y, k, xs) in enumerate(seats):
        for i, x in enumerate(xs):
            w = CROWD[(i * 3 + r * 5) % len(CROWD)]
            up = pose >= 2
            q = dict(arms=(150 if (i + pose) % 2 else 118, 150 if (i + r + pose) % 2 else 122) if up else (12, 12) if pose == 0 or i % 3 else (130, 130), m=('shut', 'oh', 'yell', 'yell')[pose], emo=('calm', 'shock', 'happy', 'happy')[pose],
                     tilt=((i * 7 + r) % 5 - 2) * (3 if up else 1.5) * (1 if pose != 3 else -1), rot=((i % 2) * 6 - 3) * (1 if pose == 2 else -1) if up else 0)
            person(w, x, y + (.35 * ((i + pose) % 2) if up else 0), view='back' if back else 'front', k=k, z=2 + n * .15, **q)
            n += 1


def keynote(screen_=0):
    """The dark hall: a wide black stage under a screen as big as a church."""
    j = BASE()
    B(j, -13, -9, 13, 9, '1d1f2a', 0)
    for i, x in enumerate((-9, -6.6, 6.6, 9)):
        B(j, x - 1.1, -9, x + 1.1, 9, ('252836', '2a2d3c')[i % 2], .020)
    B(j, -5.7, -.55, 5.7, 3.75, '0f1118', .030, .08)
    B(j, -5.5, -.38, 5.5, 3.58, ('3f6fd0', 'f2efe6', '1d1f2a')[screen_], .008)
    if screen_ == 0:
        for i, c in enumerate(('5a86e0', '7aa0ec', '9abcf4')):
            P(j, ell(0, 1.4, 4.6 - i * 1.25, 1.9 - i * .52), c, .012)
        sticker(j, 0, 1.45, 1.55)
    if screen_ == 1:                                                # his hand, thirty feet high, holding nothing
        s = 'eabf98'
        P(j, poly((-1.1, -.38), (1.0, -.38), (.95, .55), (-.95, .55)), '2f6ec0', .020)
        P(j, smooth((-.80, .5), (-1.02, 1.3), (-.82, 1.95), (.70, 1.95), (.95, 1.3), (.80, .5)), s, .020)
        for x, h, a in ((-.62, 1.10, 6), (-.20, 1.28, 2), (.22, 1.20, -3), (.60, .92, -8)):
            q = joint(j, (x, 1.85, 0))
            q.rotation_euler[2] = np.radians(a)
            P(q, smooth((-.19, -.2), (-.19, h - .1), (0, h + .10), (.19, h - .1), (.19, -.2)), s, .016)
        q = joint(j, (-.85, 1.0, 0))
        q.rotation_euler[2] = np.radians(52)
        P(q, smooth((-.21, -.1), (-.20, .8), (0, 1.0), (.20, .8), (.21, -.1)), s, .016)
        for x in (-4.2, 3.0):
            T(j, 'NEW', x + .5, 2.9, .5, '8a8a90')
        T(j, 'iPHONE AIR AIR', 3.35, .35, .52, '3a3a40')
        T(j, '0.0 mm', 3.35, -.02, .30, '8a8a90')
    if screen_ == 2:
        T(j, '$2,000', 0, 1.75, 2.0, 'f6f4ec')
        T(j, 'CHARGER NOT INCLUDED. PHONE NOT INCLUDED.', 0, .25, .30, '9a9ca6')
    for x in (-4.4, 0, 4.4):                                        # lamps and their light
        P(j, poly((x - .16, 4.6), (x + .16, 4.6), (x + .24, 4.2), (x - .24, 4.2)), '3a3e4c')
    P(j, poly((-13, -.95), (13, -.95), (13, -9), (-13, -9)), '15161f', .026)
    P(j, ell(0, -1.95, 5.2, .62), '2f3346', .010)
    P(j, ell(0, -1.95, 3.6, .42), '454b66', .008)
    B(j, -13, -2.95, 13, -2.78, '3a3e50', .012)
    return j


def crowd_b(pose=0):
    """The front rows from behind."""
    j = BASE(4)
    hall_people(j, [(-7.35, 1.05, np.arange(-8.4, 8.6, 1.75)), (-8.35, 1.3, np.arange(-7.6, 8.4, 2.15))], pose, 1)
    for x in np.arange(-9.2, 9.6, 1.9):
        B(j, x - .80, -9, x + .80, -4.75 - (0 if pose < 2 else .5), 'b88a5a', .028, .2)
    return j


def seats(pose=0):
    """The same hall the other way: tan leather seats and everybody in them."""
    j = BASE()
    B(j, -13, -9, 13, 9, '20222e', 0)
    for i in range(7):
        P(j, poly((-13, 5.2 - i * .1), (13, 5.2 - i * .1), (13, 5.0 - i * .1), (-13, 5.0 - i * .1)), ('282b3a', '232633')[i % 2], .010)
    B(j, -13, 2.9, 13, 3.6, '2c3042', .016)
    B(j, -1.4, 3.05, 1.4, 5.2, '14151d', .020)
    n = 0
    for r, (y, k) in enumerate(((-1.10, .56), (-2.55, .74), (-4.45, .98))):
        B(j, -13, y - 1.6, 13, y + 1.25 * k, ('2a2d3c', '252836', '20222e')[r], .012)
        xs = np.arange(-9.6 + (r % 2) * 1.0 * k, 9.8, 2.12 * k)
        q = joint(None, (0, 0, -5 + r * 3))
        for x in xs:
            B(q, x - .92 * k, y - .4, x + .92 * k, y + 2.35 * k, 'a87a4c', .024, .22 * k)
            B(q, x - .78 * k, y - .3, x + .78 * k, y + 2.2 * k, 'c0905c', .010, .18 * k)
        for i, x in enumerate(xs):
            up = pose >= 2
            w = CROWD[(i * 3 + r * 5) % len(CROWD)]
            person(w, x, y - (.95 if not up else .55 - .22 * ((i + pose) % 2)) * k, k=k, z=-4.5 + r * 3 + i * .15, m=('shut', 'oh', 'yell', 'yell')[pose] if pose != 0 or i % 4 else 'o', emo=('happy', 'shock', 'happy', 'happy')[pose],
                   arms=(14, 14) if pose == 0 else ((118, 118) if i % 3 == 0 else (10, 10)) if pose == 1 else (((150, 112), (112, 150))[(i + pose) % 2]), tilt=((i * 7 + r * 3 + pose * 5) % 7 - 3) * (1.2 if not up else 3), cry=1 if up and i % 3 == 1 else None)
    return j


def white_office():
    """Later. The same emptiness as the lobby of the theater: a round ringed ceiling, white floor, a strip of glass, one desk."""
    j = BASE()
    B(j, -17, -12, 17, 12, 'f2f1ec', 0)
    P(j, ell(0, 6.6, 17, 4.6), 'e4e3dc', .030)
    for i, (rx, ry) in enumerate(((13.2, 3.5), (9.4, 2.45), (5.6, 1.4), (2.2, .52))):
        P(j, (ell(0, 6.9, rx, ry), ell(0, 6.9, rx - .28, ry - .10)), 'bdbcb4', .012)
        for a in np.arange(10, 360, 360 / (30 - i * 6)):
            x, y = rx * .985 * np.cos(np.radians(a)), 6.9 + ry * .975 * np.sin(np.radians(a))
            P(j, ell(x, y, .10, .05), 'fffdf0', 0)
    U = np.linspace(-1, 1, 25)
    top, bot = [(16 * u, 2.3 + .8 * u * u) for u in U], [(16 * u, .15 - .55 * u * u) for u in U[::-1]]
    P(j, np.array(top + bot), 'bfe0ea', .016)                       # all glass, trees behind it
    for i in range(24):
        x = -15.6 + i * 1.36
        tree(j, x, .10 - .5 * (x / 16) ** 2, .95 + .25 * ((i * 7) % 3) / 2, ('8aa84a', 'a2b458', '6f9440')[i % 3])
    P(j, np.array([(16 * u, .22 - .55 * u * u) for u in U] + [(16 * u, .02 - .55 * u * u) for u in U[::-1]]), 'f8f7f2', .012)
    for i in range(17):
        x = -15.2 + i * 1.9
        B(j, x, .1 - .55 * (x / 16) ** 2, x + .05, 2.3 + .8 * (x / 16) ** 2, 'f4f6f6', .006)
    P(j, np.array([(16.5 * u, .05 - .55 * u * u) for u in U] + [(17, -12), (-17, -12)]), 'f6f5f0', .014)
    for y, w in ((-1.2, .02), (-2.5, .025), (-4.3, .03), (-6.8, .035)):
        B(j, -17, y - w, 17, y, 'e2e1da', 0)
    for i in range(-8, 9):
        P(j, poly((i * 1.4 - .01, -.1), (i * 1.4 + .01, -.1), (i * 3.6 + .03, -12), (i * 3.6 - .03, -12)), 'e2e1da', 0)
    P(j, ell(4.6, -3.55, 3.3, .42), 'e2e1da', 0)
    return j


def desk_f():
    """The desk. There is nothing else."""
    j = BASE(1)
    P(j, poly((5.7, -1.55), (8.6, -1.55), (8.9, -1.92), (5.5, -1.92)), 'fbfaf6', .030)
    B(j, 5.5, -2.10, 8.9, -1.92, 'dad9d2', .020)
    B(j, 8.3, -3.7, 8.7, -2.10, 'eceae4', .026)
    B(j, 5.7, -3.7, 6.1, -2.10, 'eceae4', .026)
    P(j, poly((6.95, -1.68), (7.65, -1.68), (7.72, -1.60), (6.90, -1.60)), 'b8bcc0', .010)
    P(j, poly((6.98, -1.62), (7.62, -1.62), (7.62, -1.02), (6.98, -1.02)), 'c8ccd0', .016)
    sticker(j, 7.30, -1.32, .22, 'f6f6f4')
    return j


def john_office():
    """Apple, version 3: the new boss's office. Heads stand against a wall, not against the floor. Oak, stone and one long curved window, like the real building; the old boss still hangs over the desk."""
    from clutter import (at as at_, bin_, books, cable, camera_, crack, frame, ln, mug, outlet, plant, shelf, sticky, switch, vent)
    j = BASE()
    sheets(j, 'a39c90', -2.6, 5.4, (-13, -7.6, -.9, 2.0, 13))
    B(j, 1.75, -2.6, 13, 5.4, 'b98a58', .024)                                                          # oak behind the desk
    for i, x in enumerate(np.arange(1.75, 13, .92)):
        B(j, x, -2.6, x + .88, 5.4, tone('b98a58', (1, .95, 1.05, .97)[i % 4]), .010)
    for x in (2.4, 4.4, 6.1, 8.3):
        P(j, ell(x, -1.2 + (x % 1), .05, .13), '9a7044', 0)
    # the window: the park and the ring of the building
    B(j, -7.35, -.35, -1.85, 3.05, 'e9e6de', .030, .16)
    B(j, -7.15, -.15, -2.05, 2.85, 'a9d6ea', .008, .10)
    P(j, np.array([(-7.15 + i * .51, 1.02 + .55 * np.sin(np.pi * i / 10)) for i in range(11)] + [(-2.05, -.15), (-7.15, -.15)]), '8fae62', .010)
    P(j, np.array([(-7.15 + i * .51, .92 + .30 * np.sin(np.pi * i / 10)) for i in range(11)] + [(-2.05 - i * .51, .48 + .30 * np.sin(np.pi * i / 10)) for i in range(11)]), 'eef2f2', .014)      # the ring
    for i in range(12):
        x = -6.95 + i * .43
        B(j, x, .60 + .29 * np.sin(np.pi * (x + 7.15) / 5.1), x + .30, .84 + .29 * np.sin(np.pi * (x + 7.15) / 5.1), '7fa9ba', .004)
    for i, x in enumerate((-6.75, -5.7, -4.5, -3.55, -2.5)):
        tree(j, x, -.15, .62 + .1 * (i % 2), ('5f8a3c', '7ba04a', '4f7a38')[i % 3])
    cloud(j, -5.6, 2.25, .42), cloud(j, -3.3, 2.0, .34)
    for x in (-5.5, -3.75):
        B(j, x - .05, -.2, x + .05, 2.9, 'e9e6de', .014)
    B(j, -7.5, -.52, -1.7, -.30, 'f2efe8', .024)
    # the door: his name on a sticky note over the other one
    B(j, -1.05, -2.6, 1.35, 2.75, '6d6860', .026)
    B(j, -.88, -2.6, 1.18, 2.60, 'd9d4c8', .020)
    B(j, -.60, -.55, .90, 2.25, 'c6dde2', .012, .05)
    T(j, 'TIM', .15, 1.42, .52, '3c4048'), T(j, 'CEO', .15, .02, .34, '3c4048')
    q = joint(j, (.18, 1.36, .001))
    q.rotation_euler[2] = np.radians(-6)
    B(q, -.58, -.30, .58, .34, 'f6dc5a', .014), T(q, 'JOHN', 0, .0, .36, 'c8302a')
    P(j, ell(.98, -.95, .11, .11), 'a8acb4', .012)
    # him
    B(j, 2.35, .65, 4.35, 3.55, '8a6420', .034), B(j, 2.47, .77, 4.23, 3.43, 'd8b048', .012), B(j, 2.62, .92, 4.08, 3.28, '40586e', .008)
    person('COOK', 3.35, .96, k=.50, z=-5.2, emo='calm', arms=(8, 8), look=(.0, -.03))
    B(j, 2.75, .42, 3.95, .66, 'd8b048', .012), T(j, 'FOREVER', 3.35, .465, .17, '5a3c10')
    # ... and the new one
    frame(j, 5.05, 1.35, .62, .72, 'boss', 'e8e4da', 5)
    # everything he sold you twice
    B(j, 5.75, -1.05, 8.35, 3.15, '8a6238', .030), B(j, 5.87, -.93, 8.23, 3.03, '4e3a26', .006)
    for r in range(4):
        y = -.93 + r * 1.0
        if r:
            B(j, 5.8, y - .09, 8.3, y, 'a87a48', .012)
        for i in range(5):
            h, x = (.72, .66, .58, .50)[r], 6.04 + i * .44
            B(j, x, y, x + .32, y + h, ('2c2e36', 'd8d4ca', '4a6a92', 'c86a5a', '7a9a72')[(i + r) % 5], .010, .05), B(j, x + .04, y + .06, x + .28, y + h - .06, ('8ad8e8', 'b8e0c8', 'f0d088', 'e0b0c8')[(i * 3 + r) % 4], .003)
    outlet(j, 1.95 + .45, -1.95, .8), outlet(j, -7.9, -1.9, .8), switch(j, 1.58, -.15), vent(j, -.0, 3.45, 1.3, .36, 'c0b8ab'), camera_(j, 1.6, 3.4, -1)
    # the floor starts under everybody's chin
    B(j, -13, -2.62, 13, -2.36, 'd9d4c8', .020)
    P(j, poly((-13, -2.60), (13, -2.60), (14, -8), (-14, -8)), '8d8a86', .012)
    for i, y in enumerate((-2.95, -3.45, -4.2, -5.2)):
        B(j, -13, y - .012 - i * .004, 13, y, '7c7975', 0)
    for i in range(-9, 10):
        P(j, poly((i * 1.25 - .008, -2.60), (i * 1.25 + .008, -2.60), (i * 1.95 + .018, -8), (i * 1.95 - .018, -8)), '7c7975', 0)
    P(j, ell(4.5, -3.72, 4.0, .92), '5f7482', .014), P(j, ell(4.5, -3.72, 3.7, .80), '6f8796', .006)                              # a rug
    crack(j, -5.2, -3.9, .6, '7a7772', 3)
    plant(j, -8.0, -3.0, 1.15, 'e6e2d8')
    bin_(j, 1.75, -3.05, .7, 'd8d8d6')
    return j


def john_desk_f():
    """His first desk. The name is a folded piece of paper."""
    from clutter import ln, mug, papers
    j = BASE(1)
    B(j, 1.95, -3.95, 5.25, -2.45, '9a6c3e', .030)
    for i in range(3):
        B(j, 2.05 + i * 1.06, -3.85, 3.03 + i * 1.06, -2.60, 'a87848', .012)
    B(j, 1.70, -2.50, 5.50, -2.22, 'c99a62', .030), B(j, 1.70, -2.50, 5.50, -2.44, '9a6c3e', 0)
    P(j, poly((2.02, -2.24), (2.98, -2.24), (3.06, -1.55), (1.94, -1.55)), 'c4c8ce', .016)
    sticker(j, 2.50, -1.92, .22, 'f6f6f4')
    P(j, poly((3.35, -2.24), (4.55, -2.24), (4.45, -1.86), (3.45, -1.86)), 'f6f4ec', .014)
    T(j, 'JOHN', 3.95, -2.17, .27, '2c4fa0')
    mug(j, 4.95, -2.24, 'f4f0e6', .9)
    sticker(j, 3.60, -3.22, .42, 'd9b484')
    return j


# ================================================================ 5: Google, Mountain View
G4 = ('3a78d8', 'd8402f', 'e8b428', '3a9a52')


def bike(j, x, y, k=1.0, z=.4):
    """Yellow frame, blue behind, green in front, red saddle and basket: the real ones look like this."""
    q = joint(j, (x, y, z))
    q.scale = (k, k, 1)
    for a, c in ((-.62, '3a78d8'), (.62, '3a9a52')):
        P(q, (ell(a, .42, .42, .42), ell(a, .42, .35, .35)), c, .014)
        P(q, ell(a, .42, .05, .05), '5a5e66', .006)
        for t in (20, 80, 140):
            c_, s_ = np.cos(np.radians(t)) * .36, np.sin(np.radians(t)) * .36
            P(q, poly((a - c_, .42 - s_), (a - c_ + .012, .42 - s_), (a + c_ + .012, .42 + s_), (a + c_, .42 + s_)), 'c8ccd0', 0)
    for a, b, c_, d in ((-.62, .42, -.05, .40), (-.05, .40, .42, 1.0), (-.28, .98, .42, 1.0), (-.05, .40, -.30, 1.08), (-.62, .42, -.28, .98), (.62, .42, .40, 1.20)):
        t = np.array([-(d - b), c_ - a], float)
        t = t / np.hypot(*t) * .040
        P(q, np.array([(a + t[0], b + t[1]), (c_ + t[0], d + t[1]), (c_ - t[0], d - t[1]), (a - t[0], b - t[1])]), 'e8b428', .012)
    P(q, smooth((-.52, 1.06), (-.12, 1.10), (-.10, 1.18), (-.50, 1.20)), 'd8402f', .012)
    P(q, poly((.52, .92), (.90, .92), (.98, 1.24), (.46, 1.24)), 'd8402f', .014)
    B(q, .26, 1.20, .50, 1.26, '3a3e46', .008)


def google_out():
    """The tent roof of small solar scales, green glass under its edges, the T. rex in the flower bed, bikes."""
    j = BASE()
    B(j, -13, -9, 13, 9, '9ad6ee', 0)
    for q in ((-6.0, 3.4, 1.0), (3.9, 3.6, 1.0)):
        cloud(j, *q)
    torn(j, -13, 13, .7, -3, '8a9a6a', .14, 11)
    top = lambda x: 1.05 + 1.25 * np.exp(-((x + 5.4) / 1.9) ** 2) + 1.75 * np.exp(-(x / 2.1) ** 2) + 1.25 * np.exp(-((x - 5.4) / 1.9) ** 2)
    low = lambda x: -.62 + .55 * abs(np.sin((x + 2.7) * np.pi / 5.4)) ** .8
    X = np.linspace(-8.4, 8.4, 61)
    B(j, -8.0, -1.9, 8.0, .4, '7fb8a4', .020)
    for x in np.arange(-8, 8.05, .55):
        B(j, x, -1.9, x + .035, .3, 'dfeae0', 0)
    P(j, np.array([(x, top(x)) for x in X] + [(x, low(x)) for x in X[::-1]]), '3c5266', .030)
    for i, x in enumerate(np.arange(-8.2, 8.2, .40)):                # scales
        n = 0
        y = low(x + .2) + .10
        while y < top(x + .2) - .26:
            P(j, poly((x, y + .20), (x + .20, y + .32), (x + .41, y + .20), (x + .20, y - .02)), tone('4d6880', (1.0, 1.14, .92, 1.06)[(i * 3 + n * 5) % 4]), .006)
            y += .29
            n += 1
    torn(j, -13, 13, -1.55, -9, '6fae4a', .07, 6)
    P(j, smooth((-13, -2.6), (0, -2.2), (13, -2.6), (13, -9), (-13, -9)), 'd8cfb8', .018)
    P(j, ell(4.7, -2.55, 2.4, .42), '5f9a3c', .016)                  # Stan and his flowers
    for i in range(22):
        a, r = i * 2.4, (i / 22) ** .5
        P(j, ell(4.7 + 2.1 * r * np.cos(a), -2.53 + .32 * r * np.sin(a), .075, .07), ('d8402f', 'f0c838', 'f4f0ec')[i % 3], .006)
    q = joint(j, (4.4, -2.45, .3))
    c = '6e4c34'
    P(q, smooth((-2.2, 1.0), (-1.2, 1.12), (-.2, 1.36), (.5, 1.75), (.9, 2.2), (.7, 2.3), (.3, 1.95), (-.3, 1.66), (-1.2, 1.32)), c)
    P(q, smooth((.62, 2.10), (.72, 2.62), (1.25, 2.72), (1.85, 2.45), (1.86, 2.28), (1.30, 2.24), (1.06, 2.06)), c)
    P(q, poly((1.06, 2.10), (1.72, 2.02), (1.70, 1.92), (.95, 1.92)), c)
    for i in range(5):
        P(q, poly((1.18 + i * .13, 2.24), (1.28 + i * .13, 2.24), (1.23 + i * .13, 2.13)), 'f2eee0', 0)
    P(q, ell(1.02, 2.46, .09, .08), '2a2018', 0)
    for i in range(6):                                                # ribs
        P(q, smooth((-.42 + i * .16, 1.50 + i * .05), (-.36 + i * .16, 1.48 + i * .05), (-.26 + i * .16, .98 + i * .06), (-.32 + i * .16, .96 + i * .06)), c, .008)
    P(q, poly((-.5, 1.35), (-.2, 1.30), (.05, .75), (-.25, .02), (.18, .02), (.02, .10), (.24, .78), (.02, 1.4)), c)
    P(q, poly((-.7, 1.2), (-.45, 1.2), (-.62, .70), (-.80, .05), (-.42, .05), (-.60, .14), (-.44, .72), (-.30, 1.2)), tone(c, .85))
    P(q, poly((.62, 1.55), (.92, 1.38), (.86, 1.25), (.98, 1.30), (.98, 1.42), (.66, 1.68)), c, .008)
    for i, x in enumerate((-6.9, -5.4, -3.9)):
        bike(j, x, -3.35 - .12 * (i % 2), 1.0)
    x = -2.0
    for i, ch in enumerate('GOOGLE'):
        T(j, ch, x + i * .70, -2.72, 1.05, (G4[0], G4[1], G4[2], G4[0], G4[3], G4[1])[i])
    return j


def tower(j, x, y, w, h, ch='', c='8f867a', holes=()):
    B(j, x, y, x + w, y + h, c, .030)
    for i in range(int(w / .22)):
        B(j, x + .11 + i * .22, y, x + .118 + i * .22, y + h, dk(c, .78), 0)
    if ch:
        T(j, ch, x + w / 2, y + h - .75, 1.15, 'f0cc30')
    for a, b, r, k in holes:
        P(j, rbox(x + a, y + b, x + a + r, y + b + r * .86, .12), k, .014)
        P(j, rbox(x + a + .07, y + b + .05, x + a + r - .07, y + b + r * .86 - .07, .10), dk(k, .7), .006)
    for a in np.arange(.15, w - .1, .30):                             # plants on top
        for t in (-26, 0, 26):
            P(j, smooth((x + a - .05, y + h), (x + a + t * .007, y + h + .42 - abs(t) * .004), (x + a + .05, y + h)), ('5a9a48', '4a8a3c', '6aaa50')[int(a * 10) % 3], .008)


SCREEN5 = (-2.6, .55, 2.0, 3.14)                                  # the real game on the wall


def playground():
    """The lobby with the wooden letter towers, and what we added: a slide and a ball pit."""
    j = BASE()
    sheets(j, 'd2cfc4', -1.0, 9)
    P(j, poly((-13, 9), (-13, 3.7), (13, 3.7), (13, 9)), 'eceae2', .022)
    for i in range(30):
        B(j, -13 + i * .9, 3.75, -12.95 + i * .9, 9, 'd8d6cc', 0)
    grid(j, ROWS, 'c6c2b6', chk=1.03, w=1.1)
    for pts, c in ((((-9, -4.2), (-5.4, -2.9), (-1.6, -2.9), (.4, -1.4)), 'b8cc3c'), (((9, -4.6), (4.6, -3.9), (2.2, -2.4), (2.0, -1.2)), 'e8c838'), (((-9, -3.2), (-6.2, -2.2), (-4.4, -1.3)), '3a78d8')):
        for (a, b), (c_, d) in zip(pts, pts[1:]):                      # lines on the floor like a circuit
            t = np.array([-(d - b), c_ - a], float)
            t = t / np.hypot(*t) * .055
            P(j, np.array([(a + t[0], b + t[1] * .7), (c_ + t[0], d + t[1] * .7), (c_ - t[0], d - t[1] * .7), (a - t[0], b - t[1] * .7)]), c, .004)
        P(j, ell(*pts[-1], .16, .09), c, .006)
    tower(j, -8.9, -1.0, 1.5, 3.7, 'G', '8f867a', ((.3, .5, .85, 'd8402f'),))
    tower(j, -7.1, -1.0, 1.35, 2.9, 'O', '9a9184', ((.25, .3, .8, 'e08a2c'),))
    tower(j, -5.5, -1.0, 1.4, 3.9, 'O', '877e72', ((.30, 1.5, .8, 'd8402f'), (.30, .35, .8, 'e08a2c')))
    tower(j, -3.9, -1.0, 1.0, 1.5, '', '9a9184')
    x0, y0, x1, y1 = SCREEN5
    B(j, x0 - .16, y0 - .16, x1 + .16, y1 + .16, '24262e', .032, .10)
    B(j, x0 - .02, y0 - .02, x1 + .02, y1 + .02, '0c0d12', .006)
    B(j, -2.5, -1.10, 1.9, -.50, 'a89f90', .012)                      # the counter stands on the floor: a dark foot, a shadow line
    B(j, -2.6, -.96, 2.0, .16, 'f4f2ea', .020)                        # counter: everything is free
    B(j, -2.68, .10, 2.08, .19, 'dcd8cc', .012)
    T(j, 'FREE SMOOTHIES', -1.35, -.19, .30, 'd8402f')
    T(j, 'FREE SOCKS', .75, -.19, .30, '3a78d8')
    for i in range(7):
        B(j, -2.4 + i * .62, .16, -2.4 + i * .62 + .20, .50, ('d8402f', 'e8b428', '3a9a52', 'c85a98')[i % 4], .010, .04)
    # up there the slide begins
    B(j, 2.9, 2.35, 9.0, 2.62, 'b8b2a4', .030)
    for i in range(12):
        B(j, 3.0 + i * .5, 2.62, 3.04 + i * .5, 3.35, 'e8b428', .006)
    B(j, 2.9, 3.30, 9.0, 3.42, 'e8b428', .014)
    B(j, 7.6, -1.0, 7.95, 2.35, 'a8a294')
    for a, c in ((-8.2, 0), (-6.0, 1), (4.0, 2), (8.3, 3)):            # balloons
        B(j, a - .008, 2.4, a + .008, 3.1, 'f4f2ea', 0)
        P(j, ell(a, 3.42, .26, .32), G4[c], .016)
    return j


SLIDE = [(6.9, 2.75), (6.2, 1.55), (5.1, .55), (3.9, -.35), (2.9, -.95)]


def slide_b():
    """The far side of the chute."""
    j = BASE(-3)
    q = np.array(SLIDE)
    P(j, smooth(*[(x, y + .62) for x, y in q], *[(x, y - .10) for x, y in q[::-1]]), 'b8322a', .024)
    return j


def slide_f():
    """The near side, and the ball pit it ends in."""
    j = BASE(3)
    q = np.array(SLIDE)
    P(j, smooth(*[(x + .05, y + .16) for x, y in q], *[(x + .02, y - .42) for x, y in q[::-1]]), 'd8402f', .028)
    B(j, 6.75, -1.6, 6.95, 1.75, 'a8a294')
    P(j, ell(2.5, -1.0, 2.35, .30), '2f62b8', .026)
    g = np.random.default_rng(3)
    for i in range(120):
        a, r = g.uniform(0, 2 * np.pi), g.uniform(0, 1) ** .5
        P(j, ell(2.5 + 2.1 * r * np.cos(a), -.90 + .20 * r * np.sin(a), .15, .15), G4[i % 4], .008)
    P(j, smooth(*[(2.5 + 2.38 * np.cos(t), -1.0 + .30 * np.sin(t)) for t in np.linspace(np.pi, 2 * np.pi, 9)], *[(2.5 + 2.32 * np.cos(t), -1.34 + .30 * np.sin(t)) for t in np.linspace(2 * np.pi, np.pi, 9)]), '3a78d8', .024)
    return j


def lounger(c='e8b428'):
    """What Pepe lies in, behind him. 0, 0 = his feet."""
    j = BASE(1)
    P(j, smooth((-1.35, .1), (-1.45, 1.4), (-1.1, 2.35), (0, 2.6), (1.1, 2.35), (1.45, 1.4), (1.35, .1), (0, -.1)), c, .032)
    P(j, smooth((-1.05, .3), (-1.12, 1.4), (-.85, 2.05), (0, 2.25), (.85, 2.05), (1.12, 1.4), (1.05, .3), (0, .15)), tone(c, 1.08), .012)
    return j


def lounger_f(c='e8b428'):
    j = BASE(4)
    for s in (-1, 1):
        P(j, smooth((s * 1.02, .75), (s * 1.62, .80), (s * 1.70, .1), (s * 1.55, -.35), (s * 1.08, -.30)), c, .028)
    return j


def callcentre(pose=0):
    """Behind the wall: rows to the horizon under wavy purple felt."""
    j = BASE()
    B(j, -13, -9, 13, 9, 'dcd8ce', 0)
    for i in range(7):                                                # felt
        y, k = 4.5 - i * .30, 1 - i * .10
        n = 30
        up = [(x, y + .16 * k * np.sin(x * (1.1 + .12 * i) / k + i)) for x in np.linspace(-10, 10, n)]
        P(j, np.array(up + [(x, b + .75 * k) for x, b in up[::-1]]), ('7a4aa8', '6a3c98', '8a58b8')[i % 3], .018)
    P(j, poly((-13, 1.55), (13, 1.55), (13, -9), (-13, -9)), 'a8a49a', .012)
    B(j, -2.7, 1.95, 2.7, 2.75, '24262e', .022, .06)
    T(j, 'GIFT CARDS TODAY  $41,208,350', 0, 2.36, .36, '5cf08a')
    bros, n = ('BRO', 'BRO2', 'BRO3', 'BRO4'), 0
    for r, (y, k) in enumerate(((1.35, .13), (1.08, .19), (.70, .27), (.15, .38), (-.70, .54), (-2.05, .78), (-4.2, 1.12))):
        xs = np.arange(-10.2 + (r % 2) * 1.3 * k, 10.4, 2.6 * k)
        z = -5 + r * 1.1
        for i, x in enumerate(xs):
            s = (i * 5 + r * 3 + pose * (1 + (i + r) % 3)) % 6
            if r > 1:
                person(bros[(i + r * 2 + i // 4) % 4], x, y - 1.05 * k, k=k, z=z + i * .012, m=('shut', 'talk', 'oh', 'wide', 'small', 'talk')[s], emo=('smug', 'calm', 'happy', 'blank', 'worried', 'proud')[(i * 7 + r) % 6],
                       arms=((8, 8), (62, 8), (8, 118), (40, 40), (8, 66), (116, 8))[(s + i) % 6], tilt=(s - 2.5) * 2, look=((-.07, .07, 0)[s % 3], 0))
            else:
                q = joint(None, (x, y, z))
                P(q, ell(0, .9 * k * 2.2, .9 * k, .85 * k), ('eec09a', 'e2b088', 'a8744c')[(i + r) % 3], .006)
                P(q, ell(0, 1.25 * k * 2.2, .9 * k, .5 * k), ('9a6a34', '3a2a20', 'c8502a')[(i * 2 + r) % 3], .006)
        q = joint(None, (0, 0, z + .8))
        B(q, -13, y - .30 * k, 13, y + 1.10 * k, 'f2f0e8', .010 + .018 * k)
        B(q, -13, y - 1.6 * k, 13, y - .30 * k, 'c4c0b4', .010)
        for i, x in enumerate(xs):
            if r > 1:
                B(q, x + .55 * k, y + 1.0 * k, x + 1.55 * k, y + 1.75 * k, '3a3e46', .010 + .012 * k, .05 * k)
    return j


def wallhalf(s=-1):
    """Half of the letter towers; the two halves slide apart."""
    j = BASE(2)
    x = 0 if s > 0 else -9.6
    for i, (w, ch) in enumerate(((2.4, 'GO'), (2.4, 'OG'), (2.4, 'LE'), (2.4, '')) if s > 0 else ((2.4, ''), (2.4, ''), (2.4, 'GO'), (2.4, 'O'))):
        B(j, x + i * 2.4, -9, x + i * 2.4 + 2.4, 6, ('8f867a', '9a9184', '877e72', '948b7e')[i], .030)
        for q in range(10):
            B(j, x + i * 2.4 + .12 + q * .24, -9, x + i * 2.4 + .13 + q * .24, 6, '6f675c', 0)
    for i, k in enumerate(('d8402f', 'e08a2c', '3a78d8')):
        a = (1.2 + i * 2.8) * s
        P(j, rbox(a - .7, -.2 + (i % 2) * .7, a + .7, .9 + (i % 2) * .7, .16), k, .016)
        P(j, rbox(a - .58, -.10 + (i % 2) * .7, a + .58, .78 + (i % 2) * .7, .14), dk(k, .7), .006)
    for i, ch in enumerate('GOO' if s < 0 else 'GLE'):
        T(j, ch, (-6.9 + i * 2.4) if s < 0 else (1.9 + i * 2.4), 2.75, 1.7, 'f0cc30')
    B(j, x, -4.6, x + 9.6, -4.3, '6f675c', .016)
    return j


# ================================================================ 6: the kerb
def curb():
    j = BASE()
    B(j, -13, -9, 13, 9, '1c2444', 0)
    torn(j, -13, 13, 2.6, -3, '222c52', .14, 3)
    g = np.random.default_rng(8)
    for i in range(46):
        x, y = g.uniform(-9, 9), g.uniform(1.6, 5)
        P(j, ell(x, y, .035, .035), 'f0ecc8', 0)
    P(j, ell(5.6, 3.2, .62, .62), 'f2ecc4', .016)
    P(j, ell(5.85, 3.32, .52, .54), '222c52', 0)
    top = lambda x: .2 + .9 * np.exp(-((x + 3.8) / 1.7) ** 2) + 1.2 * np.exp(-(x / 1.7) ** 2) + .9 * np.exp(-((x - 3.8) / 1.7) ** 2)
    X = np.linspace(-6.8, 6.8, 41)
    B(j, -6.2, -1.3, 6.2, .1, 'f0d88a', .012)                         # the place they were thrown out of, still lit
    for x in np.arange(-6.2, 6.3, .5):
        B(j, x, -1.3, x + .05, .1, '8a7a4a', 0)
    P(j, np.array([(x, top(x)) for x in X] + [(x, -.35 + .35 * abs(np.sin((x + 1.9) * np.pi / 3.8))) for x in X[::-1]]), '2c3a58', .026)
    for i in range(7):
        T(j, 'GOOGLE'[i] if i < 6 else ' ', -1.55 + i * .60, -.78, .72, (G4[0], G4[1], G4[2], G4[0], G4[3], G4[1], '000000')[i])
    torn(j, -13, 13, -1.15, -9, '2f5a3c', .08, 6)
    for x, k in ((-7.6, 1.5), (7.4, 1.35), (-5.9, .9)):
        tree(j, x, -1.7, k, '2f5a38', '3a2f2a')
    B(j, -13, -2.55, 13, -1.65, '6a6c78', .024)
    for i in range(-7, 8):
        B(j, i * 1.5 - .012, -2.52, i * 1.5 + .012, -1.68, '565864', 0)
    B(j, -13, -3.12, 13, -2.55, '9a9ca4', .026)                         # the kerb itself
    for i in range(-5, 6):
        B(j, i * 2.6 - .02, -3.10, i * 2.6 + .02, -2.57, '787a84', 0)
    P(j, poly((-13, -3.12), (13, -3.12), (13, -9), (-13, -9)), '3a3c48', .020)
    for i in range(-4, 5):
        B(j, i * 2.9, -5.0, i * 2.9 + 1.4, -4.82, 'c8b860', .010)
    P(j, poly((5.55, -2.3), (5.75, -2.3), (5.72, 2.6), (5.58, 2.6)), '4a4e5a')   # lamp and its light
    P(j, poly((5.65, 2.5), (5.65, 2.66), (4.55, 2.72), (4.55, 2.60)), '4a4e5a')
    P(j, poly((4.2, 2.62), (4.95, 2.62), (4.80, 2.86), (4.35, 2.86)), '5a5e6a')
    B(j, 4.3, 2.52, 4.85, 2.62, 'fff0a8', .006)
    P(j, ell(3.6, -2.55, 3.6, .55), '868894', 0)
    B(j, -6.9, -2.2, -5.9, -.75, '4a6a5a', .026, .06)                    # bin with the free socks
    P(j, ell(-6.4, -.75, .56, .13), '35503f')
    P(j, smooth((-6.7, -.72), (-6.5, -.35), (-6.2, -.40), (-6.1, -.72)), 'f0ece0', .010)
    return j


# ================================================================ 7: Solana, 141 East Houston Street, New York
def solana_out():
    j = BASE()
    B(j, -13, -9, 13, 9, 'a9dcf0', 0)
    cloud(j, -5.6, 3.5, .9)
    cloud(j, 5.9, 3.2, 1.0)
    for i, (x, w, h, c) in enumerate(((-9, 1.8, 1.6, '7f9fb4'), (-7.3, 1.3, 2.6, '8fb0c4'), (-6.1, 1.6, 1.2, '7f9fb4'), (4.2, 1.2, 1.9, '8fb0c4'), (5.2, 1.7, 2.7, '7f9fb4'), (6.8, 1.4, 1.5, '8fb0c4'), (8.0, 1.6, 2.2, '7f9fb4'))):
        B(j, x, -2, x + w, h, c, .022)
        for a in np.arange(.18, w - .2, .30):
            for b in np.arange(-1.0, h - .2, .36):
                B(j, x + a, b, x + a + .14, b + .20, dk(c, .75), 0)
    empire(j, -4.55, -1.0, 1.0, '9ab4c4')
    B(j, -3.4, -2.0, 3.4, 3.1, '3a4450', .032)                           # glass front, floor after floor
    for f in range(6):
        y = -1.0 + f * .68
        for i in range(8):
            B(j, -3.25 + i * .82, y, -3.25 + i * .82 + .74, y + .56, ('8ec4d6', '7ab4c8', 'a2d2e0')[(i + f * 2) % 3], .008)
            if (i * 3 + f) % 5 == 0:
                P(j, poly((-3.25 + i * .82, y + .56), (-2.51 + i * .82, y + .56), (-2.51 + i * .82, y + .22), (-3.25 + i * .82, y + .34)), 'f2e6b8', .004)
    for i, c in enumerate(('8a4ae0', '6a6ae8', '4a8ae0', '3ab0c8', '35d0a0')):
        B(j, -1.9 + i * .76, 3.12, -1.9 + i * .76 + .77, 3.80, c, .022)
    T(j, 'SOLANA', 0, 3.46, .60, 'f6f4ff')
    B(j, -3.4, -2.0, 3.4, -1.12, '2a3038')
    B(j, -.75, -2.0, .75, -1.2, 'b8e0ea', .010)
    B(j, -.02, -2.0, .02, -1.2, '2a3038', 0)
    T(j, '141 E HOUSTON ST', -2.2, -1.55, .22, 'e8e4d8')
    T(j, 'NO FEES. OK, TINY FEES.', 2.1, -1.55, .18, '5ce0b0')
    B(j, 3.4, -2.0, 6.6, .55, 'a8523c', .026)                            # the neighbour
    B(j, 3.6, -.55, 6.4, -.05, 'f2eee0', .014)
    T(j, 'PIZZA + BAIL BONDS', 5.0, -.30, .30, 'c8302a')
    B(j, 3.8, -1.75, 5.2, -.75, 'f0d88a', .008)
    B(j, 5.5, -2.0, 6.2, -.75, '4a3024')
    B(j, -13, -2.7, 13, -1.98, 'bcbab2', .024)
    torn(j, -13, 13, -2.62, -9, '54565c', .03, 8)
    for i in range(-5, 6):
        B(j, i * 2.4, -3.95, i * 2.4 + 1.2, -3.82, 'f0f0ea', .010)
    q = joint(None, (-4.5, -3.55, -3))                                    # a cab
    P(q, smooth((-1.75, .28), (-1.75, .82), (-1.0, .92), (-.55, 1.45), (.75, 1.46), (1.20, .94), (1.85, .80), (1.88, .28), (0, .22)), 'eab82c')
    P(q, poly((-.80, .95), (-.46, 1.34), (.05, 1.34), (.05, .95)), 'a8d4de', .008)
    P(q, poly((.14, .95), (.14, 1.34), (.66, 1.34), (.98, .95)), 'a8d4de', .008)
    B(q, -.22, 1.46, .38, 1.64, 'f6f4ec', .012)
    T(q, 'TAXI', .08, 1.55, .15, '2a2a2e')
    for i in range(14):
        B(q, -1.5 + i * .22, .60, -1.39 + i * .22, .70, '2a2a2e', 0)
    for x in (-1.05, 1.10):
        P(q, ell(x, .28, .33, .33), '1c1c20')
        P(q, ell(x, .28, .15, .15), 'b8bcc0', .006)
    return j


def empire(j, x, y, k, c):
    """The one tower everybody knows."""
    for w, a, b in ((1.5, 0, 2.2), (1.15, 2.2, 3.0), (.80, 3.0, 3.7), (.46, 3.7, 4.1), (.22, 4.1, 4.5)):
        B(j, x - w * k / 2, y + a * k, x + w * k / 2, y + b * k, c, .016)
        for q in np.arange(-w / 2 + .12, w / 2 - .06, .16):
            if b < 4:
                B(j, x + q * k, y + a * k + .04, x + (q + .05) * k, y + b * k - .06, dk(c, .76), 0)
    P(j, poly((x - .04 * k, y + 4.5 * k), (x + .04 * k, y + 4.5 * k), (x, y + 5.3 * k)), c, .010)


BOARD = (2.9, -.35, 6.9, 2.75)


def solana(board=0):
    """Their floor in New York: Midtown behind the windows, lines of light, the purple to green glass, a whiteboard. board: 0 empty, 1 the key, 2 the tree, 3 everything."""
    j = BASE()
    B(j, -13, -9, 13, 9, '2a2c34', 0)
    P(j, poly((-7.5, 3.75), (7.5, 3.75), (11, 9), (-11, 9)), 'e4e2dc', .020)
    for a in (-4.6, -1.5, 1.6, 4.7):
        P(j, poly((a - .05, 3.8), (a + .05, 3.8), (a * 1.7 + .10, 7), (a * 1.7 - .10, 7)), 'fffdf0', .008)
    B(j, -13, -1.0, 13, 3.75, 'a6d6ec', .006)                              # windows, and what is outside
    torn(j, -13, 13, .35, -1, '9ab0c0', .02, 4)
    for i, (x, w, h, c) in enumerate(((-9, 1.4, 1.2, '8aa4b6'), (-7.7, 1.0, 2.0, '9ab4c4'), (-6.8, 1.3, .9, '7f9aae'), (-5.6, .9, 1.7, '8aa4b6'), (-4.8, 1.2, 1.1, '9ab4c4'), (-1.9, 1.1, 1.5, '8aa4b6'), (-.9, .9, .9, '7f9aae'), (0, 1.2, 1.9, '9ab4c4'), (1.2, 1.0, 1.2, '8aa4b6'), (7.0, 1.3, 1.8, '8aa4b6'))):
        B(j, x, -1.0, x + w, h, c, .018)
        for a in np.arange(.14, w - .12, .24):
            for b in np.arange(-.6, h - .15, .28):
                if (int(a * 40) * 3 + int(b * 40) + i) % 4:
                    B(j, x + a, b, x + a + .11, b + .15, dk(c, .74), 0)
    empire(j, -3.05, -1.0, .88, 'b4c4cc')
    for x in np.arange(-10.3, 10.4, 2.05):                                  # frames, blinds half down
        B(j, x - .05, -1.0, x + .05, 3.75, '30343c', .012)
    for i in range(-5, 5):
        h = (.75, .45, 1.0, .62)[i % 4]
        P(j, poly((i * 2.05 + .10, 3.75), (i * 2.05 + 1.95, 3.75), (i * 2.05 + 1.95, 3.75 - h), (i * 2.05 + .10, 3.75 - h)), 'b8bac0', .012)
    B(j, -13, 1.32, 13, 1.40, '30343c', .010)
    P(j, poly((-13, -.95), (13, -.95), (13, -9), (-13, -9)), 'b4b2ac', .014)  # polished concrete
    for y, a, b in ((-1.7, -7, -2), (-2.6, 1, 6.5), (-3.9, -6, 1.5)):
        P(j, poly((a, y), (b, y), (b + .5, y - .12), (a + .5, y - .12)), 'c4c2bc', 0)
    P(j, poly((-9.5, .55), (-5.9, .30), (-5.9, -1.05), (-9.5, -1.55)), '7a4ae0', .020)     # the low glass wall: purple, blue, green
    P(j, poly((-5.9, .30), (-3.7, .16), (-3.7, -1.0), (-5.9, -1.05)), '4a7ae4', .016)
    P(j, poly((-3.7, .16), (-1.7, .04), (-1.7, -.96), (-3.7, -1.0)), '38c4a8', .016)
    B(j, -1.35, -.42, 2.2, -.28, 'f0eee6', .024)                              # standing desk, screens, one cable too many
    for x in (-1.2, 1.95):
        B(j, x, -1.35, x + .10, -.42, '5a5e66')
    for x, k in ((-1.1, 1.35), (.45, 1.35)):
        B(j, x, -.12, x + k, .72, '1c1e26', .022, .04)
        B(j, x + k * .46, -.28, x + k * .54, -.12, '1c1e26')
        for i in range(5):
            B(j, x + .10, .56 - i * .12, x + .10 + (.5, .9, .35, .7, .6)[i], .60 - i * .12, ('b48af4', '5ce0b0', 'e0e0e0')[i % 3], 0)
    q = [(-.2 + u * 1.5, -.42 - .5 * np.sin(u * 3.1)) for u in np.linspace(0, 1, 12)]
    P(j, np.array(q + [(x, y - .035) for x, y in q[::-1]]), '1c1e26', .004)
    x0, y0, x1, y1 = BOARD
    B(j, x0 - .12, y0 - .12, x1 + .12, y1 + .12, '9aa0a8', .030, .05)
    B(j, x0, y0, x1, y1, 'fbfaf4', .008)
    for x in (x0 + .3, x1 - .4):
        P(j, poly((x, y0 - .1), (x + .1, y0 - .1), (x + (.22 if x > 5 else -.05), -1.52), (x + (.12 if x > 5 else -.15), -1.52)), '7c8288')
    drawing(j, (x0 + x1) / 2, (y0 + y1) / 2, 1.0, board)
    B(j, 7.35, 2.2, 8.35, 2.75, 'f4f0ea', .016)
    T(j, 'EXIT', 7.85, 2.47, .42, 'd8302a')
    return j


def line(j, pts, c='2c4fa0', w=.045):
    for (a, b), (c_, d) in zip(pts, pts[1:]):
        t = np.array([-(d - b), c_ - a], float)
        t = t / (np.hypot(*t) + 1e-9) * w / 2
        P(j, np.array([(a + t[0], b + t[1]), (c_ + t[0], d + t[1]), (c_ - t[0], d - t[1]), (a - t[0], b - t[1])]), c, 0)


def drawing(j, x, y, k, n):
    """What Toly has drawn. 1: a key and a padlock. 2: the tree of hashes, the curve crossed out, the proof. 3: and the choice."""
    L = lambda pts, c='2c4fa0', w=.045: line(j, [(x + a * k, y + b * k) for a, b in pts], c, w * k)
    C = lambda a, b, r, c='2c4fa0', w=.045, sx=1: L([(a + r * sx * np.cos(t), b + r * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 21)], c, w)
    if n == 1:
        C(-.9, .3, .32)
        L([(-.58, .3), (.55, .3), (.55, .02)]), L([(.25, .3), (.25, .06)])
        L([(1.0, -.2), (1.0, .4), (1.6, .4), (1.6, -.2), (1.0, -.2)], '8a3ab0')
        L([(1.1, .4), (1.1, .7), (1.5, .7), (1.5, .4)], '8a3ab0')
        T(j, 'ps in qs', x - .2 * k, y - .75 * k, .34 * k, 'd8302a')
        T(j, '2^256', x - 1.0 * k, y + 1.05 * k, .34 * k, '2c4fa0')
    if n >= 2:                                                     # what the game's wallet would need
        N = [(0, 1.02), (-.62, .58), (.62, .58), (-.95, .10), (-.32, .10), (.32, .10), (.95, .10)]
        for i in range(1, 7):
            L([N[i], N[(i - 1) // 2]], w=.03)
        for i, (a, b) in enumerate(N):
            P(j, ell(x + a * k, y + b * k, .13 * k, .13 * k), ('8a3ab0', '2c4fa0', '2c4fa0')[min(i, 2)] if i < 3 else '3a9a52', 0), P(j, ell(x + a * k, y + b * k, .085 * k, .085 * k), 'fbfaf4', 0)
        T(j, 'MERKLE', x - 1.12 * k, y + 1.0 * k, .24 * k, '2c4fa0')
        T(j, 'H(H(H(k)))', x + 1.08 * k, y + 1.02 * k, .20 * k, 'd8302a')
        q = np.linspace(-1, 1, 21)                                  # an elliptic curve, crossed out
        L([(-1.05 + .34 * u * u, -.52 + .34 * u + .10 * u ** 3) for u in q], '2c4fa0', .03), L([(-1.40, -.90), (-.62, -.14)], 'd8302a', .05), L([(-1.40, -.14), (-.62, -.90)], 'd8302a', .05)
        T(j, 'zk', x + .02 * k, y - .52 * k, .52 * k, '8a3ab0')
        C(0, -.44, .40, '8a3ab0', .03, 1.05)
        if n >= 3:
            for a in range(5):                                      # lattice, or hash
                for b in range(4):
                    P(j, ell(x + (.62 + a * .20 + b * .05) * k, y - (.20 + b * .20) * k, .030 * k, .030 * k), '3a9a52', 0)
            L([(.66, -.80), (1.36, -.22)], 'd8302a', .03)
            T(j, 'LATTICE?', x + 1.05 * k, y - 1.06 * k, .22 * k, '3a9a52')
            T(j, 'HASH?', x - 1.0 * k, y - 1.10 * k, .24 * k, 'd8302a'), T(j, '8 KB', x + .02 * k, y - 1.10 * k, .22 * k, '2c4fa0')
    return j


def board(n=2):
    """Only the whiteboard, close."""
    j = BASE()
    B(j, -13, -9, 13, 9, 'fbfaf4', 0)
    B(j, -13, -9, 13, -3.75, '9aa0a8', .030)
    for i, c in enumerate(('2c4fa0', 'd8302a', '3a9a52')):
        B(j, -2.6 + i * 1.2, -3.72, -1.7 + i * 1.2, -3.5, c, .012, .05)
    drawing(j, 0, .35, 2.5, n)
    return j


def seeker():
    """A phone in a paper hand; the real game runs on it (rooms.PHONE)."""
    from rooms import PHONE
    x0, y0, x1, y1 = PHONE
    j = BASE()
    B(j, -13, -9, 13, 9, '3a3560', 0)
    for i, (x, y, r, c) in enumerate(((-4.4, 1.9, 1.2, '6a4ab8'), (4.6, 2.6, 1.5, '3a7ac8'), (4.0, -1.8, 1.0, '38b49a'), (-4.9, -2.0, 1.5, '4a4a9a'))):
        P(j, ell(x, y, r, r), c, .012)
    q = joint(j, (0, 0, 1))
    P(q, smooth((x0 - .9, -5), (x0 - .75, -.9), (x0 - .30, .6), (x0 + .1, .5), (x1 - .1, .3), (x1 + .5, -.8), (x1 + .8, -5)), 'e6b590', .030)
    B(q, x0 - .16, y0 - .30, x1 + .16, y1 + .26, '2c5a5a', .032, .20)
    B(q, x0 - .10, y0 - .24, x1 + .10, y1 + .20, '1a2024', .010, .16)
    T(q, 'SEEKER', (x0 + x1) / 2, y0 - .13, .15, '8ae0c8')
    for i in range(4):
        P(q, smooth((x1 + .02, .15 + i * .42), (x1 + .34, .10 + i * .42), (x1 + .36, .42 + i * .42), (x1 + .02, .46 + i * .42)), 'e6b590', .016)
    P(q, smooth((x0 - .42, .2), (x0 - .36, 1.5), (x0 - .08, 1.7), (x0 + .02, 1.4), (x0 - .06, .3)), 'e6b590', .016)
    return j


# ================================================================ 8: outside Room 204
def corridor(door=0, party=0):
    """door: 0 shut, 1 open. party: two weeks later."""
    j = BASE()
    sheets(j, 'b4c4c8', -1.0, 9, (-13, -4.6, -1.0, 3.6, 13))
    B(j, -13, -.95, 13, .10, '84a0a8', .012)
    B(j, -13, .10, 13, .22, 'eeeadb', .008)
    P(j, poly((-13, 9), (-13, 3.65), (13, 3.65), (13, 9)), 'dfe2da', .024)
    for x in (-5, 0, 5):
        P(j, poly((x - 1.1, 4.4), (x + 1.1, 4.4), (x + .85, 3.95), (x - .85, 3.95)), 'fbfbee', .010)
    grid(j, ROWS, 'b0b2ac', chk=1.06, seed=2)
    B(j, -1.35, -.95, 1.35, 3.1, '6a7c84', .028)
    if door:
        B(j, -1.15, -.95, 1.15, 2.95, '9caa90', .006)                     # Room 204 behind it
        B(j, -1.15, -.95, 1.15, -.45, '7f8aa6', .006)
        P(j, poly((-1.15, -.95), (-1.15, 2.95), (-2.35, 3.35), (-2.35, -1.6)), 'b98a58', .026)
        P(j, ell(-2.18, .85, .07, .08), 'd8c070')
    else:
        B(j, -1.15, -.95, 1.15, 2.95, 'b98a58', .012)
        B(j, -.55, 1.15, .55, 2.45, 'f6f4ec' if party else '9fd0de', .010)
        if party:
            T(j, 'RIP', 0, 1.98, .56, 'd0342c')
            T(j, '(SOON)', 0, 1.50, .28, 'd0342c')
        P(j, ell(.92, .75, .08, .08), 'd8c070')
    B(j, 1.6, 1.7, 2.45, 2.35, 'f6f4ec', .016)
    T(j, '204', 2.02, 2.02, .42, '2c6a8a')
    B(j, -5.9, .9, -3.7, 2.7, 'f2ead6', .022)
    T(j, 'VISITING HOURS', -4.8, 2.38, .28, '2c6a8a')
    T(j, 'WHENEVER YOU PAY', -4.8, 1.98, .28, 'd0342c')
    for i in range(3):
        B(j, -5.6, 1.62 - i * .20, -4.1 - .3 * (i % 2), 1.66 - i * .20, '8a8a8a', 0)
    B(j, 4.6, -1.25, 6.2, 2.9, '3a7a9a', .026), B(j, 4.75, -1.10, 6.05, .15, '2f6684', .010)
    T(j, 'HOPE', 5.4, -.62, .42, 'f6e27a')                                 # a machine that sells hope
    B(j, 4.75, 1.0, 5.75, 2.75, '1f3440', .008)
    for r in range(4):
        for i in range(3):
            B(j, 4.83 + i * .30, 1.12 + r * .40, 5.05 + i * .30, 1.38 + r * .40, ('d8402f', 'e8b428', '4aa850', 'c85a98')[(i + r) % 4], .006)
    T(j, '$14', 5.98, 2.2, .24, 'f6f4ec')
    if party:
        for x, y, a, s, c, w in ((-7.4, 1.9, 4, "GOODBYE BRAYDEN", 'f6e27a', 2.1), (3.55, 2.95, -5, 'FRIDAY', 'f0b0a8', 1.3), (7.3, 1.6, -6, 'ONE LAST GAME', 'b8e0c0', 1.9), (-2.9, 2.6, 7, 'PRAY OR PAY', 'f0ecdc', 1.5)):
            q = joint(j, (x, y, .2))
            q.rotation_euler[2] = np.radians(a)
            B(q, -w / 2, -.32, w / 2, .32, c, .016)
            T(q, s, 0, 0, .34, '3a3040')
        for i in range(16):                                                 # candles, flowers, bears
            x = -7.4 + i * .52 + (5.4 if i > 7 else 0)
            y = -1.22 - .12 * (i % 3)
            if i % 3 == 0:
                B(j, x, y, x + .13, y + .34, 'f4f0e0', .008)
                P(j, ell(x + .065, y + .43, .05, .09), 'f0a030', .006)
            elif i % 3 == 1:
                P(j, ell(x + .1, y + .14, .16, .17), 'a86a3a', .008)
                P(j, ell(x + .1, y + .36, .13, .12), 'a86a3a', .008)
                for s in (-1, 1):
                    P(j, ell(x + .1 + s * .10, y + .46, .05, .05), 'a86a3a', .006)
            else:
                for q in range(3):
                    B(j, x + q * .08, y, x + q * .08 + .02, y + .3, '4a8a3c', 0)
                    P(j, ell(x + q * .08 + .01, y + .33, .06, .06), ('d8402f', 'f0c838', 'c85a98')[q], .006)
    return j


def placards(j, xs, y, k, pose, z, stick=2.2):
    W = ('DIE HAPPY|BRAYDEN', 'I SENT|$40', 'RIP|(SOON)', 'HONK IF|YOU CARED', 'ANY MINUTE|NOW', 'ONE LAST|GAME', 'BRAYDEN|IS 27', 'HE HAD|A CIVIC')
    for i, x in enumerate(xs):
        s = W[(i * 3 + 1 + int(abs(y) * 3)) % len(W)]
        q = joint(None, (x, y + .16 * ((i + pose) % 2), z + i * .01))
        q.rotation_euler[2] = np.radians(((i * 5) % 7 - 3) * 2.2 * (1 if pose % 2 else -1))
        B(q, -.05 * k, -stick * k, .05 * k, 0, 'b08a5a', .012)
        B(q, -1.0 * k, -.55 * k, 1.0 * k, .55 * k, ('f6f2e2', 'f6e27a', 'f0b0a8', 'b8dcea')[i % 4], .018)
        r = s.split('|')
        for n, t in enumerate(r):
            T(q, t, 0, (.22 - n * .44) * k if len(r) > 1 else 0, .36 * k, ('d0342c', '2a2a40')[n % 2])


def held(x, y, k, s, c, skin, z, a=0):
    """A piece of cardboard in front of the chest, both hands on it."""
    q = joint(None, (x, y, z))
    q.rotation_euler[2] = np.radians(a)
    P(q, poly((-.74 * k, -.42 * k), (.70 * k, -.45 * k), (.76 * k, .40 * k), (-.70 * k, .43 * k)), c, .018)
    r = s.split('|')
    for n, t in enumerate(r):
        T(q, t, 0, (.17 - n * .35) * k if len(r) > 1 else 0, min(.34, 1.9 / max(4, len(t)) * .62) * k, ('c8302a', '2a2a48')[(n + len(s)) % 2])
    for h in (-1, 1):
        P(q, ell(h * .74 * k, -.12 * k, .15 * k, .17 * k), skin, .012)
        for i in range(3):
            P(q, ell(h * (.60 + .0 * i) * k, (-.03 - i * .09) * k, .09 * k, .045 * k), skin, .006)


HELD = ('WILL CRY|FOR LIKES', 'BRAYDEN|IS 27', 'ANY DAY|NOW', 'HERE FOR|CLOSURE', 'GO TO|THE LIGHT', 'WE LOVE U|BRANDON', 'HE HAS|A DOG')


def mob(pose=0, front=0):
    """Everybody who sent money. front=0: their backs, between us and the door; front=1: their faces. pose 0/1: waiting, 2: eyes covered, 3/4: cheering."""
    j = BASE(4 if not front else -3)
    n = 0
    for r, (y, k) in enumerate(((-4.9, .92), (-6.2, 1.12)) if not front else ((-1.55, .66), (-2.7, .84), (-4.2, 1.05))):
        xs = np.arange(-9.3 + (r % 2) * .85 * k, 9.6, (1.95 if not front else 1.72) * k)
        if not front and r == 0:
            xs = [x for x in xs if abs(x) > 3.4]
        for i, x in enumerate(xs):
            w = CROWD[(i * 3 + r * 7 + 2) % len(CROWD)]
            w = dict(WOMAN='C3', MAN='C5').get(w, w)                 # those two speak, right in front (scene 8)
            up = pose >= 3
            h = pose == 2
            card_ = front and not h and (i * 2 + r) % 5 == (0 if r < 2 else 3)
            person(w, x, y + (.25 * ((i + pose) % 2) if up else 0), view='front' if front else 'back', k=k, z=(-2.5 if front else 4) + r * 2 + i * .1,
                   arms=None if h else (8, 8) if card_ else ((150, 118), (118, 150))[(i + pose) % 2] if up else ((10, 10), (10, 100), (100, 10))[(i + r) % 3], blink=int(h), emo='worried' if h else 'happy' if up else ('worried', 'calm', 'sad')[(i + r) % 3],
                   m='ee' if h else 'yell' if up else ('shut', 'talk', 'o')[(i + pose * 2 + r) % 3], tilt=((i * 5 + pose * 3) % 7 - 3) * (1.2 if not up else 2.6))
            if h:                                                # hands on the eyes, everybody
                e = joint(None, (x, y + 3.26 * k, -2.5 + r * 2 + i * .1 + .53))
                e.scale = (k * .94, k, 1)
                eyes_shut(e, w)
            if card_:
                held(x, y + (.25 * ((i + pose) % 2) if up else 0) + 1.86 * k, k * .92, HELD[(i + r * 2) % len(HELD)], ('f4f0e0', 'c89a62', 'f0e06a', 'b98650')[(i + r) % 4], WHO[w]['skin'], -2.5 + r * 2 + i * .1 + .30, (-5, 4, -2)[(i + pose) % 3])
            n += 1
        if front and r == 2:                                       # signs stand behind everybody: nothing over a face
            placards(j, np.arange(-8.2, 9, 2.75), 3.05, 1.12, pose, -5.5)
        if not front and r == 0:
            placards(j, [-7.15, -4.25, 4.52, 7.3], 2.55, .72, pose, 3.2, 5.2)      # high up, the sticks in the gaps between the faces
    return j


def card(text='THREE DAYS LATER', c='e8b428', c2='c85a2c'):
    """A title made of torn paper."""
    j = BASE()
    B(j, -13, -9, 13, 9, c, 0)
    for i in range(9):
        a = np.radians(i * 40 + 6)
        b = np.radians(i * 40 + 24)
        P(j, poly((0, 0), (16 * np.cos(a), 16 * np.sin(a)), (16 * np.cos(b), 16 * np.sin(b))), tone(c, 1.10), .010)
    torn(j, -13, 13, 1.35, -1.35, c2, .10, 5)
    torn(j, -13, 13, -1.25, -1.9, 'f1ece0', .06, 7)
    B(j, -13, -9, 13, -1.45, c, 0) if 0 else None
    T(j, text, 0, .0, 1.75, 'fbf6e6')
    return j


def endcard():
    j = BASE()
    B(j, -13, -9, 13, 9, '17181f', 0)
    T(j, 'MEME ROYALE', 0, 1.15, 1.35, 'f6cf3c')
    T(j, 'REAL GAME. FAKE BRAYDEN.', 0, .05, .52, 'f6f2dc')
    T(j, 'THIS IS A PARODY. THE BOSSES ARE PAPER AND THEIR VOICES ARE MADE UP.', 0, -1.35, .36, 'b4b6c0')
    T(j, 'NOBODY HERE WORKS FOR, OR IS LIKED BY, THESE COMPANIES.', 0, -1.90, .36, 'b4b6c0')
    return j


def bike1():
    bike(BASE(1), 0, 0, 1.0, 0)


def bit(c='d8402f'):
    """One piece of confetti."""
    P(BASE(1), poly((-.10, -.06), (.09, -.07), (.10, .06), (-.08, .07)), c, .008)


def hall_rev(name='EXIT'):
    """The corridor the other way."""
    j = BASE()
    sheets(j, 'b4c4c8', -1.0, 9, (-13, -3.4, 1.6, 6.0, 13))
    B(j, -13, -.95, 13, .10, '84a0a8', .012)
    B(j, -13, .10, 13, .22, 'eeeadb', .008)
    P(j, poly((-13, 9), (-13, 3.65), (13, 3.65), (13, 9)), 'dfe2da', .024)
    grid(j, ROWS, 'b0b2ac', chk=1.06, seed=7)
    B(j, -2.1, -.95, 2.1, 3.15, '6a7c84', .028)
    B(j, -1.9, -.95, 1.9, 3.0, '3a4a54', .008)
    P(j, poly((-1.9, -.95), (1.9, -.95), (1.1, -.2), (-1.1, -.2)), '5a6a72', .006)
    B(j, -.9, 3.25, .9, 3.75, '2f7a4a', .020)
    T(j, name, 0, 3.50, .42, 'f4f6ee')
    for x, c, s in ((-5.4, 'f2ead6', 'CASHIER'), (5.4, 'f6e27a', 'TIP YOUR DOCTOR')):
        B(j, x - 1.2, 1.3, x + 1.2, 2.3, c, .020)
        T(j, s, x, 1.80, .38, 'd0342c')
    return j


def civic():
    """Brayden's car, sold."""
    from clutter import car
    car(BASE(1), 0, 0, 1.0, '8fa4b4', 1, 0)


def truck():
    """Dad's."""
    q = BASE(1)
    P(q, smooth((-2.05, .30), (-2.05, 1.02), (-.42, 1.02), (-.30, 1.72), (.72, 1.74), (1.10, 1.08), (1.98, .96), (2.05, .30), (0, .24)), 'b03a2c', .024)
    B(q, -1.98, .98, -.42, 1.10, '8a2a20', .008)
    P(q, poly((-.18, 1.14), (-.12, 1.60), (.62, 1.60), (.88, 1.14)), 'b0d8e2', .008)
    P(q, ell(.30, 1.32, .15, .17), 'e6bc98', .006), B(q, .14, 1.10, .48, 1.20, '1d1e24', .004), P(q, smooth((.14, 1.38), (.16, 1.52), (.30, 1.54), (.46, 1.48), (.44, 1.38)), '2c2622', .004)
    B(q, 1.84, .66, 2.05, .84, 'fbeeb0', .006), B(q, -2.06, .66, -1.92, .84, 'd0342c', .006), B(q, -.42, .36, -.40, 1.0, '7a241a', 0)
    T(q, 'DAD', -1.25, .66, .30, 'f4e4c8')
    for a in (-1.25, 1.25):
        P(q, ell(a, .30, .42, .42), '1c1c20', .012), P(q, ell(a, .30, .20, .20), 'b8bcc0', .006)


def counter(s='4', gone=0):
    """PLAYERS ONLINE, made longer and longer. 0, 0 = the middle of the sign. gone=1: the last digit has left."""
    j = BASE(1)
    n = [c for c in s]
    w = [.24 if c == ',' else .62 for c in n]
    h = max(1.45, sum(w) / 2 + .42)
    B(j, -h, -.85, h, .85, '23272e', .030, .08)
    T(j, 'PLAYERS ONLINE', 0, .52, .27, 'f0e8d0')
    B(j, -h + .30, -.70, h - .30, .30, '1a1c22', .006)
    x = -sum(w) / 2
    for i, (c, d) in enumerate(zip(n, w)):
        if c != ',':
            B(j, x + .02, -.64, x + d - .02, .24, '0c0d11' if gone and i == len(n) - 1 else '26282f', .008)
        if gone and i == len(n) - 1:
            for a, b in ((.08, .16), (d - .08, .16), (.08, -.56), (d - .08, -.56)):
                P(j, ell(x + a, b, .025, .025), '6a6e78', 0)
        else:
            T(j, c, x + d / 2, -.20 if c != ',' else -.34, .92 if c != ',' else 1.1, 'ff4a34')
        x += d
    if h > 1.5:                                                    # it was not built for this
        for s_ in (-1, 1):
            P(j, poly((s_ * 1.30, .90), (s_ * 1.62, .86), (s_ * 1.60, .70), (s_ * 1.28, .74)), 'ece2b4', .010), P(j, poly((s_ * 1.30, -.74), (s_ * 1.62, -.70), (s_ * 1.60, -.88), (s_ * 1.28, -.90)), 'ece2b4', .010)
    return j


def digit():
    """What he takes with him."""
    j = BASE(3)
    B(j, -.29, -.44, .29, .44, '26282f', .016), T(j, '0', 0, 0, .92, 'ff4a34')


def home():
    """Brayden's living room. One adult lives here, and a dog."""
    from clutter import at as at_, crack, frame, ln, mug, outlet, plant, shelf, switch
    j = BASE()
    sheets(j, 'c8a878', -1.4, 9, (-13, -4.0, 1.4, 13))
    B(j, -13, -1.4, 13, -1.12, 'ece4d0', .012)
    P(j, poly((-13, -1.4), (13, -1.4), (13, -9), (-13, -9)), '8a6040', .010)
    for i, y in enumerate((-1.9, -2.6, -3.5, -4.6)):
        B(j, -13, y - .012, 13, y, '74502f', 0)
    B(j, -5.6, .55, -2.9, 3.1, 'f0ecdc', .026), B(j, -5.44, .70, -3.06, 2.95, '2c3a62', .006), B(j, -4.28, .70, -4.22, 2.95, 'f0ecdc', .006)
    P(j, ell(-3.6, 2.45, .20, .20), 'f2ecc4', .004)
    for x, h in ((-5.4, 1.5), (-5.0, 1.9), (-4.6, 1.35), (-4.1, 1.7), (-3.6, 1.4)):
        B(j, x, .70, x + .36, h, '1c2846', .004)
        for a in range(2):
            B(j, x + .06 + a * .15, h - .30, x + .13 + a * .15, h - .20, 'f0d88a', 0)
    frame(j, 2.1, 1.35, 1.2, .95, 'hill'), shelf(j, 4.0, -.2, 1.9, 2.9, 3, '7a5230', 4), outlet(j, -2.2, -.75, .8), switch(j, 3.55, .6)
    B(j, .3, 1.55, 1.35, 2.45, 'f4f0e2', .016), T(j, 'WORLD\'S', .82, 2.14, .20, '3a3f55'), T(j, 'OKAYEST', .82, 1.90, .22, 'd0342c'), T(j, 'EMPLOYEE', .82, 1.66, .20, '3a3f55')
    B(j, -3.0, -2.35, -2.90, 1.35, '5a5e66', .010), P(j, poly((-3.45, 1.25), (-2.45, 1.25), (-2.68, 2.0), (-3.22, 2.0)), 'f6e2a0', .018)
    P(j, ell(0, -3.15, 4.4, .72), '9a4a3a', .012), P(j, ell(0, -3.15, 4.0, .60), 'b05a46', .006)
    P(j, smooth((-2.5, -2.4), (-2.6, -.2), (-2.2, .35), (2.2, .35), (2.6, -.2), (2.5, -2.4)), '4a6a86', .030)
    for x in (-1.6, 0, 1.6):
        B(j, x - .008, -1.4, x + .008, .28, '38546c', 0)
    return j


def sofa_f():
    """The seat, his knees under a blanket, the arms."""
    j = BASE(1)
    B(j, -2.3, -2.5, 2.3, -1.25, '4a6a86', .026, .12), B(j, -2.2, -1.62, 2.2, -1.10, '57799a', .020, .12)
    P(j, smooth((-1.05, -.95), (-1.35, -1.5), (-1.25, -2.35), (1.25, -2.35), (1.35, -1.5), (1.05, -.95), (0, -.82)), 'c8a04a', .024)
    for i, y in enumerate((-1.35, -1.75, -2.15)):
        B(j, -1.24, y, 1.24, y + .09, 'e8d49a', 0)
    for s in (-1, 1):
        P(j, smooth((s * 2.05, -2.55), (s * 2.02, -.95), (s * 2.35, -.70), (s * 2.70, -.95), (s * 2.68, -2.55)), '54759a', .026)
        B(j, min(s * 2.15, s * 2.4), -2.72, max(s * 2.15, s * 2.4), -2.52, '3a2a20', .006)
    return j


def dog(n=0):
    """The dog. n=1: ears up. 0, 0 = where it lies."""
    j = BASE(2)
    P(j, smooth((-.62, 0), (-.70, .42), (-.30, .66), (.40, .62), (.78, .34), (.72, 0)), 'c88a4a', .020)
    P(j, smooth((.66, .30), (1.02, .62), (1.06, .82), (.88, .70), (.60, .46)), 'c88a4a', .012)
    for x in (-.52, -.18, .42):
        P(j, ell(x, .02, .20, .09), 'e8c08a', .010)
    q = joint(j, (-.50, .82, .05))
    P(q, ell(0, 0, .46, .42), 'd49a58', .020)
    P(q, ell(-.04, -.14, .27, .20), 'f0d8b0', .008), P(q, ell(-.04, -.05, .085, .06), '2a2220', .004), B(q, -.045, -.24, -.035, -.10, '2a2220', 0)
    for s in (-1, 1):
        P(q, ell(s * .19 - .02, .12, .12, .13), 'f6f4ee', .006), P(q, ell(s * .17 - .03, .11, .035, .04), '1c1a1f', 0)
        P(q, smooth((s * .30, .30), (s * .52, .44 if n else .20), (s * .62, .62 if n else -.18), (s * .42, .34 if n else -.12), (s * .36, .14)), '9a6230', .012)
    B(q, -.24, -.42, .22, -.33, 'd0342c', .006), P(q, ell(0, -.45, .06, .06), 'e8c03a', .004)
    return j


# ================================================================ things to hold (0, 0 = the hand)
def mitts(who='PEPE'):
    """Two arms up, two hands flat on the eyes. 0, 0 = the middle of the head."""
    return eyes_shut(BASE(1), who)


def eyes_shut(j, who):
    small = who not in WHO
    if small:
        import puppets as U
        coat, skin = U.COAT[who], U.SKIN[who]
    else:
        coat, skin = WHO[who].get('vest') or WHO[who]['top'], WHO[who]['skin']
    for q in (-1, 1):                                            # elbows out
        a, m_, b, w = np.array((q * .74, -.98)), np.array((q * 1.16, -.62)), np.array((q * .46, -.10)), .16
        for n, (c, d) in enumerate(((a, m_), (m_, b))):
            t = (d - c) / np.hypot(*(d - c))
            v = np.array((-t[1], t[0])) * w
            P(j, smooth(c + v - t * .02, c - v - t * .02, d - v * (1.0 if n == 0 else 1.1) + t * (.06 if n == 0 else 0), d + v * (1.0 if n == 0 else 1.1) + t * (.06 if n == 0 else 0)), coat, .014)
        P(j, ell(q * .33, .10, .27, .31, -q * 14), dk(skin, .95), .016)
        for i in (-1, 0, 1):
            B(j, q * .33 + i * .11 - .008, .16, q * .33 + i * .11 + .008, .36, dk(skin, .72), 0)
    return j


def prop(what='phone'):
    j = BASE(1)
    if what in ('hat', 'hatL', 'hatR'):                          # Pepe's, when it is not on Pepe; L, R: carried by the edge of its brim, on that side of the hand
        from puppets import hat
        hat(j if what == "hat" else joint(j, (.98 if what == 'hatR' else -.98, -.64, 0)))
    if what == 'phone':
        B(j, -.17, -.10, .17, .52, '24262e', .016, .05)
        B(j, -.13, -.04, .13, .46, '8ad8e8', .006)
    if what in ('texting', 'silver'):                                       # held in both hands (his left one carries it), its back to us
        B(j, -.76, -.04, .10, .40, 'e8904a' if what == 'texting' else 'eceef2', .016, .06)
        B(j, -.71, .07, -.42, .35, 'c86f30' if what == 'texting' else 'c2c7d0', .010, .05)
        for x, y in ((-.635, .28), (-.50, .28), (-.565, .15)):
            P(j, ell(x, y, .055, .055), '2a2c34', .006)
        P(j, ell(-.16, .18, .075, .085), 'f6d0a8' if what == 'texting' else 'aab0bc', .006)
    if what == 'seeker':
        B(j, -.19, -.10, .19, .58, '2c5a5a', .016, .06)
        B(j, -.14, -.04, .14, .52, '6ae0b0', .006)
    if what == 'folder':                                         # held by its lower edge: the arm must not cross the words
        j = joint(j, (.34, .60, 0))
        P(j, poly((-.75, -.35), (.62, -.45), (.72, .62), (-.66, .70)), 'd8b468', .020)
        for i in range(6):
            P(j, poly((-.70 + i * .012, -.28 + i * .02), (.62 + i * .014, -.38 + i * .02), (.70 + i * .014, .64 + i * .02), (-.62 + i * .012, .72 + i * .02)), ('f6f4ec', 'e4e0d2')[i % 2], .010)
        P(j, poly((-.78, -.42), (.60, -.52), (.70, .52), (-.68, .60)), 'e0c078', .018)
        T(j, 'SEARCH', -.02, .27, .50, 'c8302a'), T(j, 'HISTORY', -.03, -.17, .50, 'c8302a')
    if what == 'page':
        P(j, poly((-.45, -.5), (.40, -.55), (.46, .55), (-.40, .60)), 'f6f4ec', .012)
        for i in range(6):
            B(j, -.32, .40 - i * .15, .28 - .1 * (i % 3), .43 - i * .15, '8a8a90', 0)
    if what == 'smoothie':
        P(j, poly((-.18, -.25), (.18, -.25), (.24, .42), (-.24, .42)), 'e87aa8', .016)
        P(j, ell(0, .42, .25, .10), 'f8c8dc', .010)
        P(j, poly((.05, .40), (.11, .40), (.26, .92), (.20, .92)), 'd8402f', .008)
    if what == 'pudding':
        P(j, poly((-.20, -.12), (.20, -.12), (.26, .24), (-.26, .24)), 'f4f2ea', .016)
        P(j, ell(0, .25, .26, .09), '6a4024', .010)
        P(j, poly((.05, .22), (.09, .22), (.30, .66), (.24, .68)), 'c8ccd0', .008)
    if what == 'water':
        P(j, poly((-.16, -.20), (.16, -.20), (.19, .40), (-.19, .40)), 'e4f2f6', .014)
        P(j, poly((-.155, -.18), (.155, -.18), (.175, .22), (-.175, .22)), '9ad0e4', .006)
    if what == 'mic':
        P(j, poly((-.06, -.30), (.06, -.30), (.09, .20), (-.09, .20)), '2a2c34', .012)
        P(j, ell(0, .32, .15, .17), '5a5e6a', .012)
        B(j, -.14, -.02, .14, .20, 'c8241e', .012)
        T(j, '6', 0, .09, .20, 'ffffff')
    if what == 'marker':
        B(j, -.05, -.10, .05, .42, '2c4fa0', .010, .03)
    if what == 'shirts':
        for i, (c, a) in enumerate((('f4f2ea', 10), ('f0b0a8', -8), ('f6e27a', 2))):
            q = joint(j, (.05 * i, -.10 + .05 * i, .01 * i))
            q.rotation_euler[2] = np.radians(a)
            P(q, poly((-.42, .42), (-.16, .50), (0, .42), (.16, .50), (.42, .42), (.62, .10), (.42, .0), (.36, .10), (.36, -.62), (-.36, -.62), (-.36, .10), (-.42, .0), (-.62, .10)), c, .016)
        T(q, "DON'T", 0, .14, .20, 'c8302a')
        T(q, 'LOOK', 0, -.10, .20, 'c8302a')
        T(q, '$40', 0, -.42, .22, '2a2a40')
    if what == 'box':                                            # what a retired man takes home
        for a in (-26, 0, 24):
            P(j, smooth((-.30, .45), (-.30 + a * .012 - .10, .95), (-.30 + a * .022, 1.42), (-.30 + a * .012 + .14, .95)), ('4a8a3c', '5a9c48', '3f7a34')[(a + 26) // 25], .012)
        P(j, poly((-.55, .28), (-.05, .28), (-.10, .62), (-.50, .62)), 'f2efe8', .014)
        q = joint(j, (.38, .52, 0))
        q.rotation_euler[2] = np.radians(-9)
        B(q, -.24, -.30, .24, .34, '2c2e36', .014), B(q, -.18, -.24, .18, .28, 'a9d6ea', .004), P(q, ell(0, -.02, .10, .12), 'f0ccb0', .004), P(q, ell(0, .08, .11, .06), 'd9d8d6', .004)
        P(j, poly((-.80, -.52), (.80, -.52), (.86, .40), (-.86, .40)), 'c49a62', .024)
        P(j, poly((-.86, .40), (.86, .40), (.84, .26), (-.84, .26)), 'd8b078', .008)
        T(j, "TIM'S STUFF", 0, -.44, .24, '3a3028')
    if what == 'plug':                                           # not a charger
        P(j, smooth((-.10, -.10), (-.55, -.45), (-.40, -1.0), (-.95, -1.35), (-.90, -1.43), (-.30, -1.06), (-.45, -.50), (-.04, -.18)), '2a2c34', .006)
        B(j, -.17, -.12, .17, .26, 'f0ede2', .014, .05)
        for a in (-.10, .05):
            B(j, a, .26, a + .05, .48, 'b8bcc0', .004)
    if what == 'tvset':
        B(j, -.95, -.45, .95, .72, '22242c', .024, .05), B(j, -.84, -.34, .84, .62, '3a4a5a', .004), B(j, -.95, .40, -.55, .60, 'f6e27a', .008), T(j, 'SOLD', -.75, .455, .13, 'c8302a')
    if what == 'drawer':
        B(j, -.80, -.60, .80, .70, '9a9ca8', .024)
        for i in range(3):
            B(j, -.70, -.52 + i * .40, .70, -.18 + i * .40, 'dcdcd8', .010), B(j, -.16, -.38 + i * .40, .16, -.32 + i * .40, '7a7e88', .004)
    if what == 'posy':
        P(j, poly((-.20, -.25), (.20, -.25), (.26, .25), (-.26, .25)), 'c87a94', .014)
        for i, (a, b) in enumerate(((-.28, .55), (0, .72), (.28, .55), (-.14, .42), (.16, .44))):
            P(j, ell(a, b, .15, .15), ('d8402f', 'f0c838', 'f4f0e2')[i % 3], .010), P(j, ell(a, b, .05, .05), 'e8a030', 0)
    if what == 'pencil':
        B(j, -.04, -.05, .04, .40, '3a3040', .008)
    return j


import clutter
clutter.dress(globals())


# ================================================================ something to sit on. 0, 0 = where a sitting meme's origin goes; the floor is .56 below (SEAT in show.py)
def seat(what='office', c='2f333c', wide=0):
    """Drawn behind whoever sits: back, cushion, legs. wide: a bench for two (the second place at +wide)."""
    j = BASE(1)
    f = -.56
    if what == 'office':                                         # tape on the back, wheels
        P(j, smooth((-.72, .15), (-.86, 1.10), (-.62, 1.62), (.62, 1.62), (.86, 1.10), (.72, .15)), c, .026)
        P(j, smooth((-.58, .35), (-.68, 1.08), (-.50, 1.46), (.50, 1.46), (.68, 1.08), (.58, .35)), tone(c, 1.25), .008)
        P(j, poly((.42, 1.02), (.80, 1.16), (.78, 1.30), (.40, 1.16)), 'b4b8bc', .006)
        for s in (-1, 1):
            B(j, s * .84 - .07, .10, s * .84 + .07, .52, '5a5e66', .008), B(j, s * .84 - .13, .50, s * .84 + .13, .60, c, .014, .04)
        B(j, -.07, f + .12, .07, -.05, '6a6e74', .006)
        for a in (-.62, -.24, .24, .62):
            P(j, poly((-.05, f + .20), (.05, f + .20), (a + .05, f + .08), (a - .05, f + .08)), '5a5e66', .005), P(j, ell(a, f + .05, .07, .07), '22242a', .005)
        P(j, smooth((-.86, -.12), (-.90, .10), (-.78, .24), (.78, .24), (.90, .10), (.86, -.12)), c, .024)
    if what == 'plastic':                                        # waiting rooms everywhere
        for s in (-1, 1):
            B(j, s * .56 - .04, f, s * .56 + .04, .05, '6a6e74', .008)
        P(j, smooth((-.66, .20), (-.78, 1.0), (-.60, 1.42), (.60, 1.42), (.78, 1.0), (.66, .20)), c, .026)
        P(j, smooth((-.30, 1.02), (-.30, 1.16), (.30, 1.16), (.30, 1.02)), dk(c, .6), .004)
        P(j, smooth((-.80, -.10), (-.80, .16), (-.68, .26), (.68, .26), (.80, .16), (.80, -.10)), dk(c, .85), .022)
    if what == 'sofa':                                           # Apple: one long grey thing without a single button
        w = wide + .95
        for x in (-.75, wide + .75):
            B(j, x - .05, f, x + .05, -.1, 'b98a58', .008)
        B(j, -.95, .05, w, 1.25, c, .030, .16), B(j, -.95, -.26, w, .24, tone(c, 1.10), .026, .10)
        B(j, wide / 2 - .010, -.22, wide / 2 + .010, 1.18, dk(c, .8), 0)
        for x in (-1.10, w - .10):
            B(j, x, -.30, x + .25, .66, tone(c, .95), .024, .08)
    if what == 'bag':
        P(j, smooth((-1.05, f), (-1.12, .20), (-.80, 1.05), (0, 1.32), (.80, 1.05), (1.12, .20), (1.05, f)), c, .030)
        for a in (-.55, .55):
            P(j, smooth((a, 1.08), (a * 1.35, .5), (a * 1.45, -.2), (a * 1.38, .5)), dk(c, .75), 0)
    return j


def ladder():
    """Tim brought it. 0, 0 = the step he stands on; the floor is 1.72 below."""
    j = BASE(1)
    for s in (-1, 1):
        P(j, poly((s * .50, .95), (s * .60, .95), (s * .92, -1.72), (s * .80, -1.72)), 'd8a83c', .014)
    for i in range(5):
        y = -1.42 + i * .355
        w = .50 + (.95 - y) * .118
        B(j, -w, y - .05, w, y + .05, 'c89430', .014)
    B(j, -.60, .92, .60, 1.04, 'd8402f', .014)
    B(j, -.52, -.05, .52, .06, 'e8c050', .014)
    return j

