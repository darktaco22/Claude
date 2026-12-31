"""old.py : ages a voice. World vocoder: slower, a little lower throat, tremor in pitch and loudness (4-6 Hz, uneven), cycle-to-cycle roughness, breath in the voice, vowels that sag and crack at the end of a phrase.
python3 old.py IN.wav OUT.wav [amount]"""
import os
import sys
import numpy as np
import soundfile as sf
sys.path.append('/dev/shm/pylib2')


def smooth(n, sr, hz, g):
    """Slow random movement, about hz a second, -1..1"""
    k = max(4, int(n / sr * hz) + 4)
    x = np.interp(np.linspace(0, k - 1, n), np.arange(k), g.normal(0, 1, k))
    return x / (np.abs(x).max() + 1e-9)


def quaver(x, sr, a=1.0, seed=3, rate=5.3, cents=55, slow=1.0):
    """An old voice's shake on the untouched recording: the time axis wobbles (pitch +-cents, uneven) and the loudness with it. No vocoder, so nothing gets deeper or duller."""
    g = np.random.default_rng(seed)
    x = np.asarray(x, float)
    n = len(x)
    hz = rate + .7 * smooth(n, sr, .8, g)
    ph = 2 * np.pi * np.cumsum(hz) / sr
    d = a * (.65 + .35 * smooth(n, sr, .9, g))
    at = np.cumsum((2 ** (cents * d * np.sin(ph) / 1200)) / slow)
    y = np.interp(at[at < n - 1], np.arange(n), x)
    m = len(y)
    return y * (1 + .16 * d[:m] * np.sin(ph[:m] - .7))


def age(x, sr, a=1.0, seed=3, slow=1.12, pitch=.93, formant=.955, dull=3.5, air=.34):
    import pyworld as pw
    g = np.random.default_rng(seed)
    x = np.asarray(x, float)
    P = 5.0
    f0, t = pw.harvest(x, sr, f0_floor=70, f0_ceil=700, frame_period=P)
    sp, ap = pw.cheaptrick(x, f0, t, sr), pw.d4c(x, f0, t, sr)
    fps = 1000 / P
    m = int(len(f0) * (1 + (slow - 1) * a))                         # slower
    at = np.linspace(0, len(f0) - 1, m)
    i = np.round(at).astype(int)
    v = f0[i] > 0
    lf = np.interp(at, np.where(f0 > 0)[0], np.log(f0[f0 > 0]))
    sp, ap = sp[i], ap[i]
    n = m
    rate = 5.0 + .8 * smooth(n, fps, .8, g)
    ph = 2 * np.pi * np.cumsum(rate) / fps
    depth = a * (.55 + .45 * smooth(n, fps, .7, g))
    trem = np.sin(ph)
    med = np.median(lf[v])
    lf = med + (lf - med) * .85 + np.log(1 + (pitch - 1) * a)
    lf = lf + depth * .042 * trem + a * .010 * g.normal(0, 1, n) + a * .018 * smooth(n, fps, 6, g)
    F = np.where(v, np.exp(lf), 0)
    e = np.sqrt(sp.mean(1))
    # the end of every voiced stretch gives way: pitch drops, breath takes over
    b = np.zeros(n)
    k = np.flatnonzero(np.diff(np.r_[0, v.astype(int), 0]))
    for p, q in zip(k[::2], k[1::2]):
        w = min(q - p, int(.16 * fps))
        b[q - w:q] = np.linspace(0, 1, w) ** 1.5
    F = F * (1 - .07 * a * b)
    nf = sp.shape[1]
    fr = np.linspace(0, sr / 2, nf)
    src = np.clip(fr / (1 + (formant - 1) * a), 0, sr / 2)           # a longer, slacker throat
    sp = np.stack([np.interp(src, fr, r) for r in sp])
    tilt = 10 ** (-(a * dull * np.clip(np.log2(np.maximum(fr, 1) / 900), 0, 3.2)) / 10)
    sp = sp * tilt * (1 + depth[:, None] * .26 * np.sin(ph - .6)[:, None]) ** 2
    lift = a * (np.clip((fr - 1200) / 4200, 0, 1) * air + .05)
    ap = np.clip(ap + (1 - ap) * (lift * (1 + .5 * smooth(n, fps, 3, g))[:, None] + .30 * a * b[:, None] * np.clip(fr / 2500, .1, 1)), 0, 1)
    y = pw.synthesize(np.ascontiguousarray(F), np.ascontiguousarray(sp), np.ascontiguousarray(ap), sr, P)
    # roughness: every second beat of the folds is weaker, only now and then
    c = np.interp(np.arange(len(y)) / sr * fps, np.arange(n), np.where(F > 0, F, 180))
    gate = np.clip(np.interp(np.arange(len(y)) / sr * fps, np.arange(n), .5 + .8 * smooth(n, fps, 2.2, g)), 0, 1)
    y = y * (1 - .30 * a * gate * (.5 + .5 * np.sin(np.pi * np.cumsum(c) / sr)))
    return y * np.sqrt((x ** 2).mean() / ((y ** 2).mean() + 1e-12))


if __name__ == '__main__':
    x, sr = sf.read(sys.argv[1])
    sf.write(sys.argv[2], age(x if x.ndim == 1 else x.mean(1), sr, float(sys.argv[3]) if len(sys.argv) > 3 else 1.0), sr)
