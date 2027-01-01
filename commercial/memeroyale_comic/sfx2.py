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
# ---------------------------------------------------------------- the gate
feet('door1', 3, 62, 11.6 * .8, .12)
put(verb(thud(.6, 50, .8, .2), 1.5, .4), A_('door1', 30), .10)
feet('door2', 60, 62, 9, .05)
for f in (26, 34, 42):
    put(verb(thud(.3, 120, .8, .9), 1.2, .5), A_('door2', f), .20)          # he knocks
put(verb(sweep(.5, 180, 90) * np.linspace(1, 0, int(.5 * SR)) ** 2, 1.2, .5), A_('door2', 52), .07)
for i in range(6):
    f0 = rng.uniform(2600, 3800)
    put(verb(np.concatenate([sweep(.06, f0, f0 * 1.3) * np.hanning(int(.06 * SR)), np.zeros(1500), sweep(.06, f0 * 1.1, f0 * 1.4) * np.hanning(int(.06 * SR))]), 1.4, .6), A_('door2', 78 + 5 * i), .03 + .004 * i, .6)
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
    portal(A_(d_, 2), .20, True), feet(d_, 4, j + 2, 5.5, .15), portal(A_(d_, 22), .18), put(whoosh(.8, 400, 5200, .9, .7), A_(d_, 26), .34)
# ---------------------------------------------------------------- the desert
amb('race1', 213, wind_(260, 800), .13)


def motor(d, f0, f1, k=1.0):
    t = tt(d)
    p = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * t / d) / SR
    return filt(np.tanh(2.4 * (np.sin(p) + .6 * np.sin(2 * p + .4) + .4 * np.sin(.5 * p) + .25 * noise(d)[:len(p)] * (np.sin(p) > 0)) * k), 50, 1700)


put(motor(.85, 95, 150), A_('race1', -2), .26), put(motor(1.5, 170, 120), A_('race1', 18), .15)
put(filt(noise(1.1), 200, 2600) * shape(1.1, .01, .25), A_('race1', 13), .30), put(whoosh(1.5, 1200, 300, .4, .7), A_('race1', 18), .28, (-.3, .5))
for i in range(44):
    a = rng.uniform(0, 117)
    put(verb(cluck(rng.uniform(520, 880)), .6, .25), A_('race1') + a, .05 + .04 * rng.random(), rng.uniform(-.9, .9))
for i in range(13):                                                # the big one's feet
    put(thud(.3, 74, 1.1, .7), A_('chick', 2.5 + 5.7 * i), .22)
for f in (4, 40):
    put(verb(cluck(260), .9, .4), A_('chick', f), .17)
put(motor(2.8, 70, 84), A_('chick'), .07, .5)
for i in range(9):
    put(verb(cluck(rng.uniform(560, 800)), .6, .25), A_('chick2') + rng.uniform(0, 90), .04, rng.uniform(-.9, .9))
chirp(A_('chick2', 10), .09, -.3), put(whoosh(.5, 500, 1700, .5, .5), A_('chick2', 25), .10), put(thud(.15, 240, .6, .5), A_('chick2', 38), .10), chirp(A_('chick2', 41), .11, 0, 1150), style(A_('chick2', 38), .07)
gift('chick2', 58, 82)
# ---------------------------------------------------------------- Meme Race
amb('race2', 84, wind_(500, 1100), .14)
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


crowdroar(1.9, .17, A_('race2', 60)), put(whoosh(.8, 500, 5000, .7, .6), A_('race2', 66), .30)
for i in range(18):
    put(filt(noise(.05), 900, 5000) * shape(.05, .002, .012), A_('race2', 68) + rng.uniform(0, 16), .06, rng.uniform(-.9, .9))
# ---------------------------------------------------------------- War City
amb('army1', 160, fire_, .17)
for f, p in ((8, -.6), (20, .6), (33, -.5), (44, .1)):
    put(verb(boom(1.7, 42, 1.6), 1.6, .3), A_('army1', f), .56, p), put(crackle(1.0, 200, 2600, 90), A_('army1', f + 3), .15, p), put(filt(noise(.5), 300, 5000) * shape(.5, .002, .08), A_('army1', f), .30, p)
for i in range(30):
    a = rng.uniform(0, 76)
    put(filt(noise(.07), 900, 5200) * shape(.07, .001, .012), A_('army1') + a, .10 * rng.uniform(.5, 1), rng.uniform(-.9, .9))
    if i % 3 == 0:
        put(sweep(.25, 3200, 900) * np.hanning(int(.25 * SR)), A_('army1') + a, .035, ((-.9, .9), (.9, -.9))[i % 2])
feet('army1', 0, 56, 5.9, .13), feet('army1', 2, 56, 4.4, .09, (.5, -.5), True)
put(sweep(38 / FPS, 1900, 620, 1.0) * np.linspace(.2, 1, int(38 / FPS * SR)) ** 1.5, A_('army2'), .13, (.6, 0))             # it whistles down
put(whoosh(.35, 300, 2200, .9, .5), A_('army2', 30), .32)
put(verb(thud(.7, 88, 1.6, 1.6), 1.1, .25), A_('army2', 38), .78), put(verb(metal(620, 1.6), 1.8, .5), A_('army2', 38), .28), style(A_('army2', 38), .12)
put(sweep(.9, 700, 2600) * np.linspace(1, .1, int(.9 * SR)), A_('army2', 39), .10, (0, -.6)), put(whoosh(.9, 2400, 500, .2, .6), A_('army2', 39), .24, (0, -.7))
put(verb(boom(2.4, 36, 1.7), 2.6, .6), A_('army2', 58), .56), put(crackle(1.8, 900, 7000, 90), A_('army2', 62), .12)
crowdroar(2.0, .13, A_('army2', 62)), gift('army2', 78, 97)
# ---------------------------------------------------------------- Skyhop
amb('hop', 169, wind_(420, 900), .12)
for i in range(12):
    a = A_('hop', 7.4 * i + 1.4)
    put(sweep(.20, 260 * 2 ** (i / 12), 620 * 2 ** (i / 12)) * np.hanning(int(.20 * SR)), a, .11), put(thud(.14, 180, .8, .6), a + 5.6, .12)
for f in (20, 50, 74):
    put(verb(sweep(.16, 900, 1300) * np.hanning(int(.16 * SR)), .6, .3), A_('hop', f), .07)
put(sweep(.25, 320, 760) * np.hanning(int(.25 * SR)), A_('hop2', 8), .12), put(thud(.2, 160, .8, .5), A_('hop2', 22), .18)
for i in range(4):
    put(verb(sweep(.14, 950, 1450) * np.hanning(int(.14 * SR)), .6, .3), A_('hop2', 27 + 9.5 * i), .06, .2)
put(verb(sweep(.5, 210, 290) * np.hanning(int(.5 * SR)), .8, .3), A_('hop2', 32), .10, .4), gift('hop2', 44, 66)
# ---------------------------------------------------------------- A Hundred Blades
amb('sam1', 215, wind_(300, 700), .15)
feet('sam1', 0, 30, 5.8, .10)
for i in range(22):
    step((A_('sam1', 4 + 2.9 * i), .05 + .03 * rng.random(), rng.uniform(-.7, .7)), True)
put(verb(filt(noise(1.0), 3200, 11000) * np.linspace(0, 1, int(1.0 * SR)) ** 1.5 * np.minimum(1, np.linspace(30, 0, int(1.0 * SR))), 1.2, .4), A_('sam2', 8), .13)
put(verb(ping(2637, 1.6, 1.41, .5), 2.0, .6), A_('sam2', 31), .14)
put(whoosh(.5, 400, 3800, .85, .5), A_('sam3', 13), .36, (-.7, .5))
put(verb(filt(noise(.5), 2600, 12000) * shape(.5, .002, .07), 2.2, .6), A_('sam3', 23), .30), put(verb(metal(1240, 1.6), 2.4, .7), A_('sam3', 24), .10), put(verb(boom(2.6, 34, 1.3), 2.2, .5), A_('sam3', 24), .50), style(A_('sam3', 26), .08)
put(whoosh(1.4, 300, 1500, .35, .8), A_('sam3', 27), .30, (-.8, .9))
for i in range(26):                                                # petals
    put(filt(noise(.12), 2500, 8000) * np.hanning(int(.12 * SR)), A_('sam3', 30) + rng.uniform(0, 40), .030, rng.uniform(-.9, .9))
put(filt(noise(.3), 500, 2500) * np.hanning(int(.3 * SR)), A_('sam3', 67), .05, .3), put(filt(noise(.3), 500, 2500) * np.hanning(int(.3 * SR)), A_('sam3', 71), .05, -.3), gift('sam3', 84, 104)
# ---------------------------------------------------------------- Temple Rush
amb('temple1', 181, lambda d: filt(noise(d), 2200, 5200, 1) * (.6 + .4 * np.sin(2 * np.pi * 5.1 * tt(d))) * .4 + filt(noise(d), 200, 700, 1), .11)
t = tt(109 / FPS)
k = t / t[-1]
put(filt(noise(109 / FPS), None, 190) * (.35 + .65 * k) * (.7 + .3 * np.sin(2 * np.pi * 1.22 * t)), A_('temple1'), .44), put(crackle(109 / FPS, 90, 900, 50) * (.4 + .6 * k), A_('temple1'), .16)
for i in range(5):
    put(verb(thud(1.0, 40, 1.5, .8), 1.3, .3), A_('temple1', 2 + 19.6 * i), .34 + .05 * i)
feet('temple1', 0, 89, 5.5, .14), feet('temple1', 2, 89, 6.0, .08, (-.5, -.5))
t = tt(.9)
put(verb(filt(np.tanh(4 * np.sin(2 * np.pi * np.cumsum(95 + 40 * np.sin(6 * t)) / SR)) * (.6 + .4 * np.sin(2 * np.pi * 31 * t)), 120, 1500) * np.hanning(len(t)) ** .7, 1.2, .3), A_('temple1', 44), .22, .5)     # the jaguar
put(verb(thud(1.2, 36, 1.9, 1.6), 1.8, .4), A_('temple2', 20), .82), put(verb(metal(240, 1.8), 1.8, .5), A_('temple2', 20), .22), style(A_('temple2', 20), .10)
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
for i in range(15):
    f = A_('ember1', 3 + 5.2 * i)
    put(filt(noise(.06), 1400, 6000) * shape(.06, .001, .014), f, .07, .5)
for f in (3, 12, 20, 29):
    put(verb(metal(520 + 6 * f, .5), .9, .3), A_('ember2', f), .10), put(filt(np.sign(sweep(.2, 110, 150)) * np.hanning(int(.2 * SR)), 250, 1500), A_('ember2', f), .10)
put(verb(sweep(.14, 300, 1300) * np.linspace(1, .2, int(.14 * SR)), .8, .3), A_('ember2', 34), .34), put(verb(metal(1180, 1.7), 1.8, .5), A_('ember2', 34), .18), style(A_('ember2', 34), .10)
for i in range(6):
    put(whoosh(.14, 900, 2200, .5, .5), A_('ember2', 36 + 2.9 * i), .09, -.1 * i)
put(verb(metal(700, .9), 1.2, .4), A_('ember2', 54), .16, -.6), growl(1.5, 92, 120, .16, A_('ember2', 64)), put(verb(boom(1.0, 42, 1.0), 1.2, .3), A_('ember2', 48), .26)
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
growl(1.0, 100, 135, .12, A_('lineup', 100)), crowdroar(1.6, .06, A_('lineup', 84))
t = tt(66 / FPS)
k = t / t[-1]
put(np.stack([moving(noise(66 / FPS), 500, 5200, .5), moving(noise(66 / FPS), 540, 5600, .5)], 1) * (k ** 1.6)[:, None], A_('relay'), .26)
for i in range(60):
    put(ping(523 * 2 ** (rng.choice([0, 2, 4, 7, 9, 12, 14, 16]) / 12), .25, 2.0, .8), A_('relay') + 62 * rng.random() ** .7, .035, rng.uniform(-.9, .9))
put(verb(boom(2.6, 42, 1.4), 2.2, .4), A_('relay', 66), .62), put(verb(ping(1046, 2.0, 2.0, .8), 2.4, .7), A_('relay', 66), .16)
crowdroar(2.0, .13, A_('relay', 70))
for i in range(14):
    put(thud(.16, 120, .8, .8), A_('relay', 76 + 2.0 * i), .05 + .03 * rng.random(), rng.uniform(-.7, .7))
portal(A_('home2', 8), .26), crowdroar(3.4, .08, A_('home2', 10)), chirp(A_('home2', 30), .08, .1, 1150)
for f in (46, 50, 56, 60, 63, 67, 71, 75, 80, 83):
    step((A_('home2', f), .12 if f > 58 else .07, 0))
put(whoosh(.5, 400, 3200, .5, .6), A_('home2', 84), .22), portal(A_('home2', 99), .24, True), put(whoosh(1.0, 300, 6500, .85, .8), A_('home2', 92), .34)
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
