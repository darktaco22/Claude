"""Does market fear change (A) the funding-gap hedge and (B) whether shorting weak coins pays?

Sentiment: Crypto Fear & Greed Index (alternative.me, daily). Trend: BTC vs its 50-day average.
Uses the same ~165 days of hourly data as backtest_rotation.py (Hyperliquid prices and funding,
Lighter and Gate funding). Decisions only use data available at the time.

(B) Directional shorts on Hyperliquid, $1,000:
  every 24h, if the signal is on, short the K coins with the worst trailing 14-day return.
  Shorts receive funding when it's positive and PAY it when negative (crowded shorts).
  0.045% taker fee per entry/exit, stop-loss if price rises STOP above entry (checked on hourly highs),
  stopped coins sit out until the next daily re-pick.
"""
import json, os, sys, time, math, hashlib, urllib.request, collections, statistics
import sim_spread_regime as S

HERE = os.path.dirname(os.path.abspath(__file__))


def pin_cache_hour():
    """Reuse the rotation run's cached downloads: find the hour its cache keys used."""
    now = int(time.time()) // 3600 * 3600
    for h in range(0, 48):
        t = now - h * 3600
        key = json.dumps({"type": "fundingHistory", "coin": "SOL", "startTime": (t - 165 * 86400) * 1000}, sort_keys=True)
        if os.path.exists(os.path.join(S.CACHE, hashlib.sha1(key.encode()).hexdigest() + '.json')):
            S.NOW, S.START = t, t - 165 * 86400
            return t
    return None


def fear_greed():
    d = json.load(urllib.request.urlopen('https://api.alternative.me/fng/?limit=400&format=json', timeout=30))['data']
    return {int(x['timestamp']) // 86400: int(x['value']) for x in d}


def btc_daily():
    body = {"type": "candleSnapshot", "req": {"coin": "BTC", "interval": "1d", "startTime": (S.START - 80 * 86400) * 1000, "endTime": S.NOW * 1000}}
    c = S.post(body)
    return {x['t'] // 1000 // 86400: float(x['c']) for x in c}


def bucket(v):
    return 'Extreme fear (<25)' if v < 25 else 'Fear (25-45)' if v < 45 else 'Neutral/greed (45+)'


def part_a(data, fng):
    print("\n(A) Funding by market mood, average across coins (annualized %, equal weight)")
    rows = collections.defaultdict(lambda: collections.defaultdict(list))
    for coin, d in data.items():
        days = collections.defaultdict(lambda: collections.defaultdict(float))
        for t, r in d['hl'].items(): days[t // 86400]['hl'] += r
        for t, r in d['lt'].items(): days[t // 86400]['lt'] += r
        for t, r in d['g'].items(): days[t // 86400]['g'] += r
        for day, v in days.items():
            if day not in fng or not all(k in v for k in ('hl', 'g')): continue
            b = bucket(fng[day])
            rows[b]['hl'].append(v['hl']); rows[b]['g'].append(v['g'])
            rows[b]['gap'].append(max(v['hl'], v.get('lt', -9)) - v['g'])
            rows[b]['neg'].append(1 if v['hl'] < 0 else 0)
    print(f"  {'mood':22} {'days':>5} {'HL funding':>11} {'Gate':>7} {'best gap':>9} {'HL negative':>12}")
    for b in ('Extreme fear (<25)', 'Fear (25-45)', 'Neutral/greed (45+)'):
        r = rows[b]
        if not r['hl']: continue
        a = lambda xs: statistics.mean(xs) * 365 * 100
        print(f"  {b:22} {len(r['hl'])//len(data):5} {a(r['hl']):+10.1f}% {a(r['g']):+6.1f}% {a(r['gap']):+8.1f}% {statistics.mean(r['neg'])*100:10.0f}% of coin-days")


def part_b(data, fng, btc, K=3, lev=1.0, stop=0.15, signal='always', long_short=False, look_d=14, fee=0.00045, pick='weakest', seed=0):
    import random; rng = random.Random(seed)
    hours = sorted(set.union(*[set(d['c']) for d in data.values()]))
    hours = [t for t in hours if t >= hours[0] + look_d * 86400]
    eq = 1000.0; pos = {}; daily = collections.defaultdict(float); trades = 0; stops = 0
    FEE = fee
    for t in hours:
        e0 = eq; day = t // 86400
        if t % 86400 == 0:
            # close everything, re-pick using data before t
            for c, p in pos.items():
                eq -= p['n'] * FEE
            pos = {}
            f = fng.get(day - 1, 50)
            b7 = [btc.get(day - k) for k in range(1, 51)]
            trend_down = all(b7) and b7[0] < sum(b7) / 50
            on = (signal == 'always' or (signal == 'fear' and f < 30) or (signal == 'greed' and f >= 45)
                  or (signal == 'trend' and trend_down) or (signal == 'fear+trend' and f < 30 and trend_down))
            if on:
                mom = []
                for c, d in data.items():
                    a, z = d['c'].get(t - look_d * 86400), d['c'].get(t - 3600)
                    if a and z: mom.append((z[3] / a[3] - 1, c))
                mom.sort()
                if pick == 'random': rng.shuffle(mom)
                picks = [(c, -1) for _, c in mom[:K]]
                if long_short: picks += [(c, +1) for _, c in mom[-K:]]
                for c, side in picks:
                    if t not in data[c]['c']: continue
                    n = lev * eq / len(picks)
                    pos[c] = dict(side=side, n=n, entry=data[c]['c'][t][0], last=data[c]['c'][t][0])
                    eq -= n * FEE; trades += 1
        for c in list(pos):
            p = pos[c]; d = data[c]
            if t not in d['c']: continue
            o, hi, lo, cl = d['c'][t]
            worst = hi if p['side'] < 0 else lo
            if (p['side'] < 0 and worst >= p['entry'] * (1 + stop)) or (p['side'] > 0 and worst <= p['entry'] * (1 - stop)):
                exit_px = p['entry'] * (1 + stop) if p['side'] < 0 else p['entry'] * (1 - stop)
                eq += p['side'] * p['n'] * (exit_px / p['last'] - 1) - p['n'] * FEE; stops += 1; del pos[c]; continue
            eq += p['side'] * p['n'] * (cl / p['last'] - 1)
            p['n'] *= cl / p['last']; p['last'] = cl
            eq -= p['side'] * p['n'] * d['hl'].get(t, 0)   # longs pay positive funding, shorts receive it
        daily[day] += eq - e0
    dd = list(daily.values()); peak = 1000; mdd = 0; run = 1000
    for x in dd:
        run += x; peak = max(peak, run); mdd = max(mdd, 1 - run / peak)
    return dict(per_day=(eq - 1000) / len(dd), final=eq, up=sum(x > 0 for x in dd) / len(dd), worst=min(dd), mdd=mdd, trades=trades, stops=stops)


if __name__ == '__main__':
    import backtest_rotation as R
    h = pin_cache_hour()
    print('cache hour', h, file=sys.stderr)
    data = R.load(int(sys.argv[1]) if len(sys.argv) > 1 else 40)
    fng, btc = fear_greed(), btc_daily()
    days = sorted(d for d in fng if S.START // 86400 <= d <= S.NOW // 86400)
    moods = collections.Counter(bucket(fng[d]) for d in days)
    print(f"{len(data)} coins, {len(days)} days. Mood mix: " + ', '.join(f'{k} {v}d' for k, v in moods.items()))
    b = [btc[d] for d in sorted(btc) if S.START // 86400 <= d]
    print(f"BTC over the test: ${b[0]:,.0f} -> ${b[-1]:,.0f} ({b[-1]/b[0]-1:+.0%})")
    part_a(data, fng)
    print("\n(B) Directional shorts of the weakest coins on Hyperliquid, $1,000, re-picked daily")
    print(f"  {'setup':48} {'$/day':>6} {'end $':>7} {'up':>4} {'worst':>7} {'max DD':>7} {'stops':>6}")
    for sig in ('always', 'fear', 'trend', 'fear+trend', 'greed'):
        for lev in (1.0, 2.0):
            r = part_b(data, fng, btc, lev=lev, signal=sig)
            print(f"  short 3 weakest, {lev:.0f}x, when {sig:10}{'':14} {r['per_day']:+6.2f} {r['final']:7.0f} {r['up']*100:3.0f}% {r['worst']:+7.1f} {r['mdd']*100:6.0f}% {r['stops']:6}")
    for sig in ('always', 'fear'):
        r = part_b(data, fng, btc, lev=1.0, signal=sig, long_short=True)
        print(f"  short 3 weakest + long 3 strongest, 1x, {sig:10}{'':6} {r['per_day']:+6.2f} {r['final']:7.0f} {r['up']*100:3.0f}% {r['worst']:+7.1f} {r['mdd']*100:6.0f}% {r['stops']:6}")
    r = part_b(data, fng, btc, lev=1.0, signal='fear', stop=0.08)
    print(f"  short 3 weakest, 1x, fear, tighter 8% stop{'':10} {r['per_day']:+6.2f} {r['final']:7.0f} {r['up']*100:3.0f}% {r['worst']:+7.1f} {r['mdd']*100:6.0f}% {r['stops']:6}")
