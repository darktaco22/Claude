"""Question 109. python3 -I test.py <hourly folder> <folder with c/*.json funding, or -> <btc npz> <minimum $ volume> <title>"""
import os, sys
import numpy as np
A = sys.argv[1:]; src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../pumps/test.py')).read().split('def trade(')[0]; exec(src); rest = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../pumps/test.py')).read(); mid_ = 'def coin(a)' + rest.split('def coin(a)')[1].split("if __name__")[0]
def trade(O, H, L, C, F, e):
    "the mirror: bought at the open of hour e"
    px = O[e]; f = 0.; n = len(C)
    for j in range(e, min(n, e + 168)):
        f -= F[j]                                                                             # longs pay positive funding
        if L[j] <= px * .5: x = min(px * .5, O[j]) * .995; return j, x / px - 1 - COST * (1 + x / px) + f, 'stop'
        if H[j] >= px * 1.25: return j, .25 - COST * 2.25 + f, 'target'
    return j, C[j] / px - 1 - COST * (1 + C[j] / px) + f, 'time' if j == e + 167 else 'market ended'
VMIN = float(A[3]); mid_ = mid_.replace('V[e - 1] < 5e6', 'V[e - 1] < VMIN').replace("path = -(C[e:j + 1] / O[e] - 1) + np.cumsum(F[e:j + 1])", "path = (C[e:j + 1] / O[e] - 1) - np.cumsum(F[e:j + 1])"); assert 'VMIN' in mid_ and '(C[e:j + 1] / O[e] - 1) - np' in mid_; exec(mid_)
if __name__ == '__main__':
    q = np.load(A[2]); b = np.full(NH, np.nan); b[int(q['a']):int(q['a']) + q['z'].shape[1]] = q['z'][3]; ix = np.maximum.accumulate(np.where(np.isfinite(b), np.arange(NH), 0)); b = b[ix]; files = sorted(glob.glob(A[0].rstrip('/') + '/*USDT.npz')); T = run(files, A[1].rstrip('/') + '/', .5)
    lo, hi = (hh(2021, 1), hh(2026, 5)) if 'seen' in A[4] else (0, NH); T = [t for t in T if lo <= t[0] < hi]; hedge = lambda t: b[t[1]] / b[t[0] - 1] - 1 + .0019; TH = [(t[0], t[1], t[2] - hedge(t), *t[3:]) for t in T]
    print(A[4], '|', len(files), 'coins'); stats(T, 'buy'); stats(TH, 'buy less Bitcoin'); s = sorted(t[2] for t in T); k = max(1, len(s) // 100); print(f'without the best 1% ({k}): {np.mean(s[:-k]):+.2%}')
    print('by year', {y: (len(w), f'{np.mean([t[2] for t in w]):+.1%}', f'{np.mean([t[2] for t in x]):+.1%}') for y in range(2020, 2027) if (w := [t for t in T if hh(y, 1) <= t[0] < hh(y + 1, 1)]) and (x := [t for t in TH if hh(y, 1) <= t[0] < hh(y + 1, 1)])}); account(T, lo, hi)
