"""Do surges in new Meteora DLMM pools come before SOL price rises?

Pool list from scan_meteora_pools.py (creation time of every DLMM pool). SOL daily price from CoinMetrics.
Signal: new pools per day vs its trailing 30-day average (surge = ratio). Forward SOL return over 3, 7, 14 days.
Checks both halves of the history separately.
"""
import json, os, glob, collections, statistics, datetime as dt
import bottom_signals as B

HERE = os.path.dirname(os.path.abspath(__file__))
pools = [p for f in glob.glob(os.path.join(HERE, 'data', 'meteora', 'p*.json')) for p in json.load(open(f))]
per_day = collections.Counter(int(p['c']) // 1000 // 86400 for p in pools if p.get('c'))
sol_q = collections.Counter(int(p['c']) // 1000 // 86400 for p in pools if p.get('c') and 'SOL' in (p['x'], p['y']))
px = B.coinmetrics('sol', 'PriceUSD', start='2023-01-01')['PriceUSD']
days = sorted(d for d in per_day if d in px)
print(f"{len(pools):,} pools, {B.date(days[0])} -> {B.date(days[-1])}; busiest day {B.date(max(per_day, key=per_day.get))} ({max(per_day.values()):,} pools)")
monthly = collections.defaultdict(int)
for d, n in per_day.items(): monthly[B.date(d)[:7]] += n
print('new pools per month: ' + ' '.join(f"{k[2:]}:{v/1000:.1f}k" for k, v in sorted(monthly.items())[-24:]))

rows = []
for i, d in enumerate(days):
    if i < 30: continue
    base = statistics.mean(per_day[days[j]] for j in range(i - 30, i)) or 1
    ratio = per_day[d] / base
    f = {h: (px[d + h] / px[d] - 1) if d + h in px else None for h in (3, 7, 14)}
    rows.append((d, ratio, f, px[d] / px[days[i - 7]] - 1))
def report(sub, label):
    print(f"\n  {label}: {len(sub)} days")
    print(f"  {'pool-creation surge':28} {'days':>5} {'SOL +3d':>8} {'+7d':>7} {'+14d':>7} {'% of 7d windows up':>19}")
    for lo, hi, name in ((0, 0.8, 'quiet (<0.8x avg)'), (0.8, 1.25, 'normal'), (1.25, 2, 'busy (1.25-2x)'), (2, 99, 'surge (>2x avg)')):
        s = [r for r in sub if lo <= r[1] < hi]
        if not s: continue
        m = lambda h: statistics.mean([r[2][h] for r in s if r[2][h] is not None]) * 100
        up = sum(1 for r in s if r[2][7] and r[2][7] > 0) / max(1, sum(1 for r in s if r[2][7] is not None)) * 100
        print(f"  {name:28} {len(s):5} {m(3):+7.1f}% {m(7):+6.1f}% {m(14):+6.1f}% {up:18.0f}%")
    # surge + price already rising (momentum) as a stand-in for "bullish news"
    s = [r for r in sub if r[1] >= 1.25 and r[3] > 0.05]
    if s:
        m = lambda h: statistics.mean([r[2][h] for r in s if r[2][h] is not None]) * 100
        print(f"  {'busy + SOL up >5% in 7d':28} {len(s):5} {m(3):+7.1f}% {m(7):+6.1f}% {m(14):+6.1f}%")
    allm = statistics.mean([r[2][7] for r in sub if r[2][7] is not None]) * 100
    print(f"  {'(all days, baseline)':28} {len(sub):5} {'':8} {allm:+6.1f}%")
half = len(rows) // 2
report(rows, 'Whole history'); report(rows[:half], 'First half'); report(rows[half:], 'Second half')
