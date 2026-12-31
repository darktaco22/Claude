"""python3 twins.py [ids] : words said twice in one line: how alike do the two sound? 1 = a copy (what a machine does), below about .75 = two different readings. Reads words.json and vo/."""
import json, re, sys
import numpy as np, soundfile as sf
from lines import EVERY as L


def mel(x, sr, n=26):
    h, w = int(.01 * sr), int(.03 * sr)
    F = np.array([np.abs(np.fft.rfft(x[i:i + w] * np.hanning(w), 2048)) ** 2 for i in range(0, max(1, len(x) - w), h)])
    f = np.fft.rfftfreq(2048, 1 / sr); m = 700 * (np.exp(np.linspace(0, np.log(1 + 7000 / 700), n + 2)) - 1)
    B = np.array([np.clip(np.minimum((f - a) / (b - a), (c - f) / (c - b)), 0, None) for a, b, c in zip(m, m[1:], m[2:])])
    return np.log(F @ B.T + 1e-7)


def pitch(x, sr):
    o = []
    for i in range(0, max(1, len(x) - int(.04 * sr)), int(.01 * sr)):
        s = x[i:i + int(.04 * sr)] * np.hanning(int(.04 * sr)); a = np.fft.irfft(np.abs(np.fft.rfft(s, 8192)) ** 2); q = np.arange(int(sr / 450), int(sr / 75)); k = q[np.argmax(a[q])]
        if a[k] > .45 * a[0] and (s ** 2).mean() > 1e-5: o.append(12 * np.log2(sr / k / 100))
    return np.array(o or [0.])


def alike(a, b, sr):
    """melody, length and loudness of the two readings -> 0..1, and the numbers"""
    p, q = pitch(a, sr), pitch(b, sr); r = np.interp(np.linspace(0, 1, 20), np.linspace(0, 1, len(p)), p) - np.interp(np.linspace(0, 1, 20), np.linspace(0, 1, len(q)), q)
    d = abs(np.log2(len(a) / len(b))); v = abs(10 * np.log10((a ** 2).mean() / (b ** 2).mean())); m = np.abs(r).mean()
    return float(np.exp(-(m / 4 + d / .8 + v / 12))), round(float(np.median(p) - np.median(q)), 1), round(m, 1), round(len(a) / sr, 2), round(len(b) / sr, 2), round(v, 1)


if __name__ == '__main__':
    WD = json.load(open('/root/bray/words.json'))
    print('id who words | alike, pitch step (semitones), melody apart, lengths, dB apart')
    for i in (sys.argv[1].split(',') if len(sys.argv) > 1 else L):
        w = [re.sub(r"[^a-z']", '', t.lower()) for t in L[i][1].split()]; T = WD.get(i)
        T = T['words'] if isinstance(T, dict) and 'words' in T else T
        if not T or len(T) < len(w): continue
        x, sr = sf.read(f'/root/bray/vo/{i}.wav'); x = x if x.ndim == 1 else x.mean(1); done = set()
        for n in (3, 2, 1):
            for k in range(len(w) - n):
                for q in range(k + n, min(len(w) - n + 1, k + n + 5)):
                    if w[k:k + n] == w[q:q + n] and k not in done and (n > 1 or len(w[k]) > 1 and w[k] not in ('the', 'and', 'to', 'in', 'it', 'is', 'of', 'got')):
                        done |= set(range(k, k + n)); g = lambda c: x[int(T[c][1] * sr):int(T[c + n - 1][2] * sr)]
                        if min(len(g(k)), len(g(q))) > .05 * sr: print(i, L[i][0], ' '.join(w[k:k + n]), '|', *(round(z, 2) for z in alike(g(k), g(q), sr)))
