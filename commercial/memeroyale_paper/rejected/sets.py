"""The places, out of paper. Everything faces the camera; a floor is a flat strip. Sets of one scene stand side by side, 40 apart."""
from cut import N, arc, blob, box, ell, joint, math, np, rbox, sheet, star, word
g = np.random.default_rng(8)


def back(x0, wall, floor, y=-1.6, base=None):
    j = joint(None, (x0, 0, -30))
    sheet(j, box(-14, -9, 14, 9), wall, sh=0)
    sheet(j, box(-14, -9, 14, y), floor)
    if base:
        sheet(j, box(-14, y, 14, y + .28), base)
    return j


def at(j, x, y, z=0):
    return joint(j, (x, y, z))


def sign(j, x, y, w, h, s, c='f7f1df', ink='22222a', size=.5, rot=0, z=0, tape=True):
    k = at(j, x, y, z)
    k.rotation_euler[2] = math.radians(rot)
    sheet(k, box(-w / 2, -h / 2, w / 2, h / 2), c)
    L = s.split('\n')
    for i, q in enumerate(L):
        word(k, q, 0, ((len(L) - 1) / 2 - i) * size * 1.15, size, ink, sh=0)
    if tape:
        for q in (-1, 1):
            sheet(k, [(q * (w / 2 - .20), h / 2 + .10), (q * (w / 2 + .06), h / 2 - .12), (q * (w / 2 - .0), h / 2 - .20), (q * (w / 2 - .28), h / 2 + .02)], 'd9d2a8', sh=.01)
    return k


def skyline(j, x0, x1, y0, cols, seed=3, top=2.6, lit='ffd26a', win=True):
    q = np.random.default_rng(seed)
    x = x0
    while x < x1:
        w, h = q.uniform(.7, 1.3), q.uniform(.8, top)
        w = min(w, x1 - x)
        sheet(j, box(x, y0, x + w, y0 + h), cols[int(q.integers(len(cols)))])
        if win and w > .4:
            for a in np.arange(x + .16, x + w - .2, .28):
                for b in np.arange(y0 + .2, y0 + h - .25, .34):
                    if q.uniform() < .45:
                        sheet(j, box(a, b, a + .13, b + .18), lit, sh=0)
        x += w


def phone(j, w=.9, h=1.7, body='22222a', screen='8fd0ea', txt=None):
    sheet(j, rbox(-w / 2, -h / 2, w / 2, h / 2, w * .14), body)
    o = sheet(j, rbox(-w * .43, -h * .45, w * .43, h * .45, w * .09), screen, sh=0)
    if txt:
        word(j, txt, 0, 0, w * .4, 'ffffff', sh=0)
    return o


def flames(x, y, w, h, z, n=3, seed=1, cols=('d9391f', 'f07a22', 'f9c53a')):
    """n drawings of one fire, to be swapped."""
    o = []
    for k in range(n):
        q, r = np.random.default_rng(seed * 10 + k), []
        for c, s in zip(cols, (1, .72, .42)):
            m = max(3, int(w / .7))
            P = [(-w / 2, 0)]
            for i in range(m):
                a = -w / 2 + w * i / m
                P += [(a + w / m * q.uniform(.3, .7), h * s * q.uniform(.55, 1.05)), (a + w / m * .98, h * s * q.uniform(.12, .34))]
            P[-1] = (w / 2, 0)
            r += sheet(j_ := joint(None, (x, y, z)), P, c, sh=.03 if s == 1 else 0)
        o.append(r)
    return o


def coffee(j):
    sheet(j, ell(.23, .20, .13, .13), 'f7f4ea')
    sheet(j, box(-.20, 0, .20, .42), 'f7f4ea')
    sheet(j, box(-.20, .16, .20, .24), 'c8332e', sh=0)


# ------------------------------------------------------------ 1 / 7
def office(x0=0, fire=False):
    j = back(x0, 'b04a2c' if fire else 'b7b089', '6d3a28' if fire else '7b6a58', -1.7, '7a2f20' if fire else '8d8765')
    q = at(j, -.2, 2.3)                                                          # window
    sheet(q, box(-1.75, -1.35, 1.75, 1.35), 'efe9d6')
    sheet(q, box(-1.6, -1.2, 1.6, 1.2), '26305e' if fire else '9ccbe0', sh=0)
    skyline(q, -1.6, 1.6, -1.2, ('3a4478', '2f3868') if fire else ('6f93ad', '5f829c'), 5, 1.6)
    sheet(q, box(-.05, -1.2, .05, 1.2), 'efe9d6')
    sheet(q, box(-1.6, -.05, 1.6, .05), 'efe9d6')
    q = at(j, 4.0, 2.25)                                                         # the plan
    sheet(q, box(-1.6, -1.25, 1.6, 1.25), '8a8f98')
    sheet(q, box(-1.48, -1.13, 1.48, 1.13), 'f7f7f2', sh=0)
    word(q, 'THE PLAN', 0, .72, .62, 'c8332e', sh=0)
    for i, w in enumerate(('1. MAKE GAME', '2. ????', '3. NOT DIE')):
        word(q, w, -1.3, .16 - i * .48, .50, '2a3a8a', sh=0, align='LEFT')
    sign(j, -3.55, 2.55, 1.8, 2.0, 'SERVER\nDIES IN\n', size=.50, rot=-3)
    q = at(j, -3.55, 2.02)
    s15 = word(q, '0' if fire else '15', 0, .0, .95, 'c8332e', sh=0)
    s = at(j, -6.6, -1.9)                                                        # the server, hit by a bat
    sheet(s, rbox(-.95, 0, .95, 4.3, .08), '3b3f4c')
    for i in range(6):
        sheet(s, box(-.80, .3 + i * .64, .80, .78 + i * .64), '555b6b')
        for k in range(3):
            sheet(s, ell(-.55 + k * .24, .54 + i * .64, .07, .07), ('5fe08a', 'f0b040', 'e0503a')[(i + k * 2) % 3], sh=0)
    sheet(s, star(.36, 2.75, .52, 9, .55), '20222c', sh=0)
    d = at(j, 7.0, -1.7)                                                         # the door
    sheet(d, box(-.95, 0, .95, 4.4), '7a5a3c')
    sheet(d, box(-.80, .0, .80, 4.2), '94704c', sh=0)
    sheet(d, ell(-.6, 2.0, .11, .11), 'e6c050')
    word(d, 'EXIT-ISH', 0, 3.6, .46, 'f7f1df', sh=0)
    return j


def table(z=2.5):
    """Short in one leg. The Seeker does the rest."""
    j = joint(None, (0, -1.72, z))
    for x in (-4.9, 4.55):
        sheet(j, box(x, -2.2 + (.32 if x < 0 else 0), x + .35, 0), '7a5232')
    sheet(j, box(-5.5, -.05, 5.5, .30), 'a9743f')
    sheet(j, box(-5.5, -.16, 5.5, -.02), '8a5c30', sh=0)
    return j


def seeker(z=2.6, at_=(-4.72, -3.76)):
    j = joint(None, (*at_, z))
    sheet(j, rbox(-.55, -.17, .55, .17, .07), '1f8f86')
    sheet(j, rbox(-.47, -.11, .30, .11, .04), '8af0de', sh=0)
    sheet(j, ell(.42, 0, .05, .05), 'e8fffb', sh=0)
    return j


# ------------------------------------------------------------ 2 / 8
def temple(x0=0):
    j = back(x0, 'e4e8ee', 'cfd5de', -2.0, 'f7f8fa')
    for x in (-7.2, -4.6, 4.6, 7.2):
        sheet(j, box(x - .55, -2.0, x + .55, 4.2), 'f8f9fb')
        for k in (-.28, 0, .28):
            sheet(j, box(x + k - .04, -1.8, x + k + .04, 3.9), 'dde2ea', sh=0)
        sheet(j, box(x - .8, 3.8, x + .8, 4.25), 'eef1f5')
        sheet(j, box(x - .75, -2.25, x + .75, -1.9), 'eef1f5')
    for r, c in ((3.1, 'f4e6b4'), (2.5, 'f9efc8'), (1.9, 'fdf7e0')):
        sheet(j, star(0, 1.3, r, 18, .80), c, sh=0)
    q = at(j, 0, 1.3)
    phone(q, 1.75, 3.3, '3a3f4a', 'bcd8f4')
    word(q, 'NEW', 0, .45, .95, 'ffffff', sh=.01)
    word(q, '(SAME)', 0, -.45, .52, 'ffffff', sh=0)
    for x, s in ((-5.9, 'THINK\nEXPENSIVE'), (5.9, 'YOURS IS\nOLD NOW')):
        k = at(j, x, 1.6)
        sheet(k, [(-.95, 1.6), (.95, 1.6), (.95, -1.4), (0, -1.0), (-.95, -1.4)], '2c313c')
        word(k, s.split('\n')[0], 0, .52, .60 if x < 0 else .52, 'f7f8fa', sh=0)
        word(k, s.split('\n')[1], 0, -.12, .50, 'f7f8fa', sh=0)
        apple(at(k, 0, 1.12), .30)
    sheet(j, box(-14, 3.62, 14, 9), 'f8f9fb')
    word(j, 'APPLE', 0, 4.06, .80, '3a3f4a', sh=.01)
    return j


def apple(k, s):
    """A paper apple with a price sticker, ours."""
    sheet(k, blob((-.95 * s, .25 * s), (-.55 * s, .75 * s), (0, .55 * s), (.55 * s, .75 * s), (.95 * s, .25 * s), (.60 * s, -.75 * s), (0, -.70 * s), (-.60 * s, -.75 * s)), 'd8392f', sh=.01)
    sheet(k, ell(.18 * s, 1.0 * s, .30 * s, .13 * s, 35), '5aa63c', sh=0)
    sheet(k, ell(.22 * s, 0, .38 * s, .38 * s), 'f6cb45', sh=0)
    word(k, '$', .22 * s, 0, .62 * s, '22222a', sh=0)


def platform(x, y, w, z=.5):
    j = joint(None, (x, y, z))
    for i in range(3):
        sheet(j, box(-w / 2 - i * .5, -.42 * (i + 1), w / 2 + i * .5, -.42 * i), ('f8f9fb', 'e9edf2', 'dadfe7')[i])
    return j


def counter(x0, z=2.5):
    j = joint(None, (x0, 0, z))
    sheet(j, box(.2, -3.9, 6.6, -1.55), 'eef1f5')
    sheet(j, box(0, -1.70, 6.8, -1.40), 'c8a878')
    apple(at(j, 5.6, -2.6), .55)
    for i, (a, b) in enumerate((('CHARGER', '$79'), ('BOX', '$49'), ('AIR', '$29'))):
        sign(j, 1.25 + i * 1.28, -2.62, 1.12, .95, a + '\n' + b, size=.40, rot=(-3, 2, -1)[i], tape=False)
    return j


def rafters(x0, y0=14):
    """Above the ceiling: where the decisions are made."""
    j = joint(None, (x0, y0, -30))
    sheet(j, box(-14, -5.2, 14, 7), '2a2c3a', sh=0)
    for x in (-7, -2.4, 2.4, 7):
        sheet(j, [(x - .2, -5), (x + .2, -5), (x + 1.4, 7), (x + 1.0, 7)], '3b3e50')
    sheet(j, box(-14, 2.9, 14, 3.3), '3b3e50')
    for i in range(7):
        sheet(j, box(-7.5 + i * 2.3, 2.0, -7.46 + i * 2.3, 2.95), '555a70', sh=0)
        sheet(j, ell(-7.48 + i * 2.3, 1.75, .30, .30), '4a3440')
        sheet(j, rbox(-7.80 + i * 2.3, .6, -7.16 + i * 2.3, 1.5, .1), '3a4a68')
    f = joint(None, (x0, y0, 3))
    sheet(f, box(-9, -4.9, 9, -3.0), '6b4a30')
    sheet(f, box(-9, -3.2, 9, -2.9), '855f3e')
    word(j, 'SPARE PUPPETS', -5.2, 3.8, .7, '8a90a8', sh=0)
    return j


def scissors(z=6, k=1.0):
    """Two blades on one pin: returns (root, a, b). The points look down."""
    r = joint(None, (0, 60, z))
    r.scale = (k, k, 1)
    o = []
    for q in (1, -1):
        j = joint(r, (0, 0, .01 * q))
        sheet(j, [(-.30 * q, .6), (.34 * q, .6), (.40 * q, -1.0), (.05 * q, -4.6), (-.12 * q, -4.6)], 'c9ced8')
        sheet(j, [(-.22 * q, .4), (-.06 * q, .4), (.02 * q, -4.4), (-.10 * q, -4.5)], 'eef1f5', sh=0)
        sheet(j, (ell(-.95 * q, 2.35, .92, 1.15, 14 * q), ell(-.95 * q, 2.35, .56, .78, 14 * q)), 'c8332e')
        sheet(j, [(-.36 * q, .5), (.30 * q, .5), (.0, 1.75), (-.55 * q, 1.75)], 'c8332e')
        o.append(j)
    sheet(r, ell(0, 0, .20, .20), '6a707c', .05)
    return r, o[0], o[1]


# ------------------------------------------------------------ 3
def playground(x0=0):
    j = back(x0, '9fd8ee', '8ccf6a', -1.7)
    C = ('e8453c', '3f7fe0', 'f6b92c', '35a853')
    for i in range(8):
        sheet(j, box(-8 + i * 2, -1.7, -6 + i * 2, 4.6), ('b9e4f4', 'a9dcf0')[i % 2], sh=0)
    for i in range(3):
        sheet(j, ell(-6 + i * 5.5, 3.5 - .4 * (i % 2), 1.3, .45), 'f4fafc')
    for i, c in enumerate('GOOGLE'):
        word(j, c, -2.9 + i * 1.16, 3.05 + .12 * (i % 2), 1.35, C[(0, 1, 2, 3, 0, 1)[i]], sh=.05)
    q = at(j, -5.4, -1.8)                                                       # the slide
    sheet(q, box(-1.6, 0, -1.4, 4.6), '3f7fe0')
    sheet(q, box(-.8, 0, -.6, 4.6), '3f7fe0')
    for y in np.arange(.4, 4.4, .55):
        sheet(q, box(-1.5, y, -.7, y + .12), 'f6b92c', sh=0)
    sheet(q, box(-1.8, 4.3, -.4, 4.55), 'e8453c')
    sheet(q, blob((-.7, 4.35), (.2, 3.7), (1.1, 1.5), (2.2, .55), (3.4, .45), (3.4, .05), (2.0, .10), (.7, .95), (-.2, 3.1), (-.8, 3.8)), 'f6b92c')
    for i in range(3):                                                          # nap pods
        k = at(j, 5.9 - i * 0, 0) if 0 else at(j, 2.2 + i * 2.3, -1.6)
        sheet(k, ell(0, .55, .98, .80), ('e8453c', '3f7fe0', '35a853')[i])
        sheet(k, ell(.12, .52, .66, .52), '3a3f4a', sh=0)
        word(k, 'NAP', 0, 1.14, .34, 'ffffff', sh=0)
    sign(j, 4.3, 1.25, 3.0, 1.2, 'FREE LUNCH\n(WE KNOW YOUR ORDER)', size=.40, rot=-2)
    return j


def ballpit(x, y, w, z=2.8):
    j = joint(None, (x, y, z))
    q = np.random.default_rng(3)
    for r in range(3):
        for i in range(int(w / .42)):
            sheet(j, ell(-w / 2 + .25 + i * .42 + .2 * (r % 2), .62 - r * .28, .24, .24), ('e8453c', '3f7fe0', 'f6b92c', '35a853')[int(q.integers(4))], sh=.015)
    sheet(j, box(-w / 2 - .1, -1.0, w / 2 + .1, .10), 'f7f4ea')
    word(j, 'BALLS', 0, -.45, .55, 'e8453c', sh=0)
    return j


def poop(x, y, z=2.9):
    j = joint(None, (x, y, z))
    for i, (w, h) in enumerate(((.42, .16), (.31, .15), (.19, .15))):
        sheet(j, ell(0, .14 + i * .22, w, h), '7a4e2a')
    sheet(j, [(-.10, .62), (.12, .62), (.05, .90)], '7a4e2a')
    for q in (-.12, .12):
        sheet(j, ell(q, .36, .055, .07), 'ffffff', sh=0)
        sheet(j, ell(q, .36, .025, .03), '1a1a1a', sh=0)
    return j


def ceo_room(x0):
    j = back(x0, 'e9dcc4', 'b98a5c', -1.7, 'd0bf9e')
    for i in range(5):                                                          # everybody has a drawer
        for k in range(4):
            q = at(j, -7.0 + i * 1.5, -1.45 + k * 1.35)
            sheet(q, box(-.70, 0, .70, 1.28), '8d97a8' if (i + k) % 2 else '7f8a9c')
            sheet(q, box(-.52, .70, .52, 1.10), 'f7f1df', sh=0)
            word(q, ('MOMS', 'YOU', 'FROGS', 'EX', 'YOU 2', '3 A.M.', 'FEET', 'DOGS', 'RASH', 'YOU 3', 'APU', 'LIES', 'CATS', 'TAX', 'WHY', 'TOES', 'HELP', 'BOSS', 'WIFI', 'YOU 4')[i * 4 + k], 0, .89, .32, '2a2a34', sh=0)
            sheet(q, box(-.2, .36, .2, .46), '4a5262', sh=0)
    d = at(j, 6.5, -1.7)
    sheet(d, box(-1.3, 0, 1.3, 5.0), 'f7f4ea')
    sheet(d, box(-1.1, 0, 1.1, 4.8), 'c9543f', sh=0)
    sheet(d, ell(-.8, 2.2, .13, .13), 'f6cb45')
    word(d, 'PULL ONLY', 0, 3.9, .46, 'f7f4ea', sh=0)
    return j


def lock(x, y, z=.4):
    j = joint(None, (x, y, z))
    sheet(j, (ell(0, .30, .30, .36), ell(0, .30, .18, .24)), '8d97a8')
    sheet(j, rbox(-.42, -.45, .42, .30, .08), 'f6b92c')
    sheet(j, ell(0, -.05, .09, .09), '2a2a34', sh=0)
    return j


def desk(x, z=2.5, w=3.4):
    j = joint(None, (x, 0, z))
    sheet(j, box(-w / 2 + .1, -3.8, w / 2 - .1, -1.75), 'f7f4ea')
    sheet(j, box(-w / 2, -1.85, w / 2, -1.6), 'c98a4c')
    return j


def couch(x, z=.6, w=8.4):
    j = joint(None, (x, 0, z))
    sheet(j, rbox(-w / 2, -3.2, w / 2, -.9, .35), '3f7fe0')
    for i in range(4):
        sheet(j, rbox(-w / 2 + .25 + i * (w - .5) / 4, -2.9, -w / 2 + .2 + (i + 1) * (w - .5) / 4, -2.1, .2), '5a94ea')
    for q in (-1, 1):
        sheet(j, rbox(q * w / 2 - .45, -3.5, q * w / 2 + .45, -1.6, .3), '356fcc')
    return j


def callroom(x0):
    j = back(x0, '55606f', '444c5a', .2)
    sign(j, 0, 3.3, 7.4, 1.35, 'GRANDMAS TODAY: 412 / 500', 'f6cb45', size=.95)
    for x, s in ((-6.2, 'SMILE!\nTHEY CAN\nHEAR IT'), (6.2, 'THE GOVT\nNEEDS\nGIFT CARDS')):
        sign(j, x, 2.9, 2.3, 1.9, s, size=.52, rot=3 if x < 0 else -3)
    return j


def cubicles(x0, y, z, k, n, w):
    j = joint(None, (x0, y, z))
    for i in range(n):
        x = (i - (n - 1) / 2) * w
        sheet(j, box(x - w * .48, -4.2 * k, x + w * .48, .55 * k), '8d97a8')
        sheet(j, box(x - w * .48, .42 * k, x + w * .48, .58 * k), 'b4bcc8', sh=0)
        sheet(j, rbox(x - .42 * k, .50 * k, x + .10 * k, .95 * k, .05), '22222a')
    return j


def outside(x0):
    j = back(x0, '8fcfea', '9aa3ad', -1.9)
    sheet(j, box(-3.6, -1.9, 9, 4.8), 'f0f3f6')
    for i in range(5):
        for k in range(3):
            sheet(j, box(-3.0 + i * 1.9, -.6 + k * 1.75, -1.7 + i * 1.9, .55 + k * 1.75), '7fb4d0', sh=.015)
    for i, c in enumerate('GOOGLE'):
        word(j, c, -1.6 + i * 1.0, 4.35, .8, ('e8453c', '3f7fe0', 'f6b92c', '35a853')[(0, 1, 2, 3, 0, 1)[i]], sh=.03)
    t = at(j, -4.2, .8, 6)                                                       # where the slide comes out
    sheet(t, [(-.5, .3), (1.9, 1.9), (2.3, 1.0), (.2, -.75)], 'f6b92c')
    sheet(t, ell(-.18, -.22, .52, .70, 32), 'd99a1c')
    sheet(t, ell(-.18, -.22, .38, .54, 32), '3a2a10', sh=0)
    word(j, 'THANKS FOR\nYOUR DATA', -6.0, 3.0, .62, '35606f', sh=0)
    return j


# ------------------------------------------------------------ 4, 5
def basement(x0=0):
    j = back(x0, '5a5f56', '3f3c38', -1.9)
    for r in range(8):
        for i in range(9):
            sheet(j, box(-8.6 + i * 2 + (r % 2), -1.85 + r * .82, -6.68 + i * 2 + (r % 2), -1.10 + r * .82), ('646a5f', '5f645b', '6a7064')[(i + r * 2) % 3], sh=.012)
    for y in (3.6, 4.0):
        sheet(j, box(-9, y, 9, y + .16), '8a5a3a')
    q = at(j, 5.6, 2.2)
    for i in range(13):
        w, k = i // 5, i % 5
        x = -1.1 + w * .85
        sheet(q, box(x + k * .13, -.35, x + k * .13 + .05, .35) if k < 4 else [(x - .1, -.28), (x - .06, -.34), (x + .55, .28), (x + .51, .34)], 'f0efe4', sh=0)
    sign(j, -5.4, 2.35, 3.5, 1.6, 'CLOSED BETA\n(VERY CLOSED)', size=.66, rot=-2)
    sheet(j, box(-.02, 3.0, .02, 4.6), '1c1c1c', sh=0)
    sheet(j, ell(0, 2.85, .24, .28), 'ffe9a0', sh=0)
    for r, a in ((2.6, .10), (1.6, .12), (.8, .14)):
        sheet(j, ell(0, 2.85, r, r), 'ffe9a0', sh=0, a=a)
    return j


def radiator(x, y, z, k=1.0):
    j = joint(None, (x, y, z))
    j.scale = (k, k, 1)
    for i in range(7):
        sheet(j, rbox(-.72 + i * .21, 0, -.56 + i * .21, 1.0, .07), 'c9c6ba')
    for i in range(6):                                                           # chain to a wrist
        sheet(j, (ell(.80 + i * .15, .45 - .22 * math.sin(i / 5 * math.pi), .11, .075, 20 * (-1) ** i), ell(.80 + i * .15, .45 - .22 * math.sin(i / 5 * math.pi), .06, .035, 20 * (-1) ** i)), 'b4b8c0', sh=.01)
    return j


def lot(x0=0):
    j = back(x0, '232a46', '3a3f4e', -1.5)
    skyline(j, -9, 9, -1.5, ('2d3656', '313b5e', '283150'), 11, 3.6)
    sheet(j, box(-14, -1.65, 14, -1.45), '5a6072')
    for i in range(7):
        sheet(j, [(-8 + i * 2.6, -1.9), (-7.85 + i * 2.6, -1.9), (-8.5 + i * 2.6, -3.0), (-8.7 + i * 2.6, -3.0)], 'c9c9b4', sh=0)
    q = at(j, 6.0, -1.6)
    sheet(q, box(-.09, 0, .09, 5.0), '7a8090')
    sheet(q, box(-1.6, 4.9, .1, 5.05), '7a8090')
    sheet(q, [(-1.9, 4.9), (-1.0, 4.9), (.2, 0), (-3.4, 0)], 'fff0b0', sh=0, a=.16)
    sign(j, -5.9, 1.7, 2.8, 2.0, 'PARKING\n$40 / HOUR\n(CRYING $5)', 'f6cb45', size=.56)
    sheet(j, box(-5.98, -1.6, -5.82, .85), '7a8090')
    return j


def kerb(y=-3.35, z=2.2, x=0):
    j = joint(None, (x, 0, z))
    sheet(j, box(-14, y - .55, 14, y), '8d93a0')
    sheet(j, box(-14, -9, 14, y - .5), '2f3442')
    return j


def rainfield(x, z=7, n=3, w=17, h=10):
    o = []
    for k in range(n):
        q, j, r = np.random.default_rng(60 + k), joint(None, (x, 0, z)), []
        for i in range(120):
            a, b, l = q.uniform(-w / 2, w / 2), q.uniform(-h / 2, h / 2), q.uniform(.3, .6)
            r += sheet(j, [(a, b), (a + .025, b), (a - .10, b - l), (a - .125, b - l)], 'bcd0ea', sh=0, a=.55)
        o.append(r)
    return o


# ------------------------------------------------------------ 6
def lab(x0=0):
    j = back(x0, '2b2350', '1f1a3a', -1.7, '3d3270')
    for x in (-5.6, 0.0, 5.6):
        q = at(j, x, 1.25)
        sheet(q, box(-2.6, -2.5, 2.6, 2.5), '8a8fa8')
        sheet(q, box(-2.48, -2.38, 2.48, 2.38), 'f4f5f2', sh=0)
    q = at(j, -5.6, 1.25)
    for i, s in enumerate(('|0> + |1> = ???', 'SHOR: O((log N)^3)', 'ed25519 -> DEAD', 'SLEEP: 0.4 s')):
        word(q, s, -2.3, 1.7 - i * .95, .62, ('2a3a8a', '2a3a8a', 'c8332e', '1f8f56')[i], sh=0, align='LEFT')
    q = at(j, 0, 1.25)
    for i in range(6):
        for k in range(3):
            sheet(q, ell(-1.9 + i * .76, 1.6 - k * .8, .13, .13), ('9945ff', '14c784', '2a3a8a')[(i + k) % 3], sh=0)
            if i < 5:
                sheet(q, box(-1.77 + i * .76, 1.58 - k * .8, -1.27 + i * .76, 1.62 - k * .8), '2a2a34', sh=0)
    word(q, 'EASY', 1.45, -1.35, 1.1, '1f8f56', sh=0)
    q = at(j, 5.6, 1.25)                                                          # room for the solution
    word(q, 'THE HARD PART:', 0, 1.7, .72, 'c8332e', sh=0)
    k = at(j, 0, 4.45)
    word(k, 'SOLANA', 0, -.30, .72, '14f195', sh=0)
    return j


def cubit(x, y, z=.4):
    """A quantum computer: a golden chandelier nobody understands."""
    j = joint(None, (x, y, z))
    for i, w in enumerate((1.0, .82, .64, .46)):
        sheet(j, box(-w, 1.5 - i * .75, w, 1.68 - i * .75), 'eab73c')
        for q in (-.8, -.3, .3, .8):
            sheet(j, box(q * w - .03, 1.5 - i * .75 - .6, q * w + .03, 1.5 - i * .75), 'c98f2a', sh=0)
    sheet(j, box(-.2, -1.6, .2, -.9), '14f195')
    return j


def clock(j, x, y, r, h, m, z=0, txt=None):
    k = at(j, x, y, z)
    sheet(k, ell(0, 0, r, r), '22222a')
    sheet(k, ell(0, 0, r * .90, r * .90), 'f7f4ea', sh=0)
    for i in range(12):
        a = math.radians(i * 30)
        sheet(k, ell(math.sin(a) * r * .76, math.cos(a) * r * .76, r * .045, r * .045), '22222a', sh=0)
    for a, l, w in ((h * 30 + m / 2, .46, .055), (m * 6, .68, .04)):
        q = joint(k, (0, 0, .02))
        q.rotation_euler[2] = -math.radians(a)
        sheet(q, box(-w * r, -.08 * r, w * r, l * r), 'c8332e' if l > .6 else '22222a', sh=.012 * r)
    return k


def street(x0):
    """Long, for running past."""
    j = joint(None, (x0, 0, -30))
    sheet(j, box(-14, -9, 60, 9), '1f2650', sh=0)
    for i in range(3):
        sheet(j, star(-5 + i * 9, 3.4, .16), 'fff0c0', sh=0)
    sheet(j, ell(4, 3.2, .7, .7), 'f6e6b0', sh=0)
    a = at(j, 0, 0, 1)
    skyline(a, -10, 60, -1.7, ('2d3a70', '34407a', '283466'), 4, 4.4)
    b = at(j, 0, 0, 3)
    for i in range(9):
        x = -6 + i * 7.0
        sheet(b, box(x, -1.7, x + 3.6, 1.3), ('8a4a3a', '3a6a7a', '7a5a8a', '4a6a4a')[i % 4])
        sheet(b, box(x + .4, -1.7, x + 1.3, .3), '22222a', sh=0)
        sheet(b, box(x + 1.7, -.9, x + 3.2, .2), 'ffd98a', sh=0)
        word(b, ('LEG SHOP', 'PAWN', 'FROG RX', 'BONK BAIL', 'NOT A SCAM', 'BAR', 'LEGS 2 GO', 'VAPE', 'PAWN 2')[i], x + 1.8, .82, .62, 'f7f1df', sh=.02)
    sheet(j, box(-14, -9, 60, -1.7), '4a4f66', .4)
    sheet(j, box(-14, -4.0, 60, -3.9), '6a6f88', .4, sh=0)
    return j


def thought(x0, k):
    j = joint(None, (x0, 0, -30))
    sheet(j, box(-10, -7, 10, 7), ('ffc8dc', 'a9d8a0', '8a8f98')[k], sh=0)
    if k == 0:
        for q in (-1, 1):
            sheet(j, ell(q * 1.35, .75, 1.35, 1.1, q * 25), 'ff8a3a')
            sheet(j, ell(q * 1.0, -.9, .95, .85, q * -25), 'f6cb45')
            sheet(j, ell(q * 1.5, .85, .5, .45), '7a4ae0', sh=0)
        sheet(j, ell(0, 0, .17, 1.25), '3a2a20')
        for q in (-1, 1):
            sheet(j, [(0, 1.1), (q * .5, 2.0), (q * .6, 1.95), (q * .08, 1.05)], '3a2a20', sh=0)
    if k == 1:
        for y, c, h in ((-1.3, 'e0b070', .55), (-.85, '5aa63c', .22), (-.60, 'e8453c', .26), (-.32, 'f6cb45', .20), (-.05, 'c98a6a', .32)):
            sheet(j, rbox(-2.6, y, 2.6, y + h, min(.1, h / 2.1)), c)
        sheet(j, np.r_[ell(0, .30, 2.6, 1.3, 0, 0, 180)], 'e0b070')
        for i in range(7):
            sheet(j, ell(-1.5 + i * .5, .85 + .28 * math.sin(i * 2), .09, .055), 'f7efd2', sh=0)
    return j


def static(x0, z, n=3):
    o = []
    for k in range(n):
        q, j, r = np.random.default_rng(70 + k), joint(None, (x0, 0, z)), []
        for i in range(260):
            a, b = q.uniform(-8.4, 8), q.uniform(-4.8, 4.6)
            r += sheet(j, box(a, b, a + q.uniform(.15, 1.1), b + .13), ('f0f0f0', '1c1c22', '6a6f78')[int(q.integers(3))], sh=0)
        o.append(r)
    return o
