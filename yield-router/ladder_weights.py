"""How should the long-term book's reserve (40% of each $1,000 book, earning lending interest) be spent?

Live rule: each support level buys 10% of the book; each reversal stage buys 1/3 of what's left above a 5% floor.
Support levels sit in bands below the book's starting price; this test uses each band's middle (-12.5%, -30%, -52.5%)
since the live levels are the strongest support inside those same bands. Daily closes, 0.1% cost, cash earns 5%/yr.
Scored on coins owned at the end by the reserve part (coins bought + leftover cash converted at the end price).
"""
import bottom_signals as BS, hedged_stack as H

LEVELS = (0.125, 0.30, 0.525)
SCHEMES = {'live: 10 / 10 / 10 % of book': (0.10, 0.10, 0.10),
           'heavier deep: 5 / 10 / 20': (0.05, 0.10, 0.20),
           'heavier near: 15 / 10 / 5': (0.15, 0.10, 0.05),
           'deep only: 0 / 10 / 25': (0.0, 0.10, 0.25),
           'no ladder, stages only': (0.0, 0.0, 0.0),
           'all three at 13%': (0.13, 0.13, 0.13)}


def run(px, start, end, fire, weights, rate=0.05):
    days = [d for d in sorted(px) if start <= d <= end]; p0 = px[days[0]]
    cash, coin, filled, book = 400.0, 0.0, set(), 1000.0
    stage_days = sorted(fire.values()); fired = 0
    for d in days:
        p = px[d]; cash *= 1 + rate / 365
        for i, lv in enumerate(LEVELS):
            if i not in filled and p <= p0 * (1 - lv):
                filled.add(i); usd = min(book * weights[i], cash - 50)
                if usd > 1: coin += usd * 0.999 / p; cash -= usd
        for sd in stage_days:
            if d == sd:
                fired += 1; spend = max(0.0, (cash - 50) / max(1, 4 - fired))
                coin += spend * 0.999 / p; cash -= spend
    pe = px[days[-1]]
    return coin + cash / pe, coin * pe + cash


def main():
    days_btc, px_btc, mvrv, hr, fng, st, fund_btc, cpi, fed, m2 = BS.load()
    P, sig = BS.build(days_btc, px_btc, mvrv, hr, fng, st, fund_btc, cpi, fed, m2)
    sol_raw = BS.coinmetrics('sol', 'PriceUSD', start='2020-05-01')['PriceUSD']
    sol = {d: v for d, v in BS.ffill(sol_raw, range(min(sol_raw), max(sol_raw) + 1)).items() if v}
    cases = [('BTC 2018 bear', px_btc, '2018-01-16', BS.day_of('2018-12-15') + 730),
             ('BTC 2022 bear', px_btc, '2022-01-21', BS.day_of('2022-11-21') + 730),
             ('SOL 2022 bear', sol, '2021-12-04', BS.day_of('2022-12-29') + 730),
             ('SOL 2022 (start at top)', sol, '2021-11-06', BS.day_of('2022-12-29') + 730),
             ('SOL 2025-26 now', sol, '2025-02-01', max(sol))]
    rel = {k: [] for k in SCHEMES}
    for name, px, start, end in cases:
        s0 = BS.day_of(start)
        fire = H.stages(sig, [d for d in sorted(px_btc) if s0 <= d <= end], px_btc, 'ordered')
        base = None; print(name)
        for k, w in SCHEMES.items():
            c, v = run(px, s0, end, fire, w); base = base or c; rel[k].append(c / base - 1)
            print(f"   {k:30} coins {c:10.4f}  value ${v:8,.0f}  ({(c / base - 1) * 100:+.1f}% vs live)")
    print("\nCoins vs live rule per case:")
    for k, v in rel.items(): print(f"   {k:30} " + ' '.join(f"{x * 100:+6.1f}%" for x in v) + f"   worst {min(v) * 100:+.1f}%")


if __name__ == '__main__':
    main()
