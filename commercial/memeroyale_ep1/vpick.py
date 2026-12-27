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
          WHALE=(-4, 'highpass=f=35,equalizer=f=90:t=q:w=1:g=6,equalizer=f=2600:t=q:w=.8:g=4,treble=g=4:f=5000,asoftclip=type=tanh:threshold=0.8,aecho=0.9:0.6:110|230:0.12|0.07'),
          CROWD=(0, 'aecho=0.8:0.6:18|31|47:0.5|0.4|0.3'))
PLAIN = (0, 'highpass=f=85,equalizer=f=3200:t=q:w=1:g=2')
PICK = dict(n1=1, a1=1, y7=1, p4=2, t3=0, x1=0, w2=1, w1=1, w3=7, w4=5, p5=5, p9=6, y1=6)                                                      # id: take
CUT = dict(w1=(0, 1.15), w3=(0, 1.0), w4=(0, 1.02), p5=(0, 1.0), p9=(2.15, 3.45), y1=(0, 1.35))                                                       # id: (from, to) seconds inside the take: one word out of several
FROM = dict(w1='w2')                                          # the first word of another line said it best
MAXLEN = dict(n1=5.9, a1=2.15, a3=2.75, k1=2.0, t3=1.85, w2=2.6, p7=1.55, y5=3.1, y2=2.70, y8=1.80, y3=.85, y7=1.75, y1=1.0, y9=.5, g3=.70, p8=.95, w4=1.35, p9=1.30, w1=1.6, p5=1.0, w3=1.15, y4=.88, a2=2.4, y6=1.2, t2=2.15)


def feat(x, sr):
    n, h = 1024, 512
    F = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, n)[::h] * np.hanning(n), axis=1)) ** 2
    F = F[F.sum(1) > .05 * F.sum(1).max()].mean(0)
    f = np.fft.rfftfreq(n, 1 / sr)
    e = np.geomspace(90, 9000, 31)
    v = np.log([F[(f >= a) & (f < b)].mean() + 1e-9 if ((f >= a) & (f < b)).any() else F[np.argmin(abs(f - a))] + 1e-9 for a, b in zip(e, e[1:])])
    return v - v.mean()


def load(i, k):
    x, sr = sf.read(f'{EP}/vq/{FROM.get(i, i)}_{k}.wav')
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


def crowd():
    """The whole city says it: one word out of every "Hold!" there is, at many sizes of throat, never quite together."""
    W = [('p9_5', 0, .75), ('p9_5', 1.0, 1.75), ('p9_5', 1.95, 2.8), ('p9_6', 0, .7), ('p9_6', .9, 1.6), ('p9_7', 0, .5), ('p9_7', .62, 1.15), ('p9_7', 1.3, 2.0)]
    g = np.random.default_rng(3)
    out = np.zeros(int(1.5 * 48000))
    for q in range(20):
        k, a, z = W[q % 8]
        x, sr = sf.read(f'{EP}/vq/{k}.wav')
        x = (x if x.ndim == 1 else x.mean(1))[int(a * sr):int(z * sr)]
        r = 2 ** (g.uniform(-5, 4) / 12)
        n = int(len(x) * 48000 / sr / r)
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
        e = int(.02 * 48000)
        x[:e] *= np.linspace(0, 1, e)
        x[-e:] *= np.linspace(1, 0, e)
        o = int(g.uniform(0, .11) * 48000)
        m = min(n, len(out) - o)
        out[o:o + m] += x[:m] / (np.abs(x).max() + 1e-9) * g.uniform(.4, 1)
    p = f'{EP}/vo/h1'
    sf.write(p + '.raw.wav', out / np.abs(out).max() * .8, 48000)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p + '.raw.wav', '-af', FX['CROWD'][1] + ',loudnorm=I=-18:TP=-2:LRA=7', '-ar', '48000', '-ac', '1', p + '.wav'], check=True)
    os.remove(p + '.raw.wav')
    x, _ = sf.read(p + '.wav')
    e = [float(np.sqrt(np.mean(x[a:a + 2000] ** 2))) for a in range(0, len(x), 2000)]
    return dict(dur=1.1, env=[round(v / max(e), 3) for v in e])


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
        if who == 'WHALE':                                     # the giant: the words stay clear (pitching them far down turned "Sell" into "So"), the size comes from an octave under them
            af = f'asplit[a][b];[b]asetrate=24000,aresample=48000,atempo=2,lowpass=f=420,volume=1.5[c];[a][c]amix=inputs=2:normalize=0,{af}'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', q, '-filter_complex', f'asetrate={int(sr * r)},aresample=48000,atempo={tempo / r:.4f},{af},acompressor=threshold=-20dB:ratio=3:attack=5:release=90,loudnorm=I=-18:TP=-2:LRA=7', '-ar', '48000', '-ac', '1', f'{EP}/vo/{i}.wav'], check=True)
        os.remove(q)
        x, _ = sf.read(f'{EP}/vo/{i}.wav')
        e = [float(np.sqrt(np.mean(x[a:a + 2000] ** 2))) for a in range(0, len(x), 2000)]
        env[i] = dict(dur=d / tempo if not m else min(m, d / tempo), env=[round(v / max(e), 3) for v in e])
        room = (core.SHOTS[shot].n / 24) - at
        print(i, shot, 'take', best[i], 'len %.2f' % env[i]['dur'], 'room %.2f' % room, 'shift %.1f st tempo %.2f' % (st, tempo), '  <-- runs over the cut' if env[i]['dur'] > room + .05 else '')
    env['h1'] = crowd()
    json.dump(env, open(EP + '/vo/env.json', 'w'))
