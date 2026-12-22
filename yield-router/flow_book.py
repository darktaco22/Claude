"""Paper 'flow chaser' book for tracker.py: chase legitimate coins where organic buyers outweigh sellers (1h-24h),
and bank every profit in USDC lending so only the original stake (minus losses) is ever at risk.

Config: plan.json -> flow_chaser. State: tracker_data/state.json -> flow. Runs once an hour, so stops are checked
hourly (real fills would be worse in fast drops).
"""
import json, os, time, datetime as dt
import flow_scanner as FS

DEFAULT = dict(capital=1000, max_positions=5, cost_per_side=0.003, stop=-0.15, take_profit=0.25, take_profit_2=0.50, max_hours=72,
               min_ratio=1.15, min_attention=2, max_day_gain=0.5, exit_ratio_1h=0.85, feed_every_days=7, min_hot=4,
               narrative_slots=5, narrative_usd=50, narrative_stop=-0.25, narrative_max_hours=24)


def market_hot(min_others=4):
    """Backtest filter (runner_regime.py): trade only when SOL is above its 20-day average AND at least `min_others`
    memecoins gave a trending signal in the last 48h (Hyperliquid hourly candles). Returns (ok, why)."""
    try:
        import runner_targets as RT
        sol = RT.hourly('SOL')
        ma = sum(x[3] for x in sol[-481:-1]) / 480; sol_up = sol[-1][3] > ma
        n = len(sol); hot = set()
        for c in RT.COINS:
            C = RT.hourly(c)
            if len(C) > 24 * 9 and any(i >= len(C) - 48 for i in RT.signals(C)): hot.add(c)
        ok = sol_up and len(hot) >= min_others
        return ok, f"SOL ${sol[-1][3]:.2f} vs 20-day avg ${ma:.2f} ({'up' if sol_up else 'DOWN'}); memecoins trending in 48h: {len(hot)} ({', '.join(sorted(hot)) or 'none'})"
    except Exception as e:
        return False, f'market check failed: {e}'


def cfg():
    try:
        return {**DEFAULT, **json.load(open(os.path.join(FS.HERE, 'plan.json'))).get('flow_chaser', {})}
    except Exception:
        return DEFAULT


def run(state, lend_apy, alert=None):
    C = cfg(); now = int(time.time()) // 3600 * 3600; notes = []
    F = state.setdefault('flow', dict(started=now, last_t=now, working=C['capital'], banked=0.0, positions={}, trades=[], hist=[]))
    hours = max(0, min(6, (now - F['last_t']) // 3600)); F['last_t'] = now
    F['banked'] *= (1 + lend_apy / (24 * 365)) ** hours
    s = FS.scan(); FS.save(s, os.path.join(FS.HERE, 'tracker_data', 'flow_snapshots.jsonl'))
    rows = {r['mint']: r for r in s['rows']}
    try:
        import social_scan
        soc = social_scan.scan({m: (r['sym'], r.get('name')) for m, r in rows.items()})
        att = {x['mint']: x for x in soc['rows']}
    except Exception as e:
        print('social scan:', e); soc, att = {'rows': []}, {}
    for m, r in rows.items():
        a = att.get(m, {}); r['attention'] = a.get('attention', 0); r['att_detail'] = a
    held = list(F['positions'])
    px = FS.prices(held) if held else {}
    # exits
    for m in held:
        p = F['positions'][m]; cur = px.get(m) or (rows.get(m) or {}).get('price')
        if not cur: continue
        ret = cur / p['entry'] - 1; age = (now - p['t']) / 3600; r = rows.get(m)
        if not p.get('half') and ret >= C['take_profit']:          # sell half at the first target, bank it, stop -> entry
            half = p['usd'] / 2; proceeds = half * (1 + ret) * (1 - C['cost_per_side']); pnl = proceeds - half
            F['banked'] += max(0, pnl); F['working'] += half + min(0, pnl); p['usd'] -= half; p['half'] = True; p['realized'] = pnl
            msg = f"[flow] +{ret * 100:.0f}%: sold half of {p['sym']} (${pnl:+.2f} banked in USDC); rest rides to +{C['take_profit_2'] * 100:.0f}% with its stop at entry"
            notes.append(msg); alert and alert('ladder', msg); continue
        flow_trade = p.get('kind', 'flow') == 'flow'    # narrative coins aren't in the flow scan, so no 'buying faded' exit
        p['peak'] = max(p.get('peak', 0.0), ret)
        trail = C.get('trail') if flow_trade else None  # runners: after the first target the rest trails 10% off its best price (exit_grid.py)
        stop = (max(0.0, p['peak'] - trail * (1 + p['peak'])) if trail else 0.0) if p.get('half') else p.get('stop', C['stop'])
        why = (('trailing stop' if trail else 'stop at entry') if p.get('half') and ret <= stop else 'stop-loss' if ret <= stop
               else 'second target' if not trail and ret >= C['take_profit_2']
               else 'time limit' if age >= p.get('max_h', C['max_hours'])
               else 'buying faded' if flow_trade and not p.get('half') and (r is None or (r['flow']['1h']['ratio'] < C['exit_ratio_1h'] and r['flow']['6h']['ratio'] < 1.0)) and age >= 1 else None)
        if not why: continue
        proceeds = p['usd'] * (1 + ret) * (1 - C['cost_per_side'])
        pnl = proceeds - p['usd'] + p.get('realized', 0)
        proceeds_pnl = proceeds - p['usd']
        if proceeds_pnl > 0:
            F['banked'] += proceeds_pnl; F['working'] += p['usd']   # profit goes to USDC, stake returns to working capital
        else:
            F['working'] += proceeds                                # losses shrink the working capital
        F['trades'].append(dict(sym=p['sym'], mint=m, t_in=p['t'], t_out=now, entry=p['entry'], exit=cur, usd=p['usd'], pnl=round(pnl, 2), why=why))
        del F['positions'][m]
        msg = f"[flow] {why}: sold {p['sym']} {ret * 100:+.1f}% (${pnl:+.2f}" + (', banked in USDC)' if pnl > 0 else ')')
        notes.append(msg); alert and alert('ladder', msg)
    # entries (no re-buying a coin sold in the last 24h)
    recent = {t['mint'] for t in F['trades'] if now - t['t_out'] < 24 * 3600}
    slots = C['max_positions'] - sum(1 for p in F['positions'].values() if p.get('kind', 'flow') == 'flow')
    # runners: legit, organic buyers ahead in 1h and 6h (not net selling over 24h), more buyers than sellers, price rising
    # this hour but not already up > max_day_gain in 24h, and on at least min_attention trending / social / news sources
    cands = [r for r in s['rows'] if r['mint'] not in F['positions'] and r['mint'] not in recent and r['flow']['1h']['price'] > 0 and r['flow']['1h']['net_buyers'] > 0
             and r['flow']['24h']['price'] < C['max_day_gain'] * 100 and r['flow']['1h']['ratio'] >= C['min_ratio']
             and r['flow']['6h']['ratio'] >= C['min_ratio'] and r['flow']['24h']['ratio'] >= 1.0 and r['attention'] >= C['min_attention']]
    cands.sort(key=lambda r: -(r['score'] + 0.3 * min(r['attention'], 6)))
    hot, why_hot = market_hot(C['min_hot']); F['market'] = why_hot
    try:                                     # only coins tied to what has attention: name stem of a top-25 topic
        import narrative_scan, theme_linker
        nar = narrative_scan.scan()
    except Exception as e:
        print('narrative scan:', e); nar = dict(topics=[], picks=[])
    state['last_topics'] = [{k: t.get(k) for k in ('topic', 'score', 'sources', 'negative', 'tone', 'mentions')} for t in nar['topics'][:40]]
    st = theme_linker.stems([t['topic'] for t in nar['topics'][:25]]) if nar['topics'] else {}
    for r in cands: r['topic'] = theme_linker.theme_of(r.get('name') or '', r['sym'], st) if st else None
    cands = [r for r in cands if r['topic']]
    if not hot: cands = []   # manage open trades, but no new entries in a cold market
    for r in cands[:max(0, slots)]:
        usd = min(F['working'], C['capital'] / C['max_positions'])
        if usd < 10: break
        F['working'] -= usd
        F['positions'][r['mint']] = dict(sym=r['sym'], t=now, entry=r['price'] * (1 + C['cost_per_side']), usd=usd,
                                         ratios=[round(r['flow'][w]['ratio'], 2) for w in FS.WINDOWS])
        msg = (f"[flow] bought {r['sym']} ${usd:.0f} at {r['price']:.4g} (topic '{r['topic']}'; organic buy/sell 1h {r['flow']['1h']['ratio']:.2f}, 6h {r['flow']['6h']['ratio']:.2f}, "
               f"24h {r['flow']['24h']['ratio']:.2f}; attention {r['attention']}: {', '.join(r['att_detail'].get('lists', [])[:4])})")
        notes.append(msg); alert and alert('ladder', msg)
    # narrative sleeve: coins themed on today's news / social topics, new coins included, that pass the organic checks.
    # Not gated by the hot-market filter (news moves on its own); smaller size, wider stop, 24h max.
    n_open = sum(1 for p in F['positions'].values() if p.get('kind') == 'narrative')
    for p in [x for x in nar['picks'] if x['ok'] and x['mint'] not in F['positions'] and x['mint'] not in recent and (x['chg1h'] or 0) > 0 and (x['chg24h'] or 0) < 150 and x['topic'] != 'revival']:
        if n_open >= C['narrative_slots']: break
        usd = min(F['working'], C['narrative_usd'])
        if usd < 10 or not p['price']: break
        F['working'] -= usd; n_open += 1
        F['positions'][p['mint']] = dict(sym=p['sym'], t=now, entry=p['price'] * (1 + C['cost_per_side']), usd=usd, kind='narrative',
                                         topic=p['topic'], stop=C['narrative_stop'], max_h=C['narrative_max_hours'], ratios=[round(p['ratio1h'], 2)])
        msg = (f"[narrative] bought {p['sym']} ${usd:.0f} at {p['price']:.4g}: topic '{p['topic']}', age {p['age_h']:.0f}h, "
               f"{p['holders']} holders, {p['buyers1h']} organic buyers in 1h, buy/sell {p['ratio1h']:.2f}")
        notes.append(msg); alert and alert('ladder', msg)
    if C.get('feed', True) and F['banked'] >= 5 and now - F.get('last_feed', F['started']) >= C['feed_every_days'] * 86400:   # owner 12-22: off (long-term stays $1,000)
        books = (state.get('plan') or {}).get('books') or {}
        if books:
            amt = F['banked']; each = amt / len(books)
            for B in books.values(): B['reserve'] += each; B['capital'] += each
            F['banked'] = 0.0; F['fed'] = F.get('fed', 0) + amt; F['last_feed'] = now
            msg = f"[flow] fed ${amt:,.2f} of banked profit into the {len(books)} long-term books (${each:,.2f} each, added to their reserves)"
            notes.append(msg); alert and alert('reserve', msg)
    pos_val = sum(p['usd'] * ((px.get(m) or p['entry']) / p['entry']) for m, p in F['positions'].items())
    F['hist'] = (F['hist'] + [[now, round(F['working'] + F['banked'] + pos_val, 2)]])[-24 * 120:]
    F['_view'] = dict(n_legit=len(s['rows']), n_consistent=sum(r['consistent'] for r in s['rows']), pos_val=pos_val,
                      top=[(r['sym'], r['flow']['1h']['ratio'], r['flow']['6h']['ratio'], r['flow']['24h']['ratio'], r['attention']) for r in s['rows'][:8]],
                      social=[(x['sym'], x['attention'], x['news'], x['telegram'], ', '.join(x['lists'][:3])) for x in soc['rows'][:8]],
                      topics=[(t['topic'], t['score'], ', '.join(t['sources'])) for t in nar['topics'][:10]],
                      nar_ok=[(p['sym'], p['topic'], p['age_h'], p['holders'], p['ratio1h']) for p in nar['picks'] if p['ok']][:8],
                      nar_found=len(nar['picks']))
    return notes


def lines(state):
    F = state.get('flow'); C = cfg()
    if not F: return ['not started']
    v = F['_view']; total = F['working'] + F['banked'] + v['pos_val']
    tr = F['trades']; wins = [t for t in tr if t['pnl'] > 0]
    days = max(1e-9, (F['last_t'] - F['started']) / 86400)
    out = [f"**${total:,.2f}** from ${C['capital']:,.0f}: working ${F['working']:,.2f}, in positions ${v['pos_val']:,.2f}, "
           f"**banked in USDC ${F['banked']:,.2f}**, fed into the long-term books so far ${F.get('fed', 0):,.2f}"
           + (f", avg ${(total + F.get('fed', 0) - C['capital']) / days:+.2f}/day" if days >= 1 else '') + '.',
           f"Closed trades {len(tr)}" + (f", won {len(wins)} ({len(wins) / len(tr) * 100:.0f}%), total P&L ${sum(t['pnl'] for t in tr):+.2f}" if tr else '') + '.',
           f"Rules: legit coins with organic buy/sell >= {C['min_ratio']} in 1h and 6h (>= 1 in 24h), price rising this hour, not up >{C['max_day_gain'] * 100:.0f}% in 24h, "
           f"on >= {C['min_attention']} trending/social/news sources. Exit: {C['stop'] * 100:.0f}% stop; half at +{C['take_profit'] * 100:.0f}% (stop -> entry), rest at +{C['take_profit_2'] * 100:.0f}%; {C['max_hours']}h max. "
           f"Banked profit feeds the long-term books every {C['feed_every_days']} days. "
           f"New buys only in a hot market: {F.get('market', '?')}. "
           f"Now: {v['n_legit']} coins pass the legitimacy checks, {v['n_consistent']} with consistent buy pressure.", '']
    if F['positions']:
        out += ['| Holding | Type | Bought | $ | Why |', '|---|---|---|---|---|']
        for m, p in F['positions'].items():
            why = f"topic '{p.get('topic')}'" if p.get('kind') == 'narrative' else 'organic buy/sell ' + ', '.join(map(str, p['ratios']))
            out.append(f"| {p['sym']} | {p.get('kind', 'flow')} | {dt.datetime.fromtimestamp(p['t'], dt.timezone.utc):%m-%d %H:00} | ${p['usd']:.0f} | {why} |")
        out.append('')
    out += ['**Today\'s topics** (news, Telegram, Google Trends, CoinGecko, X via J7): ' + '; '.join(f"{t} ({', '.join(s.split(', ')[:3])})" for t, sc, s in v.get('topics', [])),
            '', f"Coins themed on those topics: {v.get('nar_found', 0)} found, {len(v.get('nar_ok', []))} pass the organic / safety checks for new coins"
            + (': ' + '; '.join(f"{s} ('{t}', {a:.0f}h old, {h} holders, buy/sell {r:.2f})" for s, t, a, h, r in v['nar_ok']) if v.get('nar_ok') else '.')
            + f" Narrative sleeve: up to {C['narrative_slots']} x ${C['narrative_usd']}, {C['narrative_stop'] * 100:.0f}% stop, half at +25%, rest at +50%, {C['narrative_max_hours']}h max.", '']
    out += ['| Top organic flow now | buy/sell 1h | 6h | 24h | attention |', '|---|---|---|---|---|']
    out += [f"| {s} | {a:.2f} | {b:.2f} | {c:.2f} | {k} |" for s, a, b, c, k in v['top']]
    out += ['', '| Most attention now (any token) | score | news | Telegram | trending lists |', '|---|---|---|---|---|']
    out += [f"| {s} | {a} | {n} | {t} | {l} |" for s, a, n, t, l in v.get('social', [])]
    out += ['', 'Backtest (runner_portfolio.py / runner_regime.py, 16 memecoins, 208 days, $1,000): 10 slots with the hot-market filter '
                '+$225 (+$1.08/day, 50 trades); without the filter -$3. Losing stretches happen (May-Aug 2026 lost money with every exit rule).']
    if tr:
        out += ['', 'Last trades: ' + '; '.join(f"{t['sym']} {t['why']} ${t['pnl']:+.2f}" for t in tr[-6:])]
    return out
