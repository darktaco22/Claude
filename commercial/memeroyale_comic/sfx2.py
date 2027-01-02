# The adventure's sounds and its score, run inside soundtrack.py (same helpers). Everything is synthesised; frames are the shots' own.
def A_(s, f=0):
    return S[s] + f


def thud(d=.5, f=62, k=1.2, n=.6):
    x = boom(d, f, k)
    y = (filt(noise(.16), 120, 1900) * shape(.16, .002, .03))[:len(x)]
    x[:len(y)] += n * y
    return x


def metal(f0=420, d=1.1, br=1.6):
    t = tt(d)
    return sum(np.sin(2 * np.pi * f0 * r * t + .3 * i) * np.exp(-t / (d * (.30 - .03 * i))) / (1 + .5 * i) for i, r in enumerate((1, 1.51, 2.27, 2.93, 4.11, 5.43))) + .5 * np.pad(filt(noise(.03), 1500, 8000), (0, len(t) - int(.03 * SR)))


def crackle(d, lo=300, hi=3000, dens=60):
    x = np.zeros(int(d * SR))
    for _ in range(int(d * dens)):
        i = rng.integers(0, len(x) - 900)
        x[i:i + 800] += noise(800 / SR)[:800] * np.exp(-np.arange(800) / rng.uniform(60, 260)) * rng.uniform(.2, 1)
    return filt(x, lo, hi, 1)


def amb(s0, n, fn, g, fade=8):
    """A place's own air for n frames from shot s0, faded at both ends, overlapping its neighbours."""
    d = (n + 2 * fade) / FPS
    x = np.stack([fn(d), fn(d)], 1)
    e = np.interp(np.arange(len(x)) / SR * FPS, [0, 2 * fade, n, n + 2 * fade], [0, 1, 1, 0])[:, None]
    put(x / (x.std() + 1e-9) * .12 * e, S[s0] - fade, g * 1.0, 0, 'bed')


def feet(s, a, b, every, g=.12, pan=(0, 0), heavy=False):
    k = list(np.arange(a, b, every))
    for i, f in enumerate(k):
        step((S[s] + f, g * rng.uniform(.85, 1.1), pan[0] + (pan[1] - pan[0]) * i / max(1, len(k))), heavy)


def portal(f, g=.2, close=False):
    put(whoosh(.9, 300 if not close else 2600, 2600 if not close else 300, .5, .7), f - 8, g)
    for i in range(10):
        put(ping(rng.choice([784, 1046, 1318, 1568]), .2, 2.76, 1.2), f - 8 + 1.6 * i, g * .22, rng.uniform(-.8, .8))


def chirp(f, g=.06, p=.2, f0=980):
    for i in range(2):
        put(verb(cluck(f0 * rng.uniform(.95, 1.15)), .5, .2), f + 4 * i, g, p)


def gift(s, a, b):
    """A light's flight: a soft shimmer that arrives with the score's four notes."""
    d = (b - a) / FPS
    t = tt(d) / d
    put(moving(noise(d), 1800, 5200, .35) * t ** 1.5 * (1 - t ** 8), S[s] + a, .07, (.5, 0))
    for i in range(12):
        put(ping(1568 * 2 ** (rng.choice([0, 2, 4, 7, 9, 12]) / 12), .3, 2.0, .6), S[s] + a + (b - a) * i / 12, .020 + .020 * i / 12, .5 - .5 * i / 12)


def style(f, g=.10):
    """The drawing changes hands: paper, quickly."""
    x = filt(noise(.26), 900, 7000) * np.hanning(int(.26 * SR)) ** 1.5 * (.6 + .4 * np.sign(np.sin(2 * np.pi * 31 * tt(.26))))
    put(x, f - 2, g, (-.4, .4))


wind_ = lambda lo, hi: (lambda d: moving(noise(d), lambda u: lo + (hi - lo) * (.5 + .5 * np.sin(u * d * 1.3)), 0, .8))
fire_ = lambda d: filt(noise(d), 60, 320, 1) + .9 * crackle(d, 500, 4200, 40)
import json
CONTACT = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/contacts.json'))


def soles(s, g=.13, others=.06, near=None, kind='stone'):
    """A sound for every foot the motion layer plants in shot s: Pepe's at g, everybody else quieter with distance from him and heavier with long legs. Never a loop."""
    P = [a for a in CONTACT.get(s, []) if a[0] == 'pepe']
    me = lambda f: min((q for q in (P[0][2] if P else [[0, *(near or (0, 0))]])), key=lambda q: abs(q[0] - f))
    for w, leg, L in CONTACT.get(s, []):
        last = -9
        for i, (f, x, y) in enumerate(L):
            if f - last < 2 and w != 'pepe':                            # both feet at once: one sound
                continue
            last = f
            if w == 'pepe':
                k, pan = g * rng.uniform(.88, 1.1), 0.0
            else:
                q = near or me(f)[1:]
                d = math.hypot(x - q[0], y - q[1])
                k, pan = others * rng.uniform(.8, 1.1) * min(1.3, 2.2 / max(1.2, d)), float(np.clip((x - q[0]) / 4, -.8, .8))
                if k < .008:
                    continue
            if kind == 'stone':
                step((A_(s, f), k, pan), w != 'pepe' and leg > .6)
            else:                                                       # grass, sand, earth: softer, no click
                put(thud(.16, 88 + 9 * (i % 2), .5, .9) + 0, A_(s, f), k, pan)
# ---------------------------------------------------------------- landing to the hole in the wall
for s_ in ('reveal', 'walk', 'flyby', 'store'):
    soles(s_, .11, .07)
put(thud(.14, 180, .8, .6), A_('walk', 68), .13), put(whoosh(.3, 500, 1500, .5, .5), A_('walk', 55), .08)          # he hops over the hen
for i in range(3):
    put(verb(cluck(rng.uniform(640, 820)), .6, .25), A_('walk', 52 + 6 * i), .08, .5 - .45 * i)
put(filt(noise(.35), 500, 2600) * np.hanning(int(.35 * SR)), A_('flyby', 54), .08)                                   # the hat
put(whoosh(.5, 400, 2400, .7, .6), A_('store', 114), .18)
# ---------------------------------------------------------------- the gate
soles('door1', .13, .05), soles('door2', .13, .05), soles('gate', .07)
for f in (14, 26):                                                 # two skips for joy
    put(whoosh(.3, 500, 1600, .5, .5), A_('door1', f), .09)


def glass(f0=880, d=.9, g=(1, .7, .5, .3)):
    """A pane that was hit: a few partials that do not fit each other."""
    t = tt(d)
    return sum(k * np.sin(2 * np.pi * f0 * m * t + i) * np.exp(-t * (5 + 3 * i)) for i, (m, k) in enumerate(zip((1, 1.58, 2.41, 3.37), g))) * np.minimum(1, t / .002) * .4


BK = A_('door2', 32)
put(thud(.45, 74, 1.1, .9), BK, .75), put(thud(.16, 210, .7, .8), BK, .34), put(verb(glass(620, 1.2), .9, .35), BK, .34), put(verb(glass(1180, .8), 1.2, .5), BK + 1, .12)
put(verb(filt(noise(.9), 1800, 7000) * np.exp(-tt(.9) * 5), 1.2, .5), BK, .07)                         # the ring that runs over it
put(filt(np.sign(sweep(.32, 520, 260)) * np.hanning(int(.32 * SR)), 300, 1900), A_('door2', 38), .05)      # he comes off it, squeaking
put(whoosh(.45, 1100, 240, .5, .6), A_('door2', 40), .17), put(thud(.5, 62, 1.1, 1.0), A_('door2', 50), .42), put(thud(.2, 120, .7, .7), A_('door2', 53), .16)
put(verb(sweep(.14, 900, 1900) * np.hanning(int(.14 * SR)), .6, .3), A_('door2', 35), .07, .5)           # the rabbit
for i in range(11):                                                # stars round his head
    f0 = (1568, 1864, 2093, 2489)[i % 4]
    put(verb(np.sin(2 * np.pi * f0 * tt(.16)) * np.exp(-tt(.16) * 22), 1.0, .5), A_('door2', 68 + 2.9 * i), .075, .6 * np.sin(i * 1.6))
for f, g in ((23, .7), (37, 1.0)):                                 # a finger on the glass
    put(thud(.10, 260, .6, .8), A_('gate', f), .32 * g), put(verb(glass(990, .8), 1.1, .5), A_('gate', f), .28 * g)
for i in range(40):                                                # the lock puts itself together
    f0 = rng.uniform(1400, 2600)
    put(np.sin(2 * np.pi * f0 * tt(.03)) * np.exp(-tt(.03) * 120), A_('gate', 40 + 15 * (i / 40) + rng.uniform(-.5, .5)), .05, rng.uniform(-.4, .4))
put(thud(.22, 110, .9, .6), A_('gate', 50), .24)
for f in (53, 70):                                                 # no
    for k in (0, 3.2):
        put(filt(np.sign(np.sin(2 * np.pi * 155 * tt(.11))) + .7 * np.sign(np.sin(2 * np.pi * 164 * tt(.11))), 120, 1500) * np.hanning(int(.11 * SR)) ** .3, A_('gate', f + k), .17)
for i in range(5):
    f0 = rng.uniform(2600, 3800)
    put(verb(np.concatenate([sweep(.06, f0, f0 * 1.3) * np.hanning(int(.06 * SR)), np.zeros(1500), sweep(.06, f0 * 1.1, f0 * 1.4) * np.hanning(int(.06 * SR))]), 1.4, .6), A_('gate', 88 + 3 * i), .03 + .004 * i, .6)
# ---------------------------------------------------------------- Arcadia
amb('leap', 300, wind_(300, 620), .10)
for i in range(40):
    f0 = rng.uniform(2400, 4200)
    put(verb(np.concatenate([np.concatenate([sweep(.06, f0 * rng.uniform(.9, 1.1), f0 * rng.uniform(1.1, 1.5)) * np.hanning(int(.06 * SR)), np.zeros(1700)]) for _ in range(rng.integers(2, 5))]), 1.1, .4), A_('leap') + rng.uniform(0, 295), .024, rng.uniform(-.9, .9))
tread = lambda s, F, g=.13, pan=0.0: [put(thud(.16, 88 + 9 * (i % 2), .5, 1.0), A_(s, f), g * (.9 + .2 * rng.random()), pan) for i, f in enumerate(F)]      # a sound for every step the motion layer reports, not a loop
put(whoosh(.7, 300, 1500, .6, .6), A_('leap', 4), .24)
put(thud(.6, 62, 1.1, 1.0), A_('leap', 19), .40)
tread('leap', (36, 40, 44, 63), .12), tread('leap', (62,), .08, .4)
tread('arc1', (1, 8, 15, 22, 43, 50, 57, 64), .17), tread('arc1', (3, 10, 19, 25, 34, 41, 49, 56, 65), .09, .4)
put(whoosh(.5, 400, 1500, .5, .6), A_('arc1', 27), .18), put(thud(.5, 70, 1, .9), A_('arc1', 40), .30)
tread('arc2', (3, 8), .18)
put(whoosh(.5, 300, 1700, .7, .6), A_('arc2', 8), .26)
put(whoosh(1.4, 900, 320, .3, .6), A_('arc2', 12), .16, (-.4, .4))
put(verb(filt(np.sign(sweep(.35, 90, 160)) * np.hanning(int(.35 * SR)), 200, 1800), .5, .3), A_('arc2', 42), .22)          # the rope takes his weight
put(thud(.4, 90, 1, .5), A_('arc2', 42), .26), style(A_('arc2', 42), .10)
tread('arc3', (2, 9, 16), .07, .3), tread('arc3', (31, 41, 50), .07, .25)
gift('arc3', 40, 54)
# ---------------------------------------------------------------- Baton Factory
amb('bat1', 168, lambda d: np.tanh(2 * np.sin(2 * np.pi * 55 * tt(d)) + np.sin(2 * np.pi * 110.5 * tt(d))) * .5 + filt(noise(d), 80, 900, 1) * .6, .16)
portal(A_('bat1', 2))
for i in range(13):
    f = A_('bat1', 3 + 9.3 * i)
    if f < A_('bat3', 20):
        put(verb(thud(.45, 48, 1.3, .5), 1.2, .35), f, .26, (-.5, .5, 0)[i % 3]), put(verb(metal(rng.choice([310, 365, 410]), .5), 1.3, .5), f + .5, .06, (-.5, .5, 0)[i % 3])
tread('bat1', (3, 8, 13, 18, 23, 49, 54), .13), tread('bat3', (0, 5, 9, 13, 16), .15)
slide_ = lambda d: filt(noise(d), 700, 4200) * np.sin(np.pi * np.clip(tt(d) / d, 0, 1)) ** .6
put(slide_(.95), A_('bat1', 27), .15), put(whoosh(.6, 400, 1600, .6, .6), A_('bat1', 30), .18)             # on his back under the press
put(verb(boom(1.3, 46, 1.6), 1.5, .3), A_('bat1', 44), .42), put(verb(metal(240, 1.3), 1.6, .5), A_('bat1', 44), .17), put(crackle(.7, 1300, 8000, 130), A_('bat1', 44), .14)
for f in (3, 30):
    put(crackle(.5, 1500, 7000, 120), A_('bat1', f), .12, rng.uniform(-.6, .6))
put(whoosh(.7, 700, 2400, .5, .6), A_('bat3', 15), .24), put(thud(.35, 95, 1.2, .9), A_('bat3', 20), .34), put(slide_(1.35), A_('bat3', 22), .17)
put(verb(boom(1.9, 38, 1.7), 1.9, .35), A_('bat3', 31), .80), put(verb(metal(190, 1.9), 2.2, .6), A_('bat3', 31), .30), put(crackle(1.0, 1200, 8000, 160), A_('bat3', 31), .20)
put(verb(filt(noise(1.1), 1800, 6500) * np.exp(-tt(1.1) / .4), 1.2, .4), A_('bat3', 44), .07)             # steam
style(A_('bat2', 25))
for i in range(5):
    put(whoosh(.16, 700, 1700, .5, .5), A_('bat2', 9 + 3.3 * i), .09 + .02 * i, .5 - .2 * i)
put(thud(.3, 130, 1, 1.0), A_('bat2', 25), .36), put(verb(ping(523, 1.6, 2.0, 1.4) + .6 * np.pad(ping(784, 1.5, 2.0, 1.2), (0, int(1.6 * SR) - int(1.5 * SR))), 1.6, .5), A_('bat2', 25), .22)
put(thud(.35, 80, 1, .8), A_('bat2', 32), .20), gift('bat2', 28, 42)
# ---------------------------------------------------------------- across the hall
for k, (d_, j) in enumerate((('dash1', 32), ('dash2', 32), ('dash3', 32))):
    amb(d_, 44, lambda d: filt(noise(d), 200, 900, 1), .07)
    portal(A_(d_, 2), .20, True), soles(d_, .15, .05), put(thud(.25, 85, 1, .8), A_(d_, 7), .20), portal(A_(d_, 22), .18), put(whoosh(.8, 400, 5200, .9, .7), A_(d_, 26), .34)
# ---------------------------------------------------------------- the desert
amb('race1', 213, wind_(260, 800), .13)


def motor(d, f0, f1, k=1.0):
    t = tt(d)
    p = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * t / d) / SR
    return filt(np.tanh(2.4 * (np.sin(p) + .6 * np.sin(2 * p + .4) + .4 * np.sin(.5 * p) + .25 * noise(d)[:len(p)] * (np.sin(p) > 0)) * k), 50, 1700)


put(motor(.85, 95, 150), A_('race1', -2), .26), put(motor(1.5, 170, 120), A_('race1', 18), .15)
put(filt(noise(1.1), 200, 2600) * shape(1.1, .01, .25), A_('race1', 11), .30), put(whoosh(1.5, 1200, 300, .4, .7), A_('race1', 18), .28, (-.3, .5))
for i in range(44):
    a = rng.uniform(0, 117)
    put(verb(cluck(rng.uniform(520, 880)), .6, .25), A_('race1') + a, .05 + .04 * rng.random(), rng.uniform(-.9, .9))
for i in range(6):                                                 # the big one comes down: on the frames of her bound
    put(thud(.4, 66, 1.2, .8), A_('chick', 2.5 + 11.4 * i), .30), put(whoosh(.28, 300, 900, .5, .6), A_('chick', 7 + 11.4 * i), .10), put(filt(noise(.3), 400, 2600) * shape(.3, .004, .06), A_('chick', 2.5 + 11.4 * i), .08)
for f in (4, 40):
    put(verb(cluck(260), .9, .4), A_('chick', f), .17)
put(motor(2.8, 70, 84), A_('chick'), .07, .5)
for i in range(9):
    put(verb(cluck(rng.uniform(560, 800)), .6, .25), A_('chick2') + rng.uniform(0, 90), .04, rng.uniform(-.9, .9))
chirp(A_('chick2', 10), .09, -.3), put(whoosh(.5, 500, 1700, .5, .5), A_('chick2', 24), .10), put(thud(.15, 240, .6, .5), A_('chick2', 37), .10), chirp(A_('chick2', 41), .11, 0, 1150)
gift('chick2', 58, 82)
# ---------------------------------------------------------------- Meme Race
amb('race0', 173, wind_(500, 1100), .14)
skid = lambda d, f0=900: filt(np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f0 + 120 * np.sin(2 * np.pi * 7 * tt(d)) + 60 * noise(d)) / SR)) + .5 * noise(d), 600, 4200) * np.sin(np.pi * np.clip(tt(d) / d, 0, 1)) ** .5
put(motor(3.8, 120, 175), A_('race0', -2), .22), put(motor(2.6, 210, 300), A_('race0'), .13, (.5, -.8)), put(motor(2.8, 190, 270), A_('race0', 4), .11, (-.5, .8))
for f, p in ((11, -.3), (26, .4), (46, .6)):
    put(skid(.45, 820 + 9 * f), A_('race0', f), .06, p)
put(verb(thud(.5, 90, 1.4, 1.4), .8, .25), A_('race0', 30), .50), put(verb(metal(520, .8), 1.0, .35), A_('race0', 30), .16), put(crackle(.5, 1200, 7000, 90), A_('race0', 30), .10)
put(skid(.45, 980), A_('race0', 32), .12, (-.1, -.5)), put(skid(.40, 900), A_('race0', 42), .09, (-.5, -.6)), put(filt(noise(1.1), 250, 2200) * np.hanning(int(1.1 * SR)), A_('race0', 32), .12, (-.1, -.7))
put(whoosh(.6, 400, 1500, .6, .6), A_('race0', 62), .22, (.5, -.6)), put(motor(.9, 320, 210) * np.hanning(int(.9 * SR)), A_('race0', 64), .16, (.3, -.9))
put(motor(1.3, 150, 190), A_('race2', -3), .24), put(motor(2.4, 210, 330), A_('race2', 26), .24)
for i, (f, p) in enumerate(((6, .7), (40, .7), (55, .8))):
    put(motor(.9, 260, 190) * np.hanning(int(.9 * SR)), A_('race2', f), .10, (p, -p))
put(verb(boom(1.2, 55, 1.4), 1.0, .2), A_('race2', 26), .48)
t = tt(2.3)
put(filt(noise(2.3), 120, 3200) * np.minimum(1, t / .05) * (1 - .4 * t / 2.3) + .5 * np.tanh(3 * np.sin(2 * np.pi * np.cumsum(160 + 120 * t) / SR)), A_('race2', 26), .20)
for f in (34, 46, 57, 66):
    put(whoosh(.3, 1400, 380, .45, .5), A_('race2', f), .17, ((-.9, .9), (.9, -.9))[f % 2])


def crowdroar(d, g, f):
    r = np.stack([moving(noise(d), lambda u: 620 + 260 * np.sin(5 * u), 0, .55) + .5 * moving(noise(d), 1500, 1700, .4) for _ in (0, 1)], 1) * (np.hanning(int(d * SR) + 2)[1:-1, None][:int(d * SR)] ** .6)
    put(r, f, g)


crowdroar(1.6, .17, A_('race2', 58)), put(whoosh(.8, 500, 5000, .7, .6), A_('race2', 64), .30)
for i in range(18):
    put(filt(noise(.05), 900, 5000) * shape(.05, .002, .012), A_('race2', 68) + rng.uniform(0, 16), .06, rng.uniform(-.9, .9))
# ---------------------------------------------------------------- War City
amb('army1', 249, fire_, .17)
for f, p in ((8, -.6), (20, .6), (33, -.5), (44, .1)):
    put(verb(boom(1.7, 42, 1.6), 1.6, .3), A_('army1', f), .56, p), put(crackle(1.0, 200, 2600, 90), A_('army1', f + 3), .15, p), put(filt(noise(.5), 300, 5000) * shape(.5, .002, .08), A_('army1', f), .30, p)
for i in range(30):
    a = rng.uniform(0, 76)
    put(filt(noise(.07), 900, 5200) * shape(.07, .001, .012), A_('army1') + a, .10 * rng.uniform(.5, 1), rng.uniform(-.9, .9))
    if i % 3 == 0:
        put(sweep(.25, 3200, 900) * np.hanning(int(.25 * SR)), A_('army1') + a, .035, ((-.9, .9), (.9, -.9))[i % 2])
soles('army1', .14, .10), soles('army2', .10, .07), soles('army3', .10, .05)
for i in range(44):                                                # the squad fires: short bursts from four places
    a, p = 89 * rng.random(), (-.75, .7, -.95, .95)[i % 4]
    for j in range(3):
        put(filt(noise(.06), 700, 5200) * shape(.06, .001, .010), A_('army3') + a + 1.6 * j, .055 * rng.uniform(.6, 1), p)
for k_, (t_, p) in enumerate(((20, -.35), (42, .4), (66, 0))):     # three grenades: a whistle, the bat, far away a boom
    put(sweep(.95, 1500, 700) * np.linspace(.1, 1, int(.95 * SR)) ** 2, A_('army3', t_ - 23), .07, (p * 2, p))
    put(whoosh(.30, 400, 2600, .85, .5), A_('army3', t_ - 6), .30, (-p, p))
    put(verb(thud(.45, 120, 1.4, 1.4), .8, .25), A_('army3', t_), .62, p), put(verb(metal(700 + 90 * k_, 1.2), 1.4, .45), A_('army3', t_), .20, p)
    put(sweep(.7, 800, 2400) * np.linspace(1, .05, int(.7 * SR)), A_('army3', t_ + 1), .07, (p, p * 2))
    put(verb(boom(2.0, 40, 1.6), 2.2, .5), A_('army3', t_ + 17), .42, p * 1.8), put(crackle(1.2, 500, 5000, 80), A_('army3', t_ + 18), .09, p * 1.8)
crowdroar(1.2, .10, A_('army3', 72))
for i in range(4):
    put(verb(thud(.3, 95, 1, 1.1), .5, .2), A_('army2', 15 + 2 * (i % 3)), .14, (-.6, .6, -.9, .9)[i])      # they throw themselves down
put(sweep(38 / FPS, 1900, 620, 1.0) * np.linspace(.2, 1, int(38 / FPS * SR)) ** 1.5, A_('army2'), .13, (.6, 0))             # it whistles down
put(whoosh(.35, 300, 2200, .9, .5), A_('army2', 30), .32)
put(verb(thud(.7, 88, 1.6, 1.6), 1.1, .25), A_('army2', 38), .78), put(verb(metal(620, 1.6), 1.8, .5), A_('army2', 38), .28), put(filt(noise(.4), 300, 1800) * np.hanning(int(.4 * SR)), A_('army2', 39), .10)
put(sweep(.9, 700, 2600) * np.linspace(1, .1, int(.9 * SR)), A_('army2', 39), .10, (0, -.6)), put(whoosh(.9, 2400, 500, .2, .6), A_('army2', 39), .24, (0, -.7))
put(verb(boom(2.4, 36, 1.7), 2.6, .6), A_('army2', 58), .56), put(crackle(1.8, 900, 7000, 90), A_('army2', 62), .12)
crowdroar(2.0, .13, A_('army2', 62)), gift('army2', 78, 97)
# ---------------------------------------------------------------- Skyhop
amb('hop', 213, wind_(420, 900), .12)
for i in range(9):                                                 # he lands at .0 of every jump, the block throws him at .18
    a = A_('hop', 16.6 * i)
    put(thud(.18, 150, .9, .8), a, .20), put(verb(sweep(.14, 420, 300) * np.hanning(int(.14 * SR)), .5, .25), a, .06)
    if i < 8:
        put(sweep(.24, 260 * 2 ** (i / 8), 680 * 2 ** (i / 8)) * np.hanning(int(.24 * SR)), a + 3.0, .13)
        for j in range(1 + (i % 3 == 0)):                             # the turn itself: cloth through the air
            put(whoosh(.36, 420, 1900, .55, .5), a + 6 + 4.5 * j, .17, ((-.5, .5), (.5, -.5))[(i + j) % 2])
        put(verb(ping(1568 * 2 ** (i / 12), .3, 2.0, .8), 1.0, .5), a + 10, .05)
for f in (24, 57, 90, 122):
    put(verb(sweep(.16, 900, 1300) * np.hanning(int(.16 * SR)), .6, .3), A_('hop', f), .07)
put(sweep(.25, 320, 760) * np.hanning(int(.25 * SR)), A_('hop2', 7), .12), put(thud(.2, 160, .8, .5), A_('hop2', 21), .18)
for f in (25, 34, 43):                                             # the mother bounces and the whole block rings
    put(verb(thud(.5, 64, 1.1, .5), .9, .3), A_('hop2', f), .26), put(sweep(.16, 300, 520) * np.hanning(int(.16 * SR)), A_('hop2', f - 9), .06)
for i in range(4):
    put(verb(sweep(.14, 950, 1450) * np.hanning(int(.14 * SR)), .6, .3), A_('hop2', 23 + 9 * i), .06, .2)
put(verb(sweep(.5, 210, 290) * np.hanning(int(.5 * SR)), .8, .3), A_('hop2', 32), .10, .4), gift('hop2', 44, 66)
for f in (33, 42, 51, 60, 77):
    put(thud(.16, 150, .8, .7), A_('hop2', f), .12, -.2)
put(sweep(.25, 380, 900) * np.hanning(int(.25 * SR)), A_('hop2', 65), .13, -.2)
# ---------------------------------------------------------------- A Hundred Blades
amb('sam1', 437, wind_(300, 700), .15)
soles('sam1', .12, .05, kind='earth'), soles('sam3', .07, .08, kind='earth')
for i in range(22):
    step((A_('sam1', 4 + 2.9 * i), .05 + .03 * rng.random(), rng.uniform(-.7, .7)), True)
put(verb(filt(noise(1.0), 3200, 11000) * np.linspace(0, 1, int(1.0 * SR)) ** 1.5 * np.minimum(1, np.linspace(30, 0, int(1.0 * SR))), 1.2, .4), A_('sam2', 8), .13)
put(verb(ping(2637, 1.6, 1.41, .5), 2.0, .6), A_('sam2', 31), .14)
soles('sam4', .07, .11, kind='earth'), soles('sam5', .12, .07, kind='earth')


def steel(f, g=.3, p=0, f0=1240, long=1.3):
    """Two blades meet: a crack, a ring, a spray."""
    put(verb(filt(noise(.14), 2400, 12000) * shape(.14, .0005, .02), .8, .35), f, g, p)
    for q, k, d in ((f0, .42, long), (f0 * 1.53, .25, long * .7)):
        put(verb(metal(q, d), 1.6, .45), f, g * k, p)
    put(thud(.2, 130, 1, 1), f, g * .6, p)


cut_ = lambda f, g=.2, p=(-.5, .5): put(whoosh(.24, 700, 4200, .8, .45), f - 4, g, p)
for i, f in enumerate((11, 23, 30, 40)):
    cut_(A_('sam4', f), .22, ((-.6, .2), (.6, -.2))[i % 2]), steel(A_('sam4', f), .34, (-.15, .15)[i % 2], (1180, 1320, 1240, 980)[i])
put(verb(filt(noise(.55), 2600, 9000) * (.5 + .5 * np.sin(2 * np.pi * 38 * tt(.55))) * np.hanning(int(.55 * SR)), .8, .3), A_('sam4', 41), .12)      # blade grinds on blade
cut_(A_('sam4', 58), .24), put(whoosh(.5, 300, 1500, .6, .6), A_('sam4', 62), .22), put(thud(.45, 74, 1.2, 1.1), A_('sam4', 77), .38)
cut_(A_('sam4', 82), .36), put(verb(filt(noise(.5), 2600, 12000) * shape(.5, .002, .07), 2.0, .6), A_('sam4', 82), .24), put(verb(boom(1.8, 40, 1.2), 1.6, .4), A_('sam4', 82), .36)
for i in range(18):
    put(ping(rng.choice([1046, 1318, 1568, 2093]), .2, 2.76, 1.1), A_('sam4', 84) + rng.gamma(2, 5), .035, rng.uniform(-.7, .7))
cut_(A_('sam5', 10), .22), steel(A_('sam5', 10), .28, .2, 1100), cut_(A_('sam5', 18), .26, (.5, -.5))
for f, p in ((28, .35), (59, -.35)):                                 # bonk
    put(whoosh(.24, 500, 2200, .85, .5), A_('sam5', f - 5), .28), put(verb(thud(.4, 125, 1.5, 1.2), .7, .25), A_('sam5', f), .60, p), put(verb(ping(392, .7, 2.0, 1.2), 1.0, .4), A_('sam5', f), .16, p)
put(whoosh(.55, 350, 1900, .5, .6), A_('sam5', 41), .28, (-.4, .5)), put(thud(.3, 84, 1, .9), A_('sam5', 53), .26), put(thud(.5, 66, 1.2, 1.1), A_('sam5', 43), .22, .5)
put(thud(.2, 110, .7, .9), A_('sam5', 77), .12)                      # back to back
for i in range(7):
    put(verb(metal(900 + 70 * i, .3), .7, .4), A_('sam5', 93 + 1.3 * i), .035, -.9 + .3 * i)
cut_(A_('sam5', 104), .24)
put(whoosh(.5, 400, 3800, .85, .5), A_('sam3', 13), .36, (-.7, .5))
put(verb(filt(noise(.5), 2600, 12000) * shape(.5, .002, .07), 2.2, .6), A_('sam3', 23), .30), put(verb(metal(1240, 1.6), 2.4, .7), A_('sam3', 24), .10), put(verb(boom(2.6, 34, 1.3), 2.2, .5), A_('sam3', 24), .50), put(filt(noise(.25), 800, 4000) * np.hanning(int(.25 * SR)), A_('sam3', 26), .05)
put(whoosh(1.4, 300, 1500, .35, .8), A_('sam3', 27), .30, (-.8, .9))
for i in range(26):                                                # petals
    put(filt(noise(.12), 2500, 8000) * np.hanning(int(.12 * SR)), A_('sam3', 30) + rng.uniform(0, 40), .030, rng.uniform(-.9, .9))
put(filt(noise(.3), 500, 2500) * np.hanning(int(.3 * SR)), A_('sam3', 69), .05, .3), put(filt(noise(.3), 500, 2500) * np.hanning(int(.3 * SR)), A_('sam3', 75), .05, -.3), chirp(A_('sam3', 80), .06, -.2, 1100), gift('sam3', 84, 104)
# ---------------------------------------------------------------- Temple Rush
amb('temple1', 181, lambda d: filt(noise(d), 2200, 5200, 1) * (.6 + .4 * np.sin(2 * np.pi * 5.1 * tt(d))) * .4 + filt(noise(d), 200, 700, 1), .11)
t = tt(109 / FPS)
k = t / t[-1]
put(filt(noise(109 / FPS), None, 190) * (.35 + .65 * k) * (.7 + .3 * np.sin(2 * np.pi * 1.22 * t)), A_('temple1'), .44), put(crackle(109 / FPS, 90, 900, 50) * (.4 + .6 * k), A_('temple1'), .16)
for i in range(6):
    put(verb(thud(1.0, 40, 1.5, .8), 1.3, .3), A_('temple1', 3 + 15 * i), .30 + .04 * i)
soles('temple1', .14, .10)
put(whoosh(.35, 400, 1700, .5, .5), A_('temple1', 44), .14), put(thud(.25, 90, 1, .9), A_('temple1', 57), .22)          # over the column
put(verb(thud(.8, 60, 1.6, 1.6), 1.2, .3), A_('temple1', 67), .55), put(crackle(.9, 150, 3000, 120), A_('temple1', 67), .22)      # and the stone through it
t = tt(.9)
put(verb(filt(np.tanh(4 * np.sin(2 * np.pi * np.cumsum(95 + 40 * np.sin(6 * t)) / SR)) * (.6 + .4 * np.sin(2 * np.pi * 31 * t)), 120, 1500) * np.hanning(len(t)) ** .7, 1.2, .3), A_('temple1', 44), .22, .5)     # the jaguar
put(verb(thud(1.2, 36, 1.9, 1.6), 1.8, .4), A_('temple2', 20), .82), put(verb(metal(240, 1.8), 1.8, .5), A_('temple2', 20), .22), put(filt(noise(.5), 500, 3000) * np.hanning(int(.5 * SR)), A_('temple2', 3), .12)      # he skids round
chirp(A_('temple2', 47), .09, 0, 1050), put(verb(ping(1800, .3, 2.7, 1.0), .8, .4), A_('temple2', 52), .16)            # peck
put(crackle(.8, 200, 3600, 130), A_('temple2', 53), .20), put(verb(thud(1.0, 48, 1.5, 1.2), 1.5, .4), A_('temple2', 68), .45)      # it breaks in two and falls apart
for i in range(16):
    put(verb(ping(rng.choice([1568, 1976, 2349, 2637, 3136]), .5, 2.3, .8), 1.4, .5), A_('temple2', 56 + 1.4 * i), .035, rng.uniform(-.8, .8))
put(filt(noise(1.3), 70, 900) * np.exp(-tt(1.3) / .38) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 17 * tt(1.3)))), A_('temple2', 21), .30)
for i in range(14):
    put(filt(noise(.06), 300, 2400) * shape(.06, .001, .015), A_('temple2', 26) + rng.gamma(2, 7), .07, rng.uniform(-.7, .7))
gift('temple2', 66, 86)
# ---------------------------------------------------------------- Arena of Embers
amb('ember1', 201, fire_, .18)
for f in (14, 36, 58, 78):
    put(verb(boom(1.7, 33, 1.7), 1.7, .4), A_('ember1', f), .66), put(crackle(.7, 100, 1500, 90), A_('ember1', f + 1), .16)


def growl(d, f0, f1, g, f, p=0):
    t = tt(d)
    x = np.tanh(3.5 * np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * t / d + 6 * np.sin(2 * np.pi * 5 * t)) / SR) * (.7 + .3 * np.sin(2 * np.pi * 24 * t)))
    put(verb(filt(x, 60, 520) + .7 * filt(x, 500, 1100), 1.8, .5) * 1.0, f, g, p)


growl(1.3, 74, 52, .34, A_('ember1', 20)), growl(1.1, 82, 60, .30, A_('ember1', 62))
soles('ember1', .12, .12)
for w_, l_, L_ in CONTACT.get('ember1', []):                       # the knight's plates
    if w_ != 'pepe':
        for f, x, y in L_:
            put(verb(metal(900 + 9 * f, .14), .4, .2), A_('ember1', f), .03, .5)
put(thud(.4, 74, 1.1, .9), A_('ember1', 5), .30)
for f in (4, 13, 22, 30):
    put(verb(metal(520 + 6 * f, .5), .9, .3), A_('ember2', f), .10), put(filt(np.sign(sweep(.2, 110, 150)) * np.hanning(int(.2 * SR)), 250, 1500), A_('ember2', f), .10)
put(verb(sweep(.14, 300, 1300) * np.linspace(1, .2, int(.14 * SR)), .8, .3), A_('ember2', 34), .34), put(verb(metal(1180, 1.7), 1.8, .5), A_('ember2', 34), .18), put(filt(noise(.2), 900, 4000) * shape(.2, .002, .05), A_('ember2', 34), .08)
for f in (38, 45, 51):                                             # the sword carries him round
    put(whoosh(.34, 380, 1300, .5, .6), A_('ember2', f - 4), .22, (-.7, .7))
for i in range(6):
    put(whoosh(.14, 900, 2200, .5, .5), A_('ember2', 50 + 2.6 * i), .09, -.1 * i)
put(verb(metal(700, .9), 1.2, .4), A_('ember2', 66), .22, -.6), put(thud(.3, 120, 1, 1), A_('ember2', 66), .16, -.6), growl(1.5, 92, 120, .16, A_('ember2', 64)), put(verb(boom(1.0, 42, 1.0), 1.2, .3), A_('ember2', 48), .26)
for f in (72, 88):                                                # it jumps for joy
    put(verb(boom(1.7, 33, 1.7), 1.7, .4), A_('ember2', f), .62), put(crackle(.7, 100, 1500, 90), A_('ember2', f + 1), .15)
put(whoosh(.4, 420, 1900, .55, .5), A_('ember2', 91), .18), put(verb(metal(1180, .9), 1.2, .5), A_('ember2', 102), .10, .3), crowdroar(1.0, .06, A_('ember2', 98))
gift('ember2', 78, 104)
# ---------------------------------------------------------------- home
amb('door3', 544, lambda d: filt(noise(d), 180, 800, 1), .055)
for i in range(9):
    a = A_('door3', 8 + 6.5 * i)
    put(whoosh(.55, 900, 3600, .8, .5), a, .09, (-.5, .5)[i % 2]), put(verb(thud(.3, 150, .8, .6), 1.1, .3), a + 13, .15, (-.4, .4)[i % 2])
# ending.py: every sound sits on a contact the motion layer printed
for f in (3, 10, 17, 24, 29, 34, 39, 46):
    step((A_('alone', f), .10 if f < 24 else .06, 0))
put(filt(noise(.5), 200, 1200) * np.hanning(int(.5 * SR)) ** 2, A_('alone', 52), .09), put(thud(.25, 90, .8, .5), A_('alone', 62), .14)      # cloth, and he sits
chirp(A_('alone', 62), .05, .15, 860), put(thud(.08, 320, .5, .8), A_('alone', 74), .05), chirp(A_('alone', 79), .05, .15, 900), chirp(A_('alone', 92), .10, .15, 1150)
put(verb(whoosh(1.4, 300, 2400, .8, .8), 1.4, .4), A_('alone', 78), .20)
for i, (f, p) in enumerate(((2, .3), (0, -.5), (-5, -.2), (16, 0), (10, -.9), (20, .9), (28, .6))):
    portal(A_('lineup', f + 4), .15), put(verb(boom(1.1, 50 + 4 * i, 1.0), 1.4, .4), A_('lineup', f + 4), .20, p)
for f in (1, 4, 7, 10, 13, 16, 18, 21, 24, 27, 30, 33, 37, 44):
    step((A_('lineup', f), .05 + .0016 * f, -.2))                     # she runs up
for f in (4, 13, 25, 34, 46, 57, 61):
    step((A_('lineup', f), .05, .1))
for f in (13, 26, 39, 52, 65, 78):
    step((A_('lineup', f), .08, .3), True)
for f in (20, 35, 50, 65, 80, 92):
    step((A_('lineup', f), .07, .4)), put(verb(metal(900 + 7 * f, .16), .4, .2), A_('lineup', f), .025, .4)
for f in (47, 55, 64, 72, 80, 89, 99):
    step((A_('lineup', f), .06, -.5))
for f in (46, 64, 82, 99):
    put(verb(boom(.8, 44, 1.2), 1.2, .3), A_('lineup', f), .20, -.1)   # the giant
put(filt(noise(.09), 500, 2600) * shape(.09, .002, .02), A_('lineup', 59), .20), put(whoosh(.5, 400, 2400, .7, .5), A_('lineup', 64), .10), chirp(A_('lineup', 72), .07, .2, 1100)
growl(1.0, 100, 135, .14, A_('lineup', 98)), crowdroar(1.6, .06, A_('lineup', 84)), crowdroar(1.9, .09, A_('lineup', 114))
put(whoosh(.35, 300, 1500, .9, .5), A_('lineup', 104), .26), put(verb(boom(1.6, 40, 1.5), 1.5, .35), A_('lineup', 110), .55), put(verb(metal(300, 1.5), 1.6, .5), A_('lineup', 110), .20), put(crackle(.6, 200, 3000, 100), A_('lineup', 111), .12)      # he plants the fork
t = tt(66 / FPS)
k = t / t[-1]
put(np.stack([moving(noise(66 / FPS), 500, 5200, .5), moving(noise(66 / FPS), 540, 5600, .5)], 1) * (k ** 1.6)[:, None], A_('relay'), .26)
for i in range(60):
    put(ping(523 * 2 ** (rng.choice([0, 2, 4, 7, 9, 12, 14, 16]) / 12), .25, 2.0, .8), A_('relay') + 62 * rng.random() ** .7, .035, rng.uniform(-.9, .9))
put(verb(boom(2.6, 42, 1.4), 2.2, .4), A_('relay', 66), .62), put(verb(ping(1046, 2.0, 2.0, .8), 2.4, .7), A_('relay', 66), .16)
crowdroar(2.0, .13, A_('relay', 70))
for i in range(14):
    put(thud(.16, 120, .8, .8), A_('relay', 76 + 2.0 * i), .05 + .03 * rng.random(), rng.uniform(-.7, .7))
soles('thanks', .09, .09)
for i in range(4):                                                 # the handshake: cloth, no jumping (the user's note)
    put(filt(noise(.18), 500, 2200) * np.hanning(int(.18 * SR)), A_('thanks', 35 + 8.6 * i), .06)
put(filt(noise(.09), 500, 2600) * shape(.09, .002, .02), A_('thanks', 29), .20)
for f in (16, 52, 76, 90):                                         # the peace signs
    put(verb(ping(1568, .3, 2.0, .7), 1.0, .4), A_('thanks', f + 6), .05, rng.uniform(-.5, .5))
crowdroar(5.0, .07, A_('thanks', 4)), crowdroar(2.0, .09, A_('thanks', 90)), chirp(A_('thanks', 112), .08, .1, 1150)
portal(A_('home2', 8), .26), crowdroar(3.4, .08, A_('home2', 10)), chirp(A_('home2', 30), .08, .1, 1150)
for f in (46, 50, 56, 63, 72, 80, 84):
    step((A_('home2', f), .14 if f > 58 else .07, 0))
put(whoosh(.5, 400, 3200, .5, .6), A_('home2', 84), .22), portal(A_('home2', 94), .24, True), put(whoosh(.9, 300, 6500, .85, .8), A_('home2', 90), .34), put(verb(boom(1.5, 48, 1.3), 1.6, .4), A_('home2', 94), .46)      # through: the gate splashes
for i in range(26):
    put(ping(rng.choice([1046, 1318, 1568, 2093, 2637]), .22, 2.76, 1.1), A_('home2', 94) + rng.gamma(2, 3), .05, rng.uniform(-.8, .8))
# ---------------------------------------------------------------- the page turns of edit.py: three panels slap down
import edit
for s in edit.WIPE:
    for i, p in enumerate((-.6, 0, .6)):
        put(whoosh(.16, 500, 2600, .7, .5), A_(s, .6 + .9 * i), .08, p), put(thud(.16, 170, .9, 1.1), A_(s, 3.4 + .9 * i), .10, p)
for s in edit.NAMES:
    put(whoosh(.2, 900, 3000, .6, .5), A_(s, 9), .05, -.5), put(thud(.12, 260, .6, .9), A_(s, 13), .05, -.5)
# ---------------------------------------------------------------- the dark room
d = 177 / FPS + TAIL
e = np.interp(tt(d) * FPS, [0, 24, 177, 177 + TAIL * FPS], [0, 1, 1, .4])
h = (.5 * np.sin(2 * np.pi * 120 * tt(d)) + .25 * np.sin(2 * np.pi * 240.3 * tt(d)) + 2.0 * filt(noise(d), 90, 620, 1)) * e
k = int(S['home'] / FPS * SR)
n = min(len(h), N - k)
out['bed'][k:k + n] += (h[:n] * .016)[:, None] + np.stack([filt(noise(d), None, 190), filt(noise(d), None, 190)], 1)[:n] * .07 * e[:n, None]
for i in range(6):
    c = filt(noise(.03), 1800, 5200) * np.exp(-tt(.03) / .004)
    put(verb(c, .35, .5)[:int(.4 * SR)], A_('home', 30 + 24 * i), .026 if i % 2 else .020, 0, 'bed')
put(verb(filt(cluck(1100), 500, 3600), .5, .35), A_('home', 120), .05), put(verb(filt(cluck(1200), 500, 3600), .5, .35), A_('home', 125), .05)
# ---------------------------------------------------------------- the score; it steps back a little under the big blows
sc, r = sf.read(os.environ.get('SCORE', '/dev/shm/score.wav'))
assert r == SR
sc = filt(sc, 28, None, 2)
sc = sc + .12 * filt(sc, 2500, None, 1)
m = min(len(sc), N)
fxe = np.abs(out['fx'][:m]).max(1)
from scipy.ndimage import uniform_filter1d
lv = 20 * np.log10(np.sqrt(uniform_filter1d((sc ** 2).mean(1), int(2.4 * SR)) + 1e-12) + 1e-9)          # a slow hand on the fader: quiet places come up, so the music never seems to leave
lift = uniform_filter1d(np.clip(.55 * (-18 - lv), -2, 9) * (lv > -60), int(1.2 * SR))
e_ = np.interp(np.arange(len(lift)) / SR * FPS, [0, S['alone'] - 10, S['alone'] + 10, S['lineup'] - 20, S['lineup'] + 10, S['home'], S['home'] + 40], [1, 1, .6, .6, 1, 1, .7])      # he sits alone, and the dark room: these stay small
sc = sc * (10 ** (lift * e_ / 20))[:, None]
fxe = uniform_filter1d(fxe, int(.12 * SR))
duck = 1 / (1 + 1.1 * fxe)
out["song"][:m] += sc[:m] * 1.06 * duck[:m, None]
