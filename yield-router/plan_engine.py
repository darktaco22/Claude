"""Plan layer for tracker.py: lending reserve, multi-coin hedged stacks, buy ladders, watchlist, alerts. Paper only.

Reads plan.json. State lives in tracker_data/state.json under 'plan'.
"""
import json, os, sys, time, subprocess, urllib.request, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'tracker_data')
COST, TRANSFER = 0.001, 1.0
LEV_LO, LEV_HI, LEV_LIQ = 1.5, 3.0, 8.0


def load_plan():
    p = json.load(open(os.path.join(HERE, 'plan.json')))
    sh = p['shares']; tot = sh['lending_reserve'] + sh['gap_hedge'] + sum(sh['stacks'].values())
    if abs(tot - 1) > 1e-6: raise SystemExit(f'plan.json shares add to {tot:.3f}, not 1.0')
    return p


def curl_json(url, body=None):
    cmd = ['curl', '-s', '-m', '60', '-A', 'Mozilla/5.0']
    if body is not None: cmd += ['-H', 'Content-Type: application/json', '-d', json.dumps(body)]
    r = subprocess.run(cmd + [url], capture_output=True, text=True)
    return json.loads(r.stdout)


# ---------- alerts ----------
def alert(plan, kind, text, sent):
    sent.append(text)
    url = os.environ.get('ALERT_WEBHOOK_URL')
    if not url or kind not in plan.get('alerts', {}).get('on', []): return
    try:
        req = urllib.request.Request(url, data=json.dumps({'content': text, 'text': text}).encode(),
                                     headers={'Content-Type': 'application/json'})
        urllib.request.urlopen(req, timeout=20)
    except Exception as e:
        print('alert failed:', e, file=sys.stderr)


# ---------- live inputs ----------
def lending_rate():
    """Median APY of large Solana USDC lending pools on Kamino / Jupiter Lend (DefiLlama), cached 12h."""
    f = os.path.join(OUT, 'lend_rate.json')
    try:
        r = json.load(open(f))
        if time.time() - r.get('ts', 0) < 12 * 3600: return r
    except Exception:
        pass
    try:
        d = curl_json('https://yields.llama.fi/pools')['data']
        pools = [p for p in d if p['chain'] == 'Solana' and p['symbol'] == 'USDC' and p['project'] in ('kamino-lend', 'jupiter-lend')
                 and (p.get('tvlUsd') or 0) > 40e6 and p.get('apy')]
        r = dict(apy=statistics.median(p['apy'] for p in pools) / 100,
                 pools=[f"{p['project']} {p.get('poolMeta') or ''} {p['apy']:.2f}% (${p['tvlUsd'] / 1e6:.0f}M)" for p in pools])
    except Exception as e:
        print('lending rate:', e, file=sys.stderr); r = dict(apy=0.05, pools=['fallback 5%'])
    r['ts'] = time.time(); os.makedirs(OUT, exist_ok=True); json.dump(r, open(f, 'w'))
    return r


def spot_prices(plan):
    mints = {s: c['mint'] for s, c in plan['ladders'].items() if not s.startswith('_')}
    try:
        pairs = curl_json('https://api.dexscreener.com/tokens/v1/solana/' + ','.join(mints.values()))
    except Exception as e:
        print('dexscreener:', e, file=sys.stderr); return {}
    best = {}
    for p in pairs:
        a = p['baseToken']['address']; liq = (p.get('liquidity') or {}).get('usd', 0)
        if a in mints.values() and p.get('priceUsd') and liq > best.get(a, (0, 0))[0]:
            best[a] = (liq, float(p['priceUsd']))
    return {s: best[m][1] for s, m in mints.items() if m in best}


def watchlist():
    f = os.path.join(OUT, 'screen.json')
    try:
        w = json.load(open(f)); fresh = isinstance(w, dict) and time.time() - w.get('ts', 0) < 20 * 3600
    except Exception:
        w, fresh = None, False
    if not fresh:
        try:
            import io, contextlib, resilience_screen as R
            with contextlib.redirect_stdout(io.StringIO()): R.main()
            src = os.path.join(HERE, 'data', 'screen.json')
            if os.path.exists(src):
                w = dict(ts=time.time(), rows=json.load(open(src))); json.dump(w, open(f, 'w'))
        except Exception as ex:
            print('watchlist:', ex, file=sys.stderr)
    return (w or {}).get('rows', []) if isinstance(w, dict) else (w or [])


def stage_count(st_fired):
    return len(st_fired)


# ---------- the plan ----------
def init(plan, state, t, hl, spot):
    cap = plan['capital']; sh = plan['shares']
    P = dict(started=t, last_t=t, reserve=cap * sh['lending_reserve'], reserve_interest=0.0, stacks={}, ladder={}, fired={},
             events=[], hist=[])
    for sym, share in sh['stacks'].items():
        c = hl.get(sym)
        if not c: continue
        p = c['px']; usd = cap * share
        coin = usd * 2 / 3 / p * (1 - COST)
        P['stacks'][sym] = dict(coin=coin, short=coin, margin=usd / 3, hedge=1.0, last_px=p, start_px=p, start_usd=usd,
                               liqs=0, moves=0, spot_added=0.0)
    state['plan'] = P
    return P


def stage_update(plan, P, notes):
    """Read daily stage signals (bottom_signals.py) and apply the ordered rule."""
    try:
        b = json.load(open(os.path.join(OUT, 'bottom_now.json')))
    except Exception:
        return 0
    s, r, fd = b['signals'], b['readings'], P['fired']
    new = []
    if 'cap' not in fd and (s['MVRV < 1'] or s['Funding capitulation (< -5%/yr)']): fd['cap'] = b['date']; new.append('capitulation')
    if 'infl' not in fd and s['Inflation falling (CPI 6m chg < -1)']: fd['infl'] = b['date']; new.append('inflation clearly falling')
    if 'reclaim' not in fd and 'cap' in fd and b['price'] > r['ma200d'] and r.get('below_days_prev', 0) >= 30:
        fd['reclaim'] = b['date']; new.append('BTC back above its 200-day average')
    for n in new:
        alert(plan, 'stage', f"[plan] Reversal stage fired: {n} ({len(fd)}/3). Hedges drop to {1 - len(fd) / 3:.0%}.", notes)
    return len(new)


def update_stacks(plan, P, hl, hours, notes):
    want = round(1 - len(P['fired']) / 3, 6)
    for sym, st in P['stacks'].items():
        c = hl.get(sym)
        if not c: continue
        p, f = c['px'], c['funding_h']
        if hours:
            st['coin'] *= (1 + plan['stack_staking_apy'].get(sym, 0) / (24 * 365)) ** hours
            st['margin'] += -st['short'] * (p - st['last_px']) + st['short'] * p * f * hours
        st['last_px'] = p
        if want < st['hedge'] - 1e-6: st['hedge'] = want if want > 1e-3 else 0.0
        if st['short'] > 0 and st['short'] * p / max(st['margin'], 1e-9) > LEV_LIQ:
            st['liqs'] += 1; st['margin'] = 0; st['short'] = 0
            alert(plan, 'liquidation', f"[plan] {sym} short liquidated (paper) at ${p:.4g}. Rebuilding the hedge from the coin side.", notes)
        total = st['coin'] * p + st['margin']; target = st['hedge'] * st['coin']
        lev = st['short'] * p / st['margin'] if st['short'] > 0 and st['margin'] > 0 else 0
        if st['hedge'] > 0 and (lev > LEV_HI or lev < LEV_LO or abs(st['short'] - target) > 0.05 * st['coin']):
            new_val = total / (1 + st['hedge'] / 2); delta = new_val - st['coin'] * p
            st['coin'] += (delta - abs(delta) * COST) / p; st['margin'] = total - new_val - TRANSFER
            st['short'] = st['hedge'] * st['coin']; st['moves'] += 1
            notes.append(f"{sym} stack {'bought' if delta > 0 else 'sold'} {abs(delta) / p:.4g} to rebalance")
        elif st['hedge'] == 0 and (st['margin'] > 1 or st['short'] > 0):
            st['coin'] += max(0, st['margin']) * (1 - COST) / p; st['margin'] = 0; st['short'] = 0


def update_reserve(plan, P, rate, hours, new_stages, hl, notes):
    if hours:
        gain = P['reserve'] * rate['apy'] / (24 * 365) * hours
        P['reserve'] += gain; P['reserve_interest'] += gain
    if new_stages and plan['reserve'].get('deploy_on_stage'):
        floor = plan['capital'] * plan['reserve']['floor_share']
        for _ in range(new_stages):
            spend = max(0.0, (P['reserve'] - floor) / max(1, 4 - len(P['fired'])))
            if spend < 5: break
            stacks = plan['shares']['stacks']; tot = sum(stacks.values())
            for sym, share in stacks.items():
                if sym in P['stacks'] and sym in hl:
                    usd = spend * share / tot; px = hl[sym]['px']
                    P['stacks'][sym]['coin'] += usd * (1 - COST) / px; P['stacks'][sym]['spot_added'] += usd
            P['reserve'] -= spend
            alert(plan, 'reserve', f"[plan] Stage buy: ${spend:,.0f} from the lending reserve into " + ', '.join(stacks) + ' (unhedged).', notes)


def update_ladders(plan, P, spot, notes):
    for sym, cfg in plan['ladders'].items():
        if sym.startswith('_') or sym not in spot: continue
        L = P['ladder'].setdefault(sym, dict(units=0.0, spent=0.0, filled=[]))
        trig = cfg.get('sol_trigger', [])
        for i, lvl in enumerate(cfg['levels']):
            sol_hit = i < len(trig) and spot.get('SOL') is not None and spot['SOL'] <= trig[i]
            if lvl in L['filled'] or (spot[sym] > lvl and not sol_hit): continue
            why = f"level {lvl}" if spot[sym] <= lvl else f"SOL hit ${trig[i]}"
            usd = min(cfg['usd_each'], P['reserve'] - plan['capital'] * plan['reserve']['floor_share'])
            if usd < 1:
                notes.append(f'{sym} ladder level {lvl} hit but the reserve is at its floor'); L['filled'].append(lvl); continue
            L['units'] += usd * (1 - COST) / spot[sym]; L['spent'] += usd; P['reserve'] -= usd; L['filled'].append(lvl)
            alert(plan, 'ladder', f"[plan] Ladder buy: {sym} at ${spot[sym]:.4g} ({why}), ${usd:.0f} from the reserve.", notes)


def run(state, snap, gap_equity):
    """Called once per hour by tracker.py after the gap-hedge update."""
    plan = load_plan(); notes = []
    hl = snap.get('hl', {}); spot = spot_prices(plan); rate = lending_rate()
    P = state.get('plan') or init(plan, state, snap['t'], hl, spot)
    hours = max(0, min(6, (snap['t'] - P['last_t']) // 3600)); P['last_t'] = snap['t']
    new = stage_update(plan, P, notes)
    update_stacks(plan, P, hl, hours, notes)
    update_reserve(plan, P, rate, hours, new, hl, notes)
    update_ladders(plan, P, spot, notes)
    for sym, L in P['ladder'].items(): L['value'] = L['units'] * spot.get(sym, 0)
    stack_val = {s: st['coin'] * hl[s]['px'] + st['margin'] for s, st in P['stacks'].items() if s in hl}
    total = P['reserve'] + gap_equity + sum(stack_val.values()) + sum(L.get('value', 0) for L in P['ladder'].values())
    P['hist'] = (P['hist'] + [[snap['t'], round(total, 2)]])[-24 * 120:]
    P['events'] = (P['events'] + [[snap['t'], n] for n in notes])[-200:]
    P['_view'] = dict(spot=spot, rate=rate, stack_val=stack_val, total=total, gap=gap_equity)
    return notes


def lines(state, snap):
    P = state.get('plan')
    if not P: return ['not started']
    plan = load_plan(); v = P['_view']; hl = snap.get('hl', {})
    days = max(1e-9, (P['last_t'] - P['started']) / 86400)
    out = [f"**Total ${v['total']:,.2f}** from ${plan['capital']:,.0f}"
           + (f", avg **${(v['total'] - plan['capital']) / days:+.2f}/day** over {days:.1f} days." if days >= 1 else f" ({days * 24:.0f} hours in; $/day shown after day 1).")
           + f" Reversal stages fired: {len(P['fired'])}/3 ({', '.join(f'{k} {d}' for k, d in P['fired'].items()) or 'none'}).", '',
           '| Part | Value | What it holds |', '|---|---|---|',
           f"| Lending reserve | ${P['reserve']:,.2f} | USDC at {v['rate']['apy'] * 100:.2f}% (median of {len(v['rate']['pools'])} large Kamino/Jupiter Lend pools); +${P['reserve_interest']:.2f} earned |",
           f"| Funding-gap hedge | ${v['gap']:,.2f} | see Positions below |"]
    for sym, st in P['stacks'].items():
        c = hl.get(sym)
        if not c: continue
        unhedged = st['start_usd'] / st['start_px'] * c['px']
        out.append(f"| {sym} hedged stack | ${v['stack_val'].get(sym, 0):,.2f} | **{st['coin']:.4g} {sym}**, short {st['short']:.4g}, hedge {st['hedge']:.0%}, "
                   f"funding on short {c['funding_h'] * 24 * 365 * 100:+.0f}%/yr; unhedged would be ${unhedged:,.2f} |")
    for sym, L in P['ladder'].items():
        if L['spent']:
            out.append(f"| {sym} ladder | ${L.get('value', 0):,.2f} | {L['units']:.4g} {sym} bought for ${L['spent']:.0f} (levels {L['filled']}) |")
    out += ['', '**Ladder levels** (unhedged buys from the reserve, DexScreener spot price):', '']
    for sym, cfg in plan['ladders'].items():
        if sym.startswith('_'): continue
        px = v['spot'].get(sym); done = P['ladder'].get(sym, {}).get('filled', [])
        lv = ', '.join(f"{'~~' if l in done else ''}{l}{'~~' if l in done else ''} ({(l / px - 1) * 100:+.0f}%)" if px else str(l) for l in cfg['levels'])
        tr = f"; also fires when SOL hits {', '.join('$%g' % x for x in cfg['sol_trigger'])}" if cfg.get('sol_trigger') else ''
        out.append(f"- {sym} ${px:.4g}: {lv}, ${cfg['usd_each']} each{tr}" if px else f"- {sym}: price unavailable")
    ev = P['events'][-8:]
    if ev:
        from datetime import datetime, timezone
        out += ['', '**Recent events:**', ''] + [f"- {datetime.fromtimestamp(t, timezone.utc):%m-%d %H:00} {n}" for t, n in ev]
    return out


def supports_now():
    f = os.path.join(OUT, 'supports.json')
    try:
        w = json.load(open(f)); fresh = time.time() - w.get('ts', 0) < 20 * 3600
    except Exception:
        w, fresh = None, False
    if not fresh:
        try:
            import io, contextlib, support_levels as S
            with contextlib.redirect_stdout(io.StringIO()): S.main()
            src = os.path.join(HERE, 'data', 'supports.json')
            if os.path.exists(src): w = dict(ts=time.time(), rows=json.load(open(src))); json.dump(w, open(f, 'w'))
        except Exception as ex:
            print('supports:', ex, file=sys.stderr)
    return (w or {}).get('rows', {})


def support_lines():
    s = supports_now()
    if not s: return ['unavailable']
    out = ['Strongest support in each band below the price, recomputed daily (support_levels.py). Ladder levels in plan.json stay fixed.',
           'Backtest since 2023: support held clearly better than random levels for BTC (98% vs 63%) and ZEC (88% vs 76%), '
           'a little for PYTH, and no better than random for SOL, JUP and PUMP. Treat these as buy zones, not floors.', '',
           '| Token | Price | Near (5-20%) | Mid (20-40%) | Deep (40-65%) | Moves with SOL (beta, corr) |', '|---|---|---|---|---|---|']
    for sym, r in s.items():
        cells = [f"{c['level']:.4g} ({(c['level'] / r['price'] - 1) * 100:+.0f}%){' *' if c['score'] == 0 else ''}" for c in r['levels']]
        bc = f"{r['beta']:.2f}, {r['corr']:.2f}" if r.get('beta') is not None else '-'
        out.append(f"| {sym} | {r['price']:.4g} | " + ' | '.join(cells) + f" | {bc} |")
    out += ['', '\\* no trading history in that band (midpoint shown).']
    return out


def watch_lines():
    w = watchlist()
    if not w: return ['unavailable']
    pct = lambda x: f'{x * 100:+.0f}%' if x is not None else '-'
    out = ['Bear-market resilience of Solana tokens (resilience_screen.py, refreshed daily). Higher score = held up better vs SOL, '
           'smaller drop from the 12-month high, steadier, real revenue.', '',
           '| Token | Price | 180d vs SOL | 90d vs SOL | From 12m high | Revenue 30d | Perp | Score |', '|---|---|---|---|---|---|---|---|']
    for o in w:
        out.append(f"| {o['sym']} | {o['price']:.4g} | {pct(o['r180'])} | {pct(o['r90'])} | {pct(o['from_high'])} | "
                   f"{'$%.1fM' % (o['rev30'] / 1e6) if o.get('rev30') else '-'} | {'yes' if o['perp'] else 'no'} | {o['score']:+.1f} |")
    return out
