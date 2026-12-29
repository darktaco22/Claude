"""python3 clock.py : puts the breaths of lines.GAP into the takes (/root/bray/vo -> /root/bray/vo2) and lays the lines on the clock -> /root/bray/time.json (lines, words, business, end)."""
import json
import os
B_ = os.environ.get('BRAY', '/root/bray')
import numpy as np
import soundfile as sf
from lines import GAP, L, S, SC
V, O = f'{B_}/vo', f'{B_}/vo2'
os.makedirs(O, exist_ok=True)
W = json.load(open(f'{B_}/words.json'))
LEN = {}
for i in L:
    x, sr = sf.read(f'{V}/{i}.wav')
    w = [list(q) for q in W[i]]
    e = np.convolve(np.abs(x), np.ones(sr // 60) / (sr // 60), 'same')
    for k, d in sorted(GAP.get(i, []), reverse=True):             # cut at the quietest spot between the two words
        a, b = int((w[k - 1][1] + w[k - 1][2]) / 2 * sr), int((w[k][1] + .05) * sr)
        c = a + int(np.argmin(e[a:b]))
        f = min(240, c)
        x = np.concatenate([x[:c - f], x[c - f:c] * np.linspace(1, 0, f), np.zeros(int(d * sr)), x[c:c + f] * np.linspace(0, 1, f), x[c + f:]])
        for q in w[k:]:
            q[1], q[2] = q[1] + d, q[2] + d
        w[k - 1][2] = min(w[k - 1][2], c / sr)
    sf.write(f'{O}/{i}.wav', x, sr)
    W[i], LEN[i] = w, len(x) / sr
t, AT, BZ = 0, {}, {}
for x in S:
    if x[0] == '*':
        BZ[x[2]] = round(t, 3)
        t += x[1]
    elif isinstance(x[3], str):                                 # '@h08+.05' = together with h08
        a, b = x[3][1:].split('+')
        AT[x[0]] = round(AT[a] + float(b), 3)
        t = max(t, AT[x[0]] + LEN[x[0]])
    else:
        t += x[3]
        AT[x[0]] = round(t, 3)
        t += LEN[x[0]]
t = np.ceil(t * 24 - 1e-6) / 24                                  # whole frames: the scenes are joined later
json.dump(dict(end=round(t, 5), lines={i: (a, LEN[i]) for i, a in AT.items()}, words={i: [(q[0], round(q[1] + AT[i], 3), round(q[2] + AT[i], 3), q[3]) for q in W[i]] for i in L}, biz=BZ), open(f'{B_}/time{SC}.json', 'w'), indent=0)
print('END', round(t, 2), BZ)
