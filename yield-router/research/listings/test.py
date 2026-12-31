"""Question 100 as in PLAN.txt. python3 -I test.py <regions data folder> design | final <up|cb> <entry hours> <days> <short|long>"""
import datetime as D, json, os, re, sys
import numpy as np
W = sys.argv[1].rstrip('/') + '/'; MODE = sys.argv[2]; a0 = D.datetime(2021, 1, 1); CUT = D.datetime(2025, 1, 1); SY = {}
for f in sorted(os.listdir(W + 'day')): SY.setdefault(re.sub(r'^(1000000|10000|1000|1M)', '', f[:-9]), f[:-5])
def load(s):
    z = np.load(W + 'perp/' + s + '.npz'); return z['p'], z['v'], np.nan_to_num(np.load(W + 'fund/' + s + '.npz')['p'])
bp, _, bf = load('BTCUSDT'); C = .00095
def events(x):
    out, why = [], {}
    for c, t in json.load(open(W + f'first_{x}.json')).items():
        t = D.datetime.fromisoformat(t); h = int((t - a0).total_seconds() // 3600)
        if t < D.datetime(2021, 2, 1): why['before'] = why.get('before', 0) + 1; continue
        if h >= len(bp) or c in ('BTC', 'USDT', 'USDC'): continue
        p, v, f = load(SY[c]); w = v[h - 168:h]
        if np.isfinite(p[h - 168:h]).sum() < 160: why['no perp yet'] = why.get('no perp yet', 0) + 1; continue
        if np.nansum(w) / 7 < 5e6: why['small'] = why.get('small', 0) + 1; continue
        out.append((c, t, h, p, f))
    return out, why
def trade(e, lag, days, sign):
    """sign -1 = short the coin, long BTC. Entry at the close of candle h+lag-1, i.e. lag hours after the market's first hour began"""
    c, t, h, p, f = e; i = h + lag; j = i + 24 * days
    if j >= len(p) or not np.isfinite(p[i]): return None
    px = p[i:j + 1].copy(); g = np.where(np.isfinite(px))[0]; j = i + g[-1]; k = np.arange(j - i + 1); px = np.interp(k, g, px[g]); r = px / px[0] - 1
    if sign < 0 and (r >= 1).any(): j = i + min(int(np.argmax(r >= 1)) + 1, len(k) - 1)
    rc = np.interp(j, np.arange(i, i + len(px)), px) / px[0] - 1; rb = bp[j] / bp[i] - 1; return sign * (rc - rb) - sign * (f[i + 2:j + 2].sum() - bf[i + 2:j + 2].sum()) - 4 * C
def show(E, lag, days, sign):
    R = [(e[0], e[1], trade(e, lag, days, sign)) for e in E]; R = [r for r in R if r[2] is not None]; x = np.array([r[2] for r in R])
    if len(x) < 5: return len(x), None, f'{len(x)} trades'
    wk = {}; [wk.setdefault(r[1].strftime('%G-%V'), []).append(r[2]) for r in R]; m = x.mean(); se = np.sqrt(sum(sum(y - m for y in v) ** 2 for v in wk.values())) / len(x); o = np.sort(x)
    return len(x), m / se, f'{len(x):3d} trades in {len(wk)} weeks, average {m:+.2%}, middle {np.median(x):+.2%}, won {np.mean(x > 0):.0%}, t {m / se:+.1f}, without the best 3 {o[:-3].mean():+.2%}, worst {o[0]:+.0%}'
if MODE == 'design':
    for x in ('up', 'cb'):
        E, why = events(x); a = [e for e in E if e[1] < CUT]; print({'up': 'Upbit', 'cb': 'Coinbase'}[x], 'usable listings', len(E), 'to 2024:', len(a), 'left out', why)
        for lag in (1, 24):
            for d in (3, 14):
                for s in (-1, 1): print(f'  entry {lag:2d} h, {d:2d} days, {"short" if s < 0 else "long "}:', show(a, lag, d, s)[2])
else:
    x, lag, d, s = sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), -1 if sys.argv[6] == 'short' else 1; E, _ = events(x); print('design', show([e for e in E if e[1] < CUT], lag, d, s)[2]); print('kept  ', show([e for e in E if e[1] >= CUT], lag, d, s)[2])
