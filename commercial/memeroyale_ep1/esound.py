"""python3 esound.py SCORE.wav STEMS_DIR SONG.wav OUT.wav : score + the song (opening, battles, credits) + synthesised effects + voices.
Everything hangs on the shot registry (core), so a re-cut keeps the sound in place. No samples."""
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfiltfilt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path += [HERE, HERE + '/../memeroyale_anime']
import core  # noqa: E402
import cut  # noqa: E402
import script  # noqa: E402
from sound import bell, boom, charge, env, filt, hit, jab, noise, slidewhistle, sweep, ting, tone, verb, whoosh, zap  # noqa: E402
SR, BAR, T0 = 48000, core.BAR, .297
VG = 1.25                                                      # voices over the rest
END = core.load()
FR = core.fr(END)
N = int(FR / 24 * SR)
rng = np.random.default_rng(8)
S = core.SHOTS
fx, amb, duck = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros(N)


def fade(x, a=.02, z=.05):
    x = x.copy()
    i, j = max(1, int(a * SR)), max(1, int(z * SR))
    x[:i] *= np.linspace(0, 1, i)
    x[-j:] *= np.linspace(1, 0, j)
    return x


def put(x, s, f=0, g=1.0, pan=0.0, dk=0.0, peak=None, bus=None):
    """x at frame f of shot s (s None: absolute frame). peak: that part of x lands on the frame. dk: how far the music steps back."""
    x = x / (np.abs(x).max() + 1e-9)
    t = int((f + (S[s].f0 if s else 0)) / 24 * SR) - (int(len(x) * peak) if peak else 0)
    if t < 0:
        x, t = x[-t:], 0
    m = min(len(x), N - t)
    if m <= 0:
        return
    b = fx if bus is None else bus
    b[t:t + m, 0] += x[:m] * g * np.cos((pan + 1) * np.pi / 4) * 1.414
    b[t:t + m, 1] += x[:m] * g * np.sin((pan + 1) * np.pi / 4) * 1.414
    if dk:
        q = tone(N - t)
        duck[t:] = np.maximum(duck[t:], dk * np.exp(-np.maximum(0, q - .10) / .30))


def dur(*s):
    return sum(S[q].n for q in s) / 24


# ---- more synths
def wind(d, lo=180, hi=900, slow=.35):
    n = int(d * SR)
    x = filt(rng.standard_normal(n), lo, hi)
    m = np.interp(np.arange(n), np.linspace(0, n, max(4, int(d / slow))), rng.uniform(.3, 1, max(4, int(d / slow))))
    return fade(x * m, .4, .4)


def crickets(d):
    t = tone(int(d * SR))
    x = sum(np.sin(2 * np.pi * f * t) * np.clip(np.sin(2 * np.pi * 23 * t + p) * 1.4, 0, 1) * (np.sin(2 * np.pi * r * t + p) > .2) for f, r, p in ((4310, .9, 0), (4680, .7, 2), (3950, 1.1, 4)))
    return fade(filt(x, 3000, 6000), .5, .5)


def city(d):
    n = int(d * SR)
    return fade(filt(rng.standard_normal(n), 40, 240) + .12 * filt(rng.standard_normal(n), 400, 1800), .5, .5)


def fire_(d):
    n = int(d * SR)
    x = filt(rng.standard_normal(n), 60, 700) * (.7 + .3 * np.interp(np.arange(n), np.linspace(0, n, int(d * 9) + 2), rng.random(int(d * 9) + 2)))
    c = filt((rng.random(n) < .0009) * rng.standard_normal(n), 900, 7000) * 7
    return fade(x + c, .1, .25)


def beam(d, f=64):
    n = int(d * SR)
    t = tone(n)
    x = sum(np.sign(np.sin(2 * np.pi * f * r * t + 2.2 * np.sin(2 * np.pi * 7 * t))) * a for r, a in ((1, 1), (1.012, .9), (2.005, .5), (3.01, .3)))
    return fade(np.tanh(filt(x, 45, 2600) * .7 + filt(noise(d), 250, 5200) * .8), .01, .12)


def slice_(d=.5):
    n = int(d * SR)
    return whoosh(d, 1600, 8200, .25)[:n] * .8 + ting(5200, d)[:n] * .35 + filt(noise(d), 3000, 11000) * env(n, .001, .03)


def paper(d=.9):
    n = int(d * SR)
    g = np.repeat(rng.random(n // 700 + 1), 700)[:n] ** 2
    return filt(rng.standard_normal(n), 1500, 7500) * g * env(n, .01, d * .4)


def steps(d, rate=6.0, lo=60, hi=500, k=1):
    out = np.zeros(int(d * SR))
    for i in range(int(d * rate)):
        for _ in range(k):
            q = int((i + rng.uniform(-.25, .25)) / rate * SR)
            h = filt(noise(.09), lo, hi) * env(int(.09 * SR), .002, .02) * rng.uniform(.5, 1)
            q = max(0, q)
            m = min(len(h), len(out) - q)
            out[q:q + m] += h[:m]
    return fade(out, .05, .1)


def pop_():
    return sweep(.09, 420, 1500, .5) * env(int(.09 * SR), .001, .03)


def shimmer(d):
    return sum(np.concatenate([np.zeros(int(q * SR)), ting(f, 1.4)])[:int((d + 1.4) * SR)] if False else np.pad(ting(f, 1.4), (int(q * SR), int((d + 1.4) * SR)))[:int((d + 1.4) * SR)] for q, f in zip(np.sort(rng.uniform(0, d, int(d * 9))), rng.choice([1661, 1865, 2217, 2489, 2794, 3322, 3729], int(d * 9))))


def growl(d=1.2, f=46):
    t = tone(int(d * SR))
    x = np.tanh(3 * np.sin(2 * np.pi * f * t + 3 * np.sin(2 * np.pi * f * .5 * t)) * (.6 + .4 * np.sin(2 * np.pi * 21 * t)))
    return fade(filt(x + .4 * filt(noise(d), 60, 500), 30, 900), .12, .4)


def crash(d=1.4):
    n = int(d * SR)
    x = filt(noise(d), 300, 6500) * env(n, .001, .10)
    for _ in range(40):
        q = int(rng.uniform(0, d * .6) ** 1.0 * SR)
        h = filt(noise(.05), 900, 7000) * env(int(.05 * SR), .001, .012) * rng.uniform(.2, .8)
        m = min(len(h), n - q)
        x[q:q + m] += h[:m] * (1 - q / n)
    return x + sweep(d, 120, 40, .3) * env(n, .001, .2)


def big_(w=1.0, d=.8, wet=.35):
    return verb(hit(w, d), 1.3, wet)


def effects():
    # A
    put(crickets(dur('a01', 'a02', 'a03', 'a04', 'a05', 'a06', 'a07', 'a08')), 'a01', 0, .035, .3, bus=amb)
    put(city(dur('a01', 'a02', 'a03', 'a04', 'a05', 'a06', 'a07', 'a08', 'a09', 'a10')), 'a01', 0, .10, bus=amb)
    put(filt(noise(dur('a02', 'a03', 'a04', 'a05', 'a06')), 2500, 7000), 'a02', 0, .012, -.2, bus=amb)               # the pot
    put(filt(noise(.06), 1500, 6000) * env(int(.06 * SR), .001, .01), 'a03', 40, .08)
    put(verb(hit(.6, .4), 1, .3), 'a05', 9, .22)
    put(whoosh(.5, 300, 2600), 'a07', 8, .35, -.5, peak=.7)
    put(hit(.4, .2), 'a07', 10, .25)
    put(shimmer(1.2), 'a08', 4, .10)
    for k in range(4):
        put(verb(sweep(.9, 60, 32) * env(int(.9 * SR), .004, .25), 1.6, .4), 'a09', 2 + 11 * k, .40 + .08 * k)
    put(zap(.5), 'a10', 8, .08), put(zap(.4), 'a10', 26, .10)
    put(wind(dur('a11', 'a12')), 'a11', 0, .30, bus=amb)
    put(verb(growl(3.4, 38), 2.5, .5), 'a12', 6, .50)
    put(verb(boom(3.0, 1.2), 2.4, .4), 'a12', 60, .45)
    put(verb(bell(82, 3), 2.4, .5), 'a13', 1, .34)
    put(ting(3300), 'a13', 14, .22, .2)
    put(verb(boom(3.0, 1.4), 2.6, .4), 'a14', 4, .75, dk=.5)
    put(verb(slidewhistle(1.6, 700, 90), 1.5, .4), 'a15', 2, .16)
    put(filt(noise(dur('a15')), 40, 400) * np.linspace(.2, 1, int(dur('a15') * SR)), 'a15', 0, .40)
    put(verb(boom(2.2), 2, .3), 'a15', 20, .5), put(crash(), 'a15', 40, .3, .4)
    put(charge(dur('a16'), 90, 500), 'a16', 0, .32)
    # opening
    put(big_(1.2, .9), 'o01', 0, .55), put(hit(1.0), 'o01', 3, .45)
    for q in range(2, 14):
        put(whoosh(.18, 900, 4200), f'o{q:02d}', 0, .16, .4 * (-1) ** q, peak=.5)
    # B
    put(steps(dur('b01', 'b02'), 14, 50, 600, 3), 'b01', 0, .40)
    put(verb(growl(1.6, 52), 1.5, .4), 'b01', 6, .26), put(verb(growl(1.3, 61), 1.5, .4), 'b02', 0, .32, .3)
    put(steps(dur('b03'), 5, 50, 500, 2), 'b03', 0, .24), put(verb(growl(1.8, 70), 1.2, .3), 'b03', 10, .22)
    put(whoosh(.3, 200, 1200), 'b04', 2, .3)
    put(whoosh(.4, 300, 4500, .9), 'b05', 15, .5, peak=.9)
    put(verb(sweep(.35, 900, 340, .5) * env(int(.35 * SR), .001, .08) + hit(1.4, .35), 1.2, .3), 'b05', 15, 1.0, dk=.7)
    put(paper(1.0), 'b05', 18, .25), put(slidewhistle(1.0, 500, 2400), 'b06', 0, .15), put(verb(ting(3700, 1.0), 1.5, .5), 'b06', 18, .20, .4)
    for k in range(5):
        f = 4 + 10 * k
        put(pop_(), 'b07', f, .55, .2 * (-1) ** k), put(verb(hit(.8, .35), .9, .3), 'b07', f, .50, dk=.35), put(paper(.6), 'b07', f + 3, .16, .5)
    put(wind(dur('b08')), 'b08', 0, .2)
    for k, f in enumerate((3, 9, 15, 20, 25, 29)):
        put(slice_(.4), 'b09', f, .40, .5 * (-1) ** k)
    put(verb(filt(noise(.10), 2000, 8000) * env(int(.1 * SR), .001, .015) + .6 * ting(2600, .1), 1.2, .5), 'b10', 28, .5)     # the hilt clicks
    for k in range(6):
        put(paper(.9), 'b10', 30 + 2 * k, .20, .3 * (-1) ** k)
    put(filt(noise(dur('b11')), 1800, 7000), 'b11', 0, .16), put(whoosh(1.2, 300, 3800, .4), 'b11', 2, .35)
    for k in range(4):
        put(hit(.8, .3), 'b11', 9 + 9 * k, .45, .3 * (-1) ** k, dk=.2)
        put(ting(2900 + 300 * k, .8), 'b11', 10 + 9 * k, .10, .3 * (-1) ** k)
    put(fire_(dur('b12') + .4), 'b12', 0, .42), put(whoosh(.8, 160, 1600, .3), 'b12', 0, .40)
    put(steps(dur('b13'), 7, 40, 260, 2), 'b13', 0, .60)
    put(big_(1.5, .9), 'b13', 22, .95, dk=.6), put(crash(), 'b13', 23, .35)
    for k in range(3):
        put(hit(.9), 'b14', 3 * k, .42, .4 * (k - 1)), put(slice_(.3), 'b14', 3 * k, .2, .4 * (k - 1))
    put(steps(dur('b15'), 8, 50, 500, 2), 'b15', 0, .18)
    for k in range(6):                                         # six faces, six slams
        put(whoosh(.16, 500, 5200, .9), 'b15', 5 * k + 1, .34, .35 * (-1) ** k, peak=.9), put(verb(hit(.9 + .1 * k, .3), .9, .3), 'b15', 5 * k, .50 + .05 * k, .2 * (-1) ** k, dk=.15)
    put(big_(1.6, .9), 'b15', 30, .9, dk=.4), put(whoosh(.9, 240, 5600, .3), 'b15', 30, .55), put(crash(.8), 'b15', 31, .28)
    put(wind(dur('b16', 'b17')), 'b16', 0, .22, bus=amb)
    put(whoosh(.6, 200, 3800, .4), 'b17', 32, .55, dk=.3), put(crash(.7), 'b17', 33, .3)
    # C
    put(wind(dur('c01', 'c02', 'c03')), 'c01', 0, .25, bus=amb)
    put(hit(1.0, .4), 'c01', 16, .5)
    put(verb(ting(3000, .9), 1.2, .5), 'c03', 6, .14)
    put(whoosh(.6, 250, 5200, .75), 'c04', 18, .6, peak=.7), put(hit(.8), 'c04', 8, .4)
    put(whoosh(.35, 300, 4200, .8), 'c06', 12, .5, peak=.8), put(whoosh(.2, 5000, 900, .2), 'c06', 14, .32, .4)
    put(big_(1.4), 'c06', 27, .95, dk=.6)
    put(filt(noise(1.0), 300, 2600) * env(SR, .02, .35), 'c07', 2, .42), put(crash(.8), 'c07', 3, .28)
    for k in range(5):
        put(whoosh(.16, 1200, 5200, .4), 'c08', 6 + 5 * k, .24, .2 * (k - 2)), put(zap(.2), 'c08', 6 + 5 * k, .06)
    put(hit(.6, .3), 'c10', 4, .35)
    put(sweep(.6, 58, 40) * env(int(.6 * SR), .004, .12), 'c11', 8, .35), put(sweep(.6, 58, 40) * env(int(.6 * SR), .004, .12), 'c11', 26, .35)
    put(verb(bell(116, 2.4), 2, .5), 'c12', 8, .30)
    put(verb(ting(2637, 1.4), 1.6, .5), 'c13', 10, .26), put(charge(1.2, 70, 300), 'c13', 4, .22)
    put(whoosh(1.1, 200, 5200, .8), 'c14', 26, .6, peak=.8)
    for k in range(4):
        put(paper(.4), 'c14', 6 + 6 * k, .16, .5 * (-1) ** k), put(whoosh(.2, 900, 4000), 'c14', 6 + 6 * k, .26, .5 * (-1) ** k)
    put(charge(.5, 80, 420), 'c15', 8, .4)
    put(verb(hit(1.7, 1.1), 1.6, .4), 'c16', 7, 1.0, dk=.7), put(boom(2.4, 1.2), 'c16', 8, .65), put(whoosh(1.2, 300, 3800, .2), 'c16', 12, .4)
    put(crash(1.6), 'c17', 16, .75, dk=.4), put(zap(.6), 'c17', 18, .22), put(zap(.5), 'c17', 30, .16, .4)
    put(verb(growl(1.8, 34), 2, .5), 'c18', 34, .45)
    # D
    put(charge(dur('d01', 'd02', 'd03'), 40, 200), 'd01', 0, .50)
    put(wind(dur('d02')), 'd02', 0, .3)
    put(whoosh(.7, 200, 2400, .4), 'd04', 13, .55), put(wind(1.2, 300, 1500), 'd04', 18, .4)
    put(verb(boom(1.6, 1.3), 1.5, .3), 'd05', 14, .85, dk=.5), put(beam((31 + S['d06'].n) / 24), 'd05', 14, .60)
    put(big_(1.0), 'd05', 18, .5), put(hit(1.2), 'd06', 8, .7)
    # d07: only a heartbeat
    put(sweep(.5, 55, 38) * env(int(.5 * SR), .004, .11), 'd07', 12, .30), put(sweep(.5, 55, 38) * env(int(.5 * SR), .004, .11), 'd07', 19, .22)
    put(verb(boom(5.0, 1.7), 3.2, .5), 'd08', 1, 1.0, dk=.7), put(filt(noise(3.0), 30, 260) * env(3 * SR, .05, 1.2), 'd08', 2, .6), put(crash(2.4), 'd08', 14, .28)
    put(wind(dur('d09', 'd10'), 120, 600), 'd09', 0, .26, bus=amb)
    put(sweep(2.2, 220, 40, .6) * env(int(2.2 * SR), .05, .9), 'd09', 44, .25)
    put(verb(hit(.5, .3), 1.8, .6), 'd10', 6, .22)
    put(filt(noise(dur('d11')), 30, 160), 'd11', 0, .12)
    put(verb(ting(1865, 2.0), 2.4, .6), 'd12', 18, .30), put(wind(dur('d12'), 120, 500), 'd12', 0, .14, bus=amb)
    put(charge(dur('d13', 'e01'), 50, 300), 'd13', 0, .55)
    # E
    put(beam(.95), 'e01', 8, .6), put(verb(hit(1.8, 1.0), 1.6, .35), 'e02', 5, 1.0, dk=.7), put(boom(2.0, 1.4), 'e02', 5, .6), put(crash(), 'e02', 6, .35)
    put(beam(dur('e03', 'e04') + 9 / 24, 58), 'e03', 0, .48), put(big_(1.2), 'e03', 0, .6)
    put(whoosh(.3, 500, 5200, .6), 'e05', 9, .5, peak=.6), put(hit(.5, .15), 'e05', 9, .5), put(whoosh(.9, 3000, 300, .1), 'e05', 10, .4, .5), put(verb(boom(2.6, 1.2), 2.4, .5), 'e05', 16, .6, .5)
    put(wind(dur('e06', 'e07', 'e08', 'e09'), 120, 600), 'e06', 0, .20, bus=amb)
    put(verb(ting(3100, 1.2), 1.6, .5), 'e08', 50, .22)
    put(big_(1.0, .5), 'e09', 26, .7, dk=.3), put(verb(charge(.9, 160, 900), 1.6, .5), 'e09', 26, .26), put(shimmer(1.0), 'e09', 28, .14)
    # F
    for k, f in enumerate((8, 18, 26, 34, 42, 50)):
        put(filt(noise(.25), 200, 1800) * env(int(.25 * SR), .02, .07), 'f01', f, .22, .15 * (3 - k)), put(hit(.4, .2), 'f01', f + 5, .16)
    put(steps(dur('f02'), 2.6, 40, 260, 4), 'f02', 0, .55)
    for k in range(12):
        put(slidewhistle(.55, 1500 - 40 * k, 500), 'f03', 1 + 2.4 * k, .05, rng.uniform(-.8, .8)), put(boom(1.2, .8), 'f03', 9 + 2.2 * k, .20, rng.uniform(-.7, .7))
    put(steps(dur('f04'), 13, 40, 420, 4), 'f04', 0, .50)
    for f, p in ((6, -.4), (20, .1), (34, -.2), (44, .5)):
        put(verb(boom(1.5, 1.0), 1.2, .25), 'f04', f, .50, p, dk=.2)
    put(whoosh(.35, 400, 4200, .9), 'f05', 12, .5, peak=.9), put(verb(sweep(.4, 1100, 420, .5) * env(int(.4 * SR), .001, .09) + hit(1.5, .4), 1.6, .4), 'f05', 12, 1.0, dk=.6)
    put(slidewhistle(.7, 700, 2600), 'f05', 13, .12, .4), put(verb(ting(3900, .9), 1.6, .5), 'f05', 26, .16, .5)
    put(slice_(.6), 'f06', 12, .75, dk=.4), put(whoosh(.4, 2400, 400, .2), 'f06', 14, .4, -.6), put(whoosh(.4, 2400, 400, .2), 'f06', 14, .4, .6), put(boom(1.4), 'f06', 28, .4)
    put(pop_(), 'f07', 12, .9), put(big_(1.2, .5), 'f07', 12, .7, dk=.5), put(crash(1.0), 'f07', 17, .5, .4)
    put(steps(dur('f08'), 8, 35, 240, 2), 'f08', 0, .75)
    for f, p in ((3, -.6), (13, .6), (24, -.5), (33, .5)):
        put(boom(1.4, 1.0), 'f08', f, .42, p, dk=.15)
    put(steps(dur('f09', 'f10'), 7, 120, 900, 2), 'f09', 0, .35), put(wind(dur('f09', 'f10', 'f11'), 300, 1600), 'f09', 0, .28)
    for k, f in enumerate((5, 12, 20, 28, 36, 44, 52)):
        put(boom(1.4, 1.0), 'f09', f, .40, .6 * (-1) ** (k + 1), dk=.12)
    put(charge(22 / 24, 60, 260), 'f11', 0, .4), put(whoosh(.9, 160, 6000, .35), 'f11', 22, .9, dk=.5, peak=.25), put(boom(1.8, 1.2), 'f11', 22, .6)
    put(wind(dur('f12'), 400, 2600), 'f12', 0, .40)
    for k in range(22):
        put(whoosh(.35, 3400, 500, .35), 'f12', 3 + 3.2 * k, .24, rng.uniform(-.9, .9))
    for f, p in ((20, .6), (33, -.6), (47, .5), (60, -.5)):
        put(verb(boom(1.5, 1.0), 1.2, .3), 'f12', f, .50, p, dk=.15)
    put(shimmer(dur('f13', 'f14')), 'f13', 10, .16), put(charge(dur('f14', 'f15'), 60, 700), 'f14', 0, .36)
    put(whoosh(1.8, 200, 5200, .9), 'f15', 44, .5, peak=.9)
    put(verb(boom(4.0, 1.5), 3.0, .45), 'f16', 0, .85, dk=.4), put(verb(bell(69, 3), 2.6, .5), 'f16', 26, .55), put(hit(1.2), 'f16', 26, .5)
    put(charge(dur('f18', 'f19'), 80, 900), 'f18', 0, .42), put(whoosh(1.7, 160, 6500, .97), 'f19', 45, .7, peak=.97)
    # f20: the pen on the chart, then the line goes up
    put(filt(noise(27 / 24), 2500, 6000), 'f20', 0, .025), put(sweep(.45, 300, 3000, 2) * np.linspace(.1, 1, int(.45 * SR)), 'f20', 30, .12)
    put(verb(boom(6.0, 1.8), 3.6, .5), 'f21', 0, 1.0, dk=.35), put(filt(noise(3.2), 40, 1800) * env(int(3.2 * SR), .04, 1.2), 'f21', 0, .55), put(verb(ting(1109, 2.5), 3, .6), 'f21', 2, .2), put(shimmer(2.4), 'f21', 24, .14)
    # G
    for k in range(16):                                        # birds
        f0 = rng.uniform(2600, 4200)
        put(verb(sum(np.pad(sweep(.07, f0 * r, f0 * r * 1.25) * env(int(.07 * SR), .01, .03), (int(q * SR), int((.4 - q) * SR)))[:int(.45 * SR)] for q, r in ((0, 1), (.10, 1.12), (.21, .94))), 1.5, .5), 'g01', 10 + k * 27 + rng.uniform(0, 14), .045, rng.uniform(-.8, .8), bus=amb)
    put(city(dur('g01', 'g02', 'g03', 'g04', 'g05', 'g06')), 'g01', 0, .06, bus=amb)
    put(slidewhistle(20 / 24, 2300, 420), 'g02', 0, .20)
    put(verb(sweep(.22, 240, 1100, .6) * env(int(.22 * SR), .004, .07) + .6 * filt(noise(.22), 500, 4000) * env(int(.22 * SR), .002, .04), .8, .3), 'g02', 20, .60)
    for k in range(8):                                         # it is shouting
        put(sweep(.07, rng.uniform(1500, 2200), rng.uniform(1300, 2400)) * env(int(.07 * SR), .005, .03), 'g03', 2 + 4.5 * k, .05, .1)
    put(verb(ting(3300, 1.2), 1.6, .5), 'g06', 18, .30)
    # H
    put(filt(noise(dur('h01', 'h02')), 30, 110), 'h01', 0, .10)
    for i, f in enumerate((14, 42, 48, 56, 60)):
        put(verb(boom(1.6, .9), 2.2, .5), 'h02', f, .30 + .04 * i, .3 * ((i + 1) // 2) * (-1) ** i)
    put(verb(boom(3.0, 1.5), 2.6, .5), 'h02', 86, .55)


def knock(w=1.0):
    """A blow stopped by a forearm: wood and cloth, with a short ring."""
    n = int(.22 * SR)
    return (sweep(.22, 420 * w, 150, .3) * env(n, .001, .03) + .8 * filt(noise(.22), 700, 5200) * env(n, .001, .012) + .25 * ting(1900 * w, .22)[:n])


def smack(i=0, w=1.0):
    """One of many: short, dry, a different body each time."""
    n = int(.22 * SR)
    return (1.0 * sweep(.22, (190, 230, 165, 210)[i % 4] * w, 55, .35) * env(n, .001, .045) + .9 * filt(noise(.22), 500, (5200, 7400, 4300, 6500)[i % 4]) * env(n, .0008, .016))


def strike(u, s, t, p, g, i=0):
    """One hero's blow, in their own voice."""
    d = .22 if g > .5 else 0
    put(whoosh(.15, 700, 5000, .9), s, t, g * .4, p, peak=.9)
    if u == 'bonk':
        put(verb(sweep(.3, 900, 340, .5) * env(int(.3 * SR), .001, .07) + hit(1.2, .3), 1, .25), s, t, g, p, dk=d)
    elif u in ('swordcat', 'toshi', 'michi', 'floki'):
        put(slice_(.35), s, t, g * .75, p, dk=d), put(smack(i, 1.1), s, t, g * .5, p)
    elif u == 'popcat':
        put(pop_(), s, t, g * .9, p), put(verb(hit(.9, .35), .9, .3), s, t, g * .7, p, dk=d)
    elif u == 'thisisfine':
        put(fire_(.7), s, t - 3, g * .6, p), put(smack(i, .8), s, t, g * .7, p, dk=d)
    elif u == 'pudgy':
        put(ting(2900 + 200 * (i % 3), .8), s, t, g * .22, p), put(hit(.9, .3), s, t, g * .8, p, dk=d), put(crash(.4), s, t + 1, g * .25, p)
    elif u in ('moodeng', 'slerf', 'goat', 'cate'):
        put(verb(hit(1.6, .6), 1.2, .3), s, t, g, p, dk=d), put(boom(1.0, 1.1), s, t, g * .5, p)
    else:
        put(smack(i, .9), s, t, g, p, dk=d), put(boom(.6, 1.2), s, t, g * .3, p)
    put(paper(.4), s, t + 2, g * .14, -p)


def flurry(s, g=.62, air=.22):
    """Every blow of a reviewed fight, from its own hit table."""
    H = S[s].HITS
    for i, (f, q) in enumerate(sorted(H.items())):
        pose = next(e[1] for e in S[s].SHEET[q[2]] if e[0] == f)
        p = .3 * (-1) ** i
        put(whoosh(.13, 900, 5200, .85), s, f, air, -p, peak=.9)
        put(knock(1 + .1 * (i % 3)) if 'block' in pose else smack(i), s, f, g, p, dk=.16)


def fights():
    # the roof, first half
    for i, f in enumerate(S['c05'].N):
        put(whoosh(.13, 1000 + 160 * (i % 4), 6200, .6), 'c05', f, .50, .35 * (-1) ** i, peak=.6)
        if i % 3 == 2:
            put(whoosh(.10, 5200, 1400, .3), 'c05', f, .22, .5)
    for i, f in enumerate(S['c5a'].PUNCH):
        put(whoosh(.20, 260, 3800, .8), 'c5a', f, .62, .5 * (-1) ** i, peak=.8)
    flurry('c5b', .60)
    put(verb(hit(1.3, .6) + .5 * ting(1500, .6), 1.3, .35), 'c5b', 27, .85, dk=.5)
    put(whoosh(.25, 300, 2600), 'c7a', 0, .35), put(hit(1.2, .4), 'c7a', 6, .65, .4), put(crash(.8), 'c7a', 6, .28, .4)
    put(charge(.28, 90, 420), 'c7a', 6, .3), put(big_(1.5), 'c7a', 13, .90, .3, dk=.5), put(crash(1.1), 'c7a', 14, .34, .4), put(whoosh(.8, 200, 5600, .3), 'c7a', 13, .6)
    for i in range(10):
        f, p = 2 + 4 * i, .11 * (i * 37 % 13 - 6)
        put(verb(smack(i, 1.2) + .5 * knock(1.2), .9, .3), 'c7b', f, .72, p, dk=.22), put(boom(.6, 1.3), 'c7b', f, .26, p)
        put(whoosh(.12, 2400, 8200, .5), 'c7b', f + 2, .30, -p)
    flurry('c7c', .66)
    put(big_(1.7, 1.0), 'c7c', 34, 1.0, dk=.7), put(boom(1.4, 1.3), 'c7c', 34, .45)
    flurry('c9a', .74)
    for i, f in enumerate(S['c9a'].N):
        put(whoosh(.10, 3800, 900, .3), 'c9a', max(0, f - 2), .20, .5 * (-1) ** i)
    put(big_(1.6, 1.0), 'c9a', 38, .95, dk=.6)
    # up in the air
    put(verb(hit(1.5, .6), 1.2, .3), 'cga', 4, .85, dk=.5), put(whoosh(1.2, 200, 6000, .4), 'cga', 4, .7), put(crash(.8), 'cga', 5, .25)
    flurry('cgb', .58, .14)
    put(wind(dur('cgb', 'cgc', 'cgd', 'cge'), 400, 2600), 'cgb', 0, .26)
    for i in range(7):
        put(boom(.8, 1.2), 'cgb', 4 + 8 * i, .30, .2 * (-1) ** i)
    for i in range(8):
        put(verb(boom(1.0, 1.1), 1.8, .5), 'cgc', max(0, 3 * i - 2), .34, .4 * np.sin(i * 2.3), dk=.10)
    put(charge(.95, 90, 1100), 'cgd', 0, .55), put(zap(.5), 'cgd', 2, .14), put(zap(.4), 'cgd', 12, .18)
    put(whoosh(.30, 200, 5200, .95), 'cge', 7, .6, peak=.95), put(verb(hit(1.9, 1.2), 1.8, .45), 'cge', 7, 1.0, dk=.8), put(boom(2.6, 1.3), 'cge', 8, .75), put(whoosh(1.3, 5200, 260, .1), 'cge', 21, .55, .5)
    # the street
    for i, (u, y, t, q, p) in enumerate(S['bfa'].ROW):
        pn = .3 * (-1) ** i
        put(whoosh(.16, 600, 5000, .9), 'bfa', t, .30, pn, peak=.9)
        if u == 'bonk':
            put(verb(sweep(.3, 900, 340, .5) * env(int(.3 * SR), .001, .07) + hit(1.2, .3), 1, .25), 'bfa', t, .80, pn, dk=.25)
        elif u == 'swordcat':
            put(slice_(.35), 'bfa', t, .60, pn, dk=.2)
        elif u == 'popcat':
            put(pop_(), 'bfa', t, .70, pn), put(hit(.9, .3), 'bfa', t, .45, pn, dk=.25)
        elif u == 'thisisfine':
            put(whoosh(.5, 160, 2200, .3), 'bfa', t, .50, pn), put(smack(i), 'bfa', t, .5, pn)
        else:
            put(smack(i, .9) + .6 * np.pad(hit(1.0, .18), (0, int(.22 * SR)))[:int(.22 * SR)], 'bfa', t, .80, pn, dk=.25)
        put(paper(.4), 'bfa', t + 2, .10, -pn)
    put(steps(dur('bfa'), 11, 60, 600, 2), 'bfa', 0, .26)
    flurry('bfb', .72)
    for i in range(5):
        put(slice_(.3), 'bfc', 3 + 3 * i, .50, .5 * (-1) ** i, dk=.12)
    for i in range(5):
        put(paper(.6), 'bfc', 14 + i // 2, .18, .3 * (-1) ** i)
    put(verb(ting(2600, .9), 1.2, .5), 'bfc', 15, .30)
    for i, (f, w) in enumerate(((3, 1.5), (10, 1.0), (17, .9))):
        put(big_(w, .5), 'bfd', f, .75, .3 * (i - 1), dk=.3), put(whoosh(.2, 300, 3600, .9), 'bfd', f, .35, peak=.9)
    put(slice_(.3), 'bfd', 10, .30)
    put(whoosh(.3, 300, 4600, .9), 'bff', 6, .5, peak=.9)
    flurry('bff', .8)
    # the relays: every blow has its owner's sound, big ones shake the room, and whoever is thrown is heard flying
    for s_ in ('bg1', 'bg2'):
        Q = core.make(s_)
        for i, (t, u, main) in enumerate(sorted((q['t'], u, bool(q['main'])) for u, K in Q.BEATS.items() for q in K if q['who'] != '-')):
            strike(u, s_, t, float(np.clip(Q.hero(u, t)[0][0] / 9, -.7, .7)), (.86 if main else .30), i)
        for by in Q.PASS.values():
            for (t0, _), (t1, _) in zip(by['by'], by['by'][1:]):
                if t1 - t0 > 5:
                    put(whoosh((t1 - t0) / 24, 500, 3400, .7), s_, t0, .30, .4 * (-1) ** t0, peak=None)
        for t in Q.IMPACT:
            put(boom(.8, 1.3), s_, t if isinstance(t, (int, float)) else t[0], .40, dk=.25)
        put(steps(dur(s_), 11, 60, 600, 2), s_, 0, .20)
    put(charge(1.0, 90, 1200), 'bg2', 146, .5), put(zap(.5), 'bg2', 160, .16)
    put(verb(hit(2.0, 1.3), 1.8, .45), 'bg2', 170, 1.0, dk=.8), put(boom(2.8, 1.4), 'bg2', 171, .8), put(crash(1.8), 'bg2', 172, .4), put(whoosh(1.4, 5200, 240, .1), 'bg2', 172, .5)
    for i in range(6):
        put(paper(1.2), 'bg2', 180 + 6 * i, .13, .6 * np.sin(2.3 * i))
    # the cross counter
    flurry('c7d', .74)
    put(verb(hit(1.9, .9), 1.8, .45), 'c7d', 14, .95, dk=.5), put(verb(ting(1200, 1.4), 2.0, .6), 'c7d', 15, .22)
    for f in (18, 27):
        put(sweep(.5, 55, 38) * env(int(.5 * SR), .004, .11), 'c7d', f, .42)
    put(whoosh(.8, 240, 2400, .95), 'c7d', 15, .35, peak=None), put(verb(hit(1.9, 1.1), 1.6, .4), 'c7d', 34, 1.0, dk=.6), put(boom(2.0, 1.3), 'c7d', 34, .6), put(crash(1.0), 'c7d', 35, .4)

    # the finale
    def shatter(s, f, g=.6, p=0.0, i=0):
        put(smack(i, .85), s, f, g, p, dk=.14), put(crash(.45), s, f, g * .36, p)
    for i, t in enumerate(sorted(S['f9a'].HG + S['f9a'].HP)):
        shatter('f9a', t, .75, .35 * (-1) ** i, i), put(whoosh(.18, 400, 4600, .9), 'f9a', t, .30, .35 * (-1) ** i, peak=.9)
    put(wind(dur('f9a', 'f9b', 'f9c', 'f9d'), 300, 1800), 'f9a', 0, .26)
    for s_ in ('f9b', 'f9c'):
        for i, t in enumerate(S[s_].HITS_):
            shatter(s_, t, .62 if s_ == 'f9b' else .70, .3 * (-1) ** i, i)
        put(boom(1.0, 1.2), s_, S[s_].HITS_[0], .45)
    for i, t in enumerate(sorted(S['f9d'].HG + S['f9d'].HP)):
        shatter('f9d', t, .58, .5 * (-1) ** i, i)
    put(whoosh(2.4, 200, 2600, .8), 'f9d', 0, .30, peak=.85)
    put(verb(hit(1.8, 1.1), 1.6, .4), 'f9d', 54, 1.0, dk=.6), put(boom(2.2, 1.3), 'f9d', 54, .6), put(crash(1.4), 'f9d', 55, .4)


def read(p, a=0, d=None):
    r = sf.info(p).samplerate
    x, r = sf.read(p, start=int(max(0, a) * r), stop=None if d is None else int((a + d) * r), always_2d=True)
    return resample_poly(x, SR // np.gcd(SR, r), r // np.gcd(SR, r), axis=0) if r != SR else x


def lay(out, x, bar, a=.012, z=.012, g=1.0):
    """x starts `a` seconds before film bar `bar` (its fade-in)."""
    i, j = max(1, int(a * SR)), max(1, int(z * SR))
    x = x.copy()
    x[:i] *= np.linspace(0, 1, i)[:, None]
    x[-j:] *= np.linspace(1, 0, j)[:, None]
    k = int(bar * BAR * SR) - i
    if k < 0:
        x, k = x[-k:], 0
    m = min(len(x), N - k)
    out[k:k + m] += x[:m] * g


def song(stems, full):
    out = np.zeros((N, 2))
    b = lambda s: S[s].b0
    take = lambda p, sb, bars, a, z: read(p, T0 + sb * BAR - a, bars * BAR + a + z)
    lay(out, take(full, 76, 7.75, .05, 1.1), b('o01'), .05, 1.1, 1.3)                          # the opening: the last, biggest chorus; it rings out under the first bars of the fight
    # nothing of the song between the opening and the credits: its hi-hats cloud the score (user, third cut)
    M = cut.M                                                  # film bar (second cut), song bar, how many
    lay(out, take(full, 68, 7.5, .9, 1.4), M(126.0), .9, 1.4, 1.9)                                # credits: "Mama, look up, I'm the light in the sky"
    return out


def slow(x, sec):
    """Smooth a control curve (seconds), fast enough for a mix of minutes."""
    k = 480
    y = x[:len(x) // k * k].reshape(-1, k).mean(1)
    w = np.hanning(max(3, int(sec * SR / k) | 1))
    y = np.convolve(np.pad(y, len(w), 'edge'), w / w.sum(), 'same')[len(w):-len(w)]
    return np.interp(np.arange(len(x)), (np.arange(len(y)) + .5) * k, y)


def ride(x, target, sec=.9, up=9, down=9, floor=-46):
    """Hand on the fader: bring the slow loudness of x to `target` (dB, a curve or a number), by no more than up/down dB."""
    lv = 10 * np.log10(slow((x ** 2).mean(1), sec) + 1e-12)
    g = np.clip(target - lv, -down, up)
    g = np.where(lv < floor, np.minimum(g, up), g)
    return x * (10 ** (slow(g, sec) / 20))[:, None]


def dip(x, k, db=5.0, lo=900, hi=4200):
    """Make room for speech in the band speech lives in, only while someone speaks (k 0..1). The rest of the music goes on untouched."""
    band = sosfiltfilt(butter(1, (lo, hi), 'bandpass', fs=SR, output='sos'), x, axis=0)
    return x - band * ((1 - 10 ** (-db / 20)) * k)[:, None]


def voices():
    out, d = np.zeros((N, 2)), np.zeros(N)
    HARD = dict(y4=1.25, y6=1.25, y7=1.25, y9=1.3, y10=1.35, p8=1.2, p9=1.25)        # shouted lines
    G = dict(NARR=1.0, WHALE=1.25, CROWD=1.2)
    P = dict(p1=-.1, c1=.15, c2=.15, g3=-.25, p8=.25, a5=0)
    for l in script.LINES:
        i, s, at, who = l[:4]
        x, _ = sf.read(f"{os.environ.get('EP', '/root/ep1')}/vo/{i}.wav")
        wet = dict(d11=(2.6, .7), f18=(1.6, .4), f13=(1.4, .35), h02=(2.4, .45), a14=(2.6, .5), d13=(2.4, .4), f17=(1.6, .25), f01=(1.6, .4)).get(s, (.5, .06))
        x = verb(np.pad(x, (0, int(wet[0] * SR))), *wet)
        t, m = int((S[s].f0 / 24 + at) * SR), 0
        m = min(len(x), N - t)
        p = P.get(i, 0)
        x = x * HARD.get(i, 1)
        out[t:t + m, 0] += x[:m] * G.get(who, 1) * np.cos((p + 1) * np.pi / 4) * 1.414
        out[t:t + m, 1] += x[:m] * G.get(who, 1) * np.sin((p + 1) * np.pi / 4) * 1.414
        L = len(x) - int(wet[0] * SR)
        a, z = max(0, t - int(.08 * SR)), min(N, t + L + int(.10 * SR))
        d[a:z] = 1
    d = slow(d, .30)
    return out, d


def job(f):
    globals()[f]()
    return fx.astype(np.float32), amb.astype(np.float32), duck.astype(np.float32)


def rms(x):
    return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)


if __name__ == '__main__':
    score, stems, full, dst = sys.argv[1:]
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    with ProcessPoolExecutor(3, mp_context=mp.get_context('fork')) as ex:       # side by side: half the wait
        jobs, vj = [ex.submit(job, f) for f in ('effects', 'fights')], ex.submit(voices)
        for j in jobs:
            q = j.result()
            fx += q[0]
            amb += q[1]
            duck = np.maximum(duck, q[2])
        vo, vd = vj.result()
    sc = read(score)
    sc = np.pad(sc, ((0, max(0, N - len(sc))), (0, 0)))[:N]
    sg = song(stems, full)
    bars = np.arange(N) / SR / BAR
    M = cut.M
    # the plan of the music's loudness (dB rms), scene by scene: quiet scenes sit back, fights drive, nothing ever drops out
    T = [(0, -28), (11.5, -28), (13, -25), (15, -22), (21.5, -20), (22, -18), (29.5, -18), (30, -19.5), (46, -19), (46.6, -23), (52, -22), (52.4, -19), (57.7, -20), (58.2, -26), (60.4, -25), (61, -19), (64.2, -18.5), (65, -23), (66.7, -21),
         (72.0, -18.5), (72.6, -25), (73.2, -20), (74.8, -26), (75.4, -28), (82.2, -27), (82.6, -21), (87.9, -20.5), (88.4, -27.5), (92.4, -26.5), (93.2, -21), (96.8, -19.5), (106.7, -19), (107.2, -23), (110, -18.5), (112.6, -18.5), (114.3, -18.5), (114.7, -23.5), (115.4, -19), (117.4, -21),
         (118.2, -26.5), (125.4, -26.5), (126.2, -18), (133.3, -18.5), (135.4, -27), (138, -25)]
    tg = np.interp(bars, [M(k) for k, _ in T], [v for _, v in T])
    lvl = lambda x, db: x * 10 ** (db / 20)
    sc = ride(sc, tg, 1.1, 14, 14)
    k = np.zeros(N)                                            # where the song plays it is the song's turn; the score bridges both joins
    for a_, z_ in ((S['o01'].b0, S['o01'].b0 + 7.75), (M(126.0), M(126.0) + 7.6)):
        k[int(a_ * BAR * SR):int(z_ * BAR * SR)] = 1
    k = slow(k, .5)
    sg = ride(sg, -17.5, 2.5, 6, 6)
    mus = sc * (1 - .9 * k)[:, None] + sg
    mus = mus * (10 ** (-(2.5 * vd + 2.0 * np.minimum(1, duck)) / 20))[:, None]              # 2.5 dB under a voice, 2 dB under the biggest hits: felt, not heard
    mus = dip(mus, vd)
    fb = fx * .40
    pk = slow(np.abs(fb).max(1), .02)                           # the effects bus: peaks held in, bodies kept
    fb = fb * np.minimum(1, (.42 / np.maximum(pk, .42)) ** .6)[:, None]
    am = ride(amb * .55, -40, 1.5, 6, 20)
    f = dip(fb * (10 ** (-1.5 * vd / 20))[:, None], vd, 4.0) + am
    vo = ride(vo, -15.5, .5, 12, 12, -40) if False else vo
    up = np.zeros(N)                                           # shouts in the thick of it: that line alone goes up until it stands 4 dB clear (5 dB at most); the battle is not turned down for it
    for l in script.LINES:
        a = int((S[l[1]].f0 / 24 + l[2]) * SR)
        z = min(N, a + int(1.0 * SR))
        d_ = rms(vo[a:z] * VG) - rms((mus + f)[a:z])
        if d_ < 4:
            z = min(N, a + int(sf.info(f"{os.environ.get('EP', '/root/ep1')}/vo/{l[0]}.wav").duration * SR))
            up[max(0, a - int(.05 * SR)):z] = min(5, 4 - d_)
    vo = vo * (10 ** (slow(up, .08) / 20))[:, None]
    mix = mus + f + vo * VG
    mix = sosfiltfilt(butter(2, 28, 'highpass', fs=SR, output='sos'), mix, axis=0)
    mix = np.tanh(mix * 1.05) / 1.05
    e = int(.4 * SR)
    mix[-e:] *= np.linspace(1, 0, e)[:, None]
    sf.write(dst, mix * min(1, .89 / np.abs(mix).max()), SR, subtype='PCM_24')
    print('sound %.2f s | score %.1f song %.1f effects %.1f voices %.1f dB rms' % (N / SR, rms(sc), rms(sg), rms(f), rms(vo * VG)))
    for l in script.LINES:                                      # level of voice over everything else, line by line, and what is left of the bed under it
        s, at = l[1], l[2]
        a = int((S[s].f0 / 24 + at) * SR)
        z = min(N, a + int(1.0 * SR))
        v, o = rms(vo[a:z] * VG), rms((mus + f)[a:z])
        b0 = rms((mus + f)[max(0, a - SR):a])
        print('%-4s %-4s voice %.1f over %.1f dB (%+.1f); music and effects go from %.1f to %.1f' % (l[0], s, v, o, v - o, b0, o), '' if v - o > 3 else ' LOW')
    # holes: 0.4 s windows of music + effects without the voices
    w = int(.4 * SR)
    lv = [(i * .2, rms((mus + f)[int(i * .2 * SR):int(i * .2 * SR) + w]), rms(mus[int(i * .2 * SR):int(i * .2 * SR) + w])) for i in range(int((N / SR - .8) / .2))]
    bad = [(t, a, b) for t, a, b in lv if b < -36 and t > 1.0]
    fall = [(lv[i][0], lv[i][2] - lv[i + 3][2]) for i in range(len(lv) - 3) if lv[i][2] - lv[i + 3][2] > 11]
    print('quietest music window %.1f dB at %.1f s; holes %d %s; sudden falls %s' % (*min((b, t) for t, a, b in lv if 1 < t < N / SR - 3), len(bad), [round(t, 1) for t, _, _ in bad][:40], [(round(t, 1), round(d)) for t, d in fall][:40]))
