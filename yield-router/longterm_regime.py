"""Should the long-term hedge adapt to the market instead of staying 100% hedged until the reversal stages fire?

Same model as hedged_stack.py (daily closes, $1,000, 2/3 staked coin + 1/3 margin for the short, rebalance into more
coin when the short pays, unhedge in thirds as the ordered reversal stages fire). The stage rule sets the MAXIMUM hedge;
each variant then scales it by a market reading known on that day (no look-ahead: yesterday's close and averages):

  stages only (live)    hedge = stage hedge (100% -> 67% -> 33% -> 0)
  trend 50d             full hedge below the 50-day average, half hedge above it
  trend 50d, 2-sided    full below, none above (most aggressive)
  trend 20/50           full when the 20d avg is under the 50d avg, half otherwise
  funding-aware         half hedge on days the short pays funding (funding < 0 over the last 7 days)
  trend 50d + funding   half above the 50d avg OR when the short pays; full otherwise
  deep-drawdown taper   hedge falls as the coin drops below its 365-day high: full above -50%, 2/3 to -70%, 1/3 below

Scored on coins held at the end (the goal is to stack) and value; worst drop while hedged. Cases: BTC 2018 bear,
BTC 2022 bear, SOL 2022 bear (to 2 years after the bottom), and SOL from Feb 2025 to now.
"""
import bottom_signals as BS
import hedged_stack as H

COST, TRANSFER = H.COST, H.TRANSFER


def regime(px, d, kind, fund):
    """Multiplier on the stage hedge for day d, using data up to d-1."""
    def ma(n):
        xs = [px.get(d - k) for k in range(1, n + 1)]; xs = [x for x in xs if x]
        return sum(xs) / len(xs) if xs else None
    p = px.get(d - 1)
    if not p or kind == 'stages': return 1.0
    f7 = sum(fund.get(d - k, 0) for k in range(1, 8))
    if kind == 'trend50': return 0.5 if p > (ma(50) or p * 2) else 1.0
    if kind == 'trend50_2s': return 0.0 if p > (ma(50) or p * 2) else 1.0
    if kind == 'trend20_50': return 0.5 if (ma(20) or 0) > (ma(50) or 1e18) else 1.0
    if kind == 'funding': return 0.5 if f7 < 0 else 1.0
    if kind == 'trend_funding': return 0.5 if (p > (ma(50) or p * 2) or f7 < 0) else 1.0
    if kind == 'taper':
        hi = max(px.get(d - k, 0) for k in range(1, 366))
        dd = 1 - p / hi if hi else 0
        return 1.0 if dd < 0.5 else 2 / 3 if dd < 0.7 else 1 / 3
    return 1.0


def simulate(asset, px, fund, start, end, fire, kind):
    days = [d for d in sorted(px) if start <= d <= end]
    stage_days = sorted(fire.values()); P0 = px[days[0]]
    coin = 1000 * 2 / 3 / P0 * (1 - COST); margin = 1000 / 3; short = coin; stage_h = 1.0
    liq = moves = 0; peak, mdd = 1000, 0
    for i, d in enumerate(days):
        p = px[d]; pp = px[days[i - 1]] if i else p
        coin *= 1 + H.STAKE[asset] / 365
        margin += -short * (p - pp) + short * p * fund.get(d, 0)
        stage_h = max(0.0, 1 - sum(1 for x in stage_days if x <= d) / 3)
        hedge = round(stage_h * regime(px, d, kind, fund), 6)
        if short > 0 and short * p / max(margin, 1e-9) > 8:
            liq += 1; margin = 0; short = 0
        total = coin * p + margin
        target = hedge * coin
        lev = short * p / margin if short > 0 and margin > 0 else 0
        if hedge > 0 and (lev > 3 or lev < 1.5 or abs(short - target) > 0.05 * coin):
            nv = total / (1 + hedge / 2); delta = nv - coin * p
            coin += (delta - abs(delta) * COST) / p; margin = total - nv - TRANSFER; short = hedge * coin; moves += 1
        elif hedge == 0 and (margin > 1 or short > 0):
            coin += max(0, margin) * (1 - COST) / p; margin = 0; short = 0; moves += 1
        val = coin * p + margin
        if not stage_days or d <= stage_days[-1]: peak = max(peak, val); mdd = max(mdd, 1 - val / peak)
    return dict(coin=coin + margin / px[days[-1]], val=coin * px[days[-1]] + margin, mdd=mdd, liq=liq, moves=moves)


KINDS = {'stages only (live)': 'stages', 'trend 50d (half hedge above)': 'trend50', 'trend 50d, 2-sided': 'trend50_2s',
         'trend 20/50': 'trend20_50', 'funding-aware': 'funding', 'trend 50d + funding': 'trend_funding', 'deep-drawdown taper': 'taper'}


def main():
    days_btc, px_btc, mvrv, hr, fng, st, fund_btc, cpi, fed, m2 = BS.load()
    P, sig = BS.build(days_btc, px_btc, mvrv, hr, fng, st, fund_btc, cpi, fed, m2)
    sol_raw = BS.coinmetrics('sol', 'PriceUSD', start='2020-05-01')['PriceUSD']
    sol = {d: v for d, v in BS.ffill(sol_raw, range(min(sol_raw), max(sol_raw) + 1)).items() if v}
    hl_sol = H.hl_funding_daily('SOL', BS.day_of('2023-05-01'))
    fund_sol = {d: hl_sol.get(d, fund_btc.get(d, 0)) for d in sol}
    cases = [('BTC 2018 bear', 'btc', px_btc, fund_btc, '2018-01-16', BS.day_of('2018-12-15') + 730),
             ('BTC 2022 bear', 'btc', px_btc, fund_btc, '2022-01-21', BS.day_of('2022-11-21') + 730),
             ('SOL 2022 bear', 'sol', sol, fund_sol, '2021-12-04', BS.day_of('2022-12-29') + 730),
             ('SOL 2025-26 now', 'sol', sol, fund_sol, '2025-02-01', max(sol))]
    score = {k: [] for k in KINDS}
    for name, asset, px, fund, start, end in cases:
        s0 = BS.day_of(start)
        fire = H.stages(sig, [d for d in sorted(px_btc) if s0 <= d <= end], px_btc, 'ordered')
        print(f"{name}: stages " + (', '.join(f"{k} {BS.date(v)}" for k, v in fire.items()) or 'none yet'))
        base = None
        for label, kind in KINDS.items():
            r = simulate(asset, px, fund, s0, end, fire, kind)
            base = base or r
            score[label].append(r['coin'] / base['coin'] - 1)
            print(f"   {label:30} {r['coin']:10.3f} {asset.upper()}  ${r['val']:9,.0f}  worst drop {r['mdd'] * 100:4.0f}%  "
                  f"{r['moves']:4} moves{f'  {r[chr(108)+chr(105)+chr(113)]} liquidations' if r['liq'] else ''}  ({(r['coin'] / base['coin'] - 1) * 100:+.1f}% coins vs live)")
        print()
    print("Coins at the end vs the live rule, per case (a keeper must not lose badly in any case):")
    for k, v in score.items():
        print(f"   {k:30} " + '  '.join(f"{x * 100:+6.1f}%" for x in v) + f"   worst {min(v) * 100:+6.1f}%")


if __name__ == '__main__':
    main()
