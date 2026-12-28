"""Funding carry book: $1,000 PAPER, run hourly by tracker.py. Long the coins whose longs are paid the most, short the coins whose shorts are
paid the most, half the money each side, so the market's direction hardly matters. Hyperliquid perps, no memes, no SOL or ZEC.

Rule (once a day, closed days only): coins listed 45+ days that trade over $300k a day (30-day median). Rank them by average funding over the
last 1, 3, 7 and 14 days and average the four ranks. Long the lowest 20%, short the highest 20%; a coin stays until its rank leaves the outer
40%. Equal risk (1 / 30-day volatility), the book scaled to a 20% yearly swing (at most 1.5x the money), changes under 1% of the book skipped.
Costs per $ traded: 0.095% (coins over $5M a day), 0.15% (over $1M), 0.25% (below). Evidence: RESEARCH.md 12-28. On all coins
the rule failed 2025-26; this small-coin version was found afterwards, so only live days can prove it.

Funding and closes are kept in tracker_data/carry2_hist.json and filled from Hyperliquid a few coins per run, so the book needs some hours
(or once `python3 carry2_book.py warm`) before its first trade. Survives missing data: no prices = nothing is marked or decided.
"""
import json, math, os, statistics, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
HIST = os.path.join(HERE, 'tracker_data', 'carry2_hist.json')
CAP, TARGET, MAX_GROSS, FLOOR, Q, BAND, MIN_TRADE, MIN_COINS, PER_RUN, GAP = 1000.0, 0.20, 1.5, 3e5, 0.2, 0.2, 0.01, 10, 5, 3.0
SKIP = set('''SOL ZEC PAXG DOGE kSHIB kPEPE kBONK WIF kFLOKI BOME MEME PEOPLE ORDI TURBO NEIROETH kNEIRO MYRO POPCAT MEW BRETT GOAT PNUT MOODENG
CHILLGUY BAN HIPPO kDOGS FARTCOIN PENGU TRUMP MELANIA CASHCAT PONS USELESS VINE SPX GRIFFAIN ZEREBRO JELLY HMSTR kLUNC CAT YZY PURR LAUNCHCOIN ANIME'''.split())


def post(body, tries=3):
    for i in range(tries):
        try:
            r = json.loads(subprocess.run(['curl', '-s', '-m', '20', '-H', 'Content-Type: application/json', '-d', json.dumps(body), 'https://api.hyperliquid.xyz/info'],
                                          capture_output=True, text=True).stdout)
            if r is not None: return r
        except Exception: pass
        time.sleep(3 + 5 * i)


def cost(vol): return 0.00095 if vol >= 5e6 else 0.0015 if vol >= 1e6 else 0.0025


def rank(v):
    """{coin: place 0..1}, lowest value first."""
    o = sorted(v, key=lambda n: (v[n], n)); return {n: i / (len(o) - 1) for i, n in enumerate(o)}


def decide(H, day, sides):
    """H: {coin: {'f': {day: funding paid by longs that day}, 'c': {day: (close, $ volume)}}}, days up to `day` are used.
    sides: {coin: 1 / -1} held now. Returns ({coin: share of the book, + long / - short}, new sides, {coin: 30-day median volume})."""
    F, SD, R, VOL = {}, {}, {}, {}
    for n, h in H.items():
        c, f = h['c'], h['f']
        if day not in c or min(c) > day - 44: continue
        v = [c[u][1] for u in range(day - 29, day + 1) if u in c]
        if len(v) < 20 or statistics.median(v) < FLOOR or c[day][1] <= 0: continue
        r = {u: c[u][0] / c[u - 1][0] - 1 for u in range(day - 59, day + 1) if u in c and u - 1 in c}
        r30 = [x for u, x in r.items() if u > day - 30]
        a = {k: [f[u] for u in range(day - k + 1, day + 1) if u in f] for k in (1, 3, 7, 14)}
        if len(r30) < 25 or any(len(x) < max(1, int(k * .8)) for k, x in a.items()): continue
        s = statistics.stdev(r30)
        if s <= 0.002: continue
        F[n] = {k: sum(x) / len(x) for k, x in a.items()}; SD[n] = s; R[n] = r; VOL[n] = statistics.median(v)
    if len(F) < MIN_COINS: return None, sides, VOL
    rk = [rank({n: F[n][k] for n in F}) for k in (1, 3, 7, 14)]
    p = rank({n: -sum(x[n] for x in rk) for n in F})                      # 1 = longs are paid the most
    new = {}
    for n, x in p.items():
        if x >= 1 - Q: new[n] = 1
        elif x <= Q: new[n] = -1
        elif sides.get(n) == 1 and x >= 1 - Q - BAND: new[n] = 1
        elif sides.get(n) == -1 and x <= Q + BAND: new[n] = -1
    w = {}
    for sg in (1, -1):
        g = sum(1 / SD[n] for n in new if new[n] == sg)
        for n in new:
            if new[n] == sg: w[n] = sg * 0.5 / SD[n] / g
    port = [sum(x * R[n].get(u, 0) for n, x in w.items()) for u in range(day - 59, day + 1)]
    swing = statistics.pstdev(port) * math.sqrt(365)
    k = min(MAX_GROSS, TARGET / swing) if swing else 0
    return {n: x * k for n, x in w.items()}, new, VOL


# ---------- history ----------
def load():
    try:
        d = json.load(open(HIST))
        return {n: {'f': {int(k): v for k, v in h['f'].items()}, 'c': {int(k): v for k, v in h['c'].items()}} for n, h in d['coins'].items()}, d.get('t', 0)
    except Exception: return {}, 0


def save(H, t, day):
    out = {n: {'f': {k: v for k, v in h['f'].items() if k > day - 17}, 'c': {k: v for k, v in h['c'].items() if k > day - 64}} for n, h in H.items()}
    os.makedirs(os.path.dirname(HIST), exist_ok=True); json.dump(dict(t=t, coins=out), open(HIST + '.tmp', 'w'), separators=(',', ':')); os.replace(HIST + '.tmp', HIST)


def holes(h, day):
    """True when the last 14 closed days of funding or the last 45 days of closes have gaps."""
    f = sum(1 for u in range(day - 13, day + 1) if h['f'].get(u, [0, 0])[1] >= 20); c = sum(1 for u in range(day - 45, day + 1) if u in h['c'])
    return f < 13 or h['f'].get(day, [0, 0])[1] < 18 or c < 45 or day not in h['c']


def fill(H, n, day):
    now = int(time.time() * 1000); h = H.setdefault(n, {'f': {}, 'c': {}})
    d = post({"type": "candleSnapshot", "req": {"coin": n, "interval": "1d", "startTime": now - 64 * 86400000, "endTime": now}}); time.sleep(GAP)
    if isinstance(d, list):
        for c in d:
            if c['t'] // 86400000 <= day: h['c'][c['t'] // 86400000] = [float(c['c']), round(float(c['v']) * float(c['c']))]
    d = post({"type": "fundingHistory", "coin": n, "startTime": (day - 14) * 86400000}); time.sleep(GAP)
    if isinstance(d, list) and d:
        a = {}
        for x in d: u = (x['time'] // 1000 - 60) // 86400; q = a.setdefault(u, [0.0, 0]); q[0] += float(x['fundingRate']); q[1] += 1     # settled in (00:01, 00:01]
        for u, q in a.items():
            if u > day - 14: h['f'][u] = q
    h['tried'] = day


def update(H, ctx, now, last_t, per_run=PER_RUN):
    """Add this hour's funding, yesterday's close, and fill gaps for a few coins. Returns the share of tradable coins with full history."""
    today = now // 86400; day = today - 1; hrs = (now - last_t) // 3600 if last_t else 0
    for n, (px, f, vol) in ctx.items():
        if n not in H: continue
        if 1 <= hrs <= 12:                                              # a few missed runs: the rate seen now stands in for those hours
            for k in range(hrs): q = H[n]['f'].setdefault((now - k * 3600 - 1) // 86400, [0.0, 0]); q[0] += f; q[1] += 1
        if hrs and last_t // 86400 < today and now % 86400 < 3 * 3600: H[n]['c'][day] = [px, round(vol)]     # first run of the day: price and 24h volume now
    want = sorted((n for n, x in ctx.items() if x[2] >= FLOOR / 2 or (n in H and len(H[n]['c']) and statistics.median(v[1] for v in H[n]['c'].values()) >= FLOOR)), key=lambda n: -ctx[n][2])
    todo = [n for n in want if n not in H or (holes(H[n], day) and H[n].get('tried') != day)]
    for n in todo[:per_run]: fill(H, n, day)
    left = len(todo) - per_run; return 1 - max(0, left) / max(1, len(want))


# ---------- the book ----------
def run(state):
    now = int(time.time()) // 3600 * 3600; notes = []
    B = state.setdefault('carry2_book', dict(start=now, val=CAP, pos={}, last_t=None, decided=None, price=0.0, funding=0.0, costs=0.0, log=[]))
    if B['last_t'] == now: return notes
    try:
        m, c = post({"type": "metaAndAssetCtxs"})
        ctx = {a['name']: (float(x['markPx']), float(x.get('funding') or 0), float(x.get('dayNtlVlm') or 0)) for a, x in zip(m['universe'], c)
               if x.get('markPx') and not a.get('isDelisted') and a['name'] not in SKIP}
    except Exception: return notes                                      # no prices: the next good hour catches up
    if len(ctx) < 50: return notes
    hours = min(24, (now - B['last_t']) // 3600) if B['last_t'] else 0
    for n, p in B['pos'].items():
        if n not in ctx: p['gone'] = p.get('gone', 0) + 1; continue
        px, f, _ = ctx[n]; fund = -p['units'] * px * f * hours; move = p['units'] * (px - p['px'])      # positive funding: longs pay, shorts are paid
        B['val'] += move + fund; B['price'] += move; B['funding'] += fund; p['px'] = px; p['gone'] = 0
    H, t = load(); ready = update(H, ctx, now, t); B['last_t'] = now; day = now // 86400 - 1
    if B['decided'] != day and ready >= 0.9:
        clean = {n: {'f': {u: q[0] / q[1] * 24 for u, q in h['f'].items() if q[1] >= 12}, 'c': h['c']} for n, h in H.items() if n in ctx}
        w, sides, vol = decide(clean, day, {n: (1 if p['units'] > 0 else -1) for n, p in B['pos'].items()})
        if w is not None:
            val, old, new, turn, paid = B['val'], B['pos'], {}, 0.0, 0.0
            for n in set(old) | set(w):
                if n not in ctx:                                        # not in the feed: keep it a day, then close at the last price seen
                    if old[n].get('gone', 0) < 24: new[n] = old[n]
                    else: paid += abs(old[n]['units'] * old[n]['px']) * 0.0025
                    continue
                px = ctx[n][0]; have = old.get(n, {}).get('units', 0) * px; to = val * w.get(n, 0)
                if (abs(to - have) < MIN_TRADE * val and to) or (not have and abs(to) < MIN_TRADE * val): to = have
                d = abs(to - have); turn += d; paid += d * cost(vol.get(n, 0))
                if to: new[n] = dict(units=to / px, px=px)
            B['val'] -= paid; B['costs'] += paid; B['pos'] = new; B['decided'] = day
            if turn > 0.05 * val: notes.append(f"[funding income] {sum(p['units'] > 0 for p in new.values())} longs, {sum(p['units'] < 0 for p in new.values())} shorts (traded ${turn:,.0f}, cost ${paid:.2f})")
    save(H, now, day)
    B['log'] = (B['log'] + [[now, round(B['val'], 2)]])[-24 * 120:]
    return notes


def lines(state):
    B = state.get('carry2_book')
    if not B or not B.get('last_t'): return ['Not started yet.']
    if not B['pos'] and not B['decided']: return ['Collecting funding history; the first positions follow within a day.']
    days = max(1 / 24, (B['last_t'] - B['start']) / 86400); L = {s: sorted((p for p in B['pos'].items() if p[1]['units'] * s > 0), key=lambda x: -abs(x[1]['units'] * x[1]['px'])) for s in (1, -1)}
    show = lambda s: f"${sum(abs(p['units'] * p['px']) for _, p in L[s]):,.0f}: " + ', '.join(f"{n} ${abs(p['units'] * p['px']):,.0f}" for n, p in L[s][:12]) + (f" and {len(L[s]) - 12} more" if len(L[s]) > 12 else '')
    return [f"**${B['val']:,.2f}** from ${CAP:,.0f} ({B['val'] - CAP:+.2f} over {days:.1f} days; price ${B['price']:+.2f}, funding ${B['funding']:+.2f}, trading costs ${B['costs']:.2f}). "
            'Long the coins whose longs are paid, short the coins whose shorts are paid, equal money each side, checked daily.', '', '| Side | Positions |', '|---|---|', f'| Long | {show(1)} |', f'| Short | {show(-1)} |']


if __name__ == '__main__' and sys.argv[1:] == ['warm']:
    GAP = 6.3; m, c = post({"type": "metaAndAssetCtxs"}); now = int(time.time()) // 3600 * 3600; H, t = load()
    ctx = {a['name']: (float(x['markPx']), float(x.get('funding') or 0), float(x.get('dayNtlVlm') or 0)) for a, x in zip(m['universe'], c) if x.get('markPx') and not a.get('isDelisted') and a['name'] not in SKIP}
    print('coins ready', update(H, ctx, now, t, 10 ** 6), len(H)); save(H, now, now // 86400 - 1)
