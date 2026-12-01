"""Stop-loss / take-profit sweet spot for the short-term runner book.

Same data, signals, sizing and costs as runner_exits.py (16 memecoin perps, ~208 days of hourly candles, 10 slots of
$100, profits banked; if a stop and a target fall inside one hour the stop is assumed first). Every combination of
stop, first target, share sold at the first target, and what happens to the rest (second target or trailing stop) is
scored on three separate periods. A setting is only worth adopting if it does well in all three, so the table ranks by
the WORST period, not the total. Neighbours of the winner are shown too: a good setting sits on a plateau, not a spike.

  python3 exit_grid.py            all trending signals
  python3 exit_grid.py hot        only signals the live book would take (SOL above 20d avg, >= 4 others trending)
"""
import sys, itertools, collections
import runner_portfolio as RP, runner_targets as RT

COST = 0.003


def sim(data, sig, lo_h, hi_h, X, slots=10):
    cash, open_, trades = 1000.0, [], []
    by = collections.defaultdict(list)
    for i, c in sig:
        if lo_h <= i < hi_h: by[i].append(c)
    for h in range(lo_h, hi_h):
        for p in list(open_):
            o, hi, lo, cl, v = data[p['c']][h]
            p['top'] = max(p['top'], hi)
            if p['half']:
                stop = max(p['entry'] * (1 + X['be']), p['top'] * (1 - X['trail'])) if X['trail'] else p['entry'] * (1 + X['be'])
            else:
                stop = p['entry'] * (1 + X['stop'])
            done = None
            if lo <= stop: done = min(stop, o)            # gap through the stop fills at the open
            elif not p['half'] and hi >= p['entry'] * (1 + X['t1']):
                sell = p['usd'] * X['frac']
                p['realized'] += sell * X['t1'] - sell * COST * 2; p['usd'] -= sell; p['half'] = True
                if p['usd'] < 1e-6: done = p['entry']
            elif p['half'] and X['t2'] and hi >= p['entry'] * (1 + X['t2']): done = p['entry'] * (1 + X['t2'])
            if done is None and h - p['i0'] >= X['max_h']: done = cl
            if done is not None:
                trades.append(p['realized'] + p['usd'] * (done / p['entry'] - 1) - p['usd'] * COST * 2); open_.remove(p)
        for c in by.get(h, []):
            if len(open_) >= slots or any(p['c'] == c for p in open_): continue
            e = data[c][h][0]
            open_.append(dict(c=c, i0=h, entry=e, usd=1000.0 / slots, half=False, realized=0.0, top=e))
    for p in open_:
        cl = data[p['c']][hi_h - 1][3]; trades.append(p['realized'] + p['usd'] * (cl / p['entry'] - 1) - p['usd'] * COST * 2)
    return sum(trades), len(trades)


def grid():
    for stop, t1, frac, rest, max_h in itertools.product(
            (-0.08, -0.10, -0.12, -0.15, -0.20, -0.25, -0.30, -0.50),
            (0.10, 0.15, 0.20, 0.25, 0.35, 0.50),
            (0.5, 1.0),
            (('t2', 0.5), ('t2', 0.75), ('t2', 1.0), ('trail', 0.10), ('trail', 0.15), ('trail', 0.25)),
            (24, 72)):
        if frac == 1.0 and rest != ('t2', 0.5): continue           # nothing left to manage
        if rest[0] == 't2' and rest[1] <= t1: continue
        X = dict(stop=stop, t1=t1, frac=frac, t2=rest[1] if rest[0] == 't2' else None,
                 trail=rest[1] if rest[0] == 'trail' else None, be=0.0, max_h=max_h)
        name = (f"stop {stop * 100:+.0f}%, " + (f"all at +{t1 * 100:.0f}%" if frac == 1 else
                f"half +{t1 * 100:.0f}%, rest " + (f"+{rest[1] * 100:.0f}%" if rest[0] == 't2' else f"trail {rest[1] * 100:.0f}%")) + f", {max_h}h")
        yield name, X


def hot_filter(data, sig, n):
    sol = RT.hourly('SOL')[-n:]
    ma = [None] * n
    for i in range(480, n): ma[i] = sum(x[3] for x in sol[i - 480:i]) / 480
    out = []
    for i, c in sig:
        others = {cc for j, cc in sig if i - 48 <= j < i and cc != c}
        if len(others) >= 4 and ma[i - 1] is not None and sol[i - 1][3] > ma[i - 1]: out.append((i, c))
    return out


def main():
    data, sig, n = RP.events()
    if 'hot' in sys.argv: sig = hot_filter(data, sig, n)
    cuts = [0, n // 3, 2 * n // 3, n]
    rows = []
    for name, X in grid():
        res = [sim(data, sig, cuts[k], cuts[k + 1], X) for k in range(3)]
        p = [r[0] for r in res]
        rows.append((min(p), sum(p), p, sum(r[1] for r in res), name, X))
    rows.sort(key=lambda r: (-r[0], -r[1]))
    days = (n // 3) // 24
    print(f"{len(sig)} signals, {n // 24} days split into 3 periods of ~{days} days. $1,000, 10 x $100, profits banked.\n")
    print(f"  {'rule':46} {'worst':>7} {'total':>7}  periods                 trades")
    for r in rows[:15]:
        print(f"  {r[4]:46} {r[0]:+7.0f} {r[1]:+7.0f}  {' '.join(f'{x:+6.0f}' for x in r[2])}   {r[3]:5}")
    cur = next(r for r in rows if r[4] == 'stop -15%, half +25%, rest +50%, 72h')
    print(f"\n  current live rule: {cur[4]}: worst {cur[0]:+.0f}, total {cur[1]:+.0f} ({' '.join(f'{x:+.0f}' for x in cur[2])}), rank {rows.index(cur) + 1}/{len(rows)}")
    # stop alone and first target alone (best over the other settings), to see the shape of the curve
    for key, fmt in (('stop', 'stop {:+.0f}%'), ('t1', 'first target +{:.0f}%')):
        best = collections.defaultdict(lambda: None)
        for r in rows:
            k = r[5][key]
            if best[k] is None: best[k] = r
        print(f"\n  best by {key}:")
        for k in sorted(best): print(f"    {fmt.format(k * 100):22} worst {best[k][0]:+6.0f}  total {best[k][1]:+6.0f}   ({best[k][4]})")


if __name__ == '__main__':
    main()
