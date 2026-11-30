"""Compare exit rules for the $1,000 runner trader (same signals and sizing as runner_portfolio.py), scored on the
first and second half of the data separately so a rule that only fits one stretch shows up."""
import collections, runner_targets as RT, runner_portfolio as RP

COST = 0.003
EXITS = {
    'all at +25%, stop -15%':            dict(t1=0.25, frac=1.0, t2=None, trail=None, stop=-0.15),
    'half +25%, rest +50% (stop->entry)': dict(t1=0.25, frac=0.5, t2=0.50, trail=None, stop=-0.15),
    'half +25%, rest trails 15% off top': dict(t1=0.25, frac=0.5, t2=None, trail=0.15, stop=-0.15),
    'all at +15%, stop -15%':            dict(t1=0.15, frac=1.0, t2=None, trail=None, stop=-0.15),
    'all at +40%, stop -20%':            dict(t1=0.40, frac=1.0, t2=None, trail=None, stop=-0.20),
}


def sim(data, sig, lo_h, hi_h, slots, X):
    cash, banked, open_, trades = 1000.0, 0.0, [], []
    by = collections.defaultdict(list)
    for i, c in sig:
        if lo_h <= i < hi_h: by[i].append(c)
    for h in range(lo_h, hi_h):
        for p in list(open_):
            o, hi, lo, cl, v = data[p['c']][h]
            p['top'] = max(p['top'], hi)
            if p['half']:
                stop = p['top'] * (1 - X['trail']) if X['trail'] else p['entry']
            else:
                stop = p['entry'] * (1 + X['stop'])
            done = None
            if lo <= stop: done = stop
            elif not p['half'] and hi >= p['entry'] * (1 + X['t1']):
                sell = p['usd'] * X['frac']; px = p['entry'] * (1 + X['t1'])
                p['realized'] += sell * X['t1'] - sell * COST * 2; cash += sell; p['usd'] -= sell; p['half'] = True
                if p['usd'] < 1e-6: done = px
            elif p['half'] and X['t2'] and hi >= p['entry'] * (1 + X['t2']): done = p['entry'] * (1 + X['t2'])
            if done is None and h - p['i0'] >= 72: done = cl
            if done is not None:
                pnl = p['realized'] + p['usd'] * (done / p['entry'] - 1) - p['usd'] * COST * 2
                cash += p['usd']
                if pnl > 0: banked += pnl
                else: cash += pnl
                trades.append(pnl); open_.remove(p)
        for c in by.get(h, []):
            if len(open_) >= slots or any(p['c'] == c for p in open_): continue
            size = min(1000.0 / slots, cash)
            if size < 10: continue
            cash -= size; e = data[c][h][0]
            open_.append(dict(c=c, i0=h, entry=e, usd=size, half=False, realized=0.0, top=e))
    for p in open_:
        cl = data[p['c']][hi_h - 1][3]; trades.append(p['realized'] + p['usd'] * (cl / p['entry'] - 1) - p['usd'] * COST * 2)
    return sum(trades), len(trades)


if __name__ == '__main__':
    data, sig, n = RP.events(); mid = n // 2
    print(f"$1,000, profits banked, 3-day max hold. P&L in each half of the {n // 24} days (~{mid // 24} days each).\n")
    print(f"  {'exit rule':36} " + ' '.join(f'{f"{s} slots: 1st / 2nd half":>28}' for s in (5, 10)))
    for name, X in EXITS.items():
        cells = []
        for s in (5, 10):
            a, na = sim(data, sig, 0, mid, s, X); b, nb = sim(data, sig, mid, n, s, X)
            cells.append(f"{a:+8.0f} ({na:3}) / {b:+6.0f} ({nb:3})")
        print(f"  {name:36} " + ' '.join(f'{c:>28}' for c in cells))
    print("\n  (number of trades in brackets)")
