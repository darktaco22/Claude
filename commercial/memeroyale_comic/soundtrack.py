"""soundtrack.py OUT.wav : the user's song (stems from demucs) fitted to the cut, plus synthesised effects. No samples.
The song plays small out of the monitor on his desk, grows with the camera and opens up when we are through the glass."""
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

import cut
SR, FPS, BAR = 48000, cut.FPS, cut.BAR
SONG = os.environ.get('SONG', '/root/mrv/song')
T0 = .297
TAIL = 1.6
N = int((cut.TOTAL / FPS + TAIL) * SR)
S = cut.START
rng = np.random.default_rng(12)
out = {k: np.zeros((N, 2)) for k in ('song', 'bed', 'fx')}


def filt(x, lo=None, hi=None, o=2):
    b = butter(o, (lo, hi), 'bandpass', fs=SR, output='sos') if lo and hi else butter(o, lo or hi, 'highpass' if lo else 'lowpass', fs=SR, output='sos')
    return sosfilt(b, x, axis=0)


def noise(d):
    return rng.standard_normal(int(d * SR))


def tt(d):
    return np.arange(int(d * SR)) / SR


def sweep(d, a, b, p=1.0):
    t = tt(d) / d
    return np.sin(2 * np.pi * np.cumsum(a * (b / a) ** (t ** p)) / SR)


def moving(x, f0, f1, q=.5):
    """Noise through a band that slides from f0 to f1 (blocks, overlapped)."""
    n, h = 2048, 1024
    w, y = np.hanning(n), np.zeros(len(x) + n)
    fr = np.fft.rfftfreq(n, 1 / SR)
    for i in range(0, len(x), h):
        u = i / len(x)
        f = f0 * (f1 / f0) ** u if not callable(f0) else f0(u)
        b = x[i:i + n]
        b = np.pad(b, (0, n - len(b)))
        y[i:i + n] += np.fft.irfft(np.fft.rfft(b * w) * np.exp(-.5 * (np.log2(np.maximum(fr, 1) / f) / q) ** 2))
    return y[:len(x)]


def verb(x, d=1.8, wet=.3, lo=200, hi=6000):
    x = np.atleast_2d(x.T).T if x.ndim == 1 else x
    if x.shape[1] == 1:
        x = np.repeat(x, 2, 1)
    n = int(d * SR)
    r = rng.standard_normal((n, 2)) * np.exp(-np.arange(n) / (d * SR / 5.5))[:, None]
    r = filt(r, lo, hi, 1)
    r /= np.sqrt((r ** 2).sum(0))
    x = np.concatenate([x, np.zeros((n, 2))])
    return x + wet * np.stack([fftconvolve(x[:, c], r[:, c])[:len(x)] for c in (0, 1)], 1)


def put(x, f, g=1.0, pan=0.0, bus='fx'):
    """x at film frame f (float), level g of its own peak; pan -1..1 or a curve (a, b)."""
    x = x / (np.abs(x).max() + 1e-9) * g
    if x.ndim == 1:
        p = np.linspace(*pan, len(x)) if isinstance(pan, tuple) else np.full(len(x), float(pan))
        x = np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * 1.2
    k = int(f / FPS * SR)
    if k < 0:
        x, k = x[-k:], 0
    m = min(len(x), N - k)
    if m > 0:
        out[bus][k:k + m] += x[:m]


def curve(keys):
    """Level over the film: [(frame, value), ...], raised cosine between."""
    f = np.arange(N) / SR * FPS
    y = np.full(N, float(keys[0][1]))
    for (a, p), (b, q) in zip(keys, keys[1:]):
        u = np.clip((f - a) / max(1e-6, b - a), 0, 1)
        y = np.where(f >= a, p + (q - p) * (.5 - .5 * np.cos(np.pi * u)), y)
    return y[:, None]


def shape(d, a, tau):
    t = tt(d)
    return np.minimum(1, t / a) * np.exp(-np.maximum(0, t - a) / tau)


def boom(d=2.2, f=46, k=1.0):
    t = tt(d)
    return np.tanh((np.sin(2 * np.pi * (f * t + 60 * .05 * (1 - np.exp(-t / .05)))) * np.exp(-t / (d * .28)) + .35 * filt(noise(d), None, 420) * np.exp(-t / .12)) * 1.6 * k)


def whoosh(d, a, b, peak=.6, q=.6):
    t = tt(d) / d
    e = np.where(t < peak, (t / peak) ** 2.2, ((1 - t) / (1 - peak)) ** 1.5)
    return moving(noise(d), a, b, q) * e


def ping(f, d=.5, k=2.01, br=.5):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t + br * np.sin(2 * np.pi * f * k * t) * np.exp(-t / (d * .12)))) * np.exp(-t / (d * .22))


# --------------------------------------------------------------------------------------------- the song
def stem(n):
    x, r = sf.read(f'{SONG}/stems/htdemucs/song/{n}.wav', always_2d=True)
    return resample_poly(x, SR // np.gcd(SR, r), r // np.gcd(SR, r), axis=0) if r != SR else x


ST = {n: stem(n) for n in ('drums', 'bass', 'other', 'vocals')}
hi = filt(ST['drums'], 5200, None, 2)
ST['drums'] = ST['drums'] - .78 * hi                              # kick, snare and brass stay, the hats go


def bars(names, sb, n, pre=.0, post=.0):
    a, b = int((T0 + sb * BAR - pre) * SR), int((T0 + (sb + n) * BAR + post) * SR)
    x = sum(ST[s][a:b] for s in names).copy()
    i, j = max(1, int(max(pre, .008) * SR)), max(1, int(max(post, .008) * SR))
    x[:i] *= np.linspace(0, 1, i)[:, None]
    x[-j:] *= np.linspace(1, 0, j)[:, None] ** 1.5
    return x


def walkon(sb, n):
    """The bass line of the bar before, for the beats where the song's bass rests: nothing falls into a hole under the pictures."""
    q = BAR / 4
    b = ST['bass']
    lv = lambda k: np.sqrt((b[int((T0 + k * q) * SR):int((T0 + (k + 1) * q) * SR)] ** 2).mean() + 1e-12)
    y = np.zeros((int(n * BAR * SR) + 1, 2))
    i = 0
    while i < int(n * 4):
        k = int(sb * 4) + i
        if lv(k) < .012 and lv(k - 4) > .08:
            j = 1
            while i + j < int(n * 4) and lv(k + j) < .012 and lv(k + j - 4) > .08:
                j += 1
            a = int((T0 + (k - 4) * q) * SR)
            x = b[a:a + int(j * q * SR)].copy()
            e = int(.012 * SR)
            x[:e] *= np.linspace(0, 1, e)[:, None]
            x[-e:] *= np.linspace(1, 0, e)[:, None]
            o = int(i * q * SR)
            m = min(len(x), len(y) - o)
            y[o:o + m] += x[:m]
            i += j
        else:
            i += 1
    print('bass walks on', sb, 'for', round(float((np.abs(y).max(1) > .01).mean() * n * 4), 1), 'beats')
    return y


def lay(x, sec, g=1.0, bus='song'):
    k = int(sec * SR)
    if k < 0:
        x, k = x[-k:], 0
    m = min(len(x), N - k)
    out[bus][k:k + m] += x[:m] * g


ALL = ('drums', 'bass', 'other', 'vocals')
D = cut.DROP / FPS
pre = D / BAR                                                     # bars of film before the drop
small = bars(ALL, 76 - pre, pre)
sp = np.tanh(filt(small.mean(1), 420, 3600, 2) * 2.4) * .5          # a cheap speaker, one channel
room = verb(sp, .5, .35, 300, 5000)[:len(sp)]
f = np.arange(len(sp)) / SR * FPS
near = np.interp(f, [0, 60, 150, 216, 262, cut.DROP], [.14, .17, .27, .46, .62, .2])
w = np.interp(f, [0, 150, 216, 268], [0, .05, .25, .9])[:, None]       # the nearer, the fuller
lay((room * (1 - w) + (.35 * room + .9 * filt(small, None, 9000, 1)) * w) * near[:, None], 0, 1.0)
H_ = cut.HIT / FPS
awe = bars(('other', 'vocals', 'bass'), 88, 1.6 if cut.ADV else 3.0, .05, 1.4 if cut.ADV else .5)
if cut.BATTLE:                                                   # twelve bars of the song as it is, from the drop to his landing
    x = bars(ALL, 76, 12, .0, .03)
    f = D * FPS + np.arange(len(x)) / SR * FPS
    w2, go = S['war2'], S['war4'] + 35
    u = np.interp(f, [w2 + 2, w2 + 16, S['war3'], go - 6, go], [0, 1, .8, .25, 0])[:, None]      # the hum of the net swallows the music, he goes up, it is back
    w_ = walkon(76, 12) * .7
    w_[:int(5.9 * BAR * SR)] = 0                                 # before the storm the climbs do it
    x[:len(w_)] += w_[:len(x)]
    lay(x * (1 - u) + filt(x, None, 420, 2) * u * 1.25, D, .92)
else:
    lay(bars(ALL, 76, 4, .0, .03), D, .92)
lay(verb(awe, 3.0, .55)[:len(awe) + SR], H_ - .05, 1.05)
if not cut.ADV:
    L = (cut.TOTAL - S['walk']) / FPS / BAR
    B0 = 60 if cut.BATTLE else 80
    x = bars(('drums', 'bass', 'other'), B0, L, .0, .03)
    lay(x, S['walk'] / FPS, .74)
    lay(walkon(B0, L), S['walk'] / FPS, .60)
    lay(bars(('vocals',), B0, L, .0, .03), S['walk'] / FPS, .30)
    end = bars(ALL, 88, .9, .0, 1.2)
    lay(verb(end, 2.5, .4)[:int(TAIL * SR)], cut.TOTAL / FPS, .8)

# --------------------------------------------------------------------------------------------- the room
d = S['dive'] / FPS + 1.6
hum = .5 * np.sin(2 * np.pi * 120 * tt(d)) + .25 * np.sin(2 * np.pi * 240.3 * tt(d)) + 2.0 * filt(noise(d), 90, 620, 1)
out['bed'][:len(hum)] += (hum * .018)[:, None]
st = np.stack([filt(noise(d), None, 190), filt(noise(d), None, 190)], 1)     # the city behind the blinds
out['bed'][:len(st)] += st * .085
car = moving(noise(4.2), lambda u: 260 + 500 * np.exp(-((u - .5) / .22) ** 2), 0, .8) * np.hanning(int(4.2 * SR)) ** 1.5
put(car, 34, .055, (-.9, .8), 'bed')
for k in range(0, 9):                                              # a clock on the wall
    c = filt(noise(.03), 1800, 5200) * np.exp(-tt(.03) / .004)
    put(verb(c, .35, .5)[:int(.4 * SR)], 10 + 24 * k, .030 if k % 2 else .022, 0, 'bed')
for a, g in ((66, .05), (71, .035)):                                 # the lamp's spring, the chair
    put(verb(filt(np.sign(sweep(.34, 190, 260)) * np.hanning(int(.34 * SR)) ** 2 * (.5 + .5 * np.sign(np.sin(2 * np.pi * 43 * tt(.34)))), 300, 2400), .4, .4), a, g, -.4, 'bed')
k = int(S['dive'] / FPS * SR)
m = curve([(0, 1), (S['dive'] + 4, 1), (S['dive'] + 48, .0)])
out['bed'] *= m
# --------------------------------------------------------------------------------------------- through the pixels
q = S['dive']
t = tt(2.95)
buzz = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(60 * 2 ** (t / 2.95 * 1.6)) / SR)) * (t / 2.95) ** 2.2
put(filt(buzz, 90, 2600), q - 4, .17)
put(whoosh(3.1, 180, 5200, .93, .7), cut.DROP - 3.1 * FPS + 4, .34)
put(sweep(2.6, 55, 440, 1.6) * (tt(2.6) / 2.6) ** 2.5, cut.DROP - 2.6 * FPS, .22)
for i in range(46):                                               # single lamps of the screen ring as they pass
    u = (i / 46) ** .6
    put(ping(440 * 2 ** (rng.choice([0, 3, 5, 7, 10, 12, 15, 17]) / 12 + 1), .35), q + 6 + 62 * u, .035 + .06 * u, rng.uniform(-.9, .9))
put(verb(boom(2.6, 41, 1.3), 1.6, .25), cut.DROP, .74)
put(verb(filt(noise(1.2), 1500, 9000) * shape(1.2, .002, .16), 1.5, .5), cut.DROP, .22)
# --------------------------------------------------------------------------------------------- the ride
r0, r1 = cut.DROP, S['ride'] + 144
d = (r1 - r0) / FPS + .3
wind = moving(noise(d), lambda u: 500 + 900 * u + 260 * np.sin(u * 19), 0, .9) * np.minimum(1, tt(d) / .3)
put(wind * (.5 + .5 * (tt(d) / d)), r0, .17)
for i, a in enumerate(np.arange(r0 + 8, r1 - 10, 7.4)):              # ribs of the pipe flick past
    put(whoosh(.34, 900, 260, .45, .5), a, .13, ((-.9, .9), (.9, -.9))[i % 2])
for i in range(60):
    put(ping(520 * 2 ** (rng.choice([0, 2, 5, 7, 9, 12, 14]) / 12), .16, 3.5, 2), r0 + rng.uniform(4, r1 - r0), .030, rng.uniform(-1, 1))
put(whoosh(1.5, 300, 7000, .94, .8), r1 - 1.5 * FPS + 1, .36)
for b in (2, 4, 6) if cut.BATTLE else (2,):                       # the song's bass rests for three beats in every second bar: a climb fills the hole and lands on the next bar
    e = cut.DROP + b * BAR * FPS
    d = .92 * BAR
    t = tt(d) / d
    put(filt(np.tanh(1.5 * sweep(d, 49, 98, 1.6)), None, 700) * (.55 + .45 * t) * np.minimum(1, t / .06) * np.minimum(1, (1 - t) / .03), e - d * FPS, .34)
    put(whoosh(d, 260, 6200, .95, .7), e - d * FPS, .85, (-.35, .35))
    put(verb(boom(1.5, 49, 1.2), 1.1, .25), e, .42)
if cut.BATTLE:
    def clash(f0, g, pan, heavy):
        x = boom(.5, 74 if heavy else 92, 1.4) * .8 + .0
        y = filt(noise(.22), 500, 5200) * shape(.22, .001, .03)
        x[:len(y)] += y * 1.1
        m = ping(rng.choice([740, 880, 988]), .5, 1.47, 2.2)
        x[:len(m)] += .22 * m[:len(x)]
        put(verb(x, .7, .18), f0, g, pan)
    o = S['war1']
    put(whoosh(2.0, 2400, 240, .55, .7), o, .38, (-.4, .5))               # out of the sky
    put(verb(boom(1.8, 46, 1.1), 1.4, .3), o, .5)
    d = (S['war2'] - o) / FPS + .8
    roar = np.stack([moving(noise(d), lambda u: 620 + 260 * np.sin(5 * u), 0, .55) + .5 * moving(noise(d), 1500, 1700, .4) for _ in (0, 1)], 1)     # thousands on the stands
    roar *= np.interp(np.arange(len(roar)) / SR * FPS, [0, 14, 60, 88, 100], [0, .5, 1, 1, 0])[:, None]
    put(roar, o, .15)
    for i in range(60):                                          # twelve pairs of feet on grass and stone
        a = rng.uniform(16, 74)
        put(filt(noise(.10), 60, 700) * shape(.10, .002, .02), o + a, .04 + .07 * a / 74, rng.uniform(-.9, .9))
    for h, heavy in ((4, 0), (7, 1), (11, 1), (17, 0), (20, 1), (23, 0), (27, 1)):           # c5b: the frames of its blows
        clash(o + 50 + h, .50 if heavy else .42, .25 if heavy else -.25, heavy)
        put(whoosh(.20, 700, 2600, .8, .5), o + 50 + h - 4.2, .16, -.2)
    o = S['war2']
    d = (S['fall'] - o) / FPS
    t = tt(d)
    k = t / d
    hum = sum(a * np.sin(2 * np.pi * np.cumsum(h * 49 * (1 + .9 * k ** 2)) / SR + 2.2 * np.sin(2 * np.pi * (.7 + 3 * k) * t)) for h, a in ((1, 1), (2.01, .6), (3.02, .35), (5.03, .16)))
    put(filt(np.tanh(1.4 * hum), 40, 1800) * (.25 + .75 * k) * np.minimum(1, t / .5), o + 6, .24)
    put(whoosh(d, 160, 3800, .9, .8), o + 10, .34, (-.3, .3))
    for i in range(70):                                          # cubes click loose and go
        a = (rng.random() ** .7) * d * FPS
        put(ping(rng.choice([784, 1046, 1318, 1568, 2093]) * (1 + .3 * a / d / FPS), .16, 2.76, 1.2), o + 8 + a, .035, rng.uniform(-.9, .9))
    put(verb(boom(2.2, 38, 1.4), 1.8, .4), S['war3'] - 2, .6)
    for i in range(3):
        put(verb(filt(noise(.9), 300, 3000) * shape(.9, .004, .18), 2.0, .8), S['war3'] + 9 + 17 * i, .11, (-.7, .6, .1)[i])
    g = S['war4'] + 35
    put(sweep(.22, 300, 900) * np.hanning(int(.22 * SR)), g - 4, .10)
    put(verb(sweep(1.15, 260, 2600, .7) * np.linspace(1, .2, int(1.15 * SR)) ** 1.4, 1.0, .4), g, .15, (-.3, .2))
    put(whoosh(1.3, 400, 6500, .5, .7), g - 3, .44)
    put(verb(boom(1.6, 52, 1.2), 1.2, .3), g, .60)
    o = S['fall']
    d = 78 / FPS
    put(moving(noise(d), lambda u: 600 + 1100 * u + 300 * np.sin(u * 23), 0, .9) * (.6 + .4 * np.sin(2 * np.pi * 2.3 * tt(d))), o, .20)
    for i, a in enumerate(np.arange(4, 74, 7.4)):
        put(whoosh(.32, 1000, 280, .45, .5), o + a, .13, ((-.9, .9), (.9, -.9))[i % 2])
    put(whoosh(1.3, 300, 7000, .94, .8), S['land'] - 1.3 * FPS + 1, .36)
# --------------------------------------------------------------------------------------------- landing
t = tt(1.6)
put(filt(np.sin(2 * np.pi * 98 * t + 2.5 * np.sin(2 * np.pi * 49.4 * t)) * np.hanning(len(t)) ** .6, None, 2200), S['land'], .15)
put(whoosh(.42, 2600, 500, .8, .5), cut.HIT - 9, .25)
put(sweep(.38, 980, 330) * np.hanning(int(.38 * SR)), cut.HIT - 9, .05)
put(boom(.9, 58, 1.2), cut.HIT, .62)
put(filt(noise(.3), 200, 2600) * shape(.3, .002, .05), cut.HIT, .30)
for i in range(44):                                               # cubes of light patter down round him
    a = cut.HIT + rng.gamma(2.0, 5.5)
    put(ping(rng.choice([1046, 1318, 1568, 2093, 2637, 3136]), .22, 2.76, 1.2), a, .06 * np.exp(-(a - cut.HIT) / 22) + .012, rng.uniform(-.9, .9))
put(verb(sweep(.5, 1800, 120) * np.linspace(1, 0, int(.5 * SR)), 1.0, .5), cut.HIT + 7, .10)
# --------------------------------------------------------------------------------------------- the hall: air, far voices of machines, games calling
a, b = S['land'], (S['leap'] if cut.ADV else cut.TOTAL)
d = (b - a) / FPS + (.4 if cut.ADV else TAIL)
air = np.stack([moving(noise(d), lambda u: 420, 0, 1.1), moving(noise(d), lambda u: 470, 0, 1.1)], 1)
k = int(a / FPS * SR)
n = min(len(air), N - k)
out['bed'][k:k + n] += air[:n] / air.std() * .010
mur = np.zeros((int(d * SR), 2))                                   # a crowd with no words: syllable-sized bursts through vowel bands
for i in range(int(d * 22)):
    l = rng.uniform(.08, .22)
    p = rng.uniform(105, 250)
    tv = tt(l)
    v = np.tanh(3 * np.sin(2 * np.pi * p * tv * (1 + .04 * np.sin(20 * tv)))) * np.hanning(len(tv))
    v = filt(v, rng.uniform(380, 700), rng.uniform(1100, 2200), 1)
    j = rng.integers(0, len(mur) - len(v))
    pn = rng.uniform(.15, .85)
    mur[j:j + len(v)] += v[:, None] * np.array([1 - pn, pn]) * rng.uniform(.3, 1)
mur = verb(mur, 2.4, 1.6, 250, 3200)[:n]
out['bed'][k:k + n] += mur / mur.std() * .012
penta = [0, 3, 5, 7, 10, 12]
for i in range(26):                                               # arcade calls from the shops, far off
    base = 440 * 2 ** (rng.choice(penta) / 12)
    z = np.concatenate([np.sign(np.sin(2 * np.pi * base * 2 ** (rng.choice(penta) / 12) * tt(.07))) * np.linspace(1, .3, int(.07 * SR)) for _ in range(rng.integers(3, 7))])
    put(verb(filt(z, 300, 3800), 2.2, 1.3), S['reveal'] + rng.uniform(0, b - S['reveal'] - 30), .020, rng.uniform(-.9, .9), 'bed')


def step(g, heavy=False):
    x = filt(noise(.16), 70, 900 if heavy else 1500) * shape(.16, .003, .022) + .7 * sweep(.16, 120, 60) * shape(.16, .002, .03)
    put(verb(x, .7, .22), g[0], g[1], g[2])


for k in range(9):                                                 # he walks: one step every 29 / 1.25 / 2 frames
    step((S['walk'] + 5 + 11.6 * k, .11, .05))
for k in range(18):                                                 # the two troopers jog through
    u = k / 18
    step((S['walk'] + 46 + 3.5 * k, .05 + .16 * np.exp(-((u - .75) / .25) ** 2), .5 - .9 * u), True)
    put(filt(noise(.05), 2000, 6500) * shape(.05, .002, .012), S['walk'] + 47 + 3.5 * k, .035, .4 - .9 * u)


def cluck(f0=620):
    x = np.concatenate([sweep(.05, f0, f0 * 1.5) * np.hanning(int(.05 * SR)), np.zeros(int(.03 * SR)), sweep(.11, f0 * 1.25, f0 * .85) * np.hanning(int(.11 * SR))])
    return filt(np.tanh(3 * x), 400, 4200)


for a, g, p in ((S['walk'] + 12, .05, .5), (S['walk'] + 40, .04, .6), (S['walk'] + 83, .05, .5)):
    put(verb(cluck(rng.uniform(520, 720)), .8, .3), a, g, p)
# he looks up
o = S['flyby'] - 4
put(whoosh(2.1, 240, 1500, .82, .6), o + 58 - 2.1 * .82 * FPS, .42, (-.5, .7))
put(filt(noise(1.7), 60, 400) * np.hanning(int(1.7 * SR)) ** 2, o + 58 - 21, .24)
flap = filt(noise(1.9), 150, 1500) * (np.sin(2 * np.pi * 9 * tt(1.9)) > .2) * np.hanning(int(1.9 * SR)) ** 2
put(filt(flap, None, 1600), o + 36, .16, (-.4, .6))
for i in range(11):
    a = o + 50 + 3.1 * i + rng.uniform(-1, 1)
    put(verb(cluck(rng.uniform(560, 900)), .8, .3), a, .06 + .06 * np.exp(-((a - o - 68) / 9) ** 2), np.clip(-.5 + .1 * i, -1, 1))
# the hole in the wall: daylight comes out of it
o = S['store']
g = np.interp(np.arange(int((132 / FPS + TAIL) * SR)) / SR * FPS, [0, 14, 60, 132, 160], [0, .4, .75, 1, .2 if not cut.ADV else .8])
me = filt(noise(len(g) / SR), 300, 2600, 1)[:len(g)] * (.6 + .4 * np.sin(np.arange(len(g)) / SR * 1.7)) * g
me = np.stack([me, np.roll(me, 900)], 1)
k = int(o / FPS * SR)
n = min(len(me), N - k)
out['bed'][k:k + n] += me[:n] * .016
for i in range(26):                                                # birds of Arcadia
    a = rng.uniform(4, 134)
    f0 = rng.uniform(2400, 4200)
    z = np.concatenate([np.concatenate([sweep(.06, f0 * rng.uniform(.9, 1.1), f0 * rng.uniform(1.1, 1.5)) * np.hanning(int(.06 * SR)), np.zeros(int(.035 * SR))]) for _ in range(rng.integers(2, 5))])
    put(verb(z, 1.2, .4), o + a, .022 + .035 * a / 132, rng.uniform(-.2, .9))
for i, s in enumerate((0, 4, 7, 11, 14, 19)):                           # and a chime as he sees it
    put(verb(ping(523.25 * 2 ** (s / 12), 1.6, 2.0, .6), 2.2, .5), o + 10 + 2.4 * i, .07, -.5 + .2 * i)
for k in range(5):
    step((o + 64 + 10.5 * k, .08, .1))
if cut.ADV:
    exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/sfx2.py').read(), 'sfx2.py', 'exec'))
else:
    put(verb(boom(2.4, 44, 1.1), 1.8, .3), cut.TOTAL, .5)


def main(dst):
    if cut.ADV:
        out['fx'] = .42 * np.tanh(out['fx'] / .42)                     # blows are rounded before they meet the music, so the limiter never pulls it down
    x = sum(out.values())
    lev = {k: round(20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-9), 1) for k, v in out.items()}
    f = np.arange(N) / SR * FPS
    x *= np.interp(f, [0, 10, cut.TOTAL + 10, cut.TOTAL + TAIL * FPS - 1], [0, 1, 1, 0])[:, None]
    if cut.ADV:                                                      # the song's half gives room, the score's half comes up: crossing over, the film does not get small
        x *= np.interp(f, [0, S['dive'], S['dive'] + 30, S['land'] + 24, S['reveal'] + 24], [1.05, 1.05, .60, .60, 1.10])[:, None]
    # limiter: looks 4 ms ahead, lets go in 90 ms
    x *= 1.25
    pk = np.abs(x).max(1)
    w = int(.004 * SR)
    from scipy.ndimage import maximum_filter1d
    g = np.minimum(1, .89 / (maximum_filter1d(pk, 2 * w + 1) + 1e-9))
    a = np.exp(-1 / (.09 * SR))
    y, v = np.empty(N), 1.0
    for i in range(0, N, 16):                                         # control rate 3 kHz
        t = g[i:i + 16].min()
        v = t if t < v else 1 - (1 - v) * a ** 16 if t > 1 - (1 - v) * a ** 16 else t
        y[i:i + 16] = v
    y = np.convolve(y, np.hanning(w) / np.hanning(w).sum(), 'same')
    sf.write(dst, np.clip(x * y[:, None], -.97, .97), SR, subtype='PCM_24')
    print('levels', lev, 'limiter at most', round(20 * np.log10(y[w:-w].min()), 1), 'dB')
    m = (np.clip(x * y[:, None], -.97, .97) ** 2).mean(1)
    print('limiter deeper than 4 dB for', round(float((y < .63).mean() * N / SR), 1), 's, than 7 dB for', round(float((y[w:-w] < .447).mean() * N / SR), 1), 's')
    print('by second', ' '.join(f'{10 * np.log10(m[i * SR:(i + 1) * SR].mean() + 1e-9):.0f}' for i in range(N // SR)))


main(sys.argv[1])
