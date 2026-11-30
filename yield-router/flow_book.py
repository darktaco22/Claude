"""Paper 'flow chaser' book for tracker.py: chase legitimate coins where organic buyers outweigh sellers (1h-24h),
and bank every profit in USDC lending so only the original stake (minus losses) is ever at risk.

Config: plan.json -> flow_chaser. State: tracker_data/state.json -> flow. Runs once an hour, so stops are checked
hourly (real fills would be worse in fast drops).
"""
import json, os, time, datetime as dt
import flow_scanner as FS

DEFAULT = dict(capital=1000, max_positions=5, cost_per_side=0.003, stop=-0.08, take_profit=0.15, max_hours=24,
               min_ratio=1.15, max_day_gain=0.5, exit_ratio_1h=0.85)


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
    held = list(F['positions'])
    px = FS.prices(held) if held else {}
    # exits
    for m in held:
        p = F['positions'][m]; cur = px.get(m) or (rows.get(m) or {}).get('price')
        if not cur: continue
        ret = cur / p['entry'] - 1; age = (now - p['t']) / 3600; r = rows.get(m)
        why = ('stop-loss' if ret <= C['stop'] else 'take-profit' if ret >= C['take_profit'] else 'time limit' if age >= C['max_hours']
               else 'buying faded' if (r is None or (r['flow']['1h']['ratio'] < C['exit_ratio_1h'] and r['flow']['6h']['ratio'] < 1.0)) and age >= 1 else None)
        if not why: continue
        proceeds = p['usd'] * (1 + ret) * (1 - C['cost_per_side'])
        pnl = proceeds - p['usd']
        if pnl > 0:
            F['banked'] += pnl; F['working'] += p['usd']          # profit goes to USDC, stake returns to working capital
        else:
            F['working'] += proceeds                              # losses shrink the working capital
        F['trades'].append(dict(sym=p['sym'], mint=m, t_in=p['t'], t_out=now, entry=p['entry'], exit=cur, usd=p['usd'], pnl=round(pnl, 2), why=why))
        del F['positions'][m]
        msg = f"[flow] {why}: sold {p['sym']} {ret * 100:+.1f}% (${pnl:+.2f}" + (', banked in USDC)' if pnl > 0 else ')')
        notes.append(msg); alert and alert('ladder', msg)
    # entries
    slots = C['max_positions'] - len(F['positions'])
    cands = [r for r in s['rows'] if r['consistent'] and r['mint'] not in F['positions'] and r['flow']['1h']['price'] > 0
             and r['flow']['24h']['price'] < C['max_day_gain'] * 100 and all(r['flow'][w]['ratio'] >= C['min_ratio'] for w in FS.WINDOWS)]
    for r in cands[:max(0, slots)]:
        usd = min(F['working'], C['capital'] / C['max_positions'])
        if usd < 10: break
        F['working'] -= usd
        F['positions'][r['mint']] = dict(sym=r['sym'], t=now, entry=r['price'] * (1 + C['cost_per_side']), usd=usd,
                                         ratios=[round(r['flow'][w]['ratio'], 2) for w in FS.WINDOWS])
        msg = f"[flow] bought {r['sym']} ${usd:.0f} at {r['price']:.4g} (organic buy/sell 1h {r['flow']['1h']['ratio']:.2f}, 6h {r['flow']['6h']['ratio']:.2f}, 24h {r['flow']['24h']['ratio']:.2f})"
        notes.append(msg); alert and alert('ladder', msg)
    pos_val = sum(p['usd'] * ((px.get(m) or p['entry']) / p['entry']) for m, p in F['positions'].items())
    F['hist'] = (F['hist'] + [[now, round(F['working'] + F['banked'] + pos_val, 2)]])[-24 * 120:]
    F['_view'] = dict(n_legit=len(s['rows']), n_consistent=sum(r['consistent'] for r in s['rows']), pos_val=pos_val,
                      top=[(r['sym'], r['flow']['1h']['ratio'], r['flow']['6h']['ratio'], r['flow']['24h']['ratio'], r['consistent']) for r in s['rows'][:8]])
    return notes


def lines(state):
    F = state.get('flow'); C = cfg()
    if not F: return ['not started']
    v = F['_view']; total = F['working'] + F['banked'] + v['pos_val']
    tr = F['trades']; wins = [t for t in tr if t['pnl'] > 0]
    days = max(1e-9, (F['last_t'] - F['started']) / 86400)
    out = [f"**${total:,.2f}** from ${C['capital']:,.0f}: working ${F['working']:,.2f}, in positions ${v['pos_val']:,.2f}, "
           f"**banked in USDC ${F['banked']:,.2f}**" + (f", avg ${(total - C['capital']) / days:+.2f}/day" if days >= 1 else '') + '.',
           f"Closed trades {len(tr)}" + (f", won {len(wins)} ({len(wins) / len(tr) * 100:.0f}%), total P&L ${sum(t['pnl'] for t in tr):+.2f}" if tr else '') + '.',
           f"Rules: legit coins with organic buy/sell >= {C['min_ratio']} in 1h, 6h and 24h, price rising this hour, not up >{C['max_day_gain'] * 100:.0f}% in 24h; "
           f"exit at {C['stop'] * 100:.0f}% / +{C['take_profit'] * 100:.0f}% / {C['max_hours']}h / buying fades. "
           f"Now: {v['n_legit']} coins pass the legitimacy checks, {v['n_consistent']} with consistent buy pressure.", '']
    if F['positions']:
        out += ['| Holding | Bought | $ | Entry buy/sell (1h, 6h, 24h) |', '|---|---|---|---|']
        for m, p in F['positions'].items():
            out.append(f"| {p['sym']} | {dt.datetime.fromtimestamp(p['t'], dt.timezone.utc):%m-%d %H:00} | ${p['usd']:.0f} | {', '.join(map(str, p['ratios']))} |")
        out.append('')
    out += ['| Top flow now | buy/sell 1h | 6h | 24h | consistent |', '|---|---|---|---|---|']
    out += [f"| {s} | {a:.2f} | {b:.2f} | {c:.2f} | {'yes' if k else ''} |" for s, a, b, c, k in v['top']]
    if tr:
        out += ['', 'Last trades: ' + '; '.join(f"{t['sym']} {t['why']} ${t['pnl']:+.2f}" for t in tr[-6:])]
    return out
