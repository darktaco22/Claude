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
import re, json, os, sys, time, math, subprocess, collections, datetime as dt, traceback, threading

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'live')   # own folder: the hourly Action owns tracker_data/
STATE = os.path.join(OUT, 'live_paper.json'); LOG = os.path.join(OUT, 'live_paper_log.md')
USDC = 'EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v'
FAST_SEC, CHECK_SEC, SCAN_MIN, BUDGET = 30, 120, 20, int(os.environ.get('LIVE_BUDGET', 6600))
R = dict(capital=1000, weekly_deposit=0,   # owner 12-11: weekly $750 deposit stopped; account reset to $1,000 (S['resets'])
         runner_frac=0.10, nar_frac=0.05, fast_frac=0.05, runner_slots=10, runner_usd=100, runner_stop=-0.20, runner_trail=0.10, runner_max_h=72,
         nar_slots=5, nar_usd=50, nar_stop=-0.25, nar_max_h=24, tp1=0.25, tp2=0.50, fee_usd=0.05, max_impact=0.05)


def now(): return time.time()
def stamp(t=None): return dt.datetime.fromtimestamp(t or now(), dt.timezone.utc).strftime('%m-%d %H:%M')


def get(url):
    r = subprocess.run(['curl', '-s', '-m', '30', '-A', 'Mozilla/5.0', url], capture_output=True, text=True)
    try: return json.loads(r.stdout)
    except Exception: return None


_dec = {}
def decimals(mint):
    """Token decimals; None if unknown. Never guessed or cached on failure (audit 12-02 18:30: a rate-limited lookup fell
    back to 6 and was cached for LINK (9): every sell quote was for 1/1000 of the position, it marked -100% and the stop
    sold it for $0; the same likely hit ZEC at 13:41)."""
    if mint not in _dec:
        d = get(f'https://lite-api.jup.ag/tokens/v2/search?query={mint}')
        if isinstance(d, list) and d and isinstance(d[0], dict) and d[0].get('decimals') is not None: _dec[mint] = int(d[0]['decimals'])
        else:
            p = get(f'https://lite-api.jup.ag/price/v3?ids={mint}')
            if isinstance(p, dict) and isinstance(p.get(mint), dict) and p[mint].get('decimals') is not None: _dec[mint] = int(p[mint]['decimals'])
            else: return None
    return _dec[mint]


def quote(in_mint, out_mint, amount_raw):
    q = get(f'https://lite-api.jup.ag/swap/v1/quote?inputMint={in_mint}&outputMint={out_mint}&amount={int(amount_raw)}&slippageBps=300')
    return q if isinstance(q, dict) and q.get('outAmount') else None


def buy_fill(mint, usd):
    """Units received for `usd` USDC, effective price, and price impact (real Jupiter route)."""
    dm = decimals(mint)
    if dm is None: return None
    q = quote(USDC, mint, usd * 1e6)
    if not q: return None
    units = int(q['outAmount']) / 10 ** dm
    return dict(units=units, price=usd / units, impact=float(q.get('priceImpactPct') or 0))


def sell_value(mint, units, basis=50.0):
    """USDC received for selling `units` (real Jupiter route). A quote worth more than 2x the cost is checked against
    Jupiter's price feed: a sell can't get more than the market price, so a quote far above it is a bad route (WEN 12-01:
    +860% for ~20 readings on a coin down 2% that day) and the price-feed value is used instead."""
    dm = decimals(mint)
    if dm is None: return (None, None)                 # unknown decimals: skip this reading, never guess
    q = quote(mint, USDC, units * 10 ** dm)
    if not q: return (None, None)
    usd, imp = int(q['outAmount']) / 1e6, float(q.get('priceImpactPct') or 0)
    if usd < 0.6 * basis:          # a big loss must be confirmed too (audit 12-02 13:48: ZEC sold at $0.44 on one bad route
        try:                       # while the price feed had it at $803 = $48.65; the stop fired on that single reading)
            px = json.loads(subprocess.run(['curl', '-s', '-m', '15', f'https://lite-api.jup.ag/price/v3?ids={mint}'], capture_output=True, text=True).stdout)[mint]['usdPrice']
            if usd < 0.5 * px * units:                      # quote under half the market price: a broken route, ask once more
                q2 = quote(mint, USDC, units * 10 ** decimals(mint))
                u2 = int(q2['outAmount']) / 1e6 if q2 else 0
                if u2 < 0.5 * px * units: return (None, None)   # still broken: skip this reading (no route counts as a miss)
                usd, imp = u2, float(q2.get('priceImpactPct') or 0)
        except Exception:          # no price feed reply: a quote under 10% of cost is not trusted on its own (skip this reading)
            if usd < 0.1 * basis: return (None, None)
    if usd > 2 * basis:
        try:
            px = json.loads(subprocess.run(['curl', '-s', '-m', '15', f'https://lite-api.jup.ag/price/v3?ids={mint}'], capture_output=True, text=True).stdout)[mint]['usdPrice']
            if usd > 1.5 * px * units: usd = px * units
        except Exception: return (None, None)      # can't confirm a big win: skip this reading
    return (usd, imp)


def load():
    try: return json.load(open(STATE))
    except Exception: pass
    import backup                                      # missing / half-written state: restore the hourly backup, never restart from zero (12-03)
    if backup.restore('live_paper.json'):
        try: return json.load(open(STATE))
        except Exception: pass
    if os.path.exists(STATE): raise SystemExit('live_paper.json unreadable and no good backup: fix it by hand, not starting from zero')
    return dict(started=now(), working=R['capital'], banked=0.0, positions={}, trades=[], scans=0, last_scan=0, events=[])


def save(S):
    os.makedirs(OUT, exist_ok=True); import backup; backup.write_json(STATE, S, indent=1)   # atomic (12-03)
    try: backup.backup()                               # hourly gzip copy in live/backup/ (committed)
    except Exception: pass


_SKIP_SEEN = {}
def skip_once(S, key, reason, msg, h=1.0):
    """Audit 12-14 13:48: the 60 s lead watch logged the same safety-check skip for the same coins every minute (279 of the last
    500 events, ~2.5 h of history), pushing BUY / SELL / vault events out of the 500-event log (the 10:48 'illusion' entry price
    was lost that way). Each (coin, reason) is logged once an hour; numbers in the reason do not make it new."""
    sig = (key, re.sub(r'[-+]?\$?\d[\d.,]*%?', '#', reason))
    if now() - _SKIP_SEEN.get(sig, 0) < h * 3600: return
    if len(_SKIP_SEEN) > 3000:
        for k in [k for k, v in _SKIP_SEEN.items() if now() - v > h * 3600]: del _SKIP_SEEN[k]
    _SKIP_SEEN[sig] = now(); event(S, msg)


def event(S, msg):
    line = f'{stamp()} {msg}'; print(line, flush=True); S['events'] = (S['events'] + [line])[-500:]
    try:
        import plan_engine; plan_engine.alert(plan_engine.load_plan(), 'ladder', '[live paper] ' + msg, [])
    except Exception:
        pass


def segment_rule(tags):
    """Rule set for a narrative coin's segment, if the improvement cycle has set one in plan.json
    (flow_chaser.narrative_rules: {"cap:mid ($1-10M)": "stop -35", ...}; names are shadow.VARIANTS keys).
    Market-cap segment wins over news segment. Pullback-entry variants go through seg_entry_rule (owner 12-06)."""
    import shadow
    try: rules = json.load(open(os.path.join(HERE, 'plan.json')))['flow_chaser'].get('narrative_rules') or {}
    except Exception: rules = {}
    for sg in shadow.segments(tags):
        name = rules.get(sg)
        if name in shadow.VARIANTS and not shadow.VARIANTS[name].get('dip'): return sg, name, shadow.VARIANTS[name]
    return None


def seg_entry_rule(tags):
    """Owner 12-06 approved the two entry rules that qualified in shadow.py segments: micro caps wait for a 10% pullback
    from the signal, mid caps buy 20% under the peak since the signal (then trail 10%). Returns (segment, name, variant)
    when the coin's segment has a dip/pullback rule in plan.json flow_chaser.narrative_rules, else None."""
    import shadow
    try: rules = json.load(open(os.path.join(HERE, 'plan.json')))['flow_chaser'].get('narrative_rules') or {}
    except Exception: rules = {}
    for sg in shadow.segments(tags):
        name = rules.get(sg)
        if name in shadow.VARIANTS:
            V = shadow.VARIANTS[name]
            return (sg, name, V) if (V.get('dip') or V.get('peak_dip')) else None
    return None


def size(S, frac):
    """Trade size grows with the account (owner adds money weekly): a fixed share of current value, at least $10."""
    return round(max(10.0, value(S) * frac), 2)


def deposit(S):
    """Weekly deposit (owner: ~$500-1,000 a week) goes to working capital; P&L is measured net of deposits."""
    last = S.get('last_deposit', S['started'])
    if R['weekly_deposit'] and now() - last >= 7 * 86400:
        S['working'] += R['weekly_deposit']; S['deposited'] = S.get('deposited', 0) + R['weekly_deposit']; S['last_deposit'] = now()
        event(S, f"weekly deposit ${R['weekly_deposit']:,.0f} (total deposited ${S['deposited']:,.0f})")


# ---------- Dip entries (owner 12-02: "it wouldn't have hit a stop loss if you bought it at the bottom"). Shadow evidence
# (12 rule variants on the same signals, 34-59 finished each): buying at the signal had a median of -25.7% (n=59);
# buying 20% under the peak since the signal had +11.1% (n=34) and with a 10% trail +17.5% (n=36); a 10% pullback +10.3%
# (n=43). So meme buys (every path below) register the signal and buy only when the price is 20% under its peak since
# the signal (within 12h; rug checks re-run at the fill); exits: -20% stop, half at +25%, rest trails 10%, 24h.
# NIO (SOL-down) and runners buy at once.
DIP = dict(on=True, under=0.20, wait_h=12, every=30, kinds=('fast', 'lowcap', 'narrative', 'viral', 'second wave', 'top story', 'trend watch'),
           stop=-0.30, size=2 / 3, tp1=0.25, frac=0.5, trail=0.10, max_h=24, max_pending=6,
           dip_only=('fast',))
# 12-09 03:45 (standing approval 12-08): fast-watch signals always wait for the dip, no A/B. Shadows (n=113, 86 coins):
# at the signal -5.4%, 20% under the peak +3.6% (halves +5.9 / +1.3, +3.0% without the best coin); real fast at the signal
# 6 trades -$20.66. CHANGELOG 12-09 03:45.
# 12-02 23:30 (owner: "that's a horrible pnl"): real dip buys went 1/5 (-$37.73); stop -20% sold right at the low of normal
# 20-25% swings (Uncrustables then ran +23%). Replay of tonight's 6 dip buys on minute candles: -20% stop -30% total,
# -30% stop +5%, 35%-under-peak entry -1%, wait-for-5%-bounce -75%. Stop -30% at 2/3 size = the same $ at risk per trade.


FRESH = dict(max_topic_h=6, late_h=None, exempt=('nio',))   # owner 12-06: "after 24hrs" meant the COIN's age, not the story's: the 12-05 late-story test is off, stories 6h+ are skipped again (late_h None)


def stale_story(S, kind, feat):
    """Hours since the buy's topic first appeared when it is past the fresh window (crowd 6-24h / late > 1 day), else None.
    Evidence (12-03): birth < 2h 9 trades +$40.45 (67% won); crowd 6-24h 13 trades over 8 coins, 0 won, -$151.86.
    NIO is exempt (its trigger is a fresh SOL drop, not the age of the 'SOL falling' topic). Unknown topic age = allowed."""
    tp_ = (feat or {}).get('topic')
    if kind in FRESH['exempt'] or tp_ == 'viral X post': return None   # viral buys judge freshness by the post's age (72h rule)
    tf_ = (S.get('topic_first') or {}).get(tp_)
    h = (now() - tf_) / 3600 if tf_ else None
    return h if h is not None and FRESH['max_topic_h'] <= h < (FRESH['late_h'] or float('inf')) else None


def _shadow_stale(S, kind, mint, sym, tags, h):
    """Keep measuring what the fresh-story rule skips (its own shadow tag, room up to 200 shadows)."""
    try:
        import shadow
        if SH is not None and mint not in SH and shadow_room(kind, extra=50):
            shadow.add(SH, mint, dict(sym=sym, kind=kind, tags=dict(tags or {}, stale_story=True, topic_age_h=round(h, 1))), buy_fill(mint, 50))
    except Exception: pass


# Owner 12-14 ("Make all improvements you suggested": yes to skipping coins with slurs in their names, NIO excepted): no buy on any
# path and never a coin of the day (so no spin-offs of one get linked). Test on 2,376 logged coin names (12-14): blocks 18, all slur or
# Hitler names (CNT, NWB x3, 'Niggers', Snape 'Professor N...', JEWDOLPH, HITLER, 6 'Retard...' coins, BNIGGA, niggly, NIO), no false
# hits ('Nigel', 'Niger', 'night', 'nigiri' excluded). NIO (the owner's SOL-down coin) is exempt as a buy, not as a topic.
SLUR = re.compile(r'n[i1!]gg|\bnig(?!h|eria|er\b|el|iri)|kike|faggot|\bfag\b|chink|wetback|beaner|tranny|\bkkk\b|hitler|\bnazi|jewdolph|\bretard', re.I)
_NAMES, _SLUR_SEEN = {}, {}
def slur_name(S, kind, mint, sym, name=None):
    """True (and logged once per coin a day) when the coin's symbol or name has a slur; the name is looked up on Jupiter (cached)."""
    if mint == NIO['mint']: return False
    if name is None:
        if mint not in _NAMES:
            d = _json_get('https://lite-api.jup.ag/tokens/v2/search?query=' + mint, 10)
            if isinstance(d, list): _NAMES[mint] = next((x.get('name') or '' for x in d if isinstance(x, dict) and x.get('id') == mint), '')
        name = _NAMES.get(mint, '')
    if not SLUR.search(f'{sym or ""} {name or ""}'): return False
    if now() - _SLUR_SEEN.get(mint, 0) > 86400:
        _SLUR_SEEN[mint] = now(); event(S, f"skip {kind} {sym}: slur in its name (owner 12-14: skip these coins)")
    return True


import test_account as TACC   # owner 12-14: the separate $1,000 proven-setups test account (copies proven real buys, bigger sizes)

# Owner 12-14 ("Shorterm trader is not profitable, we must find a way to make it profitable each day"): REAL money only on PROVEN
# setups (the test account's bar, test_account.refresh: real trades or the setup's shadows on safety-passing fresh signals, >= 20
# trades over >= 4 days, positive overall and in both halves, without its best coin, green on >= half the days; hourly). Every other
# signal keeps being shadow-traded (tag 'unproven'), so the data keeps coming and a setup returns on its own once it clears the bar;
# a setup proven only by its shadows trades under the shadow rule that proved it. NIO (the owner's coin) always trades.
# Evidence (12-01..12-14 real trades): only NIO clears the bar (20 trades +$50.58, halves +$28.83 / +$21.75, green 6/10 days); trend
# watch -$141.07 (84 trades), top story -$63.05, viral -$36.99, fast -$29.24, second wave -$24.17, low cap -$4.43; the account was
# green on 6 of 13 days (-$240.94). Same days with only NIO plus idle cash in the hedged vault: about +$94, green 9 of 13.
GATE = dict(on=True, always=('nio',))
def unproven(S, kind, mint, sym, why, tags, feat):
    """True (shadow-traded, logged once an hour per coin) when the buy's setup is not proven."""
    if not GATE['on'] or kind in GATE['always']: return False
    key = TACC.setup_of(kind, why, feat)
    if TACC.proven(key): return False
    k_ = f'{mint}:{int(now() // 3600)}'
    if k_ not in S.setdefault('gate_seen', {}):
        event(S, f"skip {kind} {sym}: setup '{key}' not proven yet (owner 12-14: real money only on proven setups; shadow-traded)")
        try:
            import shadow
            if SH is not None and mint not in SH and shadow_room(kind, extra=50):
                shadow.add(SH, mint, dict(sym=sym, kind=kind, tags=dict(tags or feat or {}, unproven=True)), buy_fill(mint, 50))
        except Exception: pass
    S['gate_seen'] = {k: v for k, v in S['gate_seen'].items() if now() - v < 6 * 3600}; S['gate_seen'][k_] = now()
    return True


def open_pos(S, kind, mint, sym, usd, why, tags=None, feat=None):
    """Meme kinds wait for a dip (DIP); others buy now. Owner 12-03 ("At the signal has too few trades to count it out ...
    give it more chances"): fresh-story signals alternate, one buys at the signal, the next waits for the dip, so both entry
    methods build a comparable record (feat['entry'] = 'signal' / 'dip')."""
    if slur_name(S, kind, mint, sym, (feat or {}).get('name')): return
    h = stale_story(S, kind, feat)
    if h is not None:
        k_ = f'{mint}:{int(now() // 3600)}'
        if k_ not in S.setdefault('stale_seen', {}):
            event(S, f"skip {kind} {sym}: story '{(feat or {}).get('topic')}' is {h:.0f}h old (owner: no buys on stories {FRESH['max_topic_h']}h+ old)")
            _shadow_stale(S, kind, mint, sym, tags or feat, h)   # audit 13:48: trend-watch / lead calls pass feat only
        S['stale_seen'] = {k: v for k, v in S['stale_seen'].items() if now() - v < 6 * 3600}; S['stale_seen'][k_] = now()
        return
    if mint in S['positions'] or mint in (S.get('pending') or {}): return   # one position per coin (12-03 BUTTHOLE: a pending dip
    er = seg_entry_rule(tags) if kind == 'narrative' and tags and not S.get('_filling') else None
    if not er and kind == 'trend watch' and (feat or {}).get('tw_rule') and not S.get('_filling'):   # cycle 12-11 12:33 (see LEAD)
        import shadow
        if feat['tw_rule'] in shadow.VARIANTS: er = (f"trend watch 1h >= +{LEAD['tw_c1']:.0f}%", feat['tw_rule'], shadow.VARIANTS[feat['tw_rule']])
    if unproven(S, kind, mint, sym, why, tags, dict(feat or {}, entry='rule') if er else feat): return   # owner 12-14 (GATE)
    gr = TACC.rule_for(TACC.setup_of(kind, why, dict(feat or {}, entry='rule') if er else feat)) if not er and not S.get('_filling') else None
    if gr:                                             # proven by its shadows only: run the shadow rule that proved it
        import shadow
        V = shadow.VARIANTS.get(gr) or {}
        if V.get('dip') or V.get('peak_dip'): er = (f'proven {kind}', gr, V)
        elif V:
            _open_now(S, kind, mint, sym, usd, why + f' [proven rule: {gr}]', tags, dict(feat or {}, entry='proven rule'))
            if mint in S['positions']: S['positions'][mint].update(stop=V['stop'], tp1=V['t1'], frac=V['frac'], trail=V['trail'], tp2=V['t2'], max_h=V['max_h'], rule=f'proven {kind}: {gr}')
            return
    if er:                                             # owner 12-06: the segment's approved entry replaces the entry A/B here
        sg, name, V = er; P = S.setdefault('pending', {})
        if sum(1 for p in P.values() if p['kind'] == kind) >= DIP['max_pending']: return
        px = _price(mint)
        if not px: return
        P[mint] = dict(kind=kind, sym=sym, usd=usd, why=why, tags=tags, feat=dict(feat or {}, entry='rule'), t=now(), sig_px=px, peak=px, rule=name, seg=sg)
        lvl = f"{V['dip']:.0%} under the signal" if V.get('dip') else f"{V['peak_dip']:.0%} under its peak"
        event(S, f"WATCH {kind} {sym} (rule {sg}: {name}): signal at {px:.6g}, buy {lvl} within {V['wait_h']}h - {why[:120]}")
        return
    if DIP['on'] and kind in DIP['kinds'] and not S.get('_filling'):        # signal and an at-the-signal buy of the same coin)
        if kind not in DIP.get('dip_only', ()):        # 12-09: dip-only kinds skip the A/B (see DIP)
            S['entry_ab'] = S.get('entry_ab', 0) + 1
            if S['entry_ab'] % 2:                      # A/B: every other fresh signal buys now
                return _open_now(S, kind, mint, sym, usd, why + ' [entry A/B: at the signal]', tags, dict(feat or {}, entry='signal'))
        feat = dict(feat or {}, entry='dip')
        P = S.setdefault('pending', {})
        if mint in P or mint in S['positions'] or sum(1 for p in P.values() if p['kind'] == kind) >= DIP['max_pending']: return
        px = _price(mint)
        if not px: return
        P[mint] = dict(kind=kind, sym=sym, usd=usd, why=why, tags=tags, feat=feat, t=now(), sig_px=px, peak=px)
        event(S, f"WATCH dip {kind} {sym}: signal at {px:.6g}, buy at or under {px * (1 - DIP['under']):.6g} (20% under its peak) within {DIP['wait_h']}h - {why[:120]}")
        return
    return _open_now(S, kind, mint, sym, usd, why, tags, feat)


def viral_only(topic):
    """Audit 12-10 01:38 (FOLD): a narrative pick whose only link is a viral X post is a viral-watch play; while the viral watch is
    in shadow mode (VIRAL['live'] False, owner 12-02) it is shadow-traded only, never bought through the narrative scan."""
    return topic == 'viral X post' and not VIRAL['live']


def _price(mint):
    try:
        d = json.loads(subprocess.run(['curl', '-s', '-m', '12', f'https://lite-api.jup.ag/price/v3?ids={mint}'], capture_output=True, text=True).stdout)
        return float(d[mint]['usdPrice'])
    except Exception: return None


def dip_watch(S):
    """Every 30 s: track each pending signal's peak; buy when the price is 20% under it (rug checks again); drop after 12h."""
    P = S.get('pending') or {}; t0 = now()
    if not P or t0 - S.get('dip_t', 0) < DIP['every']: return
    S['dip_t'] = t0
    try: d = json.loads(subprocess.run(['curl', '-s', '-m', '12', 'https://lite-api.jup.ag/price/v3?ids=' + ','.join(P)], capture_output=True, text=True).stdout)
    except Exception: return
    import shadow
    for m, p in list(P.items()):
        V = shadow.VARIANTS.get(p.get('rule')) or {}     # owner 12-06: segment entry rule (pullback from the signal / under the peak)
        wait_h = V.get('wait_h', DIP['wait_h'])
        if t0 - p['t'] > wait_h * 3600:
            event(S, f"no dip in {wait_h}h for {p['sym']} ({p['kind']}): peak {p['peak'] / p['sig_px'] - 1:+.0%} from the signal, skipped"); del P[m]; continue
        px = float((d.get(m) or {}).get('usdPrice') or 0) if isinstance(d, dict) else 0
        if not px: continue
        p['peak'] = max(p['peak'], px)
        if p['kind'] == 'narrative' and viral_only((p.get('feat') or {}).get('topic')):   # audit 01:48: narrative only; second-wave and
            # learner-favoured viral buys carry the same topic and stay allowed in shadow mode (owner 12-02)
            event(S, f"dropped pending {p['kind']} {p['sym']}: linked only by a viral X post (viral watch in shadow mode)"); del P[m]; continue
        if V.get('dip'):
            if px > p['sig_px'] * (1 - V['dip']): continue
        elif px > p['peak'] * (1 - V.get('peak_dip', DIP['under'])): continue
        if kind_full(S, p['kind']): continue          # audit 12-09 04:48: a dip fill respects its kind's slots (keeps waiting)
        r_ = _json_get('https://lite-api.jup.ag/tokens/v2/search?query=' + m)   # audit 12-06: an error reply is a dict (KeyError: 0)
        t = r_[0] if isinstance(r_, list) and r_ else None
        if not isinstance(t, dict): continue
        fails = safety_fails(t, t.get('audit') or {}, 0 < (t.get('mcap') or 0) < LOW['max_mcap'])
        if fails:
            event(S, f"dip on {p['sym']} but it no longer passes: {', '.join(fails)} - dropped"); del P[m]; continue
        S['_filling'] = True
        tag = ''   # buy() already appends the [rule ...] tag via segment_rule
        try: _open_now(S, p['kind'], m, p['sym'], p['usd'] * (1.0 if V else DIP.get('size', 1.0)), p['why'] + f" [dip entry: {px / p['peak'] - 1:.0%} from its peak, {px / p['sig_px'] - 1:+.0%} vs the signal]{tag}", p['tags'], p['feat'])
        finally: S['_filling'] = False
        if m in S['positions'] and V:
            S['positions'][m].update(stop=V['stop'], tp1=V['t1'], frac=V['frac'], trail=V['trail'], tp2=V['t2'], max_h=V['max_h'], dip=True, rule=f"{p['seg']}: {p['rule']}")
        elif m in S['positions']:
            S['positions'][m].update(stop=DIP['stop'], tp1=DIP['tp1'], frac=DIP['frac'], trail=DIP['trail'], tp2=None, max_h=DIP['max_h'], dip=True)
        del P[m]


def kind_full(S, kind):
    """Audit 12-09 04:48: pending dip signals filled without a slot check, so a kind could hold its slots plus every pending fill
    (fast is dip-only since 03:45: 3 slots + up to 6 pending). Same limits the signal paths use."""
    lim = {'fast': FAST['slots'], 'lowcap': LOW['slots'], 'viral': VIRAL['slots'], 'second wave': SW['slots'], 'top story': LEAD['slots'],
           'trend watch': LEAD['slots'], 'narrative': R['nar_slots']}.get(kind)
    return lim is not None and sum(1 for q in S['positions'].values() if q['kind'] == kind) >= lim


def _open_now(S, kind, mint, sym, usd, why, tags=None, feat=None):
    if usd > S['working'] or usd < 10: return
    if slur_name(S, kind, mint, sym, (feat or {}).get('name')): return   # owner 12-14 (a dip signal registered before the rule)
    if unproven(S, kind, mint, sym, why, tags, feat): return            # owner 12-14 GATE (also a dip signal registered before it)
    if mint in S['positions']:                     # never overwrite a held position (its stake would vanish from the books)
        event(S, f'skip {kind} {sym}: already held'); return
    h = stale_story(S, kind, feat)                 # a dip fill hours after the signal: the story may have aged past fresh
    if h is not None:
        event(S, f"skip {kind} {sym}: story '{(feat or {}).get('topic')}' is {h:.0f}h old at the fill (owner: only fresh stories)")
        _shadow_stale(S, kind, mint, sym, tags or feat, h); return
    f = buy_fill(mint, usd)
    if not f: event(S, f'skip {sym}: no Jupiter route'); return
    if f['impact'] > R['max_impact']: event(S, f'skip {sym}: price impact {f["impact"] * 100:.1f}% for ${usd:.0f} (too thin)'); return
    S['working'] -= usd + R['fee_usd']
    S['positions'][mint] = dict(sym=sym, kind=kind, t=now(), usd=usd, usd0=usd, units=f['units'], entry=f['price'], half=False, realized=0.0,
                                stop=R['runner_stop'] if kind == 'runner' else R['nar_stop'],
                                max_h=R['runner_max_h'] if kind == 'runner' else R['nar_max_h'], why=why, peak=0.0,
                                tp1=R['tp1'], frac=0.5, tp2=R['tp2'], trail=R['runner_trail'] if kind == 'runner' else None)
    p = S['positions'][mint]
    p['feat'] = dict(feat or {}, kind=kind, cap_tier=(feat or {}).get('cap_tier') or (tags or {}).get('cap_tier'), hour=time.gmtime().tm_hour)
    if kind not in FLAT['exempt']: flat_arm(S, p)
    tp_ = p['feat'].get('topic'); tf_ = (S.get('topic_first') or {}).get(tp_)   # Homma (owner 12-03): where in the crowd's attention
    if tp_ and not tf_:      # trend-watch sub-phrases ('quantum pepe', 'starknet wolf') are not topics themselves: age them by the
        tw_ = set(re.findall(r'[a-z0-9]+', tp_.lower()))  # oldest listed topic whose words they contain ('quantum'); 12-05 cycle: 5 of the last 12 buys had no age
        tf_ = min([v for k, v in (S.get('topic_first') or {}).items() if 0 < len(set(re.findall(r'[a-z0-9]+', k.lower()))) and set(re.findall(r'[a-z0-9]+', k.lower())) <= tw_], default=None)
    if tf_: p['feat']['topic_age_h'] = round((now() - tf_) / 3600, 1)            # cycle we buy: hours since the topic first appeared
    elif tp_: p['feat'].pop('topic_age_h', None); p['feat']['evergreen'] = True   # audit 22:48: callers default a missing topic to age 0 ('birth'); owner 12-03: evergreen themes (Elon, AI, gaming...) live on current attention, not age
    rule = segment_rule(tags) if kind == 'narrative' and tags else None
    if rule:
        sg, name, V = rule
        p.update(stop=V['stop'], tp1=V['t1'], frac=V['frac'], tp2=V['t2'], trail=V['trail'], max_h=V['max_h'], rule=f'{sg}: {name}')
        why += f' [rule {sg}: {name}]'
    event(S, f'BUY {kind} {sym} ${usd:.0f} at {f["price"]:.6g} (impact {f["impact"] * 100:.2f}%) - {why}')
    try: TACC.on_buy(S, event, mint, p, buy_fill)   # owner 12-14: the test account copies proven setups at its own size
    except Exception: event(S, 'test account error: ' + traceback.format_exc().strip().splitlines()[-1])


def close_part(S, mint, frac, value_now, reason):
    p = S['positions'][mint]; units = p['units'] * frac; px_unit = value_now / p['units'] if p['units'] else 0.0
    got, imp = sell_value(mint, units)
    if got is None: got = value_now * frac
    got -= R['fee_usd']
    stake = p['usd'] * frac; pnl = got - stake
    if pnl > 0: S['banked'] += pnl; S['working'] += stake
    else: S['working'] += got
    p['units'] -= units; p['usd'] -= stake; p['realized'] += pnl
    if frac >= 0.999:
        S['trades'].append(dict(mint=mint, sym=p['sym'], kind=p['kind'], t_in=p['t'], t_out=now(), pnl=round(p['realized'], 2), reason=reason,
                                hours=round((now() - p['t']) / 3600, 2), why=p['why'], feat=p.get('feat', {}),
                                px_in=p.get('entry'), usd0=p.get('usd0')))   # audit 12-14 10:48: the BUY event (only 500 kept) was the only entry price record
        del S['positions'][mint]
    event(S, f"SELL {'all' if frac >= 0.999 else 'half'} {p['sym']} ({reason}): ${got:.2f} back, P&L ${pnl:+.2f}" + (' banked' if pnl > 0 else ''))
    try: TACC.on_sell(S, event, mint, frac, px_unit, reason, sell_value)   # owner 12-14: same share, same moment, own-size quote
    except Exception: event(S, 'test account error: ' + traceback.format_exc().strip().splitlines()[-1])


def check_positions(S, flow_rows=None, only=None):
    for mint in list(S['positions']):
        p = S['positions'][mint]
        if only and p['kind'] != only: continue
        val, imp = sell_value(mint, p['units'], p['usd'])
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
            m_ = re.search(r"theme '([^']+)'|topic '([^']+)'", p['why'])
            if m_ and 'revival' not in p['why']: lead(S, p['sym'], p.get('name') or p['sym'], m_.group(1) or m_.group(2))
            close_part(S, mint, frac, val, f'+{ret * 100:.0f}% first target'); p = S['positions'].get(mint)
            if p: p['half'] = True
            continue
        stop = (max(0.0, p['peak'] - trail * (1 + p['peak'])) if trail else 0.0) if p['half'] else p['stop']
        reason = ((f'trailing stop {ret * 100:+.0f}%' if trail else 'stop at entry') if p['half'] and ret <= stop
                  else f'stop-loss {ret * 100:.0f}%' if ret <= stop
                  else f'+{ret * 100:.0f}% second target' if not trail and tp2 and ret >= tp2
                  else f'time limit {age_h:.0f}h' if age_h >= p['max_h']
                  else f"flat after {p['feat'].get('flat_h') or 0:.0f}h ({ret * 100:+.0f}%, best {p['peak'] * 100:+.0f}%)" if (
                      p['kind'] not in FLAT['exempt'] and flat_arm(S, p) and not p['half'] and age_h >= p['feat']['flat_h'] and p['peak'] < FLAT['peak'] and ret < FLAT['now'])
                  else None)
        if not reason and p['kind'] == 'runner' and flow_rows is not None and age_h >= 1 and not p['half']:
            r = flow_rows.get(mint)
            if r is None or (r['flow']['1h']['ratio'] < 0.85 and r['flow']['6h']['ratio'] < 1.0): reason = 'organic buying faded'
        if reason: close_part(S, mint, 1.0, val, reason)




def add_shadows(S, nar):
    """Follow every passing or near-miss narrative signal under all shadow rule sets (see shadow.py)."""
    import shadow
    seen = S.setdefault('shadow_seen', {})
    for x in nar['picks']:
        near = not x['ok'] and len(x.get('failed') or []) == 1 and (x.get('liq') or 0) >= 4000
        if not (x['ok'] or near) or x['mint'] in SH or now() - seen.get(x['mint'], 0) < 24 * 3600 or not shadow_room('narrative'): continue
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


# ---------- fast theme watch: catch a coin tied to a top topic in its first minutes (CLAUDIA, 12-01: +118% in 15 min) ----------
STOCK_WORDS = ('xstock', 'securities', 'tokenized', 'ondo', 'prestocks', 'leveraged', 'staked')   # lab 12-13 11:03: protocol derivatives
# (Hylo Leveraged HYPE / SOL / BTC +54-76% in 24h after Hylo's $9.86M exploit drained its hyUSD pool) move on their protocol, not on
# attention; xHYPE was linked to 'hyperliquid' by its name and became a coin of the day at 09:11 (replay: a fast buy at 09:11 stopped -$10)
# Owner 12-02: "Judge creators by supply held instead of launch count." Launchpad bot wallets show thousands of launches
# (today's top runners: Warren 5,301, SLOP 7,794, Jellykit 2,472, all holding 0%); what can dump on us is supply the
# creator still holds. Every buy path: creator holds <= 10% of supply (Jupiter devBalancePercentage; missing = 0%).
CREATOR_MAX = 10.0
# Owner 12-05 ("yes turn on sell if flat after 2h"): a coin that never reached +10% and is under +5% after 2h is sold before the
# attention fades. Evidence: held >1h 36 trades -$104 (winners' median hold 0.6h); shadow replay on 98 paths: live -$204.52 vs
# flat-2h -$86.51, better in both halves, 36 coins better / 14 worse. NIO keeps its own rules (owner's SOL-down coin).
# Owner 12-05 later: "Don't make the rule permanent. Let's just test all these." -> live A/B: each new position (NIO exempt) takes
# the next arm in turn: no flat exit / flat after 1h / 2h / 4h / 8h (feat['flat_h'], 0 = off); decisions.learn_short scores the arms.
GUARD = dict(t=0.0)


def _guard_tick():
    """Run the main loop's fast stop checks from inside a slow step (no-op until the loop has set GUARD['fn'])."""
    try:
        if GUARD.get('fn'): GUARD['fn']()
    except Exception: pass
FLAT = dict(arms=(0, 1, 2, 4, 8), peak=0.10, now=0.05, exempt=('nio',))


def flat_arm(S, p):
    """This position's flat-exit arm in hours (0 = no flat exit), assigned in rotation on first use."""
    f = p.setdefault('feat', {})
    if 'flat_h' not in f:
        S['flat_ab'] = S.get('flat_ab', -1) + 1; f['flat_h'] = FLAT['arms'][S['flat_ab'] % len(FLAT['arms'])]
    return f['flat_h']
SH = None
# Cycle 12-08 21:33: the shadow book sat at its 150 cap since 12-05 (viral finds hold ~90 slots for up to 48h), so other kinds were
# added only when a slot freed: fast shadows fell 29 -> 7 a day, trend-watch / lesson-blocked shadows (QI 18:38) were often not
# recorded, and narrative pick shadows (cap 40) stopped on 12-02. Viral finds get their own room; every other kind shares 150.
SHADOW_CAP = dict(viral=100, other=150, young=60)
YOUNG = ('fast new', 'fast over cap')
def shadow_room(kind, extra=0, themed=True):
    if SH is None: return False
    if kind in YOUNG:      # cycle 12-09 12:33: young-coin shadows have their own room (40 filled in 1.5h and took the shared room to 145/150);
        yo = [x for x in SH.values() if x.get('kind') in YOUNG]          # unthemed ones (control) <= 15 so themed coins, the buyable ones, get in
        return len(yo) < SHADOW_CAP['young'] and (themed or sum(1 for x in yo if not (x.get('tags') or {}).get('themed')) < 15)
    VK = ('viral', 'breaking', 'big account')   # audit 12-13 04:48: 'big account' shadows (cycle 03:33) passed the viral room's check but
    v = kind in VK                                  # were counted in the 'other' room, where they could crowd out fast-watch shadows
    return sum(1 for x in SH.values() if (x.get('kind') in VK) == v and x.get('kind') not in YOUNG) < SHADOW_CAP['viral' if v else 'other'] + extra
FAST = dict(slots=3, usd=50, min_5m=8.0, max_1h=150.0, min_liq=5e4, max_top=35.0, stop=-0.20, trail=0.10, max_h=24)
# Owner 12-02: "take more risk on low caps as soon as it sees news. Lower caps' organic volume is dramatically different than
# something above $100k-1M, so keep that in account if the safety is flagging." Coins under $1M mcap with a trending-topic
# link: a smaller momentum trigger (+4% in 5 min), liquidity scaled to their size (>= 10% of mcap, at least $5k), and
# organic judged on their own buying (organic buys in the last hour >= 2% of mcap (min $1.5k), >= organic sells, net buyers > 0)
# instead of Jupiter's score label, which marks thin-volume coins 'low'. Rug checks stay hard: mint/freeze off, top
# holders <= 35%, creator <= 50 launches. Own slots, 4% size, wider stop (-30%) for their swings. The short-term lessons
# (decisions.learn_short) switch the tier off by themselves if it loses with enough evidence.
# second waves (owner 12-02): own 2 slots, 4% size, tighter -20% stop, 12% trail (they already ran once)
SW = dict(min_1h=10.0, slots=2, frac=0.04, stop=-0.20, trail=0.12, max_h=24)
LOW = dict(max_mcap=1e6, min_5m=4.0, liq_frac=0.10, min_liq=5e3, org_frac=0.02, org_min=1500, slots=3, frac=0.04, stop=-0.30, trail=0.12, max_h=24)


def low_cap_checks(t, a):
    s1 = t.get('stats1h') or {}; mc = t.get('mcap') or 0; liq = t.get('liquidity') or 0
    need = max(LOW['min_liq'], LOW['liq_frac'] * mc)
    ob, osl = s1.get('buyOrganicVolume') or 0, s1.get('sellOrganicVolume') or 0
    org_need = max(LOW['org_min'], LOW['org_frac'] * mc)          # organic buying measured against the coin's own size
    org_ok = t.get('organicScoreLabel') in ('high', 'medium') or (ob >= org_need and ob >= osl and (s1.get('numNetBuyers') or 0) > 0)
    return [x for x, bad in (('mint authority on', not a.get('mintAuthorityDisabled')), ('freeze authority on', not a.get('freezeAuthorityDisabled')),
                             (f"liquidity ${liq:,.0f} < ${need:,.0f}", liq < need),
                             (f"top holders {a.get('topHoldersPercentage') or 0:.0f}%", (a.get('topHoldersPercentage') or 100) > FAST['max_top']),
                             (f"organic buys 1h ${ob:,.0f} (need ${org_need:,.0f}, >= sells ${osl:,.0f})", not org_ok),
                             (f"creator holds {a.get('devBalancePercentage') or 0:.0f}% of supply", (a.get('devBalancePercentage') or 0) > CREATOR_MAX)) if bad]


from theme_linker import stems, theme_of, STOP4   # shared with the hourly tracker (flow_book.py)


PULSE_SEC = 240


_PULSE = {}


def trend_pulse(S):
    """Every 4 min between full scans (owner 12-02: "getting faster"): the quick sources (investor chatter with 24h
    velocity, two X trends sources, Bluesky, Google News top / business / tech). A new phrase carried by 2+ source
    families (or mentions >= 3x in 24h) becomes a topic at once: fast-watch stems, theme linker list, the 5-min
    attention farm's topic scores, and its first-seen time."""
    t = now(); J = _PULSE
    if J.get('err'): event(S, 'trend pulse error: ' + J.pop('err'))
    got = J.pop('got', None)
    if J.get('th') and J['th'].is_alive(): return
    if got is None:
        if t - S.get('pulse_t', 0) < PULSE_SEC or not S.get('topics40'): return
        # 12-10 04:20: the source fetches (28-40 s) run in a background thread like the scan, so the 30 s fast watch, NIO and
        # stop checks are not held up (slow loops 117-124 s at 03:24 / 03:29 / 04:18); the result is merged on a later loop
        S['pulse_t'] = t; known = {x['topic'] for x in S['topics40']}
        def _go():
            try:
                import trend_pulse as TP
                J['got'] = (TP.pulse(known), t)
            except Exception: J['err'] = traceback.format_exc().strip().splitlines()[-1]
        J['th'] = threading.Thread(target=_go, daemon=True); J['th'].start()
        return
    try:
        import trend_pulse as TP
        raw, t0 = got; known = {x['topic'] for x in S['topics40']}
        new = TP.label([x for x in raw if x['topic'] not in known], t0)
        for x in new:
            S['topics40'].append(dict(topic=x['topic'], sources=x['sources'], example=x['example']))
            S['topic_scores'].append(dict(topic=x['topic'], score=x['score']))
            for k, v in stems([x['topic']]).items(): S['fast_stems'].setdefault(k, v)
            seen_ = x['topic'] in S.setdefault('topic_first', {})   # audit 12-14 16:48: the full scan rebuilds topics40 every 20 min, so the
            S['topic_first'].setdefault(x['topic'], t)               # pulse re-added the same topics as 'new' (107 of the last 300 events, 29
            S.setdefault('topic_states', {})[x['topic']] = x['state']   # topics, up to 7 times each), pushing BUY / SELL out of the log
            if not seen_: event(S, f"pulse: new topic '{x['topic']}' ({', '.join(x['sources'])}{', mentions %.0fx in 24h' % x['velocity'] if x.get('velocity', 0) >= 3 else ''}; {x['state']})")
    except Exception:
        event(S, 'trend pulse error: ' + traceback.format_exc().strip().splitlines()[-1])


def viral_views(mint, t):
    """Most views of any X post the coin links (its X field, DexScreener socials, its description). Owner 12-02: a post
    over 1M views overrides the serial-launcher rule (only that rule). Cached by the narrative scanner's tweet cache."""
    try:
        import narrative_scan as N
        c = N._cache(); urls = [t.get('twitter')]
        d = json.loads(subprocess.run(['curl', '-s', '-m', '10', f'https://api.dexscreener.com/tokens/v1/solana/{mint}'], capture_output=True, text=True).stdout or '[]')
        for p in d if isinstance(d, list) else []:   # lab 12-14 11:03: only pools where the coin is the BASE token (else another coin's posts)
            if isinstance(p, dict) and (p.get('baseToken') or {}).get('address') == mint: urls += [s.get('url') for s in ((p.get('info') or {}).get('socials') or [])]
        urls += re.findall(r'https?://(?:x|twitter)\.com/\w+/status/\d+', json.dumps(t))
        best = max([(N.tweet(u, c) or {}).get('views', 0) for u in dict.fromkeys(filter(None, urls))][:4] or [0])
        N.save_cache(c)
        return best
    except Exception:
        return 0


# ---------- Top-story leader watch (owner 12-02: "should have caught it earlier, it matches the #1 trend and has ran twice...
# Warren Buffett and that narrative aligns with finance and crypto"). The strongest-narrative coins (2-3/3, see
# theme_linker.narrative_strength) on the top-3 stories are polled directly every 60 s (not only when they appear in
# Jupiter's top lists or a 20-min scan) and bought on fresh momentum, first run or second: +3% in 5 min or +5% in 1h with
# net buyers, normal rug checks for their size. Kind 'top story', 3 slots, 5% size (x1.5 for a 3/3 narrative), -20% stop,
# 12% trail, 24h, 30 s checks; the learners track the kind.
LEAD = dict(every=60, min_5m=3.0, min_1h=5.0, slots=3, frac=0.05, strong_mult=1.0, stop=-0.20, trail=0.12, max_h=24,
            tw_live=False, tw_c1=50.0, tw_rule='buy 20% under the peak, live rule')   # 12-09 03:45 strong_mult 1.5 -> 1.0: buys on 2/3+ story strength went 1 of 13, -$113.30 (10 coins, 3 days);
                             # the two 3/3 buys at x1.5 lost -$32.44. Story strength is no edge yet, so no size-up (CHANGELOG 12-09 03:45).
                             # cycle 12-09 00:33: trend-watch real buys only where a lesson favours them; the rest are shadow-traded (tag
                             # tw_paused). Real trend watch lost every day since 12-04 (36 trades, 9 won, -$180.83; 59 trades -$104.82 in all)
                             # and its 98 finished shadows lose under every entry/exit variant in both halves (at the signal -10.4%, best
                             # 20% under the peak -3.9%). Resume when its shadows show a variant or subset positive in both halves (>= 20).


_SWEEP_LINK = {}
SWEEP = dict(every=600, min_6h=100.0, min_1h=50.0, min_mcap=20000, keep_h=6, max_watch=15, recheck_h=2, lead_6h=300.0,
             max_6h=1e6, max_mcap=1e11)   # cycle 12-21 12:33: above these the price data is broken (FEELSGOOD +7.7e9%, mcap $46.6T)


NEWS_OUTLETS = 2   # lab 12-20 20:03: the shared story word must be in headlines (without the outlet) from >= 2 outlets
NEWS_V = 13  # version of the news_hits rules; bump when they tighten so links saved under older rules are dropped (6: 12-10 20:45 CT_LINGO; 7: 23:03 news surge; 8: 12-11 00:33 one everyday word = strict; 9: 01:48 name words never the shared story; 10: 12-11 06:33 memorial / outrage prefixes stripped; 11: 12-12 01:48 names of only everyday words = strict; 12: lab 12-19 14:03 company names skip the full-name text path, filing pages are spam; 13: lab 12-20 20:03 the shared story spans >= 2 outlets)
# (3 = cycle 12-08 15:40: everyday-word names get no news link; 'Memes Into Money' kept its 15:28 link for 6h because this was not bumped;
#  4 = lab 12-08 17:03: no link when the headlines name something longer, 'Honey Badger Silver'; Box Office Mojo pages)
def _sweep_ok(S):
    """Cycle 12-08 00:33: CA 'cyber attack' was bought at 23:06, 3 min after the 23:03 news fix, from a sweep link saved
    before it. News links saved under older news_hits rules no longer count."""
    SM = S.get('sweep_matches') or {}
    bad = [m for m, v in SM.items() if str(v.get('topic', '')).startswith('news: ') and v.get('nv', 1) < NEWS_V]
    seen = S.get('sweep_seen') or {}
    for m in bad: del SM[m]; seen.pop(m, None)       # audit 12-08 16:48: re-checked at the next sweep under the current rules
    if S.get('leaders_nv', 0) < NEWS_V: recheck_news_leaders(S)
    return SM


def recheck_news_leaders(S):
    """Audit 12-12 01:48: a coin of the day made from a news link stayed a topic for 48h after its link was dropped under tighter
    news rules (EMZMEQ 'news: complete failure' -> 'emzmeq'; Eisenkot 'news: new admin' from 12-10 20:45). Once per NEWS_V: every
    coin of the day whose theme is a 'news: ...' link is checked again under the current news_hits rules; under 3 articles -> dropped
    (with its topic row and fast-watch stems)."""
    S['leaders_nv'] = NEWS_V
    L = S.get('leaders') or {}
    for k, v in list(L.items()):
        th = str(v.get('theme') or '')
        if not th.startswith('news: '): continue
        q_ = th[6:].split(' | ')[0].strip()
        # audit 12-21 13:48: a one-word CJK topic ('news: にくまる') came from cjk_name_hits; story_hits sends CJK to cjk_news_hits, which needs
        # >= 2 terms and returns 0, so every such coin of the day would be dropped at the next NEWS_V bump
        n, head = cjk_name_hits(q_) if CJK_NAME_RX.fullmatch(q_) else story_hits(q_)
        if n >= 3: continue
        del L[k]
        S['topics40'] = [x for x in S.get('topics40') or [] if not (x.get('topic') == k and 'coin of the day' in (x.get('sources') or []))]
        for st_ in [a for a, b in (S.get('fast_stems') or {}).items() if b == k]: del S['fast_stems'][st_]
        event(S, f"coin of the day '{k}' dropped: its news link '{th}' no longer holds ({n} articles under the current rules)")


STORY_Q = """For each Solana memecoin below, read what it says about itself (name, launch post, the post it quotes, website, X bio).
If the coin is named after or refers to ONE specific, current news story, event, person, song, video or viral moment outside crypto,
give the SHORTEST Google News search query that finds that story: 1-3 words, its core subject as headlines would write it
(e.g. "UFO files", "Fiona hippo", "Lil Baby"; never add the coin's own extra words). A story reported in Japanese, Korean or Chinese
news: give the query in that language's own script, 2-3 key terms separated by spaces, each of 2+ characters, as its headlines write
them (e.g. "大谷翔平 結婚"). Otherwise null: generic words or animals with no
story, the coin's own brand, crypto projects, launchpads, trading slang, community slogans, old evergreen memes.
Answer only JSON: {{"SYM": "query" or null, ...}}
Coins:
{coins}"""


def post_story_links(coins):
    """Lab 12-11 23:03: runners whose own launch post (or the post it quotes) names a news story our feeds don't carry. ALIEN INU +658%
    in 1h quoted 'New UFO files reveal ... alien bodies' (Pentagon UAP release, 11+ articles that day, not in Google News top / US /
    world / science sections); Dead Fresh Carlton's post: 'Dead Fresh by Lil Baby is insanely viral on TikTok'. The model names the
    story's search query from the coin's profile (runs on the sweep's linker thread, after theme_linker found no topic); the link
    counts only when news_hits finds >= 3 articles in 72h with every query word in the headline (the coin-first news standard).
    Today's 63 missed runners with a profile: 3 linked (ALIEN INU 'UFO files' 11, DEADFRESH 'Lil Baby' 9, Djungelskog 'Ikea orangutan' 6);
    40 top-traded non-runners: 1 (Punch -> 'Punch monkey', defensible). coins: [(mint, jupiter token)]. Returns {mint: (topic, conf, why)}."""
    import theme_linker as TL
    todo = []
    for m, t in coins:
        p = TL.profile(m, t.get('name') or '', t.get('symbol') or '?', (t.get('twitter'), t.get('website')))   # cached by link() just now
        if ' ; ' in p: todo.append((m, t.get('symbol') or '?', p))
    out = {}
    for i in range(0, len(todo), 15):
        b = todo[i:i + 15]
        try:
            r = subprocess.run(['claude', '-p', '--model', TL.MODEL, '--tools', '', '--strict-mcp-config', '--output-format', 'json'],
                               input=STORY_Q.format(coins='\n'.join(f"- ${s}: {p[:700]}" for m, s, p in b)), capture_output=True, text=True,
                               cwd=TL.ROOM, timeout=180)
            txt = json.loads(r.stdout)['result']; a = json.loads(txt[txt.index('{'):txt.rindex('}') + 1])
        except Exception: continue
        for m, s, p in b:
            q = a.get(s) or a.get('$' + s)
            if not isinstance(q, str) or not q.strip() or q.strip().lower() in ('null', 'none'): continue
            n, head = story_hits(q.strip())
            if n >= 3 and _story_fits(q.strip(), p): out[m] = (f"news: {q.strip().lower()}", 0.7, f"its own post's story '{q.strip()}': {n} articles in 72h: {head[:40]}")
    return out


CJK_RX = re.compile(r'[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]')
CJK_SPAM = re.compile(r'仮想通貨|暗号資産|ミームコイン|トークン|コイン|ビットコイン|가상화폐|암호화폐|코인|토큰|비트코인|加密|币|代币|幣', re.I)


def story_hits(q):
    """news_hits for an English story query, cjk_news_hits for one in Japanese / Korean / Chinese script (lab 12-21 08:03)."""
    return cjk_news_hits(q) if CJK_RX.search(q or '') else news_hits(q)


def cjk_news_hits(q, hours=72):
    """Lab 12-21 08:03: news_hits keeps only [a-z0-9], so a story told in Japanese, Korean or Chinese news could never link. SOU (総)
    ran +660% (12-20 09:31) and +107% (12-21 07:33); its site is a jiji.com article: Soja city's mayor names a rescued kitten his
    'private secretary' (55 Japanese articles in 3 days, his post 50M views; English news 0). The model now names such a story in its
    own script ('保護猫 秘書官'); this searches Google News in that language (hangul -> ko, kana -> ja, Han only -> ja then zh-TW).
    A link needs >= 2 terms of >= 2 characters each, every term in the headline, >= 3 headlines from >= 3 outlets in 72h, no coin /
    crypto headlines. Over the 14 cached CJK profiles: SOU 11, Nyaa-Chan (same cat) 13-18, Punch (Ichikawa zoo monkey died) 10-24; Bella,
    Nikumaru, Cheese, Kim Mani 0. Returns (count, a headline)."""
    terms = [w for w in re.split(r'[\s\u3000、,，・]+', (q or '').strip()) if w]
    if len(terms) < 2 or not all(CJK_RX.search(w) and len(w) >= 2 for w in terms): return 0, ''
    key = 'cjk|' + ' '.join(terms)
    c = NEWS_HITS.get(key)
    if c and now() - c[0] < 3600: return c[1], c[2]
    s_ = ''.join(terms)
    langs = (['hl=ko&gl=KR&ceid=KR:ko'] if re.search(r'[\uac00-\ud7af]', s_) else ['hl=ja&gl=JP&ceid=JP:ja'] if re.search(r'[\u3040-\u30ff]', s_)
             else ['hl=ja&gl=JP&ceid=JP:ja', 'hl=zh-TW&gl=TW&ceid=TW:zh-Hant'])
    heads = {}
    try:
        import email.utils, urllib.parse
        for h in langs:
            _guard_tick()
            x = subprocess.run(['curl', '-sL', '-m', '12', 'https://news.google.com/rss/search?q=' + urllib.parse.quote(' '.join(terms)) + '+when:3d&' + h],
                               capture_output=True, text=True).stdout
            for t, d, src in re.findall(r'<item>.*?<title>(.*?)</title>.*?<pubDate>(.*?)</pubDate>.*?<source[^>]*>(.*?)</source>', x, re.S):
                try:
                    if now() - email.utils.parsedate_to_datetime(d).timestamp() > hours * 3600: continue
                except Exception: continue
                b = re.sub(r'<!\[CDATA\[|\]\]>', '', t).rsplit(' - ', 1)[0]
                if all(w in b for w in terms) and not CJK_SPAM.search(b): heads.setdefault(b, src.strip())
    except Exception:
        return 0, ''
    n = len(heads) if len(heads) >= 3 and len(set(heads.values())) >= 3 else 0
    head = next(iter(heads), '')
    NAME_HEADS[' '.join(terms)] = (now(), [h[:110] for h in list(heads)[:4]])
    NEWS_HITS[key] = (now(), n, head)
    return n, head


CJK_NAME_RX = re.compile(r'[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]{2,}')
CJK_BOIL = re.compile(r'＜[^＞]*＞|<[^>]*>|【[^】]*】|\[[^\]]*\]')
CJK_BOILW = {'画像', '写真', '動画', '速報', '記事', '一覧', '公開', '話題', '注目', '発表', '開始', '発売', '情報', '最新', '今日', '本日',
             '사진', '영상', '속보', '기자', '뉴스', '新聞', '報導', '影片', '照片'}


def cjk_name_hits(name, hours=72):
    """Lab 12-21 11:03: the coin-first news check (news_hits) keeps only [a-z0-9], so a coin named in Japanese, Korean or Chinese was
    never searched. Nikumaru (にくまる) ran +927% / +818% (12-20) and +95% (12-21 10:16): the Higashiyama Zoo's baby pygmy hippo was
    named 'にくまる' on 12-20 (14 headlines from 9 outlets, 'カバ' / '物園' in 86%); English news 0, and the own-story model asked for
    the mother's name (0). This searches Google News in the name's language for the quoted name. A link needs the name in every headline
    (no coin / crypto headlines) and ONE shared story: a 2-character run outside the name, not boilerplate ('画像', '話題' ...), in >= 50%
    of the headlines from >= 3 outlets, with >= 3 headlines from >= 3 outlets; a 2-character name needs the strict bar (>= 10 headlines,
    >= 8 outlets, >= 75%), a 1-character name never links. 50 everyday names and big names (猫, 柴犬, 東京, 総理, 김치, 대통령, 特朗普,
    ポムポムプリン ...): none link (the loose bar would have taken 総理, 김치, 赤目). Returns (count, a headline)."""
    nm = (name or '').strip()
    if len(nm) < 2 or not CJK_NAME_RX.fullmatch(nm): return 0, ''
    key = 'cjkname|' + nm
    c = NEWS_HITS.get(key)
    if c and now() - c[0] < 3600: return c[1], c[2]
    langs = (['hl=ko&gl=KR&ceid=KR:ko'] if re.search(r'[\uac00-\ud7af]', nm) else ['hl=ja&gl=JP&ceid=JP:ja'] if re.search(r'[\u3040-\u30ff]', nm)
             else ['hl=ja&gl=JP&ceid=JP:ja', 'hl=zh-TW&gl=TW&ceid=TW:zh-Hant'])
    heads = {}
    try:
        import email.utils, urllib.parse
        for h in langs:
            _guard_tick()
            x = subprocess.run(['curl', '-sL', '-m', '12', 'https://news.google.com/rss/search?q=' + urllib.parse.quote('"' + nm + '"') + '+when:3d&' + h],
                               capture_output=True, text=True).stdout
            for t, d, src in re.findall(r'<item>.*?<title>(.*?)</title>.*?<pubDate>(.*?)</pubDate>.*?<source[^>]*>(.*?)</source>', x, re.S):
                try:
                    if now() - email.utils.parsedate_to_datetime(d).timestamp() > hours * 3600: continue
                except Exception: continue
                b = re.sub(r'<!\[CDATA\[|\]\]>', '', t).rsplit(' - ', 1)[0]
                if nm in b and not CJK_SPAM.search(b): heads.setdefault(b, src.strip())
    except Exception:
        return 0, ''
    cnt, who = {}, {}
    for b, src in heads.items():
        rest = CJK_BOIL.sub(' ', b).replace(nm, ' ')
        for g in {rest[i:i + 2] for i in range(len(rest) - 1) if CJK_RX.match(rest[i]) and CJK_RX.match(rest[i + 1])} - CJK_BOILW:
            cnt[g] = cnt.get(g, 0) + 1; who.setdefault(g, set()).add(src)
    best = max(cnt, key=lambda g: (len(who[g]) >= 3, cnt[g]), default=None)
    share = cnt[best] / len(heads) if best else 0
    outlets = len(set(heads.values()))
    if len(nm) == 2: ok = len(heads) >= 10 and outlets >= 8 and share >= 0.75 and len(who[best]) >= 3
    else: ok = len(heads) >= 3 and outlets >= 3 and share >= 0.5 and len(who[best]) >= 3
    n = len(heads) if ok else 0
    head = next(iter(heads), '')
    NAME_HEADS[nm] = (now(), [h[:110] for h in list(heads)[:4]])
    NEWS_HITS[key] = (now(), n, head)
    return n, head


def cjk_name_news(name, sym):
    """The CJK names in a coin's name and symbol, each through cjk_name_hits. Returns (the name that linked, count, a headline)."""
    for w in dict.fromkeys(CJK_NAME_RX.findall(f"{name or ''} {sym or ''}")):
        n, head = cjk_name_hits(w)
        if n >= 3: return w, n, head
    return None, 0, ''


def _story_fits(q, p):
    """Lab 12-13 02:03: a ONE-word story query is often a surname or a place, so its headlines must share a word with the coin's own
    post. crackcoin's post quotes 'Hinton warns AI attacks could take down major banks'; the model's query 'Hinton' found 9 headlines in
    72h, none about Geoffrey Hinton (Grinchmas at the Beach in Hinton WV x3, Hinton obituaries, a football coach Hinton): it passed the
    shared-story test on 'grinchmas' and became a coin of the day. TOKEN's 'OpenRouter' headlines share 'tokens' / 'agents' with its
    post and stay. Multi-word queries (UFO files, Lil Baby, Punch monkey, Beast Games, Warsaw boar) are not affected."""
    if len(q.split()) != 1: return True
    heads = name_heads(q, 4)
    if not heads: return True                        # nothing stored to compare: keep today's rule
    skip = STORY_SKIP | {'news', 'says', 'said', 'more', 'than', 'year', 'years', 'what', 'after', 'about', 'over', 'into', 'could', 'would',
                         'first', 'last', 'like', 'just', 'here', 'when', 'were', 'been', 'your', 'make', 'takes', 'take', 'down', 'only'}
    stem = lambda t: {w[:5] for w in re.findall(r'[a-z]{4,}', re.sub(r'<[^>]+>', ' ', t.lower())) if w not in skip and w != q.lower()}
    hw = set().union(*(stem(h.rsplit(' - ', 1)[0]) for h in heads))
    own = stem(re.sub(r'^[^;]*;', '', p))            # the profile without the coin's own name / symbol
    return bool(hw & own)


FOUNDER_X = {'a1lon9': 'pump.fun co-founder Alon', 'pumpfun': 'pump.fun', 'pumpdotfun': 'pump.fun', 'toly': 'Solana co-founder Toly',
             'aeyakovenko': 'Solana co-founder Toly',   # lab 12-14 20:03: the owner's evergreen founders (12-03: 'Toly, Alon, pump.fun')
             'mert': 'Helius CEO Mert'}
# lab 12-22 02:03: + @mert (Helius CEO, Solana's RPC company): LANA +3,412% (23:43) and a second LANA +1,125% were missed; the fresh launch
# post (@lanaonrings 23:24, 'Meet LANA ... Mert introduced @LanaAI') quotes @mert's March 'block explorers will be dead by EOY' (105k views),
# so the founder-quote rule keeps it at the launch post's age. RINA +425% (00:49, 'creator fees go directly to @mert', built on Helius) and
# hCAT ('Born from the Helius Privacy Rings narrative') ran on the same ecosystem. 5 of 3,351 cached posts are by @mert, 4 quote him.


def own_post_story(S, m, t):
    """Cycle 12-11 18:33: the runner sweep reads the runner's OWN linked X post (Jupiter's twitter field; one cached fxtwitter call).
    The viral watch only reads coins on Jupiter's 5m/1h lists, so runners from the other lists that link a viral post went unexplained
    (12-09..11: W&K 8.6M views, FARTCAM 8.0M, AVOIDCAT 3.8M, never read). Same bar (1M views or 5,000 likes) and 72h post-age rule as
    the viral watch; the link is 'links @...' so it stays shadow-only (viral_own) while VIRAL['live'] is off."""
    u = t.get('twitter') or ''
    if not re.search(r'(?:x|twitter)\.com/\w+/status/\d+', u): return None
    try:
        import narrative_scan as N
        c = N._cache(); w = N.tweet(u, c); N.save_cache(c)
        viral = lambda x: (x.get('views') or 0) >= VIRAL['min_views'] or (x.get('likes') or 0) >= VIRAL['min_likes']
        # lab 12-14 20:03: a post BY a pump.fun / Solana founder (the owner's evergreen 'Alon, Toly, pump.fun' themes) is the coin's
        # story at any view count: the trenches watch those accounts, so their small posts launch runners before any view bar.
        # 17:03-20:03: HOLY AURA +3,553% (@a1lon9 '@initwithcarl holy aura', 2,029 views), Pick Your Lane +1,573% and start calling
        # +1,301% (@a1lon9's Callout Rewards post, 12k), Alon Coin (quotes @Pumpfun's comp post, the Alon picture) were all missed;
        # PUMPMAS (@Pumpfun's own post) ran +1,452%. Same 72h post age; 'links @' keeps these links shadow-only (viral_own).
        # cycle 12-15 00:33: the same for posts by news accounts (NEWS_X) and accounts with 1M+ followers: HOUSE +697% (@Polymarket
        # 'BREAKING: U.S. home ...', 12k views) and soluna +1,123% (@Polymarket 'Solana now projected to plummet below $50') ran within
        # the hour; earlier CLOUDFLARE, PJN-1 (@Polymarket), Take the Ł (@litecoin). The viral watch only shadows them (big_post, <= 6h).
        hd = lambda x: re.sub(r'^@', '', str(x.get('author') or '')).lower()
        # cycle 12-22 00:33: a post about pump.fun's own company counts like a pump.fun post: Pilly +2,022% / +1,793% / +1,295% (00:04-
        # 00:15, three coins, all missed) ran on @villainonchain's 1.5k-view 'BATON CORPORATION REGISTERED A TRADEMARK CHARACTER DESIGN ...
        # CALLED PILLY? Pumpfun is registered as Baton Corporation LTD in the UK'. 2 of 3,351 cached posts name Baton Corporation, both
        # about Pilly; the bare word 'pump.fun' (246 posts, most just 'launched on pump.fun') stays out.
        founder = lambda x: FOUNDER_X.get(hd(x)) or ('news account' if hd(x) in NEWS_X else None) \
            or ('1M+ followers' if (x.get('followers') or 0) >= VIRAL['big_followers'] else None) \
            or ("about pump.fun's company Baton Corporation" if re.search(r'\bbaton\s+corp', str(x.get('text') or ''), re.I) else None)
        if w and not viral(w) and not founder(w) and w.get('quote_url'):
            # lab 12-14 17:03: a small launch post that QUOTES a viral post is about that post: 'Steve Coin' +3,759% (fees paid to
            # @stevewilldoit) quoted his 2.0M-view 'taking investments in stevewilldoit llc'; DAREKATO +2,367% quoted @penguin_expo's
            # 78M-view stranger-chat site post. 6 of 205 profiled missed runners (72h) quote a 1M+ post; 0 of 40 top-traded non-runners.
            q = dict(author=w.get('quote_author'), text=w.get('quote_text'), views=w.get('quote_views'), likes=w.get('quote_likes'),
                     created=w.get('quote_created'))
            fq = FOUNDER_X.get(hd(q)) if not viral(q) else None
            if fq and (_post_age_h(q, now()) or 0) > VIRAL['max_post_age_h'] and (_post_age_h(w, now()) or 1e9) <= VIRAL['max_post_age_h']:
                # cycle 12-21 03:33: a FRESH launch post that quotes an OLD founder post is today's story (the founder's idea built and
                # launched now), so the launch post itself is kept, at its own age: SOLC 'Solana Classic' +2,040% ($165k, 02:36, missed):
                # @YokaiCapital 00:25 'Took this a little too seriously @toly. I've been building Solana Classic', quoting @toly's May 2025
                # 'if there isn't a solana-classic PoH version...' (576 days old, so the 72h rule dropped it). 3 of 3,358 cached posts
                # are fresh posts quoting an old founder post (SOLC, '@toly asked if memecoins could build a global movement', 'Alon's
                # prophecy'). Old VIRAL / news quotes keep the 72h origin-story rule.
                w = dict(w, founder_quote=f"quotes {fq} @{hd(q)}")
            elif viral(q) or founder(q): w, u = q, w['quote_url']
        if not w or not (viral(w) or founder(w) or w.get('founder_quote')): return None
        age = _post_age_h(w, now())
        if age is None or age > VIRAL['max_post_age_h']: return None
        remember_story(S, dict(w, url=u, founder=None if viral(w) else (founder(w) or w.get('founder_quote'))), m)
        return story_match(S, m, t)
    except Exception:
        return None


def _log_news_link(m, t, sym, name, q, n):
    """Lab 12-21 05:03, measurement only: each runner the sweep links on news about its name is logged with the headlines AND the
    coin's own launch post / site (live/news_links.jsonl), so a later lab can test 'the news story must be the coin's story'. 'The Black
    Swan' (Swan +280%, 03:28) linked on Maritana Minerals' Black Swan gold mine (3 of 9 headlines) while its launch post was a market-crash
    meme ('I sense a black swan coming. They really want 38k'). Only 3 of 90 past news links have a cached profile: no data to judge yet."""
    try:
        post = None; mm = re.search(r'/status/(\d+)', t.get('twitter') or '')
        if mm:
            import narrative_scan as N
            w = (N._cache().get('tweets') or {}).get(mm.group(1)) or {}
            post = dict(author=w.get('author'), text=(w.get('text') or '')[:300], quote=(w.get('quote_text') or '')[:120]) if w else None
        rec = dict(t=now(), mint=m, sym=sym, name=name, q=q, n=n, heads=list((NAME_HEADS.get((q or '').lower().strip()) or (0, []))[1])[:6],
                   post=post, site=t.get('website'), twitter=t.get('twitter'))
        fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live', 'news_links.jsonl')
        with open(fn, 'a') as f: f.write(json.dumps(rec, ensure_ascii=False) + '\n')
    except Exception:
        pass


def _sweep_lead(S, sym, name, c6, topic):
    """Lab 12-10 05:03: a runner the sweep links (+300% in 6h) is a coin of the day AT ONCE, not at the next hourly post-mortem link,
    so its spin-offs match in the next sweep and the 30 s fast watch. 12-10: SHRINCS was linked ~02:00, became a topic only at 04:25,
    and 'Shrinc's Cat' ran +681% unlinked at 03:56. Replay of 8 days of sweep links: +3 runners caught (Shrinc's Cat, 'Elon Reigns
    Again' +1,741% while ELON ran, Satoshi Inu), 0 matches among 40 top-traded non-runners. Generic words never become leaders."""
    if (c6 or 0) < SWEEP['lead_6h'] or SLUR.search(f'{sym or ""} {name or ""}'): return   # owner 12-14: no slur-named coin of the day
    try:
        import narrative_scan as N; common = N.COMMON | N.STOP
    except Exception: common = set()
    for w in (sym, name if len((name or '').split()) == 1 else ''):
        w = re.sub(r'[^a-z0-9]', '', (w or '').lower())
        if len(re.sub(r'[^a-z]', '', w)) < 4 or w in common or re.sub(r'[0-9]+$', '', w) in common or w in STOP4: continue
        try:
            from theme_linker import TICKER_WORDS as _TW
        except Exception: _TW = set()
        if w in _TW: continue                         # audit 12-21 10:58: big Solana tickers never lead (see lead())
        # cycle 12-12 15:33: a runner named exactly after its topic leads too (it was skipped as 'already a topic', but topics drop off
        # the top 40 within hours while their copies keep running: 8 Starknet copies +467..+1,382% missed 12-08..12-12, Satoshi x4,
        # Warren Currency x4, Elon Reigns Again x2, 401K x2; 23 missed runners since 12-03 in all). The hourly check already let such
        # coins lead. A leader that runs again stays the coin of the day for another 48h (Starknet ran 12-08 -> 12-12).
        if w in (S.get('leaders') or {}): S['leaders'][w]['t'] = now(); return
        lead(S, sym, w, topic)
        for k, v in stems([w], coin=True).items(): S.setdefault('fast_stems', {}).setdefault(k, v)
        if S.get('topics40') is not None and w not in {x['topic'] for x in S['topics40']}:
            S['topics40'].append(dict(topic=w, sources=['coin of the day'], example=f"{w} ran on '{topic}'"))
        return


# Lab 12-14 14:03: crypto-native metas start from the RUNNERS, not from news: 24 runners missed in 48h were Bitcoin Runes / Ordinals /
# inscription coins on Solana (Etchy launchpad coins, RTAIL +6,235%, Inscribe +3,763%, runes.fun +1,899%, RuneX, INSCRIBOOR, SEALED
# RUNES); only ORDILINK was linked (by its own name). A runner wave becomes a linker topic while >= 3 runners (+100% 6h / +50% 1h) of
# the last 12 h match it by name, symbol or cached profile; the linker still judges each coin by its own story.
RUNNER_WAVES = {'Bitcoin runes / ordinals wave': (re.compile(r'\brunes?|ordinals?|inscri|\betch|brc-?20|\bord[iy](?!nar|nanc|nat)', re.I),
                 'Bitcoin Runes, Ordinals and inscriptions brought to Solana (launchpads such as Etchy, Inscribe, runes.fun)'),
                # lab 12-15 02:03: 21 stranger-chat coins ran since 12-09 and none was linked: TwoStrangers +9,278% to $2.8M (12-09),
                # ~15 TwoStrangers copies +500..1,000% each, DAREKATO +2,367% (quoting @penguin_expo's 78M-view stranger-chat post),
                # hello stranger +1,444%, NEXT STRANGER +484%. 'Stranger Things' (the show) is not this wave.
                # lab 12-19 05:56: chat phrases only, not any 'stranger': Demy (+545%) was linked by a launch post about 'watching complete
                # strangers ... rally behind a funny little drawing' once the 24h window kept the wave on. Over every runner and cached profile
                # since 12-02 only Demy and STRANGER ('open a letter from a stranger' post) drop; every chat-site member still matches.
                'Random stranger chat wave': (re.compile(r'(?![\s\S]*stranger\s*things)(?:random\s*(?:chat|strangers?)|two\s*strangers|strangers?\s*chat|'
                                                         r'(?:chat|talk|paired)\s*(?:with|to)\s*(?:a\s*)?(?:random\s*)?strangers?|next\s*stranger|hello\s*stranger|'
                                                         r'omegle|chatroulette|darekato|ランダムチャット|誰か)', re.I),
                 'Anonymous random stranger-chat sites and their coins (TwoStrangers, DAREKATO / NEXT STRANGER; '
                 "@penguin_expo's viral stranger-chat post)"),
                # cycle 12-20 18:33: 'get paid to film your hands so robots can learn': Kin3tiq +4,840% to $149k (13:19 launch, 'human motion
                # data for embodied AI'), Sixth Sense Labs (robotics training data from smart glasses), Mimic +747% ('get paid in SOL to film
                # your hands'), all missed (the sweep's linker said no to Kin3tiq twice; the fast watch linked it to the AI wave). Over all
                # 1,109 cached coin profiles (since 12-02) only these three match; 0 of 2,249 logged coin names.
                'Robot training data wave': (re.compile(r'embodied\s*ai|robot(?:s|ic)?\s*(?:foundation\s*models?|training(?:\s*data)?|data(?:sets?)?|'
                                                        r'learn(?:s|ing)?\s*from)|robotics\s*training|(?:film|record|capture)s?\s*(?:of\s*)?(?:your|their|'
                                                        r'human)?\s*hands|manipulation\s*clips|human\s*motion\s*data|teleop(?:eration)?\s*data|'
                                                        r'egocentric\s*(?:video|clips?|data|manipulation)', re.I),
                 'Coins that pay people to film their hands or capture motion data to train robot foundation models (embodied AI): '
                 'Kin3tiq, Mimic, Sixth Sense Labs'),
                # cycle 12-20 21:33: launchpads that put Ethereum tokens on Solana, paired with ETH (the Etchy shape for Ethereum): ETHCH
                # +2,719% (20:52, 'priced in ETH, traded on Solana, twinned on Ethereum', missed) and mETH.markets' METH +247% (21:34, linked
                # only on the linker's 2nd draw, to 'ether'). Of 1,088 cached profiles only these two match; 1 of 2,868 logged names (ETHCH).
                # lab 12-21 02:03: the same meta the other way: InkLaunch +801% / +787% (22:25, 01:43, missed twice while the wave was on:
                # 'Launch on Ink with SOL or ETH | Create an ERC-20 token on Ink mainnet'; Ink = Kraken's Ethereum L2). Over 978 cached
                # profiles and 2,601 logged names only InkLaunch is added.
                'Ethereum-on-Solana launchpad wave': (re.compile(r'\bethch\b|priced\s*in\s*eth\b|paired\s*with\s*eth\b|erc-?20\s*(?:tokens?\s*)?on\s*'
                                                                 r'(?:ethereum|ink)\b|ethereum\s*tokens?\s*(?:at|on)\s*solana|twinned\s*on\s*ethereum|'
                                                                 r'meth\.markets|\blaunch(?:es|ing)?\s*on\s*ink\b|\binklaunch\b', re.I),
                 'Launchpads that bridge Ethereum and Solana: Ethereum tokens on Solana priced in and paired with ETH (ETHCH, mETH.markets), '
                 'or ERC-20 tokens launched on Ink (Ethereum L2) paid with SOL (InkLaunch)'),
                # cycle 12-21 06:33: StonkFun launches ('Launch Solana coins paired with anything': memes, stocks, currencies; the owner's
                # STONK is its token) ran 5 times in 24h, all missed: ZOGE +897% (12-20 13:11) and +592% (12-21 05:26), Memestonk +108%,
                # Moneycoin, and an A-to-Z name +192%. The site / description says StonkFun: 7 of 883 cached profiles match, all StonkFun
                # launches; 0 of 3,746 logged names ('Stonks' meme names do not match).
                'StonkFun launchpad wave': (re.compile(r'stonkfun|stonk\.fun', re.I),
                 'Coins launched on StonkFun, the launchpad for Solana coins paired with anything (memes, stocks, currencies): ZOGE, '
                 'Memestonk, Moneycoin'),
                # cycle 12-21 18:33: Solana Classic (an independent Proof-of-History mainnet with native SOLC; @YokaiCapital's launch post
                # quoted @toly's 'solana-classic' idea) grew its own coins: SOLC +2,040% (00:30), then Classic Cat +111% (17:42, its site is
                # the Solana Classic site), perc +350% (17:52, 'Perpetuals on Solana Classic') and Pump Classic +441% (18:14), all three
                # missed. Of 682 cached profiles only these four match; of 2,807 logged names only SOLC / SCLASSIC 'Solana Classic'.
                # cycle 12-21 21:33: + launch posts by @YokaiCapital, the account that launched Solana Classic (Pump Classic +104% 21:05 'PUMP
                # Classic? bring it onchain!' was missed; YOKAI +2,881% 'needs a token on solana classic!'). 5 of 650 cached profiles name it, all
                # Solana Classic coins; bare 'yokai' (a Japanese spirit) and bare 'classic' (Pepe Classic = 'the original Pepe') stay out.
                'Solana Classic wave': (re.compile(r'solana[\s-]*classic|\bsolc\b|@yokaicapital\b', re.I),
                 'Coins built on or named after Solana Classic, the independent Proof-of-History fork with native SOLC (SOLC, Classic Cat, '
                 'perc perpetuals, Pump Classic)'),
                # lab 12-21 23:03: after Solana Classic ran, old names came back as '<name> Classic': Pepe Classic +77%, dogwifhat classic +57%,
                # four Pump Classic coins (+441 / +201 / +140 / +104%), Bitcoin Classic +1,627%, Classic Cat; TOPBLAST's launch post: 'all these classic
                # coins are running again'. In 2,390 missed runners since 12-02 no 'classic' name ran before 12-21 (9 rows, all today). Matched on
                # the NAME / symbol only (the part before the first ';' of the profile), not site text ('a classic arcade game'); Ethereum Classic out.
                'Classic relaunch wave': (re.compile(r'^[^;]*(?<!ethereum )\bclassic\b', re.I),
                 "Old coin names relaunched as '<name> Classic' after Solana Classic ran (Pepe Classic, dogwifhat classic, Pump Classic, Bitcoin Classic)"),
                # 'Solana Genesis wave' (12-23) dropped at the 12-29 review: no member linked and none ran since 12-26 00:37.
                # cycle 12-24 21:33: 'make a game with AI, launch its coin': streamers such as xQc make Roblox games with Claude (launch posts of
                # xQc and vibe). Imagine Game Studio +289% to $806k, Playmint +18,904% to $790k, Loadout ('The Launchpad for Games') +453% to $5.3M,
                # OOPS +4,681%, Afterparty +112%, Arcadia (built on Imagine) +642%, all missed. Of 1,007 cached profiles 11 match, all members;
                # of 4,026 logged misses only Imagine and BloxForge Game Studio (12-22) match by name. A plain game coin ('play our game') is not this wave.
                'AI game-making wave': (re.compile(r'\b(?:mak(?:e|es|ing)|build(?:s|ing)?|creat(?:e|es|ing)|describe|pitch|prompt)\s+(?:(?:a|an|any|your|own|the|new|'
                                                   r'real|multiplayer|roblox|video|3d|2d|browser|ai|playable|full|entire)\s+){0,4}games?\b|'
                                                   r'\bgames?\s+(?:everyone|anyone|you)\s+(?:prompts?|makes?|builds?)|\bai\s+builds?\s+the\s+games?|'
                                                   r'\bgame\s*(?:engine|studio)\b|\blaunchpad\s+for\s+games\b|\bpowered\s+by\s+imagine\b|@imaginegame|'
                                                   r'\broblox\s+games?\s+with\b', re.I),
                 'Sites and launchpads where anyone makes a video game with AI and launches its coin, after streamers such as xQc made Roblox games '
                 'with Claude (Imagine Game Studio, Playmint, Loadout, OOPS, Afterparty)'),
                # cycle 12-25 09:33: 'Help Somebody', the giving campaign of JellyJelly (app of Venmo co-founder @iqramband): 6 coins ran in 9h and were
                # logged missed (JellyJelly +873% 22:45, a second one 23:05, wobbles +1,717%, JellyTerminal +11,320% to $261k, Racct +1,871%, HELP
                # +240%); only Jelly Accounts linked, to 'trump'. Replay: on at 23:05, the 4 later ones link. Of 2,663 missed coins + 1,026
                # profiles only these match (bare 'jelly' is out: Jellykit is another story).
                'JellyJelly / Help Somebody wave': (re.compile(r'\bjelly\s*jelly\b|\bhelp[\s-]*somebody\b|@iqramband\b|\bjelly\s*(?:terminal|coins?|accounts?)\b', re.I),
                 "Coins around JellyJelly, the app of Venmo co-founder Iqram Magdon-Ismail (@iqramband), and its 'Help Somebody' campaign that gives kids "
                 'their first stock portfolios (Help Somebody, JellyTerminal, Jelly Accounts, Wobbles)'),
                # review 12-26 01:29: Bonkit, a new launchpad in the Bonk family (its page title is '<coin> | bonkit'): Bonk Bat +2,251% to $175k
                # (18:50, 21:05, 23:13), Stupid Inu +1,043% (22:32) and TONIC +692% (23:02) were all logged missed. Of 941 profiles and 4,215 missed
                # coins only these three carry the word.
                'Bonkit launchpad wave': (re.compile(r'\bbonkit\b', re.I),
                 'Coins launched on Bonkit, a new Solana launchpad of the Bonk family (Bonk Bat, Stupid Inu, Tonic)'),
                # cycle 12-26 09:33: Trump ('in its last moments of life') and the CIA chief ('a Maduro-style operation') warn Cuba. Our feeds only had
                # 'cuban' (Google trends, Polymarket), never a story: CTO linked through Trump, but VIVA CUBA LIBRE +1,439% and +843%, Mark Cuban +2,010%
                # (launch post 'Cuba is making headlines'), Free Cuba +508% and a CTO +151% were missed in 6h. 'Mark Cuban' alone does not count.
                'Cuba takeover story': (re.compile(r'\bcuba\b(?!\s+gooding)|(?<!mark )\bcubans?\b', re.I),
                 "Trump and the CIA chief warn Cuba's leadership it could be next after Venezuela; takeover speculation about Cuba (Cuba Take Over, "
                 'Viva Cuba Libre, Free Cuba)'),
                # cycle 12-26 09:33: trading bots run by the mapped brain of a fruit fly (FlyWire): Fly Market Making +2,835% to $170k (04:50), flytrader
                # +1,720% (05:12) and FlyTrader +2,089% (05:33), all missed in 45 minutes, no topic. A plain 'fly' does not count.
                # review 12-27 01:24: + its bee copies: Bee Market Making +1,327% (00:49) was missed; BeeBrain only linked through the linker.
                'Fruit-fly brain trading wave': (re.compile(r'\bfly\s?wire\b|\bdrosophila\b|\bfruit[\s-]*fl(?:y|ies)\b|\bfly[\s-]*trader|\b(?:fly|bee)\s+market\s*mak|\bbee\s?brain\b|@flymarketmaking\b', re.I),
                 'Bots that trade or make markets on Solana with the mapped brain of a fruit fly, the FlyWire connectome (Fly Market Making, FlyTrader, Theseus Fly)'),
                # cycle 12-26 21:33: 'Boycott dexscreener is becoming a massive movement' (paid $300 listings): free rival chart sites and parodies launched
                # their own coins. Dux +596% and Dexless +614% (10:22), DexData +323% to $294k, unpaiddex +617%, Dex +1,624% to $126k, Dexfreener x2 (+1,039%,
                # +1,409%), ChudDex +299%, all missed in 6h, no topic. Of 978 profiles only these 8 match. Many coin sites link to DexScreener, so its bare
                # name never counts; 'Dex' alone does not either.
                'DexScreener boycott wave': (re.compile(r"\bboycott(?:s|ed|ing)?\s+(?:the\s+)?dex|\bdexless\b|\bdux\s?scre|\bdex\s?freener|\bunpaid\s?dex|\bchud\s?dex\b|"
                                                        r"\bdexdata\b|@dexdotmarket\b|\bgets?\s+its\s+own\s+dex\b|\bno\s+more\s+paying\s+\$?300\b|\btoken\s+info\s+updates?\s+cost\s+\$0|"
                                                        r"(?:\balternatives?\s+to|\breplac(?:e|es|ing)|\binstead\s+of|\bbetter\s+than|\bditch(?:ing)?|\bleav(?:e|ing)|"
                                                        r"\bstop\s+(?:using|paying(?:\s+for)?))\s+dex\s?(?:screener|paid)\b|"
                                                        r"\bdex\s?screener\s+(?:alternative|killer|competitor|replacement|(?:has|have)\s+done\s+nothing|is\s+(?:dead|over|a\s+scam))\b", re.I),
                 'Traders boycott DexScreener over paid listings, and free rival chart sites and parodies launch their own coins (Dexless, DuxScrenr, DexData, '
                 'unpaiddex, Dexfreener, ChudDex)'),
                # review 12-27 01:24: 'just buy $1 worth of this coin' ($1, 2 rows, $1.2M -> $1.7M) grew copies in 7 hours: One Dollar Pilly +209% to $361k,
                # Believe In $1 +199% to $219k, 'just buy 1SOL worth of this coin' twice (+61%, and +248% -> +1,026% to $2.1M), all missed, no topic. The
                # largest coins missed that day. Counts on the phrase or on '$1' in the NAME (before the first ';'), never on site text ('a $1 fee').
                'Just buy $1 wave': (re.compile(r"\bjust\s+buy\s+(?:just\s+)?\S{1,8}\s+(?:\S{1,8}\s+)?worth\b|\bbelieve\s+in\s+\$1(?![\d.,]*\d|[kmb]\b)|\b1pilly\b|"
                                                r"^[^;]*(?<![\w$.])\${1,2}1(?![\d.,]*\d|\w)", re.I),
                 "Coins built on the 'just buy $1 worth of this coin' joke: if everyone buys a dollar, it goes up ($1, 1SOL, Believe In $1, One Dollar Pilly)"),
                # cycle 12-27 09:33: coins that are a launch tool or a creator-fee machine themselves, eight runners in 17h and the largest shared cause of
                # misses: KNOTPAD (26 13:20), PAIR +560%, IMP +1,549%, FORK +563%, PLUG +891%, PERQ, Whale +520%, EARLY +615%; before that Dough $320k,
                # Ladder +2,904%, Heartbeat $1.6M, Playmint $791k. Of 895 profiles 31 match, 17 of them runners we missed. The words must stand in the coin's
                # own site, description or bio, never in a launch post; UsePaid's 'creator-fee records' pages do not count.
                'New coin launchers and fee machines wave': (re.compile(
                    r"\b(?:site|description|bio):(?:(?! ; )[\s\S])*?(?:"
                    r"\b(?:launch|create|deploy)\s+(?:an?|your|any)\s+(?:new\s+)?(?:solana\s+|pump\.?fun\s+)?(?:token|coin|memecoin)s?\b|"
                    r"\b(?:first|people'?s|solana|fair|native|agent|own|is\s+an?|pair)\s+(?:[^\s;|]+\s+){0,2}launch\s?pad\b|"
                    r"\bprogrammable\s+coins?\b|\bevery\s+coin\s+gets\b|"
                    r"\b(?:where|turns?|splits?|funded|pays?|buys?|burns?|earn(?:s|ed)?)\b[^|;]{0,60}\bcreator[\s-]+fees?\b(?!\s*(?:(?:&|and)\s+activity|records))|"
                    r"\bcreator[\s-]+fees?\b(?!\s*(?:(?:&|and)\s+activity|records))[^|;]{0,80}\b(?:buy|bought|burn|pay|split|holders?|stakers?|liquidity|spent))", re.I),
                 "Coins that are themselves a new tool to launch Solana coins, or a machine that turns creator fees into buybacks, burns or payouts to holders "
                 '(Dough, Ladder, Plug, Whale, Pair, Early)'),
                # review 12-30: the 'SatRush mining wave' group of 12-27 is out again: all three shadow buys it gave lost 37 to 40%.
                # review 12-28 01:24: coins on the streamer Clavicular and looksmaxing come back in bursts, each time missed: 12-06 (The Market Mover,
                # Quanticular, Testicular), 12-09 (six coins), 12-19 (Clavicular Coin x4, to +2,478%), and 12-28 from 00:25: LOOKSMAX $616k, Involuntary
                # Celibate, Quanticular x2 (+1,339%), Looksmaxing King $458k, minutes after a post of the streamer with 745,000 views. 16 of 2,890 missed
                # coins match, all members; replay over 25 days: 10 of their 27 runs would have had the topic. 'mog' and 'maxxing' alone do not count.
                'Looksmaxing / Clavicular wave': (re.compile(r'\blooks[\s-]?max|\bclavicular\b|\bquanticular\b|\bincels?\b|\binvoluntary\s+celibate', re.I),
                 'Coins about looksmaxing and the streamer Clavicular (@clavicular), his posts and his jokes (Looksmax, Clavicular Coin, Quanticular, '
                 'The Market Mover, Testicular, Involuntary Celibate)'),
                # review 01-02 01:24: new US and Israeli strikes on Iran (first reports 22:26 on 01-01; 'iran' was a topic since 14:39), and war and peace coins
                # ran without one: Warcoin +1,702%, Spread World Peace +1,193%, Year of the Warfighter +577%, Peace Coin +459%; the same on 12-28 (WAR,
                # warcoin $468k, Monitoring the Situation). 12 of 3,241 missed coins match, all members; 7 of their 15 runs would have had the topic.
                # The words must stand in the coin's NAME (before the first ';'); 'trade war' does not count.
                'War and peace coins wave': (re.compile(
                    r"^[^;]*(?:\bwar\s?coin\b|\bww(?:3|iii)\b|(?<!trade )(?<!star )(?<!bidding )(?<!price )\bwar\b(?!\s+(?:chest|machine|again))|\bworld\s+peace\b|"
                    r"\bpeace\s?(?:coin|house|deal|talks|treaty)\b|\bwarfighter|\bmonitoring\s+the\s+situation\b|\biran(?:ian)?s?\b|\btehran\b|\bkhamenei\b|\bceasefire\b)", re.I),
                 'Coins about war and peace in the news, such as the US and Israeli strikes on Iran (Warcoin, World War 3, Spread World Peace, Peace Coin, '
                 'Year of the Warfighter, Monitoring the Situation)'),
                # review 01-02 01:24: coins launched on sir ('SIR | Self-Improving Replicator. Claude agents with their own coin'), which send bits of themselves to
                # other wallets: since 12-31 06:36 SIR +9,302%, self-replicating faucet +12,455%, margaret +1,667%, Herpes +1,194%, Large Meme +755%, BabySir,
                # Kilroy was here. 8 of 3,241 missed coins match, all members; 6 of their 16 runs would have had the topic.
                'Self-replicating agent coins wave': (re.compile(r'\bself[ -]improving\s+replicator|\bself[ -]?replicat|^[^;]*\breplicators?\b', re.I),
                 'Coins launched by the Self-Improving Replicator (SIR): AI agents with their own coin that spread themselves from wallet to wallet '
                 '(SIR, self-replicating faucet, margaret, Self-aware Virus, Large Meme, Herpes)')}
RUNNER_WAVE = dict(min_n=3, hours=24)   # cycle 12-19 03:33: 12 -> 24h. These metas run for days, not hours: the stranger wave had 3 real
# runners in 13h (DAREKATO 12-18 14:12, Smartest Country 'quiz a random stranger' +678% 01:43, TwoStrangers +901% 02:57) and stayed off, so
# TwoStrangers itself was logged missed. Members still need the wave's own words (name / site); the linker's wave links so far are 4/4 sound.


def runner_wave_topics(S, rows=(), late=()):
    """Record runners matching a runner wave (rows: (mint, sym, name, c6)) and return the waves on now as linker topics.
    late: the linker batch whose site / launch post is cached by now (checked again; a coin already counted keeps its first time)."""
    t0 = now(); RW = S.setdefault('runner_waves', {}); ON = S.setdefault('runner_wave_on', {})
    try:
        import theme_linker as TL_; prof = TL_._PROF
        if not prof: prof = json.load(open(TL_.PROFILE_CACHE))   # lab 12-21 20:03: right after a restart the linker has not loaded it yet
    except Exception: prof = {}
    # lab 12-21 20:03: a wave added to RUNNER_WAVES starts with no record, so the runners that made it a wave (counted before it existed)
    # never counted and it could not turn on: the Solana Classic wave (cycle 18:33; SOLC 00:30, Classic Cat 17:42, perc 17:52, Pump Classic
    # 18:14) had 0 entries at 20:03 and Pump Classic's copy was missed again at 19:20. A wave with no record is seeded once from the
    # missed-runner log of its window, at each runner's own first time.
    for w, (rx, _) in RUNNER_WAVES.items():
        if w in RW: continue
        H = RW[w] = {}
        try:
            for ln in open(os.path.join(OUT, 'missed_runners.jsonl')):
                try: r = json.loads(ln)
                except Exception: continue
                m = r.get('mint'); pr = prof.get(m)
                if not m or m in H or t0 - (r.get('t') or 0) > RUNNER_WAVE['hours'] * 3600: continue
                if rx.search(f"{r.get('sym', '')} {r.get('name', '')} {pr.get('p', '') if isinstance(pr, dict) else ''}"):
                    H[m] = [r['t'], r.get('sym', ''), round(r.get('c6') or 0)]
        except Exception: pass
    for again, batch in ((False, rows), (True, late)):
        for m, sym, name, c6 in batch:
            pr = prof.get(m); txt = f"{sym} {name} {pr.get('p', '') if isinstance(pr, dict) else ''}"
            for w, (rx, _) in RUNNER_WAVES.items():
                if rx.search(txt) and not (again and m in RW.get(w, {})): RW.setdefault(w, {})[m] = [t0, sym, round(c6 or 0)]
    out = []
    for w, (rx, desc) in RUNNER_WAVES.items():
        H = RW.get(w) or {}
        for k in [k for k, v in H.items() if t0 - v[0] > 48 * 3600]: del H[k]
        live_ = sorted([v for v in H.values() if t0 - v[0] < RUNNER_WAVE['hours'] * 3600], key=lambda v: -v[2])
        if len(live_) < RUNNER_WAVE['min_n']: ON.pop(w, None); continue
        if w not in ON:   # a wave that comes back after a lapse is a fresh story again (FRESH: real buys only in its first 6h)
            ON[w] = t0; S.setdefault('topic_first', {})[w] = t0
            event(S, f"runner wave on: '{w}' ({len(live_)} runners in {RUNNER_WAVE['hours']}h: " + ', '.join(f'{v[1]} +{v[2]}%' for v in live_[:4]) + ')')
        out.append(dict(topic=w, sources=[f"runner wave: {len(live_)} runners in {RUNNER_WAVE['hours']}h"],
                        example=f"{desc}: " + ', '.join(f'{v[1]} +{v[2]}%' for v in live_[:4])))
    return out


def wave_member(S, m, sym, name):
    """(wave, matched words) when this coin's name, symbol or cached profile uses the words of a runner wave that is on now."""
    try:
        import theme_linker as TL_; pr = TL_._PROF.get(m)
    except Exception: pr = None
    txt = f"{sym} {name} {pr.get('p', '') if isinstance(pr, dict) else ''}"
    for w in (S.get('runner_wave_on') or {}):
        rx = (RUNNER_WAVES.get(w) or (None,))[0]
        hit = rx.search(txt) if rx else None
        if hit: return w, re.sub(r'\s+', ' ', txt[max(0, hit.start() - 25):hit.end() + 25]).strip()
    return None


COTD_FAKE = re.compile(r'reserve|fund|trust|\boil\b|gold|asset|venture|treasury|united states|national')   # lab 12-14 05:03: fake RWA tokens


_RW_DONE = set()
def runner_words_log(rows, late, linked, t0):
    """cycle 12-26 09:33, measurement only: the plain words of every sweep runner's name, site and launch post, once per coin, in
    live/runner_words.jsonl. Fourteen waves were added by hand after 3+ runners had been missed; the coin texts are kept only ~2 days, so an
    automatic 'three runners share a rare word' rule could not be replayed. Letters-only words: no keys, links or addresses in the public repo."""
    fn = os.path.join(OUT, 'runner_words.jsonl')
    try:
        import theme_linker as TL_; new = []
        if not _RW_DONE and os.path.exists(fn): _RW_DONE.update(json.loads(l)['mint'] for l in open(fn))
        for m, sym, name, c6 in list(rows) + list(late):
            pr = TL_._PROF.get(m); p = pr.get('p') if isinstance(pr, dict) else None
            if m in _RW_DONE or not p: continue
            _RW_DONE.add(m); w = list(dict.fromkeys(re.findall(r'(?<![\w/.@])[a-z]{3,15}(?![\w/])', p.lower())))[:80]
            new.append(json.dumps(dict(t=round(t0), mint=m, name=(name or '')[:40], c6=round(c6 or 0), linked=(linked.get(m) or {}).get('topic'), w=' '.join(w)), ensure_ascii=False) + '\n')
        if new:
            with open(fn, 'a') as f: f.writelines(new)
            if os.path.getsize(fn) > 3_000_000: L_ = open(fn).readlines()[-5000:]; open(fn, 'w').writelines(L_)
    except Exception: pass


def runner_sweep(S):
    """Owner 12-02 ("I need you to be able to find these coins before I have to show them to you", ishoespeed +367% in
    6h): every 10 min, every coin RUNNING on the trending lists (GeckoTerminal 6h trending, pump.fun hot, Jupiter 1h
    trending; +100% in 6h or +50% in 1h) is explained: a trending topic (theme stems / aliases), a viral story we saw
    (story_match), or news about its name or about the term its socials search for. Linked coins join the lead watch
    (normal checks: rising now, net buyers, safety_fails, dip entry). Unlinked runners go to live/missed_runners.jsonl
    for the lab: they show which stories our feeds don't carry yet."""
    t0 = now()
    if t0 - S.get('sweep_t', 0) < SWEEP['every']: return
    S['sweep_t'] = t0
    try:
        import narrative_scan as N; cand = list(N.pump_hot().keys())
    except Exception: cand = []
    d = _json_get('https://lite-api.jup.ag/tokens/v2/toptrending/1h?limit=100', 15)
    toks = {t['id']: t for t in (d if isinstance(d, list) else []) if isinstance(t, dict) and t.get('id')}
    miss = [m for m in dict.fromkeys(cand) if m not in toks]
    for i in range(0, len(miss), 50):
        _guard_tick()   # audit 22:48: runner sweep took 31s with no stop check
        d = _json_get('https://lite-api.jup.ag/tokens/v2/search?query=' + ','.join(miss[i:i + 50]), 15)
        for t in d if isinstance(d, list) else []:
            if isinstance(t, dict) and t.get('id'): toks[t['id']] = t
    seen = S.setdefault('sweep_seen', {})
    for k in [k for k, v in seen.items() if t0 - v > SWEEP['recheck_h'] * 3600]: del seen[k]
    SM = {m: v for m, v in _sweep_ok(S).items() if t0 - v['t'] < SWEEP['keep_h'] * 3600}
    old = {m: v for m, v in (S.get('sweep_old') or {}).items() if t0 - v.get('lt', v['t']) < SWEEP['keep_h'] * 3600 and m not in SM}
    ranks = {x['topic']: i + 1 for i, x in enumerate(S.get('topic_scores') or [])}
    st = S.get('fast_stems') or {}; found = []; unl = []; wave_rows = []; own_rows = []
    for m, t in toks.items():
        _guard_tick()
        s6, s1 = (t.get('stats6h') or {}).get('priceChange') or 0, (t.get('stats1h') or {}).get('priceChange') or 0
        name, sym = t.get('name') or '', t.get('symbol') or ''
        if m in seen or m in SM or m in S['positions'] or (t.get('mcap') or 0) < SWEEP['min_mcap']: continue
        if sym.upper() in ('SOL', 'USDC', 'USDT', 'WSOL') or any(w in name.lower() for w in STOCK_WORDS): continue
        if not (s6 >= SWEEP['min_6h'] or s1 >= SWEEP['min_1h']): continue
        # cycle 12-21 12:33: a broken price feed is no runner. 8 of 3,552 missed-runner rows are impossible: FEELSGOOD x6 (+2.0e9% to
        # +7.7e9% in 6h, mcap $12T-$46.6T), GROOV +3.3e8%, '..' +1.3e6%. Linked, one would become a coin of the day and count toward a
        # wave. The largest real runs logged are about +42,000% (Cheese), so +1,000,000% or a $100B memecoin means bad data.
        if s6 > SWEEP['max_6h'] or s1 > SWEEP['max_6h'] or (t.get('mcap') or 0) > SWEEP['max_mcap']: continue
        seen[m] = t0; wave_rows.append((m, sym, name, s6))
        o = old.get(m)          # lab 12-19 02:03: a link lasts keep_h (6h) even after the 15-slot watch drops it (see below)
        if o and t0 - o.get('lt', o['t']) < SWEEP['keep_h'] * 3600 and not (str(o.get('topic', '')).startswith('news: ') and o.get('nv', 1) < NEWS_V):
            SM[m] = dict(o, t=t0, lt=o.get('lt', o['t'])); old.pop(m, None)
            found.append(f"{sym} +{s6:.0f}% 6h ({o['why'][:60]}; kept from {time.strftime('%H:%M', time.gmtime(SM[m]['lt']))})")
            if not o.get('viral_own'): _sweep_lead(S, sym, name, s6, o['topic'])
            else: own_rows.append(dict(mint=m, sym=sym, name=name, c6=round(s6), mcap=round(t.get('mcap') or 0)))
            continue
        topic = theme_of(name, sym, st) if st else None; why = None
        if topic: why = f"named after trending topic '{topic}'"
        if not topic:
            v = story_match(S, m, t)
            if not v: v = own_post_story(S, m, t)
            if v: topic = f"{('founder post' if str(v['author']).lower().lstrip('@') in FOUNDER_X else 'account post') if v.get('founder') else 'viral story'}: @{v['author']}"; why = f"{'links' if m in (v.get('mints') or ()) else 'named after'} @{v['author']}'s {'post (' + v['founder'] + ', ' if v.get('founder') else 'viral post ('}{v['views'] or 0:,.0f} views) \"{v['text'][:50]}\""
        if not topic:
            _n = lambda x: re.sub(r'[^a-z0-9]', '', (x or '').lower())
            # lab 12-19 05:03: a multi-word symbol that is not just the name is searched too: 'TikTok | Official Team' ($TikTok US) found 2
            # articles, its symbol 6 ('Lawmakers Challenge TikTok US on ByteDance Relationship'); 9 such TikTok launches ran +496..+1,495%
            # since 12-02 unlinked. 26 of 2,134 missed coins had such a symbol (Claude AI, Bill Gates, TESLA SI, END THE FED); none of ~300
            # top-traded non-running coins has one. Two real words at least; news_hits keeps its own everyday-word guards.
            sq = [sym] if len(sym.split()) >= 2 and _n(sym) not in _n(name) and len([w for w in re.findall(r'[a-z]+', sym.lower())
                  if w not in ('the', 'coin', 'token', 'official', 'sol', 'inu') and len(w) >= 2]) >= 2 else []
            for q in [name] + sq + social_terms(m):     # a single-word name needs one dominant story (strict; 'Blackout' -> any blackout story);
                core = [w for w in re.findall(r'[a-z]+', q.lower()) if w not in ('the', 'coin', 'token', 'official', 'sol', 'inu')]   # as news_hits searches it
                if len(''.join(core)) < 4: continue     # 'Wrapped Inu' = 'wrapped' alone (12-02); its social search term is
                _guard_tick()                            # audit 12-07 22:48: 63s gaps; each news lookup is a web call
                # lab 12-09 08:03: the coin's single-word name gets the strict one-story test instead of no test (PERIJOVE, the new
                # COVID variant, +611%: 21 headlines in the 72h before its run; 170 single-word runner names since 12-07 -> PERIJOVE,
                # SHRINCS, Neuralese; 40 top-traded non-runners -> none)
                n_news, head = news_hits(q, strict=(q == name and len(core) < 2))
                if n_news >= 3:
                    topic = f"news: {q.lower()}"; why = f"{n_news} news articles in 72h on '{q}': {head[:60]}"
                    S.setdefault('topic_first', {}).setdefault(topic, now()); S.setdefault('topic_states', {})[topic] = 'news (coin-first)'
                    _log_news_link(m, t, sym, name, q, n_news)
                    break
        if not topic and CJK_NAME_RX.search(f"{name} {sym}"):    # lab 12-21 11:03: a name in Japanese / Korean / Chinese script (にくまる)
            q, n_news, head = cjk_name_news(name, sym)
            if q:
                topic = f"news: {q}"; why = f"{n_news} news articles in 72h on '{q}': {head[:60]}"
                S.setdefault('topic_first', {}).setdefault(topic, now()); S.setdefault('topic_states', {})[topic] = 'news (coin-first)'
                _log_news_link(m, t, sym, name, q, n_news)
        row = dict(t=t0, mint=m, sym=sym, name=name, c6=round(s6), c1=round(s1), mcap=round(t.get('mcap') or 0), topic=topic, why=why)
        if topic:
            SM[m] = dict(t=t0, mint=m, sym=sym, topic=topic, rank=ranks.get(topic, 5), strength=1, why=why, nv=NEWS_V)
            if why.startswith('links @'): SM[m]['viral_own'] = True   # audit 12-09 19:48: the viral watch's own finds stay shadow-only
            found.append(f"{sym} +{s6:.0f}% 6h ({why[:70]})")
            if not SM[m].get('viral_own'): _sweep_lead(S, sym, name, s6, topic)
            else: own_rows.append(row)
        else: unl.append((m, t, row))
    # meaning-based link for the rest (12-02 lab: SlopCoin / AGI -> AI wave, STONKMAS -> christmas; 7 of 54 unexplained
    # runners, controls all defensible). The model call runs on a thread (up to a minute) so 30 s stops are never delayed;
    # its answer is applied at the next sweep, 10 min later.
    L = _SWEEP_LINK.pop('res', None) or {}
    pend = {m: (t, row) for m, t, row in (_SWEEP_LINK.pop('todo', None) or [])}
    # cycle 12-18 18:33: a runner is counted at first sight, before the linker thread caches its site / launch post (10 min later), so a
    # coin whose wave shows only on its site never counted (2SAKURAS 'two strangers start beefing' 17:48; BROK 'going onto Bitcoin as
    # inscriptions' 12-12: 2 of the 89 missed runners with a cached profile). The linker's batch is checked again here.
    # lab 12-21 14:03: waves are counted BEFORE the linker's answers are applied. The runner whose own site tips a wave on was checked
    # by wave_member while the wave was still off, then logged missed and left alone for 2h: ROBODATA +473% (robot training data
    # market) turned the robot wave on at 13:16 and was logged missed at that sweep; 2HEARTS +653% the stranger wave 12-19 17:00.
    late_rows = [(m, row['sym'], row['name'], row['c6']) for m, (t, row) in pend.items()]
    try: wave_tops = runner_wave_topics(S, wave_rows, late_rows)   # lab 12-14 14:03: every runner of this sweep counts toward a wave
    except Exception:
        wave_tops = []; event(S, 'runner wave error: ' + traceback.format_exc().strip().splitlines()[-1])
    late_miss = []
    for m, (t, row) in pend.items():
        if m in L and m not in S['positions']:
            tp, cf, why = L[m]; why = f"linker: {why[:70]} ({cf:.2f})"
            if tp.startswith('news: '):                # lab 12-11 23:03: a story found through the coin's own post, as the coin-first news check
                S.setdefault('topic_first', {}).setdefault(tp, now()); S.setdefault('topic_states', {})[tp] = 'news (coin-first)'
            SM[m] = dict(t=t0, mint=m, sym=row['sym'], topic=tp, rank=ranks.get(tp, 5), strength=1, why=why, nv=NEWS_V)   # audit 12-12 01:48:
            # nv: an own-post 'news: ...' link without it was dropped by _sweep_ok at the next sweep (nv 1 < NEWS_V)
            found.append(f"{row['sym']} +{row['c6']}% 6h ({why[:70]})"); _sweep_lead(S, row['sym'], row['name'], row['c6'], tp)
        elif m not in L and m not in S['positions'] and (wv := wave_member(S, m, row['sym'], row['name'])):
            # cycle 12-14 21:33: a runner whose own name / site uses the words of a runner wave that is ON is part of it, even when the
            # linker said no (it read launchpad coins as 'the coin's own brand'): Etchy Balls +2,157% (site: Etchy, 'launch real Runes'),
            # Golditree +744% (on Etchy), HypnoToad ('Bitcoin PEPE inscribed'), MERKLE (Ordinals) were missed after the wave went on
            # (4 of 57 misses); 80 top-traded non-runners: only ETCHY, ORDILINK, BROK match, all real runes coins. No coin of the day
            # from these links (the wave itself is the topic).
            why = f"part of the {wv[0]} ({wv[1]})"
            SM[m] = dict(t=t0, mint=m, sym=row['sym'], topic=wv[0], rank=ranks.get(wv[0], 5), strength=1, why=why, nv=NEWS_V)
            found.append(f"{row['sym']} +{row['c6']}% 6h ({why[:70]})")
        elif m not in L: late_miss.append(row)        # truly unlinked: only now does it count as a miss (12-04: QRL, RUDOLPH were logged
                                                      # missed, then linked 10 min later by this step)
    # lab 12-14 05:03: a big runner with no story (+300% in 6h at $250k-$5M) is itself a coin of the day for the LINKER (48h), so coins
    # that spin off it by meaning link to it: Snowloop ('one snowball rolling in a loop', +1,398% to $852k) after snowball, Heartbeat
    # Cat / Beat Pepe / Faucat after Heartbeat (BEAT +6,278%). Saved A/B (55 missed runners of 48h, 37 controls, 2 draws each): runners
    # 1, 1 -> 5, 4; controls 6, 6 -> 7, 7 (the +1 is Faucat, itself a runner riffing on Heartbeat's fee design). Fake reserve / fund
    # tokens never lead; a leader is never linked to its own topic; no name stems (exact-name copies at ~$30k were most of what a stem
    # replay caught). Linked coins go through every normal check (rising, net buyers, safety, dip entry, FRESH).
    CU = S.setdefault('cotd_unlinked', {})
    for k in [k for k, v in CU.items() if t0 - v['t'] > 48 * 3600]: del CU[k]
    # cycle 12-22 03:33: a runner linked ONLY by its own launch post (viral_own, shadow-only) never became a coin of the day of any kind,
    # so it was treated worse than a runner with no link at all: Pilly ran +10,788% to $624k on a 'Baton Corporation' post (linked 02:14),
    # then a second Pilly (+2,219%) and 'fun' (+1,571%, launch post 'Pilly just went 1m ... everything pump related') were missed. It now
    # becomes a no-story linker topic on the same terms. Linker A/B (2 draws): runners 0, 0 -> 2, 1 of 2; 40 top-traded controls 12, 12 ->
    # 11, 12, none linked to 'pilly'. Everyday words and big tickers never lead from this path ('cooked', 'HOLD', 'Dream', 'SOLANA').
    try:
        import narrative_scan as _N; from theme_linker import TICKER_WORDS as _TW; _cw = _N.COMMON | _N.STOP | STOP4 | _TW
    except Exception: _cw = set()
    own_rows = [r for r in own_rows if (lambda w: w and w not in _cw and re.sub(r'[0-9]+$', '', w) not in _cw)(re.sub(r'[^a-z0-9]', '', (r.get('name') or '').lower()))]
    for row in late_miss + own_rows:
        nm = re.sub(r'\s+', ' ', (row.get('name') or '').strip().lower())
        if (row.get('c6') or 0) >= 300 and 250_000 <= (row.get('mcap') or 0) <= 5_000_000 and len(re.sub(r'[^a-z]', '', nm)) >= 4 \
                and not COTD_FAKE.search(nm) and not SLUR.search(f"{row.get('sym') or ''} {nm}") and nm not in CU and nm not in (S.get('leaders') or {}):
            CU[nm] = dict(t=t0, mint=row['mint'], topic=nm, sources=['coin of the day'],
                          example=f"${row['sym']} ({row.get('name')}) ran +{row['c6']:.0f}% in 6h to ${row['mcap'] / 1e3:,.0f}k mcap")
            kind = 'its own post' if row in own_rows else 'no story'
            event(S, f"coin of the day ({kind}): '{nm}' ({row['sym']} +{row['c6']:.0f}% 6h, ${row['mcap'] / 1e3:,.0f}k) is a linker topic for 48h")
    TF_ = S.setdefault('topic_first', {})   # audit 12-14 10:48: these topics had no first-seen time, so FRESH (no buy once a topic is
    for v in CU.values(): TF_.setdefault(v['topic'], v['t'])   # 6h old) read them as 'unknown age' and allowed buys for all 48h
    cu = [dict(topic=v['topic'], sources=v['sources'], example=v['example']) for v in CU.values()]
    cu += wave_tops                                  # counted above, before the linker's answers (lab 12-21 14:03)
    own = {v['topic']: v['mint'] for v in CU.values()}
    queued = set()
    if unl and S.get('topics40') and not (_SWEEP_LINK.get('th') and _SWEEP_LINK['th'].is_alive()):
        batch = unl[:15]; tops = list(S['topics40']); queued = {m for m, t, r in batch}
        def _go(b=batch, tp=tops, cu=cu, own=own):
            try:
                import theme_linker
                def _c(m, t):
                    c = dict(mint=m, sym=t.get('symbol') or '?', name=t.get('name') or '', twitter=t.get('twitter'), website=t.get('website'))
                    h = name_heads(c['name'])                # lab 12-12 02:03: news about the coin's name goes into its profile. Missed
                    if h:                                    # runners 12-11/12 with name headlines: linked 3 -> 8 of 28 (Starknet x3, Bitcoin
                        c['profile'] = (theme_linker.profile(m, c['name'], c['sym'], (c['twitter'], c['website'])) or '')[:900] + \
                            ' ; news about its name (72h): ' + ' | '.join(h)   # Panic x3 -> quantum); 40 top-traded non-runners: 2 -> 2
                    return c
                cs = [_c(m, t) for m, t, r in b]
                res = theme_linker.link(cs, tp, extra=cu)   # lab 12-11 20:03: Jupiter's X / site
                # links feed the coin's profile (DexScreener has no info for most pump.fun coins): today's missed runners linked 4 -> 10
                try:   # cycle 12-14 03:33: a runner the model leaves unlinked gets a second draw at once (it was asked again only after 2h).
                    # Borderline answers are coin flips: MAGNIFICENT INU (Elon's own post) -> 'elon musk' in 2 of 4 draws, Adelie Penguin
                    # ('the penguin that walked to the mountains') -> year-end memes (nihilist penguin) 2 of 4. Saved A/B runs, union of 2 draws
                    # vs one: runners 15, 12 -> 18 / 110, 14, 13 -> 17, 4, 4 -> 5 / 103; 40 controls 11, 6 -> 11, 12, 9 -> 12, 5, 4 -> 5, the
                    # same defensible names (stock tokens -> AI, HYPE, TRUMP, cbBTC). Tagged '2nd draw' to measure.
                    two = theme_linker.link([c for c in cs if c['mint'] not in res], tp, fresh=True, extra=cu)
                    res.update({m_: (tp_, cf_, '2nd draw: ' + (w_ or '')) for m_, (tp_, cf_, w_) in two.items()})
                except Exception: pass
                res = {m_: v_ for m_, v_ in res.items() if own.get(v_[0]) != m_}   # lab 12-14 05:03: a no-story leader never links to itself
                try: res.update(post_story_links([(m, t) for m, t, r in b if m not in res]))   # lab 12-11 23:03
                except Exception: pass
                _SWEEP_LINK['res'] = res
            except Exception: _SWEEP_LINK['res'] = {}
            _SWEEP_LINK['todo'] = b
        _SWEEP_LINK['th'] = threading.Thread(target=_go, daemon=True); _SWEEP_LINK['th'].start()
    L = {}
    for m, t, row in unl:
        if m in L:
                tp, cf, why = L[m]; why = f"linker: {why[:70]} ({cf:.2f})"
                SM[m] = dict(t=t0, mint=m, sym=row['sym'], topic=tp, rank=ranks.get(tp, 5), strength=1, why=why, nv=NEWS_V)
                found.append(f"{row['sym']} +{row['c6']}% 6h ({why[:70]})")
    rows = list(late_miss)
    for m, t, row in unl:
        if m in queued or m in SM: continue
        if S.get('topics40'): seen.pop(m, None)       # not sent to the linker this sweep (batch full or still busy): retry next sweep
        else: rows.append(row)                        # (it used to be marked seen and never linked)
    for row in rows:
        if row['mint'] not in SM:
            try:
                fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live', 'missed_runners.jsonl')
                with open(fn, 'a') as f: f.write(json.dumps(row) + '\n')
                if os.path.getsize(fn) > 1_500_000:      # keep the last ~3,000 rows (state must not grow without bound)
                    L_ = open(fn).readlines()[-3000:]; open(fn, 'w').writelines(L_)
            except Exception: pass
    S['sweep_matches'] = dict(sorted(SM.items(), key=lambda kv: -kv[1]['t'])[:SWEEP['max_watch']])
    # lab 12-19 02:03: links cut by the 15-slot watch are remembered for the rest of their 6h (keep_h). Before, a linked coin left the
    # watch within ~45 min (5 links a sweep), was re-checked 2h later and the linker's next draw often said no: TRD (The Roblox Dev,
    # 'AI agent' -> AI wave 0.6) linked 21:42, missed 23:48 at +1,405% 6h, linked 00:34, missed 01:54 at +4,706%. Since 12-02: 85 missed
    # rows / 58 coins had the same symbol linked 0-6h before (TAIL +6,235%, Pinu +4,305%, SHRINCS +3,525%, QOOMER +1,770%). The kept link
    # is the coin's own earlier answer, so no new kind of link; a news link made under older news rules is not kept (as _sweep_ok).
    old.update({m: v for m, v in SM.items() if m not in S['sweep_matches']})
    S['sweep_old'] = {m: v for m, v in old.items() if t0 - v.get('lt', v['t']) < SWEEP['keep_h'] * 3600 and m not in S['sweep_matches']}
    if found: event(S, 'runner sweep: linked ' + '; '.join(found[:6]))
    runner_words_log(wave_rows, late_rows, SM, t0)
    try: repeat_name_watch(S, wave_rows, t0)
    except Exception: event(S, 'repeat-name watch error: ' + traceback.format_exc().strip().splitlines()[-1])


def _name_words(sym, name):
    """Distinctive words of a coin's name and symbol (5+ letters, not English, not generic)."""
    try:
        import narrative_scan as N, theme_linker as TL_
        bad = N.COMMON | N.STOP | TL_.GENERIC | TL_.STOP4 | TL_.MASCOTS
    except Exception: bad = set()
    return {w for w in re.findall(r'[a-z]{5,}', f'{name or ""} {sym or ""}'.lower()) if w not in bad
            and w not in ('official', 'token', 'coin', 'solana', 'pump') and not SLUR.search(w)}


def _full_name(name):
    """A coin's whole name, lower case and single-spaced, if it has >= 3 letters (Latin, kana or CJK) and no slur; else None."""
    n = re.sub(r'\s+', ' ', str(name or '').strip().lower())
    return n if len(re.findall(r'[a-z\u3040-\u30ff\u4e00-\u9fff]', n)) >= 3 and not SLUR.search(n) else None


def repeat_name_watch(S, rows, t0):
    """Lab 12-19 08:03, MEASUREMENT ONLY (no links, no buys). 275 of 2,148 missed runners (13%) shared a distinctive name word with
    another missed runner of the 24h before (Clavicular x3 today: +1,323%, +93%, +1,470%; TwoStrangers 14, Heartbeat 12, MrBeast 8),
    210 of them +300%. Whether a new coin named like a runner of the last 24h is worth linking depends on how many such copies die,
    which no log holds: every pump.fun launch (pump_stream) that shares a word with a runner of the last 24h goes to
    live/repeat_names.jsonl; a later lab counts how many became runners (missed_runners.jsonl / sweep links) before any link rule."""
    RW = S.setdefault('runner_words24', {})
    # lab 12-20 11:03: also the runner's WHOLE name. The repeated missed runners are exact full-name copies whose words are all common
    # or non-Latin, so the word match never logged them: 72h of missed runners hold A Horse Everyday x5, Two Hearts x5, Clavicular Coin
    # x4, BREAKING / Samsung / Popcat / Tetsuo Wave x3, OSTR / Sakura / にくまる x2 (25 mints), none in repeat_names.jsonl, while the
    # word match logged 919 launches (donut 94, quantum 93, trump 52 ...) of which 1 ran. Measurement only, like the word rows ('exact').
    RN = S.setdefault('runner_names24', {})
    for m, sym, name, s6 in rows:
        for w in _name_words(sym, name): RW.setdefault(w, dict(t=t0, mint=m, sym=sym, c6=round(s6 or 0)))
        n = _full_name(name)
        if n: RN.setdefault(n, dict(t=t0, mint=m, sym=sym, c6=round(s6 or 0)))
    for D in (RW, RN):
        for w in [w for w, v in D.items() if t0 - v['t'] > 24 * 3600]: del D[w]
    if len(RW) > 600:                                 # bounded: keep the newest
        S['runner_words24'] = RW = dict(sorted(RW.items(), key=lambda kv: -kv[1]['t'])[:600])
    if len(RN) > 600: S['runner_names24'] = RN = dict(sorted(RN.items(), key=lambda kv: -kv[1]['t'])[:600])
    try:
        import pump_stream; snap = pump_stream.snapshot()
    except Exception: return
    last = S.get('repeat_last_t') or (t0 - 600); out = []
    for m, v in snap['new'].items():
        if v['t'] <= last or v['t'] > t0: continue
        hit = sorted(w for w in _name_words(v.get('sym'), v.get('name')) if w in RW and RW[w]['mint'] != m)
        n = _full_name(v.get('name')); ex = n if n and n in RN and RN[n]['mint'] != m else None
        if hit or ex:
            src = RN[ex] if ex else RW[hit[0]]
            out.append(dict(t=round(v['t']), mint=m, sym=v.get('sym'), name=v.get('name'), word=hit[0] if hit else '=' + ex, exact=bool(ex),
                            src=src['sym'], src_mint=src['mint'], src_t=src['t'], src_c6=src['c6']))
    S['repeat_last_t'] = t0
    if out:
        fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live', 'repeat_names.jsonl')
        with open(fn, 'a') as f: f.writelines(json.dumps(r) + '\n' for r in out)
        if os.path.getsize(fn) > 2_000_000: L_ = open(fn).readlines()[-6000:]; open(fn, 'w').writelines(L_)


LAUNCH = dict(every=60, min_age_m=10, max_age_m=180, top=10, max_watch=15)
LAUNCH_SKIP = {'coin', 'token', 'the', 'and', 'inu', 'pump', 'meme', 'official', 'ai', 'sol', 'solana', 'new', 'king', 'baby'}


def launch_watch(S):
    """New pump.fun launches named after a top-10 trending topic (owner 12-02: "find a way to access pump.fun's explore
    page"; the site blocks automation, so pump_stream reads PumpPortal's free launch stream). A launch whose name or
    symbol carries the topic or one of its aliases joins the lead watch once it is 10 min old, where the normal checks
    apply (rising now, net buyers, safety_fails incl. liquidity / organic buys / holders / creator supply) and the buy
    goes through the dip entry. Matches stay for 3h."""
    t0 = now()
    if t0 - S.get('launch_t', 0) < LAUNCH['every']: return
    S['launch_t'] = t0
    _guard_tick()   # audit 12-07 15:33: 66s stop-check gaps (viral watch 34s then launch watch 32s with no check inside)
    try:
        import pump_stream; pump_stream.start(); snap = pump_stream.snapshot()
    except Exception: return
    _guard_tick()
    S['pump_stream'] = dict(connected=snap['connected'], msgs=snap['msgs'], new=len(snap['new']), graduated=len(snap['graduated']), t=t0, since=snap.get('since', 0))
    try: AL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live', 'topic_aliases.json')))
    except Exception: AL = {}
    words = lambda x: re.findall(r'[a-z0-9]+', (x or '').lower())
    keys = []                                          # (rank, topic, phrase words)
    for i, ts in enumerate((S.get('topic_scores') or [])[:LAUNCH['top']]):
        tp = ts['topic']
        for a in [tp] + list((AL.get(tp) or {}).get('aliases') or []):
            w = [x for x in words(a) if x not in LAUNCH_SKIP]
            if w and (len(w) > 1 or len(w[0]) >= 4): keys.append((i + 1, tp, w))
    LW = {m: v for m, v in (S.get('launch_matches') or {}).items() if t0 - v['t'] < LAUNCH['max_age_m'] * 60}
    # every launch already matched (kept or dropped by the 3-per-topic cap): 12-03 the cap dropped older quantum launches,
    # which were then re-matched and re-logged every minute (448 events) and kept flipping in and out of the watch
    seen = {m: t for m, t in (S.get('launch_seen') or {}).items() if t0 - t < LAUNCH['max_age_m'] * 60}
    for m, v in snap['new'].items():
        age = (t0 - v['t']) / 60
        if m in LW or m in seen or not (LAUNCH['min_age_m'] <= age <= LAUNCH['max_age_m']): continue
        nw = set(words(v['name'])) | set(words(v['sym'])); flat = ''.join(words(v['name'])) + ' ' + ''.join(words(v['sym']))
        for rank, tp, w in keys:
            if all(x in nw for x in w) or (len(w) > 1 and ''.join(w) in flat):
                if not set(w) & set(words(tp)):        # alias-only (no topic word in the name): the linker must confirm it,
                    _guard_tick()                      # the linker call can take seconds
                    try:                               # like the scan does ('Wrapped Coin' != Spotify Wrapped, 12-02)
                        import theme_linker
                        if not theme_linker.link([dict(mint=m, sym=v['sym'], name=v['name'])], [tp]).get(m): seen[m] = t0; break
                    except Exception: break
                seen[m] = t0
                LW[m] = dict(t=t0, mint=m, sym=v['sym'] or v['name'][:12], topic=tp, rank=rank, strength=1,
                             why=f"new pump.fun launch '{v['name']}' named after '{' '.join(w)}'")
                event(S, f"launch watch: {v['name']} ({v['sym']}) launched {age:.0f} min ago, named after #{rank} '{tp}'")
                break
    keep, per = {}, {}
    for m, v in sorted(LW.items(), key=lambda kv: (kv[1]['rank'], -kv[1]['t'])):   # max 3 per topic (12-02: Buffett copies filled the list)
        if per.get(v['topic'], 0) < 3 and len(keep) < LAUNCH['max_watch']: keep[m] = v; per[v['topic']] = per.get(v['topic'], 0) + 1
    S['launch_matches'] = keep; S['launch_seen'] = seen


def lead_watch(S):
    t0 = now(); W = list(S.get('lead_watch') or [])
    W += [v for m, v in list((S.get('launch_matches') or {}).items()) + list(_sweep_ok(S).items()) if m not in {w['mint'] for w in W}]   # trend-named pump.fun launches
    if not W or t0 - S.get('lead_t', 0) < LEAD['every']: return
    S['lead_t'] = t0
    d = _json_get('https://lite-api.jup.ag/tokens/v2/search?query=' + ','.join(w['mint'] for w in W), 15)
    J = {t['id']: t for t in (d if isinstance(d, list) else []) if isinstance(t, dict) and t.get('id')}
    recent = blocked_rebuy(S, t0)
    for w in W:
        t = J.get(w['mint']); m = w['mint']
        if not t or m in S['positions'] or m in recent: continue
        s5, s1 = t.get('stats5m') or {}, t.get('stats1h') or {}
        c5, c1, nb = s5.get('priceChange') or 0, s1.get('priceChange') or 0, s5.get('numNetBuyers') or 0
        if not ((c5 >= LEAD['min_5m'] or c1 >= LEAD['min_1h']) and c5 > 0 and nb > 0 and c1 <= 300): continue   # rising NOW, not a
        # spike already dumping (12-02: Mr. Mmmmm bought at -32% in 5 min on a +217% hour)
        mc = t.get('mcap') or 0; low = 0 < mc < LOW['max_mcap']
        fails = safety_fails(t, t.get('audit') or {}, low)
        why = (f"{'top story' if w['rank'] <= 3 and w['strength'] >= 2 else 'trend watch'} #{w['rank']} '{w['topic']}': {t.get('name')} ({w['sym']}) narrative {w['strength']}/3 ({w['why'][:60]}); "
               f"+{c5:.1f}% 5m, +{c1:.0f}% 1h, mcap ${mc:,.0f}")
        if fails: skip_once(S, m, ', '.join(fails), f'skip {why}: ' + ', '.join(fails)); S['lead_t'] = t0; continue
        nm = lambda x: re.sub(r'[^a-z0-9]', '', (x or '').lower())       # '$warren$' == 'WARREN' == 'Warren' (12-02)
        held = {nm(p['sym']) for p in S['positions'].values()} | {nm(v.get('sym')) for k, v in (S.get('pending') or {}).items() if k != m}
        if nm(w['sym']) in held: skip_once(S, m, 'held', f'skip {why}: already hold / waiting on a {w["sym"]} (one coin per name)'); continue
        feat = dict(cap_tier=__import__('shadow').cap_tier(mc), coin_age_h=coin_age_h(t), topic=w['topic'], c5=round(c5, 1), c1=round(c1, 1),
                    strength=w['strength'], rank=w['rank'], fresh=False, trend_state=(S.get('topic_states') or {}).get(w['topic'], 'unlabelled'))
        kind = 'top story' if w['rank'] <= 3 and w['strength'] >= 2 else 'trend watch'   # top-story size only for >= 2/3 narratives
        v, mult = short_lesson(S, kind, feat)
        own = w.get('viral_own') and not VIRAL['live']   # audit 12-09 19:48: a coin linked only by its own viral post is the viral
                                                         # watch's find; that watch is in shadow mode, so no real buy through here
        # cycle 12-11 12:33: trend-watch signals already up >= 50% in the hour, bought 20% under their peak with the live exit
        # (-25 / half +25 / rest +50 / 24h), were the one subset of the lesson-blocked shadows that paid: fresh or unknown story
        # n=24 (23 coins, 12-03..12-10) +10.2%, halves +4.7 / +15.7, +7.3% without the best coin, 6 of 8 days up (all 69 at any
        # story age +5.7%, halves +5.1 / +6.3). These buy for real on that exact rule, past the trend-watch lesson; FRESH still applies.
        tw_rule = kind == 'trend watch' and not own and c1 >= LEAD['tw_c1'] and LEAD.get('tw_rule')
        if tw_rule: feat['tw_rule'] = tw_rule; mult = 1.0
        if v == 'avoid' and not tw_rule:
            skip_once(S, m, 'lesson', f'skip {why}: lessons say {kind} buys lose')
            try:                                       # measure what the learner's skips miss (12-03: q/acc +8,499%, Qoomer
                import shadow                          # +1,658%, QI, PQB skipped by the coin-age lesson while the story was young)
                if SH is not None and m not in SH and shadow_room(kind):
                    shadow.add(SH, m, dict(sym=w['sym'], kind=kind, tags=dict(feat, lesson_blocked=True)), buy_fill(m, 50))
            except Exception: pass
            continue
        if own or kind == 'trend watch' and not LEAD['tw_live'] and v != 'favour' and not tw_rule:   # paused (see LEAD): measured, not bought
            try:
                import shadow
                if SH is not None and m not in SH and shadow_room(kind):
                    event(S, f'shadow only {why}: ' + ('viral watch in shadow mode' if own else 'trend watch paused (12-09: -$181 over 36 trades since 12-04) unless a lesson favours it'))
                    shadow.add(SH, m, dict(sym=w['sym'], kind=kind, tags=dict(feat, tw_paused=True, viral_own=bool(own))), buy_fill(m, 50))
            except Exception: pass
            continue
        if sum(1 for p in S['positions'].values() if p['kind'] == kind) >= LEAD['slots']: event(S, f'skip {why}: {kind} slots full'); continue
        frac = LEAD['frac'] * (LEAD['strong_mult'] if w['strength'] >= 3 else 1) if kind == 'top story' else R['nar_frac']
        if tw_rule:                                    # keep measuring the subset under every variant (tag tw_rule)
            try:
                import shadow
                if SH is not None and m not in SH and shadow_room(kind) and stale_story(S, kind, feat) is None:   # audit 13:48: a stale
                    # story is skipped in open_pos and shadowed there under its own tag (stale_story), not as a tw_rule signal
                    shadow.add(SH, m, dict(sym=w['sym'], kind=kind, tags=dict(feat, tw_rule=True)), buy_fill(m, 50))
            except Exception: pass
        open_pos(S, kind, m, w['sym'], size(S, frac * mult), why, feat=feat)
        if m in S['positions'] and not tw_rule: S['positions'][m].update(stop=LEAD['stop'], trail=LEAD['trail'], max_h=LEAD['max_h'], tp2=None)


TURN = dict(th=None, notes=[], err=None, t=0)


def turn_watch_tick(S):
    """turn_watch.run in a thread (its feeds can take a minute; the stops must not wait), its notes logged here."""
    if TURN['th'] is not None and not TURN['th'].is_alive():
        for n_ in TURN['notes']: event(S, n_)
        if TURN['err']: event(S, f"turn watch error: {TURN['err']}")
        TURN.update(th=None, notes=[], err=None)
    if TURN['th'] is None and now() - TURN['t'] >= 60:
        TURN['t'] = now()
        def _go():
            try:
                import turn_watch; TURN['notes'] = turn_watch.run()
            except Exception as e: TURN['err'] = str(e)[:200]
        TURN['th'] = threading.Thread(target=_go, daemon=True); TURN['th'].start()


def short_lesson(S, kind, feat):
    """(verdict, size multiplier) from the short-term trader's own closed trades (decisions.learn_short, refreshed each
    scan): 'avoid' skips the entry, 'favour' sizes it 1.5x. Needs >= 8 trades over >= 4 coins and >= 2 days."""
    b = (S.get('short_lessons') or {}).get('buckets', {}).get(f"{kind}|{feat.get('cap_tier')}|{'fresh' if feat.get('fresh') else 'older'}")
    v = (b or {}).get('verdict', 'learning')
    sv = ((S.get('short_lessons') or {}).get('states', {}).get(feat.get('trend_state')) or {}).get('verdict')   # trend state (12-02)
    if sv == 'avoid': v = 'avoid'
    import decisions                                   # coin age (owner 12-02: how new or old the coin is)
    av = ((S.get('short_lessons') or {}).get('ages', {}).get(decisions.age_bucket(feat.get('coin_age_h'))) or {}).get('verdict')
    if av == 'avoid': v = 'avoid'
    elif av == 'favour' and v != 'avoid': v = 'favour'
    SLx = S.get('short_lessons') or {}                 # owner 12-08: which narratives / story sizes pay (same evidence bar, not one story)
    for tab, key in (('narratives', decisions.narrative(feat.get('topic'), kind)), ('sizes', decisions.story_size(feat.get('rank'), feat.get('topic')))):
        nv = ((SLx.get(tab) or {}).get(key) or {}).get('verdict') if key else None
        if nv == 'avoid': v = 'avoid'
        elif nv == 'favour' and v != 'avoid': v = 'favour'
    return v, 1.5 if v == 'favour' else 1.0


def coin_age_h(t):
    """Hours since the coin's first pool (Jupiter firstPool.createdAt); None if unknown. Owner 12-02: the learners must
    know how new or old a coin is (a coin made minutes ago vs an old coin reviving behave differently)."""
    try:
        fp = (t.get('firstPool') or {}).get('createdAt')
        return round((now() - dt.datetime.fromisoformat(fp.replace('Z', '+00:00')).timestamp()) / 3600, 2) if fp else None
    except Exception: return None


NEWS_HITS = {}
NAME_HEADS = {}   # lab 12-12 02:03: the headlines news_hits kept for a name (before the one-story tests), for the linker's profile


def name_heads(name, k=4):
    """Headlines about a coin's own name that news_hits found in the last hour's lookup (72h window, crypto / price pages out).
    Lab 12-12 02:03: the runner sweep adds them to the coin's linker profile, so the model sees the story behind a name it cannot
    know (Starknet copies +796% / +1,287%: 'Starknet open-sources post-quantum Layer 1 code' -> quantum)."""
    c = NAME_HEADS.get((name or '').lower().strip())
    return list(c[1][:k]) if c and now() - c[0] < 3600 else []


CT_LINGO = {'admin', 'admins', 'cto', 'dev', 'devs', 'takeover', 'relaunch', 'migration', 'raid', 'holders', 'community'}   # crypto-community
                                                     # slang in coin names and X search terms, never a news story on its own


# lab 12-19 14:03: a company's legal name ('Starbucks Corporation' +784%, coin of the day at 13:17 on stock pieces about a former CEO's cafe deal)
# is in the TEXT of routine business news every day: the full-name text path (made for people, 'Justice For Linda Mattox') skips it
COMPANY = re.compile(r'\b(corporation|corp|inc|incorporated|company|ltd|limited|llc|plc|holdings|group)\b')
OUTCRY = re.compile(r'^(justice (for|4)|rip|r i p|rest in peace|in memory of|pray for|prayers for|remembering|long live|free|save) +')
OUTCRY_HARM = re.compile(r'\b(shot|shoots?|shooting|killed|kills?|killing|killer|death|dead|died|dies|murder\w*|abuse\w*|petition|lawsuit|vigil'
                         r'|mourn\w*|memorial|funeral|charged|charges|arrest\w*|euthani[sz]ed|cruelty|justice|protest\w*|rally|slain|stabbed|beaten'
                         r'|tased|tasing|missing)\b')
OUTCRY_SPAM = re.compile(r'bleap|exchange rate|price|coin|crypto|token|obituar|funeral home|funeral directors|legacy com')
def _outcry_story(word, hours=72):
    """Cycle 12-19 12:33 ('Justice for Quinn' +978% at 00:51, $46k, missed): the slogan names a person or animal by ONE short word,
    which the one-word rules turn down ('quinn' is under 6 letters; its headlines mix Olivia Kim Quinn with coach Dan Quinn).
    Counts headlines with the word AND a harm word (shot, killed, lawsuit, vigil, justice ...), crypto / price / obituary pages out:
    >= 8 from >= 5 outlets, one other word in >= 75% of them. Test 12-19: Quinn 31 headlines, 15 outlets, 'olivia' 30 -> link;
    Free Luigi 50/40, 'mangione' 50 -> link; 16 control names fail (Save Gaza 'strike' 57%, Pray for Ukraine 'kyiv' 5/9, RIP Sarah
    after obituaries 3, Justice for Tyler 6, Dan, John, Mark, Max, Bella, Ozzy, George, Maria, Charlie, Iran, Kota, Poppy, Pablo).
    Returns (count, headline) or None."""
    key = word + '|outcry'
    c = NEWS_HITS.get(key)
    if c and now() - c[0] < 3600: return (c[1], c[2]) if c[1] else None
    r = (0, '')
    try:
        import collections, email.utils
        x = subprocess.run(['curl', '-sL', '-m', '12', '-A', 'Mozilla/5.0', 'https://news.google.com/rss/search?q=%22' + word + '%22&hl=en-US&gl=US&ceid=US:en'],
                           capture_output=True, text=True).stdout
        pat = re.compile(rf'(?<![a-z]){re.escape(word)}(?![a-z])'); keep = []
        for t, d in re.findall(r'<item>.*?<title>(.*?)</title>.*?<pubDate>(.*?)</pubDate>', x, re.S):
            if now() - email.utils.parsedate_to_datetime(d).timestamp() > hours * 3600: continue
            tl = re.sub(r'[^a-z0-9 ]', ' ', t.lower())
            if OUTCRY_SPAM.search(tl) or not pat.search(tl): continue
            if OUTCRY_HARM.search(re.sub(r'[^a-z0-9 ]', ' ', t.rsplit(' - ', 1)[0].lower())): keep.append(t)
        outl = {t.rsplit(' - ', 1)[-1].strip().lower() for t in keep if ' - ' in t}
        hb = [re.sub(r'<[^>]+>', ' ', t).rsplit(' - ', 1)[0].lower() for t in keep]
        cw = collections.Counter(w for b in hb for w in set(re.findall(r'[a-z]{4,}', b)) if w != word and not OUTCRY_HARM.fullmatch(w)
                                 and w not in STORY_SKIP and w not in ('news', 'says', 'said', 'what', 'more', 'than', 'year', 'years',
                                                                      'after', 'over', 'into', 'with', 'from'))
        if len(keep) >= 8 and len(outl) >= 5 and cw and cw.most_common(1)[0][1] >= 0.75 * len(keep):
            r = (len(keep), re.sub(r'<!\[CDATA\[|\]\]>', '', keep[0])[:90])
    except Exception:
        r = (0, '')
    NEWS_HITS[key] = (now(), r[0], r[1])
    return r if r[0] else None

def news_hits(name, hours=72, strict=False):
    """Recent news articles about a coin's own name (Google News search, cached 1h). Owner 12-02 (FIONA): stories outside
    our feeds (regional / national news: a famous zoo hippo dies, a celebration of life) still make coins move; checking
    the news FROM the coin catches them. Returns (count in the last `hours`, a headline).
    strict (lab 12-09 08:03, runner sweep's single-word names): ONE dominant story: >= 10 headlines from >= 8 outlets and one word in
    >= 75% of them (PERIJOVE: 39 headlines, 'covid' 97%; Saturn 41%, MrBeast 19%, Uranus horoscopes from 4 outlets fail)."""
    q = re.sub(r'[^a-z0-9 ]', ' ', (name or '').lower()).strip()
    q0 = q; q = OUTCRY.sub('', q).strip() or q0
    if q != q0 and len(q.split()) == 1: strict = True   # what is left is one word: one dominant story, as for one-word names
    # cycle 12-11 06:33: memorial / outrage coins ('Justice for Liang Jie Cai' +691% 12-03, +768% 12-05, +95% 12-11) search
    # the person or animal, not the slogan: headlines say 'subway killing of chef Liang Jie Cai' (22-35 articles), never
    # 'justice for'. 6 such names in 1,086 missed runners; at their run times only Liang links (Wilbur = a venue, strict -> 0)
    q = ' '.join(w for w in q.split() if w not in ('the', 'coin', 'token', 'official', 'sol', 'inu', 'a', 'an', 'of', 'meme', 'memes', 'memecoin')
                 and len(w) > 1)                     # cycle 12-08 15:33: the 's' of "Jackson's" is no word
    # lab 12-07 11:03: 'A Meme Coin' became 'a meme' and matched 4 headlines about 'a meme coin' (generic words never match alone)
    if not q: return 0, ''
    if q != q0 and ' ' not in q and len(q) >= 4:     # cycle 12-19 12:33: an outcry name left with ONE word ('Justice for Quinn' -> 'quinn')
        r = _outcry_story(q, hours)                  # needs its own harm-word story; if there is none, the normal checks below decide
        if r: return r
    if len(q) < 6 and ' ' not in q: return 0, ''      # short single words collide with everyday news
    distinct = q.split()
    try:
        import narrative_scan as N
        if ' ' not in q and (q in N.COMMON or q in N.STOP or q in ('useless', 'nothing', 'everything', 'happy', 'money', 'wrapped')): return 0, ''   # an English word, not a name
        # lab 12-09: 'wrapped' = wrapped tokens (Wrapped SOL -> 'wrapped'), never Spotify Wrapped news
        # cycle 12-08 15:33: 'Memes Into Money' became 'into money' and matched 'turning racing magic into money', 'data centres
        # turning into money spinners'...: a name left with only everyday words is a phrase, not a story
        distinct = [w for w in q.split() if w not in N.STOP and len(w) >= 3 and w not in CT_LINGO]
        if not distinct: return 0, ''                 # 12-10 20:45: 'New Admin' (a coin's X search term, community-takeover slang)
                                                     # matched 4 headlines on a county's new administrator and linked Eisenkot +963%
        if len(distinct) == 1 and distinct[0] in N.COMMON: strict = True
        if len(distinct) >= 2 and all(w in N.COMMON for w in distinct): strict = True
        # audit 12-12 01:48: a name made ONLY of everyday words is a phrase too ('Complete Failure' +1,520% matched 4 headlines that
        # quote a driver calling a season a 'complete failure', became coin of the day). Strict keeps real ones: 'Stop Asian Hate'
        # 10 (the Jacky Liang story), 'Complete Failure' 0
        # cycle 12-11 00:33: a name left with ONE everyday word is judged like a one-word name (one dominant story or a news
        # surge): 'The Next Apple' (Tesla Era +1,139%) matched 4 Apple headlines with 'next' in them; past links of this shape
        # were 8 false (Orange Man x4 = a missing man from Orange, Santa Hat, The Boys Club, Just Decided, The Next Apple),
        # Rob Run x2 real (the game's own news; lost), Captain X unclear
    except Exception: pass
    key = q + ('|strict' if strict else '')
    c = NEWS_HITS.get(key)
    if c and now() - c[0] < 3600: return c[1], c[2]
    try:
        def gnews(query):
            x = subprocess.run(['curl', '-sL', '-m', '12', '-A', 'Mozilla/5.0', 'https://news.google.com/rss/search?q=' + query + '&hl=en-US&gl=US&ceid=US:en'],
                               capture_output=True, text=True).stdout
            return re.findall(r'<item>.*?<title>(.*?)</title>.*?<pubDate>(.*?)</pubDate>', x, re.S)
        items = gnews('%22' + q.replace(' ', '+') + '%22')
        import email.utils
        spam = re.compile(r'cryptorank|coinmarketcap|coingecko|price prediction|airdrop|presale|token(omics)?\b|\bcoin\b|crypto|memecoin|dexscreener'
                          r'|price history|historical data|\bcharts?\b|live price|price today|market cap|/usd|\busd\)|to usd|traders union|coincodex|coinlore'
                          r'|binance|bitget|mexc|kucoin|gate\.io|bybit|okx|\bwallet\b|\bswap\b|\bstaking\b|how to buy|bleap|exchange rate|box office mojo|stock price|\bquote\b'
                          r'|\bform (3|4|5|144|8-k|10-q|10-k|13f|13d|13g|s-1)\b|\bsec filings?\b|options chain', re.I)   # lab 12-19 14:03: insider-filing pages ('Form 4 NVIDIA Corporation') are no story
        # 12-02: FONE 'Price History' pages; 12-08: Bleap price pages
        pats = [re.compile(rf'(?<![a-z]){re.escape(w)}(?![a-z])') for w in q.split()]   # every name word, as whole words ('Pois' != 'POIs')
        keep = lambda items: [t for t, d in items if now() - email.utils.parsedate_to_datetime(d).timestamp() < hours * 3600
                              and all(p.search(re.sub(r'[^a-z0-9 ]', ' ', t.lower())) for p in pats) and not spam.search(t)]
        fresh = keep(items)
        if len(fresh) < 3 and len(distinct) >= 2:    # cycle 12-08 15:33: the words can stand apart in headlines ("Michael Jackson's
            _guard_tick(); fresh = keep(gnews('+'.join('%22' + w + '%22' for w in q.split())))   # Iconic 1982 Red 'Thriller' Jacket", 80 articles; coin
            # "Jackson's Red Jacket" +2,505%): every word still has to be in the headline and the shared-story check below still applies
        if len(fresh) < 3 and 2 <= len(q.split()) <= 3 and len(distinct) >= 2 and not strict and not COMPANY.search(q):   # cycle 12-13 09:33: a person's full name
            # (2-3 words) found in the TEXT of >= 5 articles from >= 3 outlets in the window, the headlines sharing one story word in
            # >= 50% of them, counts even when the headlines describe instead of naming: 'Justice For Linda Mattox' +1,198% (16 articles,
            # 14 outlets, 'woman' in 11: 'Entire police department resigns after ... tasing elderly woman'), 1 headline names her.
            # Tested on the 30 two-three-word names of the last 30h's missed runners: only Linda Mattox passes (FORTNITE INFINITE 4/21,
            # Heartbeat Cat 1 outlet fail); 13 non-runner names: 0. The shared-story checks below still apply.
            wide = [t for t, d in items if now() - email.utils.parsedate_to_datetime(d).timestamp() < hours * 3600 and not spam.search(t)]
            if len(wide) >= 5:
                import collections
                hb = [re.sub(r'<[^>]+>', ' ', t).rsplit(' - ', 1)[0].lower() for t in wide]
                outl = {t.rsplit(' - ', 1)[-1].strip().lower() for t in wide if ' - ' in t}
                cw = collections.Counter(w for b in hb for w in set(re.findall(r'[a-z]{4,}', b)) if w not in q.split() and w not in STORY_SKIP
                                         and w not in ('news', 'says', 'said', 'what', 'more', 'than', 'year', 'years'))
                if cw and cw.most_common(1)[0][1] >= 0.5 * len(wide) and len(outl) >= 3: fresh = wide
        NAME_HEADS[(name or '').lower().strip()] = (now(), [re.sub(r'<!\[CDATA\[|\]\]>', '', t)[:110] for t in fresh[:4]])   # lab 12-12 02:03
        if len(fresh) >= 3:                          # the headlines must share ONE story (12-02 STEADY: 86 articles, an obituary,
            import collections                       # rates, 'steady' anything = an English word, not a story). Lab 12-07 23:03: also
            # multi-word names: 'cyber attack' (ca) matched 28 unrelated hacks (a Greek tax site...); a phrase that is always in the news is no story
            cnt = collections.Counter(w for t in fresh for w in set(re.findall(r'[a-z]{4,}', re.sub(r'<[^>]+>', ' ', t.lower())))
                                      if w != q and w not in q.split() and w not in STORY_SKIP and w not in ('news', 'says', 'said', 'what', 'more', 'than', 'year', 'years'))
            outlet_ = lambda t: t.rsplit(' - ', 1)[-1].strip().lower() if ' - ' in t else t
            # lab 12-20 20:03: the shared story must come from >= NEWS_OUTLETS outlets: 'Honey Badger' (an Etchy runes coin) linked on 5
            # headlines whose only shared words ('fior', 'data', 'acquires') were 2 copies of one Briefs Finance item; the rest were a
            # trademark ruling and miner stock pages (7 such links in the log). One outlet repeating its own item is one article.
            # A 3-letter acronym in capitals ('GTA' 6) is a story word too, for this check only (Rockstar Games' GTA 6 headlines share no
            # 4-letter word across outlets; before, the outlet name 'GameGPU' x2 carried it)
            def words_of(t):
                b = re.sub(r'<[^>]+>', ' ', t).rsplit(' - ', 1)[0]
                ws = set(re.findall(r'[a-z]{4,}', b.lower()))
                if sum(c.isupper() for c in b) < 0.5 * max(1, sum(c.isalpha() for c in b)):   # not an ALL-CAPS headline
                    ws |= {a.lower() for a in re.findall(r'(?<![A-Za-z0-9])[A-Z]{3}(?![A-Za-z])', b)} - {'the', 'and', 'for', 'new', 'top', 'how', 'why', 'who', 'all', 'you', 'not', 'but', 'its', 'was', 'are', 'has'}
                return {w for w in ws if w != q and w not in q.split() and w not in STORY_SKIP and w not in ('news', 'says', 'said', 'what', 'more', 'than', 'year', 'years')}
            words_ = [(outlet_(t), words_of(t)) for t in fresh]
            cnt2 = collections.Counter(w for _, ws in words_ for w in ws)
            top = max([n for w, n in cnt2.most_common(12) if len({o for o, ws in words_ if w in ws}) >= NEWS_OUTLETS] or [0])
            if len(fresh) >= 10: top = cnt.most_common(1)[0][1] if cnt else 0   # a name in 10+ headlines is covered news itself: the
            # outlet rule is for small sets, where one outlet's repeats fake a story ('ishowspeed': 31 headlines, Japan / Hong Kong / Ronaldo
            # stories, none in 30%; lost its link under the outlet rule at 20:18, restored)
            if top < max(2, 0.3 * len(fresh)): fresh = []
            elif strict:                             # lab 12-09 08:03: one dominant story, counted on the headline without its outlet
                body = [re.sub(r'<[^>]+>', ' ', t).rsplit(' - ', 1)[0].lower() for t in fresh]
                c2 = collections.Counter(w for t in body for w in set(re.findall(r'[a-z]{4,}', t)) if w != q and w not in q.split()
                                         and w not in STORY_SKIP and w not in ('news', 'says', 'said', 'what', 'more', 'than', 'year', 'years'))
                # audit 12-11 01:48: the name's OWN words never count as the shared story (every kept headline has them): since 00:33
                # multi-word names ('Orange Man') go strict too, and 'orange' in 100% of headlines would have passed the 75% bar
                outlets = {t.rsplit(' - ', 1)[-1].strip().lower() for t in fresh if ' - ' in t}
                if len(fresh) < 10 or len(outlets) < 8 or not c2 or c2.most_common(1)[0][1] < 0.75 * len(fresh):
                    # lab 12-10 23:03: or a news SURGE on the name: >= 20 headlines in 24h and >= 3x its daily pace over the 6 days
                    # before, with a full week of history (the 100-item cap not hit within 5 days). MrBeast (Colosseum 'Beast Games',
                    # 37 in 24h, 3.5x; his coin ran +1,227% and +1,079% today, missed: 'colosseum' is in 39% of headlines, not 75%)
                    # and Eisenkot 3.2x pass; Saturn 1.5x, Uranus, Tesla, Netflix 0.7x, Solana 1.8x, Nvidia 2.4x fail.
                    _guard_tick()
                    its = [d for t, d in gnews('%22' + q.replace(' ', '+') + '%22+when:7d')
                           if all(p.search(re.sub(r'[^a-z0-9 ]', ' ', t.lower())) for p in pats) and not spam.search(t)]
                    ages = [(now() - email.utils.parsedate_to_datetime(d).timestamp()) / 3600 for d in its]
                    n24 = sum(1 for a in ages if a < 24)
                    base = sum(1 for a in ages if 24 <= a < 168) / max(1.0, (min(max(ages or [0]), 168) - 24) / 24)
                    if not (ages and max(ages) >= 120 and n24 >= 20 and n24 >= 3 * max(base, 1.0)): fresh = []
        if len(fresh) >= 3:                          # lab 12-08 17:03: the headlines must be about the NAME, not a longer name that starts
            ph = re.compile(r'(?<![A-Za-z])' + r'\W+'.join(re.escape(w) for w in q.split()) + r'\s+([A-Z][A-Za-z]{2,})(?![A-Za-z])', re.I)   # with it:
            ext = collections.Counter(m.group(1).lower() for t in fresh for m in [ph.search(t)] if m and m.group(1)[0].isupper())   # 'Honey Badger'
            if ext and ext.most_common(1)[0][1] >= max(3, 0.75 * len(fresh)): fresh = []   # -> 4/4 'Honey Badger Silver' (a TSXV miner)
        r = (len(fresh), re.sub(r'<!\[CDATA\[|\]\]>', '', fresh[0])[:90] if fresh else '')
    except Exception:
        r = (0, '')
    NEWS_HITS[key] = (now(), r[0], r[1])
    return r


def blocked_rebuy(S, t0):
    """Mints / symbols we may not buy again yet (owner 12-02, Jellykit's second run after our stop-out): after a STOP-LOSS a
    coin is free again after 2h (a fresh run still has to fire each path's own momentum trigger); after any other exit
    (wrong theme / news match, take-profit, time, rug) it stays blocked for 24h."""
    out = set(); stops = collections.Counter()
    for x in S['trades']:
        age = t0 - x['t_out']
        if age < 24 * 3600 and str(x.get('reason', '')).startswith('stop-loss'): stops[x.get('mint')] += 1
        if age < 24 * 3600 and (age < 2 * 3600 or not str(x.get('reason', '')).startswith('stop-loss')):
            out.add(x.get('mint')); out.add((x.get('sym') or '').lower())
    for x in S['trades']:            # owner 12-08 'yes': two stop-losses on one coin in 24h block it for 24h (BRO: 3 buys, 3 stops, -$30.55)
        if stops[x.get('mint')] >= 2 and t0 - x['t_out'] < 24 * 3600: out.add(x.get('mint')); out.add((x.get('sym') or '').lower())
    return out


def fast_watch(S):
    st = S.get('fast_stems') or {}
    if not st: return
    seen = S['fast_seen'] = {k: v for k, v in (S.get('fast_seen') or {}).items() if now() - v < 6 * 3600}   # cycle 12-09: was never pruned
    over_seen = S['fast_over_seen'] = {k: v for k, v in (S.get('fast_over_seen') or {}).items() if now() - v < 6 * 3600}
    n = sum(1 for p in S['positions'].values() if p['kind'] == 'fast')
    recent = blocked_rebuy(S, now())                   # audit 12-09 12:15: the fast / low-cap path never applied the owner's re-buy rule (12-02,
    # 'used by every buy path'): SLOPCORE flat-exited 11:10 and was bought again 12:14 (also SAPLING, CLAUDIA, DOPE, QST before)
    toks = {}
    for l in ('toptrending/5m', 'toptraded/5m', 'toporganicscore/5m'):
        try: d = json.loads(subprocess.run(['curl', '-s', '-m', '15', f'https://lite-api.jup.ag/tokens/v2/{l}?limit=100'], capture_output=True, text=True).stdout)
        except Exception: continue
        for t in d if isinstance(d, list) else []:
            if isinstance(t, dict) and t.get('id'): toks[t['id']] = t
    for m, t in toks.items():
        name, sym = t.get('name') or '', t.get('symbol') or ''
        if m in S['positions'] or now() - seen.get(m, 0) < 6 * 3600 or any(w in name.lower() for w in STOCK_WORDS): continue
        if sym.upper() in ('SOL', 'USDC', 'USDT', 'WSOL'): continue
        # audit 12-09 10:48: 'isVerified is None' skipped 87 of 207 listed coins: Jupiter omits the field on pump.fun coins, so the fast
        # watch never saw a coin under ~a week old (youngest fast shadow or buy since 12-01: 161h). 'False' always passed, so this was a
        # data-format filter, not a safety check. Those coins are now seen, linked and SHADOW-traded (kind 'fast new'), not bought,
        # until their shadows show a buy rule (improvement cycle). Rug checks unchanged.
        new_coin = t.get('isVerified') is None
        topic = theme_of(name, sym, st)
        c5, c1 = (t.get('stats5m') or {}).get('priceChange') or 0, (t.get('stats1h') or {}).get('priceChange') or 0
        a = t.get('audit') or {}; nb = (t.get('stats5m') or {}).get('numNetBuyers') or 0
        low = 0 < (t.get('mcap') or 0) < LOW['max_mcap']
        # cycle 12-09 09:33: a launch under 2h old above the +150% 1h cap is SHADOW-traded (kind 'fast over cap'), never bought: its '1h change'
        # counts from the launch price, so every first-hour runner was skipped unseen ('The Dwarf Planet', Claude finds a dwarf planet,
        # launched 09:03, +1,470% in its first hour; the linker links it to 'claude'). Measures whether such buys would pay.
        over = c1 > FAST['max_1h'] and (coin_age_h(t) if coin_age_h(t) is not None else 99) < 2
        if c5 < (LOW['min_5m'] if low else FAST['min_5m']) or (c1 > FAST['max_1h'] and not over) or nb <= 0: continue
        sh_only = 'fast over cap' if over else 'fast new' if new_coin else None
        if sh_only:
            if m in over_seen: continue
            over_seen[m] = now()
        else: seen[m] = now()
        low_fails = low_cap_checks(t, a) if low else None
        safe = (not low_fails) if low else (a.get('mintAuthorityDisabled') and a.get('freezeAuthorityDisabled') and (t.get('liquidity') or 0) >= FAST['min_liq']
                and (a.get('topHoldersPercentage') or 100) <= FAST['max_top'] and t.get('organicScoreLabel') in ('high', 'medium'))
        lk = S['_sh_links'] = [x for x in (S.get('_sh_links') or []) if now() - x < 3600]
        if not topic and safe and S.get('topics40') and (not sh_only or len(lk) < 20):   # shadow-only coins: <= 20 linker calls an hour
            if sh_only: lk.append(now()); _guard_tick()
            try:
                import theme_linker
                hit = theme_linker.link([dict(mint=m, sym=sym, name=name)], S['topics40']).get(m)
                if hit: topic = hit[0]; name = f"{name} [{hit[2]}]"
            except Exception: pass
        if not topic and safe:                         # the coin's own name in the news (>= 3 articles in 72h) = a news topic
            if sh_only: _guard_tick()
            n_news, head = news_hits(name); nq = name.lower()
            if n_news < 3 and CJK_NAME_RX.search(f"{name} {sym}"):   # lab 12-21 11:03: Japanese / Korean / Chinese names (cjk_name_hits)
                q_, n_news, head = cjk_name_news(name, sym); nq = q_ or nq
            if n_news >= 3:
                topic = f"news: {nq}"; name = f"{name} [{n_news} news articles in 72h: {head}]"
                S.setdefault('topic_first', {}).setdefault(topic, now()); S.setdefault('topic_states', {})[topic] = 'news (coin-first)'
        if safe and shadow_room(sh_only or 'fast', themed=bool(topic)):       # every safe spike is shadow-traded, themed or not, so pure momentum is measured without survivor bias
            try:
                import shadow; shadow.add(SH, m, dict(sym=sym, kind=sh_only or 'fast', tags=dict(fast=True, themed=bool(topic), topic=topic or '', c5=round(c5, 1), c1=round(c1, 1), coin_age_h=coin_age_h(t),
                                                                                        mcap=t.get('mcap'), cap_tier=shadow.cap_tier(t.get('mcap')),
                                                                                        rebuy_blocked=(m in recent or sym.lower() in recent))), buy_fill(m, 50))
            except Exception: pass
        if not topic: continue
        if m in recent or sym.lower() in recent:       # re-buy block (shadowed above, tag rebuy_blocked)
            event(S, f"skip {name} ({sym}) on '{topic}': re-buy block (2h after a stop-loss, 24h after other exits)"); continue
        if sh_only:                                    # shadow only (above)
            if safe: event(S, f"shadow only, {sh_only}: +{c5:.0f}% 5m, +{c1:.0f}% 1h, {coin_age_h(t) if coin_age_h(t) is not None else -1:.1f}h old: {name} ({sym}) on '{topic}'")
            continue
        why = f"{'low-cap news' if low else 'fast theme'} '{topic}': {name} ({sym}) +{c5:.0f}% in 5m, +{c1:.0f}% in 1h, mcap ${t.get('mcap') or 0:,.0f}"
        fails = low_fails if low else [x for x, bad in (('mint authority on', not a.get('mintAuthorityDisabled')), ('freeze authority on', not a.get('freezeAuthorityDisabled')),
                                  (f"liquidity ${t.get('liquidity') or 0:,.0f}", (t.get('liquidity') or 0) < FAST['min_liq']),
                                  (f"top holders {a.get('topHoldersPercentage') or 0:.0f}%", (a.get('topHoldersPercentage') or 100) > FAST['max_top']),
                                  (f"organic {t.get('organicScoreLabel')}", t.get('organicScoreLabel') not in ('high', 'medium')),
                                  (f"creator holds {a.get('devBalancePercentage') or 0:.0f}% of supply", (a.get('devBalancePercentage') or 0) > CREATOR_MAX)) if bad]
        if fails:
            event(S, f'skip {why}: ' + ', '.join(fails))
            if shadow_room('fast'):        # measure the safety checks: would the blocked theme coins have paid?
                try:
                    import shadow; shadow.add(SH, m, dict(sym=sym, kind='fast', tags=dict(fast=True, themed=True, blocked=True, failed=fails, topic=topic,
                                                                                            c5=round(c5, 1), c1=round(c1, 1), mcap=t.get('mcap'),
                                                                                            dev_mints=a.get('devMints'), cap_tier=shadow.cap_tier(t.get('mcap')))), buy_fill(m, 50))
                except Exception: pass
            continue
        age_h = (now() - (S.get('topic_first') or {}).get(topic, now())) / 3600
        feat = dict(cap_tier=__import__('shadow').cap_tier(t.get('mcap')), fresh=age_h < 3, topic_age_h=round(age_h, 1), c5=round(c5, 1), coin_age_h=coin_age_h(t),
                    organic=t.get('organicScoreLabel'), liq=round(t.get('liquidity') or 0), topic=topic,
                    trend_state=(S.get('topic_states') or {}).get(topic, 'unlabelled'), event=(S.get('sched') or {}).get(topic))
        kind = 'lowcap' if low else 'fast'
        verdict, mult = short_lesson(S, kind, feat)
        if verdict == 'avoid': event(S, f'skip {why}: lessons say {kind} / {feat["cap_tier"]} / {"fresh" if feat["fresh"] else "older"} news loses'); continue
        if low:
            nl = sum(1 for p in S['positions'].values() if p['kind'] == 'lowcap')
            if nl >= LOW['slots']: event(S, f'skip {why}: low-cap slots full'); continue
            open_pos(S, 'lowcap', m, sym, size(S, LOW['frac'] * mult), why, feat=feat)
            if m in S['positions']: S['positions'][m].update(stop=LOW['stop'], trail=LOW['trail'], max_h=LOW['max_h'], tp2=None)
            continue
        if n >= FAST['slots']: event(S, f'skip {why}: fast slots full'); continue
        open_pos(S, 'fast', m, sym, size(S, R['fast_frac'] * mult), why, feat=feat)
        if m in S['positions']:
            S['positions'][m].update(stop=FAST['stop'], trail=FAST['trail'], max_h=FAST['max_h'], tp2=None); n += 1


# ---------- Viral watch (owner 12-02: "Yes build the viral watch"). Coins whose story is a viral X post (Jellykit:
# a 16M-view post, +35,000% the same day) don't match a topic by name, so the 20-min scan was the only path. Every
# 60 s: coins climbing Jupiter's lists (5m and 1h), pump.fun live streams and DexScreener boosts; for each new one read
# every X post it links (its X field, DexScreener socials, the pump.fun description; cached). A post with >= 1M views
# or >= 5,000 likes makes the coin a 'viral X post' play at once: normal rug checks (low-cap or fast set by mcap; a
# >= 1M-view post waives only the serial-launcher check, owner rule), still-rising momentum (5m up, net buyers, 1h
# under +300%), the short-term lessons, own slots (3), 4% size, -25% stop, 12% trail. Every viral find is shadow-
# traded too, so the decision journal learns whether these pay.
VIRAL = dict(every=60, per_cycle=12, budget_s=60, min_views=1e6, min_likes=5000, big_followers=1e6, big_max_h=6, slots=3, frac=0.04, stop=-0.25, trail=0.12, max_h=24, max_1h=300.0,
             max_post_age_h=72,   # a post older than 3 days is the coin's origin story, not attention now (Pois: 14-month-old post)
             run_1h=30.0, run_views=5e6,   # mega-viral (>= 5M views) coins on a fresh run (+30% 1h) buy as second waves (owner 12-02)
             live=False)          # owner 12-02: shadow mode until it learns (0/4 real buys, all late entries): real buys only for
                                  # finds whose conditions the viral learner has proven winning (>= 1 'favour', no 'avoid')


def safety_fails(t, a, low):
    if low: return low_cap_checks(t, a)
    return [x for x, bad in (('mint authority on', not a.get('mintAuthorityDisabled')), ('freeze authority on', not a.get('freezeAuthorityDisabled')),
                             (f"liquidity ${t.get('liquidity') or 0:,.0f}", (t.get('liquidity') or 0) < FAST['min_liq']),
                             (f"top holders {a.get('topHoldersPercentage') or 0:.0f}%", (a.get('topHoldersPercentage') or 100) > FAST['max_top']),
                             (f"organic {t.get('organicScoreLabel')}", t.get('organicScoreLabel') not in ('high', 'medium')),
                             (f"creator holds {a.get('devBalancePercentage') or 0:.0f}% of supply", (a.get('devBalancePercentage') or 0) > CREATOR_MAX)) if bad]


def _json_get(url, timeout=12):
    try: return json.loads(subprocess.run(['curl', '-s', '-m', str(timeout), '-A', 'Mozilla/5.0', url], capture_output=True, text=True).stdout or 'null')
    except Exception: return None


# lab-cycle 12-08 12:33: coins launched on a breaking-news post (The Monkeypox, +652% in its first minutes, 15 min after
# Kalshi's "BREAKING: Canada's largest city declares monkeypox outbreak", 26k views) never reach the 1M-view bar: the story
# is too new to be viral yet. A fresh (<= 2h) BREAKING / JUST IN post from a news account (or >= 20k views) is a story being
# born; SHADOW-traded only (tag breaking=True, 'python3 shadow.py' reports it) until the data shows these pay.
NEWS_X = {'kalshi', 'polymarket', 'polymarketintel', 'watcherguru', 'unusual_whales', 'bnonews', 'disclosetv', 'visegrad24', 'deitaone',
          'reuters', 'ap', 'cnn', 'bbcbreaking', 'spectatorindex', 'cointelegraph', 'coindesk', 'wublockchain', 'zerohedge',
          'kobeissiletter', 'alx', 'marionawfal', 'firstsquawk', 'tier10k', 'collinrugg', 'dailyloud', 'popbase', 'pop_crave',
          # cycle 12-21 15:33: news outlets under the 1M-follower bar, and big ones whose follower count fxtwitter often leaves out
          # (1,702 of 3,460 cached posts have it). Three missed runners launched off their posts: CI 'compute inu' +1,454% (15:05,
          # @axios 870k 'Wall Street's word of the year', 11,912 views), Justice for Quinn +978% (12-19, @Daily_MailUS 539k, 1,719 views)
          # and Barreleye Fish +155% (12-18, @pubity 339k, 3,263 views). In the 7-day story window these 37 cached posts add no other
          # two-word link among 2,347 missed runners; the one extra match (NYT Coin <- @FoxNews, 29M) already counts by followers.
          'axios', 'yahoonews', 'yahoofinance', 'daily_mailus', 'dailymail', 'pubity', 'gatewaypundit', 'theblockco', 'decryptmedia',
          'degeneratenews', 'nypost', 'nytimes', 'washingtonpost', 'wsj', 'business', 'bloomberg', 'cnbc', 'foxnews', 'nbcnews',
          'cbsnews', 'abc', 'thehill', 'politico', 'newsweek', 'usatoday', 'latimes', 'tmz', 'guardian', 'ft', 'skynews', 'bbcworld',
          'cnnbrk', 'time', 'forbes', 'businessinsider', 'techcrunch', 'theverge', 'espn', 'dexerto', 'theeconomist'}
BREAKING_RE = re.compile(r'^\W*(BREAKING|JUST IN)\b')


def breaking_post(w, t0):
    if not w or not BREAKING_RE.match(w.get('text') or ''): return False
    if (w.get('author') or '').lower() not in NEWS_X and (w.get('views') or 0) < 2e4: return False
    try: age = (t0 - __import__('email.utils', fromlist=['x']).parsedate_to_datetime(w['created']).timestamp()) / 3600
    except Exception: return False
    return 0 <= age <= 2


def big_post(w, t0):
    """Cycle 12-13 03:33: a FRESH post (<= 6h) by an account with >= 1M followers, before it has the viral watch's 1M views. Missed
    runners launched off such posts: Take the \u0141 +18,031% (@litecoin 1.26M followers, 3,727 views when read), RICH +2,041% (@elonmusk,
    430k), S&P500 +1,638% (@apompliano 2.4M), TASTEBUDS +1,513% (@Dexerto 1.5M), Zo\u00eb +1,279% (@TheEconomist 26M), CLOUDFLARE +614% and
    PJN-1 +298% (@Polymarket 2.1M). The other 25 launch-post authors among misses had 57-338k followers (median ~1.5k). Shadow-only
    (kind 'big account'), like breaking-news posts, until the shadows show whether buying them pays."""
    if not w or (w.get('followers') or 0) < VIRAL['big_followers']: return False
    try: age = (t0 - __import__('email.utils', fromlist=['x']).parsedate_to_datetime(w['created']).timestamp()) / 3600
    except Exception: return False
    return 0 <= age <= VIRAL['big_max_h']


def linked_posts(m, t):
    """Every X post the coin links, with likes / views / text (fxtwitter via the narrative scanner's cache)."""
    import narrative_scan as N
    urls = [t.get('twitter')]
    d = _json_get(f'https://api.dexscreener.com/tokens/v1/solana/{m}')
    for p in d if isinstance(d, list) else []:   # lab 12-14 11:03: only pools where the coin is the BASE token (else another coin's posts)
        if isinstance(p, dict) and (p.get('baseToken') or {}).get('address') == m: urls += [x.get('url') for x in ((p.get('info') or {}).get('socials') or [])]
    if m.endswith('pump'):
        _guard_tick(); pf = _json_get(f'https://frontend-api-v3.pump.fun/coins/{m}')
        if isinstance(pf, dict): urls += [pf.get('twitter'), pf.get('website')] + re.findall(r'https?://(?:x|twitter)\.com/\w+/status/\d+', pf.get('description') or '')
    urls += re.findall(r'https?://(?:x|twitter)\.com/\w+/status/\d+', json.dumps(t))
    c = N._cache(); out = []
    for u in list(dict.fromkeys(u for u in urls if u and re.search(r'/status/\d+', u)))[:4]:
        _guard_tick()                                     # lab 12-08 17:03: up to 6 web calls here; 66s stop-check gaps in viral watch
        w = N.tweet(u, c)
        if w: out.append(dict(w, url=u))
    try: N.save_cache(c)
    except Exception: pass
    return out


STORY_SKIP = {'breaking', 'just', 'announced', 'official', 'news', 'update', 'video', 'this', 'that', 'with', 'from', 'will', 'have', 'they', 'their',
              'about', 'after', 'over', 'into', 'could', 'soon', 'company', 'stores', 'people', 'world', 'first', 'today', 'brand', 'own'}


def quoted_viral(S, m, t, posts):
    """12-04 (owner flagged So Did Jesus: the coin linked a 35k-view post ABOUT the 25M-view post): a linked post that quotes or
    replies to a >= 1M-view post. 11 of 150 cached low-view linked posts do (Willow 19M, Anthropic statement 48M, random GIFs 8.8M),
    so it can be a borrowed audience: SHADOW ONLY (tag quoted_viral), never a buy, until the shadows show it pays."""
    import narrative_scan as N
    c = N._cache(); best = None
    for w in posts:
        cv, via, txt = w.get('quote_views') or 0, 'quotes', w.get('quote_text')
        if w.get('parent'):
            pw = N.tweet(w['parent'], c) or {}
            if (pw.get('views') or 0) > cv: cv, via, txt = pw.get('views') or 0, 'replies to', pw.get('text')
        if cv >= VIRAL['min_views'] and (not best or cv > best[0]): best = (cv, via, txt)
    try: N.save_cache(c)
    except Exception: pass
    if not best: return
    sym = t.get('symbol') or '?'; mc = t.get('mcap') or 0
    try:
        import shadow
        if shadow_room('viral'): shadow.add(SH, m, dict(sym=sym, kind='viral', tags=dict(quoted_viral=True, via=best[1], chain_views=best[0], mcap=mc,
                                                                                    c1=round(((t.get('stats1h') or {}).get('priceChange') or 0), 1))), buy_fill(m, 50))
    except Exception: pass
    event(S, f"shadow only (quoted viral) {t.get('name')} ({sym}): linked post {best[1]} a {best[0]:,.0f}-view post \"{(best[2] or '')[:50]}\"; mcap ${mc:,.0f}")


def social_terms(m):
    """Search words a coin points at instead of a post (12-02 ishoespeed: socials = x.com/search?q=ishowspeed, tiktok search)."""
    d = _json_get(f'https://api.dexscreener.com/tokens/v1/solana/{m}'); out = []
    for p in d if isinstance(d, list) else []:
        if not (isinstance(p, dict) and (p.get('baseToken') or {}).get('address') == m): continue   # lab 12-14 11:03: another coin's pool
        for x in ((p.get('info') or {}).get('socials') or []):
            q = re.search(r'[?&]q=([^&]+)', x.get('url') or '')
            if q: out.append(re.sub(r'[^a-z0-9]', '', __import__('urllib.parse', fromlist=['x']).unquote_plus(q.group(1)).lower()))
    return list(dict.fromkeys(filter(None, out)))


STORY_MAX_H = 168   # audit 12-10 18:20: story memory took posts of any age (37 of 59 stored were > 72h old; @elonmusk's 6-year-old
                    # 'anime Bitcoin' post linked ABTC and made it coin of the day). 7 days keeps all 3 real story buys (posts 3h, 60h,
                    # 124h old: ishoespeed, VAULT x2, +$29.90) and drops 32 of the 37 stale ones (Melania 2024, Vatican mascot 2024...)


def _post_age_h(post, t0):
    try: return (t0 - __import__('email.utils', fromlist=['x']).parsedate_to_datetime(post['created']).timestamp()) / 3600
    except Exception: return None


def remember_story(S, post, mint=None):
    """Keep each viral post (>= the viral bar, <= STORY_MAX_H old) for 24h so copies named after it are linked later."""
    st = S.setdefault('viral_stories', {}); t0 = now()
    for k in [k for k, v in st.items() if t0 - v['t'] > 86400 or (_post_age_h(v, t0) or 0) > STORY_MAX_H]: del st[k]
    age = _post_age_h(post, t0)
    if age is not None and age > STORY_MAX_H: return
    h = re.sub(r'(hq|news|official|tv|updates?)$', '', (post.get('author') or '').lower())
    words = [w for w in re.findall(r'[a-z]{4,}', (post.get('text') or '').lower()) if w not in STORY_SKIP][:12]
    v = st.setdefault(post.get('url'), dict(t=t0, handle=h, words=words, vers=sorted(_vers(post.get('text')))[:4], author=post.get('author'), text=(post.get('text') or '')[:120],
                                            views=post.get('views'), likes=post.get('likes'), created=post.get('created'), url=post.get('url'),
                                            founder=post.get('founder')))
    # cycle 12-09 18:33: remember the coins that link this post themselves, so the runner sweep counts them as linked
    # (TAXRICH +1694% linked @NYCMayor's 2.2M-view 'tax the rich' post, found by this watch at 18:19, logged missed at 18:20)
    if mint and (age is None or age <= VIRAL['max_post_age_h']) and mint not in v.setdefault('mints', []): v['mints'] = (v['mints'] + [mint])[-20:]


def story_match(S, m, t):
    """A viral story this coin is named after when it links no post itself: the poster's handle (minus HQ/news) in the
    coin's name / symbol / social search term, or two distinctive words of the post in the name."""
    flat = re.sub(r'[^a-z0-9]', '', ((t.get('name') or '') + ' ' + (t.get('symbol') or '')).lower())
    # cycle 12-20 12:33: a version number shared with the post counts as a word: 'ASTRA 6.3' (+623% 12:08, +995% / +306% 12-18) is named
    # after @noclipepe's 2.4M-view 'GPT-6.3 Astra may have just solved Poseidon's Kiss' but has one name word. Over 2,253 missed runners
    # with today's 42 stories this adds only ASTRA 6.3 (x3 mints); 0 new matches among 100 top-traded coins.
    nw = set(re.findall(r'[a-z]{4,}', ((t.get('name') or '') + ' ' + (t.get('symbol') or '')).lower())) | _vers(f"{t.get('name')} {t.get('symbol')}")
    terms = None; fake = COTD_FAKE.search(f"{t.get('name') or ''} {t.get('symbol') or ''}".lower())
    for v in (S.get('viral_stories') or {}).values():
        if m in (v.get('mints') or ()): return v       # the coin links this viral post itself (cycle 12-09 18:33)
    for v in sorted((S.get('viral_stories') or {}).values(), key=lambda v: -(v.get('views') or 0)):
        h = v.get('handle') or ''
        if len(h) >= 5 and not v.get('founder'):   # lab 12-14 20:03: 'pumpfun' in a name is the launchpad, not @Pumpfun's post
            if h in flat: return v
            if terms is None: terms = social_terms(m)
            if any(h in x or (len(x) >= 5 and x in h) for x in terms): return v
        # audit 12-21 02:56: not for fake RWA-style names: USPR 'United States Power Reserve' linked to a 1.1M-view FEMEN-march post
        # in France on 'united' + 'states'. Over 427 stories since 12-02 x 2,187 names this drops only USDM 'United States Dollar Musk'
        # (same post) and RWA 'Real World ASSets' (a Tether CEO quote); the 16 other two-word links stay.
        if not fake and len(nw & (set(v.get('words') or []) | set(v.get('vers') or []) | _vers(v.get('text')))) >= 2: return v
    return None


_VR = re.compile(r'(?<![\d.])\d+\.\d+(?![\d.])')
def _vers(s):
    """Version numbers in a text ('GPT-6.3' -> {'v6.3'}), prefixed so they never equal a word."""
    return {'v' + x for x in _VR.findall(str(s or '').lower())}


def viral_lesson(S, vf):
    """From decisions.learn_viral: 'avoid' when any condition of this find is proven losing; 'buy dips' when dipping
    finds proven to pay (then the momentum filter lets them through); size x1.25 per favoured condition (max 1.5)."""
    import decisions
    D = (S.get('viral_lessons') or {}).get('dims', {})
    verdicts = [(D.get(dim) or {}).get(val, {}).get('verdict') for dim, val in decisions.viral_dims(vf).items()]
    mult = min(1.5, 1.25 ** sum(v == 'favour' for v in verdicts))
    if 'avoid' in verdicts: return 'avoid', 1.0
    if vf.get('dipping') and (D.get('momentum at signal') or {}).get('dipping', {}).get('verdict') == 'favour': return 'buy dips', mult
    return 'ok', mult


def viral_watch(S):
    t0 = now()
    if t0 - S.get('viral_t', 0) < VIRAL['every']: return
    S['viral_t'] = t0
    seen = S.setdefault('viral_seen', {})
    for k in [k for k, v in seen.items() if t0 - v > 6 * 3600]: del seen[k]
    toks = {}
    for l in ('toptrending/5m', 'toptrending/1h', 'toptraded/1h', 'toporganicscore/1h'):
        _guard_tick()   # audit 19:48: the list fetches before the loop took ~30s
        d = _json_get(f'https://lite-api.jup.ag/tokens/v2/{l}?limit=100', 15)
        for t in d if isinstance(d, list) else []:
            if isinstance(t, dict) and t.get('id'): toks[t['id']] = t
    extra = []
    _guard_tick()
    d = _json_get('https://frontend-api-v3.pump.fun/coins/currently-live?limit=60&offset=0&includeNsfw=false')
    extra += [x.get('mint') for x in (d if isinstance(d, list) else []) if isinstance(x, dict)]
    _guard_tick()
    d = _json_get('https://api.dexscreener.com/token-boosts/top/v1')
    extra += [x.get('tokenAddress') for x in (d if isinstance(d, list) else []) if isinstance(x, dict) and x.get('chainId') == 'solana']
    _guard_tick()   # audit 12-07 04:48: 65s stop-check gaps in viral watch; pump_hot fetch had no check before it
    try:
        import narrative_scan as N; extra = list(N.pump_hot().keys()) + extra     # hot pump.fun coins first (owner 12-02)
    except Exception: pass
    extra = [m for m in dict.fromkeys(filter(None, extra)) if m not in toks and m not in seen][:80]
    if extra:
        _guard_tick()
        d = _json_get('https://lite-api.jup.ag/tokens/v2/search?query=' + ','.join(extra), 15)
        for t in d if isinstance(d, list) else []:
            if isinstance(t, dict) and t.get('id'): toks[t['id']] = t
    recent = blocked_rebuy(S, t0)
    # no re-buy of a coin we traded in the last 24h (12-02: FOLD stopped at 14:46, bought again by the viral watch at 15:40)
    fresh_run = lambda t: ((t.get('stats1h') or {}).get('priceChange') or 0) >= VIRAL['run_1h']
    todo = [(m, t) for m, t in toks.items() if (m not in seen or (fresh_run(t) and t0 - seen[m] > 1800))   # fresh run: look again after 30 min
            and m not in S['positions'] and m not in recent and (t.get('symbol') or '').lower() not in recent
            and (t.get('symbol') or '').upper() not in ('SOL', 'USDC', 'USDT', 'WSOL')
            and ((t.get('stats1h') or {}).get('priceChange') or 0) > 0]
    todo.sort(key=lambda x: (x[0] not in seen, -((x[1].get('stats1h') or {}).get('priceChange') or 0)))   # known viral coins on a fresh run first
    t_loop = now()
    for m, t in todo[:VIRAL['per_cycle']]:
        if now() - t_loop > VIRAL['budget_s']:           # cycle 12-09 21:33: 20:20-21:14 the viral watch took 230-280s a pass (web calls
            S['viral_budget_hits'] = S.get('viral_budget_hits', 0) + 1   # timing out), so the 30 s fast watch ran every 5-8 min.
            break                                         # Coins not reached stay unseen and are looked at next minute.
        _guard_tick()                                     # audit 12-05 10:48: viral watch alone took 33s; stops checked mid-step
        seen[m] = t0
        posts = linked_posts(m, t)
        best = max(posts, key=lambda w: (w.get('views') or 0, w.get('likes') or 0), default=None)
        if best and ((best.get('views') or 0) >= VIRAL['min_views'] or (best.get('likes') or 0) >= VIRAL['min_likes']): remember_story(S, best, m)
        elif not best:                                 # no post linked: named after a viral story we saw? (12-02 ishoespeed / IShowSpeed brand post)
            best = story_match(S, m, t)
            if best: best = dict(best, text=f"[named after] {best['text']}")
        brk = not ((best or {}).get('views') or 0) >= VIRAL['min_views'] and not ((best or {}).get('likes') or 0) >= VIRAL['min_likes'] and breaking_post(best, t0)
        big = not brk and not ((best or {}).get('views') or 0) >= VIRAL['min_views'] and not ((best or {}).get('likes') or 0) >= VIRAL['min_likes'] \
              and not str((best or {}).get('text') or '').startswith('[named after]') and big_post(best, t0)
        if not best or not ((best.get('views') or 0) >= VIRAL['min_views'] or (best.get('likes') or 0) >= VIRAL['min_likes'] or brk or big):
            quoted_viral(S, m, t, posts); continue
        sym = t.get('symbol') or '?'; a = t.get('audit') or {}; mc = t.get('mcap') or 0; low = 0 < mc < LOW['max_mcap']
        s5, s1 = t.get('stats5m') or {}, t.get('stats1h') or {}
        c5, c1, nb = s5.get('priceChange') or 0, s1.get('priceChange') or 0, s5.get('numNetBuyers') or 0
        why = (f"viral X post: {t.get('name')} ({sym}) linked post by @{best.get('author')} {best.get('views') or 0:,.0f} views / "
               f"{best.get('likes') or 0:,.0f} likes \"{(best.get('text') or '')[:60]}\"; +{c5:.0f}% 5m, +{c1:.0f}% 1h, mcap ${mc:,.0f}")
        fails = safety_fails(t, a, low)
        override = (a.get('devMints') or 0) > 50          # mass-launch creator wallet: recorded for the learner, not a block (owner 12-02)
        dipping = not (c5 > 0 and nb > 0)
        try: post_age = (t0 - __import__('email.utils', fromlist=['x']).parsedate_to_datetime(best['created']).timestamp()) / 3600
        except Exception: post_age = None
        vf = dict(views=best.get('views'), likes=best.get('likes'), post_age_h=None if post_age is None else round(post_age, 1), c1=round(c1, 1), coin_age_h=coin_age_h(t),
                  c5=round(c5, 1), cap_tier=__import__('shadow').cap_tier(mc), override=override, dipping=dipping, author=best.get('author'), breaking=brk,
                  big=big, followers=best.get('followers'))
        vlesson, vmult = viral_lesson(S, vf)
        if (dipping and vlesson != 'buy dips') or not (c1 < VIRAL['max_1h']):
            fails.append(f"momentum (5m {c5:+.0f}%, net buyers {nb}, 1h {c1:+.0f}%)")
        if post_age is not None and post_age > VIRAL['max_post_age_h']: fails.append(f"post is {post_age / 24:.0f} days old (not news now)")
        if vlesson == 'avoid' and not fails: fails.append('viral lessons: these conditions lose')
        try:
            import shadow
            if shadow_room('viral'): shadow.add(SH, m, dict(sym=sym, kind='breaking' if brk else 'big account' if big else 'viral', tags=dict(vf, viral=True, blocked=bool(fails), failed=fails, mcap=mc)), buy_fill(m, 50))
        except Exception: pass
        if fails:
            if all(f.startswith('momentum') for f in fails): seen[m] = t0 - 6 * 3600 + 300   # only dipping: look again in 5 min
            event(S, f'skip {why}: ' + ', '.join(fails)); continue
        if brk: event(S, f'shadow only (breaking-news post, measuring) {why}'); continue
        if big: event(S, f"shadow only (big-account post, {best.get('followers') or 0:,.0f} followers, measuring) {why}"); continue
        feat = dict(vf, fresh=True, topic='viral X post', organic=t.get('organicScoreLabel'), liq=round(t.get('liquidity') or 0), trend_state='viral post')
        verdict, mult = short_lesson(S, 'viral', feat); mult = min(1.5, mult * vmult)
        feat['post'] = best.get('url')
        dup = next((p['sym'] for p in S['positions'].values() if (p.get('feat') or {}).get('post') == best.get('url')
                    or p['sym'].lower() == sym.lower()), None)        # one coin per viral post / name (12-02: two GROKTIMUS copies)
        if dup: event(S, f'skip {why}: already hold {dup} on this post / name'); continue
        if verdict == 'avoid': event(S, f'skip {why}: lessons say viral-post buys lose'); continue
        s24 = (t.get('stats24h') or {}).get('priceChange') or 0
        second_run = (s24 >= 150 and c1 >= VIRAL['run_1h'] and (best.get('views') or 0) >= VIRAL['run_views']
                      and (s1.get('buyOrganicVolume') or 0) >= (s1.get('sellOrganicVolume') or 0))
        if not VIRAL['live'] and vmult <= 1.0 and not second_run:   # shadow mode: the find is shadow-traded above
            event(S, f'shadow only (viral watch learning) {why}'); continue
        if second_run and not VIRAL['live']:            # owner 12-02 ("Should have bought", Jellykit +135% second run on an 18M-view post)
            if sum(1 for p in S['positions'].values() if p['kind'] == 'second wave') >= SW['slots']: event(S, f'skip {why}: second-wave slots full'); continue
            feat['second_wave'] = True
            open_pos(S, 'second wave', m, sym, size(S, SW['frac'] * mult), 'second run of a mega-viral coin: ' + why, feat=feat)
            if m in S['positions']: S['positions'][m].update(stop=SW['stop'], trail=SW['trail'], max_h=SW['max_h'], tp2=None)
            continue
        if sum(1 for p in S['positions'].values() if p['kind'] == 'viral') >= VIRAL['slots']: event(S, f'skip {why}: viral slots full'); continue
        open_pos(S, 'viral', m, sym, size(S, VIRAL['frac'] * mult), why, feat=feat)
        if m in S['positions']: S['positions'][m].update(stop=VIRAL['stop'], trail=VIRAL['trail'], max_h=VIRAL['max_h'], tp2=None)


# ---------- NIO: the owner's SOL-down coin (12-02). A doom meme ("It's over") that historically pumps the same hours SOL
# falls: daily corr -0.50 (41 days), SOL day < -3% -> NIO +53% avg (6/8 up); SOL hour < -1% -> same hour +12% (47/57 up).
# The move is simultaneous: buying 1h after the drop lost money, so the triggers are fast: SOL down >= 1% inside 15 min
# (checked every 30 s) or a new bearish crypto/market topic from the trend finder (bad news usually comes before SOL drops).
# Owner: stick to NIO; other coins only when the bearish news itself makes a trend-linked coin (the normal theme path).
NIO = dict(mint='7SL2VnfYsChvog5oQY9Nmtqu1wceaMiQzWoqoLQpump', sym='NIO', frac=0.10, drop=0.01, win=900, tp1=0.25, trail=0.10,
           stop=-0.20, max_h=12, cool=4 * 3600, back_win=4 * 3600, news=False)
# 12-28 (NIO bot + separate replay on 1-minute bars since 10-21): stop -15% -> -20%, sell all once SOL is back at its 4 h high (the reason for the
# trade is gone), size 5% -> 10%, news triggers only shadow-traded. Dec 15-28: old exits -1.2% a trade, new +1.5%; Dec 1-14 +4.1% -> +7.9%.
SOL_MINT = 'So11111111111111111111111111111111111111112'
BEAR_WORDS = re.compile(r'(?i)\b(crypto\w*|bitcoin|btc|solana|sol|ethereum|eth|markets?|stocks?|nasdaq|liquidat\w*|crash\w*|sell-?off|hack\w*|exploit\w*|sec|bans?|tariffs?|recession|fed|rate cuts?|rate hikes?|bear\w*)\b')


TRACKER_WF = 'repos/darktaco22/Claude/actions/workflows/435966394'


def tracker_watchdog(S):
    """GitHub runs the 'hourly' tracker every 2-2.5h (12-02 log), so the long-term books skip hours. Every 10 min: if the
    newest run is over 70 min old and we haven't dispatched in the last hour, dispatch it (the existing paper tracker only)."""
    t = now()
    if t - S.get('wd_check', 0) < 600: return
    S['wd_check'] = t
    try:
        r = subprocess.run(['gh', 'api', TRACKER_WF + '/runs?per_page=5', '-q', '.workflow_runs[] | "\\(.created_at) \\(.conclusion)"'],
                           capture_output=True, text=True, timeout=30)
        runs = [l.split() for l in r.stdout.splitlines() if len(l.split()) == 2]
        # 12-18: the 12:16 run lost its push race (branch moved under it) and committed nothing, but its start time
        # kept the watchdog quiet; only a run that did not fail counts, and a failed newest run is re-dispatched after 20 min
        ok = [x for x in runs if x[1] not in ('failure', 'cancelled', 'timed_out', 'startup_failure')]
        when = (ok or runs)[0][0]
        last = dt.datetime.strptime(when, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=dt.timezone.utc).timestamp()
        bad = ('failure', 'startup_failure')            # audit 13:48: quick retry after ONE failure only (a broken workflow
        gap = 1200 if runs and runs[0][1] in bad and not (len(runs) > 1 and runs[1][1] in bad) else 3600   # stays hourly)
        if t - last > 70 * 60 and t - S.get('wd_dispatch', 0) > gap:
            d = subprocess.run(['gh', 'api', '-X', 'POST', TRACKER_WF + '/dispatches', '-f', 'ref=claude/blender-meme-royale-commercial-y76uf9'],
                               capture_output=True, text=True, timeout=30)
            S['wd_dispatch'] = t
            event(S, f"tracker watchdog: last run {(t - last) / 60:.0f} min ago, dispatched" + ('' if d.returncode == 0 else f" (failed: {d.stderr[:80]})"))
    except Exception as e:
        pass


def self_audit(S):
    """Owner 12-02: "leave an automated bug checker going all day so bugs can be found and fixed". Every 15 min run
    audit.py (read-only money-leak checks on both traders) and log each NEW issue as an event ('audit HIGH: ...'), so the
    trade watcher wakes the session to fix it; the hourly bug-audit task does the deeper code review."""
    t = now()
    if t - S.get('audit_t', 0) < 900: return
    S['audit_t'] = t
    try:
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audit.py')], capture_output=True, text=True, timeout=120)
        lines = [l for l in r.stdout.splitlines() if l.startswith(('HIGH', 'MED'))]
        known = S.setdefault('audit_seen', {})
        for l in lines:
            k = re.sub(r'[-+]?\d[\d.,]*', '#', l)            # same issue with new numbers is not new
            if k not in known: event(S, 'audit ' + l)
            known[k] = t
        for k in [k for k, v in known.items() if t - v > 86400]: del known[k]
    except Exception:
        event(S, 'self audit error: ' + traceback.format_exc().strip().splitlines()[-1])


def nio_watch(S):
    d = get(f'https://lite-api.jup.ag/price/v3?ids={SOL_MINT}')
    try: px = float(d[SOL_MINT]['usdPrice'])
    except Exception: return
    t = now(); h = [x for x in S.get('sol_hist', []) if t - x[0] <= NIO['back_win']] + [[t, px]]; S['sol_hist'] = h
    hi = max(x[1] for x in h if t - x[0] <= NIO['win']); drop = px / hi - 1
    p = S['positions'].get(NIO['mint'])
    if p and p['kind'] == 'nio' and px >= max(x[1] for x in h) and t - h[0][0] >= 0.9 * NIO['back_win'] and max(b[0] - a[0] for a, b in zip(h, h[1:])) <= 1800:
        val, _ = sell_value(NIO['mint'], p['units'], p['usd'])      # needs a nearly full 4 h window: after a long pause the high would be too low
        if val is not None: close_part(S, NIO['mint'], 1.0, val, f'SOL back at its 4h high (${px:.2f})')
    if 'bear_topics' not in S: return                 # wait for the first scan
    if 'nio_seen' not in S: S['nio_seen'] = dict(topics=list(S['bear_topics']), last=0)   # topics already up at start are old news
    seen = S['nio_seen']
    new_bear = [b for b in S.get('bear_topics', []) if b not in seen['topics']]
    seen['topics'] = (seen['topics'] + new_bear)[-100:]
    why = (f"SOL {drop * 100:.1f}% in {NIO['win'] // 60} min (${hi:.2f} -> ${px:.2f})" if drop <= -NIO['drop']
           else f"bearish news: '{new_bear[0]}'" if new_bear else None)
    if not why or NIO['mint'] in S['positions'] or t - seen['last'] < NIO['cool']: return
    last0 = seen['last']; seen['last'] = t
    if shadow_room('nio'):          # every trigger is also shadow-traded under all rule sets
        try:
            import shadow; shadow.add(SH, NIO['mint'], dict(sym='NIO', kind='nio', tags=dict(nio=True, themed=True, topic='SOL falling',
                                                                                              trigger='sol' if drop <= -NIO['drop'] else 'news')), buy_fill(NIO['mint'], 50))
        except Exception: pass
    if drop > -NIO['drop'] and not NIO['news']: seen['last'] = last0; return      # news alone: shadow only, no cooldown for the real trigger
    open_pos(S, 'nio', NIO['mint'], 'NIO', size(S, NIO['frac']), f"topic 'SOL falling' (owner's SOL-down coin): {why}")
    p = S['positions'].get(NIO['mint'])
    if p: p.update(stop=NIO['stop'], tp1=NIO['tp1'], frac=0.5, tp2=None, trail=NIO['trail'], max_h=NIO['max_h'])


def lead(S, sym, name, theme):
    """A theme coin that runs becomes a topic for 48h: its spin-offs and sister coins get matched to it directly."""
    nm = (name or sym or '').strip().lower()
    # audit 12-21 10:58: never a big established Solana ticker (theme_linker.TICKER_WORDS: wif, bonk, popcat ...): an Etchy 'POPCAT' runner
    # linked on 'bitcoin' became the coin of the day 'popcat', which would link the real $POPCAT and every Popcat copy for 48h
    try:
        from theme_linker import TICKER_WORDS as _TW
    except Exception: _TW = set()
    if re.sub(r'[^a-z0-9]', '', nm) in _TW: return
    if nm and len(nm) >= 4 and nm not in ('revival',) and not SLUR.search(f'{sym or ""} {nm}'):   # owner 12-14: no slur-named topics
        S.setdefault('leaders', {})[nm] = dict(name=nm, theme=theme, t=now())
        event(S, f"coin of the day: '{nm}' (theme '{theme}') is now a topic for 48h")


def free_slot(S, kind):
    """Dead money: when every slot of this kind is full, sell the oldest position that is 6h+ old and within +/-5%."""
    old = [(p['t'], m) for m, p in S['positions'].items() if p['kind'] == kind and now() - p['t'] >= 6 * 3600
           and abs(p.get('last_ret', 0)) <= 0.05 and not p['half']]
    if not old: return False
    m = min(old)[1]; p = S['positions'][m]
    close_part(S, m, 1.0, p['usd'] * (1 + p.get('last_ret', 0)), 'dead money: flat 6h+, slot freed'); return True


def scan_fetch():
    """The slow, network-only half of a scan (coin flows, social attention, topics, coin searches and link checks: 2-3 min
    with the wider search). Runs in a background thread so the 30 s watches, viral watch, NIO and the farms keep going
    (owner 12-02: "can you still run all of this with no problems or skipping over anything?")."""
    import flow_scanner as FS, social_scan, narrative_scan, flow_book
    social_scan.OUT = OUT; narrative_scan.OUT = OUT; narrative_scan.CACHE = os.path.join(OUT, 'narrative_cache.json')
    s = FS.scan(); rows = {r['mint']: r for r in s['rows']}
    soc = social_scan.scan({m: (r['sym'], r.get('name')) for m, r in rows.items()})
    nar = narrative_scan.scan()
    try:                     # lab 12-11 08:03: December year-end meme lists (Bing + Google News + one model call, cached 12h), off the main loop
        import theme_linker as _TL; _TL.yearend_topics(refresh=True)
    except Exception: pass
    watch = []
    try:                     # owner 12-02 (Warren Currency): the strongest NARRATIVE coins on the top-3 stories, watched every minute
        import theme_linker as TL
        for rank, tp in enumerate([t['topic'] for t in nar['topics'][:3]], 1):
            cands = [p for p in nar['picks'] if p['topic'] == tp and (p['ok'] or all(f.startswith('not the leading coin') for f in p['failed']))]
            cands = sorted(cands, key=lambda p: -(p.get('liq') or 0))[:12]
            if not cands: continue
            st = TL.narrative_strength([dict(mint=p['mint'], sym=p['sym'] or '?', name=p.get('name') or '') for p in cands], tp)
            for p in cands: p['strength'], p['strength_why'] = st.get(p['mint'], (0, ''))
            best = sorted([p for p in cands if p['strength'] >= 2], key=lambda p: (-p['strength'], -(p.get('liq') or 0) * (1 + (p.get('organic') or 0) / 100)))[:2]
            watch += [dict(mint=p['mint'], sym=p['sym'], topic=tp, rank=rank, strength=p['strength'], why=p['strength_why']) for p in best]
        # owner 12-02 ("what's stopping you from buying coins that match what's trending?"): of 477 trend-linked sightings in
        # 6 scans only 10 passed every check, and 7 of those were missed because they were not rising AT the scan moment
        # (scans are ~20 min apart). Every passing coin on any trending topic is now watched every minute too.
        have = {w['mint'] for w in watch}
        rank = {t['topic']: i for i, t in enumerate(nar['topics'][:40], 1)}
        # audit 12-14 10:48: a top-3-story coin the story scorer judged 0/3 with a reason ('Claude/Caligula pun with no connection to
        # SpaceX', CALYPSO on 'spacex') is not linked to that story; it was watched every minute anyway (a missing score stays watched)
        for p in sorted([p for p in nar['picks'] if p['ok'] and p['topic'] not in ('revival', 'viral X post') and p['mint'] not in have
                         and not (p.get('strength') == 0 and p.get('strength_why'))],   # viral: viral watch (shadow mode)
                        key=lambda p: rank.get(p['topic'], 99))[:15]:
            watch.append(dict(mint=p['mint'], sym=p['sym'], topic=p['topic'], rank=rank.get(p['topic'], 99), strength=p.get('strength', 2),
                              why=p.get('strength_why') or f"passes every check, linked to '{p['topic']}'"))
    except Exception:
        pass
    return dict(s=s, soc=soc, hot=flow_book.market_hot(4), nar=nar, watch=watch, t=now())


def scan(S, pre=None):
    import flow_scanner as FS, social_scan, narrative_scan, flow_book
    # keep this session's scan snapshots and caches out of tracker_data/ (the hourly GitHub Action writes there)
    social_scan.OUT = OUT; narrative_scan.OUT = OUT; narrative_scan.CACHE = os.path.join(OUT, 'narrative_cache.json')
    recent = blocked_rebuy(S, now())                   # 2h after a stop-loss, 24h after other exits (owner 12-02)
    recent_syms = {x for x in recent if x} | {t['sym'] for t in S['trades'] if t['sym'].lower() in recent}
    s = pre['s'] if pre else FS.scan(); rows = {r['mint']: r for r in s['rows']}
    soc = pre['soc'] if pre else social_scan.scan({m: (r['sym'], r.get('name')) for m, r in rows.items()}); att = {x['mint']: x for x in soc['rows']}
    hot, why_hot = pre['hot'] if pre else flow_book.market_hot(4); S['market'] = why_hot
    n_run = sum(1 for p in S['positions'].values() if p['kind'] == 'runner')
    if hot:
        cands = [r for r in s['rows'] if r['mint'] not in S['positions'] and r['mint'] not in recent and r['sym'] not in recent_syms and r['flow']['1h']['price'] > 0
                 and r['flow']['1h']['net_buyers'] > 0 and r['flow']['24h']['price'] < 50 and r['flow']['1h']['ratio'] >= 1.15
                 and r['flow']['6h']['ratio'] >= 1.15 and r['flow']['24h']['ratio'] >= 1.0 and att.get(r['mint'], {}).get('attention', 0) >= 2]
        S['_runner_cands'] = [dict(mint=r['mint'], sym=r['sym'], name=r.get('name') or '', ratio=r['flow']['1h']['ratio'], att=att[r['mint']]['attention']) for r in cands]
    nar = pre['nar'] if pre else narrative_scan.scan()
    S['leaders'] = {k: v for k, v in (S.get('leaders') or {}).items() if now() - v['t'] < 48 * 3600}
    if now() - S.get('leaders_checked', 0) >= 3600:                    # hourly: today's runners tied to a theme become topics
        S['leaders_checked'] = now()
        try:
            import runner_postmortem as RP, theme_linker as TL
            run_ = [dict(mint=r['mint'], sym=r.get('sym') or '?', name=r.get('name') or '') for r in RP.todays_runners()][:30]
            tps = [dict(topic=t['topic'], sources=t.get('sources', [])) for t in nar['topics'][:40]]
            st0 = stems([t['topic'] for t in nar['topics'][:25]])
            _guard_tick()   # audit 12-07 18:33: 75s stop-check gaps; scan apply took 27s (this linker call) with no check
            hits = TL.link([c for c in run_ if not theme_of(c['name'], c['sym'], st0)], tps)
            _guard_tick()
            for c in run_:
                th = theme_of(c['name'], c['sym'], st0) or (hits.get(c['mint']) or [None])[0]
                if th and (c['name'] or c['sym']).strip().lower() not in S['leaders']: lead(S, c['sym'], c['name'] or c['sym'], th)
        except Exception:
            event(S, 'leaders error: ' + traceback.format_exc().strip().splitlines()[-1])
    lead_topics = [v['name'] for v in S['leaders'].values()]          # coins of the day: spin-offs ('SI Claudia') match them
    link_tops = list(nar['topics'][:40]); have_ = {t['topic'] for t in link_tops}   # lab 12-08 20:03: scan() returns only 25 topics (15 news + 10 memes),
    link_tops += [t for t in (nar.get('ranked') or []) if t['topic'] not in have_][:max(0, 40 - len(link_tops))]   # so news ranked 16-40 never linked
    S['fast_stems'] = stems([t['topic'] for t in link_tops])          # ('401k' #31: 3 coins +324-1,551%; 'elon musk' #24: Elon Gives Back)
    for k, v in stems(lead_topics, coin=True).items(): S['fast_stems'].setdefault(k, v)   # 12-10 20:35: coin names keep their letters ('tripleb')
    S['topics40'] = ([dict(topic=t['topic'], sources=t.get('sources', []), example=t.get('example', ''), heads=t.get('heads', [])[:4]) for t in link_tops]
                     + [dict(topic=v['name'], sources=['coin of the day'], example=f"{v['name']} ran on '{v['theme']}'") for v in S['leaders'].values()])
    S['topic_scores'] = [dict(topic=t['topic'], score=t.get('score', 0)) for t in nar['topics'][:40]]
    S['sched'] = {t['topic']: t['event']['date'] for t in nar['topics'][:40] if t.get('event')}   # topics with an event in 72h
    try:                                                # real trend vs noise (owner 12-02): confirmed / rising / fading / noise
        import trend_pulse as TP
        _guard_tick()
        S['topic_states'] = {t['topic']: t['state'] for t in TP.label([dict(t) for t in nar['topics'][:40]])}
        _guard_tick()
    except Exception:
        event(S, 'trend states error: ' + traceback.format_exc().strip().splitlines()[-1])
    TF = S.setdefault('topic_first', {})                # when each topic first appeared: 'as soon as it sees news' (owner 12-02)
    for t in S['topic_scores'] + S['topics40'] + (nar.get('watch') or []):
        if isinstance(t, dict) and t.get('topic'): TF.setdefault(t['topic'], now())
    # audit 12-07: trend-watch / coin-of-the-day topics were never recorded (6 of 7 buys on 12-06 had no age, so the phase table
    # stalled), and a topic still trending after 3 days was deleted and re-added at age 0 ('quantum' counted as 'birth')
    live_ = {t['topic'] for t in S['topic_scores'] + S['topics40']}
    for k in [k for k, v in TF.items() if now() - v > 3 * 86400 and k not in live_]: del TF[k]
    import shadow as _sh; _sh.TOPIC_FIRST = TF                # crowd-phase tag on every new shadow (12-03)
    try:
        import decisions; S['short_lessons'] = decisions.learn_short(S['trades'])
        S['viral_lessons'] = decisions.learn_viral(S['trades'], SH)      # viral watch learner (owner 12-02)
        decisions.short_term()                         # refresh live/short_trades.json: the hourly journal reads it (12-03: it was 12h stale)
    except Exception:
        event(S, 'short lessons error: ' + traceback.format_exc().strip().splitlines()[-1])
    S['bear_topics'] = [t['topic'] for t in nar['topics'][:40] if t.get('negative') and (t.get('score') or 0) >= 10 and BEAR_WORDS.search(t['topic'])]
    st = S['fast_stems']
    for x in nar['picks']:                       # a 'revival' whose name shares a stem with a top topic is a theme coin (Claudia ~ claude)
        tp = x['topic'] == 'revival' and theme_of(x.get('name') or '', x['sym'], st)
        if tp: x['topic'], x['link'] = tp, f"name stem matches '{tp}'"
    try:                                         # then by meaning: what the coin says about itself vs today's topics
        import theme_linker
        unl = [dict(mint=x['mint'], sym=x['sym'], name=x.get('name') or '') for x in nar['picks'] if x['topic'] == 'revival' and x['ok']][:30]
        for x in nar['picks']:
            hit = theme_linker.link(unl, S['topics40']).get(x['mint']) if unl and x['topic'] == 'revival' else None
            if hit: x['topic'], x['link'] = hit[0], f"meaning ({hit[1]:.1f}): {hit[2]}"
    except Exception:
        event(S, 'theme linker error: ' + traceback.format_exc().strip().splitlines()[-1])
    try:                     # owner 12-02 ("Should have been bought", Warren Currency +212% in its second wave on the #1 topic):
        top5 = [t['topic'] for t in nar['topics'][:5]]        # REAL buys for second waves of the leading coin on a top-5 story:
        n_sw = sum(1 for p in S['positions'].values() if p['kind'] == 'second wave')
        for x in nar['picks']:                                 # passes every check, leader on its topic, 24h >= +150% (already ran)
            if (x['ok'] and x['topic'] in top5 and (x.get('chg24h') or 0) >= 150 and (x.get('chg1h') or 0) >= SW['min_1h']   # and climbing
                    and x['mint'] not in S['positions'] and x['mint'] not in recent and x['sym'] not in recent_syms   # (no buy/sell-ratio filter:
                    # Warren's whole +212% second wave ran with organic sells > buys)
                    and n_sw < SW['slots']):
                feat = dict(cap_tier=__import__('shadow').cap_tier(x.get('mcap')), coin_age_h=x.get('age_h'), topic=x['topic'], c1=x.get('chg1h'),
                            trend_state=(S.get('topic_states') or {}).get(x['topic'], 'unlabelled'), fresh=False, second_wave=True)
                v, mult = short_lesson(S, 'second wave', feat)
                if v == 'avoid': event(S, f"skip second wave {x['sym']}: lessons say second waves lose"); continue
                open_pos(S, 'second wave', x['mint'], x['sym'], size(S, SW['frac'] * mult),
                         f"second wave on top story '{x['topic']}': {x['sym']} +{x.get('chg1h') or 0:.0f}% 1h after +{x.get('chg24h') or 0:,.0f}% 24h, leader of its topic", feat=feat)
                if x['mint'] in S['positions']: S['positions'][x['mint']].update(stop=SW['stop'], trail=SW['trail'], max_h=SW['max_h'], tp2=None); n_sw += 1
    except Exception:
        event(S, 'second wave error: ' + traceback.format_exc().strip().splitlines()[-1])
    try:                     # second waves (12-02, Warren Currency +72% in an hour the day after its +36,000% launch): coins that
        import shadow        # pass every check, link a live topic and are rising again, blocked only by the 24h anti-chase
        for x in nar['picks']:   # filter (chg24h < 150), are shadow-traded so the data can say whether second waves pay
            if (x['ok'] and x['topic'] not in ('revival',) and (x.get('chg1h') or 0) >= 15 and (x.get('chg24h') or 0) >= 150
                    and x['mint'] not in SH and x['mint'] not in S['positions'] and shadow_room('second wave')):
                shadow.add(SH, x['mint'], dict(sym=x['sym'], kind='second wave', tags=dict(second_wave=True, topic=x['topic'], chg1h=x.get('chg1h'),
                           chg24h=x.get('chg24h'), mcap=x.get('mcap'), cap_tier=shadow.cap_tier(x.get('mcap')), age_h=x.get('age_h'))), buy_fill(x['mint'], 50))
    except Exception: pass
    try: add_shadows(S, nar)
    except Exception: event(S, 'shadow error: ' + traceback.format_exc().strip().splitlines()[-1])
    # runners (hot market only) must also be tied to a trending topic: by name stem, else by meaning
    rc = S.pop('_runner_cands', [])
    if rc:
        try:
            import theme_linker; mean = theme_linker.link([c for c in rc if not theme_of(c['name'], c['sym'], st)], S['topics40'])
        except Exception: mean = {}
        for c in rc:
            if sum(1 for p in S['positions'].values() if p['kind'] == 'runner') >= R['runner_slots']: break
            tp = theme_of(c['name'], c['sym'], st) or (mean.get(c['mint']) or [None])[0]
            if tp: open_pos(S, 'runner', c['mint'], c['sym'], size(S, R['runner_frac']), f"topic '{tp}', organic buy/sell 1h {c['ratio']:.2f}, attention {c['att']}")
    # holdings bought without a trending topic (no-news revivals) are sold: only coins tied to attention are held
    for m, p in list(S['positions'].items()):
        if p['why'].startswith("topic 'revival'") and not p['half']:
            close_part(S, m, 1.0, p['usd'] * (1 + p.get('last_ret', 0)), 'no trending topic (revival): sold')
    n_nar = sum(1 for p in S['positions'].values() if p['kind'] == 'narrative')
    want = [x for x in nar['picks'] if x['ok'] and x['mint'] not in S['positions'] and x['mint'] not in recent and x['sym'] not in recent_syms
            and (x['chg1h'] or 0) > 0 and (x['chg24h'] or 0) < 150 and x['topic'] != 'revival' and not viral_only(x['topic'])]   # only coins tied to what has attention
    while want and n_nar >= R['nar_slots'] and free_slot(S, 'narrative'): n_nar -= 1
    for p in [x for x in nar['picks'] if x['ok'] and x['mint'] not in S['positions'] and x['mint'] not in recent and x['sym'] not in recent_syms
              and (x['chg1h'] or 0) > 0 and (x['chg24h'] or 0) < 150
              and x['topic'] != 'revival' and not viral_only(x['topic'])][:max(0, R['nar_slots'] - n_nar)]:   # only coins tied to a trending topic; revivals are shadow-only
        import shadow
        open_pos(S, 'narrative', p['mint'], p['sym'], size(S, R['nar_frac']), f"topic '{p['topic']}' ({p.get('link', 'name')})",
                 tags=dict(cap_tier=shadow.cap_tier(p.get('mcap')), news_tier=shadow.news_tier(p['topic'], p.get('topic_score'), p.get('viral_meme'))),
                 feat=dict(coin_age_h=p.get('age_h'), topic=p['topic'], trend_state=(S.get('topic_states') or {}).get(p['topic'], 'unlabelled'),
                           fresh=(now() - (S.get('topic_first') or {}).get(p['topic'], now())) / 3600 < 3,
                           link=(p.get('link') or 'name')[:60]))   # cycle 12-13 06:33: link type on real buys (was only in the 'why' text)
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
         *([f"**Since the {stamp(S['base_t'])} reset to $1,000** (owner 12-11: no deposits; goal $1,000 -> $2,000 in about a week): "
            f"value ${v:,.2f}, P&L {v - 1000:+,.2f} ({(v / 1000 - 1) * 100:+.1f}%), closed trades since {sum(1 for t in tr if t['t_out'] >= S['base_t'])} "
            f"(${sum(t['pnl'] for t in tr if t['t_out'] >= S['base_t']):+,.2f}).", ''] if S.get('base_t') else []),
         *TACC.log_lines(),
         f"**Value ${v:,.2f}** (lifetime P&L {v - R['capital'] - S.get('deposited', 0):+,.2f} net of ${S.get('deposited', 0):,.0f} net deposits): working ${S['working']:,.2f}, banked ${S['banked']:,.2f}, "
         f"{len(S['positions'])} open, lending interest ${S.get('interest', 0):.2f}, vault ${(S.get('vault') or {}).get('usd', 0):,.0f} "
         f"(gain ${(S.get('vault') or {}).get('gain', 0):+.2f}, fees ${(S.get('vault') or {}).get('cost', 0):.2f}). Closed trades {len(tr)}" + (f", won {len(won)} ({len(won) / len(tr) * 100:.0f}%), realized ${sum(t['pnl'] for t in tr):+,.2f}" if tr else '') + '.',
         f"Market: {S.get('market', '?')}", f"Last scan: {S.get('last_scan_summary', '?')}. Topics: {', '.join(S.get('last_topics', []))}", '',
         '| Open | Type | Since | Stake | Now | Why |', '|---|---|---|---|---|---|']
    for m, p in S['positions'].items():
        L.append(f"| {p['sym']} | {p['kind']} | {stamp(p['t'])} | ${p['usd']:.0f}{' (half sold)' if p['half'] else ''} | {p.get('last_ret', 0) * 100:+.1f}% | {p['why'][:70]} |")
    L += ['', '| Closed | Type | Held | P&L | Exit |', '|---|---|---|---|---|']
    for t in tr[-30:]:
        L.append(f"| {t['sym']} | {t['kind']} | {t['hours']}h | ${t['pnl']:+.2f} | {t['reason']} |")
    L += ['', '## Events', ''] + [f'- {e}' for e in S['events'][-60:]]
    open(LOG, 'w').write('\n'.join(L) + '\n')


# 12-10 vault (owner 12-10: "highest profitability every single day ... max our accumulation phase"; standing approval 12-08):
# working cash above a trading float earns the hedged 'vault' book (wallet_book 'vault': the 2 hedged books with the most green
# days, re-chosen daily) instead of ~2.5%/yr lending. Book ledger 12-02..12-09: choosing among hedged books was green 7-8/8 days
# under every rule (the vault rule +$31 per $1,000, green 8/8); lending ~$0.07/day per $1,000. The trader never had more than 35%
# of its account in positions (median 13%, 185 hourly backups), so a 40% float keeps every buy instant; a buy that ever needs
# more pulls it out (0.4% exit). Banked profit stays in lending (owner: keep profits safe). Guard: a day under -0.3% or the vault
# 1% under its peak -> everything back to lending for 24h. Value: hourly from the tracker's state on GitHub. CHANGELOG 12-10.
# Owner 12-14 ("make it profitable each day"): float 40% -> 15% (low 25% -> 8%). With real buys only on proven setups (GATE) the
# trader needs little ready cash (NIO 5%); the hedged vault was green 3 of 4 days (+$20.9 per $1,000) and its two chosen books
# (ZEC / ANT LP + hedge) 12 of 12 and 13 of 13 days. A buy that needs more still pulls vault money at once (0.4% exit).
# 12-31 16:20: the idle cash follows the coin trend rule (tracker's trend_book, 1x) instead of the hedged vault. Since 12-10 the vault earned this account $9.85 and
# cost it $13.36 in moves (0.4% each way). The trend rule: +$0.45 to +$0.76 a day per $1,000 in 2018-20 (years it had never seen), 2021-24 and 2025-26, after costs;
# it swings more (drops of 16 to 25%), about half of this account rides on it. Moves cost 0.1% (perps, about 0.5x to 1x gross). Brake: 25% under its peak -> lending for
# 90 days. Banked profit stays in lending. RESEARCH.md 12-31, question 111; CHANGELOG 12-31.
VAULT = dict(on=True, book='trend_book', float_frac=0.15, low_frac=0.08, min_move=50.0, cost=0.001, every=3600, max_step=0.08, day_red=-1.0, peak_dd=0.25, pause_h=24 * 90,
             url='https://raw.githubusercontent.com/darktaco22/Claude/claude/exciting-ramanujan-n6kenn/yield-router/tracker_data/state.json')


def _vault_read():
    """(time, value) of the tracker's book the idle cash follows (VAULT['book']), or None."""
    try:
        st = json.loads(subprocess.run(['curl', '-s', '-m', '20', VAULT['url']], capture_output=True, text=True, timeout=25).stdout)
        W = st.get(VAULT['book']) or {}
        return (float(W.get('last_t') or st.get('last_t') or 0), float(W['val'])) if W.get('val') else None
    except Exception: return None


def vault_step(S, fetch=True):
    V = S.setdefault('vault', dict(usd=0.0, last_val=None, last_t=0, gain=0.0, cost=0.0, paused_until=0, peak=0.0, checked=0,
                                   day=None, day_val0=None))
    if V.get('book', 'vault') != VAULT['book']:         # 12-31: another book from now on: out of the old one at its own cost, the new value starts its own count
        old = V.get('book', 'vault'); c = V['usd'] * (0.004 if old == 'vault' else VAULT['cost']); S['working'] -= c; V['cost'] += c
        V.setdefault('before', []).append(dict(book=old, until=now(), gain=round(V['gain'], 2), cost=round(V['cost'], 2)))
        event(S, f"vault: out ${V['usd']:,.0f} (fees ${c:.2f}); {old} earned ${V['gain']:+.2f} and cost ${V['cost']:.2f} in all; idle cash follows {VAULT['book']} from now on")
        V.update(book=VAULT['book'], usd=0.0, last_val=None, last_t=0, gain=0.0, cost=0.0, paused_until=0, peak=0.0, checked=0, day=None, day_val0=None, was_paused=False)
    if V['usd'] > S['working'] + 1e-6:                 # a buy used vault money: it came out of the pool (exit cost)
        out = V['usd'] - max(0.0, S['working']); c = out * VAULT['cost']; S['working'] -= c; V['cost'] += c
        V['usd'] = max(0.0, S['working'])
    if not fetch or now() - V['checked'] < VAULT['every']: return
    V['checked'] = now(); r = _vault_read()
    if r:
        t, val = r
        step = val / V['last_val'] - 1 if V['last_val'] else 0.0
        if V['last_val'] and t > V['last_t'] and abs(step) > VAULT['max_step']:
            event(S, f"vault: reading skipped ({step:+.1%} in one step looks wrong; value {val:.2f} vs {V['last_val']:.2f})")
        elif t > V['last_t']:
            if V['last_val'] and V['usd'] > 0:
                g = V['usd'] * step; S['working'] += g; V['usd'] += g; V['gain'] += g
            V['last_t'], V['last_val'] = t, val; V['peak'] = max(V['peak'], val)
    d = time.strftime('%Y-%m-%d', time.gmtime(now()))
    if V['day'] != d or not V.get('day_val0'): V['day'], V['day_val0'] = d, V['last_val']     # the vault's own value at the day's start
    day_r = V['last_val'] / V['day_val0'] - 1 if V.get('day_val0') and V['last_val'] else 0.0
    if V['usd'] > 0 and (day_r <= VAULT['day_red'] or (V['peak'] and V['last_val'] and V['last_val'] < V['peak'] * (1 - VAULT['peak_dd']))):
        V['paused_until'] = now() + VAULT['pause_h'] * 3600
        event(S, f"vault guard: day {day_r:+.2%}, vault {V['last_val']:.2f} vs peak {V['peak']:.2f} -> all back to lending for {VAULT['pause_h']}h")
    paused = now() < V['paused_until']
    if not paused and V.get('was_paused'): V['peak'] = V['day_val0'] = V['last_val']   # a fresh start after a pause
    V['was_paused'] = paused
    # audit 12-10 04:55: a band, not a point target. Moving to exactly 'working - 40% of the account' every hour followed each buy
    # and sell (a $60 position moved $60 out, then back in): 21 moves, $2,083, $8.33 of costs in the 7.1 days of hourly backups,
    # about $1.18/day against a ~$2/day vault gain. Now: in only when free cash is >= $50 over the 40% float; out only when free
    # cash falls under 25% of the account (back up to the float); buys that need vault money still pull it at once (above).
    # Same history: 9 moves, $1,294.
    free = S['working'] - V['usd']; v = value(S); fl = VAULT['float_frac'] * v
    if not VAULT['on'] or paused or not V['last_val']: tgt = 0.0
    elif free >= fl + VAULT['min_move']: tgt = V['usd'] + free - fl
    elif free < VAULT['low_frac'] * v: tgt = max(0.0, V['usd'] - (fl - free))
    else: tgt = V['usd']
    diff = tgt - V['usd']
    if abs(diff) >= VAULT['min_move'] or (diff < 0 and (tgt == 0 or free < VAULT['low_frac'] * v)):
        c = abs(diff) * VAULT['cost']; S['working'] -= c; V['cost'] += c; V['usd'] = max(0.0, tgt - (c if diff > 0 else 0.0))
        event(S, f"vault: {'in' if diff > 0 else 'out'} ${abs(diff):,.0f} (fees ${c:.2f}); ${V['usd']:,.0f} of idle cash follows {VAULT['book']}, "
                 f"${S['working'] - V['usd']:,.0f} stays ready for buys ({VAULT['float_frac']:.0%} float); gain so far ${V['gain']:+.2f}, fees ${V['cost']:.2f}")


def accrue_interest(S, last):
    """Idle USDC (working + banked, minus the vault slice) sits in a lending pool; accrue at the DefiLlama median USDC rate."""
    try: apy = json.load(open(os.path.join(HERE, 'tracker_data', 'lend_rate.json')))['apy']
    except Exception: apy = 0.05
    dt_ = now() - last; idle = max(0.0, S['working'] - (S.get('vault') or {}).get('usd', 0.0) + S['banked'])
    gain = idle * apy * dt_ / (365 * 86400)
    S['banked'] += gain; S['interest'] = S.get('interest', 0.0) + gain


def main():
    global SH
    import shadow
    SH = shadow.load()
    import theme_linker; theme_linker.WAVE_LIVE = True   # audit 12-14 01:48: only this process holds waves (theme_linker.WAVE_LIVE)
    S = load(); t0 = now(); rows = None; last_i = now(); last_c = 0; job = None
    event(S, f'live paper session start (value ${value(S):,.2f})')
    if TACC.load() is None: event(S, f"test account error: {TACC._ERR['msg']}")   # owner 12-14
    while True:
        try:
            deposit(S); T = {}; L0 = time.time()
            def timed(name, fn, *a):
                t1 = time.time(); r = fn(*a); T[name] = round(time.time() - t1, 1)
                _guard_tick()                                # audit 13:48: 66s gaps from several 5-15s steps in a row; stops after every step (rate-limited to 25s)
                return r
            if now() - S['last_scan'] >= SCAN_MIN * 60 and job is None:   # start a scan in the background
                job = dict(res=None, err=None)
                def _run(j=job):
                    try: j['res'] = scan_fetch()
                    except Exception: j['err'] = traceback.format_exc().strip().splitlines()[-1]
                job['th'] = threading.Thread(target=_run, daemon=True); job['th'].start(); job['t0'] = now()
            if job is not None and not job['th'].is_alive():  # scan data ready: apply it here (one thread touches S)
                if job['res']:
                    rows = timed('scan apply', scan, S, job['res']); S['scan_s'] = round(job['res']['t'] - job['t0'])
                    S['lead_watch'] = job['res'].get('watch') or []
                    for w_ in S['lead_watch']: S.setdefault('topic_first', {}).setdefault(w_['topic'], now())   # audit 12-07
                    if S['lead_watch']: event(S, f"lead watch ({len(S['lead_watch'])} coins): " + ', '.join(f"{w['sym']} ({w['topic']} #{w['rank']}, narrative {w['strength']}/3)" for w in S['lead_watch'][:8]))
                else: event(S, f"scan error: {job['err']}"); S['last_scan'] = now()
                job = None
            elif job is not None and now() - job['t0'] > 900:
                event(S, 'scan error: still running after 15 min (left to finish)'); job['t0'] = now()
            def guard(force=False):                          # 12-05 owner asked about lag: slow steps (launch watch 58s, viral 37s,
                if not force and time.time() - GUARD['t'] < 12: return   # audit 12-08 04:48: was 25 s; 25 s + a 15-30 s web call gave 66 s gaps. pulse 34s, runner sweep 32s) delayed the 30 s stop checks;
                gap = time.time() - GUARD['t'] if GUARD['t'] else 0       # stop-loss fills averaged several points past the stop
                GUARD['t'] = time.time(); T['stop check gap'] = round(max(T.get('stop check gap', 0), gap), 1)
                for k_ in ('nio', 'fast', 'lowcap', 'viral', 'second wave', 'top story', 'trend watch'):
                    if any(p_['kind'] == k_ for p_ in S['positions'].values()): check_positions(S, rows, only=k_)
            GUARD['fn'] = guard
            timed('fast watch', fast_watch, S)               # every FAST_SEC: theme coins move in minutes
            timed('nio', nio_watch, S)                       # every FAST_SEC: SOL drop / bearish news -> NIO
            tracker_watchdog(S)                              # every 10 min: re-dispatch the hourly tracker GitHub skipped
            timed('self audit', self_audit, S)               # every 15 min: money-leak checks on both traders
            turn_watch_tick(S)                               # every 15 min: bear-market turnaround watch (owner 12-03)
            timed('pulse', trend_pulse, S)                   # every 4 min: new topics from the fast sources
            guard()
            timed('viral watch', viral_watch, S)             # every 60 s: coins whose linked X post went viral
            guard()
            timed('runner sweep', runner_sweep, S)           # every 10 min: explain every coin running on the trending lists
            guard()
            timed('launch watch', launch_watch, S)           # every 60 s: new pump.fun launches named after a top-10 topic
            guard()
            timed('lead watch', lead_watch, S)               # every 60 s: strongest-narrative coins of the top-3 stories
            timed('dip watch', dip_watch, S)                 # every 30 s: buy pending signals 20% under their peak
            t_ff = time.time()                               # audit 12-13 07:48: the farms and the checks below were untimed, so a 194 s
            if S.get('topic_scores'):                        # every 5 min: fast attention farm (long-term research book)
                try:
                    import fast_farm
                    for n_ in fast_farm.run(S['topic_scores']): event(S, n_)
                    for n_ in fast_farm.run_operator(S['topic_scores']): event(S, n_)   # the operator's attention farm, every 5 min
                    for n_ in fast_farm.run_multi(S['topic_scores']): event(S, n_)      # owner 12-22 idea 1: multi-pool copy
                except Exception:
                    event(S, 'fast farm error: ' + traceback.format_exc().strip().splitlines()[-1])
            try:                                             # owner 12-28: chip-stock pairs, two $1,000 paper books, once right after every full hour
                import chip_pairs, auto_pairs, combo_book, weather_book, weather_patient
                for m_ in (chip_pairs, combo_book, auto_pairs, weather_book, weather_patient):  # combo = everything on one $1,000; auto = weekly self-picked pairs and their random twin, in a background thread
                    try:
                        for n_ in m_.tick(): event(S, n_)
                    except Exception: event(S, f'{m_.__name__} error: ' + traceback.format_exc().strip().splitlines()[-1])   # one broken book must not stop the others
            except Exception: event(S, 'chip pairs error: ' + traceback.format_exc().strip().splitlines()[-1])
            T['fast farms'] = round(time.time() - t_ff, 1)   # loop after a restart (05:08) named none of its steps
            guard(force=True)                                # every loop: fast-moving kinds' stops (low caps swing fast: 30 s checks)
            if now() - last_c >= CHECK_SEC:
                t_ck = time.time(); check_positions(S, rows); T['position check'] = round(time.time() - t_ck, 1); t_ck = time.time()
                shadow.update(SH, lambda m_, u_: (_guard_tick(), sell_value(m_, u_))[1]); shadow.save(SH)   # up to 250 quotes: keep stop checks going
                T['shadow quotes'] = round(time.time() - t_ck, 1)
                accrue_interest(S, last_i); last_i = now(); last_c = now()
                try: TACC.mark(S, event); TACC.refresh(S, LEAD.get('tw_rule'), LEAD['tw_c1'])   # test account: marks; proven setups hourly
                except Exception: event(S, 'test account error: ' + traceback.format_exc().strip().splitlines()[-1])
                try: timed('vault', vault_step, S)                  # hourly: idle cash above the float earns the hedged vault
                except Exception: event(S, 'vault error: ' + traceback.format_exc().strip().splitlines()[-1])
            T['loop'] = round(time.time() - L0, 1)
            LS = S.setdefault('loop_stats', {})             # rolling max per step, for the self-audit
            for k, v in T.items():                          # max over the last hour (12-05 audit: 't' moved every loop, so old peaks never expired)
                o = LS.get(k) or {}; keep = now() - o.get('max_t', 0) < 3600 and o.get('max', 0) > v
                LS[k] = dict(last=v, max=o['max'] if keep else v, max_t=o['max_t'] if keep else now(), t=now())
            if T['loop'] > 90: event(S, f"slow loop {T['loop']:.0f}s: " + ', '.join(f'{k} {v:.0f}s' for k, v in sorted(T.items(), key=lambda kv: -kv[1])[:4]))
        except Exception:                                    # name the file and line, so a one-off is traceable (12-03 'KeyError: 0')
            tb = traceback.extract_tb(sys.exc_info()[2]); w = f' at {os.path.basename(tb[-1].filename)}:{tb[-1].lineno} {tb[-1].name}' if tb else ''
            event(S, 'error: ' + traceback.format_exc().strip().splitlines()[-1] + w); print(traceback.format_exc(), flush=True)
        save(S); write_log(S)
        if now() - t0 > BUDGET:
            event(S, f'chunk budget reached; value ${value(S):,.2f}. RELAUNCH'); save(S); write_log(S); sys.exit(3)
        time.sleep(FAST_SEC)


if __name__ == '__main__':
    main()
