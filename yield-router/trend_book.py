"""Trend book (owner 12-23: "We must find a way to be more profitable"): $1,000 PAPER, run hourly by tracker.py. Follows the
3-6 week price trend of legitimate coins on Hyperliquid, long when up and short when down, so it can earn in a falling market.
Since 12-28 half of the coin books' reserves follow it too (plan_engine 'split').

Rule (closed daily candles only): each coin gets a vote from its 21, 28, 35 and 42 day change; the sign of the sum is the side, no
position on a tie. Sizes are equal risk (1 / 30-day volatility), then the whole book is scaled so its last 30 days would have swung
20% a year (at most 1.5x the money in total). Coins: rotation_universe.json crypto businesses + chains trading over $2M a day.
No memes (owner's long-term rule); no SOL or ZEC (the owner's own books hold those and stay as they are).
Timing (trend bot 12-28): the book holds the average of the last 7 days' answers, so about 1/7 moves every day instead of everything
on one weekday. Same return, worst drop -22% instead of -30% (2020-24) and -14% instead of -19% (2025-26), and no weekday luck.
Honest expectation after funding and costs: about +15 to +22% a year ($0.45-0.60 a day per $1,000), drops of 20-30%, two flat
years in seven (12-31, by year since 2018: +$0.86 a day per $1,000 to 2020, +1.31 in 2021, only +0.25 since 2022). 20% is the most swing that kept every tested drop under 30%.
Trades under $10 wait (Hyperliquid's minimum order); a coin whose candles or price are missing keeps its position.
Costs: 0.045% taker + 0.05% slippage per $ traded (0.15% under $5M a day); real hourly funding. Evidence: RESEARCH.md 12-23, 12-28. Paper only.
"""
import json, math, os, statistics, time
import short_pumps as SP

HERE = os.path.dirname(os.path.abspath(__file__))
CAP, LOOKS, TARGET, MAX_GROSS, MIN_VOL, STAG, MIN_ORDER = 1000.0, (21, 28, 35, 42), 0.20, 1.5, 2e6, 7, 10.0
SKIP = {'SOL', 'ZEC'}


def coins():
    U = json.load(open(os.path.join(HERE, 'rotation_universe.json')))
    return [c for c in dict.fromkeys(U['chains'] + U['crypto_business']) if c not in SKIP]


def decide(H, day):
    """trend_book.decide, unchanged: {coin: weight, + long / - short} from {coin: {day number: (close, $ volume)}}, closes up to `day` only."""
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
    vol = statistics.pstdev([sum(x * R[n].get(u, 0) for n, x in w.items()) for u in range(day - 29, day + 1)]) * math.sqrt(365)
    k = min(MAX_GROSS, TARGET / vol) if vol else 0
    return {n: x * k for n, x in w.items()}


def target(H, day):
    """Average of the last STAG days' answers."""
    out = {}
    for u in range(day - STAG + 1, day + 1):
        for n, x in decide(H, u).items(): out[n] = out.get(n, 0) + x / STAG
    return out


def candles(names, pause=0.15):
    now = int(time.time() * 1000); today = now // 86400000; H = {}
    for n in names:
        for wait in (0, 3):                              # Hyperliquid answers null when it is busy: one more try, then the coin is left out
            time.sleep(wait); d = SP.post({"type": "candleSnapshot", "req": {"coin": n, "interval": "1d", "startTime": now - 60 * 86400000, "endTime": now}}, timeout=20)
            if isinstance(d, list) and d: break
        if isinstance(d, list) and d: H[n] = {c['t'] // 86400000: (float(c['c']), float(c['v']) * float(c['c'])) for c in d if c['t'] // 86400000 < today}
        time.sleep(pause)
    return H, today - 1


def run(state):
    now = int(time.time()) // 3600 * 3600; notes = []
    B = state.setdefault('trend_book', dict(start=now, val=CAP, pos={}, last_t=None, rebal=None, funding=0.0, costs=0.0, log=[]))
    if B['last_t'] == now: return notes
    try:
        m, ctx = SP.post({"type": "metaAndAssetCtxs"}, timeout=20)
        M = {a['name']: (float(c['markPx']), float(c.get('funding') or 0), float(c.get('dayNtlVlm') or 0)) for a, c in zip(m['universe'], ctx) if c.get('markPx') and not a.get('isDelisted')}
        dead = {a['name'] for a in m['universe'] if a.get('isDelisted')}
    except Exception: return notes                       # no prices: nothing is decided or marked, the next good hour catches up
    hours = min(24, (now - B['last_t']) // 3600) if B['last_t'] else 0
    for n, p in B['pos'].items():                        # a coin missing from the feed keeps its last price until it is back
        if n not in M: continue
        px, f, _ = M[n]; fund = -p['units'] * px * f * hours     # positive funding: longs pay, shorts are paid
        B['val'] += p['units'] * (px - p['px']) + fund; B['funding'] += fund; p['px'] = px
    for n in [n for n in B['pos'] if n in dead or n not in coins()]:     # delisted, or dropped from the list: closed at the last price
        p = B['pos'].pop(n); c = abs(p['units'] * p['px']) * 0.00195; B['val'] -= c; B['costs'] += c; notes.append(f'[trend book] {n} closed (delisted or off the list)')
    B['last_t'] = now; day = now // 86400
    if B['rebal'] != day and B['val'] > 0:
        ask = [n for n in coins() if n in M or n in B['pos']]
        H, last = candles(ask); H = {n: d for n, d in H.items() if last in d}
        w = target(H, last) if len(H) >= 10 and len(H) >= 0.8 * len(ask) else {}
        if not w and now // 3600 % 6 == 0: notes.append(f'[trend book] only {len(H)} of {len(ask)} candle series, no trades until the feed is back')
        if w:                                            # part of a feed is no reason to trade: try again next hour
            val, new, turn, cost, did = B['val'], dict(B['pos']), 0.0, 0.0, []
            for n in set(new) | set(w):
                if n not in M or n not in H: continue
                old = (new.get(n) or {}).get('units', 0); t = val * w.get(n, 0) / M[n][0]; gap = (t - old) * M[n][0]
                if abs(gap) < MIN_ORDER and not (old and not t): continue
                turn += abs(gap); cost += abs(gap) * (0.00095 if M[n][2] >= 5e6 else 0.00195); did.append((abs(gap), f"{n} {'+' if gap > 0 else '-'}${abs(gap):.0f}"))
                if t: new[n] = dict(units=t, px=M[n][0])
                else: new.pop(n, None)
            B['val'] -= cost; B['costs'] += cost; B['pos'] = new; B['rebal'] = day
            if did: notes.append(f"[trend book] daily step: {', '.join(x for _, x in sorted(did, reverse=True)[:6])}{' ...' if len(did) > 6 else ''} (traded ${turn:,.0f}, cost ${cost:.2f})")
    B['log'] = (B['log'] + [[now, round(B['val'], 2)]])[-24 * 120:]
    return notes


def lines(state):
    B = state.get('trend_book')
    if not B or not B.get('last_t'): return ['Not started yet.']
    days = max(1 / 24, (B['last_t'] - B['start']) / 86400); x = [p['units'] * p['px'] for p in B['pos'].values()]
    out = [f"**${B['val']:,.2f}** from ${CAP:,.0f} ({B['val'] - CAP:+.2f} over {days:.1f} days; funding ${B['funding']:+.2f}, trading costs ${B['costs']:.2f}). "
           f"Long ${sum(v for v in x if v > 0):,.0f}, short ${-sum(v for v in x if v < 0):,.0f}. The 3-6 week trend of legitimate coins, about 1/7 of the book moved each day. "
           'No memes, no SOL or ZEC.', '', '| Coin | Side | Size |', '|---|---|---|']
    return out + [f"| {n} | {'long' if p['units'] > 0 else 'short'} | ${abs(p['units'] * p['px']):,.0f} |" for n, p in sorted(B['pos'].items(), key=lambda x: -abs(x[1]['units'] * x[1]['px']))]
