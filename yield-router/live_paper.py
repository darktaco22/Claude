#!/usr/bin/env python3
"""Live paper test of the short-term trader: $1,000, real market data, fills priced with real Jupiter quotes.

Same rules as the runner book (flow_book.py), run at trading speed:
  - every SCAN_MIN minutes: flow scan + social attention + hot-market check -> runner entries (10 x $100, hot market
    only); narrative scan -> narrative entries (5 x $50, any market)
  - every CHECK_SEC seconds: price every open position with a real Jupiter sell quote and apply the exits:
    runners -15% stop, narrative -25% stop; half at +25% (stop moves to entry); rest at +50%; 72h / 24h max;
    runners also exit when organic buying fades
  - fills: Jupiter /quote for the exact USD amount (USDC in / out), so price impact on thin coins is real;
    + $0.05 network fee per swap. Profits are banked in USDC; only the stake minus losses is re-used.
State: live/live_paper.json; log: live/live_paper_log.md (own folder; the hourly Action owns tracker_data/).
Stops cleanly before RENDER_BUDGET-style budget (LIVE_BUDGET seconds, default 6600) and exits 3 = run again.
"""
import json, os, sys, time, math, subprocess, datetime as dt, traceback

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'live')   # own folder: the hourly Action owns tracker_data/
STATE = os.path.join(OUT, 'live_paper.json'); LOG = os.path.join(OUT, 'live_paper_log.md')
USDC = 'EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v'
CHECK_SEC, SCAN_MIN, BUDGET = 120, 20, int(os.environ.get('LIVE_BUDGET', 6600))
R = dict(capital=1000, runner_slots=10, runner_usd=100, runner_stop=-0.20, runner_trail=0.10, runner_max_h=72,
         nar_slots=5, nar_usd=50, nar_stop=-0.25, nar_max_h=24, tp1=0.25, tp2=0.50, fee_usd=0.05, max_impact=0.05)


def now(): return time.time()
def stamp(t=None): return dt.datetime.fromtimestamp(t or now(), dt.timezone.utc).strftime('%m-%d %H:%M')


def get(url):
    r = subprocess.run(['curl', '-s', '-m', '30', '-A', 'Mozilla/5.0', url], capture_output=True, text=True)
    try: return json.loads(r.stdout)
    except Exception: return None


_dec = {}
def decimals(mint):
    if mint not in _dec:
        d = get(f'https://lite-api.jup.ag/tokens/v2/search?query={mint}')
        _dec[mint] = d[0]['decimals'] if isinstance(d, list) and d else 6
    return _dec[mint]


def quote(in_mint, out_mint, amount_raw):
    q = get(f'https://lite-api.jup.ag/swap/v1/quote?inputMint={in_mint}&outputMint={out_mint}&amount={int(amount_raw)}&slippageBps=300')
    return q if isinstance(q, dict) and q.get('outAmount') else None


def buy_fill(mint, usd):
    """Units received for `usd` USDC, effective price, and price impact (real Jupiter route)."""
    q = quote(USDC, mint, usd * 1e6)
    if not q: return None
    units = int(q['outAmount']) / 10 ** decimals(mint)
    return dict(units=units, price=usd / units, impact=float(q.get('priceImpactPct') or 0))


def sell_value(mint, units):
    """USDC received for selling `units` (real Jupiter route)."""
    q = quote(mint, USDC, units * 10 ** decimals(mint))
    return (int(q['outAmount']) / 1e6, float(q.get('priceImpactPct') or 0)) if q else (None, None)


def load():
    try: return json.load(open(STATE))
    except Exception:
        return dict(started=now(), working=R['capital'], banked=0.0, positions={}, trades=[], scans=0, last_scan=0, events=[])


def save(S):
    os.makedirs(OUT, exist_ok=True); json.dump(S, open(STATE, 'w'), indent=1)


def event(S, msg):
    line = f'{stamp()} {msg}'; print(line, flush=True); S['events'] = (S['events'] + [line])[-500:]
    try:
        import plan_engine; plan_engine.alert(plan_engine.load_plan(), 'ladder', '[live paper] ' + msg, [])
    except Exception:
        pass


def segment_rule(tags):
    """Rule set for a narrative coin's segment, if the improvement cycle has set one in plan.json
    (flow_chaser.narrative_rules: {"cap:mid ($1-10M)": "stop -35", ...}; names are shadow.VARIANTS keys).
    Market-cap segment wins over news segment. Pullback-entry variants are not used live yet."""
    import shadow
    try: rules = json.load(open(os.path.join(HERE, 'plan.json')))['flow_chaser'].get('narrative_rules') or {}
    except Exception: rules = {}
    for sg in shadow.segments(tags):
        name = rules.get(sg)
        if name in shadow.VARIANTS and not shadow.VARIANTS[name].get('dip'): return sg, name, shadow.VARIANTS[name]
    return None


def open_pos(S, kind, mint, sym, usd, why, tags=None):
    if usd > S['working'] or usd < 10: return
    f = buy_fill(mint, usd)
    if not f: event(S, f'skip {sym}: no Jupiter route'); return
    if f['impact'] > R['max_impact']: event(S, f'skip {sym}: price impact {f["impact"] * 100:.1f}% for ${usd:.0f} (too thin)'); return
    S['working'] -= usd + R['fee_usd']
    S['positions'][mint] = dict(sym=sym, kind=kind, t=now(), usd=usd, units=f['units'], entry=f['price'], half=False, realized=0.0,
                                stop=R['runner_stop'] if kind == 'runner' else R['nar_stop'],
                                max_h=R['runner_max_h'] if kind == 'runner' else R['nar_max_h'], why=why, peak=0.0,
                                tp1=R['tp1'], frac=0.5, tp2=R['tp2'], trail=R['runner_trail'] if kind == 'runner' else None)
    p = S['positions'][mint]
    rule = segment_rule(tags) if kind == 'narrative' and tags else None
    if rule:
        sg, name, V = rule
        p.update(stop=V['stop'], tp1=V['t1'], frac=V['frac'], tp2=V['t2'], trail=V['trail'], max_h=V['max_h'], rule=f'{sg}: {name}')
        why += f' [rule {sg}: {name}]'
    event(S, f'BUY {kind} {sym} ${usd:.0f} at {f["price"]:.6g} (impact {f["impact"] * 100:.2f}%) - {why}')


def close_part(S, mint, frac, value_now, reason):
    p = S['positions'][mint]; units = p['units'] * frac
    got, imp = sell_value(mint, units)
    if got is None: got = value_now * frac
    got -= R['fee_usd']
    stake = p['usd'] * frac; pnl = got - stake
    if pnl > 0: S['banked'] += pnl; S['working'] += stake
    else: S['working'] += got
    p['units'] -= units; p['usd'] -= stake; p['realized'] += pnl
    if frac >= 0.999:
        S['trades'].append(dict(mint=mint, sym=p['sym'], kind=p['kind'], t_in=p['t'], t_out=now(), pnl=round(p['realized'], 2), reason=reason,
                                hours=round((now() - p['t']) / 3600, 2), why=p['why']))
        del S['positions'][mint]
    event(S, f"SELL {'all' if frac >= 0.999 else 'half'} {p['sym']} ({reason}): ${got:.2f} back, P&L ${pnl:+.2f}" + (' banked' if pnl > 0 else ''))


def check_positions(S, flow_rows=None):
    for mint in list(S['positions']):
        p = S['positions'][mint]
        val, imp = sell_value(mint, p['units'])
        if val is None:
            # no route: after an hour of misses treat the coin as rugged (worth 0) instead of carrying a stale price
            p['misses'] = p.get('misses', 0) + 1
            if p['misses'] < 30: continue
            p['last_ret'] = -1.0; close_part(S, mint, 1.0, 0.0, 'no sell route for 1h (rug)'); continue
        p['misses'] = 0
        ret = val / p['usd'] - 1 if p['usd'] > 0 else 0; age_h = (now() - p['t']) / 3600
        p['last_ret'] = round(ret, 4); p['peak'] = max(p['peak'], ret)
        tp1, frac, tp2 = p.get('tp1', R['tp1']), p.get('frac', 0.5), p.get('tp2', R['tp2'])
        trail = p.get('trail', R['runner_trail'] if p['kind'] == 'runner' else None)
        if not p['half'] and ret >= tp1:
            close_part(S, mint, frac, val, f'+{ret * 100:.0f}% first target'); p = S['positions'].get(mint)
            if p: p['half'] = True
            continue
        stop = (max(0.0, p['peak'] - trail * (1 + p['peak'])) if trail else 0.0) if p['half'] else p['stop']
        reason = ((f'trailing stop {ret * 100:+.0f}%' if trail else 'stop at entry') if p['half'] and ret <= stop
                  else f'stop-loss {ret * 100:.0f}%' if ret <= stop
                  else f'+{ret * 100:.0f}% second target' if not trail and tp2 and ret >= tp2
                  else f'time limit {age_h:.0f}h' if age_h >= p['max_h'] else None)
        if not reason and p['kind'] == 'runner' and flow_rows is not None and age_h >= 1 and not p['half']:
            r = flow_rows.get(mint)
            if r is None or (r['flow']['1h']['ratio'] < 0.85 and r['flow']['6h']['ratio'] < 1.0): reason = 'organic buying faded'
        if reason: close_part(S, mint, 1.0, val, reason)


SH = None


def add_shadows(S, nar):
    """Follow every passing or near-miss narrative signal under all shadow rule sets (see shadow.py)."""
    import shadow
    seen = S.setdefault('shadow_seen', {})
    for x in nar['picks']:
        near = not x['ok'] and len(x.get('failed') or []) == 1 and (x.get('liq') or 0) >= 4000
        if not (x['ok'] or near) or x['mint'] in SH or now() - seen.get(x['mint'], 0) < 24 * 3600 or len(SH) >= 40: continue
        if x['sym'].upper() in ('ZEC', 'CBBTC', 'WBTC'): continue
        link = x.get('link') or 'name'
        tags = dict(passed=x['ok'], near_miss=near, failed=(x.get('failed') or [None])[0], topic=x['topic'],
                    chg1h_up=(x.get('chg1h') or 0) > 0, chg24h_under_150=(x.get('chg24h') or 0) < 150, chg24h=x.get('chg24h'),
                    chg1h=x.get('chg1h'), liq=x.get('liq'), revival=x['topic'] == 'revival', link_mention=link.startswith('mentions'),
                    link_name=link == 'name', link=link, organic=x.get('organic'), holders=x.get('holders'), age_h=x.get('age_h'),
                    mcap=x.get('mcap'), cap_tier=shadow.cap_tier(x.get('mcap')), topic_score=x.get('topic_score'),
                    news_tier=shadow.news_tier(x['topic'], x.get('topic_score'), x.get('viral_meme')), posts=x.get('posts'))
        seen[x['mint']] = now()
        shadow.add(SH, x['mint'], dict(sym=x['sym'], kind='narrative', tags=tags), buy_fill(x['mint'], 50))
    shadow.save(SH)


def scan(S):
    import flow_scanner as FS, social_scan, narrative_scan, flow_book
    # keep this session's scan snapshots and caches out of tracker_data/ (the hourly GitHub Action writes there)
    social_scan.OUT = OUT; narrative_scan.OUT = OUT; narrative_scan.CACHE = os.path.join(OUT, 'narrative_cache.json')
    recent = {t.get('mint') for t in S['trades'] if now() - t['t_out'] < 24 * 3600}
    recent_syms = {t['sym'] for t in S['trades'] if now() - t['t_out'] < 24 * 3600}   # older records have no mint
    s = FS.scan(); rows = {r['mint']: r for r in s['rows']}
    soc = social_scan.scan({m: (r['sym'], r.get('name')) for m, r in rows.items()}); att = {x['mint']: x for x in soc['rows']}
    hot, why_hot = flow_book.market_hot(4); S['market'] = why_hot
    n_run = sum(1 for p in S['positions'].values() if p['kind'] == 'runner')
    if hot:
        cands = [r for r in s['rows'] if r['mint'] not in S['positions'] and r['mint'] not in recent and r['sym'] not in recent_syms and r['flow']['1h']['price'] > 0
                 and r['flow']['1h']['net_buyers'] > 0 and r['flow']['24h']['price'] < 50 and r['flow']['1h']['ratio'] >= 1.15
                 and r['flow']['6h']['ratio'] >= 1.15 and r['flow']['24h']['ratio'] >= 1.0 and att.get(r['mint'], {}).get('attention', 0) >= 2]
        for r in cands[:R['runner_slots'] - n_run]:
            open_pos(S, 'runner', r['mint'], r['sym'], R['runner_usd'], f"organic buy/sell 1h {r['flow']['1h']['ratio']:.2f}, attention {att[r['mint']]['attention']}")
    nar = narrative_scan.scan()
    try: add_shadows(S, nar)
    except Exception: event(S, 'shadow error: ' + traceback.format_exc().strip().splitlines()[-1])
    n_nar = sum(1 for p in S['positions'].values() if p['kind'] == 'narrative')
    for p in [x for x in nar['picks'] if x['ok'] and x['mint'] not in S['positions'] and x['mint'] not in recent and x['sym'] not in recent_syms
              and (x['chg1h'] or 0) > 0 and (x['chg24h'] or 0) < 150
              and (hot or x['topic'] != 'revival')][:max(0, R['nar_slots'] - n_nar)]:   # cold market: no-news revivals are shadow-only (live: 2 won / 5 lost, -$35)
        import shadow
        open_pos(S, 'narrative', p['mint'], p['sym'], R['nar_usd'], f"topic '{p['topic']}' ({p.get('link', 'name')})",
                 tags=dict(cap_tier=shadow.cap_tier(p.get('mcap')), news_tier=shadow.news_tier(p['topic'], p.get('topic_score'), p.get('viral_meme'))))
    S['scans'] += 1; S['last_scan'] = now()
    S['last_topics'] = [t['topic'] for t in nar['topics'][:10]]
    S['last_scan_summary'] = (f"{len(s['rows'])} legit coins, market {'HOT' if hot else 'cold'}; {len(nar['picks'])} narrative coins, "
                              f"{sum(1 for x in nar['picks'] if x['ok'])} pass")
    event(S, f"scan #{S['scans']}: {S['last_scan_summary']}. Topics: {', '.join(S['last_topics'][:6])}")
    return rows


def value(S):
    v = S['working'] + S['banked']
    for m, p in S['positions'].items():
        v += p['usd'] * (1 + p.get('last_ret', 0))
    return v


def write_log(S):
    v = value(S); hrs = (now() - S['started']) / 3600; tr = S['trades']; won = [t for t in tr if t['pnl'] > 0]
    L = [f"# Live paper test: short-term trader ($1,000, real Jupiter quotes)", '',
         f"Started {stamp(S['started'])} UTC, running {hrs:.1f} h. Updated {stamp()} UTC.", '',
         f"**Value ${v:,.2f}** (P&L {v - R['capital']:+,.2f}): working ${S['working']:,.2f}, banked ${S['banked']:,.2f}, "
         f"{len(S['positions'])} open, lending interest ${S.get('interest', 0):.2f}. Closed trades {len(tr)}" + (f", won {len(won)} ({len(won) / len(tr) * 100:.0f}%), realized ${sum(t['pnl'] for t in tr):+,.2f}" if tr else '') + '.',
         f"Market: {S.get('market', '?')}", f"Last scan: {S.get('last_scan_summary', '?')}. Topics: {', '.join(S.get('last_topics', []))}", '',
         '| Open | Type | Since | Stake | Now | Why |', '|---|---|---|---|---|---|']
    for m, p in S['positions'].items():
        L.append(f"| {p['sym']} | {p['kind']} | {stamp(p['t'])} | ${p['usd']:.0f}{' (half sold)' if p['half'] else ''} | {p.get('last_ret', 0) * 100:+.1f}% | {p['why'][:70]} |")
    L += ['', '| Closed | Type | Held | P&L | Exit |', '|---|---|---|---|---|']
    for t in tr[-30:]:
        L.append(f"| {t['sym']} | {t['kind']} | {t['hours']}h | ${t['pnl']:+.2f} | {t['reason']} |")
    L += ['', '## Events', ''] + [f'- {e}' for e in S['events'][-60:]]
    open(LOG, 'w').write('\n'.join(L) + '\n')


def accrue_interest(S, last):
    """Idle USDC (working + banked) sits in a lending pool; accrue at the DefiLlama median USDC rate (tracker_data)."""
    try: apy = json.load(open(os.path.join(HERE, 'tracker_data', 'lend_rate.json')))['apy']
    except Exception: apy = 0.05
    dt_ = now() - last; idle = max(0.0, S['working'] + S['banked'])
    gain = idle * apy * dt_ / (365 * 86400)
    S['banked'] += gain; S['interest'] = S.get('interest', 0.0) + gain


def main():
    global SH
    import shadow
    SH = shadow.load()
    S = load(); t0 = now(); rows = None; last_i = now()
    event(S, f'live paper session start (value ${value(S):,.2f})')
    while True:
        try:
            if now() - S['last_scan'] >= SCAN_MIN * 60: rows = scan(S)
            check_positions(S, rows)
            shadow.update(SH, sell_value); shadow.save(SH)
            accrue_interest(S, last_i); last_i = now()
        except Exception:
            event(S, 'error: ' + traceback.format_exc().strip().splitlines()[-1])
        save(S); write_log(S)
        if now() - t0 > BUDGET:
            event(S, f'chunk budget reached; value ${value(S):,.2f}. RELAUNCH'); save(S); write_log(S); sys.exit(3)
        time.sleep(CHECK_SEC)


if __name__ == '__main__':
    main()
