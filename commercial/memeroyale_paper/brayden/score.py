# Scenes 2-9: sounds and score, run inside mix.py (its helpers and buses). No hi-hats. The acting itself supplies steps and landings.
import importlib
X = importlib.import_module('scene' + SC)
A_, Z_, W_ = X.A, X.Z, X.W
amb = lambda x, t, a, p=0: put(fx, x, t, a, p)
for a, kind, x, k in X.noises():
    if a < END - .3:
        amb(thud(.10, 135 if kind == 'step' else 95), a, .085 * k if kind == 'step' else min(.16, .5 * k), float(np.clip(x / 8, -.5, .5)))
        amb(sm(band(.045, 900, 5000), .002, .035), a, .020 * k if kind == 'step' else .035)
room = lambda a, z, v=.007: amb(sm(band(z - a, 90, 420) + .4 * np.sin(2 * np.pi * 120 * T(z - a)), .05, .05), a, v)
street = lambda a, z, v=.020: amb(sm(band(z - a, 60, 700), .1, .1), a, v)
swish = lambda t, v=.07: amb(sm(band(.16, 700, 7000)), t, v)
gasp = lambda t, v=.10: amb(sm(crowd(.75, 2.2) * np.linspace(.2, 1, int(.75 * SR)) ** 2, .15, .12), t, v)
beep = lambda: ring(.16, (1046,), 5)
WALTZ, HAPPY = ('Am', 'Dm', 'E', 'Am'), ('C', 'F', 'C', 'G')
pizz = lambda p, o=55, v=60: (45, 96, comp(p, 1, o, .3, v))
low = lambda p, v=80: (32, 100, bass(p, 36, v))
tail = lambda t, notes=(60, 59, 58, 57), prog=70, g_=-28: cue(f'tail{int(t * 10)}', t, min(END, t + 1.7), 150, [(prog, 100, lambda b, n: [(0, .8 if b < 3 else 1.6, notes[b], 88)] if b < 4 else []), (32, 90, lambda b, n: [(0, .5, notes[3] - 24, 90)] if b == 3 else [])], g_, .01, .25)


def machine(a, z, v=.028):
    """Grandma, once a second, with the green line (ward.beats)."""
    for q in range(int(np.ceil(a)), int(z) + 1):
        if a <= q + .25 < z:
            amb(beep(), q + .25, v, .3)


def s2():
    w = BZ['ward']
    street(0, 2.2), room(2.15, w)
    amb(sm(sweep(620 + 260 * np.sin(2 * np.pi * .75 * T(2.0))) * .5, .5, 1.0), 0, .014, -.4)                 # an ambulance, somewhere
    cue('hosp', 0, 2.35, 96, [pizz(WALTZ), low(WALTZ), (71, 84, tune([(0, .9, 69), (1, .45, 72), (1.5, .45, 71), (2, 1.8, 69)], 70))], -28, .02, .35)
    for q in np.cumsum(g.uniform(.09, .22, 40)) + 2.3:                                                       # she types
        if q < A_('s02', -.2) or Z_('s02', .3) < q < Z_('s03'):
            amb(sm(band(.02, 1800, 6000), .001, .015), q, .018, .2)
    room(w, END, .010), machine(w, END, .014)
    tail(BZ['end'] + .15, (57, 60, 59, 52), 24, -27)


def s3():
    """Script 3: a short sting over the building, then a quiet room and people talking. No music under jokes, no thuds for hands, nothing that says "laugh now"."""
    o = BZ['office']
    street(0, o, .014)
    cue('apple', 0, o + .15, 112, [(88, 84, pad(HAPPY, 60, 60)), (12, 90, lambda b, n: [(k * .5, .4, p + 12, 66) for k, p in enumerate((tri(HAPPY[(b // 4) % 4], 60) * 2)[b % 3:b % 3 + 2])]), (32, 92, bass(HAPPY, 36, 78))], -27, .02, .5)
    room(o - .05, END, .010)
    tail(BZ['end'] + .25, (60, 59, 58, 53), 24, -26)


def s4():
    X_ = X.PULL
    room(0, END, .010), machine(0, X_, .014)
    q, k = X_ + .4, 0                                             # it runs down
    while q < END - .1:
        amb(beep(), q, .016, .3)
        q, k = q + 1.0 + .35 * k, k + 1
    for a, z in (X.CIV, X.TRU):                                   # they drive away
        n = z - a
        amb(sm(band(n, 70, 330 if a < 2 else 220), .5, .6), a, .030 if a < 2 else .045, -.3)
    for q in np.arange(.2, 4.2, .9):
        amb(thud(.12, 95), q, .05, -.3)
    amb(buzz(.14), A_('t05', -.45), .035)
    amb(sm(band(.05, 1200, 7000), .001, .04), X_ - .02, .14, .3), amb(thud(.06, 240), X_ - .02, .10, .3)       # out of the wall


def s5():
    i, c, r, s, l, w, wd, bk = (BZ[q] for q in ('inside', 'card', 'robes', 'sundar', 'slide', 'wall', 'ward', 'back'))
    street(0, i, .012)
    uke = ('F', 'C', 'G', 'C')
    cue('bikes', 0, i + .2, 126, [(24, 98, lambda b, n: [(0, .3, q_, 68) for q_ in tri(uke[(b // 4) % 4], 60)] + [(.5, .2, q_, 54) for q_ in tri(uke[(b // 4) % 4], 60)]), low(uke), (78, 78, tune([(0, .45, 72), (.5, .45, 76), (1, .9, 79), (2, .9, 77), (3, .9, 76)], 70))], -28, .02, .3)
    for q in (.7, .95):
        amb(ring(.3, (2350, 3520), 11), q, .04, .3)                                                          # bicycle bells
    amb(crowd(c - i, .8), i, .012), room(i, c, .009)
    put(fx, ding(), c + .05, .10), swish(c, .08)
    cue('spa', r, s + .3, 60, [(89, 86, pad(('F', 'C'), 60, 54)), (11, 84, lambda b, n: [(.0, 1.2, (77, 72, 79, 74, 81, 76)[b % 6], 58)])], -32, .2, .8)
    amb(crowd(w - r, .6), r, .010), room(r, w, .009)
    amb(sm(band(.12, 700, 5000), .01, .05), X.HAT + X.GRAB, .03, .2), amb(thud(.16, 120), X.HAT + X.ON, .16, -.1), amb(sm(band(.06, 500, 4000), .002, .04), X.HAT + X.ON, .06, -.1), amb(thud(.08, 210), X.HAT + X.ON + .42, .09, 0)      # the hat: off the counter, on; a pat
    a = A_('u13', -.25)
    amb(sm(sweep(np.linspace(1500, 420, SR)) * .5, .02, .06), a, .05, .3), amb(sm(band(1.0, 600, 3000), .1, .1), a, .025, .3), amb(thud(.3, 80), a + 1.0, .20, .3)
    amb(sm(band(1.4, 50, 260) + .3 * np.sin(2 * np.pi * 63 * T(1.4)), .1, .1), w + .30, .15), amb(thud(.4, 58), w + 1.65, .28)
    amb(crowd(wd - w - .5, 1.3), w + .5, .034)
    for k, q in enumerate(np.arange(w + .9, wd - .3, 1.7)):
        amb(sum(sm(np.sin(2 * np.pi * f * T(.32)) * (np.sin(2 * np.pi * 20 * T(.32)) > 0), .01, .02) for f in (1050, 1320)), q, .007, (-.6, .5, .1)[k % 3])
    room(wd, bk, .010)
    for q in (.55, 2.1, 3.6):                                     # her machine runs on what is left
        if wd + q < bk - .1:
            amb(beep(), wd + q, .012, .3)
    amb(crowd(END - bk, .9), bk, .010), room(bk, END, .009)
    tail(BZ['end'] + .15, (62, 61, 60, 53), 24, -27)


def s6():
    street(0, END, .014)
    for q in np.arange(.2, END, .62):                                                                        # crickets
        for k in range(3):
            amb(sm(np.sin(2 * np.pi * 4300 * T(.035)), .005, .02), q + k * .06, .0055, .5 if int(q / .62) % 2 else -.4)
    blue = ('Am', 'F', 'C', 'G')
    cue('kerb', 0, A_('v01', .5), 72, [(24, 92, lambda b, n: [(k * .5, .9, (tri(blue[(b // 4) % 4], 52) + [tri(blue[(b // 4) % 4], 52)[1]])[(b * 2 + k) % 4], 58) for k in (0, 1)]), (22, 78, tune([(0, 1.9, 76), (2, .9, 74)], 54))], -31, .1, .7)
    tail(END - 1.8, (57, 55, 53, 52), 24, -29)


def s7():
    i, gm, ph, d, r = (BZ[q] for q in ('office', 'game', 'phone', 'drawing', 'run'))
    street(0, i, .022)
    for q, f in ((.5, 392), (1.5, 466)):
        amb(sm(np.sign(np.sin(2 * np.pi * f * T(.3))) * .3 + np.sin(2 * np.pi * f * 1.25 * T(.3)) * .3, .02, .05), q, .012, .4)
    room(i, END, .010)
    syn = ('Fm', 'Db', 'Ab', 'Eb')
    cue('sol', 0, i + .15, 118, [(81, 70, lambda b, n: [(k * .25, .2, (tri(syn[(b // 4) % 4], 60) + [72 + root(syn[(b // 4) % 4])])[(b * 4 + k) % 4], 60) for k in range(4)]), (38, 96, bass(syn, 36, 82, (0, 1, 2, 3)))], -28, .01, .3)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '0.2', '-t', '1.7', '-i', '/root/bray/game/o1.mov', '-ar', '48000', '/dev/shm/game.wav'], check=True)
    x = sf.read('/dev/shm/game.wav')[0]
    x = x.mean(1) if x.ndim > 1 else x
    x = x / np.abs(x).max()
    amb(sm(x, .02, .12), gm + .05, .40)                                                                      # the game itself
    for q in (0, .22, .95, 1.17):
        amb(buzz(.17), ph + .15 + q - .1, .06 if q < .6 else .04)
    for k in range(2):                                            # the marker
        for q in np.arange(0, .9, .13):
            amb(sm(band(.10, 2200, 6500), .02, .03), (X.KEY - .8, X.TREE - .9)[k] + q, .012, .3)
    n = r - d - 1.0                                               # he understands it wrong
    amb(sm((np.sin(2 * np.pi * 55 * T(n)) + .5 * np.sin(2 * np.pi * 58.3 * T(n))) * np.linspace(.05, 1, len(T(n))), .3, .02), d + .85, .07)
    amb(sm(np.tile(thud(.12, 120)[:int(.12 * SR)], 8), .01, .3), r + .05, .05, -.4)
    tail(END - 1.25, (72, 71, 70, 65), 24, -28)


def s8():
    o, ga, b, p, k = (BZ[q] for q in ('opens', 'gasp', 'beep', 'party', 'cook'))
    room(0, END, .010)
    n = .9                                                                                                 # the door
    amb(sm(np.sign(np.sin(2 * np.pi * np.cumsum(70 + 90 * T(n) + 25 * np.sin(2 * np.pi * 5 * T(n))) / SR)) * .25 * band(n, 300, 2500), .1, .1), o + .05, .22), amb(thud(.3, 90), o + .45, .10)
    gasp(Z_('x07', .15), .07), gasp(ga + .05, .13)
    z, st = p - .02, X.STOP
    amb(sm(np.sin(2 * np.pi * 1046 * T(z - b - .1)), .01, .02) * np.interp(T(z - b - .1), (0, 2.6, 3.4, 99), (1, 1, .30, .22)), b + .1, .036, .15)          # one long note
    amb(sm(crowd(st - p, 2.0), .02, .04), p, .12)
    for q in (0, .12):
        amb(band(.05, 300, 7000) * np.exp(-T(.05) * 90), p + q, .16)
    f = ('Bb', 'Eb', 'Bb', 'F')
    cue('party', p, st, 138, [(61, 98, lambda b, n: [(0, .3, q_, 92) for q_ in tri(f[(b // 4) % 4], 58)] + [(.5, .3, q_ + 0, 78) for q_ in tri(f[(b // 4) % 4], 58)]), low(f, 90)], -24, .01, .05)
    amb(scratch(), st - .02, .12)
    amb(sm(sweep(np.interp(T(.9), (0, .15, .9), (320, 300, 170))) * .30 + .3 * band(.9, 200, 900), .02, .3), Z_('x19', .30), .055, -.5)                    # somebody's party horn gives up
    amb(sm(band(.09, 900, 5200), .004, .06), k + 1.3, .035, 0)
    tail(BZ['end'] + .15, (58, 57, 56, 51), 24, -27)


def s9():
    P5 = ('G', 'C', 'G', 'D')
    fl, cl, bk = BZ['flip'], BZ['climb'], BZ['black']
    room(0, bk, .010)
    mel = (67, 71, 74, 71, 72, 76, 79, 76)
    guitar = [(24, 96, comp(P5, 1, 55, .5, 66)), (32, 100, bass(P5, 36, 80)), (105, 84, lambda b, n: [(0, .45, mel[b % 8] + 12, 76), (.5, .45, (69, 74, 71, 67, 74, 72, 76, 72)[b % 8] + 12, 62)])]
    cue('home', 0, A_('y01', .4), 104, guitar, -28, .02, .7)
    flip = lambda t, u=1.0: amb(np.concatenate([ring(.16, (880 * u,), 6), ring(.5, (1174 * u,), 6)]), t, .12)
    flip(fl + .55)
    for k, u in ((1, 1.0), (2, 1.122), (3, 1.335)):
        flip(X.COUNT[k + 1][0], u)
    for q in np.arange(X.COUNT[3][0], X.COUNT[4][0] + .5, .07):
        amb(sm(band(.02, 1800, 6000), .001, .015), q, .035)
    amb(thud(.03, 900), X.TAP, .05, .25)                           # one thumb
    for d, f, v in ((0, (1568, 3136), .55), (.11, (2093, 4186), .8)):                # and the newer one is out
        amb(ring(v, f, 9), X.DING + d, .12, .05)
    amb(sm(buzz(.16), .01, .03), X.DING, .03, .05)
    amb(thud(.5, 60), bk, .16)
    cue('end', bk + .15, END, 104, guitar, -20, .01, .9)


globals()['s' + SC]()
