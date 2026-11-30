"""1-5 minute strategies on Hyperliquid 1-minute candles (~3.5 days, the API's limit), with real costs and leverage.

A) Fade or follow big 1-minute moves: signal z = last 1m return / its trailing 60-minute std. If |z| >= k, enter at
   the next minute's open, exit h minutes later at the open. k and direction are picked on the first half, scored on
   the second half (out-of-sample). Costs per round trip: market orders 9 bps (0.045% x2, Hyperliquid), limit orders
   3 bps (0.015% x2, assumes every order fills), zero-fee venue 1 bp (half the spread each way).
B) Leverage: return on margin = net bps x leverage; a trade is liquidated if the worst price inside the hold (1m
   high/low) moves against it by more than 1/leverage minus 0.5% maintenance.
C) Funding-hour capture: Hyperliquid pays funding every hour on positions held at the hour. Hold the receiving side
   from minute :58 to :02 and compare the price move with the funding received.
"""
import json, os, subprocess, time, statistics, collections

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, 'data', 'micro'); os.makedirs(D, exist_ok=True)
COINS = ['SOL', 'BTC', 'ETH', 'PUMP', 'WIF', 'ZEC', 'JUP', 'kBONK']


def post(body, name):
    f = os.path.join(D, name)
    if not os.path.exists(f) or time.time() - os.path.getmtime(f) > 3600:
        r = subprocess.run(['curl', '-s', '-m', '60', '-H', 'Content-Type: application/json', '-d', json.dumps(body), 'https://api.hyperliquid.xyz/info'], capture_output=True, text=True)
        open(f, 'w').write(r.stdout); time.sleep(0.5)
    return json.load(open(f))


def candles(coin):
    now = int(time.time()) * 1000
    c = post({"type": "candleSnapshot", "req": {"coin": coin, "interval": "1m", "startTime": now - 6000 * 60000, "endTime": now}}, f'1m_{coin}.json')
    return [(x['t'] // 60000, float(x['o']), float(x['h']), float(x['l']), float(x['c'])) for x in c][:-1]


def funding(coin, start_ms):
    return {x['time'] // 3600000: float(x['fundingRate']) for x in post({"type": "fundingHistory", "coin": coin, "startTime": start_ms}, f'f_{coin}.json')}


def trades(C, k, h, direction):
    """direction +1 = follow the move, -1 = fade it. Returns list of (gross return, worst adverse move)."""
    out = []
    i = 62
    while i < len(C) - h - 1:
        # only candles that have CLOSED before we enter at C[i] open: the last one is C[i-1]
        prev = [C[j][4] / C[j - 1][4] - 1 for j in range(i - 61, i - 1)]
        sd = statistics.pstdev(prev) or 1e-9
        z = (C[i - 1][4] / C[i - 2][4] - 1) / sd
        if abs(z) >= k:
            side = direction * (1 if z > 0 else -1)
            entry = C[i][1]; exit_ = C[i + h][1]
            worst = min(C[j][3] for j in range(i, i + h)) if side > 0 else max(C[j][2] for j in range(i, i + h))
            out.append((side * (exit_ / entry - 1), side * (worst / entry - 1)))
            i += h
        else:
            i += 1
    return out


COSTS = {'market (9 bps)': 9e-4, 'limit (3 bps)': 3e-4, 'zero-fee venue (1 bp)': 1e-4}


def main():
    data = {c: candles(c) for c in COINS}
    span = (data['SOL'][-1][0] - data['SOL'][0][0]) / 60 / 24
    print(f"Hyperliquid 1-minute candles, last {span:.1f} days ({len(data['SOL'])} per coin).\n")
    print("A) FADE / FOLLOW BIG 1-MINUTE MOVES (picked on first half, scored on second half)")
    print(f"  {'coin':6} {'best rule (first half)':30} {'trades':>6} {'gross/trade':>11} {'win%':>5} | " + ' | '.join(f'{k:>21}' for k in COSTS))
    summary = []
    for coin, C in data.items():
        half = len(C) // 2
        best = None
        for k in (2, 3, 4, 5):
            for h in (1, 2, 5):
                for dr in (1, -1):
                    tr = trades(C[:half], k, h, dr)
                    if len(tr) < 15: continue
                    g = statistics.mean(t[0] for t in tr)
                    if best is None or g > best[0]: best = (g, k, h, dr)
        if not best: continue
        g0, k, h, dr = best
        te = trades(C[half:], k, h, dr)
        if not te: continue
        g = statistics.mean(t[0] for t in te); win = sum(t[0] > 0 for t in te) / len(te)
        cells = [f"{(g - c) * 1e4:+8.1f} bps/trade" for c in COSTS.values()]
        rule = f"{'follow' if dr > 0 else 'fade'} |z|>={k}, hold {h}m (in-sample {g0 * 1e4:+.1f}bps)"
        print(f"  {coin:6} {rule:30} {len(te):6} {g * 1e4:+9.1f}bp {win * 100:4.0f}% | " + ' | '.join(f'{c:>21}' for c in cells))
        summary.append((coin, te, h))
    # leverage on the out-of-sample trades, best fee tier that's realistic for takers on Hyperliquid
    print("\nB) LEVERAGE on those out-of-sample trades (market-order costs), return on margin over the test half")
    print(f"  {'coin':6} " + ' '.join(f'{f"{L}x":>16}' for L in (5, 20, 50, 100)))
    for coin, te, h in summary:
        cells = []
        for L in (5, 20, 50, 100):
            eq = 1.0; liq = 0
            for g, worst in te:
                if worst <= -(1 / L - 0.005): eq *= max(0, 1 - 1.0); liq += 1   # liquidated: margin on that trade lost
                else: eq *= 1 + L * (g - 9e-4)
                if eq <= 0: break
            cells.append(f"{(eq - 1) * 100:+7.0f}% ({liq} liq)")
        print(f"  {coin:6} " + ' '.join(f'{c:>16}' for c in cells))
    print("   (every trade uses the whole margin; one liquidation wipes the account)")
    # C) funding hour
    print("\nC) FUNDING-HOUR CAPTURE: hold the side that receives funding from :58 to :02 (Hyperliquid pays hourly)")
    print(f"  {'coin':6} {'hours':>5} {'avg funding received':>21} {'avg price move vs you':>22} {'net before fees':>16} {'after 9bps fees':>16}")
    for coin, C in data.items():
        idx = {c[0]: c for c in C}
        F = funding(coin, C[0][0] * 60000)
        rec, mv = [], []
        for hr, f in F.items():
            m0 = hr * 60
            a, b = idx.get(m0 - 2), idx.get(m0 + 2)
            if not a or not b or f == 0: continue
            side = -1 if f > 0 else 1   # positive funding: shorts receive
            rec.append(abs(f)); mv.append(side * (b[1] / a[1] - 1))
        if rec:
            n = statistics.mean(rec) + statistics.mean(mv)
            print(f"  {coin:6} {len(rec):5} {statistics.mean(rec) * 1e4:+19.2f}bp {statistics.mean(mv) * 1e4:+20.2f}bp {n * 1e4:+14.2f}bp {(n - 9e-4) * 1e4:+14.2f}bp")


if __name__ == '__main__':
    main()
