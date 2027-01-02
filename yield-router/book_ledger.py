"""Book ledger (owner 12-10: "use everything ... to ensure highest profitability every single day"): the value of EVERY paper
book, hour by hour, since the system started on 11-30, rebuilt from the git history of the hourly tracker's state (every
'paper tracker: hourly update' commit) and the live files committed with it, then kept up to date by the hourly tracker.

Books: the long-term coin books (real size, deposits taken out), the short-term trader (real size, from its hourly backup,
deposits taken out), carry book, every carry experiment, SOL allocator, operator (all), operator 5-min farm, fast farm, both
wallets, runner book, pump shorts, bad-news shorts and each attention-LP book.

From it (tracker_data/book_ledger.md):
- per book per day: P&L, green or red, the day's best point and how much of it was given back by the close;
- green-day rate, total, worst day, and the give-back a profit lock would have saved;
- whole-account days (real books together, net of deposits).
Run: python3 book_ledger.py backfill   (rebuild from git; ~1 min)
     python3 book_ledger.py            (report from the stored ledger)
"""
import json, os, sys, time, gzip, subprocess, collections, statistics

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'tracker_data')
LEDGER = os.path.join(OUT, 'book_ledger.jsonl'); REPORT = os.path.join(OUT, 'book_ledger.md')
REAL = ('coin books (real)', 'short-term trader (real)')     # the owner's money; the rest are $1,000 research books


def _f(x):
    return x if isinstance(x, (int, float)) and x == x else None


def book_values(st, opa=None, ff=None, lp=None):
    """{book: value}, {book: deposited so far} for one hour. Every reader is defensive: books came and went over the weeks."""
    V, D = {}, {}
    P = st.get('plan') or {}
    tot = (P.get('_view') or {}).get('total')
    F = st.get('flow') or {}
    if _f(tot) and P.get('reset_tag'):
        # money put in from outside the books' own trading: weekly deposits, the $100 STONK book (owner 12-02) and the runner
        # book's banked profit fed into the coin books (flow_book: F['fed'])
        V['coin books (real)'] = tot
        D['coin books (real)'] = (P.get('deposited', 0) or 0) + (100.0 if 'STONK' in (P.get('books') or {}) else 0) + (F.get('fed', 0) or 0) - (P.get('withdrawn', 0) or 0)   # owner 12-22: back to $1,000 by a recorded withdrawal
    cb = st.get('carry_book') or {}
    if _f(cb.get('val')): V['carry book'] = cb['val']
    for k, B in (st.get('carry_variants') or {}).items():
        if isinstance(B, dict) and _f(B.get('val')): V[f'exp {k}'] = B['val']
    if _f((st.get('trend_book') or {}).get('val')): V['trend book'] = st['trend_book']['val']   # owner 12-23
    for n, B in (st.get('labs') or {}).items():                                              # owner 12-28: lab books, $1,000 each
        if isinstance(B, dict) and _f(B.get('val')): V[f'lab {n}'] = B['val']
    if _f((st.get('carry2_book') or {}).get('val')): V['lab funding income'] = st['carry2_book']['val']
    if _f((st.get('allocator') or {}).get('val')): V['SOL allocator'] = st['allocator']['val']
    for k, B in ((st.get('playbook') or {}).get('books') or {}).items():
        if isinstance(B, dict) and _f(B.get('val')): V[f'playbook {k}'] = B['val']
    O = st.get('lt_operator')
    if O:
        try:
            import longterm_operator as LO
            keep = LO.fast_att; LO.fast_att = lambda: opa
            try: V['operator (all)'] = LO.value(O)
            finally: LO.fast_att = keep
        except Exception: pass
    if opa and _f(opa.get('val')): V['operator 5-min farm'] = opa['val']
    if ff and _f(ff.get('val')): V['fast farm (research)'] = ff['val']
    av = {'carry book': V.get('carry book'), 'spread3': V.get('exp spread3'), 'fast_switch': V.get('exp fast_switch'),
          'unhedged': V.get('exp unhedged'), 'trend_lp': V.get('exp trend_lp'), 'SOL allocator': V.get('SOL allocator'),
          'fast farm': V.get('fast farm (research)'), 'operator 5m': V.get('operator 5-min farm')}
    for w in ('wallet', 'wallet_signals', 'wallet_weekly', 'vault'):
        W = st.get(w)
        if isinstance(W, dict) and 'units' in W:
            V[w] = W.get('lend', 0) + W.get('banked', 0) + W.get('cash', 0) + sum(
                u * (av.get(a) or (W.get('snap') or {}).get(a, 0)) for a, u in W['units'].items())
    if _f(F.get('working')):
        V['runner book'] = F['working'] + F.get('banked', 0) + ((F.get('_view') or {}).get('pos_val') or 0)
        D['runner book'] = -(F.get('fed', 0) or 0)            # what it handed to the coin books is not a loss
    B = st.get('pump_short')
    if B:
        try: V['pump shorts'] = B['cash'] + B.get('banked', 0) + sum(p['usd'] + p['usd'] * (1 - p['last'] / p['entry']) + p.get('funding', 0) for p in B['positions'].values())
        except Exception: pass
    N = st.get('news_short')
    if N:
        try: V['bad-news shorts'] = N['cash'] + sum(p['usd'] * (1 - (p['last'] / p['entry'] - 1)) + p.get('funding', 0) for p in N['positions'].values())
        except Exception: pass
    for sym, b in (st.get('attention_lp') or {}).items():
        try:
            V[f'attention LP {sym}'] = b['lp']['val']
            if not b['hedged'].get('na'): V[f'attention LP+hedge {sym}'] = b['hedged']['val']
        except Exception: pass
    if lp and _f(lp.get('working')):
        V['short-term trader (real)'] = lp['working'] + lp.get('banked', 0) + sum(p['usd'] * (1 + p.get('last_ret', 0)) for p in lp.get('positions', {}).values())
        D['short-term trader (real)'] = lp.get('deposited', 0) or 0
    return {k: round(v, 4) for k, v in V.items() if _f(v)}, D


def _git(*a, raw=False):
    r = subprocess.run(['git', *a], cwd=HERE, capture_output=True)
    return r.stdout if raw else r.stdout.decode()


def _show(commit, path, gz=False):
    b = _git('show', f'{commit}:yield-router/{path}', raw=True)
    if not b: return None
    try: return json.loads(gzip.decompress(b) if gz else b)
    except Exception: return None


def backfill():
    """Every hourly tracker snapshot in git, oldest first (one row per tracker hour; the newest commit of an hour wins)."""
    rows = {}
    for line in reversed(_git('log', '--format=%H %ct', '--', 'tracker_data/state.json').split('\n')):
        if not line.strip(): continue
        h, ct = line.split()
        st = _show(h, 'tracker_data/state.json')
        if not st: continue
        t = st.get('last_t') or int(ct)
        V, D = book_values(st, _show(h, 'live/op_attention.json'), _show(h, 'live/fast_farm.json'),
                           _show(h, 'live/backup/live_paper.json.gz', gz=True))
        if V: rows[t // 3600] = dict(t=t, v=V, dep=D)
    with open(LEDGER, 'w') as f:
        for k in sorted(rows): f.write(json.dumps(rows[k]) + '\n')
    return len(rows)


def append(st):
    """Hourly tracker: add this hour (replaces a row of the same hour)."""
    def j(p):
        try: return json.load(open(os.path.join(HERE, p)))
        except Exception: return None
    lp = j('live/live_paper.json')
    if lp is None:
        try: lp = json.load(gzip.open(os.path.join(HERE, 'live', 'backup', 'live_paper.json.gz'), 'rt'))
        except Exception: lp = None
    V, D = book_values(st, j('live/op_attention.json'), j('live/fast_farm.json'), lp)
    if not V: return
    mf = j('live/multi_farm.json')                      # owner 12-22 idea 1: the multi-pool 5-min copy
    if mf and _f(mf.get('val')): V['multi farm 5m'] = mf['val']
    for k, B in (j('live/chip_pairs.json') or {}).items():  # owner 12-28: chip-stock pairs, run by the live trader
        if isinstance(B, dict) and _f(B.get('val')): V[f'lab {k}'] = B['val']
    if _f((j('live/combo.json') or {}).get('val')): V['lab all in one'] = j('live/combo.json')['val']
    if _f((j('live/combo_careful.json') or {}).get('val')): V['lab all in one, careful'] = j('live/combo_careful.json')['val']
    if _f((j('live/combo_three.json') or {}).get('val')): V['lab all in one, three parts'] = j('live/combo_three.json')['val']
    if _f((j('live/combo_five.json') or {}).get('val')): V['lab all in one, five parts'] = j('live/combo_five.json')['val']
    if _f((j('live/weather.json') or {}).get('val')): V['lab temperature markets'] = j('live/weather.json')['val']
    if _f((j('live/weather_patient.json') or {}).get('val')): V['lab temperature markets, patient'] = j('live/weather_patient.json')['val']
    if _f((j('live/weather_all.json') or {}).get('val')): V['lab temperature markets, all prices'] = j('live/weather_all.json')['val']
    for k in ('auto pairs', 'auto pairs, random twin', 'auto pairs, no loners', 'auto pairs, calm bigger'):
        if _f(((j('live/auto_pairs.json') or {}).get(k) or {}).get('val')): V[f'lab {k}'] = j('live/auto_pairs.json')[k]['val']
    t = st.get('last_t') or int(time.time()); rows = load()
    rows = [r for r in rows if r['t'] // 3600 != t // 3600] + [dict(t=t, v=V, dep=D)]
    with open(LEDGER, 'w') as f:
        for r in sorted(rows, key=lambda r: r['t']): f.write(json.dumps(r) + '\n')


def load():
    if not os.path.exists(LEDGER): return []
    out = []
    for l in open(LEDGER):
        try: out.append(json.loads(l))
        except Exception: pass
    return out


def day_of(t): return time.strftime('%Y-%m-%d', time.gmtime(t))


def _clean(series):
    """Drop one-hour glitches (a value more than 3x or under 1/3 of both neighbours, e.g. coin books $131k on 12-05 03:00)."""
    out = []
    for i, (t, v) in enumerate(series):
        a = series[i - 1][1] if i else None; b = series[i + 1][1] if i + 1 < len(series) else None
        odd = lambda x: x and x > 0 and (v > 3 * x or v < x / 3)
        if (a is None or odd(a)) and (b is None or odd(b)) and (a or b): continue
        out.append((t, v))
    return out


def _trader_early(rows):
    """The short-term trader before its hourly backup existed (12-01 20:14 .. first backup): $1,000 + closed-trade P&L by
    hour (open positions not valued), from the trade list."""
    first = next((r['t'] for r in rows if 'short-term trader (real)' in r['v']), None)
    try:
        S = json.load(open(os.path.join(HERE, 'live', 'live_paper.json')))
    except Exception:
        try: S = json.load(gzip.open(os.path.join(HERE, 'live', 'backup', 'live_paper.json.gz'), 'rt'))
        except Exception: return []
    if not first: return []
    out = []
    for h in range(int(S['started']) // 3600 + 1, first // 3600):
        t = h * 3600
        out.append((t, 1000.0 + sum(x['pnl'] for x in S['trades'] if (x.get('t_out') or x.get('t_in') or 0) <= t)))
    return out


def daily(rows=None):
    """book -> day -> dict(pnl, start, best, close_vs_best) with deposits taken out; the day runs from the previous day's last
    hour (or the book's first hour) to the day's last hour."""
    rows = rows or load(); out = collections.defaultdict(dict)
    books = sorted({b for r in rows for b in r['v']})
    for b in books:
        series = _clean([(r['t'], r['v'][b] - r['dep'].get(b, 0)) for r in rows if b in r['v']])
        put = [(r['t'], r['dep'].get(b, 0) or 0) for r in rows if b in r['v']]
        if b == 'short-term trader (real)': series = _trader_early(rows) + series
        byday = collections.OrderedDict()
        for t, v in series: byday.setdefault(day_of(t), []).append(v)
        prev = None; last_t = {d: max(t for t, _ in series if day_of(t) == d) for d in byday} if any(x for _, x in put) else {}; moved = 0.0
        for d, vals in byday.items():
            start = prev if prev is not None else 1000.0 if b.startswith('lab ') or b in ('trend book', 'multi farm 5m') else vals[0]     # opening costs count too
            best = max(vals) - start; pnl = vals[-1] - start
            out[b][d] = dict(pnl=pnl, start=start, cap=start + moved, best=best, giveback=max(0.0, best - pnl), hours=len(vals))      # cap: the money really in the account that morning (01-02: returns were divided by `start`, which leaves out money added later)
            prev = vals[-1]; moved = next((x for t, x in reversed(put) if t <= last_t[d]), 0.0) if last_t else 0.0
    return out


def account_days(rows=None):
    """The owner's real money together (coin books + short-term trader), net of deposits, per day."""
    D = daily(rows); days = sorted({d for b in REAL for d in D.get(b, {})})
    return {d: sum(D[b][d]['pnl'] for b in REAL if d in D.get(b, {})) for d in days}


def report(rows=None):
    rows = rows or load()
    if not rows: return ['no ledger yet']
    D = daily(rows); today = day_of(rows[-1]['t'])
    L = [f"# Book ledger: every paper book, every day (from {day_of(rows[0]['t'])}, {len(rows)} tracker hours)", '',
         "P&L per day from each book's own hourly value (deposits taken out). 'Given back' = the day's best point minus the close: "
         "money a profit lock could have kept. The stats and 'Last 3 days' cover full days only; 'Today so far' is today's partial P&L.", '',
         '| Book | Days | Green | Total $ | Avg $/day | Worst day | Best day | Given back (sum) | Last 3 days | Today so far |',
         '|---|---|---|---|---|---|---|---|---|---|']
    ranked = []
    for b, dd in D.items():
        full = {d: x for d, x in dd.items() if d != today and x['hours'] >= 6}
        if not full: continue
        p = [x['pnl'] for x in full.values()]
        ranked.append((sum(1 for x in p if x > 0) / len(p), sum(p) / len(p), b, full, p))
    for g, avg, b, full, p in sorted(ranked, key=lambda r: (-r[0], -r[1])):
        last3 = ' '.join(f"{full[d]['pnl']:+.0f}" for d in list(full)[-3:])
        now_ = f"{D[b][today]['pnl']:+.2f}" if today in D[b] else '-'   # cycle 12-13 15:33: 'Last 3 days' (full days) was read as including today
        L.append(f"| {b} | {len(p)} | {sum(1 for x in p if x > 0)}/{len(p)} | {sum(p):+,.2f} | {avg:+,.2f} | {min(p):+,.2f} | {max(p):+,.2f} | "
                 f"{sum(x['giveback'] for x in full.values()):,.2f} | {last3} | "
                 f"{now_} |")
    A = account_days(rows)
    if A:
        L += ['', "Real money together (coin books + short-term trader, net of deposits): " +
              ', '.join(f"{d[5:]} {v:+,.2f}" for d, v in A.items()) +
              f". Green {sum(1 for d, v in A.items() if v > 0 and d != today)}/{sum(1 for d in A if d != today)} full days."]
    return L


HEDGED = ['carry book', 'exp spread3', 'exp fast_switch', 'attention LP+hedge ANT', 'attention LP+hedge ZEC']
MOVE = 0.004                       # pool exit + entry + perp fees per $ moved between books


def _rets(D, books, today):
    return {b: {d: x['pnl'] / x['cap'] for d, x in D.get(b, {}).items() if d != today and x['hours'] >= 6 and x['cap'] > 0}
            for b in books}


def route(R, cands, rule, start):
    """Walk forward: each day a rule picks weights from the days BEFORE it; $1,000, MOVE per $ moved, the rest earns 2.5%/yr."""
    days = sorted({d for b in R for d in R[b] if d >= start}); val = 1000.0; w = {}; log = []
    for d in days:
        past = {b: [R[b][x] for x in sorted(R[b]) if x < d] for b in cands}
        avail = [b for b in cands if d in R[b] and past[b]]
        nw = rule(past, avail)
        val -= sum(abs(nw.get(b, 0) - w.get(b, 0)) for b in set(nw) | set(w)) / 2 * val * MOVE; w = nw
        r = sum(x * R[b][d] for b, x in w.items() if d in R[b]) + (1 - sum(w.values())) * 0.025 / 365
        log.append(val * r); val += val * r
    return val - 1000, sum(1 for x in log if x > 0), len(log)


def _top(key, n=1):
    def rule(past, avail):
        s = sorted(avail, key=key(past), reverse=True)[:n]
        return {b: 1 / len(s) for b in s} if s else {}
    return rule


RULES = {
    'the 2 with the most green days (vault)': _top(lambda p: lambda b: (sum(x > 0 for x in p[b]) / len(p[b]), statistics.mean(p[b])), 2),
    'the 1 with the most green days': _top(lambda p: lambda b: (sum(x > 0 for x in p[b]) / len(p[b]), statistics.mean(p[b]))),
    'best average so far': _top(lambda p: lambda b: statistics.mean(p[b])),
    "yesterday's best": _top(lambda p: lambda b: p[b][-1]),
    'equal split': lambda past, avail: {b: 1 / len(avail) for b in avail} if avail else {},
}


def router_lines(rows=None, start=None):
    """Which way of choosing books each day would have made the most green days (walk-forward, no hindsight)."""
    rows = rows or load(); D = daily(rows); today = day_of(rows[-1]['t'])
    ALL = sorted(b for b in D if not b.startswith('wallet') and b != 'vault' and b not in REAL)
    hedged = [b for b in ALL if b in HEDGED or b.startswith('attention LP+hedge ')]
    first = sorted({d for b in hedged for d in D.get(b, {})})
    start = start or (first[1] if len(first) > 1 else today)
    L = [f"Choosing books each day from their record before that day (walk-forward from {start}, $1,000, 0.4% per $ moved):", '',
         '| Choice | Hedged books only (cash-like) | Any research book |', '|---|---|---|']
    RH, RA = _rets(D, hedged, today), _rets(D, ALL, today)
    for name, rule in RULES.items():
        a = route(RH, hedged, rule, start); b = route(RA, ALL, rule, start)
        L.append(f"| {name} | {a[0]:+,.2f}, green {a[1]}/{a[2]} | {b[0]:+,.2f}, green {b[1]}/{b[2]} |")
    for b in ('carry book',):
        a = route(RH, hedged, lambda past, avail, b=b: {b: 1.0} if b in avail else {}, start)
        L.append(f"| always the {b} (where the coin books' reserves sit now) | {a[0]:+,.2f}, green {a[1]}/{a[2]} | |")
    return L


def write():
    L = report()
    try: L += [''] + router_lines()
    except Exception as e: L += ['', f'(router test failed: {e})']
    open(REPORT, 'w').write('\n'.join(L) + '\n'); return L


def status_lines():
    try: return open(REPORT).read().rstrip().splitlines()[2:]
    except Exception: return ['not computed yet']


if __name__ == '__main__':
    if 'backfill' in sys.argv: print('rows', backfill())
    print('\n'.join(write()))
