"""Trend book (owner 12-23: "We must find a way to be more profitable"): $1,000 PAPER, run hourly by tracker.py. Follows the
3-6 week price trend of legitimate coins on Hyperliquid, long when up and short when down, so it can earn in a falling market.

Rule (once a week, closed daily candles only): each coin gets a vote from its 21, 28, 35 and 42 day change; the sign of the sum is
the side, no position on a tie. Sizes are equal risk (1 / 30-day volatility), then the whole book is scaled so its last 30 days
would have swung 20% a year (at most 1.5x the money in total). Coins: rotation_universe.json crypto businesses + chains trading
over $2M a day. No memes (owner's long-term rule); no SOL or ZEC (the owner's own books hold those and stay as they are).
Costs: 0.045% taker + 0.05% slippage per $ traded; real hourly funding. Evidence and limits: RESEARCH.md 12-23. Paper only.
"""
import json, math, os, statistics, time
import short_pumps as SP

HERE = os.path.dirname(os.path.abspath(__file__))
CAP, COST, LOOKS, TARGET, MAX_GROSS, MIN_VOL, EVERY = 1000.0, 0.00095, (21, 28, 35, 42), 0.20, 1.5, 2e6, 7
SKIP = {'SOL', 'ZEC'}


def coins():
    U = json.load(open(os.path.join(HERE, 'rotation_universe.json')))
    return [c for c in dict.fromkeys(U['chains'] + U['crypto_business']) if c not in SKIP]


def decide(H, day):
    """{coin: weight of the book, + long / - short} from {coin: {day number: (close, $ volume)}}, using closes up to `day` only."""
    w, R = {}, {}
    for n, d in H.items():
        if any(day - k not in d for k in (0, *LOOKS)): continue
        if sum(d[u][1] for u in range(day - 6, day + 1) if u in d) / 7 < MIN_VOL: continue
        r = {u: d[u][0] / d[u - 1][0] - 1 for u in range(day - 29, day + 1) if u in d and u - 1 in d}
        if len(r) < 20: continue
        s = sum(1 if d[day][0] > d[day - k][0] else -1 for k in LOOKS); v = statistics.pstdev(r.values())
        if s and v: w[n] = math.copysign(1 / v, s); R[n] = r
    g = sum(map(abs, w.values()))
    if not g: return {}
    w = {n: x / g for n, x in w.items()}
    port = [sum(x * R[n].get(u, 0) for n, x in w.items()) for u in range(day - 29, day + 1)]
    vol = statistics.pstdev(port) * math.sqrt(365)
    k = min(MAX_GROSS, TARGET / vol) if vol else 0
    return {n: x * k for n, x in w.items()}


def candles():
    now = int(time.time() * 1000); today = now // 86400000; H = {}
    for n in coins():
        d = SP.post({"type": "candleSnapshot", "req": {"coin": n, "interval": "1d", "startTime": now - 60 * 86400000, "endTime": now}}, timeout=20)
        if isinstance(d, list) and d: H[n] = {c['t'] // 86400000: (float(c['c']), float(c['v']) * float(c['c'])) for c in d if c['t'] // 86400000 < today}
        time.sleep(0.15)
    return H, today - 1


def run(state):
    now = int(time.time()) // 3600 * 3600; notes = []
    B = state.setdefault('trend_book', dict(start=now, val=CAP, pos={}, last_t=None, rebal=None, funding=0.0, costs=0.0, log=[]))
    if B['last_t'] == now: return notes
    try:
        m, ctx = SP.post({"type": "metaAndAssetCtxs"}, timeout=20)
        M = {a['name']: (float(c['markPx']), float(c.get('funding') or 0)) for a, c in zip(m['universe'], ctx) if c.get('markPx')}
    except Exception: return notes                       # no prices: nothing is decided or marked, the next good hour catches up
    hours = min(24, (now - B['last_t']) // 3600) if B['last_t'] else 0
    for n, p in B['pos'].items():                        # a coin missing from the feed keeps its last price until it is back
        if n not in M: continue
        px, f = M[n]; fund = -p['units'] * px * f * hours     # positive funding: longs pay, shorts are paid
        B['val'] += p['units'] * (px - p['px']) + fund; B['funding'] += fund; p['px'] = px
    B['last_t'] = now; day = now // 86400
    if B['rebal'] is None or day - B['rebal'] >= EVERY:
        H, last = candles(); w = decide(H, last)
        if len(H) >= 10 and w:                           # half a feed is no reason to close positions: try again next hour
            val, old, new, turn = B['val'], B['pos'], {}, 0.0
            for n in set(old) | set(w):
                if n not in M:
                    if n in old: new[n] = old[n]
                    continue
                units = val * w.get(n, 0) / M[n][0]; turn += abs(units - (old.get(n) or {}).get('units', 0)) * M[n][0]
                if units: new[n] = dict(units=units, px=M[n][0])
            cost = turn * COST; B['val'] -= cost; B['costs'] += cost; B['pos'] = new; B['rebal'] = day
            L = [n for n, p in new.items() if p['units'] > 0]; S = [n for n, p in new.items() if p['units'] < 0]
            notes.append(f"[trend book] weekly: long {', '.join(L) or 'none'}; short {', '.join(S) or 'none'} (traded ${turn:,.0f}, cost ${cost:.2f})")
    B['log'] = (B['log'] + [[now, round(B['val'], 2)]])[-24 * 120:]
    return notes


def lines(state):
    B = state.get('trend_book')
    if not B or not B.get('last_t'): return ['Not started yet.']
    days = max(1 / 24, (B['last_t'] - B['start']) / 86400)
    out = [f"**${B['val']:,.2f}** from ${CAP:,.0f} ({B['val'] - CAP:+.2f} over {days:.1f} days; funding ${B['funding']:+.2f}, trading costs ${B['costs']:.2f}). "
           'Follows the 3-6 week trend of legitimate coins, long and short, resized once a week. No memes, no SOL or ZEC.', '', '| Coin | Side | Size |', '|---|---|---|']
    return out + [f"| {n} | {'long' if p['units'] > 0 else 'short'} | ${abs(p['units'] * p['px']):,.0f} |" for n, p in sorted(B['pos'].items(), key=lambda x: -abs(x[1]['units'] * x[1]['px']))]
