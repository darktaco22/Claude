"""python3 sound.py STEMS_DIR OUT.wav : the Meme Royale instrumental cut to the film's bars, plus synthesised effects (no samples).
STEMS_DIR holds demucs drums/bass/other.wav. Everything is placed from shots.SPAN, so a re-cut keeps the sound in place."""
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt

import shots
import xsheet
SR = 48000
BAR, FPS = shots.BAR, shots.FPS
T0 = 0.297                                                   # first downbeat in the song file
DUR = shots.TOTAL / FPS
N = int(DUR * SR)
rng = np.random.default_rng(4)


def tone(n):
    return np.arange(n) / SR


def filt(x, lo=None, hi=None, order=2):
    if lo and hi:
        s = butter(order, (lo, hi), 'bandpass', fs=SR, output='sos')
    else:
        s = butter(order, lo or hi, 'highpass' if lo else 'lowpass', fs=SR, output='sos')
    return sosfilt(s, x)


def noise(d):
    return rng.standard_normal(int(d * SR))


def sweep(d, f0, f1, p=1.0):
    t = tone(int(d * SR)) / d
    return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t ** p)) / SR)


def env(n, a, tau):
    t = tone(n)
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / tau)


def soft(x, k):
    return np.tanh(x * k) / np.tanh(k)


def hit(w=1.0, d=.45):
    """A landed anime blow: crack, body thump, short air tail."""
    n = int(d * SR)
    crack = filt(noise(d), 1200, 7500) * env(n, .0008, .022)
    mid = filt(noise(d), 180, 1100) * env(n, .001, .055)
    th = sweep(d, 190, 44, .35) * env(n, .001, .10 + .05 * w)
    return soft(.55 * crack + .75 * mid + 1.1 * w * th, 2.2)


def jab(i):
    d = .13
    n = int(d * SR)
    return soft(filt(noise(d), 900 + 90 * (i % 4), 5200) * env(n, .0006, .012) * .8 + sweep(d, 260 + 25 * (i % 3), 90, .4) * env(n, .001, .032), 2)


def boom(d=2.4, w=1.0):
    n = int(d * SR)
    t = tone(n)
    low = sweep(d, 95, 27, .3) * np.exp(-t / .75)
    rum = filt(noise(d), 35, 260) * np.exp(-t / .55) * 1.6
    cr = filt(noise(d), 700, 6000) * np.exp(-t / .10) * .7
    grit = (rng.random(n) < .0016) * rng.standard_normal(n)
    grit = filt(grit, 500, 5000) * np.exp(-t / .9) * 4
    return soft(w * low * 1.2 + rum + cr + grit, 1.7)


def whoosh(d=.35, f0=300, f1=3200, peak=.6):
    n = int(d * SR)
    x, out = noise(d), np.zeros(n)
    t = np.linspace(0, 1, n)
    K = 8
    for k in range(K):                                       # noise through a band that slides up or down
        c = f0 * (f1 / f0) ** ((k + .5) / K)
        out += filt(x, c * .7, min(c * 1.45, 20000)) * np.exp(-((t - (k + .5) / K) / .16) ** 2)
    e = np.where(t < peak, (t / peak) ** 2, ((1 - t) / (1 - peak)) ** 1.5)
    return out * e


def zap(d=.4):
    n = int(d * SR)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(90 + 60 * np.repeat(rng.standard_normal(n // 300 + 1), 300)[:n]) / SR))
    return filt(s * (np.repeat(rng.random(n // 420 + 1), 420)[:n] > .45), 900, 7000) * env(n, .002, .14)


def ting(f=3100, d=1.1):
    n = int(d * SR)
    t = tone(n)
    return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (tau * d)) for r, a, tau in ((1, 1, .3), (1.503, .6, .22), (2.31, .35, .14), (3.02, .2, .1))) * np.minimum(1, t / .001)


def bell(f=98, d=3.0):
    n = int(d * SR)
    t = tone(n)
    return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / tau) for r, a, tau in ((1, 1, 1.3), (2.0, .7, .9), (2.4, .5, .7), (3.0, .35, .5), (4.5, .3, .3), (5.4, .2, .2)))


def charge(d, f0=70, f1=420):
    """Energy gathering: detuned rising tones with a fast tremor."""
    n = int(d * SR)
    t = tone(n)
    x = sum(sweep(d, f0 * r, f1 * r, 1.6) * a for r, a in ((1, 1), (1.007, 1), (2.01, .5), (3.02, .25)))
    x = x * (.65 + .35 * np.sin(2 * np.pi * (9 + 9 * t / d) * t)) + whoosh(d, 200, 4500, .95) * 1.1
    return soft(x, 1.2) * (t / d) ** 1.3


def slidewhistle(d=.5, f0=900, f1=220):
    n = int(d * SR)
    return sweep(d, f0, f1) * env(n, .01, d * .6) * (1 + .0 * tone(n))


def verb(x, d=1.6, wet=.25, pre=.012):
    n = int(d * SR)
    ir = filt(rng.standard_normal(n), 250, 6500) * np.exp(-tone(n) / (d * .28))
    ir /= np.sqrt((ir ** 2).sum())
    L = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[:len(x)]
    p = int(pre * SR)
    return x + wet * np.concatenate([np.zeros(p), y[:-p]])


def stems(d):
    out = {}
    for s in ('drums', 'bass', 'other'):
        a, r = sf.read(f'{d}/{s}.wav', dtype='float64', always_2d=True)
        if r != SR:
            from math import gcd
            from scipy.signal import resample_poly
            g = gcd(SR, r)
            a = resample_poly(a, SR // g, r // g, axis=0)
        out[s] = a if a.shape[1] == 2 else np.repeat(a, 2, 1)
    return out


def music(st):
    """Film bars -> song bars, joined with 12 ms crossfades on the bar line."""
    out = np.zeros((N + SR, 2))
    fade = int(.012 * SR)
    plan = [(0, 8, 48, ('drums', 'bass', 'other')), (8, 9, 56, ('other',)), (9, 10, 59, ('drums', 'bass', 'other')), (10, 15.45, 60, ('drums', 'bass', 'other'))]
    for a, b, src, use in plan:
        i0, i1 = int(a * BAR * SR), int(b * BAR * SR)
        s0 = int((T0 + src * BAR) * SR)
        seg = sum(st[u][s0 - fade:s0 + (i1 - i0) + fade] for u in use)
        w = np.ones(len(seg))
        w[:2 * fade] = np.linspace(0, 1, 2 * fade)
        w[-2 * fade:] = np.linspace(1, 0, 2 * fade)
        k = i0 - fade
        seg = seg * w[:, None]
        if k < 0:
            seg, k = seg[-k:], 0
        m = min(len(seg), len(out) - k)
        out[k:k + m] += seg[:m]
    return out[:N]


def main(stem_dir, dst):
    F = {k: v[0] for k, v in shots.SPAN.items()}
    st = stems(stem_dir)
    mus = music(st)
    fx = np.zeros((N, 2))
    duck = np.zeros(N)

    def put(x, frame, g=1.0, pan=0.0, dk=0.0, peak_at=None):
        x = x / (np.abs(x).max() + 1e-9)
        t = int(frame / FPS * SR) - (int(len(x) * peak_at) if peak_at else 0)
        if t < 0:
            x, t = x[-t:], 0
        m = min(len(x), N - t)
        if m <= 0:
            return
        fx[t:t + m, 0] += x[:m] * g * np.cos((pan + 1) * np.pi / 4) * 1.414
        fx[t:t + m, 1] += x[:m] * g * np.sin((pan + 1) * np.pi / 4) * 1.414
        if dk:                                               # the music steps back for big hits
            q = tone(N - t)
            duck[t:] = np.maximum(duck[t:], dk * np.exp(-np.maximum(0, q - .10) / .28))

    def at(shot, bar):
        return shots.fr(bar)
    put(bell(98, 3), F['est'] + 9, .34)
    put(whoosh(.5, 200, 1800), F['est'] + 9, .30, peak_at=.6)
    put(ting(3300), F['peyes'] + 9, .20, -.2)
    put(ting(2700, 1.4), F['gjaw'] + 8, .26, .3)
    put(whoosh(.6, 250, 3800), F['dashP'] + 4, .42, -.5)
    put(hit(.8), F['dashG'], .40, .3)
    put(whoosh(.6, 180, 2400), F['dashG'] + 4, .40, .5)
    put(whoosh(.45, 300, 5200, .9), F['clash'], .50, peak_at=.9)
    put(verb(hit(1.2, .8), 1.2, .4), F['clash'], .85, dk=.6)
    put(verb(boom(1.8, .9), 1.6, .25), F['clash'] + 1, .55)
    put(zap(.6), F['clash'] + 4, .20, -.3)
    put(zap(.5), F['clash'] + 10, .15, .4)
    put(hit(.6), F['clash'] + 23, .30)
    for i, d in enumerate(xsheet.SHEET['rush'][:-1]):
        if F['rush'] + d[0] < F['swing']:
            put(jab(i), F['rush'] + d[0], .44 + .08 * (i % 3 == 0), .25 * (-1) ** i, dk=.18)
            put(jab(i + 5), F['rush'] + d[0] + 1, .22, -.3 * (-1) ** i)
    put(verb(hit(1.1, .7)), F['rush'] + 27, .75, dk=.5)
    put(charge(.33, 90, 260), F['swing'], .22)
    put(whoosh(.55, 160, 4200, .5), F['swing'] + 8, .85, .1, dk=.45, peak_at=.35)
    put(verb(filt(noise(1.2), 90, 700) * env(int(1.2 * SR), .02, .3), 1.5, .5), F['swing'] + 9, .40)
    put(whoosh(.18, 5200, 900, .2), F['vanish'] + 3, .45, -.3)
    put(ting(4200, .5), F['vanish'] + 3, .12, -.3)
    put(whoosh(.25, 500, 1600), F['dive'], .25)
    put(whoosh(.25, 600, 1900), F['dive'] + 4, .28)
    put(whoosh(.5, 400, 6800, .92), F['dive'] + 11, .60, peak_at=.92)
    put(verb(hit(1.3, .9), 1.4, .4), F['dive'] + 11, .95, dk=.75)
    put(boom(2.0), F['dive'] + 12, .70)
    put(hit(.25, .2), F['bored'] + 5, .22)
    put(charge(.21, 80, 300), F['punch'], .28)
    put(verb(hit(1.6, 1.0), 1.4, .35), F['punch'] + 5, 1.0, dk=.8)
    put(boom(2.0, 1.2), F['punch'] + 6, .70)
    put(whoosh(.7, 5200, 300, .15), F['punch'] + 16, .55, -.4)
    put(verb(boom(1.6, .8)), F['fly'] + 8, .60, -.5, dk=.4)
    sl = filt(noise(.9), 400, 2600) * env(int(.9 * SR), .02, .3) * (.7 + .3 * np.sin(2 * np.pi * 31 * tone(int(.9 * SR))))
    put(sl, F['slide'], .34, -.4)
    put(whoosh(.2, 1500, 6000), F['draw'], .24)
    put(verb(ting(2093, 1.6), 1.6, .5), F['draw'] + 6, .30)
    put(whoosh(.4, 900, 5200), F['throw'], .42, .3)
    put(verb(charge(.55, 160, 900), 1.4, .4), F['circle'], .30)
    put(verb(boom(1.6, .8)), F['circle'] + 7, .50, dk=.35)
    for i in range(6):
        put(hit(.9, .22), F['charge'] + i * 2.25, .36, .2 * (-1) ** i)
    h = shots.fr(shots.stop.HIT)
    put(verb(hit(.9, .5), 1.8, .45), h, .70, .1, dk=.5)
    for i in range(2):                                       # two pats on the head
        put(filt(noise(.08), 250, 1400) * env(int(.08 * SR), .001, .016), h + 19 + 6 * i, .16, .1)
    put(verb(charge(.7, 60, 180), 1.6, .4), F['glow'], .28)
    put(verb(ting(1760, 1.8), 2, .6), F['glow'] + 7, .20)
    d = (F['name'] - F['aura']) / FPS
    put(verb(charge(d, 55, 520), 1.2, .25), F['aura'], .55)
    put(filt(noise(d), 30, 140) * np.linspace(.2, 1, int(d * SR)), F['aura'], .30)
    for i in range(5):
        put(zap(.35), F['aura'] + 4 + i * 6, .10 + .02 * i, .5 * (-1) ** i)
    put(verb(bell(110, 2.2), 1.8, .5), F['name'] + 1, .46)
    put(hit(.9), F['name'] + 1, .50, dk=.3)
    put(hit(1.0), F['name'] + 5, .55)
    put(whoosh(.3, 400, 6000, .9), F['slam'] + 4, .5, peak_at=.9)
    put(verb(boom(2.6, 1.3), 1.8, .3), F['slam'] + 4, .95, dk=.6)
    put(filt(noise(1.0), 60, 900) * np.linspace(.2, 1, SR), F['slam'] + 8, .30, .2)
    d = (F['erupt'] - F['gcu']) / FPS
    put(charge(d, 60, 700), F['gcu'], .45)
    put(ting(1500, .8), F['erupt'], .16)
    put(verb(boom(4.5, 1.5), 2.6, .4), F['erupt'] + 4, 1.0, dk=.7)
    put(filt(noise(2.6), 60, 2200) * env(int(2.6 * SR), .1, 1.3), F['erupt'] + 5, .42)
    put(zap(.7), F['erupt'] + 12, .16, .4)
    put(verb(boom(4.0, 1.4), 3.0, .6), F['far'] + 1, .60, dk=.45)
    put(verb(bell(147, 2.6), 2.4, .6), F['far'] + 8, .26)
    put(verb(filt(noise(2.4), 250, 1600) * env(int(2.4 * SR), .3, .7), 1.5, .4), F['smoke'], .22, -.2)
    put(slidewhistle(.16, 1300, 700), F['smoke'] + 28, .20, .2)
    put(verb(bell(73, 2.6), 2.4, .5), F['shock'] + 7, .60, dk=.35)
    put(hit(.9), F['shock'] + 7, .36)
    he = shots.fr(shots.end.HOLD)
    put(verb(hit(.8, .6), 1.8, .5), he, .45, dk=.3)
    put(verb(ting(1319, 2.0), 2.4, .6), he + 8, .18)

    mix = mus * .62 * (1 - duck)[:, None] + fx * .52
    mix = sosfiltfilt(butter(2, 28, 'highpass', fs=SR, output='sos'), mix, axis=0)
    mix = np.tanh(mix * 1.25) / 1.25                         # gentle glue on the peaks
    e = int(.45 * SR)
    mix[-e:] *= np.linspace(1, 0, e)[:, None] ** 1.5
    sf.write(dst, mix * min(1, .84 / np.abs(mix).max()), SR, subtype='PCM_24')
    m, f = np.sqrt((mus ** 2).mean()), np.sqrt((fx ** 2).mean())
    print('sound %.2f s, music rms %.1f dB, effects rms %.1f dB' % (N / SR, 20 * np.log10(m * .62), 20 * np.log10(f * .52)))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
