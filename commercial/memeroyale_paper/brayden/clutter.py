"""Everything that makes a place look lived in (the user: "Needs a lot more details like South Park"). Small cut-paper things, x, y = where they stand or hang, k = size; DRESS[set](j, args) puts them into a set.
Read off the user's clips: every wall has sockets, vents, hooks and paper on it, every shelf is full, every floor has cracks and stains, something stands in front, somebody walks by behind."""
import people
from look import B, P, T, dk, ell, joint, np, poly, rbox, smooth
tone = lambda h, k: ''.join(f'{int(min(255, int(h[i:i + 2], 16) * k)):02x}' for i in (0, 2, 4))
R = np.random.default_rng
C6 = ('d8402f', 'e8b428', '3a78c8', '4aa850', 'c85a98', 'e08a2c')


def ln(j, pts, c, w=.02, e=0):
    """A thin strip of paper along the points."""
    p = np.array(pts, float)
    d = np.gradient(p, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1) / (np.hypot(*d.T)[:, None] + 1e-9) * w / 2
    P(j, np.r_[p + n, (p - n)[::-1]], c, e)


def at(j, x, y, k=1.0, a=0, z=0):
    q = joint(j, (x, y, z))
    q.scale = (k, k, 1)
    q.rotation_euler[2] = np.radians(a)
    return q


def crease(j, a, b, bow=.06, w=.022, c='2c2a33'):
    """One dark stroke that thins out at both ends: cloth, fur, hair."""
    a, b, u = np.array(a, float), np.array(b, float), np.linspace(0, 1, 9)[:, None]
    d = b - a
    n = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-9)
    m = a + d * u + n * bow * np.sin(u * np.pi)
    t = n * w / 2 * np.sin(u * np.pi * .92 + .12)
    P(j, np.r_[m + t, (m - t)[::-1]], c, 0)


def clipboard(j, x, y, k=1.0, a=0, c='8a5a38'):
    q = at(j, x, y, k, a)
    B(q, -.34, -.48, .34, .46, c, .018, .04)
    B(q, -.27, -.41, .27, .34, 'e8e2cc', .006)
    B(q, -.16, .32, .16, .44, 'a8aeb8', .010, .02)
    P(q, (ell(0, .47, .07, .07), ell(0, .47, .04, .04)), 'a8aeb8', .005)
    for i in range(7):
        B(q, -.21, .22 - i * .085, .21 - .12 * (i % 3 == 2), .235 - i * .085, '5c5648', 0)


def drawers(j, x, y, w, h, cols=2, rows=3, c='9a9ca8', f='dcdcd8'):
    """The grey hospital cabinet."""
    B(j, x, y, x + w, y + h, c, .024)
    a, b = (w - .10) / cols, (h - .10) / rows
    for i in range(cols):
        for r in range(rows):
            X, Y = x + .05 + i * a, y + .05 + r * b
            B(j, X + .05, Y + .035, X + a - .05, Y + b - .035, f, .010)
            B(j, X + a / 2 - .13, Y + b * .34, X + a / 2 + .13, Y + b * .34 + .06, '7c7e8e', .006)


def tanks(j, x, y, k=1.0):
    """Two bottles of oxygen on a trolley."""
    q = at(j, x, y, k)
    ln(q, [(.42, .10), (.42, 2.35)], 'd87030', .07, .010), ln(q, [(-.42, .14), (.62, .14)], 'd87030', .07, .010)
    for a in (-.40, .58):
        P(q, ell(a, .06, .10, .10), '2a2a30', .008), P(q, ell(a, .06, .045, .045), 'b8bac4', 0)
    for a, w, h, c in ((-.18, .27, 1.55, '3fa25a'), (.24, .15, 1.45, '35468a')):
        B(q, a - w, .20, a + w, .20 + h, c, .018, .13), B(q, a - w * .62, .30, a - w * .40, .05 + h, tone(c, 1.35), 0)
        B(q, a - .08, .18 + h, a + .08, .30 + h, '9a9ca8', .008)
    for y_ in (.52, 1.28):
        B(q, -.50, y_, .43, y_ + .13, 'a8aab6', .010)
    ln(q, [(-.18, 1.80), (-.18, 1.98), (.24, 1.98), (.24, 1.72)], '9a9ca8', .06, .006)
    P(q, ell(.02, 2.08, .12, .12), 'f0f0ea', .008), ln(q, [(.02, 2.08), (.07, 2.14)], '2a2a30', .02), ln(q, [(-.46, 2.22), (-.10, 2.12)], 'c02a34', .07, .008)


def drip(j, x, y, k=1.0, juice='6cc4c8', to=(-1.0, 1.0), price=None):
    """Stand, bag, and a hose to whoever pays."""
    q = at(j, x, y, k)
    B(q, -.035, .12, .035, 3.9, '9a9ca8', .010)
    for a in (-.38, .38):
        ln(q, [(0, .20), (a, .06)], '8a8c98', .06, .006), P(q, ell(a, .04, .06, .06), '2a2a30', .004)
    B(q, -.42, 3.86, .42, 3.96, '9a9ca8', .012), P(q, (ell(-.2, 3.78, .07, .08), ell(-.2, 3.78, .04, .05)), '9a9ca8', .005)
    B(q, -.42, 2.72, .02, 3.70, 'f2f2ee', .016, .04), B(q, -.36, 2.80, -.04, 3.38, juice, .004), B(q, -.33, 3.42, -.07, 3.60, 'fbfbf6', 0)
    for i in range(3):
        B(q, -.35, 2.95 + i * .13, -.25, 2.965 + i * .13, 'f2f2ee', 0)
    B(q, -.25, 2.60, -.15, 2.74, '8a8c98', .005)
    if price:
        T(q, price, -.20, 3.51, .13, 'd0342c')
    B(q, .02, 1.75, .40, 2.30, 'd87030', .014, .04), B(q, .07, 1.98, .35, 2.24, '2a2a30', .004), B(q, .10, 2.08, .32, 2.12, '6cf090', 0)
    for i in range(3):
        P(q, ell(.12 + i * .09, 1.87, .03, .03), ('d0342c', 'f0d040', '4aa850')[i], 0)
    for d in (0, .06):
        U = np.linspace(0, 1, 16)
        ln(q, [(-.20 + d + (to[0] + .2) * u ** 1.6 + .07 * np.sin(u * 5 + d * 20), 2.6 + (to[1] - 2.6) * u - .25 * np.sin(u * np.pi)) for u in U], 'dcc8d4', .028, .004)


def posy(j, x, y, k=1.0, c='c87a94', bal=()):
    """A pot of flowers from the shop downstairs, balloons tied to it. bal: (dx, dy, colour, words)."""
    q = at(j, x, y, k)
    for dx, dy, h, s in bal:
        U = np.linspace(0, 1, 12)
        ln(q, [(dx * u + .05 * np.sin(u * 9 + dx * 5), .5 + (dy - .9) * u) for u in U], '26242c', .014)
        balloon(q, dx, dy, .92, h, s, 0)
    for i, a in enumerate((-.42, .40, -.22, .24)):
        P(q, smooth((a * .3, .42), (a * .7, .60), (a * 1.2, .56), (a * .8, .44)), ('3a8a4a', '2f7a5a')[i % 2], .006)
    for i, (a, b) in enumerate(((-.24, .56), (-.06, .68), (.16, .72), (.28, .55), (.04, .52), (-.16, .74))):
        h = ('d8402f', 'f0c838', 'c85a98', 'f0c838', 'f4f0ec', 'c85a98')[i]
        for t in range(5):
            P(q, ell(a + .06 * np.cos(t * 1.257), b + .06 * np.sin(t * 1.257), .045, .045), h, .004)
        P(q, ell(a, b, .032, .032), 'f6e27a' if h != 'f0c838' else 'b0522c', .003)
    P(q, smooth((-.20, .04), (-.18, .26), (-.27, .48), (.27, .48), (.18, .26), (.20, .04)), c, .016)
    B(q, -.23, 0, .23, .08, tone(c, 1.12), .008), crease(q, (.16, .14), (.17, .42), .02, .035, tone(c, 1.45))


# ------------------------------------------------------------ on walls
def outlet(j, x, y, k=1.0, c='f2efe4'):
    q = at(j, x, y, k)
    B(q, -.11, -.16, .11, .16, c, .010, .03)
    for b in (-.075, .075):
        for s in (-1, 1):
            B(q, s * .035 - .009, b - .02, s * .035 + .009, b + .03, '3a3a3e', 0)
        P(q, ell(0, b - .042, .012, .012), '3a3a3e', 0)


def switch(j, x, y, k=1.0):
    q = at(j, x, y, k)
    B(q, -.09, -.14, .09, .14, 'f2efe4', .010, .03)
    B(q, -.03, -.06, .03, .06, 'd2cdbd', .006)


def vent(j, x, y, w=1.1, h=.42, c='c8ccc6'):
    B(j, x - w / 2, y - h / 2, x + w / 2, y + h / 2, c, .014)
    for i in range(int(h / .075) - 1):
        B(j, x - w / 2 + .07, y - h / 2 + .07 + i * .075, x + w / 2 - .07, y - h / 2 + .10 + i * .075, dk(c, .5), 0)
    for s in (-1, 1):
        P(j, ell(x + s * (w / 2 - .035), y, .014, .014), dk(c, .4), 0)


def extinguisher(j, x, y, k=1.0):
    q = at(j, x, y, k)
    B(q, -.30, -.62, .30, .68, 'e6e2d6', .012)
    P(q, smooth((-.15, -.5), (-.17, .18), (0, .34), (.17, .18), (.15, -.5), (0, -.54)), 'd0302a', .016)
    B(q, -.13, -.18, .13, .06, 'f6f2e6', .005)
    for i in range(3):
        B(q, -.09, -.02 - i * .05, .09 - .04 * (i % 2), -.005 - i * .05, '8a3a34', 0)
    B(q, -.05, .30, .05, .42, '2a2a2e', .006)
    P(q, poly((-.05, .42), (.16, .50), (.16, .44), (.05, .36)), '2a2a2e', .006)
    ln(q, [(-.05, .38), (-.20, .30), (-.22, 0), (-.20, -.20)], '2a2a2e', .035, .004)


def clock(j, x, y, r=.42, h=10, m=9):
    P(j, ell(x, y, r, r), '3a3e46', .020)
    P(j, ell(x, y, r * .88, r * .88), 'f6f4ec', .006)
    for i in range(12):
        a = np.radians(i * 30)
        ln(j, [(x + np.sin(a) * r * .70, y + np.cos(a) * r * .70), (x + np.sin(a) * r * .80, y + np.cos(a) * r * .80)], '3a3a3e', .03 if i % 3 == 0 else .014)
    for v, l, w in ((h * 30 + m * .5, .45, .035), (m * 6, .68, .024)):
        a = np.radians(v)
        ln(j, [(x - np.sin(a) * r * .1, y - np.cos(a) * r * .1), (x + np.sin(a) * r * l, y + np.cos(a) * r * l)], '26262a', w)
    P(j, ell(x, y, .03, .03), 'c8302a', 0)


def sheet(j, x, y, w, h, c='f4f0e2', a=0, head=None, hc='c8302a', lines=4, pin=1, pic=None):
    """Paper on a wall: a heading, scribble, a pin or tape."""
    q = at(j, x, y, 1, a)
    B(q, -w / 2, -h / 2, w / 2, h / 2, c, .012)
    t = h / 2 - .06
    if head:
        s = min(.26, w / max(3, len(head)) * 1.9)
        T(q, head, 0, h / 2 - s * .62, s, hc)
        t -= s * 1.05
    if pic == 'chart':
        g = R(int(abs(x * 50)))
        for i in range(5):
            B(q, -w * .36 + i * w * .15, -h * .38, -w * .27 + i * w * .15, -h * .38 + g.uniform(.15, .55) * h, C6[i % 6], .004)
    elif pic == 'face':
        P(q, ell(0, -.04 * h, w * .24, h * .22), 'e8c2a0', .006)
        for s in (-1, 1):
            P(q, ell(s * w * .08, 0, .02, .025), '2a2a2e', 0)
        ln(q, [(-w * .08, -.12 * h), (0, -.15 * h), (w * .08, -.12 * h)], '2a2a2e', .014)
    elif pic == 'sun':
        P(q, ell(-w * .22, h * .18, w * .13, w * .13), 'f0b030', .005)
        B(q, -w * .45, -h * .42, w * .45, -h * .26, '6ab04a', .004)
        B(q, 0, -h * .28, w * .26, h * .02, 'd8402f', .005)
        P(q, poly((-w * .05, h * .02), (w * .13, h * .22), (w * .31, h * .02)), '3a78c8', .005)
    else:
        n = min(lines, int((t + h / 2 - .05) / .10))
        for i in range(n):
            B(q, -w / 2 + .07, t - .08 - i * .10, w / 2 - .08 - (.22 * w) * (i % 2), t - .055 - i * .10, '98948a', 0)
    if pin == 1:
        P(q, ell(0, h / 2 - .035, .032, .032), 'd0342c', .006)
    if pin == 2:
        for s in (-1, 1):
            P(q, poly((s * w * .42 - .09, h / 2 - .07), (s * w * .42 + .08, h / 2 - .02), (s * w * .42 + .09, h / 2 + .07), (s * w * .42 - .08, h / 2 + .02)), 'ece2b4', .006)


def cork(j, x, y, w, h, words=(), seed=1):
    """A cork board nobody has cleared since it was hung."""
    B(j, x - w / 2 - .07, y - h / 2 - .07, x + w / 2 + .07, y + h / 2 + .07, '7a5a36', .022)
    B(j, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 'c89a62', .006)
    g = R(seed)
    for i in range(int(w * h * 14)):
        P(j, ell(x + g.uniform(-.48, .48) * w, y + g.uniform(-.47, .47) * h, .018, .014), 'a87c48', 0)
    n, c = max(3, int(w / .62)), ('f4f0e2', 'f6e27a', 'f0b8b0', 'b8dcea', 'c8e8b8')
    m = max(1, int(h / .62))
    for r in range(m):
        for i in range(n):
            u = (i + r * n)
            sheet(j, x - w / 2 + (i + .5) * w / n + g.uniform(-.05, .05), y + h / 2 - (r + .5) * h / m + g.uniform(-.04, .04), w / n * g.uniform(.70, .92), h / m * g.uniform(.68, .92), c[int(g.integers(0, 5))], float(g.uniform(-7, 7)),
                  words[u] if u < len(words) else None, pic=(None, 'chart', None, 'face', 'sun', None)[(u * 5 + seed) % 6] if u >= len(words) else None)


def frame(j, x, y, w, h, kind='hill', c='7a5230', a=0):
    q = at(j, x, y, 1, a)
    B(q, -w / 2, -h / 2, w / 2, h / 2, c, .022)
    B(q, -w / 2 + .07, -h / 2 + .07, w / 2 - .07, h / 2 - .07, 'f4efe0', .006)
    x0, x1, y0, y1 = -w / 2 + .13, w / 2 - .13, -h / 2 + .13, h / 2 - .13
    B(q, x0, y0, x1, y1, '9fd0e4' if kind != 'diploma' else 'f8f4e4', .004)
    if kind == 'hill':
        P(q, poly((x0, y0), (x0, y0 + .15), (x0 * .3, y0 + (y1 - y0) * .62), (x1 * .3, y0 + .2), (x1 * .7, y0 + (y1 - y0) * .5), (x1, y0 + .2), (x1, y0)), '6a9a5a', .004)
        P(q, ell(x1 * .5, y1 - .12, .07, .07), 'f6d84a', .004)
    if kind == 'diploma':
        T(q, 'DIPLOMA', 0, y1 - .10, .15, '3a3f55')
        for i in range(3):
            B(q, x0 + .08, y1 - .27 - i * .08, x1 - .08 - .1 * (i % 2), y1 - .25 - i * .08, '98948a', 0)
        P(q, ell(x1 - .12, y0 + .10, .07, .07), 'd0342c', .005)
    if kind == 'boss':
        P(q, poly((-.16, y0), (.16, y0), (.12, y0 + .18), (-.12, y0 + .18)), '3a3f55', .004)
        P(q, ell(0, y0 + .31, .13, .15), 'eec4a0', .005)
        for s in (-1, 1):
            P(q, ell(s * .045, y0 + .33, .014, .016), '2a2a2e', 0)


def hooks(j, x, y, n=3, cs=('3a5a8a', 'c8a030', '8a3a3a')):
    """A rail with coats on it."""
    B(j, x, y, x + n * .55, y + .14, '8a6238', .014)
    for i in range(n):
        a = x + .28 + i * .55
        P(j, ell(a, y + .03, .035, .045), 'c8b070', .006)
        if i < len(cs) and cs[i]:
            P(j, smooth((a, y + .02), (a - .20, y - .22), (a - .26, y - 1.15), (a + .24, y - 1.18), (a + .20, y - .22)), cs[i], .018)
            ln(j, [(a, y - .1), (a + .02, y - 1.12)], dk(cs[i], .65), .016)
            ln(j, [(a - .14, y - .35), (a - .16, y - .95)], dk(cs[i], .72), .012)


def camera_(j, x, y, s=1):
    B(j, x - .06, y, x + .06, y + .16, '8a9096', .008)
    P(j, poly((x - .05 * s, y + .04), (x + .36 * s, y - .06), (x + .33 * s, y - .24), (x - .08 * s, y - .13)), 'e4e6e4', .012)
    P(j, ell(x + .36 * s, y - .15, .045, .085), '22242a', .005)
    P(j, ell(x + .04 * s, y - .05, .016, .016), 'e03a2a', 0)


def exitsign(j, x, y):
    B(j, x - .42, y - .18, x + .42, y + .18, 'f4f0ea', .016)
    T(j, 'EXIT', x, y, .30, 'd0302a')
    P(j, poly((x + .30, y - .05), (x + .37, y), (x + .30, y + .05)), 'd0302a', 0)


def sprinkler(j, x, y):
    B(j, x - .02, y - .12, x + .02, y, 'c0c4c8', .004)
    P(j, ell(x, y - .13, .07, .02), 'c0c4c8', .004)


def pipes(j, y, x0=-10, x1=10, c='b8bab4', r=.10):
    B(j, x0, y - r, x1, y + r, c, .018)
    B(j, x0, y + r * .35, x1, y + r * .62, tone(c, 1.12), 0)
    for x in np.arange(x0 + 1.2, x1, 2.7):
        B(j, x, y - r * 1.35, x + .12, y + r * 1.35, tone(c, .84), .010)


def sticky(j, x, y, n=4, seed=2):
    g = R(seed)
    for i in range(n):
        q = at(j, x + i * .17 + g.uniform(-.02, .02), y + g.uniform(-.06, .06), 1, g.uniform(-9, 9))
        B(q, -.075, -.075, .075, .075, ('f6e27a', 'f0a8b8', 'a8e0c0', 'a8d0f0')[i % 4], .006)
        for m in range(2):
            B(q, -.05, .02 - m * .04, .045, .03 - m * .04, '6a665a', 0)


# ------------------------------------------------------------ on floors and tables
def bin_(j, x, y, k=1.0, c='7c8288', full=1):
    q = at(j, x, y, k)
    g = R(int(abs(x * 31)))
    for i in range(5 * full):
        a, b, r = g.uniform(-.24, .24), g.uniform(.62, .80), g.uniform(.10, .16)
        P(q, smooth((a - r, b), (a - r * .4, b + r), (a + r * .6, b + r * .8), (a + r, b), (a, b - r * .6)), ('f2eee2', 'f6e27a', 'e4dccc')[i % 3], .010)
    P(q, poly((-.30, 0), (.30, 0), (.38, .68), (-.38, .68)), c, .020)
    for i in range(4):
        ln(q, [(-.20 + i * .135, .05), (-.25 + i * .17, .58)], dk(c, .7), .014)
    B(q, -.40, .62, .40, .70, tone(c, 1.15), .010)


def balls(j, x, y, n=4, spread=.9, seed=1):
    """Paper balls that missed the bin."""
    g = R(seed)
    for i in range(n):
        a, b, r = x + g.uniform(-spread, spread), y + g.uniform(-.25, .25), g.uniform(.07, .13)
        P(j, smooth((a - r, b), (a - r * .4, b + r), (a + r * .6, b + r * .8), (a + r, b - .02), (a + r * .3, b - r * .7), (a - r * .6, b - r * .6)), ('f2eee2', 'f6eaa0')[i % 2], .008)
        ln(j, [(a - r * .5, b), (a, b + r * .3), (a + r * .4, b - .01)], 'c0bbaa', .010)


def plant(j, x, y, k=1.0, pot='b0623c', c='4a8a3c'):
    q = at(j, x, y, k)
    for i, a in enumerate(range(-66, 67, 19)):
        s, t = np.sin(np.radians(a)), np.cos(np.radians(a))
        h = 1.25 - .003 * abs(a)
        P(q, smooth((-.03, .55), (s * h * .5 - .12 * t, .6 + t * h * .55), (s * h, .6 + t * h), (s * h * .55 + .12 * t, .6 + t * h * .45)), (c, tone(c, 1.18), tone(c, .86))[i % 3], .012)
        ln(q, [(0, .58), (s * h * .5, .6 + t * h * .5), (s * h * .86, .6 + t * h * .86)], dk(c, .66), .012)
    P(q, poly((-.32, 0), (.32, 0), (.42, .58), (-.42, .58)), pot, .020)
    B(q, -.46, .52, .46, .68, tone(pot, 1.12), .014)
    ln(q, [(-.30, .30), (.33, .30)], dk(pot, .75), .02)


def cooler(j, x, y, k=1.0):
    q = at(j, x, y, k)
    B(q, -.34, 0, .34, 1.35, 'e8e8e4', .022, .05)
    P(q, smooth((-.30, 1.32), (-.33, 1.75), (-.28, 2.15), (.28, 2.15), (.33, 1.75), (.30, 1.32)), 'a8d8ea', .016)
    for i in range(3):
        ln(q, [(-.30, 1.55 + i * .2), (.30, 1.55 + i * .2)], '88c0d8', .02)
    for a in (-.10, .06):
        P(q, ell(a, 1.45 + a, .03, .03), 'd8f0f8', 0)
    B(q, -.24, .72, .24, 1.14, '9aa0a6', .008)
    for a, c in ((-.12, '3a78c8'), (.12, 'd0342c')):
        B(q, a - .04, .98, a + .04, 1.08, c, .006)
    B(q, -.20, .72, .20, .78, '5a6066', .004)


def files(j, x, y, k=1.0, n=3, c='8a9298'):
    """Filing cabinet, one drawer open."""
    q = at(j, x, y, k)
    B(q, -.48, 0, .48, n * .62 + .06, c, .022)
    for i in range(n):
        o = .05 if i == n - 1 else 0
        if o:
            for m in range(6):
                B(q, -.36 + m * .11, .50 + i * .62, -.27 + m * .11, .72 + i * .62, ('f2e6b8', 'f4f0e2', 'e0c078')[m % 3], .006)
        B(q, -.42 - o, .06 + i * .62 - o, .42 + o, .60 + i * .62 - o, tone(c, 1.10), .010 + o * .2)
        B(q, -.12, .36 + i * .62 - o, .12, .46 + i * .62 - o, 'f4f0e2', .004)
        B(q, -.10, .24 + i * .62 - o, .10, .29 + i * .62 - o, '4a5058', .006)


def books(j, x, y, w, h=.42, seed=1, lean=1):
    """A full row of books and binders, one of them fallen over."""
    g, a = R(seed), x
    C = ('8a3a34', '3a5a8a', '4a7a4a', 'c8a030', '6a4a7a', 'd8d0bc', '2f4a54', 'b8623a')
    while a < x + w - .16:
        t, u = g.uniform(.07, .16), h * g.uniform(.70, .98)
        if lean and g.random() < .08 and a + .4 < x + w:
            P(j, poly((a, y), (a + .10, y), (a + .30, y + u * .86), (a + .20, y + u * .90)), C[int(g.integers(0, 8))], .008)
            a += .32
            continue
        c = C[int(g.integers(0, 8))]
        B(j, a, y, a + t, y + u, c, .008)
        if t > .10:
            B(j, a + .02, y + u * .62, a + t - .02, y + u * .80, 'f0e8d0', 0)
        else:
            B(j, a + .015, y + u * .78, a + t - .015, y + u * .83, tone(c, 1.5), 0)
        a += t + .008


def shelf(j, x, y, w, h, rows=3, c='8a6238', seed=1, back=None):
    """A shelf that is full: books, boxes, jars, a cup somebody won."""
    B(j, x, y, x + w, y + h, c, .026)
    B(j, x + .08, y + .08, x + w - .08, y + h - .08, back or dk(c, .62), .004)
    g, s = R(seed), (h - .08) / rows
    for r in range(rows):
        b = y + .08 + r * s
        if r:
            B(j, x + .05, b - .07, x + w - .05, b, tone(c, 1.12), .010)
        u = x + .14
        while u < x + w - .35:
            p, z = int(g.integers(0, 5)), min(x + w - .14 - u, g.uniform(.7, 1.3))
            if p <= 1 or z < .5:
                books(j, u, b, z, s * .80, int(g.integers(0, 999)))
            elif p == 2:
                B(j, u, b, u + min(z, .62), b + s * .55, 'b98a58', .012)
                B(j, u + .02, b + s * .40, u + min(z, .62) - .02, b + s * .44, 'd8c8a0', 0)
                z = min(z, .66)
            elif p == 3:
                for m in range(int(z / .2)):
                    B(j, u + m * .2, b, u + .15 + m * .2, b + s * .42, C6[(m + r) % 6], .008, .03)
                    B(j, u + m * .2 + .03, b + s * .42, u + .12 + m * .2, b + s * .52, 'e8e4d8', .005)
            else:
                P(j, poly((u + .10, b), (u + .34, b), (u + .27, b + s * .25), (u + .17, b + s * .25)), 'd8a828', .008)
                P(j, smooth((u + .06, b + s * .75), (u + .38, b + s * .75), (u + .32, b + s * .35), (u + .12, b + s * .35)), 'e8bc38', .010)
                z = .46
            u += z + .07


def boxes(j, x, y, k=1.0, n=3, seed=1, word=None):
    q, g = at(j, x, y, k), R(seed)
    for i in range(n):
        a, b, w, h = ((-.55, 0, 1.15, .72), (.68, 0, .85, .55), (-.40, .72, .85, .52), (.10, 1.24, .5, .35))[i % 4]
        c = ('b98650', 'a87848', 'c89660')[i % 3]
        B(q, a, b, a + w, b + h, c, .020)
        B(q, a + w * .42, b, a + w * .55, b + h, 'd8c08c', .003)
        B(q, a + .06, b + h * .18, a + w * .34, b + h * .48, 'f2ecdc', .004)
        for m in range(2):
            B(q, a + .09, b + h * (.38 - m * .12), a + w * .28, b + h * (.41 - m * .12), '6a665a', 0)
        P(q, poly((a + w - .16, b + .08), (a + w - .06, b + .08), (a + w - .06, b + .13), (a + w - .11, b + .20), (a + w - .16, b + .13)), '6a4420', 0)
    if word:
        T(q, word, 0, .54, .18, '5a3a1c')


def mug(j, x, y, c='f4f0e6', k=1.0):
    q = at(j, x, y, k)
    P(q, (ell(.11, .10, .07, .08), ell(.11, .10, .04, .05)), c, .005)
    B(q, -.09, 0, .09, .22, c, .010, .02)
    P(q, ell(0, .22, .09, .025), '4a2c1a', .003)


def keyboard(j, x, y, w=.72, c='d8d8d2'):
    P(j, poly((x, y), (x + w, y), (x + w - .05, y + .12), (x + .05, y + .12)), c, .010)
    for r in range(3):
        for i in range(int(w / .062) - 2):
            B(j, x + .06 + i * .06, y + .018 + r * .032, x + .105 + i * .06, y + .040 + r * .032, tone(c, .80), 0)


def lamp(j, x, y, k=1.0, c='3a8a5a'):
    q = at(j, x, y, k)
    P(q, ell(0, .03, .22, .06), '8a7440', .010)
    B(q, -.025, .03, .025, .50, 'c0a050', .006)
    P(q, poly((-.34, .42), (.34, .42), (.20, .70), (-.20, .70)), c, .016)
    B(q, -.32, .42, .32, .46, 'fff0b0', 0)


def papers(j, x, y, n=5, w=.42, seed=1):
    """A heap of paper lying down."""
    g = R(seed)
    for i in range(n):
        a, b = x + g.uniform(-.04, .04), y + i * .032
        P(j, poly((a, b), (a + w, b + g.uniform(-.01, .01)), (a + w, b + .035), (a, b + .04)), ('f4f0e4', 'e6e0d0', 'f6eec0')[i % 3], .005)


def crack(j, x, y, s=1.0, c='8a8474', seed=1):
    g, p = R(seed), [(x, y)]
    for i in range(6):
        p.append((p[-1][0] + s * g.uniform(.10, .26), p[-1][1] + s * g.uniform(-.09, .07)))
    ln(j, p, c, .016)
    for i in (2, 4):
        ln(j, [p[i], (p[i][0] + s * .10, p[i][1] - s * .10), (p[i][0] + s * .20, p[i][1] - s * .12)], c, .011)


def stain(j, x, y, w=.8, c='a89c84', seed=1):
    g = R(seed)
    P(j, smooth(*[(x + w * np.cos(t) * g.uniform(.75, 1.1), y + w * .20 * np.sin(t) * g.uniform(.75, 1.1)) for t in np.linspace(0, 2 * np.pi, 11, endpoint=False)]), c, 0)


def floor(j, c, seed=1, n=9, y0=-1.5, y1=-5.0, x=8.5):
    """Scuffs, cracks and spots, all over."""
    g = R(seed)
    for i in range(n):
        a, b = g.uniform(-x, x), g.uniform(y1, y0)
        if i % 3 == 0:
            crack(j, a, b, g.uniform(.6, 1.2), tone(c, .74), int(g.integers(0, 99)))
        elif i % 3 == 1:
            stain(j, a, b, g.uniform(.25, .6), tone(c, .92), int(g.integers(0, 99)))
        else:
            ln(j, [(a, b), (a + .3, b + .04), (a + .62, b + .02)], tone(c, .84), .03)
    for i in range(n * 5):
        P(j, ell(g.uniform(-x, x), g.uniform(y1, y0), .018, .010), tone(c, .72), 0)


def cable(j, a, b, sag=.3, c='2a2c34', w=.035):
    ln(j, [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - sag * np.sin(u * np.pi)) for u in np.linspace(0, 1, 14)], c, w, .004)


def broom(j, x, y, k=1.0, a=6):
    q = at(j, x, y, k, a)
    B(q, -.03, .3, .03, 2.1, 'c8a060', .010)
    P(q, poly((-.24, 0), (.24, 0), (.14, .40), (-.14, .40)), 'e0c050', .014)
    for i in range(5):
        ln(q, [(-.17 + i * .085, .02), (-.10 + i * .05, .34)], 'b08a30', .012)


def bucket(j, x, y, k=1.0, c='3a78c8'):
    q = at(j, x, y, k)
    P(q, (ell(0, .50, .30, .26), ell(0, .50, .27, .23)), '9aa0a6', .004)
    P(q, poly((-.24, 0), (.24, 0), (.32, .50), (-.32, .50)), c, .016)
    P(q, ell(0, .50, .32, .07), dk(c, .6), .004)
    ln(q, [(-.27, .30), (.28, .30)], dk(c, .7), .02)


def wet(j, x, y, k=1.0):
    q = at(j, x, y, k)
    P(q, poly((-.34, 0), (.34, 0), (.16, .95), (-.16, .95)), 'f2c82c', .020)
    T(q, 'WET', 0, .55, .22, '2a2a2e')
    T(q, 'DUH', 0, .28, .20, '2a2a2e')


def teddy(j, x, y, k=1.0, c='a86a3a'):
    q = at(j, x, y, k)
    for s in (-1, 1):
        P(q, ell(s * .17, .07, .10, .08), c, .008)
        P(q, ell(s * .20, .30, .07, .11, s * 30), c, .008)
        P(q, ell(s * .12, .66, .06, .06), c, .006)
    P(q, ell(0, .22, .18, .20), c, .010)
    P(q, ell(0, .22, .10, .12), tone(c, 1.35), .004)
    P(q, ell(0, .53, .16, .15), c, .010)
    P(q, ell(0, .48, .07, .05), tone(c, 1.45), .004)
    for s in (-1, 1):
        P(q, ell(s * .055, .56, .016, .018), '1c1a1f', 0)
    P(q, ell(0, .50, .02, .015), '1c1a1f', 0)


def blocks(j, x, y, k=1.0):
    q = at(j, x, y, k)
    for a, b, c, s in ((-.30, 0, 'd8402f', 'A'), (.02, 0, '3a78c8', 'B'), (-.14, .30, 'e8b428', 'C')):
        B(q, a, b, a + .28, b + .28, c, .012)
        B(q, a + .04, b + .04, a + .24, b + .24, tone(c, 1.3), .003)
        T(q, s, a + .14, b + .14, .17, dk(c, .6))


def vase(j, x, y, k=1.0, c='4a90c0'):
    q = at(j, x, y, k)
    for i, a in enumerate((-.22, -.08, .08, .22)):
        ln(q, [(0, .30), (a * .6, .52), (a, .74 - .1 * (i % 2))], '4a8a3c', .02)
        for t in range(5):
            P(q, ell(a + .055 * np.cos(t * 1.257), .76 - .1 * (i % 2) + .055 * np.sin(t * 1.257), .042, .042), ('d8402f', 'f0c838', 'c85a98', 'f4f0ec')[i], .004)
        P(q, ell(a, .76 - .1 * (i % 2), .03, .03), 'f6e27a', .003)
    P(q, smooth((-.09, 0), (-.14, .20), (-.07, .36), (.07, .36), (.14, .20), (.09, 0)), c, .012)
    ln(q, [(-.12, .20), (.12, .20)], tone(c, 1.35), .03)


def wheelchair(j, x, y, k=1.0):
    q = at(j, x, y, k)
    B(q, -.40, .62, .44, .76, '2f4a6a', .014)
    P(q, poly((-.50, .66), (-.36, .66), (-.46, 1.55), (-.60, 1.55)), '2f4a6a', .014)
    ln(q, [(-.56, 1.55), (-.78, 1.60)], '3a3e46', .06, .006)
    ln(q, [(-.44, 1.02), (.34, 1.02), (.36, .74)], '9aa2aa', .05, .006)
    ln(q, [(.42, .68), (.56, .20), (.80, .16)], '9aa2aa', .05, .006)
    P(q, (ell(-.18, .46, .46, .46), ell(-.18, .46, .39, .39)), '2a2a2e', .012)
    for a in range(0, 180, 30):
        c, s = np.cos(np.radians(a)) * .40, np.sin(np.radians(a)) * .40
        ln(q, [(-.18 - c, .46 - s), (-.18 + c, .46 + s)], 'b8bec6', .012)
    P(q, ell(-.18, .46, .07, .07), '9aa2aa', .006)
    P(q, ell(.50, .12, .12, .12), '2a2a2e', .008)


def cart(j, x, y, k=1.0):
    """Medical trolley."""
    q = at(j, x, y, k)
    for s in (-1, 1):
        B(q, s * .55 - .03, .12, s * .55 + .03, 1.30, '9aa2aa', .008)
        P(q, ell(s * .55, .07, .08, .08), '2a2a2e', .006)
    for b in (.35, .92):
        B(q, -.62, b, .62, b + .08, 'c8d0d4', .012)
    B(q, -.66, 1.28, .66, 1.38, 'dce2e4', .014)
    for i, c in enumerate(('f4f4f0', 'e8a030', '4a90c0', 'f4f4f0')):
        B(q, -.50 + i * .24, 1.38, -.34 + i * .24, 1.62 + .08 * (i % 2), c, .008, .03)
        B(q, -.47 + i * .24, 1.62 + .08 * (i % 2), -.37 + i * .24, 1.68 + .08 * (i % 2), 'f4f4f0' if i % 3 else 'd0342c', .004)
    for i in range(3):
        B(q, -.50 + i * .34, 1.00, -.22 + i * .34, 1.18, ('a8d8ea', 'f2ecdc', 'f0b8b0')[i], .008)
        papers(q, -.50 + i * .36, .43, 4, .28, i)


def balloon(j, x, y, k=1.0, c='d8402f', s=None, drop=1.6):
    q = at(j, x, y, k)
    ln(q, [(0, -.38), (.05, -.38 - drop * .5), (-.02, -.38 - drop)], 'f4f2ea', .014)
    P(q, smooth((0, -.38), (-.30, -.02), (-.26, .34), (0, .46), (.26, .34), (.30, -.02)), c, .018)
    P(q, poly((-.05, -.44), (.05, -.44), (0, -.36)), dk(c, .75), .005)
    P(q, ell(-.12, .20, .05, .09, 25), tone(c, 1.5), 0)
    if s:
        T(q, s, 0, .06, .15, 'f6f4ec')


def magazines(j, x, y, seed=1):
    g = R(seed)
    for i in range(4):
        q = at(j, x + i * .11, y + i * .03, 1, g.uniform(-14, 14))
        B(q, -.16, -.10, .16, .10, C6[(i + seed) % 6], .006)
        B(q, -.12, .02, .10, .07, 'f6f4ec', 0)


# ------------------------------------------------------------ outdoors
def bush(j, x, y, k=1.0, c='4a7a3c', berries=None):
    q, g = at(j, x, y, k), R(int(abs(x * 77)))
    for i, (a, b, r) in enumerate(((-.55, .20, .36), (.55, .18, .38), (-.20, .42, .42), (.25, .40, .40), (0, .12, .5))):
        P(q, smooth(*[(a + r * (1 + .14 * (m % 2)) * np.cos(t), max(-.05, b + r * .8 * np.sin(t))) for m, t in enumerate(np.linspace(0, 2 * np.pi, 13, endpoint=False))]), tone(c, (1, .9, 1.1, 1.02, .94)[i]), .014)
    for i in range(16):
        a, b = g.uniform(-.7, .7), g.uniform(.08, .66)
        P(q, ell(a, b, .05, .025, g.uniform(-60, 60)), berries if berries and i % 2 else tone(c, 1.32 if i % 2 else .72), 0 if not berries else .004)


def tuft(j, x, y, k=1.0, c='4f8a34'):
    for a in (-24, -8, 8, 24):
        s = np.sin(np.radians(a))
        P(j, poly((x + s * .06 * k - .015 * k, y), (x + s * .06 * k + .015 * k, y), (x + s * .5 * k, y + .24 * k)), c, 0)


def lawn(j, y0, y1, n=40, c='4f8a34', seed=1, x=9, flowers=1, gap=0):
    g = R(seed)
    for i in range(n):
        a, b = g.uniform(-x, x), g.uniform(y0, y1)
        if abs(a) < gap:
            continue
        tuft(j, a, b, g.uniform(.6, 1.1), tone(c, g.uniform(.85, 1.2)))
        if flowers and i % 5 == 0:
            P(j, ell(a + .2, b + .10, .035, .035), ('f4f0ec', 'f0c838', 'd87ab0')[i % 3], .003)


def pine(j, x, y, k=1.0, c='2f6a48', snow=0):
    P(j, poly((x - .07 * k, y), (x + .07 * k, y), (x + .05 * k, y + .3 * k), (x - .05 * k, y + .3 * k)), '6a4a30', .008)
    for i, (w, b, h) in enumerate(((.52, .20, .75), (.42, .60, .70), (.30, 1.0, .68))):
        e = [(x + (-w + u * 2 * w / 6) * k, y + (b - .06 * (m % 2)) * k) for m, u in enumerate(range(7))]
        P(j, np.array(e + [(x, y + (b + h) * k)]), tone(c, (.88, 1, 1.12)[i]), .012)
        if snow:
            P(j, poly((x - w * .32 * k, y + (b + h * .52) * k), (x - w * .08 * k, y + (b + h * .46) * k), (x + w * .18 * k, y + (b + h * .56) * k), (x, y + (b + h) * k)), 'f2f6f8', .006)


def mountains(j, y, c='7a90a8', seed=1, h=2.0, snow=1, x0=-10, x1=10, step=2.3):
    g, x = R(seed), x0
    while x < x1:
        t = h * g.uniform(.65, 1.1)
        w = step * g.uniform(.9, 1.3)
        c_ = tone(c, g.uniform(.9, 1.08))
        P(j, poly((x - w, y), (x - w * .45, y + t * .55), (x - w * .28, y + t * .52), (x, y + t), (x + w * .30, y + t * .60), (x + w * .46, y + t * .58), (x + w, y)), c_, .016)
        if snow:
            P(j, poly((x - w * .17, y + t * .72), (x - w * .10, y + t * .66), (x - w * .03, y + t * .74), (x + w * .06, y + t * .64), (x + w * .13, y + t * .78), (x, y + t)), 'f4f6f8', .006)
        for i in range(3):
            ln(j, [(x + w * (.05 + i * .13), y + t * (.6 - i * .16)), (x + w * (.14 + i * .13), y + t * (.42 - i * .14)), (x + w * (.12 + i * .15), y + t * (.30 - i * .10))], tone(c_, .84), .03)
        x += step


def hydrant(j, x, y, k=1.0):
    q = at(j, x, y, k)
    B(q, -.20, 0, .20, .10, 'b02a24', .010)
    P(q, smooth((-.15, .08), (-.15, .52), (0, .74), (.15, .52), (.15, .08)), 'd0342c', .016)
    for s in (-1, 1):
        B(q, s * .19 - .06, .34, s * .19 + .06, .48, 'c8302a', .008)
    B(q, -.18, .52, .18, .58, 'e8b428', .006)
    P(q, ell(0, .36, .06, .06), 'e8b428', .006)


def bench(j, x, y, k=1.0, c='8a5a34'):
    q = at(j, x, y, k)
    for s in (-1, 1):
        B(q, s * .72 - .05, 0, s * .72 + .05, 1.0, '3a3e46', .010)
    for b in (.40, .66, .84):
        B(q, -.95, b, .95, b + .12, tone(c, 1 + (b - .4) * .3), .012)


def lamppost(j, x, y, k=1.0, c='3a4048', flag=None):
    q = at(j, x, y, k)
    B(q, -.12, 0, .12, .25, c, .012)
    B(q, -.05, .2, .05, 3.0, c, .012)
    ln(q, [(0, 2.95), (.20, 3.14), (.55, 3.12)], c, .07, .008)
    P(q, poly((.38, 3.10), (.86, 3.10), (.76, 3.24), (.46, 3.24)), c, .010)
    B(q, .42, 3.04, .82, 3.10, 'fff2b8', .004)
    if flag:
        B(q, .08, 1.7, .62, 2.7, flag[0], .012)
        T(q, flag[1], .35, 2.2, .20, 'f6f4ec')


def pigeon(j, x, y, k=1.0, f=1):
    q = at(j, x, y, k)
    for a in (-.03, .05):
        ln(q, [(a, 0), (a, .10)], 'd87a5a', .02)
    P(q, smooth((-.26 * f, .16), (-.05 * f, .08), (.16 * f, .16), (.18 * f, .32), (.02 * f, .30)), '8a94a4', .008)
    P(q, smooth((-.24 * f, .18), (-.02 * f, .15), (.08 * f, .24), (-.04 * f, .27)), '6a7484', .004)
    P(q, ell(.17 * f, .36, .07, .07), '6a8a80', .006)
    P(q, poly((.22 * f, .37), (.31 * f, .34), (.22 * f, .33)), 'e8b040', 0)
    P(q, ell(.19 * f, .375, .014, .014), '1c1a1f', 0)


def bird(j, x, y, k=1.0, c='3a4a5a'):
    ln(j, [(x - .22 * k, y + .05 * k), (x - .10 * k, y + .11 * k), (x, y), (x + .10 * k, y + .11 * k), (x + .22 * k, y + .05 * k)], c, .025 * k)


def manhole(j, x, y, w=.62):
    P(j, ell(x, y, w, w * .24), '3c3e44', .006)
    P(j, ell(x, y, w * .86, w * .20), '4c4e55', .003)
    for i in range(-2, 3):
        ln(j, [(x + i * w * .28, y - w * .12), (x + i * w * .28, y + w * .12)], '34363c', .025)


def road(j, y0, y1, seed=1, c='5a5c62'):
    """Patches, cracks and grit."""
    g = R(seed)
    for i in range(5):
        stain(j, g.uniform(-8, 8), g.uniform(y0, y1), g.uniform(.5, 1.1), tone(c, (.88, 1.08)[i % 2]), i)
        crack(j, g.uniform(-8, 7), g.uniform(y0, y1), g.uniform(.8, 1.4), tone(c, .72), i + 5)
    for i in range(70):
        P(j, ell(g.uniform(-9, 9), g.uniform(y0, y1), .02, .012), tone(c, (.78, 1.3)[i % 2]), 0)


def wires(j, y, x0=-10, x1=10, sag=.4, c='3a3e46'):
    for d in (0, .16, .30):
        cable(j, (x0, y - d), (x1, y - d + .1), sag, c, .02)


def car(j, x, y, k=1.0, c='3a78a8', f=1, z=1.0):
    """A small car with somebody in it."""
    q = joint(None, (x, y, z))
    q.scale = (k * f, k, 1)
    P(q, ell(0, .02, 2.05, .13), '2e3036', 0)
    P(q, smooth((-1.80, .28), (-1.82, .78), (-1.15, .92), (-.70, 1.46), (.60, 1.48), (1.10, .94), (1.80, .80), (1.86, .28), (0, .22)), c, .024)
    P(q, poly((-.92, .96), (-.58, 1.36), (-.06, 1.36), (-.06, .96)), 'b0d8e2', .008)
    P(q, poly((.04, .96), (.04, 1.36), (.52, 1.36), (.88, .96)), 'b0d8e2', .008)
    P(q, ell(.28, 1.12, .13, .16), 'e8c2a0', .006)
    P(q, smooth((.14, 1.16), (.16, 1.30), (.28, 1.32), (.42, 1.26), (.40, 1.16), (.28, 1.22)), '5a3a24', .004)
    P(q, ell(.33, 1.14, .02, .025), '1c1a1f', 0)
    ln(q, [(-.01, .30), (-.01, .94)], dk(c, .7), .02)
    ln(q, [(-1.78, .60), (1.82, .62)], tone(c, .80), .03)
    for a in (-.24, .66):
        B(q, a, .72, a + .16, .77, tone(c, .6), 0)
    B(q, 1.66, .56, 1.86, .72, 'fbeeb0', .006)
    B(q, -1.84, .56, -1.70, .72, 'd0342c', .006)
    B(q, 1.60, .28, 1.92, .38, '9aa0a6', .006)
    for a in (-1.10, 1.12):
        P(q, ell(a, .28, .34, .34), '1c1c20', .012)
        P(q, ell(a, .28, .18, .18), 'b8bcc0', .006)
        for t in range(5):
            P(q, ell(a + .10 * np.cos(t * 1.257), .28 + .10 * np.sin(t * 1.257), .03, .03), '5a5e66', 0)


def walker(who, x, y, k, f=1, z=.6, step=1, **q):
    """Somebody who has nothing to do with it. They stand: a figure frozen in mid-step would show."""
    people.person(who, x, y, view='side', face=f, k=k, z=z, arms=((6, 0), (58, 0))[step < 0], **q)


def acunit(j, x, y, w=.62):
    B(j, x, y, x + w, y + .36, 'd4d6d2', .014)
    for i in range(6):
        B(j, x + .05, y + .05 + i * .045, x + w - .05, y + .065 + i * .045, '8a8e90', 0)


def hedge(j, x0, x1, y, h=.5, c='4a7a3c'):
    g, up = R(int(abs(x0 * 13))), []
    for i, x in enumerate(np.arange(x0, x1, .14)):
        up.append((x, y + h * (1 + .12 * (i % 2)) + g.uniform(-.03, .03)))
    P(j, np.array(up + [(x1, y), (x0, y)]), c, .016)
    for i in range(int((x1 - x0) * 9)):
        P(j, ell(g.uniform(x0 + .1, x1 - .1), y + g.uniform(.06, h * .92), .05, .025, g.uniform(-60, 60)), tone(c, (1.28, .76)[i % 2]), 0)


# ================================================================ the sets
D = {}


def d_office(j, count='3', door=0, tv=None):
    pipes(j, 3.60, -6.2, 6.6, 'a8aca6', .07)
    vent(j, 1.9, 3.44, .9, .26)
    for x in (-1.9, 1.55):
        sprinkler(j, x, 3.72)
    outlet(j, 1.62, -.46, .9), outlet(j, 4.62, .15, .9), switch(j, 4.68, .80)
    camera_(j, 6.0, 3.05, -1)
    # what is on the wall between window and counter, and over the desk
    sheet(j, -1.92, 2.95, .52, .62, 'f6e27a', -5, 'BUG', lines=3), sheet(j, -1.95, 2.22, .56, .70, 'f4f0e2', 4, pic='chart'), sheet(j, -1.90, 1.50, .50, .52, 'f0b8b0', -3, lines=4)
    sheet(j, 1.68, 2.90, .46, .58, 'b8dcea', 5, pic='face'), sheet(j, 1.68, 2.18, .44, .62, 'f4f0e2', -4, 'BILL'), sheet(j, 1.66, 1.50, .46, .50, 'f4f0e2', 3, 'BILL')
    sheet(j, 3.75, 1.95, .5, .46, 'f6e27a', -6, 'RENT?', lines=2), sheet(j, 3.86, 1.36, .6, .50, 'f4f0e2', 4, 'FINAL', lines=2)
    sticky(j, -4.1, .56, 6, 3), sticky(j, -.80, .52, 5, 6)
    sheet(j, -4.76, .55, .34, .44, 'f4f0e2', 3, pic='sun')
    # window sill
    B(j, -5.0, 1.12, -2.2, 1.25, 'd6d0be', .014)
    plant(j, -4.45, 1.25, .34, 'c8703c', '7a7a3a'), mug(j, -3.95, 1.25, 'd8402f'), mug(j, -2.62, 1.25, '3a78c8')
    P(j, smooth((-3.4, 1.25), (-3.3, 1.38), (-3.05, 1.38), (-2.95, 1.25)), '3a3a40', .005)          # a dead fly's bigger cousin: the mouse
    # on the desk
    keyboard(j, -4.15, -.72), keyboard(j, -.80, -.74, .70, '3a3e48')
    P(j, ell(.10, -.68, .07, .045), '3a3e48', .006), P(j, ell(-3.28, -.66, .07, .045), 'd8d8d2', .006)
    papers(j, -2.98, -.80, 7, .44, 4), mug(j, .42, -.78, 'f4f0e6', .95), mug(j, -4.52, -.78, 'e8b428', .85)
    P(j, smooth((.62, -.74), (.70, -.62), (.86, -.62), (.90, -.74)), 'e8d8a8', .006), B(j, .60, -.79, .94, -.74, 'e4e0d2', .006)     # half a sandwich
    for i, c in enumerate(('c8302a', 'e8b428', 'e8b428')):
        P(j, ell(-1.98 + i * .22, -.38 + .02 * i, .045, .03), c, .004)
    cable(j, (-3.5, -.95), (-1.9, -1.0), .55), cable(j, (-.3, -.95), (.75, -1.0), .75, 'd8d4c8'), cable(j, (-4.2, -1.0), (-5.0, -1.05), .35, 'c8302a')
    # under it: the computer, a fan, socks
    B(j, -.95, -2.0, -.35, -1.05, '2f333c', .020)
    for i in range(3):
        B(j, -.87, -1.25 - i * .09, -.43, -1.20 - i * .09, '565c68', 0)
    P(j, ell(-.65, -1.72, .10, .10), '4a90e0', .004)
    P(j, ell(.35, -1.45, .33, .33), 'c0c4c8', .014)
    for a in range(0, 360, 90):
        P(j, ell(.35 + .14 * np.cos(np.radians(a + 20)), -1.45 + .14 * np.sin(np.radians(a + 20)), .15, .07, a + 20), '7a90a4', .004)
    P(j, ell(.35, -1.45, .06, .06), '5a6066', .004), B(j, .30, -1.95, .40, -1.78, '8a9096', .006), P(j, ell(.35, -1.97, .24, .05), '8a9096', .006)
    # chair
    P(j, smooth((-1.95, -1.55), (-1.98, -.62), (-1.62, -.42), (-1.10, -.42), (-1.02, -.62), (-1.05, -1.55)), '2f333c', .022)
    ln(j, [(-1.80, -1.30), (-1.50, -1.25), (-1.22, -1.30)], '4a505c', .03), ln(j, [(-1.80, -.95), (-1.50, -.90), (-1.22, -.95)], '4a505c', .03)
    P(j, poly((-1.72, -.98), (-1.42, -.92), (-1.40, -.78), (-1.70, -.84)), '9aa0a6', .005)              # tape on it
    P(j, smooth((-2.10, -1.75), (-2.02, -1.52), (-1.0, -1.52), (-.92, -1.75)), '3a3f4a', .018)
    B(j, -1.55, -2.25, -1.47, -1.75, '6a6e74', .006)
    for a in (-.45, 0, .45):
        ln(j, [(-1.51, -2.25), (-1.51 + a, -2.42)], '5a5e66', .06, .005)
        P(j, ell(-1.51 + a, -2.46, .06, .06), '22242a', .004)
    # the servers get names and a cry for help
    sheet(j, -5.48, 2.36, .74, .24, 'f6e27a', -2, 'DO NOT TOUCH', lines=0, pin=2)
    B(j, -6.0, 2.5, -4.95, 2.62, '4a525c', .010), B(j, -5.8, 2.62, -5.3, 2.98, 'b98650', .012), plant(j, -5.12, 2.62, .28)
    # corner by the door
    extinguisher(j, 4.44, 1.62, .78) if 0 else None
    broom(j, 6.62, -1.2, .95, -5), bucket(j, 6.95, -1.75, .8)
    boxes(j, 7.35, -2.55, .95, 4, 3, 'MERCH'), files(j, -7.55, -2.35, 1.0)
    papers(j, -7.95, -.42, 9, .7, 3), lamp(j, -7.35, -.13, .62, 'c8302a')
    sheet(j, 2.55, -.98, .42, .22, 'f4f0e2', 2, 'UNSOLD', lines=0), sheet(j, 5.57, 1.95, .55, .62, 'f4f0e2', 4, 'GONE', lines=3) if not door else None
    # floor
    floor(j, 'a38f78', 4, 10, -2.3, -4.9)
    balls(j, -5.9, -2.5, 5, 1.0, 4), balls(j, 2.6, -2.2, 3, .6, 5)
    for x, y, c, a in ((3.4, -4.55, 'd8322c', 70), (-7.0, -4.3, '3a78c8', 84)):                        # cans that rolled away
        q = at(j, x, y, 1, a)
        B(q, -.09, -.16, .09, .16, c, .010, .03), P(q, ell(0, .16, .09, .025), 'd0d4d8', .003)
    q = at(j, 6.0, -3.55, 1, 12)
    P(q, poly((-.55, -.22), (.50, -.22), (.62, .22), (-.42, .22)), 'd8c8a4', .012), P(q, poly((-.20, -.12), (.18, -.12), (.02, .16)), 'e8b03c', .006)
    for a in (-.08, .06):
        P(q, ell(a, -.05, .04, .025), 'c8302a', 0)


def d_tvwall(j):
    vent(j, 0, 4.0, 1.4, .26)
    outlet(j, -4.9, -.62, .9), outlet(j, 5.05, -.55, .9)
    for i, (x, w) in enumerate(((-4.1, 1.2), (.9, 1.5))):
        books(j, x, -1.10, w, .36, i + 4)
    mug(j, -2.5, -1.10, 'e8b428', 1.1), plant(j, 3.55, -1.10, .36, '3a78c8', '8a8a3a'), papers(j, 2.7, -1.10, 6, .5)
    B(j, -2.1, -1.10, -1.1, -.90, '2a2c34', .012), P(j, ell(-1.25, -1.0, .03, .03), '56d06a', 0)       # a box nobody has the remote for
    sheet(j, -1.62, -1.02, .34, .12, 'f4f0e2', 0, None, lines=1, pin=0)
    cable(j, (-1.1, -1.0), (0, -.92), .06), cable(j, (3.9, -.95), (5.05, -.72), .2)
    sheet(j, 4.25, 1.9, .42, .55, 'f6e27a', 5, 'RENT') if 0 else None
    sheet(j, 7.05, 2.5, .62, .8, 'f4f0e2', -4, 'BILL'), sheet(j, 7.1, 1.4, .6, .75, 'f0b8b0', 5, pic='chart')
    ln(j, [(-4.3, 4.1), (-4.1, 3.6), (-4.25, 3.3), (-4.05, 2.9)], '587c80', .022)                       # damp has got in
    stain(j, -7.0, 3.85, .8, '62888a', 3)
    for i in range(3):
        ln(j, [(-3.4 + i * 3.1, -4.0), (-3.1 + i * 3.1, -3.2), (-3.3 + i * 3.1, -2.4)], '7a5028', .016)
    B(j, .2, -3.9, 2.1, -3.86, '6a4420', 0)


def d_street(j):
    wires(j, 2.45, -10, -3.0, .35), wires(j, 2.75, 3.2, 10, .3)
    for x, y in ((-7.0, 1.9), (-6.7, 1.95), (6.2, 3.1)):
        bird(j, x, y + .5, .9)
    # our house: bricks, pipes, air conditioners, a tenant
    g = R(3)
    for i in range(46):
        x, y = g.uniform(-2.85, 2.7), g.uniform(-1.6, 3.0)
        if not (-2.4 < x < 2.4 and 2.4 < y < 3.1) and not (.1 < y < .95) and not (.85 < y < 2.45 and any(a - .4 < x < a + 1.35 for a in (-2.5, -.45, 1.6))) and not (y < .2 and (x < .8 or .9 < x < 2.5)):
            B(j, x, y, x + .28, y + .11, ('9a4a32', 'c26a4a', 'a65238')[i % 3], .006)
    for x in (-2.5, -.45, 1.6):
        B(j, x + .60, 1.15, x + .65, 2.25, 'e4dfcf', .004), ln(j, [(x + .1, 1.75), (x + 1.15, 1.75)], 'e4dfcf', .04, .003)
    acunit(j, -.12, .98), acunit(j, 1.95, .98)
    B(j, -2.42, 1.15, -2.0, 1.55, '5a4a6a', .004), P(j, ell(-1.72, 1.52, .17, .19), 'e8c2a0', .006), P(j, smooth((-1.9, 1.55), (-1.86, 1.74), (-1.58, 1.74), (-1.54, 1.55), (-1.72, 1.62)), 'e4e2e6', .004)   # she sees everything
    for s in (-1, 1):
        P(j, ell(-1.72 + s * .06, 1.54, .015, .02), '1c1a1f', 0)
    ln(j, [(3.05, 3.2), (3.05, -1.85)], '8a8e90', .09, .008)
    for y in (2.4, 1.0, -.5):
        B(j, 2.96, y, 3.14, y + .08, '6a6e70', .004)
    B(j, -2.7, 3.5, -2.2, 4.1, '8a4632', .014), B(j, -2.76, 4.1, -2.14, 4.2, '6a3424', .010)            # chimney, aerial
    ln(j, [(1.9, 3.5), (1.9, 4.35)], '5a5e66', .035)
    for i in range(4):
        ln(j, [(1.6 + i * .04, 4.28 - i * .17), (2.2 - i * .04, 4.28 - i * .17)], '5a5e66', .022)
    sheet(j, .28, -.55, .5, .66, 'f6e27a', 4, 'SALE', lines=3, pin=0), sheet(j, .22, -1.35, .52, .30, 'f4f0e2', -3, 'OPEN', '3a8a4a', lines=0, pin=0)
    P(j, smooth((-2.4, -1.65), (-2.35, -1.1), (-2.1, -.9), (-2.0, -1.65)), 'c85a4a', .006)              # a model in the window. Do not ask of what
    B(j, 1.35, -.65, 2.25, -.05, '7fb8cc', .006), sheet(j, 1.8, -.32, .5, .34, 'f4f0e2', -3, 'NO REFUNDS', lines=0, pin=0)
    # neighbours: awnings, goods, more signs
    for x0, x1, y, c in ((-7.3, -5.0, .45, 'c8302a'), (3.8, 6.2, .68, '3a78a8')):
        for i, a in enumerate(np.arange(x0, x1 - .1, .3)):
            P(j, poly((a, y), (a + .3, y), (a + .34, y - .32), (a + .17, y - .38), (a + .0, y - .32)), c if i % 2 else 'f4f0e4', .010)
    for i in range(7):
        P(j, ell(-6.85 + i * .24, -.92, .07, .09), 'f6f4ec', .005)                                       # the teeth
    sheet(j, -6.0, -.35, .9, .30, 'f6e27a', -3, 'MOLARS $4', lines=0, pin=0), sheet(j, 4.6, -.45, .7, .5, 'f4f0e2', 3, pic='face', pin=0), sheet(j, 5.4, -.55, .6, .36, 'b8dcea', -3, 'OUCH', lines=0, pin=0)
    B(j, 6.5, -1.9, 7.4, .3, '5a4a30', .016), P(j, ell(6.65, -.85, .05, .05), 'd8c070')
    for x in (3.6, 7.6):
        B(j, x, 2.0, x + .4, 2.45, '8a4632', .010)
    # pavement and road
    hydrant(j, -3.6, -2.35, .95), bin_(j, 2.85, -2.35, .8, '4a6a5a'), bench(j, -5.9, -2.3, .85)
    pigeon(j, -3.0, -2.45, .9), pigeon(j, -2.6, -2.33, .8, -1), pigeon(j, .2, -2.4, .85)
    sheet(j, 3.2, -1.1, .3, .4, 'f4f0e2', 5, None, lines=3)
    lamppost(j, -8.0, -2.4, 1.15), lamppost(j, 7.6, -2.4, 1.15)
    road(j, -4.4, -2.75, 2), manhole(j, -1.6, -3.0)
    for x, y in ((-7.0, -2.62), (1.3, -2.60), (5.9, -2.58)):
        tuft(j, x, y, .7)
    walker('C1', -1.1, -2.25, .40, 1, -2.9), walker('C5', -4.45, -2.2, .42, 1, -2.95, -1)
    car(j, -5.4, -4.10, 1.0, '4a8a7a', 1, -2.0)


def d_news(j):
    q = joint(None, (0, 0, 6.5))
    papers(q, -.9, -1.86, 4, .8, 2), papers(q, 3.2, -1.86, 5, .7, 3), mug(q, -4.4, -1.80, '3a78c8', 1.25)
    B(q, -4.52, -1.70, -4.30, -1.62, 'f6f4ec', 0)
    ln(q, [(-3.35, -1.70), (-3.30, -1.45)], '3a3a40', .05, .006), P(q, ell(-3.29, -1.40, .06, .09), '22242a', .006)      # a desk microphone
    for x in (-4.6, -1.6, 1.6, 4.6):
        P(q, poly((x - 1.2, -2.6), (x + 1.2, -2.6), (x + 1.1, -4.6), (x - 1.1, -4.6)), '8a242a', .012)
    T(q, '6', 0, -3.5, 1.5, 'e8c860')
    for x in (-5.6, 5.6):
        ln(j, [(x, 3.35), (x, -.75)], 'dfeaf4', .06)
    ln(j, [(-6.45, 1.35), (6.45, 1.35)], 'dfeaf4', .05)
    for x, y in ((-3.2, 2.7), (-2.7, 2.9), (4.4, 2.8)):
        bird(j, x, y, .8)
    P(j, ell(2.6, 2.75, .30, .14), 'f0f0ec', .006), P(j, poly((2.3, 2.7), (2.12, 2.95), (2.4, 2.8)), 'f0f0ec', .004)       # a blimp, for some reason
    B(j, 2.5, 2.55, 2.72, 2.62, 'c8302a', .003)


def d_low(j):
    ln(j, [(-2.9, 1.9), (-2.6, .9), (-2.85, .2), (-2.6, -.6)], '587c80', .03)
    sheet(j, -1.6, .9, .9, 1.1, 'f6e27a', 5, 'BUG'), sheet(j, -1.35, -.6, .8, 1.0, 'f4f0e2', -5, 'BILL'), sheet(j, 1.9, .6, .9, 1.2, 'f0b8b0', 4, 'RENT')
    switch(j, 2.9, -1.0, 1.7), outlet(j, 2.7, -2.4, 1.7), camera_(j, 7.0, 2.2, -1)
    pipes(j, 2.62, -7.3, 8.1, 'a8aca6', .13)
    vent(j, .3, 2.05, 1.6, .30)


def d_hospital_out(j):
    for x, y in ((-6.6, 3.6), (-6.2, 3.8), (6.6, 2.8)):
        bird(j, x, y, .8)
    for x in (-5.05, -3.95, -2.85, 2.15, 3.25, 4.35):                                                  # sills, blinds, faces
        for i, y in enumerate((-.95, .15)):
            B(j, x - .05, y - .09, x + .77, y, 'c8bca0', .010)
            u = int(abs(x * 10)) + i
            if u % 4 == 1:
                for m in range(4):
                    B(j, x + .02, y + .68 - m * .08, x + .70, y + .71 - m * .08, 'f0ead8', 0)
            if u % 4 == 2:
                P(j, ell(x + .18, y + .22, .12, .14), ('e8c2a0', 'a8744c', 'eec4a0')[i], .005)
                for s in (-1, 1):
                    P(j, ell(x + .18 + s * .045, y + .24, .012, .015), '1c1a1f', 0)
                P(j, smooth((x + .05, y + .25), (x + .07, y + .38), (x + .29, y + .38), (x + .31, y + .25), (x + .18, y + .31)), ('5a3a24', '2a2420', 'c8a040')[i], .004)
            if u % 4 == 3:
                acunit(j, x + .10, y - .02, .52)
    g = R(7)
    for i in range(34):
        x, y = g.uniform(-5.3, 5.0), g.uniform(-1.8, 2.05)
        if not any(a - .3 < x < a + .8 for a in (-5.05, -3.95, -2.85, 2.15, 3.25, 4.35)) and not (-1.6 < x < 1.4) and not (.85 < y < 1.95):
            B(j, x, y, x + .24, y + .09, 'cfc4aa', .003)
    for x, y in ((-1.6, .95), (1.2, .95)):
        ln(j, [(x, -1.95), (x, .55)], '8a94a0', .10, .010)
    B(j, -1.75, .52, 1.75, .66, '9aa2aa', .016)                                                         # canopy
    camera_(j, -1.75, 2.75, -1), camera_(j, 1.75, 2.75, 1)
    for x in (-4.5, 3.4):
        acunit(j, x, 2.42, .8), B(j, x + 1.0, 2.42, x + 1.12, 2.95, '9aa0a4', .008), P(j, ell(x + 1.06, 2.97, .10, .04), '7a8086', .004)
    ln(j, [(-1.4, 3.42), (-1.4, 4.5)], '7c8288', .05, .006), P(j, smooth((-1.38, 4.45), (-1.0, 4.52), (-.62, 4.40), (-.64, 4.05), (-1.0, 4.14), (-1.38, 4.05)), 'd0342c', .010), T(j, '$', -1.0, 4.28, .26, 'f6f4ec')
    sheet(j, -.60, -.75, .55, .62, 'f6e27a', 3, 'NO', lines=3, pin=2), sheet(j, .62, -.85, .5, .55, 'f4f0e2', -4, 'CASH', lines=3, pin=2)
    for x, k in ((-7.4, 1.5), (7.5, 1.3)):
        pine(j, x, -1.95, k, '3f7a4a')
    for x in (-5.1, -4.0, -2.9, 2.3, 3.4, 4.5):
        bush(j, x + .2, -2.05, .62, '4f8a3c')
    bench(j, 2.9, -2.6, .72), hydrant(j, -7.1, -2.65, .9), lamppost(j, 7.4, -2.6, 1.1)
    wheelchair(j, 2.0, -2.65, .60)
    for i in range(-7, 8):
        ln(j, [(i * 1.35, -2.62), (i * 1.35 + .05, -1.98)], 'aeaca2', .02)
    walker('C6', .8, -2.45, .42, -1, -3.5), walker('NURSE', -2.3, -2.5, .42, 1, -3.4, -1), walker('C5', 5.6, -2.5, .42, -1, -3.4)
    road(j, -4.6, -2.85, 5), manhole(j, 2.2, -4.0)
    car(j, 5.2, -4.35, .95, 'b04a3a', -1, -2.4)
    pigeon(j, -1.0, -2.62, .8), pigeon(j, -.6, -2.5, .7, -1)


def d_reception(j):
    vent(j, .6, 3.22, 1.2, .30), sprinkler(j, -2.6, 3.55), sprinkler(j, 6.5, 3.55), camera_(j, 6.7, 3.3, -1), exitsign(j, -3.0, 2.72)
    outlet(j, -4.35, -.55), outlet(j, .25, -.6), switch(j, -1.72, .72), extinguisher(j, -4.42, 1.05, .86)
    cork(j, -.55, 1.05, 1.7, 1.25, ('LOST', 'KIDNEY', 'FOUND'), 3)
    sheet(j, 6.55, 1.95, 1.0, 1.35, 'f4f0e2', 3, 'WASH', '2c6a8a', pic='sun', pin=2), sheet(j, 6.6, .55, .8, .9, 'f6e27a', -4, 'TIPS', lines=5, pin=2)
    frame(j, -7.6, 1.6, 1.2, .95, 'hill')
    shelf(j, 1.15, -.35, 1.35, 1.45, 3, '9a8a68', 5), shelf(j, 4.72, -.35, 1.35, 1.45, 3, '9a8a68', 9)             # patient files behind her
    clock(j, -.9, 2.45, .50, 3, 50)
    for i in range(3):                                                                                 # leaflets
        for m in range(2):
            B(j, -2.0 + i * .0 + m * .27, 1.05 + i * .32, -1.78 + m * .27, 1.33 + i * .32, C6[(i * 2 + m) % 6], .008)
    B(j, -7.6, -1.95, -7.0, -1.45, '8a6238', .016) if 0 else None
    for x in (-3.8, -2.96):                                                                            # door plates and handles
        B(j, x + .10, -.85, x + .66, -.45, 'c8ccd0', .006), B(j, x + (.60 if x < -3 else .08), .25, x + (.68 if x < -3 else .16), .62, 'b8bcc0', .008)
    T(j, 'PULL', -3.42, .48, .15, '6a5a3a'), T(j, 'PUSH', -2.58, .48, .15, '6a5a3a')
    magazines(j, -4.7, -2.05, 3)
    P(j, poly((-5.15, -2.35), (-3.85, -2.35), (-3.95, -2.05), (-5.05, -2.05)), 'a8804c', .018)
    for x in (-5.0, -4.08):
        B(j, x, -2.95, x + .08, -2.35, '7a5a34', .006)
    magazines(j, -4.65, -2.16, 2), mug(j, -4.12, -2.14, 'f4f0e6', .8)
    cooler(j, -8.05, -1.95, 1.0), bin_(j, -8.1, -3.3, .9), wet(j, 7.7, -3.4, 1.0)
    floor(j, 'cfcab4', 3, 11), balls(j, -7.4, -3.4, 3, .6)
    for i in range(6):                                                                                 # which way to the money
        P(j, poly((-7.6 + i * 1.5, -4.62), (-7.0 + i * 1.5, -4.62), (-6.85 + i * 1.5, -4.54), (-7.0 + i * 1.5, -4.46), (-7.6 + i * 1.5, -4.46)), 'd8847a', 0)
    teddy(j, -5.75, -1.68, .8), sheet(j, -6.9, -1.35, .62, .30, 'f6e27a', 4, 'WET', lines=0)


def d_reception_f(j):
    mug(j, 4.75, -1.74, 'c85a98', 1.1), lamp(j, 3.72, -1.76, .62, '3a78a8'), papers(j, 4.98, -1.92, 7, .5, 4)
    B(j, 1.05, -1.84, 1.5, -1.66, '3a3e46', .012), P(j, smooth((.98, -1.64), (1.02, -1.54), (1.55, -1.54), (1.58, -1.64), (1.45, -1.62), (1.12, -1.62)), '3a3e46', .010)    # telephone
    for i in range(6):
        P(j, ell(1.16 + (i % 3) * .11, -1.72 - (i // 3) * .06, .025, .018), 'e8e4d8', 0)
    ln(j, [(1.55, -1.60), (1.72, -1.78), (1.60, -1.90), (1.78, -1.96)], '3a3e46', .025)
    P(j, smooth((2.02, -1.78), (2.06, -1.60), (2.22, -1.60), (2.26, -1.78)), 'a8d8ea', .008)                                                              # sweets, one left
    P(j, ell(2.14, -1.70, .04, .03), 'd8402f', 0)
    sheet(j, 1.95, -2.75, .66, .8, 'f4f0e2', -4, 'FEES', lines=5, pin=2), sheet(j, 6.05, -2.85, .8, .62, 'f6e27a', 3, 'NO CRYING', lines=2, pin=2)
    for x in (1.0, 3.05, 5.1):
        for y in (-2.32, -3.98):
            for a in (.10, 1.75):
                P(j, ell(x + a, y, .025, .025), '8a5f34', 0)
    B(j, .8, -4.3, 7.0, -4.1, '8a6238', .012)
    ln(j, [(2.2, -4.0), (2.45, -3.7), (2.35, -3.45)], 'a87c48', .02), ln(j, [(5.4, -3.9), (5.7, -3.7)], 'a87c48', .02)


def d_ward(j, later=0):
    vent(j, 2.7, 3.42, .9, .26), sprinkler(j, -.6, 3.65), sprinkler(j, 6.6, 3.65), camera_(j, 9.0, 3.4, -1)
    outlet(j, -.55, -.45), outlet(j, 7.0, -.4), switch(j, -5.45, .3)
    clipboard(j, 3.22, 2.05, .82, 2), clipboard(j, 5.42, 1.85, .82, -3)                                   # what it has cost so far
    sheet(j, 7.65, 2.75, .8, .7, 'f4f0e2', 3, 'NO', lines=4, pin=2)
    # under the window: the grey drawers, flowers and balloons on them, a mug, a box of gloves
    drawers(j, -4.95, -1.40, 3.75, 1.35)
    posy(j, -1.62, -.05, .92, 'c87a94', ((-.42, 1.85, 'b02a6a', None), (.06, 2.25, 'd88ac8', None), (.42, 1.75, 'b02a6a', None)) if not later else ((-.55, .95, 'b02a6a', None),))
    mug(j, -4.55, -.05, 'e8e4d8'), papers(j, -4.2, -.05, 5, .5, 3), B(j, -3.3, -.05, -2.75, .22, '6aa0c0', .010), P(j, ell(-3.02, .22, .17, .05), 'e8f0f4', .003), teddy(j, -2.45, -.06, .72)
    if not later:
        blocks(j, -5.0, -2.35, .9), P(j, smooth((-3.6, -2.15), (-3.5, -1.87), (-2.9, -1.87), (-2.8, -2.15)), 'd8402f', .012)
        for x in (-3.4, -3.0):
            P(j, ell(x, -2.17, .09, .09), '1c1c20', .006), P(j, ell(x, -2.17, .04, .04), 'b8bcc0', 0)
        B(j, -3.35, -1.89, -3.05, -1.73, 'a8d4de', .006)
    drip(j, 2.98, -2.15, 1.0, '6cc4c8', (-1.0, 1.5), '$900')
    tanks(j, 4.72, -1.95, .95)
    ln(j, [(8.05, .15), (7.55, -.35), (7.25, -.95), (6.95, -1.15)], 'd8d4c8', .035, .004), ln(j, [(8.25, .15), (8.55, -.9), (8.35, -2.2)], '3a3e46', .035, .004)
    B(j, 8.75, -1.0, 9.65, -.85, 'c8cad0', .014), drawers(j, 8.8, -2.55, .8, 1.55, 1, 3), vase(j, 9.2, -.86, .8, '9a8ab0')
    B(j, -7.95, -.95, -5.65, 2.75, '77808c', .022), B(j, -7.80, -.95, -6.85, 2.60, 'a4acb6', .010), B(j, -6.75, -.95, -5.80, 2.60, 'a4acb6', .010)       # lockers
    for x in (-7.32, -6.27):
        for i in range(4):
            B(j, x - .28, 2.36 - i * .07, x + .28, 2.38 - i * .07, '5a626e', 0)
    for x in (-6.98, -6.66):
        B(j, x, .65, x + .06, 1.0, '4a525e', .006)
    sheet(j, -7.32, 1.65, .55, .62, 'b8dcea', -4, pic='sun', pin=2), sheet(j, -6.25, 1.5, .6, .75, 'f4f0e2', 3, 'VALUABLES', lines=4, pin=2)
    B(j, -7.7, 2.75, -7.1, 3.15, 'b98650', .012), B(j, -6.9, 2.75, -6.1, 3.0, '5a6a8a', .012)
    for s in (-1, 1):                                                                                  # folds in his curtains
        crease(j, (-3.25 + s * 1.55, 3.1), (-3.25 + s * 1.50, .7), .03, .018, '7a4a30')
    floor(j, '7f8aa6', 6, 8)
    for x in (-5.0, 0, 5.0):                                                                          # lamps have tubes
        for d in (-.4, .4):
            ln(j, [(x + d * 1.1, 4.35), (x + d * .9, 4.0)], 'e0e0ca', .03)


def d_bed_f(j, c='7ab0d8', n=0):
    for s in (-1, 1):
        crease(j, (s * .62, .52), (s * .80, -.35), -s * .06, .022), crease(j, (s * 1.18, .42), (s * 1.38, -.55), -s * .05, .020), crease(j, (s * .30, -.25), (s * .36, -.80), s * .05, .018)
        crease(j, (s * .95, .94), (s * .62, .74), s * .03, .018)
        B(j, s * 1.62 - .10, -.86, s * 1.62 + .10, .75, 'a8b6be', .016, .05)
        for y in (-.2, .25):
            B(j, s * 1.62 - .07, y, s * 1.62 + .07, y + .05, '8a98a0', 0)
        P(j, ell(s * 1.6, -1.88, .07, .07), '9aa2aa', .003)
    crease(j, (-1.25, .66), (1.2, .64), -.10, .014, '8a8a92')
    B(j, -1.55, -1.45, -.75, -1.12, 'f6e27a', .006), T(j, 'FRAGILE', -1.15, -1.28, .17, 'c8302a')
    P(j, ell(1.25, -1.30, .16, .16), 'd0342c', .006), T(j, 'UP', 1.25, -1.30, .14, 'f6f4ec')


def d_bed_b(j, c='0'):
    crease(j, (-1.18, 1.50), (-.98, 1.86), .05), crease(j, (-1.12, 1.30), (-1.02, 1.0), .04), crease(j, (1.16, 1.62), (.94, 1.92), -.05), crease(j, (1.18, 1.05), (1.02, 1.30), .04), crease(j, (-.5, 1.98), (.1, 2.03), .04, .018)
    for s in (-1, 1):
        for y in (.2, 2.1):
            P(j, ell(s * 1.46, y, .035, .035), '5a6870', 0)


def d_ward_door(j):
    vent(j, -.3, 3.40, 1.0, .28), sprinkler(j, 1.0, 3.65), camera_(j, -6.9, 3.35, 1), exitsign(j, 4.0, 3.35)
    outlet(j, 1.2, -.42), outlet(j, -3.0, -.42), switch(j, 2.2, .72), extinguisher(j, 1.88, -.12, .62)
    clipboard(j, -1.05, 2.55, 1.0, -2), clipboard(j, -.15, 2.58, 1.0, 3), sheet(j, .85, 2.35, .6, .85, 'f6e27a', 4, 'WASH', lines=5, pin=2), sheet(j, .85, 1.35, .62, .72, 'f4f0e2', -4, pic='face', pin=2)
    cart(j, -7.25, -2.3, 1.05), wheelchair(j, .35, -1.75, .85), bin_(j, 7.55, -2.5, 1.0, 'c8b030'), sheet(j, 7.55, -2.15, .42, .30, 'f4f0e2', 0, 'EWW', lines=0, pin=0)
    drawers(j, -6.1, -1.25, 2.9, 1.25), posy(j, -5.55, 0, .85, '6a8ac0', ()), papers(j, -4.7, 0, 6, .5, 2), mug(j, -3.8, 0, 'c85a4a')
    ln(j, [(2.95, 1.0), (3.2, 1.0)], '9aa2aa', .05), B(j, 3.42, .35, 4.45, .95, 'b8d4dc', .006), P(j, ell(3.9, .60, .16, .20), 'eec4a0', .005), P(j, smooth((3.74, .66), (3.78, .82), (4.02, .82), (4.06, .66), (3.9, .74)), '8a4a24', .004)       # the cashier, always in
    for s in (-1, 1):
        P(j, ell(3.9 + s * .05, .62, .015, .02), '1c1a1f', 0)
    B(j, 5.52, -.05, 5.74, .55, 'c8ccd4', .008), B(j, 5.59, .08, 5.67, .42, '8a8e9c', .006)                    # push plate
    for x in (-2.4, -1.75):
        ln(j, [(x - .05, .85), (x - .10, .2), (x + .15, -.6), (x + .05, -1.4)], 'dcc8d4', .024), B(j, x - .22, .95, x + .12, 1.05, '6cc4c8', 0)
        for i in range(3):
            B(j, x - .20, 1.12 + i * .08, x - .08, 1.135 + i * .08, '7a98a0', 0)
    floor(j, '7f8aa6', 9, 8), balls(j, 7.0, -3.2, 3, .5, 3)
    sheet(j, -7.4, 1.6, .85, 1.1, 'f4f0e2', -3, 'EYE TEST', lines=6, pin=2)


def d_corridor(j, door=0, party=0):
    vent(j, -3.0, 3.40, 1.0, .28), sprinkler(j, 2.5, 3.65), camera_(j, -1.75, 3.3, -1), exitsign(j, 0, 3.38)
    outlet(j, 3.2, -.45), outlet(j, -2.9, -.45), switch(j, -1.62, .75) if not door else None
    B(j, 1.55, .85, 2.0, 1.35, 'eceff0', .014, .04), B(j, 1.66, .74, 1.90, .86, '6aa0c0', .006), T(j, 'GEL', 1.78, 1.12, .15, 'd0342c')
    if not party:
        extinguisher(j, 2.95, 1.35, .82)
        clipboard(j, -2.95, 2.0, 1.0, -2), clipboard(j, -2.15, 2.05, 1.0, 2), sheet(j, 3.75, 2.2, .72, 1.0, 'f4f0e2', 4, 'COUGH?', lines=5, pin=2)
        cart(j, -7.3, -2.2, 1.0), wheelchair(j, -3.25, -1.6, .85)
        magazines(j, 7.2, -1.62, 2)
    else:
        for i, (x, y, c) in enumerate(((-6.7, .75, 'f0b8b0'), (-7.6, .95, 'f4f0e2'), (-3.0, 1.55, 'b8dcea'), (-3.1, .65, 'f6e27a'), (3.0, 2.15, 'f4f0e2'), (3.7, 1.95, 'c8e8b8'), (3.1, 1.15, 'f6e27a'), (3.85, 1.1, 'f0b8b0'), (7.2, 2.6, 'f4f0e2'), (6.9, .7, 'b8dcea'))):
            sheet(j, x, y, .62, .62, c, (-6, 5, -3, 7, -5)[i % 5], ('PRAY', 'WE CARE', None, 'HI', None)[i % 5], pic=(None, None, 'sun', None, 'face')[i % 5], pin=2, lines=2)
        for x, c, s in ((-6.8, 'd8402f', None), (-2.25, 'e8b428', None), (2.7, '3a78c8', None), (6.9, 'c85a98', None)):
            balloon(j, x, 3.0, .85, c, s, 2.2)
    for x in (-6.9, 7.15):                                                                            # benches along the wall
        P(j, poly((x - .85, -1.75), (x + .85, -1.75), (x + .78, -1.55), (x - .78, -1.55)), 'c87a3a', .016), B(j, x - .78, -1.45, x + .78, -.75, 'd88a48', .016)
        for s in (-1, 1):
            B(j, x + s * .65 - .04, -2.2, x + s * .65 + .04, -1.75, '6a6e74', .006)
    B(j, 4.75, .42, 5.75, .85, '1f3440', .008), B(j, 4.82, .48, 5.68, .62, '0f1c24', 0)                     # the machine: slot, keys, coil
    for r in range(4):
        ln(j, [(4.78, 1.08 + r * .40), (5.72, 1.08 + r * .40)], '6a8a9a', .025)
        T(j, ('$9', '$12', '$14', '$40')[r], 5.25, 1.045 + r * .40 - .01, .07, 'f6e27a')
    for i in range(9):
        B(j, 5.86 + (i % 3) * .10, 1.45 + (i // 3) * .12, 5.93 + (i % 3) * .10, 1.53 + (i // 3) * .12, 'e8e4d8', 0)
    T(j, 'HOPE', 5.4, 2.83 - .02, .13, 'f6e27a'), B(j, 4.6, .3, 6.2, .38, '2a5a74', .006)
    if not door:
        ln(j, [(-1.05, -.55), (1.05, -.55)], '9a6f40', .02), B(j, -1.05, -.90, 1.05, -.58, 'c0c4c8', .006)
        for x in (-1.12, ):
            for y in (.0, 2.3):
                B(j, x - .06, y, x + .04, y + .28, 'c8ccd0', .006)
    floor(j, 'b0b2ac', 5, 11), bin_(j, 3.4, -1.75, .85, '7c8288'), plant(j, -8.2, -1.6, 1.0)
    ln(j, [(-10, -4.55), (10, -4.55)], '4a90a8', .08), ln(j, [(-10, -4.75), (10, -4.75)], 'c8584a', .08)       # follow the line to the bill


def d_hall_rev(j, name=''):
    d_floorless = None
    vent(j, 3.4, 3.38, 1.0, .26), camera_(j, -3.0, 3.3, -1), outlet(j, -2.9, -.45), outlet(j, 2.9, -.45), extinguisher(j, 2.75, 1.4, .85), switch(j, 2.5, .72)
    cork(j, -3.35, 1.85, 1.2, 1.5, ('MENU', 'LOST'), 5), sheet(j, 7.6, 1.8, .7, .95, 'f6e27a', -4, 'QUIET', lines=5, pin=2), frame(j, -7.6, 1.7, 1.1, .9, 'boss')
    plant(j, 3.1, -1.5, .95), cart(j, -7.2, -1.9, .95), wheelchair(j, 7.0, -1.9, .95), clock(j, 0, 3.05 + .95, .001) if 0 else None
    for s in (-1, 1):
        B(j, s * 1.0 - .82, -.95, s * 1.0 + .82, 2.9, '4a5c68', .010), B(j, s * 1.0 - .30, .9, s * 1.0 + .30, 2.3, '9fd0de', .006), B(j, s * .32 - .07, .1, s * .32 + .07, .7, 'c8ccd0', .008)
    floor(j, 'b0b2ac', 8, 10)
    ln(j, [(-10, -4.55), (10, -4.55)], 'c8584a', .08), ln(j, [(-10, -4.75), (10, -4.75)], '4a90a8', .08)


def d_apple_out(j):
    for x, y in ((-2.2, 3.7), (-1.7, 3.9), (2.4, 3.4)):
        bird(j, x, y, .8)
    lawn(j, -2.35, -1.15, 70, '5f8a34', 4, 9, 1, 4.8)
    for i in range(18):                                                                               # path slabs
        x = -8.6 + i * 1.02
        ln(j, [(x, -4.9), (x * .86, -2.55 - .0095 * x * x)], 'cfc8b6', .018)
    for x in (-3.2, -2.2, -.2, 1.0, 2.6, 3.3):
        P(j, ell(x, -1.98, .10, .09), 'f4f0e2', .003), B(j, x - .01, -2.18, x + .01, -2.0, 'c8c2b0', 0)
    walker('C2', -5.0, -3.15, .52, 1, -4.0), walker('WOMAN', 3.9, -3.05, .50, -1, -4.0, -1), walker('MAN', -1.9, -2.72, .40, 1, -4.1), walker('C7', 6.4, -3.0, .5, -1, -4.0)
    bench(j, -6.9, -3.5, .75, 'c8a878'), bench(j, 4.9, -3.0, .6, 'c8a878') if 0 else None
    sticker_ = None
    lamppost(j, -8.0, -3.6, .9, 'b8bcc0'), lamppost(j, 8.0, -3.4, .9, 'b8bcc0')
    for i in range(7):                                                                               # the queue has begun: tents
        x = 5.0 + i * .52
        P(j, poly((x - .22, -2.62), (x + .22, -2.62), (x, -2.28)), C6[i % 6], .008), ln(j, [(x, -2.62), (x, -2.36)], '2a2a2e', .02)
    B(j, -3.0, -3.65, 3.0, -3.58, 'd8d4c8', .004), T(j, 'BREATHING IS A SUBSCRIPTION', 0, -3.50 - .06, .001, 'fbfaf4') if 0 else None
    for x in (-3.4, 3.4):
        bush(j, x, -3.7, .62, '7a9a3c')
    pigeon(j, 2.0, -4.2, .8), pigeon(j, 2.5, -4.1, .75, -1), hedge(j, -9, -4.2, -4.75, .42, '7a9a3c'), hedge(j, 4.4, 9, -4.75, .42, '7a9a3c')


def d_keynote(j, screen_=0):
    for y, h in ((4.25, .10), (4.62, .10)):                                                           # the rig over the stage
        B(j, -10, y, 10, y + h, '4a4e5e', .012)
    for i in range(30):
        ln(j, [(-9 + i * .62, 4.30), (-8.69 + i * .62, 4.66), (-8.38 + i * .62, 4.30)], '3a3e4c', .035)
    for i, x in enumerate((-6.3, -4.9, -3.4, -1.9, -.6, .8, 2.3, 3.6, 5.1, 6.5)):
        P(j, poly((x - .13, 4.24), (x + .13, 4.24), (x + .20, 3.92), (x - .20, 3.92)), '14151d', .010), P(j, ell(x, 3.93, .17, .05), 'fff0c0', .003)
    for s in (-1, 1):                                                                               # loudspeakers, cables, a lectern, an exit
        for i in range(5):
            B(j, s * 6.35 - .36, 2.9 - i * .42, s * 6.35 + .36, 3.27 - i * .42, '14151d', .014)
            P(j, ell(s * 6.35, 3.08 - i * .42, .13, .13), '34384a', .004)
        for i in range(5):
            ln(j, [(s * (7.0 + i * .42), 5), (s * (7.02 + i * .42), 1.5), (s * (6.98 + i * .42), -.95)], '1c1e28', .04)
        B(j, s * 4.8 - .5, -1.55, s * 4.8 + .5, -1.15, '20222e', .016, .06), B(j, s * 4.8 - .42, -1.48, s * 4.8 + .42, -1.22, '8ab0f0', .003)              # prompter screens
        for i in range(2):
            B(j, s * 4.8 - .34, -1.32 - i * .08, s * 4.8 + .20, -1.29 - i * .08, 'e8f0fc', 0)
    exitsign(j, 7.6, 1.2), camera_(j, -7.2, .9, 1)
    B(j, 6.15, -1.05, 7.15, .15, '2f3346', .020), B(j, 6.05, .10, 7.25, .22, '454b66', .012), B(j, 6.30, .22, 6.95, .62, 'c8ccd0', .012), B(j, 6.36, .27, 6.89, .57, '2a2c36', .003), mug(j, 7.08, .22, 'e8f4f8', .8)       # laptop, water
    cable(j, (7.1, -.9), (8.8, -1.6), .15), cable(j, (-6.2, -1.2), (-8.8, -1.8), .1)
    for i in range(12):
        ln(j, [(-8 + i * 1.45, -.97), (-9.6 + i * 1.75, -2.75)], '1c1e29', .025)
    for i in range(22):
        P(j, ell(-8.4 + i * .8, -2.86, .06, .03), ('8ab0f0', 'f0f4fc')[i % 2], 0)
    if screen_ == 0:
        for i in range(20):
            x, y = (i * 1.91) % 10.4 - 5.2, (i * .87) % 3.4 - .15
            if abs(x) > 1.6:
                P(j, ell(x, y, .03, .03), 'd8e4fc', 0)
        T(j, 'THINK EXPENSIVE', 0, .02, .34, 'f4f6fc')
    if screen_ == 1:
        for i, (x, y, s) in enumerate(((-3.6, 2.1, 'WEIGHS NOTHING'), (-3.6, 1.45, 'DOES LESS'), (3.45, 2.1, '100% AIR'), (3.45, 1.45, 'STILL CRACKS'))):
            T(j, s, x, y, .27, '6a6a72')
            ln(j, [(x + (1.0 if x < 0 else -.95), y), (x + (1.75 if x < 0 else -1.75), y - .15)], 'a8a8b0', .02)
        for x, y in ((-.62, 2.55), (-.20, 2.75), (.22, 2.68), (.60, 2.45)):                            # knuckles
            ln(j, [(x - .09, y), (x, y + .03), (x + .09, y)], 'c89a74', .022)
        ln(j, [(-.5, 1.5), (-.1, 1.38), (.4, 1.5)], 'c89a74', .025), ln(j, [(-.55, 1.15), (-.1, .95), (.2, .6)], 'c89a74', .022)
    if screen_ == 2:
        T(j, 'OR 48 EASY PAYMENTS OF $2,000', 0, .72, .26, '5cc0f0')


def d_seats(j, pose=0):
    q = joint(None, (0, 0, -5.4))
    B(q, -1.25, 3.2, 1.25, 4.6, '2a2d3c', .012), B(q, -.95, 3.35, .95, 4.0, '8ab0d0', .008), P(q, ell(.2, 3.55, .16, .18), 'e8c2a0', .004)                    # the projection room
    P(q, poly((-.2, 3.7), (.05, 3.7), (.05, 3.5), (-.2, 3.5)), '14151d', .006)
    for s in (-1, 1):
        exitsign(q, s * 6.6, 3.25), B(q, s * 6.6 - .6, .2, s * 6.6 + .6, 2.95, '14151d', .012)
        for i in range(3):
            P(q, poly((s * (2.6 + i * 1.1) - .16, 3.75), (s * (2.6 + i * 1.1) + .16, 3.75), (s * (2.6 + i * 1.1) + .22, 3.42), (s * (2.6 + i * 1.1) - .22, 3.42)), '14151d', .008)
            P(q, ell(s * (2.6 + i * 1.1), 3.43, .18, .05), 'fff0c0', .003)


def d_white_office(j):
    # still empty, on purpose. What there is: a camera, a plant that costs more than you, a rope in front of nothing
    for s in (-1, 1):
        ln(j, [(s * 9.0, -.1), (s * 9.0, 2.5)], 'd8d7d0', .12, .010)
    P(j, ell(-11.2, -1.25, .75, .16), 'dcdbd4', 0), B(j, -11.55, -1.2, -10.85, -.35, 'fbfaf6', .020), P(j, smooth((-11.5, -.35), (-11.75, .35), (-11.2, .95), (-10.65, .35), (-10.9, -.35)), '8aa84a', .014)
    for a in (-.3, 0, .3):
        ln(j, [(-11.2, -.3), (-11.2 + a, .5)], '6f8a34', .03)
    P(j, ell(10.6, -1.2, .7, .15), 'dcdbd4', 0), B(j, 10.0, -1.1, 11.2, .25, 'fbfaf6', .022), P(j, (ell(10.6, .75, .40, .40), ell(10.6, .75, .24, .24)), 'c8ccd0', .014)
    T(j, 'A CIRCLE. $9,000', 10.6, -.25, .17, '8a8a90')
    for x in (-3.5, -2.0, -.5):
        P(j, ell(x, -.55, .18, .05), 'c8c7c0', .004), B(j, x - .025, -.55, x + .025, .30, 'b8bcc0', .006), P(j, ell(x, .32, .05, .05), 'b8bcc0', .004)
    for x in (-3.5, -2.0):
        cable(j, (x, .25), (x + 1.5, .25), .28, 'c8a878', .05)
    for x in np.arange(-13, 14, 2.6):
        P(j, ell(x, -.62 + .0 * x, .12, .03), 'fffdf0', 0)
    vent(j, 13.0, 1.0, .8, .3, 'e4e3dc'), camera_(j, -5.6, 2.35, 1), camera_(j, 5.6, 2.35, -1)


def d_desk_f(j):
    B(j, 7.98, -1.72, 8.34, -1.66, 'e4e3dc', .006), P(j, ell(8.45, -1.70, .10, .035), 'e4e3dc', .005)
    P(j, smooth((5.85, -1.62), (5.90, -1.36), (6.14, -1.36), (6.20, -1.62)), 'f4f3ee', .010), ln(j, [(6.02, -1.38), (6.02, -1.08)], '7a9a3c', .02), P(j, ell(6.08, -1.02, .09, .05, 30), '8aa84a', .005)      # one leaf
    ln(j, [(5.55, -1.99), (8.85, -1.99)], 'c4c3bc', .012), ln(j, [(5.78, -3.6), (5.78, -2.2)], 'd6d5ce', .02), ln(j, [(8.38, -3.6), (8.38, -2.2)], 'd6d5ce', .02)


def d_google_out(j):
    for x, y in ((-2.6, 3.9), (-2.2, 3.75), (6.8, 3.0)):
        bird(j, x, y, .8)
    for i, x in enumerate(np.arange(-7.6, 7.6, 1.1)):                                                   # life behind the glass
        if i % 3 != 1:
            P(j, ell(x + .3, -.95, .10, .11), ('e8c2a0', 'a8744c', 'eec4a0')[i % 3], .004), P(j, smooth((x + .12, -1.5), (x + .14, -1.12), (x + .46, -1.12), (x + .48, -1.5)), C6[i % 6], .006)
        else:
            P(j, smooth((x + .1, -1.5), (x + .05, -1.0), (x + .3, -.8), (x + .5, -1.0), (x + .45, -1.5)), '4a8a3c', .006)
    lawn(j, -2.25, -1.62, 40, '4f9a34', 5)
    for x in (-8.0, 7.9):
        plant(j, x, -2.6, .9, 'd8402f' if x < 0 else '3a78d8')
    walker('GUY', -.6, -2.45, .50, 1, -3.2), walker('BRO', -4.6, -2.45, .48, -1, -3.2, -1), walker('C4', 7.0, -2.75, .5, -1, -3.1), walker('BRO3', 1.7, -2.35, .46, 1, -3.3, -1)
    P(j, ell(-6.9, -2.05, .001, .001), 'f4f4f0', 0)
    q = at(j, 7.55, -3.6, .8)                                                                          # free food, obviously
    B(q, -.75, .35, .75, 1.1, 'e8b428', .018), T(q, 'FREE', 0, .74, .40, 'd8402f')
    for i in range(6):
        P(q, poly((-.95 + i * .32, 1.75), (-.63 + i * .32, 1.75), (-.55 + i * .30, 1.95), (-.80 + i * .30, 1.95)), ('d8402f', 'f4f0e2')[i % 2], .010)
    for s in (-1, 1):
        B(q, s * .70 - .03, 1.1, s * .70 + .03, 1.78, '8a9096', .006), P(q, ell(s * .45, .20, .20, .20), '2a2a2e', .010), P(q, ell(s * .45, .20, .08, .08), 'b8bcc0', .004)
    for i in range(16):                                                                               # paving
        x = -8.5 + i * 1.1
        ln(j, [(x, -4.9), (x * .9, -2.62)], 'c4bba2', .018)
    for y in (-3.05, -3.75):
        ln(j, [(-9, y), (9, y)], 'c4bba2', .018)
    pigeon(j, 1.4, -3.3, .8), pigeon(j, 1.9, -3.4, .75, -1), bench(j, -7.9, -3.15, .7, '3a9a52')
    P(j, poly((2.5, -3.35), (2.62, -3.35), (2.62, -2.3), (2.5, -2.3)), 'b8bcc0', .008), B(j, 2.05, -2.62, 3.1, -2.12, 'f4f0e2', .012), T(j, 'DO NOT RIDE STAN', 2.57, -2.37, .16, 'd8402f')


def d_playground(j):
    for i, x in enumerate(np.arange(-8.5, 9, 1.7)):                                                    # lamps like bulbs, bunting
        ln(j, [(x, 5), (x, 4.1 - .2 * (i % 2))], '5a5e66', .025), P(j, ell(x, 4.0 - .2 * (i % 2), .17, .19), 'fff2b8', .008)
    for i in range(26):
        x = -8.6 + i * .68
        P(j, poly((x, 3.66 - .10 * np.sin(i * .9)), (x + .40, 3.66 - .10 * np.sin(i * .9 + .5)), (x + .2, 3.30 - .10 * np.sin(i * .9))), G4[i % 4], .008)
    q = np.array([(-8.7 + i * .68, 3.67 - .10 * np.sin(i * .9)) for i in range(27)])
    ln(j, q, '5a5e66', .02)
    camera_(j, 2.45, 2.15, 1), outlet(j, -4.35, -.5) if 0 else None
    for i in range(6):                                                                               # what stands on the counter
        x = -2.05 + i * .62
        P(j, smooth((x, .18), (x + .02, .40), (x + .22, .40), (x + .24, .18)), ('f4f0e2', 'a8d8ea')[i % 2], .006), P(j, ell(x + .12, .42, .10, .05), ('6ab04a', 'e08a2c', 'c85a98')[i % 3], .005)
    for i in range(9):
        P(j, ell(.10 + i * .20, -.42, .08, .05, 20), C6[i % 6], .005)                                      # the socks
    # things to play with
    q = at(j, -7.9, -1.95, 1.0)                                                                       # table football
    B(q, -.9, .45, .9, .85, '3a9a52', .020), B(q, -.82, .55, .82, .80, '5ab868', .004)
    for i in range(4):
        ln(q, [(-.6 + i * .4, .42), (-.6 + i * .4, 1.05)], 'c0c4c8', .03, .004), P(q, ell(-.6 + i * .4, .68, .07, .09), G4[i], .005), P(q, ell(-.6 + i * .4, 1.08, .05, .05), '2a2a2e', .004)
    for s in (-1, 1):
        B(q, s * .78 - .06, 0, s * .78 + .06, .45, '6a4a30', .008)
    for x, c in ((-6.6, 'd8402f'), (-5.95, '3a78d8')):                                                  # bean bags
        P(j, smooth((x - .5, -1.95), (x - .48, -1.5), (x - .1, -1.12), (x + .35, -1.35), (x + .5, -1.95)), c, .018), ln(j, [(x - .12, -1.2), (x - .02, -1.6), (x + .02, -1.9)], dk(c, .7), .02)
    plant(j, -3.15, -1.45, .8, 'e8b428'), cooler(j, 8.35, -1.75, 1.0), bin_(j, 7.55, -1.9, .8, '3a9a52')
    sheet(j, -3.40, .15, .62, .5, 'f6e27a', -4, 'NAP 3PM', lines=2, pin=2), sheet(j, -6.42, 2.15, .8, .5, 'f4f0e2', 4, 'YOGA', '3a78d8', lines=2, pin=2), sheet(j, 7.77, 1.2, .001, .001) if 0 else None
    B(j, 2.35, .45, 2.75, 1.6, 'f4f0e2', .014), T(j, 'SLIDE', 2.55, 1.42, .16, 'd8402f'), T(j, 'QUEUE', 2.55, 1.24, .14, '3a3a40')
    for i in range(4):
        B(j, 2.42, 1.08 - i * .12, 2.68 - .06 * (i % 2), 1.10 - i * .12, '98948a', 0)
    people.person('BRO4', 4.3, 2.62, k=.36, z=-5.0, emo='happy', arms=(8, 100)), people.person('C1', 5.2, 2.62, k=.36, z=-5.0, emo='calm', arms=(60, 8)), people.person('BRO2', 8.3, 2.62, k=.36, z=-5.0, emo='happy', m='talk')
    for i in range(12):
        B(joint(None, (0, 0, -4.4)), 3.0 + i * .5, 2.62, 3.04 + i * .5, 3.35, 'e8b428', .006)
    B(joint(None, (0, 0, -4.4)), 2.9, 3.30, 9.0, 3.42, 'e8b428', .014)
    floor(j, 'c6c2b6', 4, 8), balls(j, 5.5, -2.7, 0)
    for x, y, c in ((5.2, -2.45, 0), (5.7, -2.8, 2), (-1.0, -2.35, 1), (.1, -2.62, 3)):
        P(j, ell(x, y, .15, .15), G4[c], .010), P(j, ell(x - .05, y + .05, .03, .03), 'f4f0e2', 0)


G4 = ('3a78d8', 'd8402f', 'e8b428', '3a9a52')


def d_callcentre(j, pose=0):
    q = joint(None, (0, 0, -4.95))
    for s, w in ((-5.6, 'SMILE, IT IS A CRIME'), (5.6, 'EVERY GRANDMA COUNTS')):
        B(q, s - 1.55, 2.0, s + 1.55, 2.6, 'f6e27a', .016), T(q, w, s, 2.30, .24, 'd0342c')
    for x in (-8.0, 8.0):
        exitsign(q, x, 2.9)
    for x in (-3.4, 3.4):
        clock(q, x, 2.35, .30, 4, 10)
    f = joint(None, (0, 0, 3.4))                                                                      # things on the nearest desks
    for i, x in enumerate(np.arange(-7.4, 9, 2.9)):
        mug(f, x + .15, -3.10, C6[i % 6], 1.2), papers(f, x - .55, -3.12, 5, .45, i), sticky(f, x - .5, -3.75, 4, i)
        sheet(f, x + .42, -3.85, .5, .5, ('f4f0e2', 'f0b8b0', 'b8dcea')[i % 3], (-5, 4)[i % 2], ('GMA', 'NANA', 'GIFT', 'CARD')[i % 4], lines=2, pin=1)
        P(f, smooth((x - .75, -3.10), (x - .80, -2.95), (x - .6, -2.88), (x - .42, -3.02), (x - .5, -3.12)), '2a2c34', .008)


def d_wallhalf(j, s=-1):
    x = 0 if s > 0 else -9.6
    for i in range(4):
        for a in (.25, .85, 1.5, 2.1):
            plant(j, x + i * 2.4 + a, 5.55, .0001) if 0 else None
        P(j, ell(x + i * 2.4 + .3, 4.6, .05, .05), '5a5248', 0), P(j, ell(x + i * 2.4 + 2.1, 4.6, .05, .05), '5a5248', 0)
        ln(j, [(x + i * 2.4 + .7, -2.2), (x + i * 2.4 + .85, -1.4), (x + i * 2.4 + .7, -.8)], '6f675c', .025)
    for i, k in enumerate((0, 1, 2)):
        a, b = (1.2 + i * 2.8) * s, (i % 2) * .7
        teddy(j, a, -.06 + b, .75, ('a86a3a', '6a9ac8', 'c85a98')[i]), books(j, a + .15, -.08 + b, .35, .45, i, 0)
    sheet(j, 4.6 * s, -2.2, .9, .9, 'f6e27a', 4, 'NOT A DOOR', lines=4, pin=2), B(j, .05 * s - .04, -9, .05 * s + .04, 6, '4a443a', .004)
    for i in range(5):
        P(j, poly((.12 * s, -4.2 + i * 2.1), (.42 * s, -4.0 + i * 2.1), (.42 * s, -3.75 + i * 2.1), (.12 * s, -3.95 + i * 2.1)), 'e8c838', .004)


def d_curb(j):
    for i, (x, w, h) in enumerate(((-8.8, 1.3, 1.9), (-7.4, 1.0, 1.3), (6.6, 1.1, 1.5), (7.8, 1.3, 2.1))):
        q = joint(None, (0, 0, -6.0 + .0082))
        for a in np.arange(.14, w - .12, .26):
            for b in np.arange(.3, h - .2, .32):
                pass
    g = R(5)
    for x in np.arange(-6.0, 6.0, .5):                                                              # inside, they are still having fun
        if g.random() < .5 and not -2.2 < x < 2.0:
            P(j, ell(x + .26, -.85, .08, .09), '6a5030', 0), P(j, smooth((x + .12, -1.28), (x + .14, -.96), (x + .40, -.96), (x + .42, -1.28)), '6a5030', 0)
    for i in range(24):
        x = -6.4 + i * .55
        P(j, poly((x, .08 + .5 * 0), (x + .06, .08), (x + .03, .0)), 'fff0a8', 0)
    lawn(j, -1.72, -1.25, 34, '3a6a44', 6, 9, 0)
    for x, k in ((-4.6, .8), (-3.3, .6), (4.4, .75), (2.9, .55)):
        bush(j, x, -1.74, k, '2f5a3c')
    # bicycles nobody locked, a hydrant, a bus stop, litter
    B(j, -8.45, -2.4, -8.33, 1.2, '4a4e5a', .010), B(j, -8.9, .55, -7.85, 1.25, '3a6aa8', .014), T(j, 'BUS', -8.38, 1.02, .28, 'e8ecf4'), T(j, 'NOT FOR YOU', -8.38, .72, .13, 'e8ecf4')
    hydrant(j, 7.5, -2.35, 1.05), hydrant(j, 7.5, -2.35, .0001) if 0 else None
    sheet(j, -6.4, -1.45, .5, .4, 'd8d4c4', 3, 'FREE SOCKS', lines=1, pin=0)
    for x, y, a, c in ((-5.3, -2.9, 20, 'c8302a'), (5.0, -2.45, -35, 'c8c4b4'), (-2.9, -2.28, 60, '3a78a8')):
        q = at(j, x, y, 1, a)
        B(q, -.08, -.13, .08, .13, c, .008, .02), P(q, ell(0, .13, .08, .02), 'a8acb4', .003)
    for x, y in ((4.4, -3.6), (-6.2, -3.7)):
        sheet(j, x, y, .42, .30, 'b8b6ac', 14, None, lines=2, pin=0)
    P(j, ell(-4.4, -4.05, 1.5, .22), '2f3140', 0), P(j, ell(-4.1, -4.02, .7, .08), '4a4e66', 0)          # a puddle with the lamp in it
    B(j, 1.4, -3.10, 2.7, -2.86, '22242c', .006)                                                        # drain
    for i in range(6):
        B(j, 1.5 + i * .2, -3.08, 1.6 + i * .2, -2.88, '4a4c56', 0)
    road(j, -5.2, -3.4, 4, '3a3c48'), manhole(j, 5.6, -4.3)
    for i in range(9):
        crack(j, -8 + i * 1.9, -2.2 - .2 * (i % 2), .5, '54565f', i) if i % 2 else None
    pigeon(j, -7.0, -2.45, .85), pigeon(j, 6.6, -2.4, .8, -1)
    ln(j, [(5.65, 2.6), (5.65, 2.75)], '4a4e5a', .1)
    for x, y in ((4.1, 2.35), (4.75, 2.20), (4.45, 2.1), (4.95, 2.4)):                                    # moths
        P(j, ell(x, y, .035, .02, 30), 'e8e0c0', 0)


def d_solana_out(j):
    for x, y in ((-3.0, 4.1), (-2.6, 4.3), (4.6, 3.9)):
        bird(j, x, y, .8)
    for f in range(6):                                                                               # who works late
        for i in range(8):
            x, y = -3.25 + i * .82, -1.0 + f * .68
            u = (i * 5 + f * 3) % 7
            if u == 1:
                P(j, ell(x + .30, y + .22, .09, .10), ('e8c2a0', 'a8744c')[f % 2], .004), P(j, smooth((x + .14, y), (x + .16, y + .12), (x + .44, y + .12), (x + .46, y)), C6[(i + f) % 6], .004)
            if u == 3:
                P(j, smooth((x + .5, y), (x + .42, y + .22), (x + .56, y + .36), (x + .68, y + .2), (x + .62, y)), '4a8a3c', .004)
            if u == 5:
                B(j, x + .20, y + .04, x + .52, y + .26, '1c1e26', .005), B(j, x + .23, y + .07, x + .49, y + .23, ('8a4ae0', '35d0a0')[f % 2], 0)
    g = R(9)
    for i in range(44):                                                                              # bricks next door
        x, y = g.uniform(3.45, 6.3), g.uniform(-1.9, .45)
        if not (-.65 < y < .05) and not (3.6 < x < 5.3 and y < -.6) and not (5.3 < x < 6.3 and y < -.6):
            B(j, x, y, x + .24, y + .09, ('94432f', 'bc6248')[i % 2], .004)
    B(j, 3.3, .55, 6.7, .70, '7a3a28', .014), B(j, 5.6, .70, 6.2, 1.2, '6a7076', .012), P(j, ell(5.9, 1.22, .34, .08), '5a6066', .006)       # its roof: a tank
    for i in range(3):
        P(j, poly((3.95 + i * .42, -1.55), (4.25 + i * .42, -1.55), (4.10 + i * .42, -1.0)), 'e8a03c', .006), P(j, ell(4.10 + i * .42, -1.35, .04, .03), 'c8302a', 0)
    sheet(j, 5.86, -1.2, .42, .30, 'f4f0e2', 3, 'BAIL', lines=0, pin=0)
    for i, a in enumerate(np.arange(3.7, 5.3, .22)):
        P(j, poly((a, -.55), (a + .22, -.55), (a + .24, -.80), (a - .02, -.80)), ('c8302a', 'f4f0e2')[i % 2], .006)
    # left: a deli, fire escape
    B(j, -8.2, -2.0, -5.6, .9, '6a7a8a', .022), B(j, -8.0, -.45, -5.8, .0, 'f2eee0', .012), T(j, 'OKAY BAGELS', -6.9, -.22, .27, '3a5a8a'), B(j, -7.9, -1.75, -6.5, -.65, 'a8d4de', .008), B(j, -6.3, -2.0, -5.75, -.65, '4a3024', .010)
    for i in range(5):
        P(j, (ell(-7.65 + i * .26, -1.35, .11, .10), ell(-7.65 + i * .26, -1.35, .04, .035)), 'c8884a', .005)
    # pavement: steam, bags, people, scaffolding of signs
    for i in range(-9, 10):
        ln(j, [(i * 1.05, -2.66), (i * 1.05 + .04, -2.0)], 'a4a29a', .018)
    for x in (2.9, 3.35, 3.1):
        P(j, smooth((x - .20, -2.45), (x - .22, -2.15), (x, -1.98), (x + .22, -2.15), (x + .20, -2.45)), '26262c', .014), P(j, poly((x - .05, -2.02), (x + .05, -2.02), (x + .02, -1.88), (x - .03, -1.88)), '26262c', .005)
    hydrant(j, 2.35, -2.5, .85), lamppost(j, -5.5, -2.55, 1.05, '3a4048'), lamppost(j, 7.3, -2.55, 1.05, '3a4048'), bin_(j, 6.75, -2.5, .72, '4a6a5a')
    B(j, 7.25, .60, 7.95, .85, '2f7a4a', .008) if 0 else None
    walker('C2', -4.6, -2.45, .46, 1, -3.7), walker('C6', -3.75, -2.45, .44, -1, -3.8, -1), walker('C8', 4.7, -2.5, .45, -1, -3.7), walker('C3', -7.0, -2.5, .45, 1, -3.8, -1)
    road(j, -4.6, -2.9, 6, '54565c'), manhole(j, 1.2, -3.2)
    for i, (x, w, o) in enumerate(((1.0, .30, 0), (1.35, .4, .5), (1.05, .5, 1.0))):
        P(j, smooth((x - w, -3.05 + o * .55), (x - w * .2, -2.85 + o * .55), (x + w, -2.95 + o * .55), (x + w * .3, -3.10 + o * .55)), 'd8dcde', .004)
    pigeon(j, .2, -2.68, .8), pigeon(j, .55, -2.6, .72, -1), pigeon(j, -.6, -2.62, .75)
    car(j, 5.0, -4.45, .95, '3a4a6a', -1, -2.4)
    for x in (-1.4, 1.35):
        plant(j, x, -2.35, .5, '3a4450')


def d_solana(j, board=0):
    for x in (-5.8, -.2, 5.0):                                                                       # ducts
        pass
    pipes(j, 3.92, -10, 10, 'c4c8ca', .15)
    vent(j, -3.2, 3.92, .8, .20, 'd4d8da'), sprinkler(j, 1.0, 3.74), sprinkler(j, 6.0, 3.74), camera_(j, -7.4, 3.6, 1)
    # what people stick to glass
    for i, (x, y, c) in enumerate(((-9.0, .1, 'f6e27a'), (-8.4, -.3, 'f0a8b8'), (-7.8, .05, 'a8e0c0'), (-7.2, -.35, 'f6e27a'), (-6.5, -.05, 'a8d0f0'), (-5.4, -.2, 'f6e27a'), (-4.9, -.55, 'f0a8b8'), (-4.4, -.15, 'a8e0c0'), (-3.2, -.35, 'f6e27a'), (-2.6, -.10, 'f0a8b8'), (-2.2, -.5, 'a8d0f0'))):
        sheet(j, x, y, .30, .28, c, (-6, 5, -3, 7)[i % 4], None, lines=2, pin=0)
    T(j, 'GM', -8.6, -.75, .50, 'e8dcff'), T(j, 'SHIP IT', -4.75, -.82, .26, 'e0ecff')
    # on the desk
    keyboard(j, -.95, -.33, .72, '2f333c'), keyboard(j, .62, -.33, .72, '2f333c'), mug(j, 1.98, -.28, '35d0a0', .9), sticky(j, -1.0, .76, 5, 4), sticky(j, .6, .78, 4, 9)
    P(j, ell(-1.28, -.18, .10, .13), 'e8b03c', .008), ln(j, [(-1.28, -.05), (-1.24, .02)], '6a4a2a', .02)
    for i, c in enumerate(('d8402f', '35d0a0', '8a4ae0')):
        B(j, .32 + i * .045, -.28, .36 + i * .045, .08 + .04 * (i % 2), c, .003)
    B(j, -.55, -1.95, .0, -1.0, '2a2c34', .018), P(j, ell(-.28, -1.3, .09, .09), '8a4ae0', .004), P(j, ell(-.28, -1.6, .09, .09), '35d0a0', .004)
    cable(j, (-.3, -1.0), (-1.2, -1.45), .25), cable(j, (1.2, -.42), (1.95, -1.5), .5, '8a4ae0'), cable(j, (.6, -.42), (-.25, -1.2), .35, '35d0a0')
    ln(j, [(.22, -.95), (.52, -.90), (.84, -.95)], '5a3490', .025), ln(j, [(.20, -1.25), (.52, -1.20), (.86, -1.25)], '5a3490', .025)
    # board: markers, magnets, what was rubbed out
    B(j, 3.0, -.55, 6.8, -.44, '8a9098', .012)
    for i, c in enumerate(('2c4fa0', 'd8302a', '3a9a52', '1c1c20')):
        B(j, 3.5 + i * .42, -.44, 3.82 + i * .42, -.36, c, .006, .02)
    B(j, 5.6, -.44, 6.0, -.30, '5a5e66', .008)
    for x, y, c in ((3.1, 2.6, 'd8402f'), (6.7, 2.6, 'e8b428')):
        P(j, ell(x, y, .06, .06), c, .006)
    sheet(j, 6.50, 2.28, .5, .5, 'f6e27a', 4, 'DO NOT ERASE', lines=2, pin=0)
    stain(j, 3.5, .15, .45, 'f0f0ec', 3), stain(j, 6.2, 1.2, .5, 'f0f0ec', 6)
    # corners: plant, bikes, boxes of merch, beanbag, a robot vacuum
    plant(j, 8.15, -2.2, 1.15, '3a3f4a'), boxes(j, -8.15, -2.7, 1.05, 4, 5, 'HOODIES'), bin_(j, 2.65, -1.95, .7, '4a505c')
    P(j, ell(-6.0, -2.35, .34, .11), '2a2c34', .012), P(j, ell(-6.0, -2.31, .10, .035), '35d0a0', 0)
    lamp(j, -1.15, -.28, .001) if 0 else None
    outlet(j, 7.6, -.4) if 0 else None
    B(j, 7.25, .25, 8.55, 1.75, '8a4ae0', .014), T(j, 'NO', 7.9, 1.38, .30, 'f6f4ff'), T(j, 'MEETINGS', 7.9, 1.02, .24, 'f6f4ff'), T(j, 'EVER', 7.9, .66, .30, '35d0a0')
    floor(j, 'b4b2ac', 7, 11)
    walker('C3', -6.6, -1.25, .52, 1, -5.55) if 0 else None


def d_board(j, n=2):
    for x, y, w in ((-5.0, 2.6, .9), (4.9, 1.0, 1.0), (-4.6, -1.8, .8)):                                  # what was here before
        stain(j, x, y, w, 'f1f1ec', int(abs(x)))
    if n == 2:
        T(j, "SHOR'S", -4.9, 1.9, .5, '9ab0d8'), T(j, 'N = P x Q', -4.8, 1.3, .38, '9ab0d8'), T(j, '|0> + |1>', 4.8, 2.3, .42, 'b0d8b8'), T(j, 'YOU = IT?', 4.7, -1.3, .38, 'e8a8a0'), T(j, 'LUNCH', -4.7, -2.4, .42, 'b0d8b8')
        ln(j, [(-5.6, -2.68), (-4.7, -2.72), (-3.9, -2.66)], 'b0d8b8', .04)
        for x in (3.6, 4.4, 5.2):
            ln(j, [(x, .9), (x + .3, 1.2), (x + .6, .9), (x + .3, .6), (x, .9)], '9ab0d8', .03)
        P(j, ell(-6.1, 3.6, .14, .14), 'd8402f', .010), P(j, ell(6.1, 3.6, .14, .14), 'e8b428', .010)
    B(j, 2.4, -3.78, 3.9, -3.42, '5a5e66', .012, .04), B(j, 2.5, -3.74, 3.8, -3.62, '8a8e96', 0)


def d_slide_f(j):
    q = np.array([(6.9, 2.75), (6.2, 1.55), (5.1, .55), (3.9, -.35), (2.9, -.95)])
    ln(j, [(x + .03, y + .02) for x, y in q], 'f0685a', .06), ln(j, [(x + .03, y - .30) for x, y in q], 'a82a20', .05)
    for x, y in q[:4]:
        P(j, ell(x - .28, y - .32, .035, .035), 'f4d8d0', 0)
    sheet(j, 5.35, -.22 - .35, .001, .001) if 0 else None


DRESS = {k[2:]: v for k, v in list(globals().items()) if k.startswith('d_') and callable(v)}


def dress(space):
    """Every set function of a module gets its things: call at the end of the module, with globals()."""
    import inspect
    for n, f in DRESS.items():
        s = space.get(n)
        if callable(s) and getattr(s, '__module__', '') == space['__name__'] and not hasattr(s, 'bare'):
            def wrap(s_, f_):                                    # a set may have arguments called s or f itself
                def g(*a, **k):
                    b = inspect.signature(s_).bind(*a, **k)
                    b.apply_defaults()
                    j = s_(*a, **k)
                    f_(j, **b.arguments)
                    return j
                return g

            g = wrap(s, f)
            g.bare, g.__module__, g.__name__ = s, space['__name__'], n
            space[n] = g
