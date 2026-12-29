"""python3 pick.py score|plan|make : score = what whisper hears in every take, pitch, length; plan = choose one take a line; make = treat them -> /root/rej/vo/<id>.wav.
One character has to sound like one person: the set of takes whose spectrum and pitch agree best wins, words must be heard right. PICK overrules it."""
import glob
import json
import os
import re
import subprocess
import sys
from difflib import SequenceMatcher

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import EXTRA, L, LINES
D, V = os.environ.get('VQ', '/root/rej/vq3'), os.environ.get('VO', '/root/rej/vo3')
P = D + '/score.json'
PICK = dict(d21=0, d08=0, x03=1, a04=1, b16=1, q01=2, q03=1, q12=2, q19=2, e02=1)
FAST = {w: 1.09 for w in ('PEPE', 'CHILL', 'APU', 'BONK', 'DOG', 'KYLE', 'BRO', 'TESTER')}   # a little fast and high, like tape: the memes. The CEOs stay as the user picked them
CUT = dict(x03=1.7, x11=2.9)                                   # seconds kept, faded
NUM = {'a.m.': 'am', '3:14': 'three fourteen', '3:15': 'three fifteen', '3:16': 'three sixteen', '$500': 'five hundred dollars', '30%': 'thirty percent', '400': 'four hundred', '9': 'nine', '12': 'twelve', '14': 'fourteen', '15': 'fifteen', '11': 'eleven', '$11': 'eleven dollars', '3': 'three', '4': 'four', '5': 'five', '1': 'one', '0': 'zero', '0.': 'zero', 'dapp': 'dap', 'dap': 'dap', 'okay': 'ok'}
PLAIN = 'highpass=f=85,equalizer=f=3200:t=q:w=1:g=2'
FX = dict(COOK='highpass=f=60,equalizer=f=160:t=q:w=1:g=2', SUNDAR='highpass=f=75,equalizer=f=3000:t=q:w=1:g=1,aecho=0.85:0.5:11|23:0.10|0.06', CARD='highpass=f=60,equalizer=f=150:t=q:w=1:g=3', APU='highpass=f=140,equalizer=f=3500:t=q:w=1:g=2')
LAST = {}                                                      # after the levelling: louder, quieter, pushed (brayden/voice.py)
FXL = dict(b01='highpass=f=120,equalizer=f=2500:t=q:w=1:g=3,aecho=0.8:0.6:70|160:0.22|0.12', d24='highpass=f=260,lowpass=f=4200,aecho=0.8:0.6:140|300:0.25|0.15', b11='highpass=f=60,aecho=0.8:0.55:90|210:0.16|0.09', b08='highpass=f=110')


def words(s):
    s = ' '.join(NUM.get(w.strip(',?!').rstrip('.') if w not in NUM else w, w) for w in s.lower().replace('-', ' ').replace('–', ' ').split())
    return re.sub(r'[^a-z ]', '', s).split()


def pitch(x, sr):
    n, f = int(.04 * sr), []
    for q in range(0, len(x) - n, n // 2):
        w = x[q:q + n] * np.hanning(n)
        if np.sqrt((w ** 2).mean()) < .25 * np.sqrt((x ** 2).mean()):
            continue
        a = np.fft.irfft(np.abs(np.fft.rfft(w, 4 * n)) ** 2)[:n]
        lo, hi = int(sr / 600), int(sr / 55)
        k = lo + int(np.argmax(a[lo:hi]))
        if a[k] > .45 * a[0]:
            f.append(sr / k)
    return (round(float(np.median(f))), round(float(np.std(12 * np.log2(np.array(f) / np.median(f)))), 1)) if len(f) > 3 else (0, 0)


def load(i, k):
    x, sr = sf.read(f'{D}/{i}_{k}.wav')
    x = x if x.ndim == 1 else x.mean(1)
    on = np.where(np.abs(x) > .02 * np.abs(x).max())[0]
    return x[max(0, on[0] - 200):on[-1] + 1200], sr


def feat(x, sr):
    n, h = 1024, 512
    F = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, n)[::h] * np.hanning(n), axis=1)) ** 2
    F = F[F.sum(1) > .05 * F.sum(1).max()].mean(0)
    f = np.fft.rfftfreq(n, 1 / sr)
    e = np.geomspace(90, 9000, 31)
    v = np.log([F[(f >= a) & (f < b)].mean() + 1e-9 if ((f >= a) & (f < b)).any() else F[np.argmin(abs(f - a))] + 1e-9 for a, b in zip(e, e[1:])])
    return v - v.mean()


def score():
    from faster_whisper import WhisperModel
    S = json.load(open(P)) if os.path.exists(P) else {}
    m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=int(os.environ.get('THR', 4)))
    a, n = map(int, os.environ.get('PART', '0/1').split('/'))
    for p in sorted(glob.glob(D + '/*_[0-9]*.wav'))[a::n]:
        k = os.path.basename(p)[:-4]
        i = k.rsplit('_', 1)[0]
        if k in S or i not in L:
            continue
        x, sr = load(*k.rsplit('_', 1))
        seg, _ = m.transcribe(resample_poly(x, 2, 3).astype(np.float32), language='en', beam_size=2)
        h = ' '.join(s.text for s in seg).strip()
        f0, sp = pitch(x, sr)
        # the longest hole inside the line
        e = np.array([np.abs(x[a:a + 480]).max() for a in range(0, len(x), 480)]) > .03 * np.abs(x).max()
        hole, c = 0, 0
        for on in e:
            c = 0 if on else c + 1
            hole = max(hole, c)
        S[k] = dict(match=round(SequenceMatcher(None, words(L[i][1]), words(h)).ratio(), 2), heard=h, sec=round(len(x) / sr, 2), f0=f0, move=sp, hole=round(hole * 480 / sr, 2), rate=round(len(L[i][1]) / (len(x) / sr), 1))
        json.dump(S[k], open(f'{P}.{k}', 'w'))
    for q in glob.glob(P + '.*'):                              # parts working side by side: each take leaves its own note
        S[q[len(P) + 1:]] = json.load(open(q))
    json.dump(S, open(P, 'w'), indent=0)


def choose(show=True):
    S, out = json.load(open(P)), {}
    for w in dict.fromkeys(x[1] for x in LINES + EXTRA):
        ids = [x[0] for x in LINES + EXTRA if x[1] == w]
        C = {i: sorted(int(k.rsplit('_', 1)[1]) for k in S if k.rsplit('_', 1)[0] == i) for i in ids}
        C = {i: [PICK[i]] if i in PICK else c for i, c in C.items()}
        F = {(i, k): (feat(*load(i, k)), S[f'{i}_{k}']) for i in ids for k in C[i]}
        best = {i: max(C[i], key=lambda k: F[i, k][1]['match']) for i in ids}
        for _ in range(8):
            for i in ids:
                o = [j for j in ids if j != i] or [i]
                m, f = np.median([F[j, best[j]][0] for j in o], axis=0), np.median([F[j, best[j]][1]['f0'] or 0 for j in o])
                r = np.median([F[j, best[j]][1]['rate'] for j in o])

                def cost(k):
                    v, s = F[i, k]
                    c = np.sqrt(((v - m) ** 2).mean()) + 4 * (1 - s['match']) + 1.0 * max(0, s['hole'] - .8)
                    c += .07 * min(18, abs(12 * np.log2(s['f0'] / f))) if f and s['f0'] else 0
                    return c + .06 * max(0, r * .55 - s['rate'])
                best[i] = min(C[i], key=cost)
        out.update(best)
        if show:
            print(f'--- {w}')
            for i in ids:
                s = S[f'{i}_{best[i]}']
                print(i, 'take', best[i], s['match'], f"{s['sec']}s f0 {s['f0']} hole {s['hole']}", '|', s['heard'], '' if s['match'] > .92 else f'   <-- WANT: {L[i][1]}')
    return out


def make():
    os.makedirs(V, exist_ok=True)
    env = {}
    for i, k in choose(False).items():
        x, sr = load(i, k)
        if i in CUT:
            x = x[:int(CUT[i] * sr)]
            x[-sr // 4:] *= np.linspace(1, 0, sr // 4)
        q = f'{V}/{i}.raw.wav'
        sf.write(q, x / (np.abs(x).max() + 1e-9) * .8, sr)
        af = FXL.get(i, FX.get(L[i][0], PLAIN))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', q, '-af', (f'asetrate={int(sr * .88)},atempo={1 / .88:.4f},' if i == 'q05' else '') + f'asetrate={int(sr * FAST.get(L[i][0], 1))},aresample=48000,{af},acompressor=threshold=-20dB:ratio=3:attack=5:release=90,loudnorm=I=-18:TP=-2:LRA=7' + LAST.get(i, ''), '-ar', '48000', '-ac', '1', f'{V}/{i}.wav'], check=True)
        os.remove(q)
        env[i] = round(sf.info(f'{V}/{i}.wav').duration, 3)
    json.dump(env, open(V + '/len.json', 'w'))
    print(len(env), 'lines', round(sum(env.values()), 1), 's of speech')


{'score': score, 'plan': choose, 'make': make}[sys.argv[1]]() if __name__ == '__main__' else None
