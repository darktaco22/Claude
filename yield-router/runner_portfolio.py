"""$1,000 paper test of the short-term runner trader on ~200 days of hourly data (16 memecoin perps on Hyperliquid).

Entry signal (stand-in for 'trending with strong buying'; no free history of organic flow or social attention exists):
24h return +5% to +50%, last hour up, 24h volume >= 2x the coin's average day over the prior week. Max one entry per
coin per 24h. Enter at the next hour's open.
Exits (same as the live runner book): -15% stop; sell half at +25% and move the stop to entry; rest at +50%; 72h max.
Hourly highs/lows; if a stop and a target are both inside one hour, the stop is assumed first. Costs 0.3% per side.
Sizing: $1,000 split into N equal slots (N = 1, 3, 5, 8, 10). 'bank' = profits go to USDC and only the original
stake is re-used (the live book's rule); 'compound' = slot size grows/shrinks with the account.
"""
import statistics, collections, time
import runner_targets as RT

COST = 0.003


def events():
    data = {c: RT.hourly(c) for c in RT.COINS}; data = {c: v for c, v in data.items() if len(v) > 24 * 30}
    n = min(len(v) for v in data.values())
    data = {c: v[-n:] for c, v in data.items()}            # align the last n hours across coins
    sig = sorted((i, c) for c, C in data.items() for i in RT.signals(C))
    return data, sig, n


def run(data, sig, n, slots, mode):
    cash, banked, open_ = 1000.0, 0.0, []     # open_: dict(c, i0, entry, usd, half, realized)
    trades, curve = [], []
    by_hour = collections.defaultdict(list)
    for i, c in sig: by_hour[i].append(c)
    for h in range(n):
        # exits
        for p in list(open_):
            o, hi, lo, cl, v = data[p['c']][h]
            if h < p['i0']: continue
            stop = p['entry'] * (1.0 if p['half'] else 0.85)
            done = None
            if lo <= stop:
                done = stop
            else:
                if not p['half'] and hi >= p['entry'] * 1.25:
                    half = p['usd'] / 2; px = p['entry'] * 1.25
                    p['realized'] += half * (px / p['entry'] - 1) - half * COST * 2
                    cash += half + max(0, 0) ; p['usd'] -= half; p['half'] = True
                    if hi >= p['entry'] * 1.5: done = p['entry'] * 1.5
                elif p['half'] and hi >= p['entry'] * 1.5:
                    done = p['entry'] * 1.5
                if done is None and h - p['i0'] >= 72: done = cl
            if done is not None:
                pnl_rest = p['usd'] * (done / p['entry'] - 1) - p['usd'] * COST * 2
                pnl = p['realized'] + pnl_rest
                cash += p['usd']; total_pnl = pnl
                if mode == 'bank':
                    if total_pnl > 0: banked += total_pnl
                    else: cash += total_pnl
                else:
                    cash += total_pnl
                trades.append(dict(c=p['c'], pnl=total_pnl, stake=p['stake'], half=p['half'], hours=h - p['i0']))
                open_.remove(p)
        # entries
        for c in by_hour.get(h, []):
            if len(open_) >= slots or any(p['c'] == c for p in open_): continue
            size = (1000.0 / slots) if mode == 'bank' else (cash + sum(p['usd'] for p in open_)) / slots
            size = min(size, cash)
            if size < 10: continue
            cash -= size
            open_.append(dict(c=c, i0=h, entry=data[c][h][0], usd=size, stake=size, half=False, realized=0.0))
        val = cash + banked + sum(p['usd'] * data[p['c']][h][3] / p['entry'] + p['realized'] for p in open_)
        curve.append(val)
    # close anything still open at the last close
    for p in open_:
        cl = data[p['c']][n - 1][3]; pnl = p['realized'] + p['usd'] * (cl / p['entry'] - 1) - p['usd'] * COST * 2
        trades.append(dict(c=p['c'], pnl=pnl, stake=p['stake'], half=p['half'], hours=n - 1 - p['i0']))
    final = curve[-1]
    pk, mdd = 0, 0
    for v in curve: pk = max(pk, v); mdd = max(mdd, 1 - v / pk)
    return dict(final=final, banked=banked, trades=trades, mdd=mdd, curve=curve)


def main():
    data, sig, n = events()
    days = n / 24
    print(f"{len(data)} memecoin perps, {days:.0f} days of hourly data ({time.strftime('%Y-%m-%d', time.gmtime(time.time() - n * 3600))} to now), "
          f"{len(sig)} trending signals.\n")
    print(f"  {'split':>5} {'mode':9} {'end $':>8} {'$/day':>6} {'max drop':>9} {'trades':>6} {'won':>5} {'+25% hits':>9} {'best':>8} {'worst':>8} {'banked':>8}")
    best = None
    for slots in (1, 3, 5, 8, 10):
        for mode in ('bank', 'compound'):
            r = run(data, sig, n, slots, mode); tr = r['trades']
            won = sum(t['pnl'] > 0 for t in tr); hits = sum(t['half'] for t in tr)
            print(f"  {slots:5} {mode:9} {r['final']:8,.0f} {(r['final'] - 1000) / days:+6.2f} {r['mdd'] * 100:8.0f}% {len(tr):6} {won / max(1, len(tr)) * 100:4.0f}% "
                  f"{hits:9} {max(t['pnl'] for t in tr):+8.0f} {min(t['pnl'] for t in tr):+8.0f} {r['banked']:8,.0f}")
            if slots == 5 and mode == 'bank': best = r
    # month by month for the live book's setup (5 slots, bank profits)
    print("\n  Month by month, 5 slots of $200, profits banked (the live book's setup):")
    tr = best['trades']; c = best['curve']
    for m in range(0, n, 24 * 30):
        e = min(n - 1, m + 24 * 30 - 1)
        print(f"   days {m // 24:3}-{e // 24:3}: account ${c[m]:,.0f} -> ${c[e]:,.0f} ({c[e] - c[m]:+,.0f})")
    by_coin = collections.defaultdict(float)
    for t in tr: by_coin[t['c']] += t['pnl']
    print("  P&L by coin: " + ', '.join(f"{k} {v:+.0f}" for k, v in sorted(by_coin.items(), key=lambda x: -x[1])))


if __name__ == '__main__':
    main()
