# Music under every scene and the sounds a place makes by itself; run inside mix.py after the scene's own cues (score.py or mix.py). The user, 2026-12-30: "needs more background music ... a little too silent".
# bed() plays on under the talking at one steady level (nothing ducks); hush() is the only thing that stops it, for a joke that needs a hole. No hi-hats, no shakers.
S_ = importlib.import_module('scene' + SC)
A_, Z_, W_ = S_.A, S_.Z, S_.W
sfx = lambda x, t, a, p=0: put(fx, x, t, a, p) if 0 <= t < END - .05 else None
BED = -30.5
HUSH = []


def bed(name, a, z, bpm, parts, gain=BED, fi=.35, fo=.7):
    if z - a > 1:
        cue('bed_' + name, a, min(z, END), bpm, parts, gain, fi, fo)


def hush(a, z, fi=.45):
    HUSH.append((a, z, fi))


def every(bars, on, f):
    """A part that only plays in the bars `on` out of `bars`: a tune that leaves room."""
    return lambda b, n: f(b, n) if (b // 4) % bars in on else []


def phrase(seq, v=66, tp=0, bars=8):
    """(beat, length, note) over `bars` bars, a little uneven like a hand."""
    r = np.random.default_rng(len(seq))
    q = [(o, l, p + tp, v + int(r.integers(-6, 7))) for o, l, p in seq]
    return lambda b, n: [(o - int(o), l, p, u) for o, l, p, u in q if int(o) == b % (bars * 4)]


def walk(prog, o=36, v=70):
    """Root, third or fifth, root, a step towards the next chord."""
    def f(b, n):
        c, d = prog[(b // 4) % len(prog)], prog[(b // 4 + 1) % len(prog)]
        r, t = root(c), root(d)
        return [(0, .85, o + (r, r + (3 if 'm' in c else 4), r + 7 if r < 6 else r - 5, t + (1 if t < r else -1))[b % 4], v)]
    return f


strum = lambda prog, o=52, v=50, pat=((0, 0, .9), (1.5, 0, .4), (2.5, 0, .8)): lambda b, n: [(h - int(h) + .012 * k, l, p, v - 3 * k) for h, _, l in pat if int(h) == b % 4 for k, p in enumerate(tri(prog[(b // 4) % len(prog)], o))]
pick = lambda prog, o=55, v=54: lambda b, n: [(k * .5, .7, (tri(prog[(b // 4) % len(prog)], o) + [tri(prog[(b // 4) % len(prog)], o)[1] + 12, ])[(0, 2, 1, 3, 2, 1, 3, 2)[(b % 4) * 2 + k]], v + (6 if k == 0 else 0)) for k in (0, 1)]
rim = lambda v=34, at=(1, 3): lambda b, n: [(0, .1, 37, v)] if b % 4 in at else []
kick = lambda v=48, at=(0, 2): lambda b, n: [(0, .1, 36, v)] if b % 4 in at else []
conga = lambda v=34: lambda b, n: [(0, .1, 63, v), (.5, .1, 64, v - 6)] if b % 2 else [(.5, .1, 64, v - 4)]

# her tune: eight bars, the same everywhere she is, each time a little longer
SAD = ('Dm', 'Bb', 'F', 'C', 'Dm', 'Gm', 'Bb', 'A')
HER = [(0, 1.9, 77), (2, .9, 76), (3, .9, 74), (4, 2.4, 74), (6.5, .5, 72), (7, .9, 70), (8, 1.9, 72), (10, .9, 69), (11, .9, 77), (12, 3.4, 76), (16, 1.9, 77), (18, .9, 81), (19, .9, 77), (20, 2.6, 79), (23, .9, 77), (24, 1.9, 74), (26, 1.9, 70), (28, 3.6, 73)]


def grandma(name, a, z, gain=-25, bpm=66, fi=.05, fo=1.2, strings=1):
    """Piano alone, then strings. Meant."""
    p = [(0, 104, phrase(HER, 72)), (0, 80, lambda b, n: [(k * .5, 1.2, q, 44) for k, q in enumerate((tri(SAD[(b // 4) % 8], 50) * 2)[(b % 2) * 2:(b % 2) * 2 + 2])])]
    if strings:
        p += [(49, 92, pad(SAD, 57, 58)), (42, 84, lambda b, n: [(0, 3.9, 36 + root(SAD[(b // 4) % 8]) + (12 if root(SAD[(b // 4) % 8]) < 4 else 0), 60)] if b % 4 == 0 else [])]
    cue('her_' + name, a, min(z, END), bpm, p, gain, fi, fo)


# ------------------------------------------------------------ what places sound like
def far_phone(t, n=2, a=.020, p=-.5):
    for k in range(n):
        sfx(sm(sum(np.sin(2 * np.pi * f * T(.9)) for f in (853, 960)) * (np.sin(2 * np.pi * 18 * T(.9)) > 0) * .4, .02, .08), t + k * 2.2, a, p)


def page(t, a=.030, p=.3):
    """Bing-bong, then a voice nobody has ever understood."""
    sfx(ring(.7, (660, 1320), 5), t, a, p), sfx(ring(.9, (523, 1046), 5), t + .42, a, p)
    x = crowd(2.1, .3)
    k = np.interp(T(2.1), np.arange(0, 2.2, .14), np.random.default_rng(int(t * 9)).uniform(.1, 1, 16))
    sfx(sm(x * k, .05, .2), t + 1.15, a * 1.6, p)


def typing(a, z, v=.020, p=.2, seed=2):
    r, t = np.random.default_rng(seed), a
    while t < z:
        n = int(r.integers(3, 12))
        for _ in range(n):
            if t < z:
                sfx(sm(band(.022, 1500, 6000), .001, .016), t, v * r.uniform(.6, 1.1), p)
            t += float(r.uniform(.075, .17))
        t += float(r.uniform(.4, 1.5))


def steps(a, z, v=.030, p0=-.8, p1=.8, gap=.52, f=150):
    q = np.arange(a, z, gap)
    for k, t in enumerate(q):
        sfx(thud(.09, f + 12 * (k % 2)) + .5 * np.pad(sm(band(.03, 1200, 5000), .001, .02), (0, int(.09 * SR) - int(.03 * SR))), float(t), v, float(p0 + (p1 - p0) * k / max(1, len(q))))


def hum(a, z, v=.016, f=60, lo=90, hi=520):
    sfx(sm(band(z - a, lo, hi) + .35 * np.sin(2 * np.pi * f * 2 * T(z - a)), .4, .4), a, v)


def car(t, d=3.2, v=.040, way=1):
    n = T(d)
    x = band(d, 60, 900) * np.exp(-((n - d / 2) / (d * .20)) ** 2)
    y = np.stack([x * np.clip(1 - way * (n - d / 2) / d * 1.4, 0, 1.3), x * np.clip(1 + way * (n - d / 2) / d * 1.4, 0, 1.3)], 1)
    put(fx, y, t, v) if 0 <= t < END else None


horn = lambda t, v=.014, p=.4, f=392: sfx(sm(sum(np.sign(np.sin(2 * np.pi * f * m * T(.34))) * .3 for m in (1, 1.26)), .01, .06), t, v, p)
chirp = lambda t, v=.012, p=.5: [sfx(sm(sweep(np.linspace(2500 + 300 * k, 3500, int(.08 * SR))), .01, .02), t + .13 * k, v, p) for k in range(3)]
pong = lambda t, v=.030, p=-.5: [sfx(ring(.06, (900 + 500 * (k % 2), 2100), 60), t + k * .43, v, p + .25 * (k % 2)) for k in range(7)]
arcade = lambda t, v=.012, p=.6: [sfx(sm(np.sign(np.sin(2 * np.pi * f * T(.07))) * .4, .003, .02), t + k * .085, v, p) for k, f in enumerate((523, 659, 784, 1046, 784, 1046, 1318))]
shutter = lambda t, v=.045, p=0: (sfx(sm(band(.03, 1500, 8000), .001, .02), t, v, p), sfx(sm(band(.04, 900, 6000), .001, .03), t + .06, v * .8, p))
glug = lambda t, v=.05, p=-.6: [sfx(sm(sweep(np.linspace(190 + 40 * k, 420 + 50 * k, int(.10 * SR))), .01, .04), t + k * .16, v, p) for k in range(4)]


# ------------------------------------------------------------ scene by scene
def b1():
    o, nw, bk = BZ['open'], BZ['news'], BZ['back']
    P = ('G', 'Em', 'C', 'D')
    lazy = [(24, 88, pick(P, 55, 52)), (32, 92, walk(P, 36, 66)), (11, 66, every(4, (1, 3), phrase([(4.5, .5, 74), (5, 1, 76), (6.5, .5, 74), (7, 1, 71), (12.5, .5, 69), (13, .5, 71), (13.5, 1.5, 74)], 52, 0, 4)))]
    hum(2.3, nw), hum(bk, END - 9)
    bed('desk', 3.1, BZ['flip'] + .9, 96, lazy, -31)
    sly = ('Em', 'Em', 'Am', 'B')                                 # Bonk has an idea
    creep = [(45, 92, pick(sly, 52, 58)), (32, 94, walk(sly, 36, 70)), (70, 70, every(4, (1, 3), phrase([(4, .4, 59), (4.5, .4, 58), (5, 1.4, 59), (12, .4, 59), (12.5, .4, 62), (13, .4, 61), (13.5, 1.2, 59)], 58, 0, 4)))]
    bed('bonk', A_('a08', .2), nw - .05, 104, creep, -30.5)
    bed('plan', A_('a12', .1), A_('a21', -.02), 100, creep, -31, .5, .03)
    hush(Z_('a17', .1), A_('a18', -.05)), hush(BZ['stare'], A_('a20', -.1))
    e = Z_('a21', 2.0)
    bed('off', e, END, 112, [(24, 96, comp(('G', 'C', 'G', 'D'), 1, 55, .5, 60)), (32, 98, bass(('G', 'C', 'G', 'D'), 36, 76)), (105, 80, phrase([(0, .5, 79), (.5, .5, 83), (1, .5, 86), (2, .5, 84), (2.5, .5, 83), (3, .9, 79), (4, .5, 76), (4.5, .5, 79), (5, .9, 84), (6, .5, 83), (7, .9, 81)], 60, 0, 2))], -28, .1, 1.6)
    typing(3.4, A_('a02', -.2), .016, -.4, 5), typing(A_('a14'), A_('a16'), .012, -.4, 6)
    for t in (9.0, A_('a13', -.6), Z_('a19', .5)):
        car(t, 3.4, .022, 1 if int(t) % 2 else -1)
    far_phone(Z_('a05', .3) - 4, 1, .010), far_phone(A_('a14', -.4), 1, .009), chirp(5.2, .007), chirp(A_('a12', -.4), .007), horn(A_('a16'), .006), glug(A_('a07', .2), .030)


def b2():
    w = BZ['ward']
    M = ('C', 'Am', 'Dm', 'G')                                     # the ceiling speaker in the lobby
    lobby = [(24, 84, strum(M, 55, 50)), (32, 88, bass(M, 36, 66, (0, 2))), (11, 84, phrase([(0, 1.4, 76), (1.5, .5, 74), (2, 1.8, 72), (4.5, .5, 72), (5, .5, 74), (5.5, 1.5, 76), (8, 1.4, 77), (9.5, .5, 76), (10, 1.8, 74), (12.5, .5, 71), (13, .5, 74), (13.5, 2, 79)], 60, 0, 4)), (-1, 40, rim(30))]
    hum(2.1, w, .020), bed('lobby', 2.1, w + .1, 108, lobby, -29.5, .1, .15)
    far_phone(4.6, 2, .016), page(A_('s05', .5), .018), typing(A_('s06', -.3), A_('s09'), .016, .3, 8), steps(A_('s03', .3), A_('s03', 3.8), .020, .9, -.9), far_phone(A_('s08', -.8), 1, .012, .6)
    hum(w, END, .020, 60, 80, 420)
    D = ('F', 'Dm', 'Gm', 'C')                                     # Room 204: warm, slow, somebody's mother picked it
    warm = [(4, 84, pad(D, 57, 44)), (24, 70, pick(D, 57, 42)), (33, 80, bass(D, 36, 54, (0,)))]
    g1, g2 = A_('s17', -.45), A_('s34', -.45)
    bed('room', w + .1, g1, 76, warm, -31.5, .3, .10)
    grandma('a', g1, A_('s18', .15), -23.5, 66, .03, .12)              # ... until Bonk talks
    sly = ('Am', 'Am', 'Dm', 'E')
    bed('sorry', A_('s20', -.1), A_('s23', -.05), 84, warm, -31.5)
    creep = [(45, 92, pick(sly, 52, 56)), (32, 94, walk(sly, 36, 66)), (71, 74, every(4, (1, 3), phrase([(4, .9, 64), (5, .4, 65), (5.5, 1.4, 64), (12, .9, 69), (13, .4, 68), (13.5, 1.6, 64)], 56, 0, 4)))]
    bed('money', A_('s24', -.7), g2, 92, creep, -30.5, .4, .10)
    grandma('b', g2, Z_('s35', .5), -23.5, 66, .03, .7)
    page(A_('s13', -.2), .014, -.6), steps(A_('s20', 2.5), A_('s20', 7), .016, -.9, .9), page(A_('s29', -.4), .012, .7), far_phone(A_('s26'), 1, .010, -.7)


def b3():
    o = BZ['office']
    M = ('C', 'G', 'Am', 'F')                                      # the music they play in the shop: clean, bright, says nothing
    shop = [(12, 86, lambda b, n: [(k * .5, .45, (tri(M[(b // 4) % 4], 60) + [tri(M[(b // 4) % 4], 60)[0] + 12])[(0, 2, 1, 3, 0, 2, 3, 1)[(b % 4) * 2 + k]], 54) for k in (0, 1)]), (4, 74, pad(M, 57, 46)), (33, 88, bass(M, 36, 62, (0, 2))),
            (0, 72, every(8, (2, 3, 6, 7), phrase([(8, 1.4, 76), (9.5, .5, 74), (10, 1.5, 72), (12, 1, 69), (13, 1, 72), (14, 1.8, 74), (24, 1.4, 79), (25.5, .5, 76), (26, 1.5, 74), (28, 3, 72)], 50, 0, 8))), (-1, 40, kick(34, (0,)))]
    hum(o, END, .018, 50, 100, 600)
    bed('shop', o + .1, A_('k28', -.9), 100, shop, -31, .8, .1)
    hero = ('C', 'F', 'G', 'C')                                    # John stands up for something, and an orchestra believes him
    s, t4 = A_('k29', 1.0), S_.D4
    bed('john', s, t4 + .02, 84, [(48, 100, pad(hero, 57, 66)), (60, 84, phrase([(0, 1.4, 67), (1.5, .5, 67), (2, 2, 72), (4, 1.4, 69), (5.5, .5, 71), (6, 2, 72), (8, 1.4, 71), (9.5, .5, 72), (10, 3, 74), (14, 2, 79)], 70, 0, 4)), (47, 80, lambda b, n: [(0, .5, 36, 60)] if b % 4 == 0 else [])], -27.5, .8, .02)
    bed('john2', t4 + .55, Z_('k29', .35), 84, [(48, 100, pad(hero[2:] + hero[:2], 57, 70)), (60, 84, phrase([(0, 1.4, 74), (1.5, .5, 76), (2, 2, 77), (4, 3, 79), (8, 4, 84)], 74, 0, 3)), (47, 80, lambda b, n: [(0, .5, 36, 66)] if b % 4 == 0 else [])], -26.5, .1, .5)
    bed('shop2', A_('k32', -.2), END, 100, shop, -31, .5, .9)
    ding_ = lambda t, v=.085: (sfx(ring(.55, (1568, 3136), 9), t, v, .35), sfx(ring(.8, (2093, 4186), 8), t + .11, v, .35), sfx(sm(buzz(.16), .01, .03), t, v * .25, .35))
    till = lambda t: (sfx(ring(.09, (2300, 3900, 5100), 30), t, .10, .35), sfx(ring(1.1, (2637, 3322, 5274), 6), t + .10, .10, .35), sfx(sm(band(.10, 1500, 7000), .002, .06), t + .02, .07, .35))
    for t, k in S_.DINGS:
        till(t) if k == 'till' else ding_(t)
    r = np.random.default_rng(4)
    for a, z in S_.TYPES:                                          # thumbs on glass: small, dry, impossible not to hear
        t = a
        while t < z:
            sfx(ring(.030, (1250 + 260 * r.random(), 2700), 95) + .5 * sm(band(.030, 1800, 7000), .001, .02), t, .070 * r.uniform(.7, 1.1), .35)
            t += float(r.choice((.085, .11, .11, .15, .24)))
        sfx(sm(sweep(np.linspace(500, 1500, int(.20 * SR))) * .4 + .4 * band(.20, 900, 5000), .04, .10), z + .02, .040, .35)          # sent
    sfx(thud(.16, 120), S_.SET + .64, .20, .3), sfx(sm(band(.12, 900, 5200), .004, .08), S_.SET + .60, .06, .3)                       # his box
    steps(A_('k12', .2), A_('k12', 3.4), .014, .8, -.8), typing(A_('k09', .4), A_('k12'), .010, -.6, 9)


def b4():
    D = ('F', 'Dm', 'Gm', 'C')
    warm = [(4, 84, pad(D, 57, 44)), (24, 70, pick(D, 57, 42)), (33, 80, bass(D, 36, 54, (0,)))]
    hum(0, END, .020, 60, 80, 420)
    g0 = A_('t11', -.5)
    sneaky = ('Am', 'Dm', 'E', 'Am')
    bed('repo', 0, A_('t03', -.1), 100, [(45, 94, pick(sneaky, 52, 60)), (32, 96, walk(sneaky, 36, 72)), (70, 76, phrase([(0, .4, 57), (.5, .4, 60), (1, .9, 64), (2, .4, 62), (2.5, .4, 60), (3, .9, 59)], 62, 0, 1))], -29, .05, .5)
    bed('room', A_('t03'), g0, 76, warm, -31.5)
    bed('plug', g0, S_.PULL - .05, 84, [(45, 90, pick(('Am', 'E'), 52, 54)), (49, 70, pad(('Am', 'E'), 57, 44))], -31.5, .1, .02)
    grandma('c', S_.PULL + .45, END, -23, 60, .05, 1.1)
    for d, f, v in ((0, (1568, 3136), .55), (.11, (2093, 4186), .8)):                # the newer one is out
        sfx(ring(v, f, 9), S_.DING + d, .10, -.5)
    sfx(sm(buzz(.16), .01, .03), S_.DING, .024, -.5)
    page(A_('t06', -.5), .012, -.6), steps(A_('t07'), A_('t09', .5), .016, .9, -.9), car(A_('t08', .6), 3, .016)


def b5():
    i, c, r, s, l, w, wd, bk = (BZ[q] for q in ('inside', 'card', 'robes', 'sundar', 'slide', 'wall', 'ward', 'back'))
    U = ('F', 'C', 'Dm', 'Bb')                                     # ukulele, whistling, no worries at all
    fun = [(24, 96, strum(U, 60, 56, ((0, 0, .4), (1, 0, .3), (1.5, 0, .3), (2.5, 0, .3), (3, 0, .3)))), (32, 92, bass(U, 36, 70)), (78, 66, every(4, (0, 1, 2), phrase([(0, .5, 77), (.5, .5, 79), (1, 1, 81), (2.5, .5, 77), (3, .9, 76), (4, .5, 74), (4.5, .5, 76), (5, 1.8, 77), (8, .5, 81), (8.5, .5, 79), (9, 1, 77), (10.5, .5, 74), (11, .9, 72)], 56, 0, 4))), (12, 60, pick(U, 72, 40)), (-1, 44, rim(30))]
    hum(i, wd, .014), hum(bk, END, .014)
    sfx(crowd(c - i, 1.0), i, .024), sfx(crowd(w - r, .9), r, .022), sfx(crowd(END - bk, .9), bk, .018)
    bed('lobby', i + .1, c + .1, 116, fun, -30.5, .3, .1)
    bed('fun', s + .1, A_('u20', -.1), 116, fun, -31, .5, .12)
    bed('threat', A_('u20', .5), A_('u33', .9), 88, [(45, 96, pick(('Dm', 'Dm', 'Gm', 'A'), 50, 60)), (32, 98, walk(('Dm', 'Dm', 'Gm', 'A'), 36, 74)), (49, 70, pad(('Dm', 'Dm', 'Gm', 'A'), 57, 42)), (71, 72, every(4, (1, 3), phrase([(4, .9, 62), (5, .4, 61), (5.5, 1.6, 62), (12, .9, 69), (13, .4, 70), (13.5, 1.6, 69)], 56, 0, 4)))], -30.5, .3, .05)
    hush(BZ['look'] + .1, A_('u21', -.1)), hush(Z_('u24', .05), A_('u26', -.05)), hush(Z_('u29', .2), A_('u30', -.1))
    bed('google', W_('u33', 10, -.05), w + .2, 116, fun, -29.5, .02, .2)
    boiler = ('Em', 'G', 'A', 'Em')                                # the call centre: a sales floor
    bed('boiler', w + .5, wd, 124, [(33, 100, lambda b, n: [(k * .5, .4, 28 + root(boiler[(b // 4) % 4]) + (12 if root(boiler[(b // 4) % 4]) < 4 else 0) + (0, 0, 12, 0)[(b * 2 + k) % 4], 78) for k in (0, 1)]), (26, 84, comp(boiler, 2, 55, .25, 60, .5)), (61, 70, every(4, (3,), comp(boiler, 1, 60, .3, 62))), (-1, 60, kick(56)), (-1, 50, rim(42))], -28.5, .3, .02)
    grandma('d', wd + .05, bk + .05, -25.5, 66, .02, .10)
    bed('beauty', bk + .02, A_('u41', -.35), 72, [(49, 96, pad(('F', 'C'), 60, 62)), (46, 80, pick(('F', 'C'), 72, 48))], -27.5, .05, .1)
    bed('fun2', A_('u41'), BZ['end'] + .15, 116, fun, -31, .3, .05)
    for t in np.arange(i + .8, c - 3, 5.5):
        pong(float(t), .018)
    for t in np.arange(r + 2.5, w - 3, 8.7):
        (pong, arcade)[int(t) % 2](float(t), .015)
    for t in (A_('u04', .4), A_('u12', -.5), A_('u25', -.4)):
        sfx(sm(band(1.1, 300, 2400) * (1 + .4 * np.sign(np.sin(2 * np.pi * 46 * T(1.1)))) * .5, .1, .15), t, .014, -.6)              # the smoothie machine
    far_phone(w + 1.0, 3, .012, -.7), far_phone(w + 2.3, 3, .010, .7), typing(w + .6, wd, .018, -.3, 3), typing(w + .8, wd, .018, .4, 4)


def b6():
    B = ('Am', 'F', 'C', 'G')
    hum(0, END, .012, 60, 60, 300)
    bed('night', A_('v01', .3), END - 1.75, 72, [(24, 92, pick(B, 52, 54)), (32, 80, bass(B, 36, 56, (0,))), (22, 74, every(4, (1, 3), phrase([(4, 1.4, 76), (5.5, .5, 74), (6, 1.8, 72), (12, .9, 71), (13, .9, 74), (14, 1.8, 76)], 52, 0, 4)))], -30, .2, .3)
    for t, d in ((1.2, 1), (A_('v03', .4), -1), (A_('v07', -.9), 1)):
        car(t, 4.0, .045, d)
    for t in (A_('v02', -.6), A_('v06', .5)):                      # a dog, streets away
        for k in range(2):
            sfx(sm(sweep(np.interp(T(.13), (0, .04, .13), (420, 620, 380))) * .6 + .3 * band(.13, 500, 2000), .01, .05), t + k * .30, .016, -.8)
    sfx(sm(np.sin(2 * np.pi * 120 * T(END - .2)) * (.6 + .4 * np.sign(np.sin(2 * np.pi * .7 * T(END - .2)))), .3, .3), 0, .0035, .6)     # the lamp


def b7():
    i, gm, bl, ph, d, r = (BZ[q] for q in ('office', 'game', 'blank', 'phone', 'drawing', 'run'))
    C = ('Fm', 'Db', 'Ab', 'Eb')
    lo = [(4, 90, pad(C, 56, 52)), (33, 92, bass(C, 36, 66, (0, 2))), (81, 44, every(4, (1, 3), phrase([(4, .5, 72), (4.5, .5, 75), (5, 1.5, 77), (12, .5, 80), (12.5, .5, 77), (13, 1.8, 75)], 50, 0, 4))), (-1, 56, kick(50, (0, 2))), (-1, 44, rim(36))]
    hum(i, END, .020, 60, 110, 700)
    bed('loft', i + .1, gm + .02, 86, lo, -30.5, .4, .05), bed('loft2', gm + 1.75, A_('w11', -.05), 86, lo, -30.5, .3, .3)
    Q = ('Fm', 'Gm', 'Am', 'Bbm', 'Bm', 'Dbm', 'Ebm', 'E')         # he takes off: the key goes up and up and nobody on the ground can follow
    fly = lambda v: [(88, 70, pad(Q, 57, 50)), (98, 70, lambda b, n: [(k * .25, .3, (tri(Q[(b // 4) % 8], 72) + [tri(Q[(b // 4) % 8], 72)[1] + 12])[(b * 4 + k * 3) % 4], v) for k in range(4)]), (38, 74, lambda b, n: [(0, .9, 36 + root(Q[(b // 4) % 8]), 56)] if b % 2 == 0 else [])]
    bed('fly', A_('w11'), A_('w14', -.05), 104, fly(46), -29.5, .8, .06)
    bed('fly2', A_('w15'), bl, 120, fly(56), -28.5, .3, .03)
    bed('tree', A_('w16'), ph + .1, 86, lo, -30.5, .3, .3)
    hush(Z_('w22', .02), A_('w31', -.1)), hush(Z_('w31', .1), A_('w32', -.1)), hush(Z_('w33', .1), A_('w34', -.05))
    bed('call', ph + .4, A_('w29', -.03), 92, [(45, 94, pick(('Cm', 'Ab', 'Fm', 'G'), 51, 58)), (49, 80, pad(('Cm', 'Ab', 'Fm', 'G'), 55, 48)), (47, 70, lambda b, n: [(0, .4, 36, 50)] if b % 2 == 0 else [])], -29.5, .5, .02)
    bed('run', A_('w29', .15), A_('w30', -.15), 152, [(45, 100, pick(('Cm', 'G'), 60, 76)), (32, 100, bass(('Cm', 'G'), 36, 88, (0, 1, 2, 3))), (48, 84, lambda b, n: [(k * .5, .3, tri(('Cm', 'G')[(b // 4) % 2], 60)[k], 74) for k in (0, 1)])], -26, .02, .15)
    for q in np.arange(W_('w15', 21), Z_('w15', -.3), .14):         # the marker does not stop
        sfx(sm(band(.10, 2200, 6500), .02, .03), float(q), .014, .3)
    for q in (bl + .35, bl + 1.05, bl + 1.75):                      # a clock, and four brains
        sfx(ring(.05, (1900, 3100), 70), q, .045, 0)
    horn(A_('w05', -.5), .007), horn(A_('w16', 1.0), .006, .5, 466), car(A_('w08'), 3.5, .020), car(A_('w20', -.5), 3.5, .020, -1), typing(A_('w17', -.4), A_('w20'), .012, .5, 12), glug(A_('w07', -.5), .022)


def b8():
    a, o, ga, ey, b, gr, p, k = (BZ[q] for q in ('arrive', 'opens', 'gasp', 'eyes', 'beep', 'grandma', 'party', 'cook'))
    hum(0, END, .018, 60, 80, 420)
    sfx(crowd(a + .3, .9), 0, .050), sfx(crowd(max(.5, b - a), .7), a, .018)
    r = np.random.default_rng(6)
    for t in r.uniform(.1, a, 16):
        shutter(float(t), .035, float(r.uniform(-.7, .7)))
    for t in (*r.uniform(o + .5, o + 1.9, 12), *r.uniform(p, p + 2, 10)):
        shutter(float(t), .040, float(r.uniform(-.7, .7)))
    N8 = ('Cm', 'Ab', 'Bb', 'G')
    bed('live', 0, a, 120, [(48, 92, pad(N8, 55, 60)), (0, 74, lambda b_, n: [(0, 1, tri(N8[(b_ // 4) % 4], 72)[b_ % 3], 54)]), (47, 80, lambda b_, n: [(0, .4, 36, 62)] if b_ % 2 == 0 else [])], -28.5, .05, .1)
    bed('run', a - .3, A_('x02', .0), 152, [(45, 100, pick(('Cm', 'G'), 60, 76)), (32, 100, bass(('Cm', 'G'), 36, 88, (0, 1, 2, 3)))], -26, .02, .04)
    sly = ('Em', 'Em', 'Am', 'B')
    bed('truth', A_('x03'), o + .1, 88, [(45, 88, pick(sly, 52, 54)), (32, 90, walk(sly, 36, 64)), (49, 60, pad(sly, 57, 40))], -31, .3, .1)
    hush(Z_('x05', .05), A_('x06', -.05)), hush(Z_('x07', .05), A_('x08', -.05))
    bed('light', o + .3, ga + .05, 70, [(49, 100, pad(('F', 'C'), 60, 70)), (52, 84, pad(('F', 'C'), 65, 60)), (46, 84, pick(('F', 'C'), 72, 56))], -25.5, .5, .06)         # the door, the light, a choir - and a man who wants to go home
    bed('fans', A_('x09'), A_('x14', -.2), 92, [(45, 90, pick(sly, 52, 54)), (32, 90, walk(sly, 36, 66)), (70, 66, every(2, (1,), phrase([(4, .4, 55), (4.5, .4, 54), (5, 1.4, 55)], 54, 0, 2)))], -31, .3, .4)
    bed('good', A_('x14', .3), b + .02, 80, [(24, 92, pick(('G', 'D', 'Em', 'C'), 55, 54)), (49, 80, pad(('G', 'D', 'Em', 'C'), 59, 50)), (32, 80, bass(('G', 'D', 'Em', 'C'), 36, 58, (0,)))], -29.5, .5, .02)
    grandma('e', Z_('x20', .15), A_('x21', -.03), -21.5, 66, .05, .04)                                       # the only sincere minute of the episode, cut off by six people
    grandma('f', W_('x19', 4, .1), k + 1.2, -27, 60, .3, .25, 0)
    bed('estate', A_('x22', -.2), END - .2, 84, [(45, 92, pick(('Am', 'Dm', 'E', 'Am'), 50, 58)), (32, 94, walk(('Am', 'Dm', 'E', 'Am'), 36, 70)), (70, 72, phrase([(0, .4, 57), (.5, .4, 60), (1, .9, 64), (2, .4, 62), (2.5, .4, 60), (3, .9, 59)], 58, 0, 1))], -29.5, .2, .4)


def b9():
    fl, cl, bk = BZ['flip'], BZ['climb'], BZ['black']
    hum(0, bk, .018)
    P = ('G', 'Em', 'C', 'D')
    soft = [(24, 88, pick(P, 55, 52)), (32, 86, bass(P, 36, 58, (0, 2))), (49, 56, pad(P, 59, 40))]
    bed('home', A_('y01', .5), fl + .5, 92, soft, -30.5, .4, .1), bed('home2', A_('y03', -.2), cl + .3, 92, soft, -30, .3, .2)
    G_ = ('G', 'D', 'Em', 'C')
    bed('climb', cl + .5, BZ['tim'] - .02, 108, [(48, 100, pad(G_, 59, 70)), (24, 92, comp(G_, 1, 55, .5, 60)), (32, 98, bass(G_, 36, 78)), (60, 86, phrase([(0, 1.9, 67), (2, .9, 71), (3, .9, 74), (4, 2.9, 78), (7, .9, 76), (8, 1.9, 74), (10, .9, 71), (11, .9, 74), (12, 3.8, 79)], 70, 0, 4)), (47, 84, lambda b, n: [(0, .5, 43, 62)] if b % 4 == 0 else [])], -26, 1.6, .05)
    bed('tim', A_('y06', -.3), S_.DING - .05, 84, [(45, 92, pick(('Am', 'Dm', 'E', 'Am'), 50, 58)), (32, 94, walk(('Am', 'Dm', 'E', 'Am'), 36, 70)), (70, 74, phrase([(0, .4, 57), (.5, .4, 60), (1, .9, 64), (2, .4, 62), (2.5, .4, 60), (3, .9, 59)], 60, 0, 1))], -29, .1, .02)
    typing(2.0, A_('y01', 6), .010, -.4, 5), car(A_('y01', 3), 3.4, .020), chirp(A_('y04', -.2), .010), chirp(A_('y04', 1.2), .008)
    for q in range(5):                                            # the dog's collar
        sfx(ring(.12, (3100, 4700), 30), A_('y04', .5) + q * .11, .016, -.1)


globals()['b' + SC]()
k_ = np.ones(N)
for a, z, fi in HUSH:                                              # gone at once, back slowly
    k_ = np.minimum(k_, np.interp(np.arange(N) / SR, (a - .03, a, z, z + fi), (1, 0, 0, 1)))
mus *= k_[:, None]
G_ON = [i for i in AT if L[i][0] == 'GRANDMA']                     # her voice is thin: her own tune steps back 8 dB while she talks (the user could not hear her, 2026-12-31)
if G_ON:
    e = np.zeros(N)
    for i in G_ON:
        e[max(0, int((AT[i] - .10) * SR)):int((Z_(i) + .10) * SR)] = 1
    n = int(.22 * SR)
    e = np.convolve(np.pad(e, (n, n)), np.hanning(n) / np.hanning(n).sum(), 'same')[n:-n][:N]
    mus *= 10 ** (-8 * e[:, None] / 20)
