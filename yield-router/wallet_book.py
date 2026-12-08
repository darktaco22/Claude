"""Wallet book (owner 12-08): one $1,000 paper wallet spread across the long-term avenues that are working, re-split once a
day, with profit kept along the way.

"Spreading a wallet account worth $1,000 across all the most profitable avenues and moving each position accordingly inside
that wallet based on what's working that day ... If one is not profitable enough or not working for that day, move
percentages completely out of it."

How it works (paper, measured against every single book):
- The wallet holds UNITS of each avenue's own paper book (carry book, carry experiments, the 5-min farms, the SOL allocator)
  or lending. Its value is units x each book's current value, so it earns exactly what those books earn, hour by hour.
- Once a day (first tracker run after 00:00 UTC) it re-splits: each avenue's score is its average daily return over the last
  LOOK days (seeded from tracker_data/decision_days.jsonl, then from its own daily snapshots); weight follows the positive
  scores, capped at CAP per avenue; losing avenues get 0; what is left goes to lending.
- Moving costs money: every dollar moved pays MOVE_COST (pool exit + entry 0.15% each, plus 0.045% x 2 perp fees when hedged:
  about 0.4%). A slice moves only when its weight changes by at least MIN_MOVE, so small wiggles cost nothing.
- Profit kept: half of each day's gain goes to 'banked' (lending, never re-risked). Owner 12-02/12-08: keep profit whilst
  switching.
Backtest on the 7 days 12-02..12-08 (decision_days, $ per $1,000): weights by all days so far +$10.6 (moving fees $5.7);
100% in yesterday's best +$40.3 (fees $15.4, one lucky day); top-3 by last 3 days -$27.6; equal split +$5.6. The winner
changes almost every day, so chasing yesterday is noisy; weights by the longer record moved least and lost least.
Seven days is thin: this book exists to measure it live.
"""
import json, os, time, collections

HERE = os.path.dirname(os.path.abspath(__file__))
LOOK = 7; CAP = 0.40; MIN_MOVE = 0.05; MOVE_COST = 0.004; BANK = 0.5; START = 1000.0
# avenue -> (decision_days book name, capital the $ figures are per)
SEED = {'carry book': ('carry book', 1000), 'spread3': ('experiment spread3', 1000), 'fast_switch': ('experiment fast_switch', 1000),
        'unhedged': ('experiment unhedged', 1000), 'trend_lp': ('experiment trend_lp', 1000),
        'fast farm': ('fast farm (5 min)', 1000), 'operator 5m': ('operator attention (5 min)', 694.19)}


def _json(path):
    try: return json.load(open(os.path.join(HERE, path)))
    except Exception: return None


def values(st):
    """Current value of each avenue's own paper book (None = not readable this hour)."""
    cv = st.get('carry_variants') or {}
    v = {'carry book': (st.get('carry_book') or {}).get('val'),
         'spread3': (cv.get('spread3') or {}).get('val'), 'fast_switch': (cv.get('fast_switch') or {}).get('val'),
         'unhedged': (cv.get('unhedged') or {}).get('val'), 'trend_lp': (cv.get('trend_lp') or {}).get('val'),
         'SOL allocator': (st.get('allocator') or {}).get('val'),
         'fast farm': (_json('live/fast_farm.json') or {}).get('val'),
         'operator 5m': (_json('live/op_attention.json') or {}).get('val')}
    return {k: x for k, x in v.items() if isinstance(x, (int, float)) and x > 0}


def _seed_returns():
    D = collections.defaultdict(dict)
    try:
        for l in open(os.path.join(HERE, 'tracker_data', 'decision_days.jsonl')):
            x = json.loads(l); D[x['day']][x['book']] = x['usd']
    except Exception: pass
    out = collections.defaultdict(dict)
    for day, books in D.items():
        for av, (b, cap) in SEED.items():
            if b in books: out[av][day] = books[b] / cap
    return out


def split(rets, avenues):
    """Weights from each avenue's average daily return over the last LOOK days (positive only, capped; rest to lending)."""
    sc = {}
    for a in avenues:
        r = [x for _, x in sorted((rets.get(a) or {}).items())][-LOOK:]
        sc[a] = max(0.0, sum(r) / len(r)) if len(r) >= 2 else 0.0
    tot = sum(sc.values()); w = {a: 0.0 for a in avenues}
    if tot > 0:
        w = {a: sc[a] / tot for a in avenues}
        for _ in range(5):                                    # cap, hand the excess to the others in proportion
            over = sum(max(0, x - CAP) for x in w.values())
            if over < 1e-9: break
            free = {a: x for a, x in w.items() if 0 < x < CAP}
            w = {a: min(x, CAP) for a, x in w.items()}
            fs = sum(free.values())
            if fs <= 0: break
            for a in free: w[a] += over * free[a] / fs
        w = {a: min(x, CAP) for a, x in w.items()}
    w['lending'] = max(0.0, 1 - sum(w.values()))
    return w, sc


def run(st, lend_apy):
    now = time.time(); day = time.strftime('%Y-%m-%d', time.gmtime(now))
    W = st.setdefault('wallet', dict(start=now, cash=START, lend=0.0, banked=0.0, units={}, day=None, rets={}, snap={},
                                     days={}, log=[], moved_cost=0.0))
    V = values(st); notes = []
    hrs = (now - W.get('last_t', now)) / 3600
    W['lend'] *= (1 + lend_apy) ** (hrs / 8760); W['banked'] *= (1 + lend_apy) ** (hrs / 8760); W['last_t'] = now
    def val():
        return W['lend'] + W['banked'] + W['cash'] + sum(u * V.get(a, W['snap'].get(a, 0)) for a, u in W['units'].items())
    if W.get('day') != day:                                  # once a day: score, bank half the gain, re-split
        R = W['rets'] or {a: dict(r) for a, r in _seed_returns().items()}
        for a, x in V.items():                               # each avenue's return since the last re-split (own snapshots)
            if W['snap'].get(a): R.setdefault(a, {})[W['day'] or day] = x / W['snap'][a] - 1
        W['rets'] = {a: dict(sorted(r.items())[-14:]) for a, r in R.items()}
        v0 = val(); gain = v0 - W.get('v_day', v0)
        if gain > 0: bank = BANK * gain                      # keep half of the day's profit, never re-risked
        else: bank = 0.0
        w, sc = split(W['rets'], list(V))
        inv = v0 - W['banked'] - bank
        cur = {a: W['units'].get(a, 0) * V[a] / inv if inv > 0 else 0 for a in V}
        cur['lending'] = (W['lend'] + W['cash']) / inv if inv > 0 else 1
        tgt = {a: (w.get(a, 0) if abs(w.get(a, 0) - cur.get(a, 0)) >= MIN_MOVE or w.get(a, 0) == 0 else cur.get(a, 0)) for a in V}
        if sum(tgt.values()) > 1: tgt = {a: x / sum(tgt.values()) for a, x in tgt.items()}
        lt = 1 - sum(tgt.values())
        moved = (sum(abs(tgt[a] - cur.get(a, 0)) for a in V) + abs(lt - cur['lending'])) * inv / 2 if W['day'] else 0.0   # first split is free
        cost = moved * MOVE_COST
        inv -= cost; W['moved_cost'] = W.get('moved_cost', 0) + cost
        W['units'] = {a: tgt[a] * inv / V[a] for a in V if tgt[a] > 0}
        W['lend'] = inv - sum(u * V[a] for a, u in W['units'].items()); W['cash'] = 0.0; W['banked'] += bank
        if W['day']: W['days'][W['day']] = round(gain, 2)
        W['snap'] = dict(V); W['day'] = day; W['v_day'] = val()
        mix = ', '.join(f"{a} {tgt[a]:.0%}" for a in sorted(tgt, key=lambda a: -tgt[a]) if tgt[a] > 0) or 'none'
        msg = f"wallet re-split: {mix}, lending {W['lend'] / max(inv, 1e-9):.0%}; moved ${moved:.0f} (fees ${cost:.2f}); banked ${bank:.2f}"
        W['log'] = (W['log'] + [f"{day} {msg}"])[-30:]; notes.append(msg)
    W['val'] = val()
    return notes


def lines(st):
    W = st.get('wallet')
    if not W: return ['Not started yet.']
    V = values(st); v = W.get('val', START); d = max((time.time() - W['start']) / 86400, 1e-9)
    inv = v - W['banked']
    L = [f"**${v:,.2f}** from $1,000 ({v - START:+.2f}, {(v - START) / d:+.2f}/day over {d:.1f} days); banked ${W['banked']:.2f}; "
         f"moving fees so far ${W.get('moved_cost', 0):.2f}.",
         "One wallet spread across the avenues that are working (owner 12-08), re-split daily by each avenue's last-7-day record "
         f"(max {CAP:.0%} each, losers 0, rest lending), half of each day's gain banked.", '',
         '| Avenue | Share now | $ in it | Avg day (last 7) |', '|---|---|---|---|']
    for a, u in sorted(W['units'].items(), key=lambda kv: -kv[1] * V.get(kv[0], 0)):
        r = [x for _, x in sorted((W['rets'].get(a) or {}).items())][-LOOK:]
        L.append(f"| {a} | {u * V.get(a, 0) / max(inv, 1e-9):.0%} | ${u * V.get(a, 0):,.2f} | {sum(r) / len(r) * 1000 if r else 0:+.2f} per $1,000 |")
    L.append(f"| lending | {W['lend'] / max(inv, 1e-9):.0%} | ${W['lend']:,.2f} | |")
    if W['days']: L.append('Days: ' + ', '.join(f"{k[5:]} {x:+.2f}" for k, x in sorted(W['days'].items())[-7:]))
    L += [f"- {x}" for x in W['log'][-3:]]
    return L
