"""Long-history check of the trend rule: be short (or flat/long) based on price vs its N-day average.
Daily closes and hourly funding from Hyperliquid since 2023. Decision at each day's open uses the prior close.
Costs: 0.045% per trade + funding (shorts receive positive funding, pay negative). $1,000, 1x."""
import json, time, collections
import sim_spread_regime as S

def daily(coin, start):
    out, s = {}, start * 1000
    while s < S.NOW * 1000:
        d = S.post({"type": "candleSnapshot", "req": {"coin": coin, "interval": "1d", "startTime": s, "endTime": S.NOW * 1000}})
        if not d: break
        for x in d: out[x['t'] // 86400000] = float(x['c'])
        s = d[-1]['t'] + 86400000
        if len(d) < 500: break
    return out

def funding_daily(coin, start):
    out, s = collections.defaultdict(float), start * 1000
    while True:
        d = S.post({"type": "fundingHistory", "coin": coin, "startTime": s})
        if not d: break
        for x in d: out[x['time'] // 86400000] += float(x['fundingRate'])
        s = d[-1]['time'] + 1
        if len(d) < 500: break
    return out

def run(px, fd, ma, mode, fee=0.00045):
    days = sorted(px); eq = 1000.0; pos = 0; yearly = collections.defaultdict(lambda: [None, None])
    peak = 1000; mdd = 0
    for i in range(ma + 1, len(days)):
        d, prev = days[i], days[i - 1]
        avg = sum(px[days[j]] for j in range(i - 1 - ma, i - 1)) / ma
        below = px[prev] < avg
        want = (-1 if below else 0) if mode == 'short_or_flat' else (-1 if below else 1) if mode == 'short_or_long' else (0 if below else 1)
        if want != pos: eq -= eq * fee * abs(want - pos); pos = want
        eq += pos * eq * (px[d] / px[prev] - 1)
        eq -= pos * eq * fd.get(d, 0)
        y = time.strftime('%Y', time.gmtime(d * 86400)); yearly[y][0] = yearly[y][0] or eq; yearly[y][1] = eq
        peak = max(peak, eq); mdd = max(mdd, 1 - eq / peak)
    n = len(days) - ma - 1
    return eq, (eq - 1000) / n, mdd, {y: v[1] / v[0] - 1 for y, v in yearly.items()}

start = int(time.time()) - 3 * 365 * 86400
for coin in ('BTC', 'SOL'):
    px, fd = daily(coin, start), funding_daily(coin, start)
    days = sorted(px)
    print(f"\n{coin}: {len(px)} days {time.strftime('%Y-%m-%d', time.gmtime(days[0]*86400))} -> now, price ${px[days[0]]:,.0f} -> ${px[days[-1]]:,.0f}")
    print(f"  {'rule':34} {'end $':>7} {'$/day':>6} {'max DD':>7}  by year")
    hold = 1000 * px[days[-1]] / px[days[51]]
    print(f"  {'buy and hold':34} {hold:7.0f}")
    for ma in (20, 50, 100):
        for mode in ('short_or_flat', 'long_or_flat', 'short_or_long'):
            eq, pd, mdd, yr = run(px, fd, ma, mode)
            print(f"  {mode + f', {ma}-day avg':34} {eq:7.0f} {pd:+6.2f} {mdd*100:6.0f}%  " + ' '.join(f"{y}:{r*100:+.0f}%" for y, r in sorted(yr.items())))
