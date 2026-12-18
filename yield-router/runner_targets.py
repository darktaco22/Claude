"""How often does a 'trending' memecoin hit +15 / +25 / +50% before its stop-loss? (Hyperliquid 1h candles, ~200 days)

Stand-in for 'trending with strong buying' (no free history of organic flow exists): 24h return between +5% and +50%,
last hour up, and 24h volume at least 2x the coin's average daily volume over the prior 7 days. Entry at the next hour's
open; exits checked on hourly highs/lows (if both the target and the stop sit inside one hour, the stop is assumed first);
0.6% round-trip cost. Compared with entering at random hours on the same coins.
"""
import json, os, subprocess, time, random, statistics

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, 'data', 'micro'); os.makedirs(D, exist_ok=True)
COINS = ['WIF', 'kBONK', 'POPCAT', 'PENGU', 'FARTCOIN', 'PUMP', 'MOODENG', 'GOAT', 'TRUMP', 'MELANIA', 'BOME', 'SPX', 'MEW', 'PNUT', 'kPEPE', 'ZEC', 'JUP']
COST = 0.006


def hourly(coin):
    f = os.path.join(D, f'1h_{coin}.json')
    if not os.path.exists(f) or time.time() - os.path.getmtime(f) > 6 * 3600:
        now = int(time.time()) * 1000
        body = json.dumps({"type": "candleSnapshot", "req": {"coin": coin, "interval": "1h", "startTime": now - 5000 * 3600000, "endTime": now}})
        r = subprocess.run(['curl', '-s', '-m', '60', '-H', 'Content-Type: application/json', '-d', body, 'https://api.hyperliquid.xyz/info'], capture_output=True, text=True)
        try: good = isinstance(json.loads(r.stdout), list)
        except Exception: good = False
        # 12-18: a 'null' reply at 11:09 was cached for 6h and the market check read 'failed' all that time;
        # cache only a real candle list ([] = coin not listed), else keep the last good file and retry in 10 min
        if good: open(f, 'w').write(r.stdout)
        else:                    # audit 13:48: retry in 10 min, not on every call (an outage would cost 18 x 60 s per scan)
            if not os.path.exists(f): open(f, 'w').write('[]')
            t_retry = time.time() - 6 * 3600 + 600; os.utime(f, (t_retry, t_retry))
        time.sleep(0.4)
    try:
        return [(float(x['o']), float(x['h']), float(x['l']), float(x['c']), float(x['v']) * float(x['c'])) for x in json.load(open(f))][:-1]
    except Exception:
        return []


def outcome(C, i, tp, sl, max_h):
    entry = C[i][0]
    for j in range(i, min(len(C), i + max_h)):
        o, h, l, c, v = C[j]
        if l <= entry * (1 + sl): return sl - COST, 'stop'
        if h >= entry * (1 + tp): return tp - COST, 'target'
    j = min(len(C) - 1, i + max_h - 1)
    return C[j][3] / entry - 1 - COST, 'time'


def signals(C):
    out = []
    for i in range(24 * 8, len(C) - 1):
        r24 = C[i][3] / C[i - 24][3] - 1; r1 = C[i][3] / C[i - 1][3] - 1
        v24 = sum(x[4] for x in C[i - 23:i + 1]); vavg = sum(x[4] for x in C[i - 24 * 8:i - 24]) / 7
        if 0.05 <= r24 <= 0.5 and r1 > 0 and vavg > 0 and v24 >= 2 * vavg: out.append(i + 1)
    # one entry per 24h per coin
    kept, last = [], -99
    for i in out:
        if i - last >= 24: kept.append(i); last = i
    return kept


def main():
    data = {c: hourly(c) for c in COINS}; data = {c: v for c, v in data.items() if len(v) > 24 * 30}
    days = statistics.mean(len(v) for v in data.values()) / 24
    sig = {c: signals(C) for c, C in data.items()}
    rng = random.Random(7)
    rnd = {c: sorted(rng.sample(range(24 * 8, len(C) - 1), min(len(sig[c]) * 2 + 5, len(C) - 24 * 8 - 2))) for c, C in data.items()}
    n = sum(len(v) for v in sig.values())
    print(f"{len(data)} memecoin perps, ~{days:.0f} days of hourly data. 'Trending' entries: {n} (max one per coin per day).\n")
    print(f"  {'target / stop / max hold':26} {'trending: hit target':>21} {'stopped':>8} {'avg/trade':>10} | {'random: hit target':>19} {'avg/trade':>10}")
    for tp in (0.15, 0.25, 0.50):
        for sl in (-0.08, -0.15):
            for mh in (24, 72):
                res = [outcome(data[c], i, tp, sl, mh) for c in data for i in sig[c]]
                rr = [outcome(data[c], i, tp, sl, mh) for c in data for i in rnd[c]]
                hit = sum(1 for r in res if r[1] == 'target') / len(res); stp = sum(1 for r in res if r[1] == 'stop') / len(res)
                rhit = sum(1 for r in rr if r[1] == 'target') / len(rr)
                print(f"  +{tp * 100:.0f}% / {sl * 100:.0f}% / {mh}h{'':12} {hit * 100:20.1f}% {stp * 100:7.0f}% {statistics.mean(r[0] for r in res) * 100:+9.2f}% | "
                      f"{rhit * 100:18.1f}% {statistics.mean(r[0] for r in rr) * 100:+9.2f}%")
    # what does a typical trending entry do next?
    ups = [max(x[1] for x in data[c][i:i + 72]) / data[c][i][0] - 1 for c in data for i in sig[c] if i + 72 < len(data[c])]
    print(f"\n  Best price reached within 3 days of a trending entry: median {statistics.median(ups) * 100:+.0f}%, "
          f">= +25% in {sum(u >= .25 for u in ups) / len(ups) * 100:.0f}% of cases, >= +50% in {sum(u >= .5 for u in ups) / len(ups) * 100:.0f}%")


if __name__ == '__main__':
    main()
