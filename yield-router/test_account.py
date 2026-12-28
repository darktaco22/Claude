"""Separate $1,000 PAPER test account: only PROVEN setups, at much bigger sizes.

Owner 12-14 ("Make all improvements you suggested"), answering the 12-11 question "Should I start a separate $1,000 paper account
that trades only the proven setups at much larger sizes, to test whether doubling in a week is possible, without touching the
main account?". The main short-term account ($1,000 since the 12-11 reset) is not touched: its cash, trades, learners and shadows
never see this account.

How it trades
- It copies the main trader's REAL buys whose setup is proven. Those buys already passed every rug / safety check, the
  fresh-story rule, the slur-name filter, the re-buy blocks and the dip entry, so nothing here loosens a safety check.
  Its own fill is quoted by Jupiter at its own (bigger) size; over 5% price impact it skips the buy.
- It sells the same share at the same moment as the main position (same exit rule), quoted at its own size.
- Proven = the setup's real trades, or its shadow record on signals that passed every safety check and the fresh-story rule,
  have >= 20 trades over >= 4 days, are positive in total and in both halves (oldest / newest), still positive without their
  best coin (setups with several coins), and green on at least half of the days. Rechecked every hour; a setup that stops
  qualifying takes no new trades (open ones run to their exit).
- Size: half-Kelly from the proven record (mean / variance of its per-trade returns, halved), between 10% and 25% of this
  account's value (50% until 12-28); at most 4 open. The main account uses 4-5%.
- Below $500 (half of the account lost) it stops buying and reports that the test failed.
State: live/test_account.json (small, committed; atomic writes, hourly backup).
"""
import collections, json, os, re, time

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'live')
STATE = os.path.join(OUT, 'test_account.json'); SHADOWS = os.path.join(OUT, 'shadow_results.jsonl')
# owner 12-28: a quarter instead of half per trade. On the 9 NIO copies since 12-20 the $460-580 fills earned 2.0 points less a trade than the
# $47 originals (price impact, about $10 a trade).
TA = dict(capital=1000.0, slots=4, min_frac=0.10, max_frac=0.25, floor=500.0, min_n=20, min_days=4, max_impact=0.05,
          fee=0.05, every=3600, stake_guess=50.0, goal=2000.0)
SH_BAD = ('blocked', 'near_miss', 'stale_story', 'rebuy_blocked', 'revival')
PLAIN = ('fast', 'lowcap', 'viral', 'second wave', 'top story', 'trend watch', 'breaking', 'narrative', 'runner')
# owner 12-14 ("make it profitable each day"): the main account's real buys go through the same bar (live_paper.GATE). A setup proven
# only by its shadows trades under the shadow rule that proved it (entry and exits), so only rules the trader can run exactly count.
EXEC = lambda V: not V.get('runner') and not V.get('stale_h') and V.get('stop', -1) > -1
A = None              # the account, loaded once by live_paper
_ERR = dict(msg=None)


def now(): return time.time()


def stamp(t=None): return time.strftime('%m-%d %H:%M', time.gmtime(t or now()))


def load():
    """The saved account, a backup copy, or a new $1,000 account if there never was one. An unreadable file with no backup
    disables the account for this run instead of silently starting over."""
    global A
    try:
        A = json.load(open(STATE)); return A
    except Exception as e:
        try:
            import backup                              # missing or half-written: the hourly backup first
            if os.path.dirname(STATE) == backup.LIVE and backup.restore('test_account.json'): A = json.load(open(STATE)); return A
        except Exception: pass
        if not isinstance(e, FileNotFoundError):
            _ERR['msg'] = f'test account state unreadable ({e}); account off until fixed'; A = None; return None
    A = dict(t0=now(), capital=TA['capital'], cash=TA['capital'], positions={}, trades=[], events=[], setups={}, setups_t=0, on=True)
    save(); return A


def save():
    if A is None: return
    try:
        import backup; backup.write_json(STATE, A, indent=0)
    except Exception:
        json.dump(A, open(STATE, 'w'), indent=0)


def ev(msg):
    A['events'] = (A.get('events') or [])[-199:] + [f'{stamp()} {msg}']


def value():
    return A['cash'] + sum(q.get('mark', q['usd']) for q in A['positions'].values())


def setup_of(kind, why, feat):
    """The setup a main-account buy belongs to: NIO, the trend-watch +50% rule, a narrative segment rule, or its kind."""
    f = feat or {}                                     # (the rule's name is not in the key: plan.json can change it)
    if kind == 'nio': return 'NIO (SOL-down coin)'
    if kind == 'trend watch' and (f.get('tw_rule') or f.get('entry') == 'rule'): return 'trend watch 1h >= +50% rule'
    if kind == 'narrative' and f.get('entry') == 'rule' and f.get('cap_tier'): return f"narrative rule cap:{f['cap_tier']}"
    return kind


def _bar(items):
    """items: (time, coin, return per trade). The proven bar (see the module notes). Returns (ok, summary, half-Kelly size)."""
    items = sorted(items)
    n = len(items)
    if n < TA['min_n']: return False, f'{n} trades (needs {TA["min_n"]})', 0.0
    rs = [x[2] for x in items]; h = n // 2
    a, b = sum(rs[:h]) / h, sum(rs[h:]) / (n - h)
    days = collections.defaultdict(float); coins = collections.defaultdict(float)
    for t, c, r in items: days[time.strftime('%m-%d', time.gmtime(t))] += r; coins[c] += r
    green = sum(v > 0 for v in days.values())
    no_best = sum(coins.values()) - max(coins.values()) if len(coins) > 1 else sum(coins.values())
    mean = sum(rs) / n; var = sum((r - mean) ** 2 for r in rs) / n
    ok = (len(days) >= TA['min_days'] and mean > 0 and a > 0 and b > 0 and no_best > 0 and green >= len(days) / 2)
    kelly = 0.5 * mean / var if var > 0 else 0.0
    frac = max(TA['min_frac'], min(TA['max_frac'], kelly)) if ok else 0.0
    return ok, (f"{n} trades over {len(days)} days, avg {mean * 100:+.1f}%, halves {a * 100:+.1f}% / {b * 100:+.1f}%, green {green}/{len(days)} days"
                + (f", without its best coin {no_best / n * 100:+.1f}%" if len(coins) > 1 else '')), frac


def _shadow_items(rules, tw_c1):
    """Shadow evidence on signals that passed every safety check and the fresh-story rule: {setup: {rule: [(t, coin, return)]}}.
    The rule-based setups are judged on their own rule; a plain kind on every rule the trader can run exactly (best one wins)."""
    out = collections.defaultdict(lambda: collections.defaultdict(list))
    try:
        import shadow; VS = {n: V for n, V in shadow.VARIANTS.items() if EXEC(V)}
    except Exception: VS = {}
    try: rows = [json.loads(l) for l in open(SHADOWS)]
    except Exception: return out
    for r in rows:
        t = r.get('tags') or {}
        if any(t.get(b) for b in SH_BAD) or (t.get('topic_age_h') or 0) >= 6 or (not (t.get('topic') or '').strip() and r['kind'] != 'viral'): continue
        if r['kind'] == 'fast' and not t.get('themed'): continue          # owner: only trend-linked meme buys
        if r['kind'] == 'narrative' and not t.get('passed'): continue
        keys = []
        if r['kind'] == 'trend watch' and (t.get('c1') or 0) >= tw_c1: keys.append(('trend watch 1h >= +50% rule', [rules.get('_tw')]))
        elif r['kind'] in PLAIN and r['kind'] != 'narrative': keys.append((r['kind'], list(VS)))
        if r['kind'] == 'narrative' and t.get('cap_tier'):
            seg = f"cap:{t['cap_tier']}"; keys.append((f'narrative rule {seg}', [v for s_, v in rules.items() if s_ == seg]))
        for key, names in keys:
            for v in names:
                res = (r.get('results') or {}).get(v)
                if not v or not res or (res[0] == 0.0 and 'skipped' in (res[1] or '')): continue
                out[key][v].append((r['t'], r['sym'], res[0]))
    return out


def proven(key):
    """True when the setup clears the proven bar (before the account loads: NIO only)."""
    if A is None: return key == 'NIO (SOL-down coin)'
    st = (A.get('setups') or {}).get(key); return bool(st and st['ok'])


def rule_for(key):
    """The shadow rule that proved a setup (when only its shadows proved it), else None."""
    st = (A or {}).get('setups', {}).get(key) if A else None
    return st.get('rule') if st and st['ok'] else None


def refresh(S, tw_rule, tw_c1, force=False):
    """Recheck which setups are proven (hourly): the main account's real trades by setup, and the shadow records."""
    if A is None or (not force and now() - A.get('setups_t', 0) < TA['every']): return
    try: rules = json.load(open(os.path.join(HERE, 'plan.json')))['flow_chaser'].get('narrative_rules') or {}
    except Exception: rules = {}
    real = collections.defaultdict(list)
    for t in S.get('trades') or []:
        stake = (t.get('feat') or {}).get('usd0') or t.get('usd0') or TA['stake_guess']
        real[setup_of(t['kind'], t.get('why'), t.get('feat'))].append((t['t_out'], t['sym'], t['pnl'] / stake))
    sh = _shadow_items(dict(rules, _tw=tw_rule), tw_c1)
    prev = A.get('setups') or {}
    old = {k for k, v in prev.items() if v['ok']}
    out = {}
    for key in set(real) | set(sh):
        ok1, s1, f1 = _bar(real.get(key, []))
        cands = [(v, *_bar(items), len(items)) for v, items in (sh.get(key) or {}).items()]   # (rule, ok, summary, size, n)
        okc = [c for c in cands if c[1]]
        v2, ok2, s2, f2, _ = (max(okc, key=lambda c: (c[3], c[4])) if okc else max(cands, key=lambda c: c[4]) if cands
                              else (None, False, None, 0.0, 0))
        since = (prev.get(key) or {}).get('since') if key in old else now()
        st = dict(ok=ok1 or ok2, frac=max(f1, f2), real=s1, shadow=(f'{v2}: {s2}' if s2 else None),
                  rule=v2 if (ok2 and not ok1) else None, since=since)
        after = [x for x in real.get(key, []) if x[0] >= (since or now())]   # real trades since it qualified: 10 losing ones end it
        if st['ok'] and not ok1 and len(after) >= 10 and sum(x[2] for x in after) < 0:
            st.update(ok=False, why=f'{len(after)} real trades since it qualified lost {sum(x[2] for x in after) * 100:+.0f}% in total')
        out[key] = st
    A['setups'] = out; A['setups_t'] = now()
    new = {k for k, v in out.items() if v['ok']}
    for k in new - old: ev(f"setup now proven: {k} (real: {out[k]['real']}; size {out[k]['frac']:.0%})")
    for k in old - new: ev(f"setup no longer proven, no new trades: {k}")
    save()


def on_buy(S, event, mint, p, buy_fill):
    """The main account just bought `mint` (position p): copy it when its setup is proven."""
    if A is None or not A.get('on', True): return
    key = setup_of(p['kind'], p.get('why'), p.get('feat'))
    st = (A.get('setups') or {}).get(key)
    if not st or not st['ok'] or mint in A['positions']: return
    if len(A['positions']) >= TA['slots']: ev(f"skip {p['sym']}: {TA['slots']} positions open"); return
    v = value()
    if v < TA['floor']:
        if A.get('on', True): ev(f"value ${v:,.2f} is under ${TA['floor']:,.0f}: the test failed, no new trades")
        return
    usd = round(min(A['cash'] - TA['fee'], min(st['frac'], 0.15 if p['kind'] == 'nio' else 1) * v), 2)      # 12-28: NIO's pool is small ($94k), $250 lost its edge
    if usd < 10: ev(f"skip {p['sym']}: ${A['cash']:.2f} cash"); return
    f = buy_fill(mint, usd)
    if not f: ev(f"skip {p['sym']}: no Jupiter route for ${usd:.0f}"); return
    if f['impact'] > TA['max_impact']: ev(f"skip {p['sym']}: price impact {f['impact'] * 100:.1f}% for ${usd:.0f}"); return
    A['cash'] -= usd + TA['fee']
    A['positions'][mint] = dict(sym=p['sym'], setup=key, t=now(), usd=usd, usd0=usd, units=f['units'], entry=f['price'], realized=-TA['fee'], mark=usd)
    msg = f"test account bought {p['sym']} ${usd:.0f} ({usd / v:.0%} of ${v:,.0f}) at {f['price']:.6g}, impact {f['impact'] * 100:.2f}% - {key}"
    ev(msg); event(S, msg); save()


def on_sell(S, event, mint, frac, px_unit, reason, sell_value):
    """The main account sold `frac` of `mint` at px_unit per coin: sell the same share here, quoted at our own size."""
    if A is None: return
    q = A['positions'].get(mint)
    if not q: return
    units = q['units'] * frac
    got, _ = sell_value(mint, units, q['usd'] * frac or 1.0)
    if got is None: got = (px_unit or 0) * units
    got = max(0.0, got - TA['fee'])
    stake = q['usd'] * frac; pnl = got - stake
    A['cash'] += got; q['units'] -= units; q['usd'] -= stake; q['realized'] += pnl; q['mark'] = q['units'] * (px_unit or 0)
    full = frac >= 0.999
    if full:
        A['trades'].append(dict(mint=mint, sym=q['sym'], setup=q['setup'], t_in=q['t'], t_out=now(), usd0=q['usd0'],
                                pnl=round(q['realized'], 2), reason=reason, hours=round((now() - q['t']) / 3600, 2), px_in=q['entry']))
        del A['positions'][mint]
    msg = f"test account sold {'all' if full else f'{frac:.0%}'} {q['sym']} ({reason}): ${got:.2f} back, P&L ${pnl:+.2f}; value ${value():,.2f}"
    ev(msg); event(S, msg); save()


def mark(S, event):
    """Value each copy at the main position's latest price; a copy whose main position is gone is closed at its last mark."""
    if A is None: return
    for mint, q in list(A['positions'].items()):
        p = (S.get('positions') or {}).get(mint)
        if p and p.get('units'):
            px = p['usd'] * (1 + p.get('last_ret', 0)) / p['units']; q['mark'] = q['units'] * px; q['px'] = px
        elif not p:
            px = q['mark'] / q['units'] if q['units'] else 0.0
            on_sell(S, event, mint, 1.0, px, 'main position gone', lambda *a, **k: (None, None))


def log_lines():
    """For live_paper_log.md."""
    if A is None: return [f"**Test account**: off ({_ERR['msg'] or 'not loaded'}).", '']
    v = value(); d = (now() - A['t0']) / 86400; tr = A['trades']; won = sum(t['pnl'] > 0 for t in tr)
    pace = ((v / A['capital']) ** (7 / d) - 1) * 100 if d >= 1 and v > 0 else None
    pr = [f"{k} (size {s['frac']:.0%}; real {s['real']}" + (f"; shadows {s['shadow']}" if s.get('shadow') and 'trades over' in s['shadow'] else '') + ')'
          for k, s in sorted((A.get('setups') or {}).items()) if s['ok']]
    L = [f"**Test account** (owner 12-14: a separate $1,000 that copies only PROVEN setups at bigger sizes; goal ${TA['goal']:,.0f} in about a week): "
         f"value ${v:,.2f} ({(v / A['capital'] - 1) * 100:+.1f}%) since {stamp(A['t0'])} ({d:.1f} days" + (f", {pace:+.0f}% a week at this pace" if pace is not None else '') + "), "
         f"cash ${A['cash']:,.2f}, {len(A['positions'])} open, closed trades {len(tr)}" + (f", won {won}, ${sum(t['pnl'] for t in tr):+,.2f}" if tr else '') + '.',
         'Proven setups now: ' + ('; '.join(pr) if pr else 'none') + '.']
    for m, q in A['positions'].items():
        L.append(f"- open {q['sym']} ({q['setup']}) since {stamp(q['t'])}: stake ${q['usd']:.0f}, now ${q.get('mark', q['usd']):.2f}")
    for t in tr[-5:]:
        L.append(f"- closed {t['sym']} ({t['setup']}) after {t['hours']}h: ${t['pnl']:+.2f} ({t['reason']})")
    return L + ['']


def audit_flags():
    """Read-only checks for audit.py: (level, message)."""
    out = []
    try: B = json.load(open(STATE))
    except Exception: return out
    if B.get('cash', 0) < -0.01: out.append(('HIGH', f"test account cash is negative (${B['cash']:.2f})"))
    S = {}
    try: S = json.load(open(os.path.join(OUT, 'live_paper.json')))
    except Exception: pass
    for m, q in (B.get('positions') or {}).items():
        if S and m not in (S.get('positions') or {}) and now() - q['t'] > 3600:
            out.append(('MED', f"test account holds {q['sym']} but the main account does not (its exit was not copied)"))
    v = B.get('cash', 0) + sum(q.get('mark', q['usd']) for q in (B.get('positions') or {}).values())
    real = B.get('capital', 1000) + sum(t['pnl'] for t in B.get('trades') or []) + sum(q.get('mark', q['usd']) - q['usd'] + q.get('realized', 0) for q in (B.get('positions') or {}).values())
    if abs(v - real) > 1.0: out.append(('MED', f"test account books do not add up: value ${v:,.2f} vs capital + P&L ${real:,.2f}"))
    return out


if __name__ == '__main__':
    load(); print('\n'.join(log_lines()))
    for k, s in sorted((A.get('setups') or {}).items()): print(('PROVEN ' if s['ok'] else '       ') + k, '|', s['real'], '|', s.get('shadow'))
