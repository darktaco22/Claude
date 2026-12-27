"""python3 vpick.py [plan] : one take a line from $EP/vq -> treated voices in $EP/vo and env.json (length, loudness at 24 fps for the mouths and the subtitles).
A character has to sound like one person: takes are compared by their average spectrum (30 mel bands) and pitch, and the set that agrees best wins; words must have been
heard right. PICK overrules it for a line. `plan` only prints the choice."""
import itertools
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf
from script import LINES, WHO
import core
import vdesign
EP = os.environ.get('EP', '/root/ep1')
SC = json.load(open(EP + '/vq/score.json'))
core.load()
#        semitones, treatment
FX = dict(NARR=(-1, 'highpass=f=65,equalizer=f=180:t=q:w=1:g=2,aecho=0.8:0.5:45|80:0.08|0.05'), GIGA=(-1, 'highpass=f=50,equalizer=f=130:t=q:w=1:g=4,equalizer=f=3000:t=q:w=1:g=2'),
          WHALE=(None, 'highpass=f=30,equalizer=f=90:t=q:w=1:g=6,asoftclip=type=tanh:threshold=0.6,aecho=0.8:0.7:90|190|330:0.30|0.20|0.14'), CROWD=(0, 'aecho=0.8:0.6:18|31|47:0.5|0.4|0.3'))
PLAIN = (0, 'highpass=f=85,equalizer=f=3200:t=q:w=1:g=2')
LOW = 74.0                                                     # Hz: where the Whale's voice is put
PICK = dict(n1=1, a1=1, y7=1, p4=2, t3=0, x1=0, w2=1)                                                      # id: take
CUT = {}                                                       # id: (from, to) seconds inside the take: one word out of several
MAXLEN = dict(n1=5.9, a1=2.15, a3=2.75, k1=2.0, t3=1.85, w2=2.6, p7=1.55, y5=3.1, y2=2.70, y8=1.80, y3=.85, y7=1.75, y1=.62, y9=.5, g3=.70, p8=.95, w4=1.35, p9=1.30, w1=1.6, p5=1.0, w3=1.15, y4=.88, a2=2.4, y6=1.2, t2=2.15)


def feat(x, sr):
    n, h = 1024, 512
    F = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, n)[::h] * np.hanning(n), axis=1)) ** 2
    F = F[F.sum(1) > .05 * F.sum(1).max()].mean(0)
    f = np.fft.rfftfreq(n, 1 / sr)
    e = np.geomspace(90, 9000, 31)
    v = np.log([F[(f >= a) & (f < b)].mean() + 1e-9 if ((f >= a) & (f < b)).any() else F[np.argmin(abs(f - a))] + 1e-9 for a, b in zip(e, e[1:])])
    return v - v.mean()


def load(i, k):
    x, sr = sf.read(f'{EP}/vq/{i}_{k}.wav')
    x = x if x.ndim == 1 else x.mean(1)
    if i in CUT:
        x = x[int(CUT[i][0] * sr):int(CUT[i][1] * sr)]
    on = np.where(np.abs(x) > .02 * np.abs(x).max())[0]
    return x[max(0, on[0] - 200):on[-1] + 1200], sr


def choose():
    out = {}
    for w in dict.fromkeys(WHO.values()):
        if w == 'CROWD':
            continue
        ids = [l[0] for l in LINES if l[3] == w and l[0] in vdesign.L]
        C = {i: [k for k in range(9) if os.path.exists(f'{EP}/vq/{i}_{k}.wav') and (i not in PICK or PICK[i] == k)] for i in ids}
        V = {(i, k): (feat(*load(i, k)), SC.get(f'{i}_{k}', {})) for i in ids for k in C[i]}
        quiet = [i for i in ids if i[0] != 'y']
        best = {i: C[i][0] for i in ids}
        for _ in range(6):                                     # everybody moves towards the middle of the others
            for i in ids:
                m = np.median([V[(j, best[j])][0] for j in quiet if j != i] or [V[(i, best[i])][0]], axis=0)
                f = np.median([V[(j, best[j])][1].get('f0') or 0 for j in quiet if j != i] or [0])

                def cost(k):
                    v, s = V[(i, k)]
                    c = np.sqrt(((v - m) ** 2).mean()) + 3.0 * (1 - s.get('match', 1)) * (i[0] != 'y')
                    if f and s.get('f0') and i[0] != 'y':
                        c += .06 * min(18, abs(12 * np.log2(s['f0'] / f)))
                    c += 1.2 * max(0, s.get('sec', 1) / MAXLEN.get(i, 99) - 1)
                    return c
                best[i] = min(C[i], key=cost)
        out.update(best)
        for i in ids:
            s = SC.get(f'{i}_{best[i]}', {})
            print(w, i, 'take', best[i], s.get('match'), s.get('sec'), 's f0', s.get('f0'), '|', s.get('heard'))
    return out


if __name__ == '__main__':
    best = choose()
    if 'plan' in sys.argv:
        sys.exit()
    env = json.load(open(EP + '/vo/env.json'))
    for l in LINES:
        i, shot, at, who = l[:4]
        if i not in best:
            continue
        x, sr = load(i, best[i])
        st, af = FX.get(who, PLAIN)
        if st is None:
            f0 = SC.get(f'{i}_{best[i]}', {}).get('f0') or 110
            f0 = f0 if f0 < 260 else f0 / 4 if f0 > 420 else f0 / 2           # the tracker hears overtones of a growl
            st = float(np.clip(12 * np.log2(LOW / f0), -8, 0))
        r = 2 ** (st / 12)
        d = len(x) / sr
        m = MAXLEN.get(i)
        tempo = min(1.35, max(1.0, d / m)) if m else 1.0      # a little faster rather than cut off
        if m and d / tempo > m:
            x = x[:int(m * tempo * sr)]
            z = int(.12 * sr)
            x[-z:] *= np.linspace(1, 0, z)
        q = f'{EP}/vo/{i}.raw.wav'
        sf.write(q, x / (np.abs(x).max() + 1e-9) * .8, sr)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', q, '-af', f'asetrate={int(sr * r)},aresample=48000,atempo={tempo / r:.4f},{af},acompressor=threshold=-20dB:ratio=3:attack=5:release=90,loudnorm=I=-18:TP=-2:LRA=7', '-ar', '48000', '-ac', '1', f'{EP}/vo/{i}.wav'], check=True)
        os.remove(q)
        x, _ = sf.read(f'{EP}/vo/{i}.wav')
        e = [float(np.sqrt(np.mean(x[a:a + 2000] ** 2))) for a in range(0, len(x), 2000)]
        env[i] = dict(dur=d / tempo if not m else min(m, d / tempo), env=[round(v / max(e), 3) for v in e])
        room = (core.SHOTS[shot].n / 24) - at
        print(i, shot, 'take', best[i], 'len %.2f' % env[i]['dur'], 'room %.2f' % room, 'shift %.1f st tempo %.2f' % (st, tempo), '  <-- runs over the cut' if env[i]['dur'] > room + .05 else '')
    json.dump(env, open(EP + '/vo/env.json', 'w'))
