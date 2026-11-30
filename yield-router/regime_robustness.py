"""Robustness checks for 'short the weakest coins when BTC is below its 50-day average'."""
import sys, collections
import sim_spread_regime as S, regime_test as T, backtest_rotation as R

T.pin_cache_hour()
data = R.load(40); fng = T.fear_greed(); btc = T.btc_daily()
hours = sorted(set.union(*[set(d['c']) for d in data.values()]))
mid = hours[len(hours) // 2]

def slice_data(lo, hi):
    out = {}
    for c, d in data.items():
        out[c] = {k: {t: v for t, v in d[k].items() if lo <= t < hi} for k in ('hl', 'lt', 'g', 'c')}
    return {c: d for c, d in out.items() if len(d['c']) > 24 * 30}

def line(label, r):
    print(f"  {label:46} {r['per_day']:+6.2f} {r['final']:7.0f} {r['mdd']*100:6.0f}% {r['worst']:+7.1f} {r['stops']:5}")

print(f"  {'variant (1x unless noted)':46} {'$/day':>6} {'end $':>7} {'maxDD':>7} {'worst':>7} {'stops':>5}")
base = dict(K=3, lev=1.0, stop=0.15, signal='trend', look_d=14)
line('baseline: 3 weakest, 14d, 15% stop', T.part_b(data, fng, btc, **base))
print('  -- halves of the period')
line('first half only', T.part_b(slice_data(hours[0], mid), fng, btc, **base))
line('second half only', T.part_b(slice_data(mid - 15 * 86400, hours[-1] + 1), fng, btc, **base))
print('  -- settings')
for K in (1, 5):
    line(f'{K} weakest', T.part_b(data, fng, btc, **{**base, 'K': K}))
for lb in (7, 21, 30):
    line(f'{lb}-day weakness lookback', T.part_b(data, fng, btc, **{**base, 'look_d': lb}))
for st in (0.08, 0.25):
    line(f'{int(st*100)}% stop', T.part_b(data, fng, btc, **{**base, 'stop': st}))
print('  -- costs')
line('fees+slippage 0.10% per trade (2x base)', T.part_b(data, fng, btc, **base, fee=0.0010))
print('  -- random coins instead of weakest (same BTC-trend signal)')
for s in range(5):
    line(f'random 3 coins, seed {s}', T.part_b(data, fng, btc, **base, pick='random', seed=s))
print('  -- just short BTC 1x when the trend signal is on')
line('BTC only', T.part_b({'BTC': data['BTC']} if 'BTC' in data else data, fng, btc, **{**base, 'K': 1}))
