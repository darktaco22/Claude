"""Which signals showed up near past BTC cycle bottoms (2018, 2020, 2022), and does buying in stages on them pay?

All signals use only data available on the day (macro data lagged for publication delay).
Free data: CoinMetrics community (price, MVRV since 2011), blockchain.info (hash rate), alternative.me (Fear & Greed
since 2018), DefiLlama (stablecoin supply since 2017), FRED (CPI, Fed target, M2), Deribit (BTC funding since 2018).

Output: signal-by-signal track record, a staged-buy backtest, and today's readings (written to data/bottom_now.json
so the tracker can show them).
"""
import json, os, csv, time, subprocess, statistics, datetime as dt, collections

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, 'data', 'macro'); os.makedirs(D, exist_ok=True)
DAY = 86400


def curl(url, name, max_age=12 * 3600):
    f = os.path.join(D, name)
    if not (os.path.exists(f) and time.time() - os.path.getmtime(f) < max_age):
        for a in range(5):
            r = subprocess.run(['curl', '-s', '-m', '90'] + ([] if 'stlouisfed' in url else ['-A', 'Mozilla/5.0 (research)']) + [url], capture_output=True, text=True)
            if r.returncode == 0 and r.stdout.strip(): open(f, 'w').write(r.stdout); break
            time.sleep(4 * (a + 1))
        time.sleep(0.3)
    return open(f).read()


def day_of(s): return int(dt.datetime.fromisoformat(s[:10]).replace(tzinfo=dt.timezone.utc).timestamp()) // DAY
def date(d): return dt.datetime.fromtimestamp(d * DAY, dt.timezone.utc).strftime('%Y-%m-%d')


def coinmetrics(asset, metrics, start='2011-01-01'):
    out = collections.defaultdict(dict); url = (f'https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets={asset}'
                                                f'&metrics={metrics}&start_time={start}&page_size=10000'); i = 0
    while url:
        d = json.loads(curl(url, f'cm_{asset}_{metrics.replace(",", "-")}_{start}_{i}.json')); i += 1
        for x in d['data']:
            for m in metrics.split(','):
                if x.get(m) not in (None, ''): out[m][day_of(x['time'])] = float(x[m])
        url = d.get('next_page_url')
    return out


def fred(series):
    out = {}
    for row in list(csv.reader(curl(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}', f'{series}.csv').splitlines()))[1:]:
        if len(row) == 2 and row[1] not in ('.', ''): out[day_of(row[0])] = float(row[1])
    return out


def ffill(series, days, lag=0):
    out, last, keys, j = {}, None, sorted(series), 0
    for d in days:
        while j < len(keys) and keys[j] + lag <= d: last = series[keys[j]]; j += 1
        out[d] = last
    return out


def sma(xs, n):
    out, s = [None] * len(xs), 0.0
    for i, x in enumerate(xs):
        s += x
        if i >= n: s -= xs[i - n]
        if i >= n - 1: out[i] = s / n
    return out


def load():
    cm = coinmetrics('btc', 'PriceUSD,CapMVRVCur')
    px, mvrv = cm['PriceUSD'], cm['CapMVRVCur']
    days = sorted(d for d in px if d >= day_of('2014-01-01'))
    hr = {int(p['x']) // DAY: p['y'] for p in json.loads(curl('https://api.blockchain.info/charts/hash-rate?timespan=all&format=json&sampled=false', 'hashrate.json'))['values']}
    fng = {int(x['timestamp']) // DAY: int(x['value']) for x in json.loads(curl('https://api.alternative.me/fng/?limit=0&format=json', 'fng.json'))['data']}
    st = {int(x['date']) // DAY: x['totalCirculatingUSD'].get('peggedUSD', 0) for x in json.loads(curl('https://stablecoins.llama.fi/stablecoincharts/all', 'stables_all.json'))}
    fund = collections.defaultdict(float)
    t = day_of('2018-09-01') * DAY * 1000; now = int(time.time()) * 1000
    while t < now:
        t2 = min(t + 30 * DAY * 1000, now)
        u = f'https://www.deribit.com/api/v2/public/get_funding_rate_history?instrument_name=BTC-PERPETUAL&start_timestamp={t}&end_timestamp={t2}'
        try:
            for x in json.loads(curl(u, f'deribit_{t}.json', 10 ** 9 if t2 < now - 2 * DAY * 1000 else 6 * 3600))['result']:
                fund[x['timestamp'] // 1000 // DAY] += x['interest_1h']
        except Exception:
            pass
        t = t2
    cpi, fed, m2 = fred('CPIAUCSL'), fred('DFEDTARU'), fred('M2SL')
    return days, px, mvrv, hr, fng, st, fund, cpi, fed, m2


def build(days, px, mvrv, hr, fng, st, fund, cpi, fed, m2):
    P = [px[d] for d in days]
    ma200d, ma200w = sma(P, 200), sma(P, 1400)
    hr_d = ffill(hr, days); H = [hr_d[d] or 0 for d in days]
    h30, h60 = sma(H, 30), sma(H, 60)
    p10, p20 = sma(P, 10), sma(P, 20)
    st_d = ffill(st, days)
    # CPI yoy, published ~2 weeks after the month: lag 45 days. M2 likewise.
    def yoy(series):
        k = sorted(series); out = {}
        for x in k:
            prev = [p for p in k if x - 380 <= p <= x - 350]
            if prev: out[x] = (series[x] / series[prev[0]] - 1) * 100
        return out
    cpi_d, m2_d = ffill(yoy(cpi), days, lag=45), ffill(yoy(m2), days, lag=45)
    fed_d = ffill(fed, days)
    sig = collections.defaultdict(dict); ath = 0; below_since = None
    for i, d in enumerate(days):
        ath = max(ath, P[i])
        f30 = [fng[x] for x in range(d - 30, d) if x in fng]
        fu30 = sum(fund.get(x, 0) for x in range(d - 30, d)) / 30 * 365 * 100 if d > day_of('2018-10-01') else None
        if ma200d[i] and P[i] < ma200d[i]:
            below_since = below_since or d
        else:
            below_since = None
        s = sig[d]
        s['drawdown'] = P[i] / ath - 1
        s['MVRV < 1'] = mvrv.get(d, 9) < 1
        s['Below 200-week avg'] = bool(ma200w[i] and P[i] < ma200w[i])
        s['Hash ribbon recovery'] = bool(i > 61 and h30[i] and h60[i] and h30[i - 1] < h60[i - 1] and h30[i] >= h60[i] and p10[i] > p20[i])
        s['Extreme fear (30d avg < 20)'] = bool(f30) and statistics.mean(f30) < 20
        s['Funding capitulation (< -5%/yr)'] = fu30 is not None and fu30 < -5
        s['Stablecoin supply turns up'] = bool(i > 120 and st_d[d] and st_d[days[i - 90]] and st_d[days[i - 120]] and st_d[days[i - 30]]
                                               and st_d[d] > st_d[days[i - 90]] and st_d[days[i - 30]] <= st_d[days[i - 120]])
        s['Inflation falling (CPI 6m chg < -1)'] = bool(cpi_d[d] is not None and cpi_d[days[i - 182]] is not None and cpi_d[d] - cpi_d[days[i - 182]] < -1)
        s['Fed: no hike for 3 months'] = bool(fed_d[d] is not None and fed_d[days[i - 91]] is not None and fed_d[d] <= fed_d[days[i - 91]])
        s['M2 growth turns positive'] = bool(m2_d[d] is not None and m2_d[days[i - 91]] is not None and m2_d[d] > 0 >= m2_d[days[i - 91]])
        s['Reclaims 200-day avg after 90d+ below'] = bool(i > 0 and ma200d[i] and P[i] > ma200d[i] and sig[days[i - 1]].get('_below_days', 0) >= 90)
        s['_below_days'] = (d - below_since) if below_since else 0
        s['mvrv'] = mvrv.get(d); s['fund30'] = fu30; s['fng30'] = statistics.mean(f30) if f30 else None
        s['cpi'] = cpi_d[d]; s['m2'] = m2_d[d]; s['fed'] = fed_d[d]; s['ma200w'] = ma200w[i]; s['ma200d'] = ma200d[i]
    return P, sig


SIGNALS = ['MVRV < 1', 'Below 200-week avg', 'Hash ribbon recovery', 'Extreme fear (30d avg < 20)', 'Funding capitulation (< -5%/yr)',
           'Stablecoin supply turns up', 'Inflation falling (CPI 6m chg < -1)', 'Fed: no hike for 3 months', 'M2 growth turns positive',
           'Reclaims 200-day avg after 90d+ below']
BOTTOMS = ['2015-01-14', '2018-12-15', '2020-03-12', '2022-11-21']


def main():
    days, px, *rest = load()
    P, sig = build(days, px, *rest)
    idx = {d: i for i, d in enumerate(days)}
    bot = [day_of(b) for b in BOTTOMS]
    first = days[0]
    print(f"BTC daily {date(days[0])} -> {date(days[-1])}. Cycle bottoms checked: {', '.join(BOTTOMS[1:])}\n")
    print("1) SIGNAL TRACK RECORD (first day of each episode; a new episode needs 90 days without the signal)")
    rows = []
    for name in SIGNALS:
        eps, last = [], -999
        for d in days:
            if sig[d][name]:
                if d - last > 90: eps.append(d)
                last = d
        fw = []
        for d in eps:
            i = idx[d]
            nb = min(bot, key=lambda b: abs(b - d))
            f1 = P[i + 365] / P[i] - 1 if i + 365 < len(P) else None
            f2 = P[i + 730] / P[i] - 1 if i + 730 < len(P) else None
            dd = min(P[i:i + 365]) / P[i] - 1
            fw.append((d, nb, f1, f2, dd))
        rows.append((name, fw))
        good = [f for f in fw if f[2] is not None]
        hit = sum(1 for f in good if f[2] > 0)
        print(f"\n  {name}: {len(fw)} episodes" + (f", {hit}/{len(good)} up a year later, median 1y {statistics.median([f[2] for f in good])*100:+.0f}%" if good else ''))
        for d, nb, f1, f2, dd in fw[-6:]:
            print(f"     {date(d)}  ${P[idx[d]]:>8,.0f}  {d - nb:+5d}d vs bottom {date(nb)}   1y {f1*100 if f1 is not None else float('nan'):+5.0f}%   2y {f2*100 if f2 is not None else float('nan'):+6.0f}%   worst next 12m {dd*100:+4.0f}%")

    # ---------- 2. staged buying ----------
    print("\n2) STAGED BUYING IN BEAR MARKETS (from the first day 30% below the cycle peak; values 2 years after the bottom)")
    print("   A 'five signals': 1/5 on the first firing of each distinct signal, rest on the 200-day reclaim")
    print("   B 'three stages': 1/3 on capitulation (funding < -5%/yr or MVRV < 1), 1/3 when inflation is clearly falling,")
    print("     1/3 when BTC reclaims its 200-day average after 30+ days below. Unfilled stages buy at the reclaim.")
    print(f"  {'cycle':11} {'peak':>8} {'bottom':>8} {'lump -30%':>10} {'monthly DCA':>12} {'A: 5 sig':>9} {'B: 3 stage':>11} {'B vs bottom':>12} {'$1k via B, 2y later':>20}")
    for b in bot[1:]:
        pk = max((px[d], d) for d in days if b - 500 <= d <= b)[1]
        start = next(d for d in days if d > pk and px[d] < px[pk] * 0.7)
        end = b + 365
        win = [d for d in days if start <= d <= end]
        hm = lambda xs: len(xs) / sum(1 / p for p in xs)
        dca = hm([px[d] for d in win if (d - start) % 30 == 0])
        A, fired = [], set()
        for d in win:
            for name in SIGNALS[:-1]:
                if sig[d][name] and name not in fired and len(A) < 5: fired.add(name); A.append(px[d])
            if sig[d]['Reclaims 200-day avg after 90d+ below']:
                while len(A) < 5: A.append(px[d])
        while len(A) < 5: A.append(px[end])
        B = {}
        for d in win:
            if 'cap' not in B and (sig[d]['Funding capitulation (< -5%/yr)'] or sig[d]['MVRV < 1']): B['cap'] = px[d]
            if 'infl' not in B and sig[d]['Inflation falling (CPI 6m chg < -1)']: B['infl'] = px[d]
            prev = sig.get(d - 1, {})
            if 'reclaim' not in B and sig[d]['ma200d'] and px[d] > sig[d]['ma200d'] and prev.get('_below_days', 0) >= 30:
                B['reclaim'] = px[d]
                for k in ('cap', 'infl'): B.setdefault(k, px[d])
        for k in ('cap', 'infl', 'reclaim'): B.setdefault(k, px[end])
        bavg = hm(list(B.values()))
        v2 = 1000 / bavg * px[min(b + 730, days[-1])]
        print(f"  {BOTTOMS[bot.index(b)]:11} {px[pk]:8,.0f} {px[b]:8,.0f} {px[start]:10,.0f} {dca:12,.0f} {hm(A):9,.0f} {bavg:11,.0f} {bavg/px[b]-1:+11.0%} {v2:19,.0f}$")
        print(f"  {'':11} B fills: capitulation ${B['cap']:,.0f}, inflation falling ${B['infl']:,.0f}, 200-day reclaim ${B['reclaim']:,.0f}")

    # ---------- 3. today ----------
    t = days[-1]; s = sig[t]
    print(f"\n3) TODAY ({date(t)}): BTC ${P[-1]:,.0f}, {s['drawdown']*100:.0f}% from its all-time high")
    recent = {name: max([d for d in days if sig[d][name] and d > t - 180] or [None], key=lambda x: x or 0) for name in SIGNALS}
    for name in SIGNALS:
        on = s[name]; last = recent[name]
        print(f"  {'ON ' if on else 'off'}  {name:42} {'(last fired ' + date(last) + ')' if last and not on else ''}")
    print(f"  readings: MVRV {s['mvrv']:.2f}, 200-week avg ${s['ma200w']:,.0f}, F&G 30d {s['fng30']:.0f}, funding 30d {s['fund30']:+.1f}%/yr, "
          f"CPI {s['cpi']:.1f}%, M2 growth {s['m2']:+.1f}%, Fed {s['fed']:.2f}%")
    os.makedirs(os.path.join(HERE, 'tracker_data'), exist_ok=True)
    json.dump(dict(computed=time.time(), date=date(t), price=P[-1], signals={n: bool(s[n]) for n in SIGNALS},
                   readings={**{k: s[k] for k in ('mvrv', 'ma200w', 'ma200d', 'fng30', 'fund30', 'cpi', 'm2', 'fed', 'drawdown')},
                             'below_days_prev': sig[days[-2]]['_below_days']}),
              open(os.path.join(HERE, 'tracker_data', 'bottom_now.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
