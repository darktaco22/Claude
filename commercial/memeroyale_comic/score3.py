"""python3 score3.py OUT.wav : the game universe's own music, from his landing in Imagine to the last picture. Everything is synthesised here, upbeat and electronic, on the SAME beat as the user's song
(130.06 BPM, counted from the drop), so one groove runs through the whole film. Same key, chords and hook everywhere ("they all share the same code"), another lead sound in every game.
The drops sit on what happens: his landing, the rope, the press, the shell, the blade, the lamp. No hi-hats anywhere. Bars are counted after the drop: python3 cut.py prints them."""
import sys

import numpy as np
import soundfile as sf
from numba import njit
from scipy.signal import butter, fftconvolve, sosfilt

import cut
SR, FPS, BAR, S = 48000, cut.FPS, cut.BAR, cut.START
T0 = cut.DROP / FPS
LEN = int((cut.TOTAL / FPS + 1) * SR)
rng = np.random.default_rng(7)
NN = dict(C=0, Db=1, D=2, Eb=3, E=4, F=5, Gb=6, G=7, Ab=8, A=9, Bb=10, B=11)
B = {k: np.zeros((LEN, 2), np.float32) for k in ('kick', 'drum', 'bass', 'chord', 'lead', 'fx')}
SEND = {k: np.zeros((LEN, 2), np.float32) for k in ('verb', 'echo')}
KICKS = []
at = lambda s, f=0: (S[s] + f) / FPS                                 # a frame, in seconds of film
RAW = False                                                         # bars are written in the numbers of the first finished cut; two bars went in at the gate (cut.NEWBARS), so later ones are moved on here. RAW = True: real bars of the film
NB0, NBN = cut.NEWBARS
bar = lambda b: T0 + (b + (NBN if b >= NB0 - 1e-6 and not RAW else 0)) * BAR
_rb = lambda x: x - NBN if x >= NB0 + NBN - .02 else x
bars = lambda s, f=0: _rb((S[s] + f - cut.DROP) / FPS / BAR)               # a frame, in bars


def mid(s):
    p = s.rstrip('0123456789')
    return NN[p] + 12 * (int(s[len(p):]) + 1)


hz = lambda m: 440 * 2 ** ((m - 69) / 12)
tt = lambda d: np.arange(int(d * SR)) / SR


@njit(cache=False)
def svf(x, fc, q):
    """A low pass whose corner moves with every sample."""
    y = np.empty_like(x)
    a = b = 0.0
    k = 1 / q
    for i in range(len(x)):
        g = np.tan(np.pi * min(fc[i], 20000.0) / 48000.0)
        h = 1 / (1 + g * (g + k))
        v3 = x[i] - b
        v1 = h * (a + g * v3)
        v2 = b + g * v1
        a, b = 2 * v1 - a, 2 * v2 - b
        y[i] = v2
    return y


@njit(cache=False)
def blep(f, ph, pw):
    """Saw (pw 0) or pulse without the buzz of aliasing. f: frequency for every sample."""
    y = np.empty(len(f))
    p = ph
    for i in range(len(f)):
        d = f[i] / 48000.0

        def c(t):
            if t < d:
                t /= d
                return t + t - t * t - 1
            if t > 1 - d:
                t = (t - 1) / d
                return t * t + t + t + 1
            return 0.0
        v = 2 * p - 1 - c(p)
        if pw > 0:
            r = (p + pw) % 1
            v -= 2 * r - 1 - c(r)
        y[i] = v
        p = (p + d) % 1
    return y


@njit(cache=False)
def karplus(n, per, damp, noise):
    y = np.zeros(n)
    m = int(per)
    fr = per - m
    buf = noise[:m + 2].copy()
    j = 0
    for i in range(n):
        a, b = buf[j % (m + 1)], buf[(j + 1) % (m + 1)]
        v = a + fr * (b - a)
        y[i] = v
        buf[j % (m + 1)] = damp * (.5 * v + .5 * b)
        j += 1
    return y


def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo / (SR / 2), hi / (SR / 2)], 'band', output='sos'), x, axis=0)


def hp(x, f, o=2):
    return sosfilt(butter(o, f / (SR / 2), 'high', output='sos'), x, axis=0)


def lp(x, f, o=2):
    return sosfilt(butter(o, f / (SR / 2), 'low', output='sos'), x, axis=0)


def env(n, a, d, s, r):
    """attack, decay to s, release, in seconds; n samples in all."""
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * (s + (1 - s) * np.exp(-np.maximum(0, t - a) / d))
    return e * np.clip((n / SR - t) / r, 0, 1)


C_ = {}


def memo(fn):
    def g(*a, **k):
        q = (fn.__name__, a, tuple(sorted(k.items())))
        if q not in C_:
            C_[q] = fn(*a, **k).astype(np.float32)
        return C_[q]
    return g


st = lambda x: np.stack([x, x], 1) if x.ndim == 1 else x


# ------------------------------------------------------------------------------------------------ the instruments
@memo
def bass(m, d, bright=1.0):
    n = int((d + .05) * SR)
    f = np.full(n, hz(m))
    x = blep(f, 0., 0.) * .6 + blep(f * 1.006, .3, .5) * .45
    t = np.arange(n) / SR
    x = svf(x, 130 + 1700 * bright * np.exp(-t / .11) + 260, 1.5)
    x = np.tanh(x * 2.0) * .6 + .75 * np.sin(2 * np.pi * hz(m) * t)
    return st(x * env(n, .003, .5, .75, .04))


@memo
def growl(m, d, rate=3.0):
    """The heavy one: two saws rubbing, its mouth opening in time."""
    n = int((d + .05) * SR)
    t = np.arange(n) / SR
    x = blep(np.full(n, hz(m) * .994), 0., 0.) + blep(np.full(n, hz(m) * 1.007), .4, 0.) + .6 * blep(np.full(n, hz(m + 12)), .1, .3)
    w = .5 - .5 * np.cos(2 * np.pi * t / BAR * 4 * rate / 1.0)
    y = svf(np.tanh(x * 1.3), 160 + 2600 * w ** 1.6, 3.2)
    y = np.tanh(2.2 * y) * .5 + .8 * np.sin(2 * np.pi * hz(m) * t)
    return st(y * env(n, .004, 1, .9, .05))


@memo
def sub(m, d):
    """An 808: falls into its note and rings."""
    n = int((d + .05) * SR)
    t = np.arange(n) / SR
    p = np.cumsum(hz(m) * (1 + 1.6 * np.exp(-t / .022))) / SR
    return st(np.tanh(2.1 * np.sin(2 * np.pi * p)) * .8 * env(n, .002, .7, .25, .06))


def stack(m, d, det, n_, seed=0):
    n = int(d * SR)
    g = np.random.default_rng(int(m) * 13 + seed)
    y = np.zeros((n, 2))
    for i in range(n_):
        u = (i / max(1, n_ - 1) - .5) * 2
        s = blep(np.full(n, hz(m) * 2 ** (u * det / 1200)), float(g.random()), 0.)
        pan = .5 + .42 * (-1) ** i * abs(u)
        y += np.stack([s * np.cos(pan * np.pi / 2), s * np.sin(pan * np.pi / 2)], 1)
    return y / n_ ** .5


@memo
def saws(m, d, fc=6500, a=.004, rel=.09):
    """The wide chord voice."""
    y = stack(m, d + rel, 17, 7)
    return hp(lp(y, fc), 160) * env(len(y), a, .6, .7, rel)[:, None]


@memo
def pad(m, d, fc=1500):
    y = stack(m, d + .5, 11, 5, 3)
    return hp(lp(y, fc), 150) * env(len(y), .25, 2, .85, .5)[:, None]


@memo
def pluck(m, d=.4, br=1.0):
    y = stack(m, d, 9, 3, 1)
    t = np.arange(len(y)) / SR
    fc = 300 + 7500 * br * np.exp(-t / .055)
    return np.stack([svf(y[:, i].copy(), fc, 1.1) for i in (0, 1)], 1) * env(len(y), .002, .16, .05, .06)[:, None] * 1.3


@memo
def chop(m, d):
    """A chopped voice without words: 'ah' to 'oh', scooping into the note."""
    n = int((d + .06) * SR)
    t = np.arange(n) / SR
    f = hz(m) * 2 ** ((-2.2 * np.exp(-t / .028) + .18 * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - .16) / .15, 0, 1)) / 12)
    s = blep(f, 0., 0.) + .35 * blep(f * 2 ** (.07), .5, .5) + .05 * rng.normal(size=n)
    k = np.clip(t / max(d, .1), 0, 1)
    o = sum(g * (bp(s, c * .86, c * 1.16, 1) * (1 - k) + bp(s, e * .86, e * 1.16, 1) * k) for c, e, g in ((820, 560, 1.0), (1250, 920, .8), (2750, 2500, .5), (3500, 3300, .25)))
    return st(o * 2.0 * env(n, .012, .5, .75, .06))


@memo
def chip(m, d, pw=.25):
    n = int((d + .02) * SR)
    t = np.arange(n) / SR
    f = hz(m) * (1 + .006 * np.sin(2 * np.pi * 7 * t) * (t > .12))
    y = np.round(blep(f, 0., pw) * 7) / 7
    return st(lp(y * env(n, .001, .22, .5, .015), 9000) * .7)


@memo
def metal(m, d=.5, r=1.41):
    """Struck steel, for the factory."""
    t = tt(d)
    return st(np.sin(2 * np.pi * hz(m) * t + 3.6 * np.exp(-t / .07) * np.sin(2 * np.pi * hz(m) * r * t)) * np.exp(-t / (d * .24)))


@memo
def bell(m, d=1.3):
    t = tt(d)
    return st((np.sin(2 * np.pi * hz(m) * t + 1.3 * np.exp(-t / .2) * np.sin(2 * np.pi * hz(m) * 4 * t)) + .25 * np.sin(2 * np.pi * hz(m + 12) * t)) * np.exp(-t / (d * .22)) * np.minimum(1, t / .002))


@memo
def string(m, d=.9, damp=.994):
    """A plucked string: the desert's guitar, the swordsman's koto."""
    n = int(d * SR)
    x = karplus(n, SR / hz(m) - .5, damp, lp(np.random.default_rng(m).uniform(-1, 1, 4000), 7000))
    return st(np.tanh(1.6 * x) * env(n, .001, d, .9, .08))


@memo
def whistle(m, d):
    n = int((d + .05) * SR)
    t = np.arange(n) / SR
    p = np.cumsum(hz(m) * 2 ** ((-1.2 * np.exp(-t / .03) + .22 * np.sin(2 * np.pi * 5.8 * t) * np.clip(t / .25, 0, 1)) / 12)) / SR
    return st((np.sin(2 * np.pi * p) + .06 * bp(rng.normal(size=n), hz(m) * .9, min(20000, hz(m) * 1.2), 1) * 4) * env(n, .03, 1, .9, .06))


@memo
def epiano(m, d):
    n = int((d + .3) * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * hz(m) * t + 1.1 * np.exp(-t / .35) * np.sin(2 * np.pi * hz(m) * t)) + .22 * np.exp(-t / .05) * np.sin(2 * np.pi * hz(m) * 14 * t)
    w = .5 + .22 * np.sin(2 * np.pi * 4.3 * t)
    return np.stack([y * w, y * (1 - w)], 1) * 1.4 * env(n, .003, .9, .15, .3)[:, None]


# ------------------------------------------------------------------------------------------------ the drums
@memo
def kick(v=0):
    t = tt(.36)
    p = np.cumsum(47 + 150 * np.exp(-t / .020) + 400 * np.exp(-t / .004)) / SR
    return st(np.tanh(1.9 * np.sin(2 * np.pi * p)) * np.exp(-t / .13) * np.clip((.36 - t) / .05, 0, 1))


@memo
def clap(v=0):
    t = tt(.32)
    e = sum(np.exp(-np.maximum(0, t - q) / .0045) * (t >= q) for q in (0, .010, .021)) * .7 + np.exp(-np.maximum(0, t - .030) / .075) * (t >= .030)
    return np.stack([bp(np.random.default_rng(i).normal(size=len(t)), 850, 4600, 1) * e for i in (1, 2)], 1) * .55


@memo
def snare(v=0):
    t = tt(.30)
    return st(.7 * np.sin(2 * np.pi * np.cumsum(185 + 110 * np.exp(-t / .012)) / SR) * np.exp(-t / .07)) + np.stack([bp(np.random.default_rng(i).normal(size=len(t)), 700, 6500, 1) * np.exp(-t / .085) for i in (3, 4)], 1) * .55


@memo
def snap(v=0):
    t = tt(.16)
    return st(bp(np.random.default_rng(9).normal(size=len(t)), 1500, 4200, 1) * (np.exp(-t / .004) + .5 * np.exp(-np.maximum(0, t - .014) / .03) * (t > .014)))


@memo
def tom(f=110):
    t = tt(.42)
    return st(np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * np.exp(-t / .03))) / SR) * np.exp(-t / .13) + .12 * lp(np.random.default_rng(5).normal(size=len(t)), 2600) * np.exp(-t / .02))


@memo
def rim(f=900):
    t = tt(.07)
    return st((np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 1.62 * t)) * np.exp(-t / .011))


@memo
def crash(d=1.8):
    t = tt(d)
    return np.stack([bp(np.random.default_rng(i).normal(size=len(t)), 1800, 7200, 1) * np.exp(-t / (d * .22)) for i in (11, 12)], 1)


def add(bus, t, x, g=1.0, pan=0.0, verb=0.0, echo=0.0):
    k = int(round(t * SR))
    if k < 0 or k >= LEN:
        return
    m = min(len(x), LEN - k)
    y = x[:m] * np.float32(g) * np.array([min(1, 1 - pan), min(1, 1 + pan)], np.float32)
    B[bus][k:k + m] += y
    if verb:
        SEND['verb'][k:k + m] += y * np.float32(verb)
    if echo:
        SEND['echo'][k:k + m] += y * np.float32(echo)


# ------------------------------------------------------------------------------------------------ the writing
CH = dict(Gb=('Gb2', ['Bb3', 'Db4', 'F4', 'Ab4']), Ab=('Ab2', ['C4', 'Eb4', 'Gb4', 'Ab4']), Bbm=('Bb2', ['Bb3', 'Db4', 'F4', 'Ab4']), Db=('Db3', ['Ab3', 'Db4', 'F4', 'C5']), Ebm=('Eb2', ['Bb3', 'Db4', 'Gb4', 'F4']), Fm=('F2', ['Ab3', 'C4', 'Eb4', 'Ab4']), F=('F2', ['A3', 'C4', 'Eb4', 'A4']))
P = ['Gb', 'Ab', 'Bbm', 'Db']                                         # the universe's four chords
HOOK = ['F5:3 Ab5:3 Bb5:2 Ab5:2 F5:2 Eb5:2 Db5:2', 'Eb5:3 F5:3 Eb5:2 C5:4 Ab4:4', 'F5:3 Ab5:3 Db6:2 C6:2 Bb5:2 Ab5:2 F5:2', 'Ab5:6 F5:2 Eb5:4 -:4']
ch = lambda b, p=P: p[int(np.floor(b + 1e-6)) % len(p)]


def steps(pat, b0, b1):
    """A 16-step bar pattern laid on the film's bars from b0 to b1: (seconds, strength). X loud, x soft."""
    for b in range(int(np.floor(b0)), int(np.ceil(b1))):
        for i, c in enumerate(pat):
            p = b + i / len(pat)
            if c != '.' and b0 - 1e-6 <= p < b1 - 1e-6:
                yield bar(p), (1.0 if c == 'X' else .58), p


def dr(b0, b1, **k):
    """kick, clap, snare, snap, tom, rim = patterns; g = level."""
    g = k.pop('g', 1)
    for n, pat in k.items():
        for t, v, p in steps(pat, b0, b1):
            if n == 'kick':
                add('kick', t, kick(), .92 * v * g)
                KICKS.append((t, v * g))
            elif n == 'clap':
                add('drum', t, clap(), .62 * v * g, verb=.16)
            elif n == 'snare':
                add('drum', t, snare(), .62 * v * g, verb=.14)
            elif n == 'snap':
                add('drum', t, snap(), .55 * v * g, .15, verb=.22)
            elif n == 'rim':
                add('drum', t, rim(900 if int(p * 16) % 3 else 1180), .24 * v * g, .35 * (-1) ** int(p * 16), verb=.12)
            elif n == 'tom':
                add('drum', t, tom([150, 118, 92][int(p * 16) % 3]), .55 * v * g, [-.4, .1, .4][int(p * 16) % 3], verb=.12)


def line(mel, b0, fn, g, tr=0, b1=1e9, bus='lead', **k):
    """'F5:3 -:1 ...' in sixteenths from bar b0."""
    b = b0
    for w in mel.split():
        n, l = w.split(':')
        l = float(l) / 16
        if n != '-' and b < b1 - 1e-6:
            add(bus, bar(b), fn(mid(n) + tr, l * BAR), g, **k)
        b += l


def hook(b0, b1, fn, g, tr=0, **k):
    for i in range(int(np.ceil(b1 - b0 - 1e-6))):
        line(HOOK[int(np.floor(b0 + i + 1e-6)) % 4], b0 + i, fn, g, tr, b1, **k)


def bassline(b0, b1, pat, fn=bass, g=.5, prog=P, tr=0, **k):
    """X root, o the octave, 5 the fifth; each holds until the next step."""
    for b in range(int(np.floor(b0)), int(np.ceil(b1))):
        ix = [i for i, c in enumerate(pat) if c not in '.']
        for j, i in enumerate(ix):
            p = b + i / 16
            if b0 - 1e-6 <= p < b1 - 1e-6 and pat[i] != '-':
                e = ix[j + 1] if j + 1 < len(ix) else 16
                m = mid(CH[ch(p, prog)][0]) + tr + dict(X=0, o=12, **{'5': 7})[pat[i]]
                add('bass', bar(p), fn(m, (e - i) / 16 * BAR * .94, **k), g)


def chords(b0, b1, pat, fn=saws, g=.16, prog=P, tr=12, ln=None, verb=.2, **k):
    ix = [i for i, c in enumerate(pat) if c != '.']
    for t, v, p in steps(pat, b0, b1):
        i = int(round((p % 1) * 16))
        nx = next((q for q in ix if q > i), 16 + (ix[0] if ix else 0))
        d = (ln or (nx - i)) / 16 * BAR * .9
        for m in CH[ch(p, prog)][1]:
            add('chord', t, fn(mid(m) + tr, d, **k), g * v, verb=verb)


def pads(b0, b1, g=.10, prog=P, fc=1500, tr=0):
    b = b0
    while b < b1 - 1e-6:
        e = min(b1, np.floor(b + 1e-6) + 1)
        for m in CH[ch(b, prog)][1]:
            add('chord', bar(b), pad(mid(m) + tr, (e - b) * BAR, fc), g, verb=.35)
        b = e


def arp(b0, b1, fn=pluck, g=.16, pat=(0, 1, 2, 3, 2, 1, 2, 3), n=16, prog=P, tr=12, **k):
    for b in range(int(np.floor(b0)), int(np.ceil(b1))):
        for i in range(n):
            p, j = b + i / n, pat[i % len(pat)]
            if j is not None and b0 - 1e-6 <= p < b1 - 1e-6:
                c = CH[ch(p, prog)][1]
                add('lead', bar(p), fn(mid(c[j % 4]) + tr + 12 * (j // 4)), g * (1 if i % 4 == 0 else .78), .45 * np.sin(i * 1.9 + b), .15, .28, **k)


def riser(t0, t1, g=.2, pitch=True):
    d = t1 - t0
    t = tt(d)
    u = t / d
    x = np.stack([svf(rng.normal(size=len(t)), 300 + 6500 * u ** 2, 1.4) for _ in (0, 1)], 1) * .5
    if pitch:
        x += st(lp(blep(hz(54) * 2 ** (2 * u), 0., 0.), 4200)) * .30
    add('fx', t0, x * (u ** 2.0)[:, None] * np.clip((d - t) / .03, 0, 1)[:, None], g, verb=.25)


def roll(b0, b1, g=.5):
    """The snare that gets faster until the drop."""
    b = b0
    while b < b1 - 1e-6:
        u = (b - b0) / (b1 - b0)
        add('drum', bar(b), snare(), g * (.25 + .75 * u), verb=.1)
        b += 1 / 8 if u < .5 else 1 / 16 if u < .8 else 1 / 32


def hit(t, c='Db', g=1.0):
    """A frame that counts: a wide chord, a deep note, air."""
    for m in CH[c][1]:
        add('chord', t, saws(mid(m) + 12, .5), .20 * g, verb=.55)
    add('bass', t, sub(mid(CH[c][0]) if mid(CH[c][0]) < 48 else mid(CH[c][0]) - 12, .9), .55 * g)
    add('fx', t, crash(), .17 * g, verb=.3)


def light(t, g=.30):
    """Somebody gave him a light: always the same four notes."""
    for i, q in enumerate(('Db5', 'F5', 'Ab5', 'Db6')):
        add('lead', t + i * BAR / 16, bell(mid(q) + 12), g * (.7 + .12 * i), (-.5, .2, -.2, .5)[i], .5, .35)


LOW = []                                                             # (t0, t1, corner): the music goes under water while time stands still


def under(t0, t1, fc=420, rel=.04):
    LOW.append((t0, t1, fc, rel))


FOUR, HOUSE = 'X...X...X...X...', '....X.......X...'
BOUNCE, STAB = 'X..X..o.X..X.oX.', 'X..X..X...X..X..'

# ================================================================================================ he lands in Imagine: the mall wakes up around him
hit(at('land', 18), 'Gb', .8)
pads(12, 19.5, .085), arp(12, 15, g=.10), arp(15, 19.5, g=.13)
dr(13, 15, snap='....X.......X...'), dr(14, 15, kick='X.........X.....', g=.8)
riser(bar(14), bar(15), .10)
dr(15, 19.5, kick=FOUR, clap=HOUSE, rim='..x..x.x..x..x.x')
bassline(15, 19.5, BOUNCE, g=.44), chords(15, 19.5, STAB, g=.085, ln=2)
hook(15, 17, chop, .20, verb=.25, echo=.3), hook(17, 19, chop, .22, verb=.25, echo=.3), hook(17, 19, pluck, .13, 12, echo=.2)
add('fx', at('flyby', 44), growl(30, 1.1), .30)
bassline(12.25, 15, 'X.......X...X...', sub, .40), dr(12.25, 14, rim='x.....x...x.....')
# his own gate: he struts up to it in full swing; bonk (bar 22, on the beat): the band goes on, but under water, as he hears it; then small and curious, and the lock has its own notes
dr(19.5, 22, kick=FOUR, clap=HOUSE, rim='..x..x.x..x..x.x', g=.95), bassline(19.5, 22, BOUNCE, g=.44), chords(19.5, 22, STAB, g=.09, ln=2), arp(19.5, 22, g=.12), pads(19.5, 22, .08)
hook(20, 22, chop, .20, verb=.25, echo=.3), hook(20, 22, pluck, .13, 12, echo=.2), riser(bar(21.25), bar(22), .08)
hit(at('door2', 32), 'Bbm', .8), under(at('door2', 32), at('door2', 74), 560, .5)
dr(22, 23.8, kick='X.......X.......', snap='....X.......X..x', rim='X..x..x....x..x.', g=.9), bassline(22, 23.8, 'X.....X.....X...', sub, .46, ['Bbm', 'Gb']), pads(22, 23.8, .13, ['Bbm', 'Gb'], 1100)
arp(22, 23.8, lambda m: epiano(m, .25), .16, (0, None, 2, None, 3, None, 1, None), 16, ['Bbm', 'Gb'], 0), line('Db5:3 C5:3 Bb4:2 F4:8', 22.5, lambda m, d: epiano(m, d), .16, verb=.4, echo=.4)
RAW = True
pads(23.8, 25.82, .13, ['Bbm', 'Gb'], 1100), bassline(23.8, 25.8, 'X.....X.....X...', sub, .46, ['Bbm', 'Gb']), dr(23.8, 25.8, kick='X.......X.......', snap='....X.......X..x', rim='X..x..x....x..x.', g=.9)
arp(23.8, 25.8, lambda m: epiano(m, .25), .16, (0, None, 2, None, 3, None, 1, None), 16, ['Bbm', 'Gb'], 0)
hit(at('gate', 38), 'Gb', .55)
for i, q in enumerate(('Bb4', 'Db5', 'Eb5', 'F5', 'Ab5', 'Bb5', 'Db6', 'Eb6', 'F6')):      # nine lamps, nine notes
    add('lead', at('gate', 54 + 1.9 * i), bell(mid(q)), .22, .5 * (-1) ** i, .4, .3)
add('chord', at('gate', 75), epiano(mid('Db5'), .9), .16, verb=.5), add('chord', at('gate', 75), epiano(mid('Ab4'), .9), .16, verb=.5)
riser(bar(25.15), at('store'), .12)
RAW = False
# the hole in the wall, daylight: it winds up
chords(23.8, 27, 'X..X..X.X..X..X.', g=.10, ln=1.5, fc=3800), bassline(24, 26.75, 'X.X.X.X.X.X.X.X.', g=.34), dr(24, 26, kick=FOUR, g=.8), dr(24, 26.5, clap=HOUSE)
arp(24, 26.75, g=.15), roll(25.5, 26.85), riser(bar(24.5), at('leap', 18), .26)


def drop(b0, b1, lead=chop, g=.24, tr=0, prog=P, kick_=FOUR, stabs=STAB, bl=BOUNCE, extra=True, **k):
    """The full band: the same hook, whoever plays it."""
    dr(b0, b1, kick=kick_, clap=HOUSE, rim='..x..x.x..x..x.x')
    bassline(b0, b1, bl, g=.50, prog=prog), chords(b0, b1, stabs, g=.125, prog=prog, ln=2.2)
    hook(b0, b1, lead, g, tr, verb=.22, echo=.25, **k)
    if extra:
        arp(b0, b1, g=.085, prog=prog)


# ================================================================================================ ARCADIA: bright plucks
hit(at('leap', 19), 'Gb')
drop(27, 30), hook(27, 30, pluck, .15, 12)
under(at('arc2', 10), at('arc2', 42)), dr(30, 30.5, kick='X.......X.......', g=.7), pads(30, 30.82, .16), riser(at('arc2', 12), at('arc2', 42), .22)
hit(at('arc2', 42), 'Bbm', 1.1)
drop(31, 33.5), hook(31, 33.5, lambda m, d: bell(m), .09, 12), dr(33.5, 34, tom='X.X.X.X.X.xxXXXX'), dr(33.5, 34, kick='X.......X.......')
light(at('arc3', 54))
# ================================================================================================ BATON FACTORY: struck steel, a bass like a machine
FX = ['Bbm', 'Gb', 'Ab', 'F']
dr(34, 37.4, kick='X...X...X...X.X.', clap=HOUSE, rim='x.x..x.xx.x..x.x'), dr(34, 37.4, tom='......x.......xx')
bassline(34, 37.4, 'X.XXo.X.X.XXo.5.', g=.52, prog=FX, bright=1.6), chords(34, 37.4, '..X...X...X..X..', g=.12, prog=FX, ln=1.2)
for b in range(34, 38):
    for i, j in enumerate((0, None, 3, 1, None, 2, 0, None, 3, None, 1, 2, None, 3, 2, 1)):
        if j is not None and b + i / 16 < 37.4:
            add('lead', bar(b + i / 16), metal(mid(CH[ch(b, FX)][1][j]) + 12), .15, .5 * np.sin(i * 2.2), .12, .2)
line('Bb4:3 Bb4:3 Db5:2 F5:4 Eb5:2 Db5:2', 34, chop, .22, echo=.2), line('Bb4:3 Bb4:3 Db5:2 Gb5:4 F5:2 Eb5:2', 35, chop, .22, echo=.2), line('C5:3 C5:3 Eb5:2 Ab5:4 Gb5:2 Eb5:2', 36, chop, .22, echo=.2)
hit(at('bat1', 44), 'Bbm', .55), hit(at('bat3', 31), 'Gb', 1.0), hit(at('bat2', 25), 'Ab', .8), light(at('bat2', 30))
drop(37.4, 38.3, g=.2), riser(bar(37.5), at('race1', 14), .18)
# ================================================================================================ THE DESERT: a twanging string, a whistle, hand claps
DX = ['Bbm', 'Ab', 'Gb', 'F']
guitar = lambda m, d=.5: string(m, .55, .990)
dr(38.35, 41, kick='X..X..X.X..X..X.', clap='....X..x....X.x.', tom='..........x..x.x', rim='x..x..x.x..x..x.')
bassline(38.35, 41, 'X..X..o.X..5..o.', g=.50, prog=DX)
for b in range(38, 41):
    for i, j in enumerate((0, 2, 1, 2, 3, 2, 1, 2, 0, 2, 1, 2, 3, 2, 3, 1)):
        if b + i / 16 >= 38.35:
            add('lead', bar(b + i / 16), guitar(mid(CH[ch(b, DX)][1][j])), .26, .4 * (-1) ** i, .12, .12)
line('F5:3 Bb5:3 Ab5:2 F5:4 Db5:4', 39, whistle, .17, 12, verb=.4, echo=.3), line('Eb5:3 Ab5:3 Gb5:2 Eb5:4 C5:4', 40, whistle, .17, 12, verb=.4, echo=.3)
hit(at('race1', 18), 'Bbm', .7), chords(39, 41, STAB, g=.09, prog=DX, ln=2)
# the smallest hen makes up its mind: nearly nothing, on tiptoe
dr(41, 43, snap='....X.......X...', rim='x..x..x.x..x..xx'), bassline(41, 43, 'X.....o.X.....o.', sub, .36, DX)
arp(41, 43, guitar, .20, (0, None, 2, None, 1, None, 3, None), 16, DX, 0), line('-:2 F6:1 F6:1 -:2 Ab6:1 -:3 F6:1 Db6:1 -:4', 41, lambda m, d: pluck(m, .2), .15, echo=.3)
hit(at('chick2', 37), 'Gb', .35), light(at('chick2', 82)), dr(42.5, 43, tom='........X.X.XxXX'), riser(bar(42.5), at('race2'), .15)
# ================================================================================================ MEME RACE: double time; the truck comes up through the field, then the rocket
dr(43.15, 48, kick='X.....X...X.....', snare='....X.......X...', rim='xxxxxxxxxxxxxxxx'), dr(44, 48, snare='.......x.x......')
bassline(43.15, 48, 'X.X.X.X.X.X.o.5.', g=.52, bright=1.5), arp(43.15, 48, lambda m: chip(m, .07), .12, (0, 1, 2, 3, 4, 3, 2, 1), 16, P, 12)
hook(44, 48, saws, .15, 0, verb=.2, echo=.2), hook(46, 48, saws, .10, 12, verb=.2), chords(43.15, 48, STAB, g=.10, ln=2)
hit(at('race0', 30), 'Bbm', .7), riser(at('race0', 40), at('race2', 26), .16)
hit(at('race2', 26), 'Ab', 1.0), hit(at('race2', 74), 'Db', .8), light(at('race2', 76))
# ================================================================================================ WAR CITY: the heavy bass, half time
WX = ['Bbm', 'Gb']
dr(48, 51.75, kick='X.....X...X.....', snare='........X.......', tom='............x.xx', rim='x.xxx.xxx.xxx.xx')
bassline(48, 51.75, 'X.....X...X.....', growl, .40, WX, 0), chords(48, 51.75, 'X.......x...x...', g=.12, prog=WX, ln=3), line('Bb4:3 Db5:3 F5:2 Ab5:4 F5:4', 48, chop, .22, verb=.3, echo=.2), line('Bb4:3 Db5:3 Gb5:2 F5:4 Db5:4', 49, chop, .22, verb=.3)
# he plays ball with them: every hit a stab, one step up each time
dr(49.4, 51.3, kick='....X.......X...', tom='x..x..x...x..x..', g=.8), arp(49.35, 51.3, lambda m: pluck(m, .15), .12, (0, None, 2, 0, None, 3, None, 1), 16, WX, 12)
for i, (f, c) in enumerate(((20, 'Bbm'), (42, 'Db'), (66, 'Gb'))):
    hit(at('army3', f), c, .55 + .15 * i), add('lead', at('army3', f), bell(mid(('Bb5', 'Db6', 'F6')[i])), .24, (-.3, .3, 0)[i], .4, .4)
    riser(at('army3', f - 12), at('army3', f), .09, False)
under(at('army2', 20), at('army2', 38), 300), pads(51.75, bars('army2', 38), .17, WX), riser(at('army2', 20), at('army2', 38), .24)
hit(at('army2', 38), 'Bbm', 1.2), riser(at('army2', 40), at('army2', 58), .14), hit(at('army2', 58), 'Gb', 1.0)
dr(52.25, 53.65, kick=FOUR, clap=HOUSE, rim='..x..x.x..x..x.x'), bassline(52.25, 53.65, BOUNCE, g=.48), chords(52.25, 53.65, STAB, g=.12, ln=2.2), hook(53, 53.65, chop, .2), light(at('army2', 97))
# ================================================================================================ SKYHOP: the little computer
SX = ['Db', 'Ab', 'Gb', 'Ab']
dr(53.65, 59.4, kick='X...X...X...X.x.', clap=HOUSE, rim='..x...x...x...x.')
bassline(53.65, 59.4, 'X.o.X.o.X.o.X.5.', lambda m, d: chip(m, d, .5), .34, SX, 12), bassline(53.65, 59.4, 'X...X...X...X...', sub, .28, SX)
hook(54, 58, chip, .15, 12, echo=.25, verb=.12), hook(56, 59, pluck, .14, 12, echo=.2), arp(54, 59.4, lambda m: chip(m, .06, .125), .075, (0, 1, 2, 3), 32, SX, 24), chords(54, 59.4, '..X...X...X...X.', g=.10, prog=SX, ln=1.5)
for i in range(8):                                                  # every jump a run up the scale, one step higher, with the trick
    for j, z in enumerate((0, 4, 7)):
        add('lead', at('hop', 16.6 * i + 3) + j * BAR / 16, pluck(68 + [0, 2, 4, 5, 7, 9, 12, 14][i] + z, .25), .17, .3 * (-1) ** i, .3, .25)
light(at('hop2', 66)), dr(58.5, 59.4, tom='X.X.XXX.........')
# ================================================================================================ A HUNDRED BLADES: koto and 808
KX = ['Bbm', 'Bbm', 'Gb', 'F']
koto = lambda m, d=.9: string(m, 1.0, .9965)
hit(at('sam1', 2), 'Bbm', .8)
dr(60, 61, kick='X.........X..X..', snap='........X.......', rim='..x..x....x..x.x'), bassline(60, 61, 'X.........X..X..', sub, .58, KX)
line('Bb4:2 Db5:1 Eb5:1 F5:4 Ab5:2 F5:2 Eb5:2 Db5:2', 60, koto, .34, verb=.4, echo=.2), pads(59.5, 61.85, .09, KX, 800), bassline(61, 61.8, 'X.......X.......', sub, .5, KX), riser(at('sam2', 8), at('sam4', 11), .2)
# the duel: drums of skin, steel on the beat
dr(62, 64.35, kick='X..X..X...X..X..', tom='x.xxX.xxx.xxX.xX', snare='........X.......', rim='x..x..x..x..x.x.'), bassline(62, 64.35, 'X..X..X...X..X..', sub, .56, KX)
arp(62, 64.35, koto, .22, (0, 2, 3, 2, 1, 2, 3, 2), 16, KX, 12), chords(63, 64.35, 'X.......x...x...', g=.10, prog=KX, ln=3)
for i, f in enumerate((11, 23, 30, 40)):
    add('lead', at('sam4', f), koto(mid(('Bb5', 'Db6', 'F6', 'Ab6')[i])), .30, (-.4, .4)[i % 2], .5, .3)
hit(at('sam4', 40), 'Gb', .7), riser(at('sam4', 42), at('sam4', 77), .18), hit(at('sam4', 82), 'Bbm', 1.0)
# Pepe's turn: the whole band with the koto on top
dr(64.35, 66.35, kick=FOUR, clap=HOUSE, tom='x..x..x...x..x..', rim='..x..x.x..x..x.x'), bassline(64.35, 66.35, BOUNCE, g=.50, prog=KX), chords(64.35, 66.35, STAB, g=.12, prog=KX, ln=2.2), hook(65, 66.35, koto, .30, 0, verb=.3, echo=.2), hook(65, 66.35, chop, .15, 0, verb=.2)
hit(at('sam5', 28), 'Bbm', .6), hit(at('sam5', 59), 'Gb', .7), dr(66.35, 66.86, tom='........x.x.XxXX'), pads(66.35, 66.9, .12, KX)
# the blade
riser(at('sam3'), at('sam3', 24), .2), under(at('sam3', 2), at('sam3', 24), 500), pads(66.86, 67.4, .12, KX, 900), bassline(66.86, 67.35, 'X.........X..X..', sub, .5, KX)
hit(at('sam3', 24), 'Bbm', 1.3)
dr(67.75, 69.4, kick='X.........X..X..', snare='........X.......', rim='..x..x.x..x..x.x', tom='.............xxx'), bassline(67.75, 69.4, 'X.........X..X..', sub, .58, KX), line('F5:3 Ab5:3 Bb5:2 Ab5:4 F5:4', 68, koto, .34, verb=.4, echo=.2), hook(68, 69.4, chop, .13, verb=.4, echo=.3), chords(68, 69.4, 'X.......x.......', g=.10, prog=KX, ln=4)
light(at('sam3', 104))
# ================================================================================================ TEMPLE RUSH: skins, and it does not stop
TX = ['Bbm', 'Bbm', 'Gb', 'Ab']
dr(69.4, 71.72, kick='X...X...X...X...', tom='x.xX..xXx.xX.xXx', clap=HOUSE, rim='x..x..x.x..x..x.')
bassline(69.4, 71.72, 'X.XXX.XXX.XXX.5o', g=.52, prog=TX), arp(69.4, 71.72, lambda m: pluck(m, .2), .16, (0, 2, 1, 2, 3, 2, 1, 2), 16, TX, 12), line('F5:3 Ab5:3 Bb5:2 Db6:4 Bb5:4', 70, whistle, .20, verb=.3, echo=.2), line('Db6:3 Bb5:3 Ab5:2 F5:4 Ab5:4', 71, whistle, .20, b1=71.72, verb=.3, echo=.2)
riser(at('temple2', 0), at('temple2', 20), .2), hit(at('temple2', 20), 'Gb', 1.2)
dr(72, 73.4, snap='....X.......X...', kick='X.........X.....', g=.9), pads(71.8, 73.4, .11, TX), arp(72, 73.4, g=.13, prog=TX), bassline(72, 73.4, BOUNCE, sub, .40, TX), light(at('temple2', 86))
# ================================================================================================ ARENA OF EMBERS: the biggest bass of them all
EX = ['Bbm', 'Gb']
for f in (14, 36, 58, 78):
    add('kick', at('ember1', f), tom(70), .9, verb=.3)
hit(at('ember1', 3), 'Bbm', .9), dr(73.5, 75.4, kick='X.....X...X.....', snare='........X.......')
bassline(73.5, 75.4, 'X.....X...X.....', growl, .44, EX, 0, rate=2.0), chords(73.5, 75.4, 'X.....x.x...x...', g=.13, prog=EX, ln=2.5), line('Bb4:6 Ab4:2 Bb4:4 Db5:4', 74, saws, .17, verb=.4)
dr(75.5, 76.15, snap='X.....X.....X...', rim='..x..x..x..x..x.'), arp(75.5, 76.15, lambda m: pluck(m, .15, .5), .15, (0, None, 2, None), 16, EX, 0), hit(at('ember2', 34), 'Gb', .9)
dr(76.5, 77.9, kick=FOUR, clap=HOUSE, rim='..x..x.x..x..x.x'), bassline(76.5, 77.9, BOUNCE, g=.46), chords(76.5, 77.9, STAB, g=.12, ln=2.2), hook(77, 77.9, chop, .2), light(at('ember2', 104))
# ================================================================================================ HOME: nine lamps, one note each
pads(77.9, 80.3, .12), bassline(78, 80.25, 'X.......X.......', sub, .40), dr(78, 80, kick=FOUR, g=.7), dr(79, 80, clap=HOUSE, g=.8)
for i, q in enumerate(('Db5', 'F5', 'Ab5', 'Bb5', 'Db6', 'Eb6', 'F6', 'Ab6', 'Bb6')):
    t = at('door3', 8 + 6.5 * i + 13)
    add('lead', t, bell(mid(q)), .26, .5 * np.sin(i * 2), .5, .3), add('lead', t, pluck(mid(q)), .16, -.3 * np.sin(i), .3, .2)
# he sits down: the hook, slow, on an electric piano
for b, c, q in ((80.35, 'Bbm', 'F4:3 Ab4:3 Bb4:2 Ab4:4 F4:4'), (81.35, 'Gb', 'F4:3 Ab4:3 Db5:2 C5:4 Ab4:4')):
    line(q, b, epiano, .30, 0, verb=.4, echo=.2)
    for m in [CH[c][0]] + CH[c][1]:
        add('chord', bar(b), epiano(mid(m), BAR * .95), .12, verb=.4)
pads(82, 82.95, .13, ['Ab']), roll(82.25, 82.95, .36), riser(at('alone', 72), bar(83), .24)
# they all come: everything they ever played, together
hit(bar(83), 'Gb', 1.1), drop(83, 86.37, g=.27), hook(83, 86.37, saws, .10, 0), hook(83, 86.37, pluck, .15, 12), hook(83, 86.37, koto, .12)
hit(at('lineup', 110), 'Bbm', .9)                                    # the fork goes into the floor
# the lamp: it winds up once more
chords(86.37, 87.86, 'X.X.X.X.X.X.X.X.', g=.11, ln=1.3), arp(86.37, 87.86, g=.17), bassline(86.37, 87.82, 'X.X.X.X.X.X.X.X.', g=.36), roll(86.77, 87.86, .55), riser(at('relay', 20), at('relay', 66), .32), dr(86.37, 87.37, kick=FOUR, g=.8)
hit(at('relay', 66), 'Db', 1.3), light(at('relay', 69), .34)
# thank you, everybody: a dance; a breath before the way home; and once more with all of them
drop(88, 91.5, g=.26, kick_='X...X...X...X.x.'), hook(88, 91.5, whistle, .13, 12), hook(90, 91.5, saws, .10, 0), arp(88, 91.5, guitar, .13, (0, None, 2, 1, None, 2, 3, None), 16, P, 12)
dr(88, 91.5, snap='....X.......X.X.', g=.7), roll(91.5, 92, .5), riser(bar(91), bar(92), .22), pads(91.5, 92, .12)
hit(bar(92), 'Gb', 1.1), drop(92, 94.2, g=.28, kick_='X...X...X...X.x.'), hook(92, 94.2, saws, .12, 0), hook(92, 94.2, pluck, .15, 12), hook(92, 94.2, chip, .06, 12)
# the dark room again: very small
hit(bar(94.25), 'Db', .5)
for i, q in enumerate(HOOK):
    line(q, 94.6 + i * .95, lambda m, d: bell(m, 1.6), .15, 0, verb=.5, echo=.3)
for i, c in enumerate(P[:3]):
    for m in [CH[c][0]] + CH[c][1]:
        add('chord', bar(94.6 + i * .95), epiano(mid(m), BAR * .9), .10, verb=.4)


# ------------------------------------------------------------------------------------------------ the desk
def main(out):
    g = np.ones(LEN, np.float32)                                     # everything but the drums bows to the kick
    for t, v in KICKS:
        k = int(t * SR)
        n = int(.26 * SR)
        m = min(n, LEN - k)
        if m > 0:
            u = np.arange(m) / n
            g[k:k + m] = np.minimum(g[k:k + m], 1 - .72 * min(1, v) * (1 - np.clip(u, 0, 1) ** 1.4) ** 1.6)
    ir = np.stack([lp(hp(np.random.default_rng(i).normal(size=int(1.9 * SR)), 260), 6200) * np.exp(-tt(1.9) / .42) for i in (21, 22)], 1)
    ir /= np.sqrt((ir ** 2).sum(0)).max()
    e = SEND['echo']
    d = int(BAR * 3 / 16 * SR)
    ec = np.zeros_like(e)
    for i in range(1, 6):
        s = lp(hp(e[:LEN - i * d], 350), 5200 - 600 * i) * .52 ** i
        ec[i * d:] += s[:, ::-1] if i % 2 else s
    wet = np.stack([fftconvolve(SEND['verb'][:, i] + .3 * ec[:, i], ir[:, i])[:LEN] for i in (0, 1)], 1)
    for k, v in dict(kick=.80, drum=3.0, bass=.62, chord=1.9, lead=1.25, fx=1.6).items():
        B[k] *= np.float32(v)
    duck = lambda x, k=1.0: x * (1 - k + k * g)[:, None]
    mus = duck(B['bass'], .95) + duck(B['chord'], .9) + duck(B['lead'], .45) + duck(ec, .7) * .8 + duck(wet, .8) * .85 + B['fx']
    dry = B['kick'] + B['drum']
    fc = np.full(LEN, 20000.0)
    for a, z, f, r in LOW:
        t = np.arange(LEN) / SR
        k = np.clip((t - a) / .5, 0, 1) * np.clip((z - t) / r, 0, 1)
        fc = np.minimum(fc, np.exp(np.log(20000) * (1 - k) + np.log(f) * k))
    x = mus + dry
    if LOW:
        y = np.stack([svf(x[:, i].astype(np.float64), fc, .8) for i in (0, 1)], 1)
        w = (fc < 19000).astype(float)
        w = np.convolve(w, np.ones(480) / 480, 'same')[:, None]
        x = x * (1 - w) + y * w
    x = hp(x, 28)
    x = x + .55 * lp(x, 75, 1) - .30 * bp(x, 450, 2200, 1)            # the weight of the user's song: more floor, less middle
    x = np.tanh(x * 1.15) / 1.0
    x *= .89 / np.abs(x).max()
    sf.write(out, x.astype(np.float32), SR, subtype='FLOAT')
    n = int(BAR * SR)
    q = [20 * np.log10(np.sqrt((x[int(bar(b) * SR):int(bar(b) * SR) + n] ** 2).mean()) + 1e-9) for b in range(12, int(bars('home', 100)))]
    print('bars from 12:', ' '.join(f'{v:.0f}' for v in q), '; kicks', len(KICKS), '; notes cached', len(C_), flush=True)
    print({k: round(float(20 * np.log10(np.sqrt((v[int(bar(27) * SR):int(bar(30) * SR)] ** 2).mean()) + 1e-9)), 1) for k, v in B.items()})


if __name__ == '__main__':
    main(sys.argv[1])
