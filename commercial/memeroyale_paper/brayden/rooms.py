"""Rooms with corners, floors that run away from you and things lying about (what the user's recordings have and the first stills did not)."""
from look import B, P, T, cut, dk, ell, joint, np, poly, rbox, smooth, torn
tone = lambda h, k: ''.join(f'{min(255, max(0, int(int(h[i:i + 2], 16) * k))):02x}' for i in (0, 2, 4))


def screen(j, x, y, w, h, c='2f6f96', stand=True):
    if stand:
        P(j, poly((x + w * .42, y - .18), (x + w * .58, y - .18), (x + w * .56, y + .05), (x + w * .44, y + .05)), '3a3e46')
        P(j, ell(x + w / 2, y - .19, w * .28, .05), '3a3e46')
    B(j, x, y, x + w, y + h, '30343c', .026, .05)
    B(j, x + .06, y + .06, x + w - .06, y + h - .06, c, .006)


def box_(j, x, y, w, h, c='b98650', word=None):
    B(j, x, y, x + w, y + h, c, .028)
    P(j, poly((x, y + h), (x + .16, y + h + .14), (x + w + .16, y + h + .14), (x + w, y + h)), dk(c, 1.12) if 0 else c)
    P(j, poly((x + w, y), (x + w + .16, y + .14), (x + w + .16, y + h + .14), (x + w, y + h)), dk(c, .8))
    B(j, x + w * .42, y, x + w * .58, y + h, dk(c, 1.0) if 0 else 'd0a878', .004)
    if word:
        T(j, word, x + w / 2, y + h * .42, h * .36, '5a3a1c')


def office(count='3', door=0.0, tv=None):
    """14 x 8. Back wall x -6.2..6.4, y -.9..3.7; door at the right. door: 0 shut, 1 open."""
    j = joint(None, (0, 0, -6))
    W, W2, F = '6f9a9c', '58808a', 'a38f78'
    B(j, -12, -8, 12, 8, tone(W, .9), 0)
    for i, (a, b) in enumerate(((-6.3, -3.1), (3.2, 6.7), (-3.25, .15), (.0, 3.35))):              # the wall: four sheets, not quite the same batch
        P(j, poly((a, -1.0), (b, -1.0 + .02 * (i % 2)), (b + .03, 3.9), (a - .02, 3.9)), tone(W, (1.0, .965, 1.03, .985)[i]), .020)
    for i, (a, b) in enumerate(((-12, -8.7), (-8.9, -6.2))):                                       # side walls, two sheets each
        f, g_ = lambda x: 3.75 + (x + 6.2) * -.7328, lambda x: -.9 + (x + 6.2) * .7414
        P(j, poly((a, f(a)), (b, f(b)), (b, g_(b)), (a, g_(a))), tone(W2, (.94, 1.02)[i]), .020)
        P(j, poly((-a + .4, f(a)), (-b + .4, f(b)), (-b + .4, g_(b)), (-a + .4, g_(a))), tone(W2, (.94, 1.02)[i]), .020)
    P(j, poly((-12, 8), (-6.2, 3.75), (6.6, 3.75), (12, 8)), 'd3d6d0', .024)
    for x in (-3.0, .2, 3.4):
        P(j, poly((x * 1.18 - .9, 4.5), (x * 1.18 + .9, 4.5), (x * 1.08 + .7, 4.1), (x * 1.08 - .7, 4.1)), 'f6f6ea', .01)
    P(j, poly((-6.3, -.9), (6.7, -.9), (12.2, -5.0), (12.2, -8), (-12.2, -8), (-12.2, -5.2)), tone(F, .72), .012)
    rows, g_ = (-.93, -1.32, -1.86, -2.62, -3.68, -5.2), np.random.default_rng(4)                 # floor: every tile is its own piece
    for a, b in zip(rows, rows[1:]):
        for i in range(-9, 9):
            ka, kb = 1 + (-.9 - a) * .305, 1 + (-.9 - b) * .305
            xa, xb, xc, xd = (.02 + i * .78 + .02) * ka, ((i + 1) * .78 + .02) * ka, ((i + 1) * .78 + .02) * kb, (.02 + i * .78 + .02) * kb
            if min(xa, xd) < 8.6 and max(xb, xc) > -8.6:
                v = tone(F, (1.0 if (i + rows.index(a)) % 2 else 1.10) * float(g_.uniform(.97, 1.03)))
                P(j, poly((xa, a), (xb, a), (xc, b + .025), (xd, b + .025)), v, .010)
    P(j, poly((-6.2, -.9), (6.6, -.9), (6.6, -.68), (-6.2, -.68)), '3f5f68', .008)
    P(j, poly((-6.2, -.9), (-12, -5.2), (-12, -4.75), (-6.2, -.68)), '365460', .008)
    # window
    B(j, -4.9, 1.25, -2.3, 3.2, 'e6e2d4', .024)
    B(j, -4.76, 1.38, -2.44, 3.06, '9fd6ea', .006)
    P(j, poly((-4.76, 1.38), (-4.76, 2.0), (-4.4, 2.0), (-4.4, 2.5), (-4.0, 2.5), (-4.0, 1.9), (-3.6, 1.9), (-3.6, 2.7), (-3.15, 2.7), (-3.15, 2.1), (-2.44, 2.1), (-2.44, 1.38)), '5f93ac', .006)
    for a, b in ((-4.28, 2.3), (-4.28, 2.1), (-3.45, 2.5), (-3.3, 2.3), (-3.45, 2.1), (-3.0, 1.8), (-2.7, 1.8)):
        B(j, a, b, a + .10, b + .09, 'e8d890', 0)
    B(j, -3.63, 1.38, -3.57, 3.06, 'e6e2d4', .004)
    for i in range(5):                                                                            # blinds, crooked
        P(j, poly((-4.78, 3.04 - i * .09), (-2.42, 3.04 - i * .09 - (.16 if i == 4 else 0)), (-2.42, 2.99 - i * .09 - (.16 if i == 4 else 0)), (-4.78, 2.99 - i * .09)), 'f2eee0', .004)
    # the counter
    B(j, -1.55, 1.55, 1.35, 3.25, '23272e', .026, .08)
    T(j, 'PLAYERS ONLINE', -.1, 2.92, .27, 'f0e8d0')
    B(j, -.85, 1.70, .65, 2.70, '1a1c22', .006)
    T(j, count, -.1, 2.20, .92, 'ff4a34')
    # posters
    P(j, poly((2.0, 1.55), (3.3, 1.48), (3.38, 3.15), (2.08, 3.22)), '6a3ab0', .022)
    T(j, 'MEME', 2.69, 2.86, .36, 'f6cf3c')
    T(j, 'ROYALE', 2.69, 2.54, .36, 'f6cf3c')
    P(j, ell(2.68, 2.0, .34, .29), '5fae3e', .008)
    for q in (-1, 1):
        P(j, ell(2.68 + q * .11, 2.05, .11, .12), 'f4f4f0', .004)
        P(j, ell(2.68 + q * .07, 2.05, .025, .03), '1c1a1f', 0)
    P(j, ell(2.68, 1.86, .16, .035), 'c4614a', .004)
    B(j, 3.7, 2.35, 4.4, 3.2, 'f0ecdc', .020)
    for i in range(4):
        B(j, 3.8, 2.95 - i * .15, 4.3 - .1 * (i % 2), 2.98 - i * .15, '8a8a8a', 0)
    for x, y in ((2.08, 3.2), (3.36, 3.14), (4.05, 3.2)):                                        # tape
        P(j, poly((x - .20, y - .07), (x + .17, y - .02), (x + .20, y + .09), (x - .17, y + .05)), 'ece2b4', .010)
    T(j, 'RENT', 4.05, 3.08, .16, 'c8302a')
    # door, and the corridor behind it
    B(j, 4.85, -.9, 6.35, 2.75, '3c2a20', .024)
    if door:
        B(j, 5.0, -.9, 6.2, 2.6, 'c9b27a', .008)
        P(j, poly((5.0, -.9), (6.2, -.9), (5.95, -.45), (5.25, -.45)), '8a7a60', .006)
        B(j, 5.25, -.45, 5.95, 2.2, 'b8a068', .006)
        P(j, poly((6.2, -.9), (6.2, 2.6), (6.2 + 1.15 * door, 2.95), (6.2 + 1.15 * door, -1.5)), '9a5f34')
        P(j, ell(6.2 + .95 * door, .55, .07, .08), 'd8c070')
    else:
        B(j, 5.0, -.9, 6.2, 2.6, '9a5f34')
        B(j, 5.15, 1.0, 6.05, 2.4, '8a5230', .006)
        B(j, 5.15, -.6, 6.05, .7, '8a5230', .006)
        P(j, ell(5.14, .85, .07, .07), 'd8c070')
    # servers
    B(j, -6.0, -1.1, -4.95, 2.5, '3a4048', .026)
    for i in range(6):
        B(j, -5.9, -.9 + i * .54, -5.05, -.5 + i * .54, '22262c', .006)
        for q in range(3):
            P(j, ell(-5.78 + q * .12, -.70 + i * .54, .032, .032), ('56d06a', 'e04a3a', 'f0c040')[(i * 2 + q) % 3], 0)
        B(j, -5.42, -.76 + i * .54, -5.12, -.64 + i * .54, '4a525c', 0)
    for a, b in ((0, 0), (.14, -.10)):                                                            # its cables
        q = [(-5.2 + a + u * 1.3, -1.05 + b - .22 * np.sin(u * 3.1) - u * .35) for u in np.linspace(0, 1, 12)]
        P(j, np.array(q + [(x, y - .045) for x, y in q[::-1]]), ('2a6ab0', 'd0a020')[a > 0], .004)
    # desk with two screens
    P(j, poly((-4.55, -.55), (.95, -.55), (1.2, -.85), (-4.7, -.85)), 'c89a5c', .026)
    B(j, -4.7, -1.0, 1.2, -.85, 'a87c44', .028)
    for x in (-4.6, .95):
        B(j, x, -1.52, x + .14, -1.0, '6a6e74')
    B(j, -3.0, -1.50, -1.9, -1.0, '9aa0a4')
    for i in range(3):
        B(j, -2.95, -1.47 + i * .155, -1.95, -1.335 + i * .155, 'aeb4b8', .006)
    screen(j, -4.2, -.45, 1.35, .95, '1d2a3a' if tv is None else 'd8322c')
    if tv is not None:
        T(j, 'NEWS', -3.52, .03, .32, 'ffffff')
    for i in range(6 if tv is None else 0):
        B(j, -4.05, .32 - i * .10, -4.05 + (.6, .9, .4, .75, .5, .3)[i], .36 - i * .10, ('6ad08a', 'e0e0e0')[i % 2], 0)
    screen(j, -.95, -.45, 1.35, .95, '24303a')                                                    # the real game runs here: stage.py lays the footage in
    for x, c in ((-2.55, 'd8322c'), (-2.36, '3a78c8'), (-1.35, '4aa850')):                          # cans
        B(j, x, -.72, x + .15, -.42, c, .008, .03)
        P(j, ell(x + .075, -.42, .075, .02), 'd0d4d8', .004)
    for i in range(3):                                                                            # pizza
        B(j, -2.15 + .04 * i, -.70 + i * .10, -1.45 + .04 * i, -.61 + i * .10, 'd8c8a4', .008)
    # unsold merchandise, bin, water
    box_(j, 1.9, -1.35, 1.25, .75, word='MERCH')
    box_(j, 2.05, -.60, 1.1, .62, word='MERCH')
    box_(j, 3.25, -1.45, .95, .62, 'a87848')
    P(j, poly((-7.05, -1.62), (-6.40, -1.62), (-6.32, -.90), (-7.13, -.90)), '7c8288')
    for a, b, k in ((-6.9, -.86, .16), (-6.58, -.80, .18), (-6.72, -.68, .14), (-6.05, -1.45, .13), (-7.35, -2.75, .13)):
        P(j, smooth((a - k, b), (a - k * .4, b + k), (a + k * .6, b + k * .8), (a + k, b - .02), (a + k * .3, b - k * .7), (a - k * .6, b - k * .6)), 'f0ede2', .008)
    B(j, 4.25, 1.2, 4.6, 1.95, 'c8302a', r=.12)
    P(j, poly((4.33, 1.95), (4.52, 1.95), (4.50, 2.08), (4.70, 2.05), (4.70, 2.12), (4.35, 2.14)), '2a2a2e', .006)
    return j


def news():
    """Channel 6. The desk is in front (z 4)."""
    j = joint(None, (0, 0, -6))
    B(j, -12, -8, 12, 8, '1f3f86', 0)
    for i in range(9):
        P(j, poly((-12 + i * 3, -8), (-11 + i * 3, -8), (-7 + i * 3, 8), (-8 + i * 3, 8)), '2a52a8', .022)
    B(j, -6.6, -.9, 6.6, 3.5, '3f74c8', .030, .12)
    B(j, -6.45, -.75, 6.45, 3.35, '8fc4ea', .006)
    x = -6.45
    for i, (w, h) in enumerate(((.8, 1.0), (.6, 1.9), (.9, 1.4), (.7, 2.5), (1.0, 1.7), (.6, 2.2), (.9, 1.2), (.8, 2.7), (.7, 1.6), (1.0, 2.1), (.7, 1.3), (.9, 2.3), (.8, 1.5), (.9, 1.9), (.7, 1.1), (.9, 1.6))):
        if x + w > 6.45:
            break
        B(j, x, -.75, x + w, -.75 + h, ('4a7ab0', '5a8cc0')[i % 2], .022)
        for a in np.arange(.14, w - .12, .22):
            for b in np.arange(.2, h - .15, .26):
                if (int(a * 50) * 7 + int(b * 50) * 3 + i) % 5 < 3:
                    B(j, x + a, -.75 + b, x + a + .10, -.75 + b + .13, 'dfe8c0', 0)
        x += w
    q = joint(None, (0, 0, 6))
    P(q, poly((-5.6, -1.55), (5.6, -1.55), (6.0, -1.95), (-6.0, -1.95)), 'd8dde4', .026)
    P(q, poly((-6.0, -1.95), (6.0, -1.95), (5.6, -5), (-5.6, -5)), '9c2a30')
    B(q, -5.85, -2.35, 5.85, -2.2, 'e8c860', .006)
    B(q, -3.0, -1.72, -2.1, -1.66, 'f6f4ec', .006)
    B(q, 1.35, -1.72, 1.62, -1.35, 'f0f0f0', .008, .04)
    return j


def lower(money, head="DYING MAN'S LAST WISH", sub='TO PLAY "MEME ROYALE" ON HIS PHONE BY FRIDAY'):
    q = joint(None, (0, 0, 12))
    B(q, -6.6, -3.35, 6.6, -2.55, 'c8241e', .030)
    B(q, -6.6, -2.55, -4.5, -2.2, 'f2c230', .026)
    T(q, 'BREAKING', -5.55, -2.38, .28, '2a1a10')
    T(q, head, -6.35, -2.95, .60, 'ffffff', align='LEFT')
    B(q, -6.6, -3.78, 6.6, -3.35, '16264e', .008)
    T(q, sub, -6.35, -3.565, .27, 'ffffff', align='LEFT')
    T(q, 'DONATIONS  $' + format(money, ','), 6.4, -2.95, .42, 'fff0a0', align='RIGHT')
    B(q, 5.0, 2.95, 6.6, 3.65, 'c8241e', .026)
    T(q, '6 NEWS', 5.8, 3.3, .40, 'ffffff')
    return q


def street():
    """The establishing shot: the head office is above a shop."""
    j = joint(None, (0, 0, -6))
    B(j, -12, -8, 12, 8, '8fd4ec', 0)
    for x, y, k in ((-5.2, 3.1, 1.2), (3.6, 3.6, .9), (6.6, 2.7, .7)):
        P(j, smooth((x - k, y), (x - .55 * k, y + .32 * k), (x - .1 * k, y + .30 * k), (x + .2 * k, y + .52 * k), (x + .7 * k, y + .25 * k), (x + 1.2 * k, y), (x, y - .05)), 'f8fbfb', 0)
    for i, (x, w, h, c) in enumerate(((-9, 3.2, 2.0, '7fa0b0'), (-6.2, 2.4, 3.0, '8aacba'), (3.9, 2.0, 3.2, '86a8b6'), (5.8, 2.6, 2.2, '7a9caa'), (-3.9, 1.6, 2.4, '92b4c0'))):
        B(j, x, -2, x + w, h, c, .024)
        for a in np.arange(.25, w - .3, .45):
            for b in np.arange(-1.2, h - .4, .55):
                B(j, x + a, b, x + a + .22, b + .30, dk(c, .72), 0)
    torn(j, -12, 12, -.55, -3, '3f8f4a', .10, 3)
    torn(j, -12, 12, -1.15, -3, '5fae48', .07, 5)
    # neighbours
    B(j, -7.6, -1.9, -3.2, 1.2, 'd8b45a', .026)
    B(j, -7.8, 1.2, -3.0, 1.5, 'a87c34')
    B(j, -7.1, -1.2, -5.2, .3, '6fa8bc')
    B(j, -4.7, -1.9, -3.7, .3, '5a4030')
    T(j, 'WE BUY TEETH', -5.4, .78, .50, 'b02a22')
    B(j, 3.4, -1.9, 8.2, 1.6, '7a9a6a', .026)
    B(j, 3.2, 1.6, 8.4, 1.9, '4f6a44')
    B(j, 4.0, -1.0, 6.0, .5, '6fa8bc')
    T(j, 'DENTIST', 5.4, 1.05, .55, 'f4f2e6')
    # ours
    B(j, -3.0, -1.9, 3.2, 3.2, 'b0583c', .030)
    for a in range(26):                                                                           # a few bricks
        x, y = -2.8 + (a * 1.37) % 5.6, -1.6 + (a * .83) % 4.5
        B(j, x, y, x + .30, y + .12, ('9a4a32', 'c26a4a')[a % 2], .008)
    B(j, -3.2, 3.2, 3.4, 3.5, '7a3a28', .028)
    for x in (-2.5, -.45, 1.6):
        B(j, x, 1.05, x + 1.25, 2.35, 'e4dfcf')
        B(j, x + .1, 1.15, x + 1.15, 2.25, '7fb8cc', .006)
        B(j, x - .06, .92, x + 1.31, 1.05, 'cfc8b4', .006)
    P(j, poly((1.7, 2.25), (2.75, 2.25), (2.75, 2.0), (1.7, 1.72)), 'e8e2cc', .005)
    B(j, -2.2, 2.55, 2.4, 3.05, '6a3ab0', .026)
    T(j, 'MEME ROYALE WORLD HQ', .1, 2.80, .34, 'f6cf3c')
    B(j, -2.9, .28, 3.1, .85, '2c6a58', .026)
    T(j, "GARY'S DISCOUNT COLONOSCOPY", .1, .56, .37, 'f6f2dc')
    B(j, -2.6, -1.7, .7, .1, '6fa8bc')
    B(j, 1.2, -1.9, 2.4, .1, '4a3024')
    P(j, ell(1.38, -.85, .06, .06), 'd8c070')
    P(j, poly((-1.9, -.95), (-.2, -.85), (-.24, -.25), (-1.94, -.35)), 'f4f0dc', .006)
    T(j, 'WALK-INS OK', -1.07, -.60, .27, 'c8302a')
    # pavement, road, a car that has been there for some time
    B(j, -12, -2.6, 12, -1.9, 'c2c0b8', .024)
    torn(j, -12, 12, -2.45, -8, '5a5c62', .035, 8)
    for i in range(-6, 7):
        B(j, i * 1.35 - .012, -2.36, i * 1.35 + .012, -1.92, 'a8a69e', 0)
    for i in range(-5, 6):
        B(j, i * 2.4, -3.45, i * 2.4 + 1.2, -3.30, 'e8d880', .012)
    q = joint(None, (4.2, -3.05, -3))
    P(q, smooth((-2.1, .35), (-2.05, .95), (-1.2, 1.1), (-.7, 1.75), (.8, 1.78), (1.4, 1.12), (2.15, .95), (2.2, .35), (0, .30)), '8a7a4a')
    P(q, poly((-.95, 1.12), (-.58, 1.62), (.02, 1.62), (.02, 1.12)), 'a8ccd6', .008)
    P(q, poly((.12, 1.12), (.12, 1.62), (.72, 1.62), (1.12, 1.12)), 'a8ccd6', .008)
    for x in (-1.25, 1.35):
        P(q, ell(x, .36, .42, .42), '1c1c20')
        P(q, ell(x, .36, .20, .20), 'a8acb0', .006)
    B(q, 1.9, .72, 2.18, .90, 'f4e8a0', .006)
    B(q, .30, 1.26, .62, 1.50, 'f0a030', .006)
    return j


MONITOR = (-.89, -.39, .34, .44)                                 # world rectangles the real game is laid into
PHONE = (-1.02, -.02, .58, 2.82)


def phone():
    """A paper phone that drops into the news picture; the game on it is the real one."""
    x0, y0, x1, y1 = PHONE
    j = joint(None, (0, 0, 0))
    B(j, x0 - .13, y0 - .30, x1 + .13, y1 + .22, '2a2c36', .030, .16)
    B(j, x0 - .02, y0 - .02, x1 + .02, y1 + .02, '101218', .006)
    B(j, (x0 + x1) / 2 - .16, y1 + .09, (x0 + x1) / 2 + .16, y1 + .13, '5a5e6a', .004)
    P(j, ell((x0 + x1) / 2, y0 - .16, .08, .08), '5a5e6a', .006)
    for y in (1.9, 1.5):
        B(j, x1 + .11, y, x1 + .17, y + .28, '3a3c48', .006)
    return j


SHELF = (-3.55, -.62, 3.55, 3.38)                                # the news on the wall set is laid in here


def tvwall():
    """What they all look at: the other wall of the office, with the big television. Seen from behind them."""
    j = joint(None, (0, 0, -6))
    W = '6f9a9c'
    for i, (a, b) in enumerate(((-12, -5.2), (-5.4, -.6), (-.8, 4.9), (4.7, 12))):
        P(j, poly((a, -8), (b, -8), (b + .04, 8), (a - .03, 8)), tone(W, (.90, .94, .91, .95)[i]), .020)
    x0, y0, x1, y1 = SHELF
    B(j, -7.6, .1, -4.6, 3.3, 'd8c8a0', .024)                     # a cork board of bad news
    for a, b, w, h, c in ((-7.35, 2.1, .9, .95, 'f0ecdc'), (-6.2, 2.3, 1.2, .8, 'f6e27a'), (-7.2, .5, 1.1, 1.2, 'e8b0a8'), (-5.8, .45, .95, 1.4, 'f0ecdc')):
        P(j, poly((a, b), (a + w, b + .05), (a + w - .03, b + h), (a - .04, b + h - .04)), c, .010)
        for i in range(3):
            B(j, a + .12, b + h - .28 - i * .17, a + w - .15 - .15 * (i % 2), b + h - .24 - i * .17, '8a8478', 0)
        P(j, ell(a + w / 2, b + h - .06, .05, .05), 'c8302a', .008)
    T(j, 'EVICTION', -6.65, 1.48, .22, 'c8302a')
    P(j, poly((4.7, .4), (6.5, .3), (6.56, 3.0), (4.76, 3.1)), '6a3ab0', .022)
    T(j, 'HANG IN', 5.62, 2.55, .40, 'f6cf3c')
    T(j, 'THERE', 5.62, .80, .44, 'f6cf3c')
    B(j, 4.98, 2.14, 6.25, 2.20, 'e8e2cc', .006)                  # somebody on a rope, only the hands left
    for a in (5.45, 5.75):
        P(j, ell(a, 2.12, .10, .13), '5fae3e', .008)
    B(j, x0 - .30, y0 - .30, x1 + .30, y1 + .30, '24262e', .032, .14)
    B(j, x0 - .06, y0 - .06, x1 + .06, y1 + .06, '0c0d12', .008)
    P(j, ell(x1 + .12, y0 - .16, .06, .06), 'd8322c', 0)
    B(j, -5.4, -1.42, 5.4, -1.10, '9a6a3a', .028)                 # the sideboard under it
    B(j, -5.2, -4.2, 5.2, -1.42, '7a5230', .024)
    for a in (-5.0, -1.6, 1.8):
        B(j, a, -4.0, a + 3.1, -1.62, '86592f', .010)
        P(j, ell(a + 1.55, -2.0, .10, .10), 'd8c070', .008)
    for a, c in ((-4.8, 'd8322c'), (-4.5, '3a78c8'), (4.4, '4aa850')):
        B(j, a, -1.10, a + .24, -.62, c, .010, .04)
        P(j, ell(a + .12, -.62, .12, .035), 'd0d4d8', .004)
    P(j, poly((-12, -4.2), (12, -4.2), (12, -8), (-12, -8)), 'a38f78', .020)
    return j


def low():
    """The camera on the floor, looking up: ceiling, lamps running to a point, the door frame leaning in."""
    j = joint(None, (0, 0, -6))
    W, W2 = '6f9a9c', '58808a'
    B(j, -12, -8, 12, 8, 'd3d6d0', 0)
    vx, vy = .4, -2.6                                             # where everything runs to
    ray = lambda x, y, u: (vx + (x - vx) * u, vy + (y - vy) * u)
    for i, (a, b) in enumerate(((-15, -8.4), (-8.4, -2.6), (-2.6, 3.4), (3.4, 9.2), (9.2, 16))):  # ceiling panels
        for q, (u, v) in enumerate(((.44, .60), (.60, .84), (.84, 1.3))):
            P(j, poly(ray(a, 8.6, u), ray(b, 8.6, u), ray(b, 8.6, v), ray(a, 8.6, v)), tone('cfd2ca', (.94, 1.0)[(i + q) % 2]), .016)
    for a, b in ((-5.9, -4.4), (5.2, 6.7)):
        for u, v in ((.47, .58), (.64, .82), (.90, 1.2)):
            P(j, poly(ray(a, 8.6, u), ray(b, 8.6, u), ray(b, 8.6, v), ray(a, 8.6, v)), 'fbfbee', .014)
    P(j, poly((-7.2, 2.35), (8.1, 2.35), (7.1, -8), (-6.2, -8)), W, .026)
    P(j, poly((-12, 6.6), (-7.2, 2.35), (-6.2, -8), (-12, -8)), W2, .026)
    P(j, poly((12.6, 5.6), (8.1, 2.35), (7.1, -8), (12.6, -8)), W2, .026)
    P(j, poly((3.35, 1.55), (6.75, 1.50), (6.2, -8), (3.1, -8)), '3c2a20', .024)                  # the door, open
    P(j, poly((3.62, 1.30), (6.48, 1.26), (5.95, -8), (3.36, -8)), 'c9b27a', .008)
    P(j, poly((3.95, 1.0), (6.15, .97), (5.7, -8), (3.7, -8)), 'b8a068', .006)
    P(j, poly((6.48, 1.26), (8.7, 2.05), (8.0, -8), (5.95, -8)), '9a5f34', .026)
    P(j, ell(8.1, -2.1, .13, .15), 'd8c070')
    P(j, poly((-5.9, 1.9), (-3.5, 1.86), (-3.3, -1.8), (-5.55, -1.75)), '6a3ab0', .022)           # the poster
    T(j, 'MEME', -4.62, 1.28, .62, 'f6cf3c')
    T(j, 'ROYALE', -4.60, .68, .56, 'f6cf3c')
    P(j, ell(-4.5, -.62, .60, .52), '5fae3e', .008)
    for q in (-1, 1):
        P(j, ell(-4.5 + q * .19, -.52, .19, .21), 'f4f4f0', .004)
        P(j, ell(-4.5 + q * .12, -.52, .045, .05), '1c1a1f', 0)
    P(j, ell(-4.5, -.88, .28, .06), 'c4614a', .004)
    return j


import clutter
clutter.dress(globals())
