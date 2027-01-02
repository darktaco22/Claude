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

Owner 12-08 ("Yes, add the trend finder signals to the split"): the twin 'wallet_signals' multiplies each avenue's record by
what the trend finder sees NOW in the pools it holds: last-4h trading vs the 24h pace (0.5x-2x) and x1.25 when the token's
story is in today's topics; an avenue sitting in cash counts 0.75x. A losing avenue whose pools are spiking on a story gets a
small probe share. Signals also re-split during the day (a share off by 10+ points, at most 3 times a day). 'wallet' keeps
the record-only rule as the control, so the effect of the signals is measured, not assumed.
"""
import json, os, time, collections

HERE = os.path.dirname(os.path.abspath(__file__))
LOOK = 7; CAP = 0.40; MIN_MOVE = 0.05; MOVE_COST = 0.004; BANK = 0.5; START = 1000.0
INTRA_MOVE = 0.10; INTRA_MAX = 3
ORIG = ['carry book', 'spread3', 'fast_switch', 'unhedged', 'trend_lp', 'SOL allocator', 'fast farm', 'operator 5m']
# 12-10 'vault' (owner: "highest profitability every single day"): only HEDGED avenues (cash-like: no bet on price), the two with
# the most green days (then the best average) at 50% each; an avenue needs >= 3 days, >= 60% green and a positive average, else
# lending. Book ledger 12-03..12-09 (7 days, $1,000): this rule +$31.34, green 7/7; the carry book alone (where the coin books'
# reserves sit) +$29.67, green 5/7; yesterday's best across ALL books -$26.15, 4/7. It is the candidate home for idle money.
VAULT_AV = ['carry book', 'spread3', 'fast_switch']    # + every attention_lp '<sym> hedged LP' whose pool is deep enough
MIN_TVL = 100000.0                                      # a hedged pool book qualifies only with >= $100k in its pool (ANT's fell to $25k)
# 01-02 (RESEARCH question 137, 25 days): the 7-day record chose better than 99% of random shares (+$63 per $1,000 over equal shares, $17 of fees), but nearly
# all of it while the pool books were overstated (before 12-23); in the 9 days since, 56%. Unproven, left as it is;
# the trend signals made it worse (-$18, t -1.9, $51 of fees), so 'wallet_signals' is off: everything in lending, no moves. In its place
# 'wallet_weekly': the same record, but new shares only every 7th day (every day while it holds nothing), to save moving fees.
VARIANTS = {'wallet': dict(signals=False), 'wallet_signals': dict(signals=False, off='01-02'), 'wallet_weekly': dict(signals=False, every=7),
            'vault': dict(signals=False, avenues='vault', rule='green2')}
def avenues_for(cfg, st, V):
    if cfg.get('avenues') != 'vault': return cfg.get('avenues', ORIG)
    deep = []
    for sym, b in (st.get('attention_lp') or {}).items():
        lg = (b or {}).get('log') or []
        if lg and (lg[-1].get('tvl') or 0) >= MIN_TVL: deep.append(f'{sym} hedged LP')
    return VAULT_AV + [a for a in V if a in deep]


def ledger_name(a):
    return LEDGER_NAME.get(a) or (f"attention LP+hedge {a[:-len(' hedged LP')]}" if a.endswith(' hedged LP') else a)


LEDGER_NAME = {'carry book': 'carry book', 'spread3': 'exp spread3', 'fast_switch': 'exp fast_switch', 'unhedged': 'exp unhedged',
               'trend_lp': 'exp trend_lp', 'SOL allocator': 'SOL allocator', 'fast farm': 'fast farm (research)',
               'operator 5m': 'operator 5-min farm'}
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
    for sym, b in (st.get('attention_lp') or {}).items():  # attention_lp's pool + short on the same token (12-10 vault)
        h = (b or {}).get('hedged') or {}
        if h and not h.get('na'): v[f'{sym} hedged LP'] = h.get('val')
    if (_json('live/fast_farm.json') or {}).get('retired'): v.pop('fast farm')      # owner 12-28: closed book, no avenue any more
    return {k: x for k, x in v.items() if isinstance(x, (int, float)) and x > 0}


def _ledger_returns():
    """Daily returns of every avenue from the book ledger (all books since 11-30), for avenues decision_days never had."""
    try:
        import book_ledger as BL
        D = BL.daily(); today = time.strftime('%Y-%m-%d', time.gmtime())
        books = {a for a in LEDGER_NAME} | {f"{b[len('attention LP+hedge '):]} hedged LP" for b in D if b.startswith('attention LP+hedge ')}
        return {a: {d: x['pnl'] / x['start'] for d, x in D.get(ledger_name(a), {}).items() if d != today and x['hours'] >= 6 and x['start'] > 0}
                for a in books}
    except Exception: return {}


def split_green(rets, avenues, n=2, min_days=3, min_green=0.6, keep=()):
    """Vault rule: the n avenues with the most green days in the last LOOK days (then the best average), equal shares; each
    needs min_days of record, a min_green share of green days and a positive average. Rest lending.
    keep (12-25 09:33): avenues held now stay while they still qualify; only a free slot goes to the top of the ranking. Hedged pools tie
    on green days (four at 7/7 on 12-25), so the top two changed almost daily and each full move cost 0.4% ($4.00), about four days of their
    gain: $22.12 of fees in 15 days against $12.82 of profit. Replay 12-04..12-24, 18 start days: +$1.90 a day vs +$0.49, better from 18/18."""
    ok = []
    for a in avenues:
        r = [x for _, x in sorted((rets.get(a) or {}).items())][-LOOK:]
        if len(r) < min_days: continue
        g = sum(1 for x in r if x > 0) / len(r); m = sum(r) / len(r)
        if g >= min_green and m > 0: ok.append((g, m, a))
    ok.sort(reverse=True); pick = [a for *_, a in ok if a in keep][:n]
    pick += [a for *_, a in ok if a not in pick][:n - len(pick)]
    w = {a: (1 / n if a in pick else 0.0) for a in avenues}
    w['lending'] = max(0.0, 1 - sum(w.values()))
    return w, {a: w[a] for a in avenues}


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


def holdings(st):
    """Pools each avenue holds now: avenue -> [(pool, name, $)] (empty = sitting in cash / lending)."""
    cv = st.get('carry_variants') or {}; H = {}
    cb = (st.get('carry_book') or {}).get('hold')
    H['carry book'] = [(cb['pool'], cb['name'], cb.get('lp') or 1)] if isinstance(cb, dict) and cb.get('pool') else []
    for n in ('spread3', 'fast_switch', 'unhedged', 'trend_lp'):
        H[n] = [(h['pool'], h['name'], h.get('lp') or 1) for h in (cv.get(n) or {}).get('holds') or [] if h.get('pool')]
    for a, f in (('fast farm', 'live/fast_farm.json'), ('operator 5m', 'live/op_attention.json')):
        H[a] = [(h['pool'], h['name'], h.get('lp') or 1) for h in (_json(f) or {}).get('holds') or [] if h.get('pool')]
    return H


def signals(st):
    """Trend-finder multiplier per avenue: held pools' last-4h trading vs their 24h pace (0.5-2x), x1.25 if the token's story
    is in today's topics; 0.75 in cash; avenues without pools (SOL allocator) 1."""
    import carry_variants as CV
    topics = st.get('last_topics') or []; cache = {}; M = {}; why = {}
    for a, hs in holdings(st).items():
        if not hs: M[a] = 0.75; why[a] = 'in cash'; continue
        tot = sum(x for *_, x in hs) or 1; m = 0.0; parts = []
        for pool, name, usd in hs:
            if pool not in cache:
                try: cache[pool] = CV.held_cand(dict(pool=pool, name=name), [])
                except Exception: cache[pool] = None
            c = cache[pool]
            pace = c['f4'] / c['f24'] if c and c.get('f24') else 1.0
            try: sc = CV.topic_score(topics, CV._tok(name))
            except Exception: sc = 0
            m += min(2.0, max(0.5, pace)) * (1.25 if sc > 0 else 1.0) * usd / tot
            parts.append(f"{name} trading {pace:.1f}x its 24h pace" + (f", story score {sc:.0f}" if sc > 0 else ''))
        M[a] = m; why[a] = '; '.join(parts)
    return M, why


def split(rets, avenues, M=None):
    """Weights from each avenue's average daily return over the last LOOK days (positive only, capped; rest to lending),
    times the trend-finder multiplier M when given."""
    sc = {}; rec = {}
    for a in avenues:
        r = [x for _, x in sorted((rets.get(a) or {}).items())][-LOOK:]
        rec[a] = sum(r) / len(r) if len(r) >= 2 else 0.0
        sc[a] = max(0.0, rec[a]) * (M.get(a, 1.0) if M else 1.0)
    if M:                                                     # probe: a losing avenue whose pools spike on a story
        pos = sorted(x for x in sc.values() if x > 0)
        for a in avenues:
            if sc[a] == 0 and M.get(a, 0) >= 2.0 and pos: sc[a] = 0.5 * pos[len(pos) // 2]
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


def _resplit(W, V, w, inv, min_move, first):
    """Move to the target shares (only slices off by min_move, or to 0); pay MOVE_COST per $ moved. Returns ($ moved, fee)."""
    cur = {a: W['units'].get(a, 0) * V[a] / inv if inv > 0 else 0 for a in V}
    cur['lending'] = (W['lend'] + W['cash']) / inv if inv > 0 else 1
    tgt = {a: (w.get(a, 0) if abs(w.get(a, 0) - cur.get(a, 0)) >= min_move or w.get(a, 0) == 0 else cur.get(a, 0)) for a in V}
    if sum(tgt.values()) > 1: tgt = {a: x / sum(tgt.values()) for a, x in tgt.items()}
    lt = 1 - sum(tgt.values())
    moved = 0.0 if first else (sum(abs(tgt[a] - cur.get(a, 0)) for a in V) + abs(lt - cur['lending'])) * inv / 2
    cost = moved * MOVE_COST; inv -= cost; W['moved_cost'] = W.get('moved_cost', 0) + cost
    W['units'] = {a: tgt[a] * inv / V[a] for a in V if tgt[a] > 0}
    W['lend'] = inv - sum(u * V[a] for a, u in W['units'].items()); W['cash'] = 0.0
    W['share'] = dict(tgt, lending=max(0.0, W['lend'] / inv) if inv > 0 else 1)
    return moved, cost


def _mix(W):
    return ', '.join(f"{a} {x:.0%}" for a, x in sorted(W['share'].items(), key=lambda kv: -kv[1]) if x >= 0.005) or 'lending'


def _run_one(st, key, cfg, V, M, why, now, day, lend_apy):
    W = st.setdefault(key, dict(start=now, cash=START, lend=0.0, banked=0.0, units={}, day=None, rets={}, snap={},
                                days={}, log=[], moved_cost=0.0))
    notes = []; Ms = M if cfg['signals'] else None
    hrs = (now - W.get('last_t', now)) / 3600
    W['lend'] *= (1 + lend_apy) ** (hrs / 8760); W['banked'] *= (1 + lend_apy) ** (hrs / 8760); W['last_t'] = now
    if cfg.get('off') and not W['units']: W['val'] = W['lend'] + W['banked'] + W['cash']; W['day'] = day; return notes      # switched off: interest only
    if cfg.get('every') and not W['day'] and not W['rets']: W['rets'] = {a: dict(r) for a, r in ((st.get('wallet') or {}).get('rets') or {}).items()}   # starts with the plain wallet's record
    def val():
        return W['lend'] + W['banked'] + W['cash'] + sum(u * V.get(a, W['snap'].get(a, 0)) for a, u in W['units'].items())
    if W.get('day') != day:                                  # once a day: score, bank half the gain, re-split
        R = W['rets'] or {a: dict(r) for a, r in (_ledger_returns() if cfg.get('avenues') else _seed_returns()).items() if a in V}
        for a, x in V.items():                               # each avenue's return since the last re-split (own snapshots)
            if W['snap'].get(a): R.setdefault(a, {})[W['day'] or day] = x / W['snap'][a] - 1
        W['rets'] = {a: dict(sorted(r.items())[-14:]) for a, r in R.items()}
        v0 = val(); gain = v0 - W.get('v_day', v0)
        bank = BANK * gain if gain > 0 else 0.0              # keep half of the day's profit, never re-risked
        W['banked'] += bank
        w, _ = (split_green(W['rets'], list(V), keep=[a for a, u in W['units'].items() if u * V.get(a, 0) > 1]) if cfg.get('rule') == 'green2' else split(W['rets'], list(V), Ms))
        if cfg.get('off'): w = dict(lending=1.0)
        if cfg.get('every'):                                 # new shares only every 7th day; in between every avenue keeps its units
            if W['units'] and now - W.get('split_t', 0) < cfg['every'] * 86400 - 7200: w = {a: W['units'].get(a, 0) * V[a] / max(v0 - W['banked'], 1e-9) for a in V}
            else: W['split_t'] = now
        moved, cost = _resplit(W, V, w, v0 - W['banked'], MIN_MOVE, not W['day'])
        if W['day']: W['days'][W['day']] = round(gain, 2)
        W['snap'] = dict(V); W['day'] = day; W['v_day'] = val(); W['intra'] = 0
        msg = f"{key} re-split: {_mix(W)}; moved ${moved:.0f} (fees ${cost:.2f}); banked ${bank:.2f}"
        W['log'] = (W['log'] + [f"{day} {msg}"])[-30:]; notes.append(msg)
    elif Ms and W.get('intra', 0) < INTRA_MAX:                # signals: re-split during the day when a share is 10+ points off
        inv = val() - W['banked']
        w, _ = split(W['rets'], list(V), Ms)
        cur = {a: W['units'].get(a, 0) * V[a] / inv for a in V} if inv > 0 else {}
        if any(abs(w.get(a, 0) - cur.get(a, 0)) >= INTRA_MOVE for a in V):
            moved, cost = _resplit(W, V, w, inv, INTRA_MOVE, False); W['intra'] = W.get('intra', 0) + 1
            msg = f"{key} intraday re-split (trend signals): {_mix(W)}; moved ${moved:.0f} (fees ${cost:.2f})"
            W['log'] = (W['log'] + [f"{time.strftime('%Y-%m-%d %H:%M', time.gmtime(now))} {msg}"])[-30:]; notes.append(msg)
    if Ms: W['signals'] = {a: round(M.get(a, 1.0), 2) for a in V}; W['why'] = {a: why.get(a, '') for a in V}
    W['val'] = val()
    return notes


def run(st, lend_apy):
    now = time.time(); day = time.strftime('%Y-%m-%d', time.gmtime(now))
    V = values(st)
    try: M, why = signals(st) if any(c['signals'] for c in VARIANTS.values()) else ({}, {})
    except Exception: M, why = {}, {}
    notes = []
    for key, cfg in VARIANTS.items():
        Vk = {a: x for a, x in V.items() if a in avenues_for(cfg, st, V)}
        notes += _run_one(st, key, cfg, Vk, M, why, now, day, lend_apy)
    return notes


def lines(st):
    if not st.get('wallet'): return ['Not started yet.']
    V = values(st); L = []
    for key in VARIANTS:
        W = st.get(key)
        if not W: continue
        v = W.get('val', START); d = max((time.time() - W['start']) / 86400, 1e-9); inv = v - W['banked']
        L += [f"**{key}: ${v:,.2f}** from $1,000 ({v - START:+.2f}, {(v - START) / d:+.2f}/day over {d:.1f} days); banked "
              f"${W['banked']:.2f}; moving fees so far ${W.get('moved_cost', 0):.2f}. "
              + ("Split = 7-day record x trend signals (pool trading vs 24h pace, story in today's topics)." if VARIANTS[key]['signals']
                 else "Split = 2 hedged avenues, 50% each: one is kept while most of its last 7 days are green and it earns, else the one with the most green days replaces it (12-25)." if VARIANTS[key].get('rule') == 'green2'
                 else "SWITCHED OFF 01-02: the trend signals made the split worse; all in lending." if VARIANTS[key].get('off')
                 else "Split = 7-day record, new shares only every 7th day." if VARIANTS[key].get('every')
                 else "Split = 7-day record only (control)."), '',
              '| Avenue | Share | $ in it | Avg day (last 7) | Trend signal |', '|---|---|---|---|---|']
        for a, u in sorted(W['units'].items(), key=lambda kv: -kv[1] * V.get(kv[0], 0)):
            r = [x for _, x in sorted((W['rets'].get(a) or {}).items())][-LOOK:]
            sig = f"{W['signals'].get(a, 1):.2f}x: {W['why'].get(a, '')}" if W.get('signals') else ''
            L.append(f"| {a} | {u * V.get(a, 0) / max(inv, 1e-9):.0%} | ${u * V.get(a, 0):,.2f} | "
                     f"{sum(r) / len(r) * 1000 if r else 0:+.2f} per $1,000 | {sig} |")
        L.append(f"| lending | {W['lend'] / max(inv, 1e-9):.0%} | ${W['lend']:,.2f} | | |")
        if W['days']: L.append('Days: ' + ', '.join(f"{k[5:]} {x:+.2f}" for k, x in sorted(W['days'].items())[-7:]))
        L += [f"- {x}" for x in W['log'][-3:]] + ['']
    L.append("One wallet spread across the avenues that are working (owner 12-08): daily re-split, max 40% each, losers 0, "
             "rest lending, slices of 5+ points only (0.4% fee per $ moved), half of each day's gain banked.")
    return L
