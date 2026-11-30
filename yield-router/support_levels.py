"""Major support levels for the watched tokens, whether "support" actually held better than random levels,
and how closely each token follows SOL (to decide if SOL's levels should trigger its buys).

Support candidates (using only data before the day they're used):
  - swing lows: the lowest low within +/- 10 and +/- 30 days
  - old swing highs that price has since fallen back below (old resistance)
  - high-volume price zones (volume profile, 2% log-price bins, local peaks)
Candidates within 4% of each other are merged; score = touches + volume share + strength of the swing.

Validity test (SOL, BTC, other perps since 2023): every 2 weeks, compute the top 3 supports below price, then look
at the first touch in the next 180 days. "Held" = price bounced 15% above the level before closing 15% below it.
Compared with random levels at the same distances below price.
"""
import json, os, sys, math, random, statistics, subprocess, time, collections
import resilience_screen as R

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'data', 'gt')
HL_SINCE = 2023


def hl_ohlcv(coin):
    f = os.path.join(D, f'hlfull_{coin}.json')
    if not os.path.exists(f) or time.time() - os.path.getmtime(f) > 12 * 3600:
        rows, s, now = [], int(time.mktime((HL_SINCE, 1, 1, 0, 0, 0, 0, 0, 0))) * 1000, int(time.time()) * 1000
        while s < now:
            body = json.dumps({"type": "candleSnapshot", "req": {"coin": coin, "interval": "1d", "startTime": s, "endTime": now}})
            r = subprocess.run(['curl', '-s', '-m', '60', '-H', 'Content-Type: application/json', '-d', body, 'https://api.hyperliquid.xyz/info'], capture_output=True, text=True)
            d = json.loads(r.stdout or '[]')
            if not d: break
            rows += d; s = d[-1]['t'] + 86400000
            if len(d) < 500: break
            time.sleep(0.4)
        json.dump(rows, open(f, 'w'))
    rows = json.load(open(f))
    out = {}
    for x in rows: out[x['t'] // 86400000] = (float(x['o']), float(x['h']), float(x['l']), float(x['c']), float(x['v']) * float(x['c']))
    out.pop(max(out), None)
    return out


def gt_ohlcv(sym, mint):
    saved = os.path.join(D, f'{sym}_daily.json')
    if os.path.exists(saved) and time.time() - os.path.getmtime(saved) < 24 * 3600:
        return {int(t) // 86400: (o_, h, l, c, v) for t, o_, h, l, c, v in json.load(open(saved))}
    pools = R.curl(f'https://api.geckoterminal.com/api/v2/networks/solana/tokens/{mint}/pools?page=1', f'{sym}_pools.json')
    p = max(pools['data'], key=lambda p: float(p['attributes']['reserve_in_usd'] or 0))
    side = 'base' if p['relationships']['base_token']['data']['id'] == f'solana_{mint}' else 'quote'
    o = R.curl(f"https://api.geckoterminal.com/api/v2/networks/solana/pools/{p['attributes']['address']}/ohlcv/day?aggregate=1&limit=1000&currency=usd&token={side}", f'{sym}_ohlcv_full.json')
    json.dump(o['data']['attributes']['ohlcv_list'], open(saved, 'w'))
    return {int(t) // 86400: (o_, h, l, c, v) for t, o_, h, l, c, v in o['data']['attributes']['ohlcv_list']}


def supports(bars, upto, price, n=5):
    days = sorted(d for d in bars if d < upto)
    if len(days) < 60: return []
    H = [bars[d][1] for d in days]; L = [bars[d][2] for d in days]; C = [bars[d][3] for d in days]; V = [bars[d][4] for d in days]
    cand = []
    for w, wt in ((10, 1.0), (30, 2.0)):
        for i in range(w, len(days) - 3):
            lo = L[i]
            if lo == min(L[max(0, i - w):i + w + 1]): cand.append((lo, wt, 'swing low'))
            hi = H[i]
            if hi == max(H[max(0, i - w):i + w + 1]) and hi < price: cand.append((hi, wt * 0.7, 'old high'))
    # volume profile
    bins = collections.defaultdict(float); step = math.log(1.02)
    for h, l, v in zip(H, L, V):
        a, b = int(math.log(l) / step), int(math.log(h) / step)
        for k in range(a, b + 1): bins[k] += v / (b - a + 1)
    tot = sum(bins.values()) or 1
    for k, v in bins.items():
        if v > bins.get(k - 1, 0) and v > bins.get(k + 1, 0) and v / tot > 0.01:
            cand.append((math.exp((k + 0.5) * step), 30 * v / tot, 'volume zone'))
    cand = [c for c in cand if c[0] < price * 0.98]
    cand.sort()
    clusters = []
    for lv, wt, kind in cand:
        if clusters and lv / clusters[-1]['lo'] < 1.04:
            cl = clusters[-1]; cl['w'] += wt; cl['px'].append((lv, wt)); cl['kinds'].add(kind)
        else:
            clusters.append(dict(lo=lv, w=wt, px=[(lv, wt)], kinds={kind}))
    for cl in clusters:
        cl['level'] = sum(p * w for p, w in cl['px']) / sum(w for _, w in cl['px'])
        touches = sum(1 for l, c in zip(L, C) if l <= cl['level'] * 1.02 and c >= cl['level'])
        cl['score'] = cl['w'] + 0.5 * touches
    best = sorted(clusters, key=lambda c: -c['score'])[:n]
    return sorted(best, key=lambda c: -c['level'])


BANDS = ((0.05, 0.20, 'near'), (0.20, 0.40, 'mid'), (0.40, 0.65, 'deep'))


def banded(bars, upto, price):
    """Strongest support in each distance band below the price (falls back to the band midpoint if none)."""
    allc = supports(bars, upto, price, n=99)
    out = []
    for lo, hi, name in BANDS:
        inb = [c for c in allc if price * (1 - hi) <= c['level'] <= price * (1 - lo)]
        if inb:
            c = max(inb, key=lambda c: c['score']); out.append(dict(band=name, level=c['level'], score=c['score'], kinds=sorted(c['kinds'])))
        else:
            out.append(dict(band=name, level=price * (1 - (lo + hi) / 2), score=0, kinds=['no history: band midpoint']))
    return out


def held(bars, start, level):
    """First touch after start: did it bounce 15% before closing 15% below?"""
    for d in sorted(x for x in bars if x >= start and x < start + 180):
        o, h, l, c, v = bars[d]
        if l <= level:
            for e in sorted(x for x in bars if x >= d):
                if bars[e][3] < level * 0.85: return False
                if bars[e][1] > level * 1.15: return True
            return None
    return None


def validity(name, bars):
    days = sorted(bars); res = {'support': [], 'random': []}; rng = random.Random(1)
    for t in days[200::14]:
        px = bars[t][3]
        for cl in supports(bars, t, px, n=3):
            r = held(bars, t, cl['level'])
            if r is not None: res['support'].append(r)
            rl = px * rng.uniform(min(0.97, cl['level'] / px), 0.97) if cl['level'] / px < 0.97 else None
            if rl:
                r2 = held(bars, t, rl)
                if r2 is not None: res['random'].append(r2)
    s, rr = res['support'], res['random']
    return name, len(s), (sum(s) / len(s) if s else None), len(rr), (sum(rr) / len(rr) if rr else None)


def beta(bars, sol, days=180):
    common = sorted(d for d in bars if d in sol and d - 1 in bars and d - 1 in sol)[-days:]
    a = [math.log(bars[d][3] / bars[d - 1][3]) for d in common]; b = [math.log(sol[d][3] / sol[d - 1][3]) for d in common]
    if len(a) < 60: return None, None
    cov = statistics.covariance(a, b); return cov / statistics.variance(b), statistics.correlation(a, b)


TOKENS = {'SOL': 'hl', 'BTC': 'hl', 'PUMP': 'hl', 'ZEC': 'hl', 'JUP': 'hl', 'PYTH': 'hl',
          'NEET': 'Ce2gx9KGXJ6C9Mp5b5x1sn9Mg87JwEbrQby4Zqo3pump', 'KMNO': 'KMNo3nJsBXfcpJTVhZcXLW7RmTwTt4GVFE7suUBo9sS'}


def main():
    data = {}
    for sym, src in TOKENS.items():
        try:
            data[sym] = hl_ohlcv(sym) if src == 'hl' else gt_ohlcv(sym, src)
        except Exception as e:
            print(f'  {sym}: {e}', file=sys.stderr)
    sol = data['SOL']
    print("1) DOES 'SUPPORT' HOLD MORE OFTEN THAN RANDOM LEVELS? (first touch within 180 days; held = +15% bounce before a close 15% below)")
    print(f"  {'token':6} {'support touches':>16} {'held':>6} {'random touches':>15} {'held':>6}")
    for sym in ('SOL', 'BTC', 'ZEC', 'JUP', 'PYTH', 'PUMP'):
        if sym in data and len(data[sym]) > 300:
            n, k, s, k2, s2 = validity(sym, data[sym])
            print(f"  {n:6} {k:16} {s*100 if s is not None else 0:5.0f}% {k2:15} {s2*100 if s2 is not None else 0:5.0f}%")
    print("\n2) HOW CLOSELY EACH TOKEN FOLLOWS SOL (daily returns, last 180 days)")
    print(f"  {'token':6} {'beta':>5} {'corr':>5}   if SOL falls to $60 / $50 / $40 (−16/−30/−44%), beta suggests the token at:")
    solpx = sol[max(sol)][3]; betas = {}
    for sym, bars in data.items():
        if sym == 'SOL': continue
        b, c = beta(bars, sol); betas[sym] = (b, c)
        if b is None: continue
        px = bars[max(bars)][3]
        implied = [px * (lv / solpx) ** b for lv in (60, 50, 40)]
        print(f"  {sym:6} {b:5.2f} {c:5.2f}   " + ' / '.join(f'{x:.4g}' for x in implied) + f"   (now {px:.4g})")
    print("\n3) STRONGEST SUPPORT IN EACH BAND BELOW TODAY'S PRICE (near 5-20%, mid 20-40%, deep 40-65%)")
    print("   history: Hyperliquid daily since 2023; NEET/KMNO ~6 months (so their deep levels have no history)")
    out = {}
    for sym, bars in data.items():
        px = bars[max(bars)][3]; lv = banded(bars, max(bars) + 1, px)
        out[sym] = dict(price=px, levels=lv, beta=betas.get(sym, (None, None))[0], corr=betas.get(sym, (None, None))[1], days=len(bars))
        print(f"  {sym:5} now {px:<10.4g} " + '   '.join(f"{c['band']}: {c['level']:.4g} ({c['level']/px-1:+.0%}, {'/'.join(k.split(':')[0] for k in c['kinds'])})" for c in lv))
    far = {sym: [c for c in supports(bars, max(bars) + 1, bars[max(bars)][3], n=99) if c['level'] < bars[max(bars)][3] * 0.35] for sym, bars in data.items()}
    print("\n   Far below (more than 65% down), strongest historical zone:")
    for sym, cs in far.items():
        if cs:
            c = max(cs, key=lambda c: c['score']); print(f"   {sym:5} {c['level']:.4g} ({c['level']/data[sym][max(data[sym])][3]-1:+.0%})")
    json.dump(out, open(os.path.join(HERE, 'data', 'supports.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
