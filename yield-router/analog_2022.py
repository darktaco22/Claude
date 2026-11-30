"""2022 vs today: where are we in the cycle, what came next in 2022-23, and which strategy worked in each phase.

Free data: Coinbase daily BTC/SOL (2021-), Fear & Greed (2018-), FRED (Fed target upper bound, CPI, 3-month T-bill),
Deribit BTC-PERPETUAL hourly funding (proxy for what a hedged 'carry' position earns).

Strategies scored per day (all 1x, $1,000):
  long      hold BTC
  short     short BTC perp (pays/receives Deribit funding)
  carry     hedged: own BTC + short perp = earns funding, no price exposure (the hedge idea)
  tbill     3-month Treasury bill yield (stand-in for stablecoin lending)
"""
import json, os, csv, time, math, urllib.request, collections, statistics, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, 'data', 'macro')
os.makedirs(D, exist_ok=True)
DAY = 86400


def get(url, name, max_age=12 * 3600):
    f = os.path.join(D, name)
    if os.path.exists(f) and time.time() - os.path.getmtime(f) < max_age:
        return open(f).read()
    for a in range(5):
        try:
            txt = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'research'}), timeout=60).read().decode()
            break
        except Exception:
            if a == 4: raise
            time.sleep(3 * (a + 1))
    open(f, 'w').write(txt); time.sleep(0.25); return txt


def fred(series):
    out = {}
    for d, v in list(csv.reader(get(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}', f'{series}.csv').splitlines()))[1:]:
        if v not in ('.', ''): out[int(dt.datetime.strptime(d, '%Y-%m-%d').replace(tzinfo=dt.timezone.utc).timestamp()) // DAY] = float(v)
    return out


def ffill(series, days):
    out, last, keys, j = {}, None, sorted(series), 0
    for d in days:
        while j < len(keys) and keys[j] <= d: last = series[keys[j]]; j += 1
        out[d] = last
    return out


def coinbase(product, start='2021-01-01'):
    out = {}
    t = dt.datetime.fromisoformat(start).replace(tzinfo=dt.timezone.utc)
    end = dt.datetime.now(dt.timezone.utc)
    while t < end:
        t2 = min(t + dt.timedelta(days=290), end)
        u = f'https://api.exchange.coinbase.com/products/{product}/candles?granularity=86400&start={t:%Y-%m-%dT00:00:00Z}&end={t2:%Y-%m-%dT00:00:00Z}'
        for ts, lo, hi, o, c, v in json.loads(get(u, f'cb_{product}_{t:%Y%m%d}.json', 10 ** 9 if t2 < end - dt.timedelta(days=2) else 6 * 3600)):
            out[ts // DAY] = c
        t = t2
    return out


def deribit_funding(start='2021-01-01'):
    out = collections.defaultdict(float)
    t = int(dt.datetime.fromisoformat(start).replace(tzinfo=dt.timezone.utc).timestamp()) * 1000
    now = int(time.time()) * 1000
    while t < now:
        t2 = min(t + 30 * DAY * 1000, now)
        u = f'https://www.deribit.com/api/v2/public/get_funding_rate_history?instrument_name=BTC-PERPETUAL&start_timestamp={t}&end_timestamp={t2}'
        res = json.loads(get(u, f'deribit_{t}.json', 10 ** 9 if t2 < now - 2 * DAY * 1000 else 6 * 3600))['result']
        for x in res: out[x['timestamp'] // 1000 // DAY] += x['interest_1h']
        t = t2
    return out


def fear_greed():
    d = json.loads(get('https://api.alternative.me/fng/?limit=0&format=json', 'fng.json'))['data']
    return {int(x['timestamp']) // DAY: int(x['value']) for x in d}


def date(d): return dt.datetime.fromtimestamp(d * DAY, dt.timezone.utc).strftime('%Y-%m-%d')


def main():
    btc, sol = coinbase('BTC-USD'), coinbase('SOL-USD')
    fund, fng = deribit_funding(), fear_greed()
    fed, cpi, tb = fred('DFEDTARU'), fred('CPIAUCSL'), fred('DTB3')
    days = sorted(d for d in btc if d in sol)
    fed_d, tb_d = ffill(fed, days), ffill(tb, days)
    # CPI year-over-year, available ~2 weeks after month end: lag 45 days to avoid look-ahead
    cpi_yoy = {}
    ck = sorted(cpi)
    for i, k in enumerate(ck):
        prev = [p for p in ck if k - 380 <= p <= k - 350]
        if prev: cpi_yoy[k + 45] = (cpi[k] / cpi[prev[0]] - 1) * 100
    cpi_d = ffill(cpi_yoy, days)

    feat = {}
    for i, d in enumerate(days):
        if i < 365: continue
        hi = max(btc[days[j]] for j in range(i - 365, i + 1))
        ma200 = sum(btc[days[j]] for j in range(i - 200, i)) / 200
        f30 = [fng[x] for x in range(d - 30, d) if x in fng]
        fu30 = [fund.get(x, 0) for x in range(d - 30, d)]
        feat[d] = dict(dd=btc[d] / hi - 1, above200=btc[d] > ma200, fng30=statistics.mean(f30) if f30 else None,
                       fed=fed_d[d], fed_chg12=(fed_d[d] - fed_d[days[i - 182]]) if fed_d[days[i - 182]] is not None else 0,
                       cpi_trend=(cpi_d[d] - cpi_d[days[i - 182]]) if cpi_d[d] is not None and cpi_d[days[i - 182]] is not None else 0,
                       cpi=cpi_d[d], fund30=sum(fu30) / 30 * 365 * 100, tbill=tb_d[d])
    today = days[-1]
    T = feat[today]

    # ---------- 1. where are we vs 2022 ----------
    print("1) TODAY vs 2022, side by side")
    print(f"  {'date':11} {'BTC':>8} {'from 12m high':>14} {'F&G 30d':>8} {'Fed':>6} {'Fed chg 6m':>11} {'CPI yoy':>8} {'CPI 6m chg':>11} {'funding 30d':>12} {'vs 200d':>8}")
    def row(d):
        f = feat[d]
        print(f"  {date(d):11} {btc[d]:8,.0f} {f['dd']*100:13.0f}% {f['fng30'] or 0:8.0f} {f['fed']:6.2f} {f['fed_chg12']:+10.2f} {f['cpi'] or 0:7.1f}% {f['cpi_trend']:+10.1f} {f['fund30']:+11.1f}% {'above' if f['above200'] else 'below':>8}")
    for s in ('2022-01-24', '2022-03-17', '2022-05-12', '2022-06-18', '2022-09-30', '2022-11-21', '2023-01-14', '2023-03-15', '2023-07-27'):
        d = int(dt.datetime.fromisoformat(s).replace(tzinfo=dt.timezone.utc).timestamp()) // DAY
        if d in feat: row(d)
    print('  ' + '-' * 100); row(today)

    # nearest 2022-23 day by drawdown, mood, funding and trend
    def dist(a, b):
        return (abs(a['dd'] - b['dd']) / 0.15 + abs((a['fng30'] or 50) - (b['fng30'] or 50)) / 15
                + abs(a['fund30'] - b['fund30']) / 8 + (0 if a['above200'] == b['above200'] else 1))
    cands = sorted((dist(T, feat[d]), d) for d in feat if date(d) < '2023-12-31')
    print("\n  Closest days in 2021-2023 by drawdown, fear, funding and trend: " + ', '.join(date(d) for _, d in cands[:6]))
    analog = cands[0][1]

    # ---------- 2. what came next ----------
    print("\n2) WHAT HAPPENED NEXT, from the closest 2022 days (BTC and SOL)")
    print(f"  {'from':11} {'+1 month':>18} {'+3 months':>18} {'+6 months':>18} {'+12 months':>18} {'worst drop ahead (BTC)':>23}")
    seen = []
    for _, d in cands:
        if any(abs(d - s) < 25 for s in seen): continue
        seen.append(d)
        if len(seen) > 5: break
        cells = []
        for h in (30, 91, 182, 365):
            e = d + h
            if e in btc and e in sol: cells.append(f"BTC{btc[e]/btc[d]-1:+5.0%} SOL{sol[e]/sol[d]-1:+5.0%}")
            else: cells.append('-')
        low = min(btc[x] for x in days if d <= x <= d + 365)
        print(f"  {date(d):11} " + ' '.join(f"{c:>18}" for c in cells) + f" {low/btc[d]-1:22.0%}")

    # ---------- 3. strategy by phase ----------
    def phase(f):
        bear = not f['above200']
        hiking = f['fed_chg12'] > 0
        if bear and hiking: return '1 Bear + Fed hiking'
        if bear: return '2 Bear, Fed paused/cutting'
        if (f['fng30'] or 50) < 60: return '3 Recovery (above 200d, not greedy)'
        return '4 Bull (above 200d, greed)'
    ret = collections.defaultdict(lambda: collections.defaultdict(list))
    for i, d in enumerate(days):
        if d not in feat or i + 1 >= len(days): continue
        n = days[i + 1]; p = phase(feat[d]); r = btc[n] / btc[d] - 1; rs = sol[n] / sol[d] - 1
        fr = fund.get(n, 0)
        ret[p]['long BTC'].append(r); ret[p]['short BTC'].append(-r + fr)
        ret[p]['long SOL'].append(rs); ret[p]['short SOL'].append(-rs + fr)
        ret[p]['carry (hedge)'].append(fr); ret[p]['T-bill/lending'].append((feat[d]['tbill'] or 0) / 100 / 365)
    print("\n3) WHICH STRATEGY WORKED IN EACH PHASE, 2022-2026 (annualized, 1x, before trading costs)")
    strats = ['long BTC', 'short BTC', 'long SOL', 'short SOL', 'carry (hedge)', 'T-bill/lending']
    print(f"  {'phase':38} {'days':>5} " + ' '.join(f"{s:>14}" for s in strats))
    for p in sorted(ret):
        r = ret[p]; n = len(r['long BTC'])
        cells = [f"{(math.prod(1 + x for x in r[s]) ** (365 / n) - 1) * 100:+13.0f}%" for s in strats]
        print(f"  {p:38} {n:5} " + ' '.join(cells))
    print(f"\n  Today's phase: {phase(T)}")

    # ---------- 4. turning points in 2022-23 ----------
    print("\n4) 2022-23 TURNING POINTS (from the data)")
    yoy = {k - 45: v for k, v in cpi_yoy.items()}
    peak = max((v, k) for k, v in yoy.items() if '2021-06' <= date(k) <= '2023-12')
    lowd = min((btc[d], d) for d in days if '2022' <= date(d) <= '2023-06')
    first_above = next(d for d in days if d > lowd[1] and feat.get(d, {}).get('above200'))
    last_hike = max(k for k in fed if '2022' <= date(k) <= '2023-12' and fed[k] > fed.get(k - 1, fed[k]) - 0.001 and fed[k] == max(fed[x] for x in fed if '2022' <= date(x) <= '2023-12'))
    first_hike = min(k for k in fed if '2022' <= date(k) and fed[k] > 0.25)
    fng_low = min((v, k) for k, v in fng.items() if '2022' <= date(k) <= '2023-06')
    fpos = next(d for d in days if d > lowd[1] and sum(fund.get(x, 0) for x in range(d - 30, d)) > 0.003)
    for label, d in [('First Fed hike', first_hike), ('CPI inflation peaks (' + f'{peak[0]:.1f}%)', peak[1]),
                     ('Fear & Greed lowest (' + str(fng_low[0]) + ')', fng_low[1]),
                     ('BTC bottom ($' + f'{lowd[0]:,.0f})', lowd[1]),
                     ('Funding turns solidly positive (30d)', fpos),
                     ('BTC back above 200-day average', first_above),
                     ('Last Fed hike', min(k for k in fed if fed[k] >= 5.5 and '2023' <= date(k)))]:
        print(f"  {date(d)}  {label}")


if __name__ == '__main__':
    main()
