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


def flow(x, sr, w, want):
    """The pauses inside a line, as a person makes them: every hole gets a length that fits its comma or full stop, a longer one only where GAP asks for a beat, none in the middle of a phrase. A hole is made
    longer or shorter in its own quiet middle, with its own quiet noise, never with digital silence, and never by cutting through a sound."""
    h = int(.01 * sr)
    e = np.array([np.sqrt((x[a:a + h] ** 2).mean()) for a in range(0, len(x) - h, h)])
    q, holes, k = e < .04 * np.percentile(e, 97), [], 0
    while k < len(q):
        j = k
        while j < len(q) and q[j]:
            j += 1
        if j - k >= 6 and k > 5 and j < len(q) - 5:
            holes.append((k * .01, j * .01))
        k = max(j, k + 1)
    P, last, out, s = [], 0, [], 0
    for a, b in holes:
        n = min(range(1, len(w)), key=lambda n: abs((w[n][1] + w[n - 1][2]) / 2 - (a + b) / 2)) if len(w) > 1 else 0
        c = w[n - 1][0][-1] if n else ''
        full, comma = c in '.?!', c == ','
        new = b - a
        if n in want and (full or comma):
            new = min(max(b - a, .12) + want[n], .50 if full else .28)
            want = {u: v for u, v in want.items() if u != n}
        new = min(new, .50 if full and new > b - a else .36 if full else .28 if comma else .12)
        P.append((a, b, new, n))
    for a, b, new, n in P:
        d = new - (b - a)
        if abs(d) < .02:
            continue
        f, m = int(.012 * sr), int((a + b) / 2 * sr)
        if d < 0:
            u, v = int(m + d / 2 * sr), int(m - d / 2 * sr)
            mid = x[u - f // 2:u + f // 2] * np.linspace(1, 0, f // 2 * 2) + x[v - f // 2:v + f // 2] * np.linspace(0, 1, f // 2 * 2)
            out += [x[s:u - f // 2], mid]
            s = v + f // 2
        else:
            t = x[int((a + .25 * (b - a)) * sr):int((b - .25 * (b - a)) * sr)]
            t = np.concatenate([t, t[::-1]])                            # its own noise, there and back
            t = np.tile(t, int(d * sr) // len(t) + 1)[:int(d * sr)]
            out += [x[s:m], t]
            s = m
        for y in w[n:]:
            y[1], y[2] = y[1] + d, y[2] + d
    return np.concatenate(out + [x[s:]]), w


for i in L:
    x, sr = sf.read(f'{V}/{i}.wav')
    w = [list(q) for q in W[i]]
    x, w = flow(x, sr, w, dict(GAP.get(i, [])))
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
