"""Hedged stacking: hold staked SOL + an equal short perp through the bear market, recycle short profits into more SOL,
and remove the hedge in thirds as the three reversal stages fire (bottom_signals.py plan B). Then hold unhedged.

Compared with: buy & hold, monthly DCA, and plan B paid from cash earning T-bill rates.

Model (daily closes, $1,000):
- Hedge: 2/3 of capital in staked coin, 1/3 as margin for a short of the same size (short at ~2x leverage).
- Short receives funding when positive, pays when negative. SOL funding: Hyperliquid from May 2023; earlier days use
  Deribit BTC funding as a proxy (no free SOL history for 2022). BTC uses Deribit BTC funding.
- Rebalance when short leverage leaves 1.5x-3x: if the price fell, excess margin buys more coin (the "stacking");
  if it rose, coin is sold to top up margin. 0.10% cost on every move + $1 per transfer.
- Liquidation if short leverage on a daily close exceeds 8x (daily data can miss intraday spikes: optimistic).
- Staking yield 6%/yr on SOL, 0 on BTC. Cash earns the 3-month T-bill rate.
"""
import json, os, collections, statistics, datetime as dt
import bottom_signals as BS
import sim_spread_regime as S

COST, TRANSFER, STAKE = 0.001, 1.0, {'sol': 0.06, 'btc': 0.0}


def hl_funding_daily(coin, start_day):
    out, s = collections.defaultdict(float), start_day * 86400 * 1000
    while True:
        d = S.post({"type": "fundingHistory", "coin": coin, "startTime": s})
        if not d: break
        for x in d: out[x['time'] // 86400000] += float(x['fundingRate'])
        s = d[-1]['time'] + 1
        if len(d) < 500: break
    return out


def stages(sig, days, px_btc, strict=False):
    """Day each stage of plan B first fires (BTC-based signals, as in bottom_signals.py).
    strict: the reclaim must hold 14 days with a rising 200-day average, and it no longer triggers the other stages."""
    fired, above = {}, 0
    for d in days:
        s, prev = sig.get(d), sig.get(d - 1, {})
        if not s: continue
        if 'cap' not in fired and (s['MVRV < 1'] or s['Funding capitulation (< -5%/yr)']): fired['cap'] = d
        if 'infl' not in fired and s['Inflation falling (CPI 6m chg < -1)']: fired['infl'] = d
        if 'reclaim' in fired: continue
        if strict == 'ordered':   # trend stage only counts after capitulation; no stage fills another
            if 'cap' in fired and s['ma200d'] and px_btc[d] > s['ma200d'] and prev.get('_below_days', 0) >= 30:
                fired['reclaim'] = d
        elif not strict:
            if s['ma200d'] and px_btc[d] > s['ma200d'] and prev.get('_below_days', 0) >= 30:
                fired['reclaim'] = d
                for k in ('cap', 'infl'): fired.setdefault(k, d)
        else:
            above = above + 1 if s['ma200d'] and px_btc[d] > s['ma200d'] else 0
            ma_up = s['ma200d'] and sig.get(d - 14, {}).get('ma200d') and s['ma200d'] > sig[d - 14]['ma200d']
            if above >= 14 and ma_up and any(sig.get(d - k, {}).get('_below_days', 0) >= 60 for k in range(14, 60)):
                fired['reclaim'] = d
    return fired


def simulate(asset, px, fund, tbill, start, end, fire, rehedge=None):
    days = [d for d in sorted(px) if start <= d <= end]
    stage_days = sorted(fire.values())
    P0 = px[days[0]]
    # --- hedged stack ---
    coin = 1000 * 2 / 3 / P0 * (1 - COST); short = coin; margin = 1000 / 3; hedge = 1.0; costs = 0; liq = 0; moves = 0
    peak_val, mdd = 1000, 0
    log = []
    for i, d in enumerate(days):
        p = px[d]; pp = px[days[i - 1]] if i else p
        coin *= 1 + STAKE[asset] / 365
        margin += -short * (p - pp) + short * p * fund.get(d, 0)
        for sd in stage_days:
            if d == sd and hedge > 0:
                cut = short / round(hedge * 3); short -= cut; hedge = round(hedge - 1 / 3, 6); margin -= cut * p * COST
                if hedge < 1e-3: hedge = 0.0; short = 0.0
        if rehedge and d in rehedge:   # trend failed / re-confirmed: switch the trend third's hedge on or off
            want = rehedge[d]
            if want and hedge < 1 / 3 + 1e-6 and 'reclaim' in fire and d > fire['reclaim']:
                hedge = round(hedge + 1 / 3, 6); costs += coin * p / 3 * COST
            elif not want and hedge > 1e-6 and 'reclaim' in fire and d > fire['reclaim'] and hedge > (1 - len([x for x in stage_days if x <= d]) / 3) - 1e-6:
                hedge = round(hedge - 1 / 3, 6); costs += coin * p / 3 * COST
                if hedge < 1e-3: hedge = 0.0
        target_short = hedge * coin
        if short > 0:
            lev = short * p / max(margin, 1e-9)
            if lev > 8: liq += 1; margin = 0; short = 0; hedge = 0  # wiped short, keep coin
            elif lev > 3 or lev < 1.5 or abs(short - target_short) > 0.05 * coin:
                # move value so that short = hedge*coin and margin = short*p/2
                total = coin * p + margin
                new_coin_val = total / (1 + hedge / 2)
                delta = new_coin_val - coin * p
                costs += abs(delta) * COST + TRANSFER; moves += 1
                coin += (delta - abs(delta) * COST) / p; margin = total - new_coin_val - TRANSFER
                short = hedge * coin
        elif hedge > 0:   # re-opened hedge: sell coin to fund margin, open the short
            total = coin * p + margin
            new_coin_val = total / (1 + hedge / 2)
            coin = new_coin_val / p * (1 - COST); margin = total - new_coin_val; short = hedge * coin; moves += 1
        else:
            if margin > 1:  # unhedged: spend leftover margin on coin
                coin += margin * (1 - COST) / p; margin = 0
        val = coin * p + margin
        if not stage_days or d <= stage_days[-1]:
            peak_val = max(peak_val, val); mdd = max(mdd, 1 - val / peak_val)
        log.append((d, coin, val))
    hedged = dict(coin=coin, val=log[-1][2], mdd=mdd, liq=liq, moves=moves)
    # --- baselines ---
    hold_coin = 1000 / P0 * (1 - COST)
    dca_days = days[::30][:24]
    dca_coin = sum(1000 / len(dca_days) / px[d] * (1 - COST) for d in dca_days)
    # plan B from cash at T-bill
    cash, bcoin, parts = 1000.0, 0.0, 3
    for d in days:
        cash *= 1 + (tbill.get(d) or 0) / 100 / 365
        bcoin *= 1 + STAKE[asset] / 365
        if d in stage_days and parts > 0:
            n = sum(1 for x in fire.values() if x == d)
            for _ in range(min(n, parts)):
                spend = cash / parts; bcoin += spend * (1 - COST) / px[d]; cash -= spend; parts -= 1
    planb = dict(coin=bcoin + cash / px[days[-1]], val=bcoin * px[days[-1]] + cash)
    pend = px[days[-1]]
    def worst(vals):
        pk, m = 0, 0
        for v in vals: pk = max(pk, v); m = max(m, 1 - v / pk)
        return m
    hold_mdd = worst([hold_coin * px[d] for d in days if d <= (stage_days[-1] if stage_days else days[-1])])
    return dict(days=days, hedged=hedged, hold=dict(coin=hold_coin, val=hold_coin * pend, mdd=hold_mdd),
                dca=dict(coin=dca_coin, val=dca_coin * pend), planb=planb, log=log)


def main():
    days_btc, px_btc, mvrv, hr, fng, st, fund_btc, cpi, fed, m2 = BS.load()
    P, sig = BS.build(days_btc, px_btc, mvrv, hr, fng, st, fund_btc, cpi, fed, m2)
    tb = BS.ffill(BS.fred('DTB3'), sorted(px_btc))
    sol_raw = BS.coinmetrics('sol', 'PriceUSD', start='2020-05-01')['PriceUSD']
    sol = {d: v for d, v in BS.ffill(sol_raw, range(min(sol_raw), max(sol_raw) + 1)).items() if v}
    hl_sol = hl_funding_daily('SOL', BS.day_of('2023-05-01'))
    fund_sol = {d: hl_sol.get(d, fund_btc.get(d, 0)) for d in sol}
    cases = [('BTC 2018 bear', 'btc', px_btc, fund_btc, '2018-01-16', '2018-12-15'),
             ('BTC 2022 bear', 'btc', px_btc, fund_btc, '2022-01-21', '2022-11-21'),
             ('SOL 2022 bear', 'sol', sol, fund_sol, '2021-12-04', '2022-12-29')]
    print("$1,000 from the first day 30% below the peak, to 2 years after the bottom.\n")
    print(f"  {'case':15} {'strategy':34} {'coins at end':>13} {'value at end':>13} {'worst drop':>11}")
    for (name, asset, px, fund, start, bottom), strict in [(c, st) for c in cases for st in (False, 'ordered')]:
        s0, b = BS.day_of(start), BS.day_of(bottom)
        name = name + (' (ordered)' if strict else '')
        fire = stages(sig, [d for d in sorted(px_btc) if s0 <= d <= b + 730], px_btc, strict)
        r = simulate(asset, px, fund, tb, s0, b + 730, fire)
        rr = simulate(asset, px, fund, tb, s0, b + 730, fire, rehedge_schedule(sig, px_btc, s0, b + 730))
        sym = asset.upper()
        print(f"  {name:15} stages fired: " + ', '.join(f"{k} {BS.date(v)} (${px[v]:,.2f})" for k, v in fire.items()))
        print(f"  {'':15} {'hedged stack, unhedge in thirds':34} {r['hedged']['coin']:12.2f}{sym[0]} {r['hedged']['val']:12,.0f}$ {r['hedged']['mdd']*100:10.0f}% while hedged"
              + (f"  ({r['hedged']['liq']} liquidations)" if r['hedged']['liq'] else '') + f"  [{r['hedged']['moves']} rebalances]")
        print(f"  {'':15} {'  + re-hedge if the reclaim fails':34} {rr['hedged']['coin']:12.2f}{sym[0]} {rr['hedged']['val']:12,.0f}$")
        print(f"  {'':15} {'cash at T-bill, buy in thirds':34} {r['planb']['coin']:12.2f}{sym[0]} {r['planb']['val']:12,.0f}$")
        print(f"  {'':15} {'monthly DCA (24 buys)':34} {r['dca']['coin']:12.2f}{sym[0]} {r['dca']['val']:12,.0f}$")
        print(f"  {'':15} {'buy everything on day 1':34} {r['hold']['coin']:12.2f}{sym[0]} {r['hold']['val']:12,.0f}$ {r['hold']['mdd']*100:10.0f}% to the bottom")
        # how the coin count grew while hedged
        pts = [x for x in r['log'] if x[0] in (s0 + 90, s0 + 180, b, min(fire.values()))]
        print(f"  {'':15} hedged coin count along the way: " + ', '.join(f"{BS.date(d)} {c:.2f} (${v:,.0f})" for d, c, v in pts))
        print()
    # today
    start26 = BS.day_of('2025-02-01')
    for strict in (False, 'ordered'):
      fire = stages(sig, [d for d in sorted(px_btc) if d >= start26], px_btc, strict)
      r = simulate('sol', sol, fund_sol, tb, start26, max(sol), fire)
      print(f"  {'ORDERED rule (trend stage needs capitulation first)' if strict else 'original rule'}:")
      report_now(r, fire, sol, start26)
      rr = simulate('sol', sol, fund_sol, tb, start26, max(sol), fire, rehedge_schedule(sig, px_btc, start26, max(sol)))
      print(f"  {'':15} with re-hedge on a failed reclaim: {rr['hedged']['coin']:.2f} SOL worth ${rr['hedged']['val']:,.0f}")


def rehedge_schedule(sig, px_btc, start, end):
    out, below, above, on = {}, 0, 0, False
    for d in range(start, end + 1):
        s = sig.get(d)
        if not s or not s['ma200d']: continue
        below = below + 1 if px_btc[d] < s['ma200d'] else 0
        above = above + 1 if px_btc[d] > s['ma200d'] else 0
        if not on and below >= 14: on = True; out[d] = True
        elif on and above >= 14: on = False; out[d] = False
    return out


def report_now(r, fire, sol, start26):
    print(f"  SOL 2025-26 so far (from {BS.date(start26)}, ${sol[start26]:.0f}, to now ${sol[max(sol)]:.0f}); stages fired: " + (', '.join(f"{k} {BS.date(v)} (${sol[v]:.0f})" for k, v in fire.items()) or 'none'))
    print(f"  {'':15} hedged stack: {r['hedged']['coin']:.2f} SOL worth ${r['hedged']['val']:,.0f}, worst drop {r['hedged']['mdd']*100:.0f}%")
    print(f"  {'':15} bought on day 1: {r['hold']['coin']:.2f} SOL worth ${r['hold']['val']:,.0f}, worst drop {r['hold']['mdd']*100:.0f}%")
    print(f"  {'':15} cash at T-bill + stage buys: {r['planb']['coin']:.2f} SOL-equivalent, ${r['planb']['val']:,.0f}")


if __name__ == '__main__':
    main()
