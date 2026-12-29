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
    street(0, 2.45), room(2.45, w)
    amb(sm(sweep(620 + 260 * np.sin(2 * np.pi * .75 * T(2.4))) * .5, .5, 1.2), 0, .016, -.4)                 # an ambulance, somewhere
    cue('hosp', 0, A_('b01', .1), 96, [pizz(WALTZ), low(WALTZ), (71, 84, tune([(0, .9, 69), (1, .45, 72), (1.5, .45, 71), (2, 1.8, 69), (4, .9, 65), (5, .9, 69), (6, 1.8, 64)], 70))], -28, .02, .5)
    for q in np.cumsum(g.uniform(.09, .22, 40)) + 2.6:                                                       # she types
        if q < A_('b02', -.3) or Z_('b02', .3) < q < Z_('b03'):
            amb(sm(band(.02, 1800, 6000), .001, .015), q, .022, .2)
    swish(w, .05), room(w, END, .012), machine(w, END)
    c = BZ['cough'] + .25
    for q, v in ((0, .30), (.42, .38)):                                                                     # one very healthy cough
        n = band(.24, 420, 2600) * np.exp(-T(.24) * 17) + .5 * sweep(330 - 420 * T(.24)) * np.exp(-T(.24) * 20)
        amb(sm(n, .004, .05), c + q, v, 0)
    cue('deal', X.TH + 1.2, A_('b21', .2), 84, [(45, 100, lambda b, n: [(0, .3, (45, 48, 47, 44)[b % 4], 74)]), (70, 70, lambda b, n: [(.5, .3, (57, 60, 59, 56)[b % 4], 56)])], -33, .05, .3)
    tail(BZ['end'] + .05, (57, 60, 59, 52))


def s3():
    o, h, m, w = BZ['office'], BZ['the hand'], BZ['insane'], BZ['water']
    street(0, BZ['stage'], .014)
    cue('apple', 0, A_('c01', .15), 112, [(88, 84, pad(HAPPY, 60, 60)), (12, 90, lambda b, n: [(k * .5, .4, p + 12, 66) for k, p in enumerate((tri(HAPPY[(b // 4) % 4], 60) * 2)[b % 3:b % 3 + 2])]), (32, 92, bass(HAPPY, 36, 78)), (24, 80, comp(HAPPY, 1, 60, .2, 56, .5))], -28, .02, .5)
    amb(crowd(o - BZ['stage'], .7), BZ['stage'], .020)
    amb(sm(crowd(1.6, 2.2)), BZ['stage'] + .1, .07)
    cue('magic', h - .02, h + 2.35, 100, [(98, 92, lambda b, n: [(0, 4, p, 84) for p in (72, 76, 79, 83)] if b == 0 else []), (46, 88, lambda b, n: [(k * .125, .5, 60 + (0, 4, 7, 11)[k % 4] + 12 * (k // 4), 72) for k in range(8)] if b == 0 else [])], -27, .01, .8)
    gasp(h + .25, .13), amb(crowd(1.6, 1.2), h + .7, .05)
    amb(sm(crowd(o - m, 1.8), .06, .01), m, .22), amb(sm(crowd(o - m, 2.6), .06, .01), m, .10, .3)
    for q in np.sort(g.uniform(m, o - .05, 130)):                                                            # clapping
        amb(band(.02, 900, 3800) * np.exp(-T(.02) * 180), q, float(g.uniform(.03, .09)), float(g.uniform(-.8, .8)))
    room(o, END, .013)
    vib = lambda p: (11, 92, lambda b, n: [(k * .5, 1.1, (tri(p[(b // 4) % len(p)], 60) + [72 + root(p[(b // 4) % len(p)])])[(b * 2 + k) % 4], 52) for k in range(2)])
    cue('suite', o + .05, A_('c17', -.03), 88, [(89, 88, pad(HAPPY, 55, 56)), vib(HAPPY), (32, 84, bass(HAPPY, 36, 60))], -30, .05, .02)         # a calm lobby, whatever happens to Ternus; dead on "of the boy"
    cue('haggle', Z_('c19', .15), A_('c27', -.03), 92, [pizz(WALTZ, 55, 54), low(WALTZ, 66), (71, 70, lambda b, n: [(0, .4, (69, 68, 69, 71)[b % 4], 46)])], -31, .05, .02)
    amb(sm(band(.05, 2500, 9000), .001, .04), w + .12, .03)
    n = 1.15                                                                                                # Ternus goes under
    amb(sm((band(n, 260, 900) * .7 + .35 * sweep(210 + 40 * np.sin(2 * np.pi * 9 * T(n)))) * (.5 + .5 * np.sin(2 * np.pi * 21 * T(n) + 2 * np.sin(2 * np.pi * 3.1 * T(n)))), .06, .12), w + .50, .17)
    for q in g.uniform(w + .5, w + 1.7, 26):
        amb(sm(sweep(np.linspace(300, float(g.uniform(600, 1100)), int(.05 * SR))), .003, .03), q, .05)
    amb(ring(.35, (1950, 3120), 18), w + 1.82, .05), amb(thud(.12, 180), w + 1.95, .10)
    amb(thud(.10, 110), h + .05, .05)
    tail(BZ['end'] + .1, (60, 64, 63, 55), 12)


def s4():
    room(0, END, .012), machine(0, END)
    cue('dad', 0, A_('d01', .2), 80, [(71, 90, tune([(0, 1.4, 64), (1.5, .45, 65), (2, 1.8, 60)], 74)), (48, 70, pad(('Am',), 57, 46))], -31, .02, .5)
    amb(buzz(.16), A_('d05', -.35), .05), amb(buzz(.16), A_('d05', -.12), .05)


def s5():
    i, c, r, s, l, p, w = (BZ[q] for q in ('inside', 'card', 'robes', 'sundar', 'slide', 'pages', 'wall'))
    street(0, i, .012)
    uke = ('F', 'C', 'G', 'C')
    cue('bikes', 0, A_('e01', .2), 126, [(24, 98, lambda b, n: [(0, .3, q_, 68) for q_ in tri(uke[(b // 4) % 4], 60)] + [(.5, .2, q_, 54) for q_ in tri(uke[(b // 4) % 4], 60)]), low(uke), (78, 78, tune([(0, .45, 72), (.5, .45, 76), (1, .9, 79), (2, .45, 77), (2.5, .45, 76), (3, .9, 72), (4, .9, 74), (5, .45, 76), (5.5, .45, 74), (6, 1.8, 72)], 72))], -27, .02, .7)
    for q in (.7, .95, 2.0):
        amb(ring(.3, (2350, 3520), 11), q, .05, .3)                                                          # bicycle bells
    amb(crowd(c - i, .9), i, .020)
    for q in np.arange(i + .4, c, .62):                                                                      # somebody plays the wall: the real game's glass
        amb(ring(.12, (float(g.choice([523, 659, 784, 988])),), 16), q, .010, -.3)
    put(fx, ding(), c + .05, .10), swish(c, .10)
    cue('spa', r, s + .9, 60, [(89, 86, pad(('F', 'C'), 60, 54)), (11, 84, lambda b, n: [(.0, 1.2, (77, 72, 79, 74, 81, 76)[b % 6], 58), (.5, 1, (84, 81, 86, 79)[b % 4], 42)])], -31, .2, .5)
    for q in np.arange(r, s + .2, 2 / 12):
        amb(thud(.05, 210), q + .02, .035)
    amb(crowd(w - r, .7), r, .016), room(i, END, .011)
    cue('muzak', s + .9, A_('e09', -.03), 104, [(24, 92, lambda b, n: [(k * .5, .4, tri(uke[(b // 4) % 4], 60)[(b + k) % 3], 50) for k in range(2)]), low(uke, 58), (73, 66, tune([(0, .9, 72), (1, .9, 76), (2, 1.8, 74)], 46))], -31, .4, .02)      # until he opens the file
    cue('files', Z_('e09', .25), A_('e15', -.03), 84, [pizz(WALTZ, 52, 54), low(WALTZ, 66), (68, 72, lambda b, n: [(0, .3, (57, 60, 59, 56)[b % 4], 48)])], -31, .1, .02)
    cue('mob', A_('e23'), A_('e24', -.03), 72, [(44, 88, pad(('Am', 'Dm'), 48, 54)), low(('Am', 'Dm'), 70), (105, 60, lambda b, n: [(0, .8, (69, 72, 71, 68)[b % 4], 44)])], -30, .2, .02)
    a = A_('e18', -.25)
    amb(sm(sweep(np.linspace(1500, 420, SR)) * .5, .02, .06), a, .07, .3), amb(sm(band(1.0, 600, 3000), .1, .1), a, .03, .3), amb(thud(.4, 75), a + 1.0, .28, .3)
    for q in range(6):
        amb(sm(band(.18, 1500, 8000) * np.linspace(.3, 1, int(.18 * SR)), .02, .04), p + .13 + q * .5, .085, .3)
    amb(sm(band(1.75, 50, 260) + .3 * np.sin(2 * np.pi * 63 * T(1.75)), .1, .1), w + .30, .16), amb(thud(.4, 58), w + 1.95, .35)
    amb(crowd(A_('e27', -.7) - w - .5, 1.4), w + .5, .055)
    for k, q in enumerate(np.arange(w + .8, A_('e27', -.8), .9)):
        amb(sum(sm(np.sin(2 * np.pi * f * T(.32)) * (np.sin(2 * np.pi * 20 * T(.32)) > 0), .01, .02) for f in (1050, 1320)), q, .012, (-.6, .5, .1)[k % 3])
    amb(crowd(END - A_('e27', -.7), 1.0), A_('e27', -.7), .016)
    cue('love', A_('e27', -.65), Z_('e27', .7), 76, [(48, 90, pad(('F', 'C'), 60, 58)), (46, 92, arp(('F', 'C'), 60, 58, .5))], -31, .05, .6)
    tail(BZ['end'] - .1, (62, 61, 60, 53))


def s6():
    street(0, END, .016)
    for q in np.arange(.2, END, .62):                                                                        # crickets
        for k in range(3):
            amb(sm(np.sin(2 * np.pi * 4300 * T(.035)), .005, .02), q + k * .06, .0065, .5 if int(q / .62) % 2 else -.4)
    blue = ('Am', 'F', 'C', 'G')
    cue('kerb', 0, A_('f02', -.7), 72, [(24, 92, lambda b, n: [(k * .5, .9, (tri(blue[(b // 4) % 4], 52) + [tri(blue[(b // 4) % 4], 52)[1]])[(b * 2 + k) % 4], 58) for k in (0, 1)]), (22, 78, tune([(0, 1.9, 76), (2, .9, 74), (3, .9, 72), (4, 2.8, 69), (8, 1.4, 67), (9.5, .4, 69), (10, 1.8, 72), (12, 3, 71)], 66))], -31, .05, 1.0)
    tail(END - 1.75, (57, 55, 53, 52), 22, -31)


def s7():
    i, gm, ph, d, r = (BZ[q] for q in ('office', 'game', 'phone', 'the drawing', 'run'))
    street(0, i, .026)
    for q, f in ((.5, 392), (1.5, 466)):
        amb(sm(np.sign(np.sin(2 * np.pi * f * T(.3))) * .3 + np.sin(2 * np.pi * f * 1.25 * T(.3)) * .3, .02, .05), q, .014, .4)
    room(i, END, .013)
    syn = ('Fm', 'Db', 'Ab', 'Eb')
    cue('sol', 0, A_('g01', .1), 118, [(81, 70, lambda b, n: [(k * .25, .2, (tri(syn[(b // 4) % 4], 60) + [72 + root(syn[(b // 4) % 4])])[(b * 4 + k) % 4], 60) for k in range(4)]), (38, 96, bass(syn, 36, 82, (0, 1, 2, 3))), (89, 74, pad(syn, 60, 50))], -28, .02, .5)
    cue('desk', gm + 1.4, A_('g10', -.03), 104, [(89, 84, pad(syn, 55, 52)), (81, 60, lambda b, n: [(k * .5, .3, (tri(syn[(b // 4) % 4], 60) + [72 + root(syn[(b // 4) % 4])])[(b * 2 + k) % 4], 44) for k in range(2)]), (38, 78, bass(syn, 36, 60))], -31, .2, .02)
    x, sr_ = sf.read('/root/bray/film/game.wav')
    amb(sm(x.mean(1)[:int(1.5 * SR)], .02, .3), gm + .05, .45)                                                       # the game itself
    cue('q1', W_('g11', 22), Z_('g12', .05), 118, [(89, 90, pad(syn, 48, 58)), (81, 74, lambda b, n: [(k * .25, .2, (tri(syn[(b // 4) % 4], 60) + [72 + root(syn[(b // 4) % 4])])[(b * 4 + k) % 4], 40 + int(34 * b / n)) for k in range(4)]), (38, 84, bass(syn, 36, 70))], -32, 2.5, .03)
    cue('q2', W_('g17', 8), Z_('g17', .1), 90, [(92, 90, pad(('Fm',), 60, 60)), (11, 80, lambda b, n: [(0, 1, (77, 80, 84, 79)[b % 4], 50)])], -33, .5, .05)
    for q in (0, .22, .95, 1.17):
        amb(buzz(.17), ph + .15 + q, .07 if q < .6 else .05)
    n = 3.3                                                                                                 # he understands it wrong
    amb(sm((np.sin(2 * np.pi * 55 * T(n)) + .5 * np.sin(2 * np.pi * 58.3 * T(n))) * np.linspace(.1, 1, int(n * SR)), .3, .02), d + .55, .11)
    for q in (.9, 1.75, 2.5, 3.1, 3.5):
        amb(thud(.3, 52), d + q, .22), amb(thud(.25, 46), d + q + .17, .15)
    amb(ring(1.2, (1318, 1397), 3), d + 2.55, .06)
    cue('run', r - .05, A_('g23', .1), 176, [(61, 88, lambda b, n: [(0, .2, q_, 86) for q_ in tri(('Am', 'E')[(b // 4) % 2], 57)]), (32, 104, lambda b, n: [(0, .4, (45, 52)[b % 2], 92)])], -27, .01, .15)
    tail(END - 1.3, (72, 71, 70, 65), 11)


def s8():
    c, k, o, h, e, b, gr, p, q0 = (BZ[q] for q in ('card', 'crowd', 'it opens', 'hidden', 'eyes', 'beep', 'grandma', 'party', 'cook'))
    room(0, END, .012)
    amb(thud(.3, 80), .1, .14)
    amb(ding(), c + .05, .10), swish(c, .10)
    amb(crowd(o - k + .5, 1.0), k, .050)
    cue('tent', k, A_('h05', .1), 100, [pizz(WALTZ), low(WALTZ)], -31, .05, .3)
    n = 1.0                                                                                                 # the door
    amb(sm(np.sign(np.sin(2 * np.pi * np.cumsum(70 + 90 * T(n) + 25 * np.sin(2 * np.pi * 5 * T(n))) / SR)) * .25 * band(n, 300, 2500), .1, .1), o + .15, .30), amb(thud(.3, 90), o + .55, .14)
    gasp(o + .8, .16)
    amb(crowd(1.0, 2.0), A_('h08', -.05), .14), amb(sm(crowd(1.2, .5), .1, .5), h - .1, .03)
    z = p - .02
    amb(sm(np.sin(2 * np.pi * 1046 * T(z - b - .1)), .01, .02) * np.interp(T(z - b - .1), (0, 3.4, 4.2, 99), (1, 1, .45, .45)), b + .1, .050, .15)          # one long note
    amb(sm(crowd(p - gr - .02, 2.0) * np.linspace(.2, 1, int((p - gr - .02) * SR)), .2, .01), gr, .06)
    amb(sm(crowd(q0 - p, 2.0), .02, .02), p, .20), amb(sm(crowd(q0 - p, 2.8), .02, .02), p, .10, .4)
    for q in (0, .12, .5):
        amb(band(.05, 300, 7000) * np.exp(-T(.05) * 90), p + q, .22)
    f = ('Bb', 'Eb', 'Bb', 'F')
    cue('party', p, q0, 138, [(61, 98, lambda b, n: [(0, .3, q_, 92) for q_ in tri(f[(b // 4) % 4], 58)] + [(.5, .3, q_ + 0, 78) for q_ in tri(f[(b // 4) % 4], 58)]), (56, 98, tune([(0, .45, 70), (.5, .45, 74), (1, .9, 77), (2, .45, 82), (2.5, .45, 81), (3, .9, 77), (4, .9, 75), (5, .9, 79), (6, 1.8, 77)], 94)), (58, 98, bass(f, 34, 92)), (-1, 96, lambda b, n: [(0, .2, 36 if b % 2 == 0 else 38, 96)])], -23, .01, .01)
    amb(scratch(), q0 - .02, .16)
    tail(BZ['end'] + .1, (58, 57, 56, 51))


def s9():
    P5 = ('G', 'C', 'G', 'D')
    fl, bk = BZ['flip'], BZ['black']
    room(0, bk, .012)
    mel = (67, 71, 74, 71, 72, 76, 79, 76)
    guitar = [(24, 96, comp(P5, 1, 55, .5, 66)), (32, 100, bass(P5, 36, 80)), (105, 84, lambda b, n: [(0, .45, mel[b % 8] + 12, 76), (.5, .45, (69, 74, 71, 67, 74, 72, 76, 72)[b % 8] + 12, 62)])]
    cue('home', 0, A_('i01', .5), 104, guitar, -27, .02, .9)
    amb(np.concatenate([ring(.16, (880,), 6), ring(.5, (587,), 6)]), fl + 1.45, .16)
    amb(thud(.5, 60), bk, .20)
    cue('end', bk + .25, END, 104, guitar, -20, .01, .9)


globals()['s' + SC]()
