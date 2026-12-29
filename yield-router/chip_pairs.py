"""Chip pairs (stocks bot 12-28, checked with separate code): $1,000 PAPER books run by live_paper.py right after every full hour.
Five Hyperliquid 'xyz' perps move together because the companies make the same thing: SKHX (SK Hynix, Seoul), SKHY (SK Hynix, US listing),
SMSN (Samsung), MU (Micron), DRAM (memory-chip fund). They trade 24/7 on their own order books while Seoul and New York open and close in
turn, so one of them often runs ahead of the others for some hours and comes back.

Rule (closed hourly candles only, all 10 pairs): when the price ratio of two of them is more than 2 standard deviations from its own 24-hour
mean, short the one that ran ahead and buy the other, LEG of the book per side; close when the ratio is back at its mean, or after 72 hours.
Positions of all pairs are netted per coin; the total is capped (on average 0.7x the book at 10% legs, 1.5x at 20%).
Costs charged: the market's own fee (0.009% in growth mode, read live every hour; else 0.09%) + half the live impact spread + 0.5 bp. 'strict' is
a second value with the house cost of 0.095% on every $ traded: the edge lives on the cheap fee (06-02 to 12-28: +$3.00 a day per $1,000 at 2 bp,
+2.15 at 5 bp, +0.87 at 9.5 bp; October to December +2.41, +1.47, +0.07; one hour late +2.14).
Safety: no new pairs in a coin whose fee is no longer the cheap one; a stock split rescales the position; at twice the worst drop of the test
(12% under the peak at 10% legs, 22% at 20%) a book closes everything and stops. Evidence: RESEARCH.md 12-28. Paper only."""
import itertools, json, math, os, subprocess, threading, time

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live', 'chip_pairs.json')
CHIPS, CLOUD = ('SKHX', 'SKHY', 'SMSN', 'MU', 'DRAM'), ('CRWV', 'NBIS', 'IREN')
# 12-28 23:20 (scratchpad/bots/otherpairs): Asian names against their closest US names, a hint only: July-September +$0.65, October-December +$2.20 a day at 5% legs and 1 bp more
# than the measured cost, but the best of five groups and six months of data; TSM pairs on old years only pay their cost. SOFTBANK left out (half spread 33 bp).
ASIA = tuple('KIOXIA/MU KIOXIA/SNDK SMSN/SNDK SKHX/SNDK CXMT/MU CXMT/SNDK GIGADEV/MU GIGADEV/SNDK TSM/NVDA TSM/AVGO TSM/AMD TSM/SMH TSM/ASML HYUNDAI/TSLA UNITREE/TSLA'.split())
# name -> (LEG, stop under the peak, most exposure, coins). 'cloud pairs' (12-28): CoreWeave, Nebius, IREN, the same rule; at 4 bp and 10% legs +$0.63 a day
# since June, both halves and all 7 nearby settings positive, unrelated to the chip pairs (0.08); random groups of 3 US tech stocks lose $0.2-0.4 a day.
BOOKS = {'chip pairs': (0.10, 0.12, 2.0, CHIPS), 'chip pairs, double size': (0.20, 0.22, 4.0, CHIPS), 'cloud pairs': (0.20, 0.25, 2.0, CLOUD),
         'chip pairs, calm bigger': (0.10, 0.12, 3.0, CHIPS), 'asia pairs': (0.05, 0.10, 2.0, tuple(dict.fromkeys(n for p in ASIA for n in p.split('/'))))}
LIST = {'asia pairs': ASIA}      # books with a fixed list; the others trade every pair of their coins
# legs times (usual 24 h swing of the pairs / this pair's swing at entry), kept within 0.5 to 2 (on average 1.5): 07-13 to 12-28 +$3.65 a day at a worst drop of 5.2%
# against +2.68 at 5.4% with equal legs (12-28, scratchpad/verify/calm3.py)
CALM = ('chip pairs, calm bigger',)
COINS = tuple(dict.fromkeys(n for B in BOOKS.values() for n in B[3]))
STEP = {'cloud pairs': 900}      # seconds between checks, default one hour; 900 = 15-minute closes over the same 24 h
CAP, N, Z_IN, HOLD, MIN_TRADE, STRICT, SLIP = 1000.0, 24, 2.0, 72, 0.01, 0.00095, 0.00005      # MIN_TRADE 1% = $10, Hyperliquid's smallest order
FEE = {True: 0.00009, False: 0.0009}
PAYOUT = 0.001      # no new pair while a leg's funding is over 0.1% an hour: that is how a coming dividend shows (EWY 12-15: -0.31% an hour before it fell 9%)
SPLITS = (2, 3, 4, 5, 6, 8, 10, 15, 20, 25, 50, 100)


def post(body, timeout=20):
    for wait in (0, 6):                                 # one retry: the feed is shared and sometimes answers 'too many calls'
        time.sleep(wait)
        r = subprocess.run(['curl', '-s', '-m', str(timeout), '-H', 'Content-Type: application/json', '-d', json.dumps(body), 'https://api.hyperliquid.xyz/info'], capture_output=True, text=True)
        try: d = json.loads(r.stdout)
        except Exception: d = None
        if d: return d


def prices():
    """{coin: (mark, hourly funding, cost per $ traded, cheap fee?)}"""
    m, ctx = post({"type": "metaAndAssetCtxs", "dex": "xyz"}); out = {}
    for a, c in zip(m['universe'], ctx):
        n = a['name'].split(':')[-1]
        if n not in COINS or a.get('isDelisted') or not c.get('markPx'): continue
        px = float(c.get('midPx') or c['markPx']); im = c.get('impactPxs'); half = (float(im[1]) - float(im[0])) / px / 2 if im else 0.0005; g = a.get('growthMode') == 'enabled'
        out[n] = (px, float(c.get('funding') or 0), FEE[g] + max(0.0, half) + SLIP, g)
    return out


def closes(now, names, step):
    """{coin: {bar start: close}} of the closed candles (step 3600 or 900 s) before `now` (the running one is left out)."""
    H = {}
    for n in names:
        d = post({"type": "candleSnapshot", "req": {"coin": 'xyz:' + n, "interval": "1h" if step == 3600 else "15m", "startTime": (now - (N + 4) * 3600) * 1000, "endTime": now * 1000}})
        if isinstance(d, list) and d: H[n] = {int(c['t']) // 1000: float(c['c']) for c in d if int(c['t']) // 1000 < now}
        time.sleep(0.2)
    return H


def zscore(H, a, b, now, step=3600):
    """How far log(a / b) is from its mean over the last 24 hours of closed bars, in standard deviations. None when a bar is missing."""
    N = 24 * 3600 // step; ts = [now - step * k for k in range(N, 0, -1)]
    if any(t not in H.get(x, {}) for x in (a, b) for t in ts): return None
    s = [math.log(H[a][t] / H[b][t]) for t in ts]
    if max(abs(s[i] - s[i - 1]) for i in range(1, N)) > 0.3: return None      # a split inside the window: wait until it has passed
    m = sum(s) / N; v = sd(s)
    return (s[-1] - m) / v if v > 0 else None


def sd(s): m = sum(s) / len(s); return math.sqrt(sum((x - m) ** 2 for x in s) / (len(s) - 1))


def usual_swing(now, names, days=14):
    """Median over all pairs of their average 24 h swing (standard deviation of log(a / b), hourly closes) in the last days. None without enough data."""
    H = {}
    for n in names:
        d = post({"type": "candleSnapshot", "req": {"coin": 'xyz:' + n, "interval": "1h", "startTime": (now - (days * 24 + N) * 3600) * 1000, "endTime": now * 1000}}); time.sleep(0.2)
        H[n] = {int(c['t']) // 1000: float(c['c']) for c in d if int(c['t']) // 1000 < now} if isinstance(d, list) else {}
    o = []
    for a, b in itertools.combinations(names, 2):
        s = [math.log(H[a][t] / H[b][t]) for t in sorted(set(H[a]) & set(H[b]))]; v = [sd(s[i - N:i]) for i in range(N, len(s) + 1) if max(abs(x - y) for x, y in zip(s[i - N + 1:i], s[i - N:i - 1])) < 0.3]
        if len(v) >= 100: o.append(sum(v) / len(v))
    return sorted(o)[len(o) // 2] if len(o) > 1 else None


_PAID = {}
def funding(n, t0, t1, f):
    """Funding per $ held from t0 to t1. Steps of an hour or more: the rates really paid (the rate shown seconds after the hour is already the next
    hour's first guess); quarter-hour steps, or when the history does not answer: the rate seen now."""
    h = (t1 - t0) / 3600 if t0 else 0
    if h < 1: return f * h
    if (n, t0, t1) not in _PAID:
        d = post({"type": "fundingHistory", "coin": 'xyz:' + n, "startTime": (t0 + 60) * 1000}); time.sleep(0.2)
        r = [float(x['fundingRate']) for x in d if x['time'] < (t1 + 60) * 1000] if isinstance(d, list) else []
        if not r: return f * min(24, h)
        if len(_PAID) > 500: _PAID.clear()
        _PAID[n, t0, t1] = sum(r) + f * max(0, h - len(r))
    return _PAID[n, t0, t1]


def note_trade(folder, key, B, k, side, t0, now, pa, pb):
    """One line per finished pair trade in live/pair_trades.jsonl: when it was opened, how long it ran and what the spread made before costs, in hundredths of a percent."""
    a = (B.get('px0') or {}).pop(k, None)
    if a and all(a) and pa and pb:
        with open(os.path.join(folder, 'pair_trades.jsonl'), 'a') as f: f.write(json.dumps(dict(book=key, pair=k, side=side, opened=t0, hours=round((now - t0) / 3600, 2), bp=round(side * (pa / a[0] - pb / a[1]) * 1e4, 1))) + '\n')


def load():
    """{} only when there is no file yet; an unreadable file raises, so a damaged file can never restart the books at $1,000."""
    return json.load(open(F)) if os.path.exists(F) else {}


_BG = {'thread': None, 'notes': []}
def tick():
    """Called often by the live trader. The work runs in a background thread, one at a time (12-29: with the Asian names it held up the trader's stop checks); its notes come back at a later call."""
    out, _BG['notes'] = _BG['notes'], []; t = time.time()
    if (_BG['thread'] and _BG['thread'].is_alive()) or t - _BG.get('t', 0) < 10: return out
    S = load()
    if all((S.get(k) or {}).get('last_t') == int(t) // STEP.get(k, 3600) * STEP.get(k, 3600) for k in BOOKS): return out
    def work():
        try: _BG['notes'] = _BG['notes'] + step_all()
        except Exception as e: _BG['notes'] = _BG['notes'] + [f'chip pairs error: {type(e).__name__}: {e}']
    _BG['t'] = t; _BG['thread'] = threading.Thread(target=work, daemon=True); _BG['thread'].start(); return out


def step_all():
    """Works once per full hour, for the books in STEP once per quarter hour. Returns event notes."""
    S = load(); notes = []; M = None
    for step, listed in ((3600, False), (900, False), (3600, True)):      # listed books last and on their own: a late Asian candle never holds up the chip pairs
        now = int(time.time()) // step * step; K = [k for k in BOOKS if STEP.get(k, 3600) == step and (k in LIST) == listed and (S.get(k) or {}).get('last_t') != now]
        if not K or time.time() - now < 8: continue
        try: M = M or prices()
        except Exception: _BG['t'] = time.time() + 20; return notes      # no prices: nothing is decided or marked, the next try (30 s later) catches up
        names = [n for n in COINS if any(n in BOOKS[k][3] for k in K)]; H = closes(now, names, step) if M else {}
        if sum(now - step in h for h in H.values()) < .75 * len(names) and time.time() - now < step / 4:      # the last candles are not all out yet: look again in a minute, not in every loop (audit 12-29: each look costs up to 16 calls of the shared limit)
            _BG['t'] = time.time() + 50; continue
        for k in K: notes += run(S, k, now, M, H)
    if M is None: return notes
    json.dump(S, open(F + '.tmp', 'w')); os.replace(F + '.tmp', F); return notes      # whole file or nothing: the trader is often stopped mid-loop


def run(state, key, now, M, H):
    LEG, KILL, MAX_GROSS, NAMES = BOOKS[key]; PAIRS = LIST.get(key) or [f'{a}/{b}' for a, b in itertools.combinations(NAMES, 2)]; notes = []
    B = state.setdefault(key, dict(start=now, val=CAP, strict=CAP, peak=CAP, pos={}, pairs={}, last_t=None, funding=0.0, costs=0.0, costs_strict=0.0, traded=0.0, opened=0, closed=0, stopped=None, log=[]))
    if B['last_t'] == now: return notes
    if not M: return notes
    for n, p in B['pos'].items():                       # a coin missing from the feed keeps its last price until it is back
        if n not in M: continue
        px = M[n][0]; fu = funding(n, B['last_t'], now, M[n][1]); r = px / p['px']
        k = next((q for s in SPLITS for q in (s, 1 / s) if abs(r * q - 1) < 0.05), None) if not 0.6 < r < 1.6 else None
        if k: p['units'] *= k; p['px'] /= k; notes.append(f'[{key}] {n}: price {r:.3f}x in one step, treated as a stock split')
        x = p['units'] * (px - p['px']) - p['units'] * px * fu        # positive funding: longs pay, shorts are paid
        B['val'] += x; B['strict'] += x; B['funding'] -= p['units'] * px * fu; p['px'] = px
    B['last_t'] = now; B['peak'] = max(B['peak'], B['val'])
    if not B['stopped'] and B['val'] < B['peak'] * (1 - KILL):
        B['stopped'] = now; notes.append(f"[{key}] stopped: {100 * (1 - B['val'] / B['peak']):.0f}% under its peak, twice the worst drop of the test. Everything is closed.")
    if B['stopped']: H = {}
    if key in CALM and not B['stopped'] and now - (B.get('swing') or [0])[-1] >= 86400:      # once a day; without an answer yesterday's number stays
        u = usual_swing(now, NAMES)
        if u: B['swing'] = [u, now]
    new, done = [], []
    for k in PAIRS:
        a, b = k.split('/'); z = zscore(H, a, b, now, STEP.get(key, 3600)); s = B['pairs'].get(k)
        if s:                                           # [side of the first coin, hour opened]
            both = a in M and b in M                    # never close one leg only; a coin gone for a day too long is written off at its last price
            if (both and (B['stopped'] or (z is not None and s[0] * z > 0) or now - s[1] > HOLD * 3600)) or now - s[1] > (HOLD + 24) * 3600: done.append(k); del B['pairs'][k]; note_trade(os.path.dirname(F), key, B, k, s[0], s[1], now, *[M[n][0] if n in M else None for n in (a, b)])
        elif z is not None and abs(z) > Z_IN and all(n in M and M[n][3] and abs(M[n][1]) < PAYOUT for n in (a, b)):
            B['pairs'][k] = [-1 if z > 0 else 1, now]; new.append(k); B.setdefault('px0', {})[k] = [M[a][0], M[b][0]]
            if key in CALM:                             # third number: this pair's size factor, fixed at entry
                v = sd([math.log(H[a][now - 3600 * j] / H[b][now - 3600 * j]) for j in range(N, 0, -1)]); B['pairs'][k].append(round(min(2.0, max(0.5, B['swing'][0] / v)), 3) if B.get('swing') and v > 0 else 1.0)
    B['opened'] += len(new); B['closed'] += len(done); w = dict.fromkeys(NAMES, 0.0)
    for k, q in B['pairs'].items(): a, b = k.split('/'); x = q[0] * LEG * (q[2] if len(q) > 2 else 1); w[a] += x; w[b] -= x
    g = sum(map(abs, w.values())); f = min(1, MAX_GROSS / g) if g else 1; val, turn = B['val'], 0.0
    for n in NAMES:
        if n not in M:
            if not w[n]: B['pos'].pop(n, None)
            continue
        px, _, c, _ = M[n]; old = (B['pos'].get(n) or {}).get('units', 0.0); units = val * w[n] * f / px; t = abs(units - old) * px
        if t < MIN_TRADE * val and w[n]: continue
        if t: B['val'] -= t * c; B['costs'] += t * c; B['strict'] -= t * STRICT; B['costs_strict'] += t * STRICT; turn += t
        if units: B['pos'][n] = dict(units=units, px=px)
        else: B['pos'].pop(n, None)
    B['traded'] += turn
    if now % 3600 == 0: B['log'] = (B['log'] + [[now, round(B['val'], 2), round(B['strict'], 2)]])[-24 * 120:]
    if new or done:
        say = lambda k: '{1} over {0}'.format(*k.split('/')) if B['pairs'][k][0] < 0 else '{0} over {1}'.format(*k.split('/'))
        notes.append(f"[{key}] {'bought ' + ', '.join(map(say, new)) if new else ''}{'; ' if new and done else ''}{'closed ' + ', '.join(done) if done else ''} (traded ${turn:,.0f}, book ${B['val']:,.2f})")
    return notes


def lines(key):
    try: B = load().get(key)
    except Exception as e: return [f'State file unreadable ({e}).']
    if not B or not B.get('last_t'): return ['Not started yet.']
    days = max(1 / 24, (B['last_t'] - B['start']) / 86400)
    out = [f"**${B['val']:,.2f}** from ${CAP:,.0f} ({B['val'] - CAP:+.2f} over {days:.1f} days, {(B['val'] - CAP) / days if days >= 1 else B['val'] - CAP:+.2f} {'a day' if days >= 1 else 'so far'}; funding ${B['funding']:+.2f}, trading costs ${B['costs']:.2f} on ${B['traded']:,.0f} traded). "
           f"With the strict 0.095% cost it would be ${B['strict']:,.2f}. {'Asian stocks against their closest US names' if key == 'asia pairs' else 'AI-cloud stocks against each other' if key == 'cloud pairs' else 'Memory-chip stocks against each other'}: buys the one that fell behind, shorts the one that ran ahead, closes when they meet again. "
           f"{B['closed']} pair trades closed, {len(B['pairs'])} open." + (f' **Stopped ({BOOKS[key][1]:.0%} under its peak).**' if B['stopped'] else '')]
    if not B['pos']: return out + ['', 'No position right now: no two of them are far enough apart.']
    return out + ['', '| Stock perp | Side | Size |', '|---|---|---|'] + [f"| {n} | {'long' if p['units'] > 0 else 'short'} | ${abs(p['units'] * p['px']):,.0f} |" for n, p in sorted(B['pos'].items(), key=lambda x: -abs(x[1]['units'] * x[1]['px']))]
