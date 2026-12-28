"""Auto pairs (12-28): four $1,000 PAPER books, run by live_paper.py every 15 minutes in a background thread. The chip-pair rule without hand-picked pairs:
once a week the book looks only at the past LOOK days of Hyperliquid's cheap-fee 'xyz' markets (stocks, funds, commodities; at least MINVOL $ a day),
keeps the pairs whose hourly moves correlate over CORR and takes the TOP pairs on which the rule itself did best (return / swing after costs).
Rule per pair: 24 h z-score of log(a / b) on closed 15-minute bars beyond 2: short the leader, buy the laggard, LEG of the book per side; close at the mean or after 72 h. A pair that
is no longer picked keeps its open trade until its own exit. Positions are netted per market.
'auto pairs, random twin' trades randomly chosen pairs that pass the same filters: only if the first book beats its twin does the picking add anything.
Costs: live fee (growth mode 0.009%) + half the live spread + 0.5 bp; 'strict' = 0.095%. Evidence: RESEARCH.md 12-28. Paper only."""
import itertools, json, math, os, random, threading, time
try: import numpy as np
except ImportError: np = None              # the hourly GitHub run only reads this book (lines) and has no numpy
import chip_pairs as CP

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live', 'auto_pairs.json')
BOOKS = ('auto pairs', 'auto pairs, random twin', 'auto pairs, no loners', 'auto pairs, calm bigger')      # the third skips a pair when the leg that moved moved without its group
CALM = (0.6, 0.5, 2.0)                   # fourth book: leg = LEG x 0.6 x (usual 24 h swing of the week's picks / this pair's swing at entry), the ratio kept within 0.5 to 2; 0.6 = same average size at 15-minute checks (12-28, scratchpad/bots/regime)
LONE = 0.4                               # its 5 closest names went less than this share of its way (12-28, scratchpad/bots/filter)
CAP, LOOK, CORR, TOP, LEG, MINVOL, WIN, Z_IN, HOLD, KILL, MIN_TRADE = 1000.0, 42, 0.5, 30, 0.05, 3e6, 24, 2.0, 72, 0.22, 0.01
BAR = 900; BARS = WIN * 3600 // BAR      # live signals: 15-minute closes over the same 24 h, checked every 15 minutes (the weekly pick stays on hourly candles)
_T = dict(th=None, notes=[], tried=0)


# ---------- the rule (also used by the backtest scratchpad/verify/autopairs3.py) ----------
def zscores(S, WIN=WIN):
    """S: hours x pairs, log price ratios. z of the last value against its own WIN hours; NaN when an hour is missing or a jump over 25% sits inside."""
    T, P = S.shape; Z = np.full((T, P), np.nan)
    if T < WIN: return Z
    c1 = np.cumsum(np.vstack([np.zeros(P), np.nan_to_num(S)]), 0); c2 = np.cumsum(np.vstack([np.zeros(P), np.nan_to_num(S) ** 2]), 0)
    d = np.abs(np.diff(S, axis=0, prepend=S[:1])); bad = np.cumsum(np.vstack([np.zeros(P), np.isnan(S) | (np.nan_to_num(d) > .25)]), 0)
    m = (c1[WIN:] - c1[:-WIN]) / WIN; v = ((c2[WIN:] - c2[:-WIN]) / WIN - m * m) * WIN / (WIN - 1); ok = (bad[WIN:] - bad[:-WIN]) == 0
    with np.errstate(all='ignore'): Z[WIN - 1:] = np.where(ok & (v > 1e-12), (S[WIN - 1:] - m) / np.sqrt(np.maximum(v, 1e-12)), np.nan)
    return Z


def signals(Z):
    """Side of the first market per hour (-1, 0, 1), decided at that hour's close."""
    T, P = Z.shape; W = np.zeros((T, P), np.int8); p = np.zeros(P, np.int8); t0 = np.zeros(P, int)
    for t in range(T):
        z = Z[t]; ok = ~np.isnan(z); zz = np.where(ok, z, 0)
        out = (p != 0) & ((t - t0 > HOLD) | (ok & (p * zz > 0))); new = (p == 0) & ok & (np.abs(zz) > Z_IN)
        p = np.where(out, 0, np.where(new, -np.sign(zz).astype(np.int8), p)).astype(np.int8); t0 = np.where(new, t, t0); W[t] = p
    return W


def pick(names, C, O, fund, vol, cost, top=TOP, corr=CORR, minvol=MINVOL, rng=None):
    """names; C, O, fund, vol: hours x markets for the last LOOK days (closes, opens, hourly funding, $ volume); cost per $ per market.
    Returns [(a, b)] best first, or random ones that pass the same filters when rng is given."""
    T = len(C); days = max(1, T // 24); q = np.nan_to_num(vol)[-min(14, days) * 24:]; liq = np.median(q.reshape(-1, 24, len(names)).sum(1), 0)
    keep = [i for i in range(len(names)) if liq[i] >= minvol and cost[i] < .0008 and np.isfinite(C[:, i]).mean() > .5]
    if len(keep) < 4: return []
    lc = np.log(C[:, keep]); r = np.diff(lc, axis=0); r = np.where(np.abs(r) < .25, r, np.nan); a, b = np.triu_indices(len(keep), 1)
    good = np.isfinite(r); r0 = np.where(good, r, 0); g = good.astype(float); n = g.T @ g; sx = r0.T @ g; sxy = r0.T @ r0; sx2 = (r0 ** 2).T @ g
    with np.errstate(all='ignore'): cc = (sxy / n - sx / n * (sx / n).T) / np.sqrt((sx2 / n - (sx / n) ** 2) * ((sx2 / n - (sx / n) ** 2).T))
    m = (cc[a, b] > corr) & (n[a, b] > T * .5); a, b = a[m], b[m]
    if not len(a): return []
    P = [(names[keep[i]], names[keep[j]]) for i, j in zip(a, b)]
    if rng is not None: return rng.sample(P, min(top, len(P)))
    W = signals(zscores(lc[:, a] - lc[:, b])); K = np.array(keep); o = O[:, K]; ret = np.zeros_like(o); ret[:-1] = o[1:] / o[:-1] - 1; ret = np.nan_to_num(ret); ret[np.abs(ret) > .35] = 0
    x = ret - np.nan_to_num(fund[:, K]); pos = np.vstack([np.zeros((1, W.shape[1])), W[:-1]]); c = np.asarray(cost)[K]
    pl = pos * (x[:, a] - x[:, b]) - np.abs(np.diff(np.vstack([np.zeros((1, W.shape[1])), pos]), axis=0)) * (c[a] + c[b])
    d = pl[-days * 24:].reshape(days, 24, -1).sum(1); mean, sd = d.mean(0), d.std(0); s = np.where((sd > 0) & (mean > 0) & ((d != 0).mean(0) >= .35), mean / np.maximum(sd, 1e-12), -1)
    return [P[i] for i in np.argsort(-s)[:top] if s[i] > 0]


def closest(names, C, k=7):
    """{name: its k closest names, best first} by the correlation (at least 0.2) of hourly moves; C: hours x names, closes."""
    r = np.diff(np.log(C), axis=0); g = (np.isfinite(r) & (np.abs(np.nan_to_num(r, nan=9.)) < .25)).astype(float); r0 = np.where(g > 0, np.nan_to_num(r), 0); n = g.T @ g; sx = r0.T @ g; q = (r0 ** 2).T @ g
    with np.errstate(all='ignore'): c = (r0.T @ r0 / n - sx / n * (sx / n).T) / np.sqrt((q / n - (sx / n) ** 2) * (q / n - (sx / n) ** 2).T)
    c = np.where((n >= 200) & np.isfinite(c), c, -9); np.fill_diagonal(c, -9)
    return {a: [names[j] for j in np.argsort(-c[i])[:k] if c[i, j] > .2] for i, a in enumerate(names)}


def loner(X, peers, a, b, h):
    """True when the leg further from its own 24 h mean moved alone (news of one company tends not to come back)."""
    def dev(n):
        v = [math.log(X[n][str(q)]) for q in range(h - BARS, h) if str(q) in X.get(n, {})]
        return v[-1] - sum(v) / len(v) if len(v) >= BARS * 5 // 6 else None
    da, db = dev(a), dev(b)
    if da is None or db is None: return False
    m, d = (a, da) if abs(da) >= abs(db) else (b, db); g = [x for x in map(dev, [n for n in peers.get(m, []) if n not in (a, b)][:5]) if x is not None]
    return bool(g and d and sum(g) / len(g) / d < LONE)


def swing(C, pairs, days=14):
    """Median over the pairs of their average 24 h swing (standard deviation of log(a / b)) in the last days; C: {name: hourly closes, nan = missing}."""
    o = []
    for a, b in pairs:
        s = np.log(np.asarray(C[a][-days * 24:], float) / np.asarray(C[b][-days * 24:], float)); v = [x for x in (np.std(s[i - 24:i], ddof=1) for i in range(24, len(s) + 1)) if x == x]
        if v: o.append(sum(v) / len(v))
    return float(np.median(o)) if o else None


# ---------- live ----------
def load(): return json.load(open(F)) if os.path.exists(F) else {}


def ctx():
    for k in range(4):                                      # runs in a background thread, so it can wait for a busy feed (12-28 11:45: a refused call cost a whole step)
        d = CP.post({"type": "metaAndAssetCtxs", "dex": "xyz"})
        if d: break
        time.sleep(15)
    m, c = d; out = {}
    for a, x in zip(m['universe'], c):
        if a.get('isDelisted') or not x.get('markPx'): continue
        im = x.get('impactPxs'); px = float(x.get('midPx') or x['markPx']); half = (float(im[1]) - float(im[0])) / px / 2 if im else .003; g = a.get('growthMode') == 'enabled'
        out[a['name'].split(':')[-1]] = dict(px=px, mid=px, f=float(x.get('funding') or 0), c=CP.FEE[g] + max(0., half) + CP.SLIP, cheap=g, v=float(x.get('dayNtlVlm') or 0))
    return out


def candles(n, start, now, bar=3600):
    """{bar number: (open, close, $ volume)}; bar = 3600 or 900 seconds."""
    d = CP.post({"type": "candleSnapshot", "req": {"coin": 'xyz:' + n, "interval": "1h" if bar == 3600 else "15m", "startTime": start * 1000, "endTime": now * 1000}})
    return {int(x['t']) // 1000 // bar: (float(x['o']), float(x['c']), float(x['v']) * float(x['c'])) for x in d if int(x['t']) // 1000 < now} if isinstance(d, list) else {}


def choose(S, M, now):
    """Weekly: candles of every market that may qualify, then the picks of both books. Average funding is taken from the hourly log (S['fund']), 0 before."""
    N = sorted((n for n, x in M.items() if x['cheap'] and x['v'] >= MINVOL / 3 and x['c'] < .0008), key=lambda n: -M[n]['v'])[:80]; D = {}
    for n in N:
        D[n] = candles(n, now - LOOK * 86400, now); time.sleep(4)
    for k in range(2):                                      # a refused call must not cost a market its week (12-28: INTC, CBRS, RKLB were missing)
        for n in [n for n in N if len(D[n]) <= 24 * LOOK * .5 and M[n]['v'] >= MINVOL]: time.sleep(15); D[n] = candles(n, now - LOOK * 86400, now) or D[n]
    N = [n for n in N if len(D[n]) > 24 * LOOK * .5]
    if len(N) < 15: return False
    H = range(now // 3600 - LOOK * 24, now // 3600); A = np.array([[D[n].get(h, (np.nan,) * 3) for n in N] for h in H]); fd = S.get('fund') or {}
    f = np.tile([(fd.get(n) or [0, 1])[0] / max(24, (fd.get(n) or [0, 1])[1]) for n in N], (len(H), 1)); cost = [M[n]['c'] for n in N]
    P = pick(N, A[:, :, 1], A[:, :, 0], f, A[:, :, 2], cost); R = pick(N, A[:, :, 1], A[:, :, 0], f, A[:, :, 2], cost, rng=random.Random(now))
    if not P or not R: return False
    S['picks'] = {BOOKS[0]: [f'{a}/{b}' for a, b in P], BOOKS[1]: [f'{a}/{b}' for a, b in R]}; S['picks'][BOOKS[2]] = S['picks'][BOOKS[3]] = S['picks'][BOOKS[0]]; S['swing'] = swing({n: A[:, i, 1] for i, n in enumerate(N)}, P); nm = sorted({n for p in P for n in p}); S['peers'] = closest(nm, A[:, [N.index(n) for n in nm], 1]); S['picked'] = now; S['px'] = {}      # 15-minute closes are fetched right after
    S['fund'] = {n: [v[0] / 2, v[1] / 2] for n, v in fd.items()}; return True


def step(S, key, M, now):
    B = S.setdefault(key, dict(start=now, val=CAP, strict=CAP, peak=CAP, pos={}, pairs={}, last_t=None, funding=0.0, costs=0.0, traded=0.0, opened=0, closed=0, stopped=None, log=[])); h = now // BAR
    if B['last_t'] == now: return []
    notes = []
    for n, p in B['pos'].items():
        if n not in M: continue
        px = M[n]['px']; r = px / p['px']; k = next((q for s in CP.SPLITS for q in (s, 1 / s) if abs(r * q - 1) < .05), None) if not .6 < r < 1.6 else None
        if k: p['units'] *= k; p['px'] /= k; notes.append(f'[{key}] {n}: price {r:.3f}x in one step, treated as a stock split')
        fu = -p['units'] * px * CP.funding(n, B['last_t'], now, M[n]['f']); x = p['units'] * (px - p['px']) + fu; B['val'] += x; B['strict'] += x; B['funding'] += fu; p['px'] = px
    B['last_t'] = now; B['peak'] = max(B['peak'], B['val'])
    if not B['stopped'] and B['val'] < B['peak'] * (1 - KILL): B['stopped'] = now; notes.append(f"[{key}] stopped: {KILL:.0%} under its peak, everything is closed")
    X = S['px']; Z = {}; P = list(dict.fromkeys(list(B['pairs']) + S['picks'][key])); no = nc = 0
    B['skip'] = SK = {k: v for k, v in (B.get('skip') or {}).items() if k in P and now - v[1] <= HOLD * 3600}      # skipped pairs stay out until their own exit
    for k in P:
        a, b = k.split('/'); s = [math.log(X[a][str(q)] / X[b][str(q)]) if str(q) in X.get(a, {}) and str(q) in X.get(b, {}) else np.nan for q in range(h - BARS, h)]
        z = zscores(np.array(s)[:, None], BARS)[-1, 0]; z = None if z != z else float(z); o = B['pairs'].get(k); live = a in M and b in M
        if o:
            if (live and (B['stopped'] or (z is not None and o[0] * z > 0) or now - o[1] > HOLD * 3600)) or now - o[1] > (HOLD + 24) * 3600: del B['pairs'][k]; nc += 1; CP.note_trade(os.path.dirname(F), key, B, k, o[0], o[1], now, *[M[n]['px'] if n in M else None for n in (a, b)])
        elif k in SK:
            if z is not None and SK[k][0] * z > 0: del SK[k]
        elif k in S['picks'][key] and not B['stopped'] and z is not None and abs(z) > Z_IN and live and M[a]['cheap'] and M[b]['cheap'] and max(abs(M[a]['f']), abs(M[b]['f'])) < CP.PAYOUT:
            if key == BOOKS[2] and loner(X, S.get('peers') or {}, a, b, h): SK[k] = [-1 if z > 0 else 1, now]
            else:
                B['pairs'][k] = [-1 if z > 0 else 1, now]; no += 1; B.setdefault('px0', {})[k] = [M[a]['px'], M[b]['px']]; sd = np.nanstd(s, ddof=1)
                if key == BOOKS[3]: B['pairs'][k].append(round(CALM[0] * min(CALM[2], max(CALM[1], S['swing'] / sd)), 3) if S.get('swing') and sd > 0 else 1.0)
    w = {}
    for k, q in B['pairs'].items(): a, b = k.split('/'); s = q[0] * (q[2] if len(q) > 2 else 1); w[a] = w.get(a, 0) + s * LEG; w[b] = w.get(b, 0) - s * LEG
    val, turn = B['val'], 0.0
    for n in set(w) | set(B['pos']):
        if n not in M:
            if not w.get(n): B['pos'].pop(n, None)
            continue
        px = M[n]['px']; old = (B['pos'].get(n) or {}).get('units', 0.0); units = val * w.get(n, 0) / px; t = abs(units - old) * px
        if t < MIN_TRADE * val and abs(w.get(n, 0)) > 1e-9: continue
        if t: B['val'] -= t * M[n]['c']; B['costs'] += t * M[n]['c']; B['strict'] -= t * CP.STRICT; turn += t
        if abs(w.get(n, 0)) > 1e-9: B['pos'][n] = dict(units=units, px=px)
        else: B['pos'].pop(n, None)
    B['opened'] += no; B['closed'] += nc; B['traded'] += turn
    if now % 3600 == 0: B['log'] = (B['log'] + [[now, round(B['val'], 2), round(B['strict'], 2)]])[-24 * 120:]
    if no or nc: notes.append(f"[{key}] {no} pairs opened, {nc} closed, {len(B['pairs'])} open (traded ${turn:,.0f}, book ${B['val']:,.2f})")
    return notes


def hour(now):
    S = load(); M = ctx(); h = now // BAR; fd = S.setdefault('fund', {})
    if S.get('last') != now:
        for n, x in M.items():
            if x['v'] >= MINVOL / 3: q = fd.setdefault(n, [0.0, 0]); q[0] += x['f']; q[1] += 1
        S['last'] = now
    if not S.get('picks') or now - S.get('picked', 0) >= 7 * 86400 - 1800:
        if not choose(S, M, now) and not S.get('picks'): json.dump(S, open(F + '.tmp', 'w')); os.replace(F + '.tmp', F); return ['[auto pairs] too few candles for the weekly pick, trying again next hour']
        M = ctx()
    if BOOKS[2] not in S['picks'] or 'peers' not in S:       # once, on a state written before 12-28: the closest names of this week's picks
        S['picks'][BOOKS[2]] = S['picks'][BOOKS[0]]; nm = sorted({n for p in S['picks'][BOOKS[0]] for n in p.split('/')}); D = {}
        for n in nm: D[n] = candles(n, now - LOOK * 86400, now); time.sleep(4)
        S['peers'] = closest(nm, np.array([[D[n].get(q, (np.nan,) * 2)[1] for n in nm] for q in range(now // 3600 - LOOK * 24, now // 3600)])); M = ctx()
    if BOOKS[3] not in S['picks'] or 'swing' not in S:      # once, on a state written before the fourth book: the usual swing of this week's picks
        S['picks'][BOOKS[3]] = S['picks'][BOOKS[0]]; P = [p.split('/') for p in S['picks'][BOOKS[0]]]; D = {}
        for n in sorted({n for p in P for n in p}): D[n] = candles(n, now - 14 * 86400, now); time.sleep(4)
        S['swing'] = swing({n: [D[n].get(q, (np.nan,) * 2)[1] for q in range(now // 3600 - 14 * 24, now // 3600)] for n in D}, P); M = ctx()
    X = S['px']; read = False; need = {n for k in BOOKS for p in S['picks'][k] + list((S.get(k) or {}).get('pairs') or {}) for n in p.split('/')}
    for n in need:                                       # real closes once an hour and after a gap (as many calls as before); in between the live mid price, no extra call
        v = X.setdefault(n, {}); gap = any(str(q) not in v for q in range(h - BARS, h - 1))
        if gap or now % 3600 == 0: read = True; v.update({str(q): c[1] for q, c in candles(n, now - ((WIN + 4) if gap else 2) * 3600, now, BAR).items()}); time.sleep(2 if gap else .5)
        if str(h - 1) not in v and time.time() - now < 600 and n in M: v[str(h - 1)] = M[n]['mid']      # an hour without a trade has no candle: the mid price
    S['px'] = {n: {q: p for q, p in X[n].items() if int(q) >= h - BARS - 6} for n in need}; notes = []
    if read: M = ctx()                                   # an order can only go out now
    for k in BOOKS: notes += step(S, k, M, now)
    json.dump(S, open(F + '.tmp', 'w')); os.replace(F + '.tmp', F); return notes


def tick():
    """Called every loop by the live trader; never blocks it. Works once per quarter hour and returns the notes of the finished step."""
    out, _T['notes'] = _T['notes'], []; now = int(time.time()) // BAR * BAR
    if (_T['th'] and _T['th'].is_alive()) or time.time() - now < 20 or _T['tried'] == now: return out
    _T['tried'] = now
    def go():
        try: _T['notes'] += hour(now)
        except Exception as e: _T['notes'].append(f'auto pairs error: {type(e).__name__}: {e}')
    if all((load().get(k) or {}).get('last_t') == now for k in BOOKS): return out
    _T['th'] = threading.Thread(target=go, daemon=True); _T['th'].start(); return out


def lines(key):
    try: S = load()
    except Exception as e: return [f'State file unreadable ({e}).']
    B = S.get(key)
    if not B or not B.get('last_t'): return ['Not started yet.']
    d = max(1 / 24, (B['last_t'] - B['start']) / 86400)
    return [f"**{key}: ${B['val']:,.2f}** ({B['val'] - CAP:+.2f} over {d:.1f} days; funding ${B['funding']:+.2f}, costs ${B['costs']:.2f}, at 0.095% cost ${B['strict']:,.2f}). {B['closed']} pair trades closed, {len(B['pairs'])} open. "
            + ('Randomly chosen pairs, the control.' if 'twin' in key else 'Pairs chosen weekly from past results only: ' + ', '.join(S['picks'][key][:8]) + ' ...') + (' **Stopped.**' if B['stopped'] else '')]
