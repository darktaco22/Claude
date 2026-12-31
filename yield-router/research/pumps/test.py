"""Question 108. python3 -I test.py <hourly folder> <young data folder> check | unseen | all"""
import datetime as D, glob, json, os, re, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
MAJORS = {'BTC', 'ETH', 'SOL', 'XRP', 'BNB', 'DOGE', 'ADA', 'LTC', 'BCH', 'TRX', 'LINK', 'AVAX', 'DOT'}; core = lambda s: re.sub(r'^(1000000|10000|1000|1M)', '', s[:-4]); D0 = D.date(2020, 9, 1).toordinal() - D.date(1970, 1, 1).toordinal(); NH = (D.date(2026, 12, 1) - D.date(2020, 9, 1)).days * 24; COST = .00145
def rmin(x, w):                                                                               # lowest of the last w + 1 values, the window cut at the start as in short_pumps
    y = np.concatenate([np.full(w, np.inf), x]); return np.lib.stride_tricks.sliding_window_view(y, w + 1).min(1)
def signals(H, L, C, X):
    run = C / rmin(L, 72) - 1; out, last = [], -10 ** 9
    for i in np.where(run >= X)[0]:
        if i < 336 or i >= len(C) - 1 or i - last < 168: continue
        if run[i] >= run[np.arange(i - 336, i - 72, 6)].max(): out.append(int(i)); last = i
    return out, run
def entry(H, C, i, drop=.15):
    top = H[i]
    for j in range(i + 1, min(len(C), i + 168)):
        top = max(top, H[j])
        if C[j] <= top * (1 - drop): return j + 1
    return None
def trade(O, H, L, C, F, e):
    px = O[e]; f = 0.; n = len(C)
    for j in range(e, min(n, e + 168)):
        f += F[j]
        if H[j] >= px * 1.25: x = max(px * 1.25, O[j]) * 1.005; return j, 1 - x / px - COST * (1 + x / px) + f, 'stop'
        if L[j] <= px * .5: return j, .5 - COST * 1.5 + f, 'target'
    return j, 1 - C[j] / px - COST * (1 + C[j] / px) + f, 'time' if j == e + 167 else 'market ended'
def coin(a):
    f, yf, X = a; s = os.path.basename(f)[:-4]; q = np.load(f); a0, Z = int(q['a']), q['z'].astype(float); fd = json.load(open(yf + 'c/' + s + '.json'))['f'] if os.path.exists(yf + 'c/' + s + '.json') else {}; res = []
    if core(s) in MAJORS or Z.shape[1] < 400: return res
    v = np.nan_to_num(Z[4]); v24 = np.convolve(v, np.ones(24))[:len(v)]; ok = np.isfinite(Z[3]) & (v24 > 0); g = np.where(ok)[0]
    if len(g) == 0: return res
    cut = np.concatenate([[0], np.where(np.diff(g) >= 240)[0] + 1, [len(g)]])
    for i0, i1 in zip(cut, cut[1:]):
        lo, hi = g[i0], g[i1 - 1] + 1
        if hi - lo < 400: continue
        O, H, L, C = (Z[k, lo:hi].copy() for k in range(4)); m = ~np.isfinite(C); ix = np.maximum.accumulate(np.where(m, 0, np.arange(len(C)))); C = C[ix]
        for x in (O, H, L): x[m] = C[m]
        V = v24[lo:hi]; F = np.array([fd.get(str((a0 + lo + j) // 24 + D0), 0) / 24 for j in range(0, hi - lo)]); S, run = signals(H, L, C, X); free = 0
        for i in S:
            e = entry(H, C, i)
            if e is None or e >= len(C) - 1 or V[e - 1] < 5e6 or e < free: continue
            j, r, why = trade(O, H, L, C, F, e); free = j + 1; path = -(C[e:j + 1] / O[e] - 1) + np.cumsum(F[e:j + 1]); path[-1] = r; res.append((a0 + lo + e, a0 + lo + j, r, why, s, round(float(run[i]), 2), path.astype(np.float32)))
    return res
def run(files, yf, X):
    with ProcessPoolExecutor(min(8, os.cpu_count() or 2)) as ex: return sorted((t for x in ex.map(coin, [(f, yf, X) for f in files], chunksize=8) for t in x), key=lambda t: (t[0], t[4]))
hh = lambda y, m: (D.date(y, m, 1) - D.date(2020, 9, 1)).days * 24
def stats(T, name):
    if len(T) < 5: print(name, len(T), 'trades'); return
    r = np.array([t[2] for t in T]); w = np.array([t[0] // 168 for t in T]); m = r.mean(); se = np.sqrt(sum((r[w == k] - m).sum() ** 2 for k in set(w))) / len(r); s = np.sort(r); why = {k: sum(t[3] == k for t in T) for k in ('stop', 'target', 'time', 'market ended')}
    print(f'{name}: {len(r)} trades in {len(set(w))} weeks, {m:+.2%} a trade, t {m / se:+.1f}, won {np.mean(r > 0):.0%}, typical {np.median(r):+.1%}, worst {s[0]:+.0%}, without best five {s[:-5].mean():+.2%}, without worst five {s[5:].mean():+.2%}, exits {why}')
def account(T, a, z, size=.1, slots=10):
    E = np.zeros(NH); op = []; used = 0
    for t in T:
        op = [x for x in op if x > t[0]]
        if len(op) >= slots or not a <= t[0] < z: continue
        op.append(t[1]); used += 1; p = t[6]; d = np.diff(np.concatenate([[0], p])); E[t[0]:t[0] + len(p)] += d * size
    d = E[a:z][:(z - a) // 24 * 24].reshape(-1, 24).sum(1); c = 1 + np.cumsum(d); print(f'   $1,000, ten places of $100: {used} trades, $ a day {d.mean() * 1000:+.2f}, per risk {d.mean() / max(d.std(), 1e-9) * 365 ** .5:+.2f}, worst drop {(1 - c / np.maximum.accumulate(c)).max():.0%}')
if __name__ == '__main__':
    HF, YF, MODE = sys.argv[1].rstrip('/') + '/', sys.argv[2].rstrip('/') + '/', sys.argv[3]; files = sorted(glob.glob(HF + '*USDT.npz')); cutoff = hh(2026, 5)
    for X in (.5, 1.):
        T = run(files, YF, X); U = [t for t in T if hh(2021, 1) <= t[0] < cutoff]; K = [t for t in T if t[0] >= cutoff]
        if MODE == 'check': print('X', X, 'coins', len(files), 'trades', len(T), 'unseen', len(U), 'by year', {y: sum(hh(y, 1) <= t[0] < hh(y + 1, 1) for t in T) for y in range(2021, 2027)}); continue
        stats(U, f'spike over {X:.0%}, unseen 2021-01 to 2026-04'); print('   by year', {y: (len(q), f'{np.mean(q):+.1%}') for y in range(2021, 2027) if (q := [t[2] for t in U if hh(y, 1) <= t[0] < hh(y + 1, 1)])}); account(U, hh(2021, 1), cutoff)
        if MODE == 'all': stats(K, f'spike over {X:.0%}, known part 2026-05 to 11'); account(K, cutoff, NH); s = sorted(U, key=lambda t: t[2]); print('   worst', [(t[4], str(D.date(2020, 9, 1) + D.timedelta(int(t[0] // 24))), f'{t[2]:+.0%}') for t in s[:6]])
