"""Question 75, step 2: copy the slow good accounts one hour later, as fixed in PLAN.txt. python3 -I copy.py <traders folder> <regions data folder> check | design | final   ('check' prints counts only)"""
import datetime as D, glob, json, os, sys
import numpy as np
W, P, MODE = sys.argv[1].rstrip('/') + '/', sys.argv[2].rstrip('/') + '/', sys.argv[3]; A0 = int(D.datetime(2021, 1, 1, tzinfo=D.timezone.utc).timestamp()); Z = 51840
h0 = (int(D.datetime(2024, 9, 1, tzinfo=D.timezone.utc).timestamp()) - A0) // 3600; N = Z - h0; ms = lambda y, m: int(D.datetime(y, m, 1, tzinfo=D.timezone.utc).timestamp() * 1000); hr = lambda t: int((t / 1000 - A0) // 3600) - h0
pick = json.load(open(W + 'cand.json'))['pick']; MON = [k for k in sorted(pick) if k <= '2026-11']; start = lambda k: ms(int(k[:4]), int(k[5:])); nxt = lambda k: ms(int(k[:4]) + (k[5:] == '12'), int(k[5:]) % 12 + 1)
AV = {}
for l in open(W + 'read1/d/pf.jsonl'): q = json.loads(l); AV[q['a']] = q['h']['allTime']['av']
def perp(c):
    if ':' in c or c.startswith('@') or '/' in c: return None
    for s in ((('1000' + c[1:]) if c[0] == 'k' and c[1:].isupper() else c) + 'USDT', '1000' + c + 'USDT'):
        if os.path.exists(P + 'perp/' + s + '.npz'): return s
PX, FU, ix, skipped = [], [], {}, {}
def coin(c):
    if c not in ix:
        s = perp(c)
        if s is None: ix[c] = None
        else: ix[c] = len(PX); PX.append(np.load(P + 'perp/' + s + '.npz')['p'][h0:].astype(float)); FU.append(np.nan_to_num(np.load(P + 'fund/' + s + '.npz')['p'][h0:]))
    return ix[c]
def book(X):
    """hourly position (units) per coin known at the end of each hour, and the closed positions [(closed at, hours held)]"""
    pos, op, done = {}, {}, []
    by = {}
    for c, px, sz, side, t, sp in X: by.setdefault(c, []).append((t, float(sp), float(sp) + (1 if side == 'B' else -1) * float(sz)))
    for c, F in by.items():
        for t, a, b in F:
            z = abs(b) < 1e-9 * max(1, abs(a))
            if z or a * b < 0:
                if c in op: done.append((t, (t - op.pop(c)) / 36e5))
                if a * b < 0: op[c] = t
            elif abs(a) < 1e-12: op[c] = t
        i = coin(c)
        if i is None: skipped[c] = skipped.get(c, 0) + len(F); continue
        u = np.zeros(N); u[:max(0, min(N, hr(F[0][0])))] = F[0][1]
        for (t, a, b), nx in zip(F, F[1:] + [None]):
            lo, hi = max(0, hr(t)), N if nx is None else min(N, max(0, hr(nx[0])))
            if hi > lo: u[lo:hi] = 0. if abs(b) < 1e-9 * max(1, abs(a)) else b            # hour lo ends after the fill
        pos[i] = u
    return pos, done
B, info = {}, {}
for f in glob.glob(W + 'f/*.json'):
    q = json.load(open(f))
    if q['fast'] is None and q['x']: p, d = book(q['x']); B[q['a']] = p; info[q['a']] = (d, q['x'][0][4], len(q['x']))
n = len(PX); PX = np.array(PX); FU = np.array(FU); have = {a for a in info}; CH = {}; cnt = []
for k in MON:
    s = start(k); ch = []; unc = 0
    for a in pick[k]:
        if a not in have: continue
        d, first, m = info[a]
        if m >= 9000 and first > s - 30 * 864e5: unc += 1; continue                       # its older fills no longer exist
        x = [h for t, h in d if s - 90 * 864e5 <= t < s]
        if len(x) >= 5 and np.median(x) >= 24: ch.append(a)
    CH[k] = ch[:30]; cnt.append((k, len(pick[k]), len(CH[k]), unc))
W0 = np.zeros((n, N))
def avs(a):
    v = AV[a]; t = np.array([hr(x[0]) for x in v]); y = np.array([float(x[1]) for x in v]); i = np.searchsorted(t, np.arange(N), 'right') - 1; return np.where(i >= 0, y[np.maximum(i, 0)], np.nan)
for k in MON:
    if not CH[k]: continue
    lo, hi = max(0, hr(start(k))), min(N, hr(nxt(k)))
    for a in CH[k]:
        v = avs(a)[lo:hi]
        for i, u in B[a].items(): W0[i, lo:hi] += np.nan_to_num(np.clip(u[lo:hi] * PX[i, lo:hi] / np.maximum(v, 1), -1, 1)) / len(CH[k])
if MODE == 'check':
    print('accounts with fills', len(B), 'coins', n); print('month, candidates, chosen, not covered:', cnt); print('not testable fills', sum(skipped.values()), 'of', sum(v[2] for v in info.values())); g = np.abs(W0).sum(0); print('gross share of the money, average %.2f, hours with any position %.0f%%' % (g[g > 0].mean() if (g > 0).any() else 0, (g > 0).mean() * 100)); sys.exit()
def run(lag=1, cost=.00095, W0=W0):
    r = np.zeros((n, N)); r[:, 1:] = np.nan_to_num(PX[:, 1:] / PX[:, :-1] - 1)
    T = np.zeros((n, N)); T[:, lag:] = W0[:, :-lag]                                         # the share seen at the end of hour h is held from the end of hour h+lag
    held = np.zeros((n, N)); held[:, 1:] = T[:, :-1]; g = (held * r).sum(0); sc = np.zeros(N); d = N // 24
    for j in range(31, d): x = g[24 * (j - 30):24 * j].reshape(30, 24).sum(1); s = x.std(ddof=1) * 365 ** .5; sc[24 * j:24 * j + 24] = .2 / s if s > 0 else 0
    gross = np.abs(T).sum(0); sc = np.minimum(sc, 1.5 / np.maximum(gross, 1e-9)); S = T * sc; H = np.zeros((n, N)); H[:, 1:] = S[:, :-1]; turn = np.abs(np.diff(np.concatenate([np.zeros((n, 1)), S], 1), axis=1)).sum(0)
    F = np.zeros((n, N)); F[:, :] = FU; y = (H * r).sum(0) - (H * F).sum(0) - cost * turn; return y.reshape(d, 24).sum(1), turn.reshape(d, 24).sum(1), H
def show(x):
    x = x[np.argmax(x != 0):]; c = np.cumprod(1 + x); mo = [x[i:i + 30].sum() > 0 for i in range(0, len(x) - 29, 30)]; s = x.mean() / x.std(ddof=1) * 365 ** .5
    return f'per risk {s:+.2f}  t {s * (len(x) / 365) ** .5:+.1f}  $ a day {x.mean() * 1000:+.2f}  worst drop {(1 - c / np.maximum.accumulate(c)).max():.0%}  months up {np.mean(mo):.0%}'
day = lambda k: hr(start(k)) // 24
if __name__ == '__main__':
    a, c, z = day('2025-01'), day('2026-06'), N // 24
    for lag in (1, 4):
        y, t, H = run(lag); print(f'delay {lag} h design', show(y[a:c]), f'traded a day {t[a:c].mean():.2f}', *(['| kept', show(y[c:z])] if MODE == 'final' else []))
    y, t, _ = run(1, 0); print('design before costs', show(y[a:c])); np.save(W + 'copy.npy', run(1)[0])
