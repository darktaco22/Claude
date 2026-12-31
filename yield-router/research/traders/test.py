"""Question 75, the gate as written in PLAN.txt. python3 -I test.py <data folder> design | final"""
import datetime as D, json, sys
import numpy as np
W = sys.argv[1].rstrip('/') + '/'; MODE = sys.argv[2]; ts = lambda y, m: D.datetime(y, m, 1, tzinfo=D.timezone.utc).timestamp() * 1000
M = [(y, m) for y in range(2023, 2027) for m in range(1, 13)] + [(2027, 1)]; T = np.array([ts(*x) for x in M]); now = max(json.loads(l)['t'] for l in open(W + 'd/pf.jsonl')); T[-1] = min(T[-1], now); NM = len(T) - 1
R, RO, AV, TURN = [], [], [], []
for l in open(W + 'd/pf.jsonl'):
    q = json.loads(l); h = q['h'].get('perpAllTime'); a = q['h'].get('allTime')
    if not h or len(h['pnl']) < 4: continue
    t = np.array([x[0] for x in h['pnl']], float); p = np.array([float(x[1]) for x in h['pnl']]); ta = np.array([x[0] for x in a['av']], float); v = np.array([float(x[1]) for x in a['av']])     # whole account value: some keep the money on the spot side
    i = np.searchsorted(t, T, 'right') - 1; ok = (i >= 0) & (T - t[np.maximum(i, 0)] <= 16 * 864e5); P = np.where(ok, p[np.maximum(i, 0)], np.nan); j = np.searchsorted(ta, T, 'right') - 1; V = np.where((j >= 0) & (T - ta[np.maximum(j, 0)] <= 16 * 864e5), v[np.maximum(j, 0)], np.nan)
    top = np.array([v[:k + 1].max() if k >= 0 else np.nan for k in j]); dp = np.diff(P); R.append(np.clip(dp / np.maximum(top[1:], 1), -1, 1)); RO.append(np.clip(dp / np.maximum(V[:-1], 1), -1, 1)); AV.append(V[:-1])
    TURN.append(float(h['vlm'] or 0) / max(1, np.mean(v)) / max(1, (ta[-1] - ta[0]) / 864e5))
R, RO, AV, TURN = map(np.array, (R, RO, AV, TURN)); print('accounts read', len(R))
def score(m, last=None, base=None):
    x = R[:, :m] if last is None else R[:, max(0, m - last):m]; k = np.isfinite(x).sum(1); all_n = np.isfinite(R[:, :m]).sum(1); ok = (all_n >= 6) & (AV[:, m] >= 1e4) & np.isfinite(RO[:, m]) & (k > 1)
    if base is not None: ok &= base
    with np.errstate(all='ignore'): mu = np.nanmean(x, 1); sd = np.nanstd(x, 1, ddof=1)
    med = np.median(sd[ok]); return np.where(ok, mu / np.sqrt((k * sd ** 2 + 6 * med ** 2) / (k + 6)) * k / (k + 6), np.nan)
def table(name, months, **kw):
    G = {k: [] for k in ('top 1%', 'top 5%', 'top 20%', 'middle', 'bottom 20%')}; N = []
    for m in months:
        s = score(m, **kw); i = np.where(np.isfinite(s))[0]; i = i[np.argsort(-s[i], kind='stable')]; n = len(i); N.append(n)
        for k, (a, b) in {'top 1%': (0, .01), 'top 5%': (0, .05), 'top 20%': (0, .2), 'middle': (.4, .6), 'bottom 20%': (.8, 1)}.items(): G[k].append(RO[i[int(a * n):max(int(b * n), int(a * n) + 1)], m].mean())
    G = {k: np.array(v) for k, v in G.items()}; print(f'\n{name}: {len(months)} months, {min(N)} to {max(N)} accounts a month')
    for k, v in G.items(): d = v - G['middle']; print(f'  {k:11s} next month {v.mean():+7.2%}  months up {np.mean(v > 0):.0%}  against the middle {d.mean():+7.2%}' + ('' if k == 'middle' else f'  t {d.mean() / d.std(ddof=1) * len(d) ** .5:+.1f}'))
idx = lambda a, b: [k for k in range(NM) if a <= M[k] <= b]; seg = idx((2025, 1), (2026, 5)) if MODE == 'design' else idx((2026, 6), (2026, 12))
table('GATE, all months of the record', seg)
if MODE == 'design': table('side look: last 3 months only', seg, last=3); table('side look: without very fast accounts', seg, base=TURN < 20)
