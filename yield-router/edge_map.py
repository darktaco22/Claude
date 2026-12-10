"""Short-term edge map (owner 12-10: "use everything ... to ensure highest profitability every single day").

Every real short-term trade (live/live_paper.json) and every finished practice trade (live/shadow_results.jsonl: each signal
replayed under a dozen entry/exit variants) grouped by what kind of signal it was, and judged DAY BY DAY: a setup that makes
money on most days is worth more for the accumulation phase than one with a big average from one lucky day.

- Real trades: P&L per kind per day, green days per kind.
- Practice trades: for each signal kind x variant (and x market-cap tier), $ per day on a $100 stake per signal, green days,
  total, signals. 'Daily earners' = green on >= 60% of >= 4 days and positive in total.
- Walk-forward: each day take only the kind x variant combinations that were daily earners on the days BEFORE it; compare with
  taking every signal under the live rule. No hindsight.
Run: python3 edge_map.py   (writes live/edge_map.md)
"""
import json, os, time, collections

HERE = os.path.dirname(os.path.abspath(__file__))
TRADES = os.path.join(HERE, 'live', 'live_paper.json'); SHADOWS = os.path.join(HERE, 'live', 'shadow_results.jsonl')
OUT = os.path.join(HERE, 'live', 'edge_map.md')
LIVE = 'live: -25 / half +25 / +50 / 24h'; STAKE = 100.0
MIN_DAYS, MIN_GREEN = 4, 0.6


def day(t): return time.strftime('%m-%d', time.gmtime(t))


def shadows():
    out = []
    try:
        for l in open(SHADOWS):
            try: x = json.loads(l)
            except Exception: continue
            if x.get('results') and x.get('t'): out.append(x)
    except Exception: pass
    return out


def _ret(x, variant):
    r = (x.get('results') or {}).get(variant)
    return r[0] if isinstance(r, list) and r and isinstance(r[0], (int, float)) else None


def combos(S, group=lambda x: x.get('kind') or '?'):
    """(group, variant) -> day -> [$ results on a $100 stake]."""
    C = collections.defaultdict(lambda: collections.defaultdict(list))
    for x in S:
        g = group(x)
        for v in x['results']:
            r = _ret(x, v)
            if r is not None: C[(g, v)][day(x['t'])].append(r * STAKE)
    return C


def judge(days):
    tot = [sum(v) for v in days.values()]
    return dict(days=len(tot), green=sum(1 for x in tot if x > 0), total=sum(tot), n=sum(len(v) for v in days.values()))


def earner(j):
    return j['days'] >= MIN_DAYS and j['green'] / j['days'] >= MIN_GREEN and j['total'] > 0


def walk_forward(S, C):
    """Each day: only signals whose kind x variant was a daily earner on the earlier days. Returns {day: ($ taken, n, $ live all)}."""
    days = sorted({day(x['t']) for x in S}); out = {}
    for d in days:
        took, n = 0.0, 0
        live_all = sum((_ret(x, LIVE) or 0) * STAKE for x in S if day(x['t']) == d)
        ok = {k for k, dd in C.items() if earner(judge({x: v for x, v in dd.items() if x < d}))}
        best = {}
        for k in ok: best.setdefault(k[0], []).append(k)           # several variants of one kind: use the best record so far
        for x in S:
            if day(x['t']) != d: continue
            ks = best.get(x.get('kind') or '?')
            if not ks: continue
            k = max(ks, key=lambda k: judge({y: v for y, v in C[k].items() if y < d})['total'])
            r = _ret(x, k[1])
            if r is not None: took += r * STAKE; n += 1
        out[d] = (took, n, live_all)
    return out


def report():
    L = ['# Short-term edge map: which setups make money on most DAYS', '',
         f"Updated {time.strftime('%Y-%m-%d %H:%M', time.gmtime())} UTC. Practice trades are scored on a ${STAKE:.0f} stake per "
         f"signal; a 'daily earner' is green on >= {MIN_GREEN:.0%} of >= {MIN_DAYS} days and positive in total.", '']
    try: T = json.load(open(TRADES))['trades']
    except Exception: T = []
    if T:
        kinds = sorted({t['kind'] for t in T}); ds = sorted({day(t['t_out']) for t in T})
        L += ['## Real trades: $ per kind per day', '', '| Day | ' + ' | '.join(kinds) + ' | Total |', '|---' * (len(kinds) + 2) + '|']
        for d in ds:
            row = [sum(t['pnl'] for t in T if day(t['t_out']) == d and t['kind'] == k) for k in kinds]
            L.append(f"| {d} | " + ' | '.join(f"{x:+.2f}" if x else '' for x in row) + f" | {sum(row):+.2f} |")
        tot = [sum(t['pnl'] for t in T if t['kind'] == k) for k in kinds]
        grn = [sum(1 for d in ds if sum(t['pnl'] for t in T if day(t['t_out']) == d and t['kind'] == k) > 0) for k in kinds]
        act = [sum(1 for d in ds if any(t['kind'] == k and day(t['t_out']) == d for t in T)) for k in kinds]
        L += [f"| **total** | " + ' | '.join(f"**{x:+.2f}**" for x in tot) + f" | **{sum(tot):+.2f}** |",
              f"| green days | " + ' | '.join(f"{g}/{a}" for g, a in zip(grn, act)) + ' | |', '']
    S = shadows()
    if S:
        C = combos(S)
        rows = sorted(((k, judge(dd)) for k, dd in C.items()), key=lambda kv: (-(kv[1]['green'] / max(1, kv[1]['days'])), -kv[1]['total']))
        L += [f"## Practice trades by signal kind and variant ({len(S)} signals, {len({day(x['t']) for x in S})} days)", '',
              '| Kind | Variant | Signals | Days | Green days | Total $ | Daily earner |', '|---|---|---|---|---|---|---|']
        for (k, v), j in rows:
            if j['n'] < 5: continue
            if not earner(j) and v != LIVE: continue                   # show every live-rule row, and the earners
            L.append(f"| {k} | {v} | {j['n']} | {j['days']} | {j['green']}/{j['days']} | {j['total']:+,.0f} | {'YES' if earner(j) else ''} |")
        Ct = combos(S, lambda x: f"{x.get('kind') or '?'} / {(x.get('tags') or {}).get('cap_tier') or 'cap ?'}")
        er = sorted(((k, judge(dd)) for k, dd in Ct.items() if earner(judge(dd))), key=lambda kv: -kv[1]['total'])[:15]
        if er:
            L += ['', '### Daily earners by kind and market-cap tier', '', '| Kind / cap | Variant | Signals | Green days | Total $ |', '|---|---|---|---|---|']
            L += [f"| {k} | {v} | {j['n']} | {j['green']}/{j['days']} | {j['total']:+,.0f} |" for (k, v), j in er]
        W = walk_forward(S, C)
        L += ['', '### Walk-forward: only yesterday-proven daily earners vs every signal on the live rule', '',
              '| Day | Earners only $ (signals) | Every signal, live rule $ |', '|---|---|---|']
        for d, (a, n, b) in W.items(): L.append(f"| {d} | {a:+,.0f} ({n}) | {b:+,.0f} |")
        ta = sum(a for a, _, _ in W.values()); tb = sum(b for _, _, b in W.values())
        L += [f"| **total** | **{ta:+,.0f}**, green {sum(1 for a, n, _ in W.values() if a > 0)}/{sum(1 for a, n, _ in W.values() if n)} days traded | "
              f"**{tb:+,.0f}**, green {sum(1 for *_, b in W.values() if b > 0)}/{len(W)} |"]
    return L


def write():
    L = report(); open(OUT, 'w').write('\n'.join(L) + '\n'); return L


if __name__ == '__main__':
    print('\n'.join(write()))
