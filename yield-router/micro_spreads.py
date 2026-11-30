"""Cross-exchange price gaps from micro_sampler.py (best bid/ask every second, 4 venues).

For each coin and venue pair: the executable gap = max(bid_B - ask_A, bid_A - ask_B) / mid (buy where it's cheap at
the ask, sell where it's rich at the bid, both instantly). A gap only pays if it beats the fees of 4 taker trades
(open both legs, close both legs) and it closes before you exit.

Simulated trade: enter when the executable gap > fees + 1 bp; exit when the gap in the other direction is
executable at <= 0 (prices converged), or after 300 seconds. P&L = entry gap - exit cost - fees.
"""
import json, os, glob, statistics, itertools, collections

HERE = os.path.dirname(os.path.abspath(__file__))
TAKER = {'hl': 4.5e-4, 'lt': 0.0, 'gate': 5e-4, 'pac': 4e-4}
NAME = {'hl': 'Hyperliquid', 'lt': 'Lighter', 'gate': 'Gate', 'pac': 'Pacifica'}


def main():
    f = sorted(glob.glob(os.path.join(HERE, 'data', 'micro', 'books_*.jsonl')))[-1]
    rows = [json.loads(l) for l in open(f)]
    secs = rows[-1]['t'] - rows[0]['t']
    print(f"{len(rows)} one-second snapshots over {secs / 60:.1f} minutes ({os.path.basename(f)})\n")
    print(f"  {'coin':5} {'pair':22} {'samples':>7} {'own spreads (bps)':>18} {'median gap':>10} {'gap>0 %':>8} {'p99 gap':>8} {'fees 4 legs':>11} {'gap>fees %':>10} {'sim trades':>10} {'avg net':>8}")
    for coin in rows[0]:
        if coin == 't': continue
        for a, b in itertools.combinations(('hl', 'lt', 'gate', 'pac'), 2):
            series = []
            for r in rows:
                x, y = r[coin].get(a), r[coin].get(b)
                if not x or not y: continue
                mid = (x[0] + x[1] + y[0] + y[1]) / 4
                g1 = (y[0] - x[1]) / mid   # buy on a, sell on b
                g2 = (x[0] - y[1]) / mid   # buy on b, sell on a
                series.append((r['t'], g1, g2, (x[1] - x[0]) / mid, (y[1] - y[0]) / mid))
            if len(series) < 60: continue
            fees = 2 * (TAKER[a] + TAKER[b])
            gaps = [max(s[1], s[2]) for s in series]
            # simulate
            trades, i = [], 0
            while i < len(series):
                t, g1, g2 = series[i][:3]
                d = 1 if g1 > fees + 1e-4 else 2 if g2 > fees + 1e-4 else 0
                if not d: i += 1; continue
                entry = g1 if d == 1 else g2
                j = i + 1
                while j < len(series) and series[j][0] - t <= 300:
                    # to exit, cross back: cost = the opposite direction's (negative) gap
                    back = series[j][2] if d == 1 else series[j][1]
                    if back >= -1e-4: break
                    j += 1
                j = min(j, len(series) - 1)
                back = series[j][2] if d == 1 else series[j][1]
                trades.append(entry + back - fees)
                i = j + 1
            sa = statistics.median(s[3] for s in series) * 1e4; sb = statistics.median(s[4] for s in series) * 1e4
            p99 = sorted(gaps)[int(0.99 * (len(gaps) - 1))]
            print(f"  {coin:5} {NAME[a] + '/' + NAME[b]:22} {len(series):7} {sa:8.1f} / {sb:6.1f} {statistics.median(gaps) * 1e4:+9.1f} "
                  f"{sum(g > 0 for g in gaps) / len(gaps) * 100:7.1f}% {p99 * 1e4:+7.1f} {fees * 1e4:10.1f} {sum(g > fees for g in gaps) / len(gaps) * 100:9.2f}% "
                  f"{len(trades):10} {(statistics.mean(trades) * 1e4 if trades else 0):+7.1f}")
    print("\n  gap = buy at one venue's ask and sell at the other's bid at the same second (bps of price). Negative = no free money.")


if __name__ == '__main__':
    main()
