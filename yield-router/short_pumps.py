"""Can we short meme coins after they pump? Backtest on every Hyperliquid perp (~208 days of hourly candles).

Pump signal: the close is up >= PUMP over the last 72h (measured from the 72h low), and that is the biggest run
the coin has had in the last 14 days (one signal per coin per pump; next signal only after 7 days).
Entries (short), all using closed candles only:
  at signal       : short the next hour's open right after the pump is spotted
  drop 15% off top: wait until price closes 15% below the highest high since the signal (the top looks in)
  drop 25% off top: same, 25%
  lower high      : wait for a 1h close below the low of the candle that made the top, after the top is 6h+ old
Exits: stop-loss above entry (squeeze), target below entry, or 7 days. If both inside one hour, the stop counts.
Funding: Hyperliquid hourly funding history is applied (shorts earn positive funding, pay negative). 0.1% per side.
Scored on the first and second half of the period separately; also the worst single trade (squeeze risk).
"""
import json, os, subprocess, time, collections, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, 'data', 'micro'); os.makedirs(D, exist_ok=True)
COST, PUMP, MAJORS = 0.001, 1.0, {'BTC', 'ETH', 'SOL', 'XRP', 'BNB', 'DOGE', 'ADA', 'LTC', 'BCH', 'TRX', 'LINK', 'AVAX', 'DOT'}


def post(body, timeout=60):
    r = subprocess.run(['curl', '-s', '-m', str(timeout), '-H', 'Content-Type: application/json', '-d', json.dumps(body),
                        'https://api.hyperliquid.xyz/info'], capture_output=True, text=True)
    try: return json.loads(r.stdout)
    except Exception: return None


def hourly(coin):
    f = os.path.join(D, f'1h_{coin}.json')
    if not os.path.exists(f) or time.time() - os.path.getmtime(f) > 24 * 3600:
        now = int(time.time()) * 1000
        d = post({"type": "candleSnapshot", "req": {"coin": coin, "interval": "1h", "startTime": now - 5000 * 3600000, "endTime": now}})
        json.dump(d or [], open(f, 'w')); time.sleep(0.3)
    try: return [(x['t'] // 1000, float(x['o']), float(x['h']), float(x['l']), float(x['c'])) for x in json.load(open(f))][:-1]
    except Exception: return []


def funding(coin, t0):
    f = os.path.join(D, f'fund_{coin}.json')
    if not os.path.exists(f) or time.time() - os.path.getmtime(f) > 24 * 3600:
        out, s = [], t0 * 1000
        while True:
            d = post({"type": "fundingHistory", "coin": coin, "startTime": s})
            if not d: break
            out += d; s = d[-1]['time'] + 1
            if len(d) < 500: break
            time.sleep(0.2)
        json.dump(out, open(f, 'w'))
    return {x['time'] // 3600000 * 3600: float(x['fundingRate']) for x in json.load(open(f))}


def pumps(C):
    sig, last = [], -10 ** 9
    for i in range(24 * 14, len(C) - 1):
        lo72 = min(x[3] for x in C[i - 72:i + 1])
        run = C[i][4] / lo72 - 1
        if run < PUMP or i - last < 24 * 7: continue
        prev = max(C[j][4] / min(x[3] for x in C[max(0, j - 72):j + 1]) - 1 for j in range(i - 24 * 14, i - 72, 6))
        if run >= prev: sig.append(i); last = i
    return sig


def entry_index(C, i, mode):
    if mode == 'at signal': return i + 1
    top, top_i = C[i][2], i
    for j in range(i + 1, min(len(C), i + 24 * 7)):          # includes the last closed hour (live use: entry = len(C) = now)
        if C[j][2] > top: top, top_i = C[j][2], j
        if mode.startswith('drop') and C[j][4] <= top * (1 - int(mode.split()[1].rstrip('%')) / 100): return j + 1
        if mode == 'lower high' and j - top_i >= 6 and C[j][4] < C[top_i][3]: return j + 1
    return None


def trade(C, F, e, stop, target, max_h=168):
    px = C[e][1]; fsum = 0.0
    for j in range(e, min(len(C), e + max_h)):
        t, o, h, l, c = C[j]; fsum += F.get(t, 0.0)
        if h >= px * (1 + stop): return -stop - 2 * COST + fsum, 'squeeze stop'
        if l <= px * (1 - target): return target - 2 * COST + fsum, 'target'
    j = min(len(C) - 1, e + max_h - 1)
    return 1 - C[j][4] / px - 2 * COST + fsum, 'time'


def main():
    meta = post({"type": "meta"}); coins = [a['name'] for a in meta['universe'] if not a.get('isDelisted') and a['name'] not in MAJORS]
    data, sigs = {}, {}
    for c in coins:
        C = hourly(c)
        if len(C) < 24 * 30: continue
        s = pumps(C)
        if s: data[c] = C; sigs[c] = s
    t_all = sorted(C[i][0] for c, C in data.items() for i in sigs[c]); mid = t_all[len(t_all) // 2]
    F = {c: funding(c, data[c][0][0]) for c in data}
    n = sum(len(v) for v in sigs.values())
    print(f"{len(coins)} perps checked, {len(data)} had a +{PUMP * 100:.0f}% pump in 72h; {n} pump signals.\n")
    # what happened after the pumps
    dd = [min(x[3] for x in C[i:i + 24 * 14]) / max(x[2] for x in C[i:i + 24 * 3]) - 1 for c, C in data.items() for i in sigs[c] if i + 24 * 14 < len(C)]
    print(f"  Fall from the top (within 3 days of the signal) to the low of the next 2 weeks: median {statistics.median(dd) * 100:.0f}%, "
          f"<= -50% in {sum(x <= -0.5 for x in dd) / len(dd) * 100:.0f}% of pumps, <= -70% in {sum(x <= -0.7 for x in dd) / len(dd) * 100:.0f}%")
    up = [max(x[2] for x in C[i + 1:i + 24 * 3]) / C[i][4] - 1 for c, C in data.items() for i in sigs[c] if i + 72 < len(C)]
    print(f"  Further rise after the signal (within 3 days): median +{statistics.median(up) * 100:.0f}%, >= +50% more in {sum(x >= .5 for x in up) / len(up) * 100:.0f}% (squeeze risk)\n")
    print(f"  {'entry':18} {'stop':>5} {'target':>6} {'trades':>6} {'avg/trade':>9} {'won':>5} {'1st half':>9} {'2nd half':>9} {'worst':>7}  (halves: total $ with $100 per short, 1x)")
    for mode in ('at signal', 'drop 15%', 'drop 25%', 'lower high'):
        for stop in (0.25, 0.5):
            for target in (0.3, 0.5):
                res = []
                for c, C in data.items():
                    for i in sigs[c]:
                        e = entry_index(C, i, mode)
                        if e is None or e >= len(C) - 2: continue
                        r, why = trade(C, F[c], e, stop, target); res.append((C[i][0], r))
                if not res: continue
                a = [r for t, r in res if t < mid]; b = [r for t, r in res if t >= mid]
                print(f"  {mode:18} {stop * 100:4.0f}% {target * 100:5.0f}% {len(res):6} {statistics.mean(r for _, r in res) * 100:+8.1f}% "
                      f"{sum(r > 0 for _, r in res) / len(res) * 100:4.0f}% {sum(a) * 100:+8.0f}$ {sum(b) * 100:+8.0f}$ {min(r for _, r in res) * 100:+6.0f}%")


if __name__ == '__main__':
    if len(sys.argv) > 1: PUMP = float(sys.argv[1])
    main()
