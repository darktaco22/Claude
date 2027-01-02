"""Money-leak audit for both traders (owner 12-02: "an automated system that checks both the short term and long term
trader for bugs and issues that could lose us unnecessary amounts").

Read-only checks of the saved books; prints issues by severity and exits 1 if any HIGH issue is found. Run by the
scheduled bug-audit task, which investigates and fixes what this flags. Usage: python3 audit.py
Past bugs these checks would have caught: WEN +860% on bad quotes (price outlier), BRK.Bx exit + 24h ban on a missing
data row (churn / exit while paying), SOL-HYPE full exit and re-entry to fund a zone trade (churn), negative idle cash.
"""
import json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
NOW = time.time(); ISSUES = []


def flag(sev, book, msg): ISSUES.append((sev, book, msg))


def load(p):
    try: return json.load(open(os.path.join(HERE, p)))
    except Exception as e: flag('HIGH', p, f'cannot read: {e}'); return None


def short_term():
    S = load('live/live_paper.json')
    if not S: return
    if S['working'] < -0.01: flag('HIGH', 'short', f"negative working cash ${S['working']:.2f}")
    ps = S.get('pump_stream') or {}                      # audit 12-30: after a machine change the package websocket-client was missing, the feed died without a word for 7 h
    if ps.get('t') and NOW - ps['t'] < 3600 and NOW - (ps.get('since') or 0) > 600 and not ps.get('connected') and not ps.get('msgs'):   # 01-02: a fresh start gets 10 minutes
        flag('MED', 'short', 'live feed of new pump.fun coins is down: no message since the trader started (package websocket-client installed?)')
    buys = [(t.get('mint'), t.get('sym'), t.get('t_in', 0)) for t in S.get('trades', [])] + [(m, p.get('sym'), p.get('t', 0)) for m, p in S['positions'].items()]
    for m, sym, tin in buys:                             # audit 12-09 12:15: the fast / low-cap path skipped the owner's re-buy rule (SLOPCORE 11:10 -> 12:14)
        if tin < 1796818500 or NOW - tin > 86400: continue
        for x in S.get('trades', []):
            gap = tin - x.get('t_out', 0); stop = str(x.get('reason', '')).startswith('stop-loss')
            if x.get('mint') == m and 0 < gap < (2 if stop else 24) * 3600 and m not in ('7SL2VnfYsChvog5oQY9Nmtqu1wceaMiQzWoqoLQpump',):   # NIO exempt
                flag('MED', 'short', f"{sym} bought {gap / 3600:.1f}h after its '{x.get('reason')}' exit: re-buy block missed"); break
    for x in S.get('trades', []) + list(S['positions'].values()) + list((S.get('pending') or {}).values()):   # audit 12-09 19:48: a sweep link
        if 'links @' in str(x.get('why', '')) and x.get('kind') in ('trend watch', 'top story') and (x.get('t_in') or x.get('t') or 0) > 1796845500:
            flag('MED', 'short', f"{x.get('sym')} bought as {x.get('kind')} through its own viral post while the viral watch is in shadow mode")   # must stay shadow
    try:                                                 # cycle 12-09 21:33: a 'mentions' link on a topic of everyday words only
        import narrative_scan as NS2                     # ('the house' -> Justice For Poppy, bought 21:33, sold as a wrong match)
        for x in S.get('trades', []) + list(S['positions'].values()):
            m_ = re.search(r"mentions '([^']+)'", str(x.get('why', '')))
            w_ = [w for w in m_.group(1).split() if len(w) >= 4] if m_ else []
            if w_ and all(w in NS2.STOP for w in w_) and (x.get('t_in') or x.get('t') or 0) > 1796851900 and not str(x.get('reason', '')).startswith('wrong'):
                flag('MED', 'short', f"{x.get('sym')} bought on a mention of everyday words '{m_.group(1)}' (generic link)")
    except Exception: pass
    try:                                                 # audit 12-10 01:38 (FOLD): no real narrative buy linked only by a viral X post while
        import live_paper as LP_                         # the viral watch is in shadow mode
        for x in S.get('trades', []) + list(S['positions'].values()):
            if (x.get('kind') == 'narrative' and str(x.get('why', '')).startswith("topic 'viral X post'") and not LP_.VIRAL['live']
                    and (x.get('t_in') or x.get('t') or 0) > 1796866900 and not str(x.get('reason', '')).startswith('viral-only')):
                flag('MED', 'short', f"{x.get('sym')} bought for real on a viral X post link alone while the viral watch is in shadow mode")
    except Exception: pass
    try:                                                 # 12-10 vault: the idle-cash slice can never exceed working cash, its value must be
        V_ = S.get('vault') or {}                        # fresh while money is in it, and its gain must stay small next to what it holds
        if V_.get('usd', 0) > S.get('working', 0) + 1:
            flag('HIGH', 'short', f"vault slice ${V_['usd']:.2f} is more than working cash ${S['working']:.2f}")
        if V_.get('usd', 0) > 0 and time.time() - (V_.get('checked') or 0) > 3 * 3600:
            flag('MED', 'short', f"vault holds ${V_['usd']:.0f} but has not been checked for {(time.time() - V_.get('checked', 0)) / 3600:.0f}h")
        if V_.get('usd', 0) > 0 and V_.get('last_t') and time.time() - V_['last_t'] > 6 * 3600:
            flag('MED', 'short', f"vault holds ${V_['usd']:.0f} on a value {(time.time() - V_['last_t']) / 3600:.0f}h old (tracker not updating?)")
        if V_.get('usd', 0) > 0 and abs(V_.get('gain', 0)) > 0.25 * max(V_['usd'], 100):   # daily 12-24: 'gain' is the lifetime total, kept when the vault is emptied
            flag('MED', 'short', f"vault gain ${V_['gain']:+.2f} is over 25% of its ${V_.get('usd', 0):.0f}: check the readings")
        # audit 12-10 04:55: churn. Each move costs 0.4%; the band rule makes a few a week (deposits, rare pull-outs), so more than 4 in
        # the last 24h means the band is not holding (moves follow every buy and sell again)
        day0 = time.strftime('%m-%d %H:%M', time.gmtime(time.time() - 86400))
        mv = [e for e in (S.get('events') or [])[-2000:] if re.match(r'\d\d-\d\d \d\d:\d\d vault: (in|out) \$', e) and e[:11] >= day0]
        if len(mv) > 4: flag('MED', 'short', f"vault moved {len(mv)} times in 24h (churn); last: {mv[-1][:90]}")
    except Exception: pass
    try:                                                 # audit 12-10 07:48: a meme mascot of a multi-word topic must not be a match word
        import theme_linker as TL_                       # ('quantum pepe' made 'pepe' a stem: every Pepe coin linked to it)
        bad_ = [f"{k}->{v}" for k, v in (S.get('fast_stems') or {}).items() if k in TL_.MASCOTS and ' ' in str(v).strip()]
        if bad_: flag('MED', 'short', f"mascot word matches a multi-word topic: {', '.join(bad_[:5])}")
    except Exception: pass
    try:                                                 # audit 12-10 22:48: a cut match word must not be a common English word
        import narrative_scan as NS2_                    # ('tripleb' -> 'triple', 'spacex' -> 'space' linked Space Cat; fixed 20:35)
        cm_ = NS2_.COMMON | NS2_.STOP
        bad2_ = [f"{k}->{v}" for k, v in (S.get('fast_stems') or {}).items() if k[:1] not in '=~' and (k in cm_ or (k.endswith('s') and k[:-1] in cm_))
                 and k != re.sub(r'[^a-z]', '', str(v))]   # audit 12-20 06:03: plurals too ('aew worlds' -> 'worlds' linked LOLCOIN)
        if bad2_: flag('MED', 'short', f"match words that are common English words (false links): {', '.join(bad2_[:5])}")
        # audit 12-18 13:48: an exact-word acronym must not spell a common word / mascot / ticker ('conquers all-time' -> '=cat'
        # linked every cat coin; fixed 13:21 in theme_linker.acronyms)
        bad3_ = [f"{k}->{v}" for k, v in (S.get('fast_stems') or {}).items() if k[:1] == '=' and ' ' in str(v).strip()
                 and (k[1:] in cm_ or k[1:] in TL_.MASCOTS or k[1:] in getattr(TL_, 'TICKER_WORDS', set()))]
        if bad3_: flag('MED', 'short', f"topic acronyms that spell common words (false links): {', '.join(bad3_[:5])}")
        # audit 12-20 19:48: a legal / news-event word of a multi-word topic must not be a match word ('sarkozy appeal verdict' ->
        # 'verdic' linked 'Netanyahu Trial' and made it a coin of the day; fixed in theme_linker.stems)
        ev_ = getattr(TL_, 'EVENT_WORDS', set())
        bad4_ = [f"{k}->{v}" for k, v in (S.get('fast_stems') or {}).items() if k[:1] not in '=~' and len(str(v).split()) > 1
                 and any(w.startswith(k) and w in ev_ for w in re.findall(r'[a-z]{4,}', str(v).lower()))]
        if bad4_: flag('MED', 'short', f"match words that are legal / news-event words (false links): {', '.join(bad4_[:5])}")
    except Exception: pass
    try:                                                 # audit 12-20 17:30: a topic must not be an accented name cut at the accent
        import theme_linker as TL4_                      # ('Timothée Chalamet' -> 'timoth chalamet', stem 'timot'; fixed in phrases())
        cut_ = []
        for x in S.get('topics40') or []:
            ex_ = str(x.get('example') or '')
            if ex_.isascii() or ex_ == TL4_.fold(ex_): continue
            fw_ = set(re.findall(r'[a-z0-9]+', TL4_.fold(ex_).lower()))
            # 12-29: the topic is folded too ('raúl castro' whole is no cut). 12-24 06:35: only a word that really ends or starts at an accented letter ('polymarket', not in a text naming 'Doumbé', is no cut)
            if any(w not in fw_ and re.search(rf'[^\W\d_a-z]{w}|{w}[^\W\d_a-z]', ex_.lower())
                   for w in re.findall(r'[a-z0-9]+', TL4_.fold(str(x.get('topic') or '')).lower())): cut_.append(x.get('topic'))
        if cut_: flag('MED', 'short', f"topics cut at an accented letter (stems match the wrong coins): {', '.join(map(str, cut_[:5]))}")
    except Exception: pass
    if str(S.get('market') or '').startswith('market check failed') and NOW - S.get('last_scan', 0) < 3600:
        flag('MED', 'short', f"{S['market'][:80]} (12-18: a bad candle reply was cached for 6h)")   # audit 12-18 13:48
    try:                                                 # audit 12-10 19:48: story memory must hold only posts <= 7 days old (a 6-year-old Elon post
        import email.utils as EU_                        # linked ABTC and made it coin of the day; 37 of 59 stored posts were stale)
        old_ = [v.get('author') for v in (S.get('viral_stories') or {}).values()
                if v.get('created') and NOW - EU_.parsedate_to_datetime(v['created']).timestamp() > 8 * 86400]
        if old_: flag('MED', 'short', f"{len(old_)} viral posts over 8 days old in story memory (links stale stories): {', '.join(map(str, old_[:5]))}")
    except Exception: pass
    try:                                                 # audit 12-09 16:48: numbered-title topics ('gta 6') must not come from everyday words or a lone
        import narrative_scan as NS_                     # I / X ('Elon Musk X Post' -> 'em 10', 'TRUMP SAYS I' -> 'says 1')
        for t in S.get('topics40') or []:
            m_ = re.fullmatch(r'([a-z]{2,5}) ([0-9]{1,2})', str(t.get('topic', '')))
            if m_ and (m_.group(1) in NS_.STOP or m_.group(2) in ('1', '10', '11') and 'x' not in m_.group(1)):
                flag('MED', 'short', f"junk numbered topic '{t['topic']}' in topics40 (sources {t.get('sources')})")
    except Exception: pass
    if NOW > 1796857200:                                 # audit 12-09 10:48 (+12h grace): the fast watch skipped every coin without Jupiter's
        try:                                             # isVerified field (all young pump.fun coins); youngest fast shadow in 8 days was 161h old
            rows = [json.loads(l) for l in open(os.path.join(HERE, 'live', 'shadow_results.jsonl')) if l.strip()][-3000:]
            sh = list((load('live/shadow.json') or {}).values()) + [r for r in rows if NOW - r.get('t', 0) < 86400]
            yng = [x for x in sh if str(x.get('kind', '')).startswith('fast') and NOW - x.get('t', 0) < 86400
                   and isinstance(x.get('tags'), dict) and (x['tags'].get('coin_age_h') or 1e9) < 48]
            if not yng: flag('MED', 'short', 'no fast-watch shadow of a coin under 48h old in 24h: is a list filter hiding young coins again?')
        except Exception as e: flag('MED', 'short', f'cannot check young-coin fast shadows: {e}')
    T = load('live/short_trades.json') or []          # the hourly journal reads this copy (12-03: 12h stale, -13 shown vs -136 real)
    done = [t for t in S.get('trades', []) if NOW - t['t_out'] > 3600]
    if done and len(T) < min(len(done), 500): flag('MED', 'short', f"live/short_trades.json has {len(T)} trades vs {len(done)} closed over 1h ago: journal stale")
    seen = {}
    for m, p in S['positions'].items():
        age = (NOW - p['t']) / 3600; r = p.get('last_ret')
        if age > p.get('max_h', 24) + 1: flag('HIGH', 'short', f"{p['sym']} open {age:.1f}h, past its {p.get('max_h')}h limit (stuck)")
        if r is not None and not p.get('half') and r < p.get('stop', -0.25) - 0.05:
            flag('HIGH', 'short', f"{p['sym']} at {r:+.0%}, below its stop {p.get('stop'):+.0%} and still open")
        if r is not None and r > 3: flag('HIGH', 'short', f"{p['sym']} marked {r:+.0%}: check for a bad quote (WEN 12-01)")
        if p.get('misses', 0) >= 10: flag('MED', 'short', f"{p['sym']} has no sell route for {p['misses']} checks")
        if p['usd'] <= 0 or p['units'] <= 0: flag('HIGH', 'short', f"{p['sym']} has size {p['usd']} / units {p['units']}")
        seen.setdefault(p['sym'].lower(), []).append(m)
    for sym, ms in seen.items():
        if len(ms) > 1: flag('MED', 'short', f"{len(ms)} open positions named {sym} (duplicate buy?)")
    try:                                    # audit 12-09 04:48: dip fills used to skip the kind's slot limit
        import live_paper as LP
        for k in {p['kind'] for p in S['positions'].values()}:
            mine = [m for m, p in S['positions'].items() if p['kind'] == k]
            if LP.kind_full(dict(positions={m: S['positions'][m] for m in mine[1:]}), k):    # still full with one removed = over the limit
                flag('MED', 'short', f"{len(mine)} open '{k}' positions: more than its slots (fill path without a slot check?)")
    except Exception as e: flag('MED', 'short', f'cannot check slot limits: {e}')
    for k, v in (S.get('cotd_unlinked') or {}).items():   # audit 12-14 10:48: no first-seen time = FRESH never ages the topic
        if (S.get('sweep_t') or 0) > v['t'] + 60 and k not in (S.get('topic_first') or {}):
            flag('MED', 'short', f"no-story coin of the day '{k}' has no first-seen time: the 6h fresh-story rule cannot block its spin-offs")
    day = [t for t in S['trades'] if NOW - t['t_out'] < 86400]
    for t in day:
        pct = t['pnl'] / 50
        if pct > 3: flag('MED', 'short', f"{t['sym']} closed {t['pnl']:+.2f}: verify the sell price was real")
        if pct >= -0.40: continue
        # audit 12-14 07:48: a loss far past the stop is either a bad-quote sale (the coin still trades near our entry: ZEC 13:41, LINK
        # 18:30) or a real dump between two 30 s checks (illusion -67% 31 s after its buy, trading -63% vs entry afterwards). Only the
        # first is a bug; the second is a MED note. No price to compare = HIGH, as before.
        try:
            import subprocess
            px = json.loads(subprocess.run(['curl', '-s', '-m', '15', f"https://lite-api.jup.ag/price/v3?ids={t['mint']}"], capture_output=True, text=True).stdout)[t['mint']]['usdPrice']
            ent = t.get('px_in')            # audit 12-14 10:48: trades carry their entry price; the BUY event drops out of the last 500
            if not ent:
                buy = next((e for e in reversed(S.get('events', [])) if e.startswith(time.strftime('%m-%d', time.gmtime(t['t_in']))) and ' BUY ' in f' {e} ' and f" {t['sym']} " in e), '')
                ent = float(re.search(r' at (\d[\d.e+-]*)', buy).group(1))
        except Exception: px = ent = None
        if px and ent and px > 0.7 * ent:
            flag('HIGH', 'short', f"{t['sym']} sold {t['pnl']:+.2f} ({t['reason']}) but trades at {px / ent - 1:+.0%} vs entry: bad quote sale, restore it")
        elif px and ent:
            flag('MED', 'short', f"{t['sym']} closed {t['pnl']:+.2f} ({t['reason']}): gapped through its stop, a real dump (trades {px / ent - 1:+.0%} vs entry)")
        else:
            flag('HIGH', 'short', f"{t['sym']} closed {t['pnl']:+.2f} ({t['reason']}): loss far past the stop (slippage or slow exit?)")
    rebuys = {}
    for t in day:
        if t.get('kind') == 'nio': continue        # NIO re-buys on every fast SOL drop by design (owner's SOL-down coin), not churn
        rebuys[t['mint']] = rebuys.get(t['mint'], 0) + 1
    for m, n in rebuys.items():
        if n >= 3: flag('MED', 'short', f"{m[:8]} traded {n} times in 24h (churn)")
    ev = [e for e in S.get('events', [])[-300:] if re.search(r'error: |Traceback', e)   # real error lines ('scan error: ...'), not coin names (Quantum_errorguy, 12-03)
          and not re.match(r'\S+ \S+ audit (HIGH|MED)', e)]   # not the self-audit's own reports (12-03: it counted itself)
    if ev: flag('MED' if len(ev) < 5 else 'HIGH', 'short', f"{len(ev)} errors in recent events, last: {ev[-1][:140]}")
    if S.get('last_scan') and NOW - S['last_scan'] > 45 * 60: flag('HIGH', 'short', f"last full scan {(NOW - S['last_scan']) / 60:.0f} min ago (topics and coin search going stale)")
    LS = S.get('loop_stats') or {}
    if (LS.get('loop') or {}).get('max', 0) > 120:
        slow = sorted(((k, v.get('max', 0)) for k, v in LS.items() if k != 'loop'), key=lambda kv: -kv[1])[:3]
        flag('MED', 'short', f"watch loop took up to {LS['loop']['max']:.0f}s in the last hour (fast watch due every 30s); slowest: {slow}")
    g = (LS.get('stop check gap') or {}).get('max', 0)  # 12-05: fast positions' stops waited behind slow steps (BUFFETT -49%, TOYS -48%)
    if g > 60:
        slow = sorted(((k, v.get('max', 0)) for k, v in LS.items() if k not in ('loop', 'stop check gap')), key=lambda kv: -kv[1])[:3]
        flag('MED', 'short', f"fast positions' stops waited up to {g:.0f}s between checks (target 30s); slowest single steps: {slow}")
    last = (S.get('events') or [''])[-1][:11]
    try:
        lt = time.mktime(time.strptime(time.strftime('%Y-') + last, '%Y-%m-%d %H:%M')) - time.timezone
        if NOW - lt > 1800: flag('HIGH', 'short', f"no live trader event since {last} UTC (not running?)")
    except Exception: pass


def switch_payback(B, since=0):
    """Matched voluntary pool switches since `since`: the new pool's extra fees over the old pool's own rate, and the moving costs."""
    C = sorted(B.get('closed') or [], key=lambda c: c.get('since', 0)); P = C + [dict(h, t=NOW) for h in B.get('holds') or []]
    k = gain = cost = 0.0
    for c in C:
        w = c.get('why') or ''
        if not w.startswith('switched to') or c.get('t', 0) < since: continue
        nn = w[len('switched to '):]
        nx = [d for d in P if (str(d.get('what', '')).startswith(nn) or d.get('name') == nn) and abs(d.get('since', 0) - c['t']) < 3700]
        if not nx: continue
        d, v = nx[0], c.get('paid', 0) or 0
        rx = c.get('fees', 0) / max(1, v) / max(1e-6, (c['t'] - c.get('since', 0)) / 3600)
        ry = d.get('fees', 0) / max(1, d.get('paid', 0) or 1) / max(1e-6, (d['t'] - d.get('since', 0)) / 3600)
        k += 1; gain += (ry - rx) * v * (d['t'] - d.get('since', 0)) / 3600
        cost += v * (2 * 0.0015 + (2 * 0.00045 if 'hedge' in str(c.get('veh', c.get('what', ''))) or c.get('ssol') else 0))
    return int(k), gain, cost


def farm(book, B, cap=1000.0):
    for h in B.get('holds') or []:
        hv = h.get('lp', 0) + h.get('margin', 0)
        if h.get('entry', 0) <= 0 or hv <= 0: flag('HIGH', book, f"{h.get('name')} has entry {h.get('entry')} / value {hv:.2f}")
        elif hv / h['entry'] - 1 < -0.12: flag('HIGH', book, f"{h['name']} down {1 - hv / h['entry']:.0%} and still held (stop missed?)")
        elif hv / h['entry'] - 1 > 0.5: flag('MED', book, f"{h['name']} up {hv / h['entry'] - 1:.0%}: check the pool price")
        if h.get('margin', 1) < 0: flag('HIGH', book, f"{h['name']} hedge margin negative ${h['margin']:.2f} (liquidation in reality)")
        if h.get('recentres', 0) >= 4: flag('MED', book, f"{h['name']} re-centred {h['recentres']} times (range too tight, 0.15% each)")
    try:                                              # audit 12-24: SOL-HYPE read c 1.0 (true 18): its loss was ~18x too small and three books moved in
        for h in B.get('holds') or ([B['hold']] if B.get('hold') else []):
            e = __import__('bunch')._load().get(h.get('pool'))
            if e and e.get('ok') and e['c'] <= 1.0: flag('MED', book, f"{h.get('name')}: price-swing loss reading is at its floor (c {e['c']}); check bunch.measure for this pool")
    except Exception as x: flag('MED', book, f'bunch check failed: {x}')
    if B.get('cash', 0) < -0.5: flag('HIGH', book, f"negative cash ${B['cash']:.2f}")
    for c in (B.get('closed') or [])[-50:]:          # entered and day-locked in the same step: churn (12-02 22:03 PUMP-SOL, -$4.07)
        if NOW - c.get('t', 0) < 86400 and 'day profit lock' in (c.get('why') or '') and c.get('t', 0) - c.get('since', 0) < 600:
            flag('MED', book, f"{c.get('what')} entered and sold by the day lock within 10 min ({c.get('pnl', 0):+.2f}): churn")
    sw = [c for c in (B.get('closed') or [])[-50:] if NOW - c.get('t', 0) < 6 * 3600 and (c.get('why') or '').startswith(('switched to', 'rotated to'))]
    if len(sw) >= 3:                                   # audit 12-07 10:48: 7 switches by 08:22, $0.83 fees vs ~$2 a switch (-$20.41)
        flag('MED', book, f"{len(sw)} pool switches in 6h (fees ${sum(c.get('fees', 0) for c in sw):.2f}, P&L ${sum(c.get('pnl', 0) for c in sw):+.2f}): churn")
    # fast_switch measures fast switching on purpose; trend_lp follows the rising pool for its price as well as its fees (12-18
    # 15:09 MED: 5 switches in 7 days, $14.04 more fees vs $21.85 costs, but those exits closed +$56.23 and the book makes +$10/day),
    # so a fee-only payback test does not judge it
    if not book.endswith(('fast_switch', 'trend_lp')):
        # audit 12-10 13:48: spread3's 33 switches earned $19.70 more fees and cost $43.55 to make (the operator's hedged farm
        # +$0.89 vs $2.16): neither had the carry book's 12-05 payback / two-check guard. Counted from that fix on.
        k, g, cs = switch_payback(B, since=max(NOW - 7 * 86400, 1796911200))
        if k >= 5 and g - cs < -5: flag('MED', book, f"{k} pool switches in 7 days earned ${g:+.2f} more fees and cost ${cs:.2f} to make: switching loses")
    q = [c for c in (B.get('closed') or [])[-50:] if NOW - c.get('t', 0) < 86400 and (c.get('why') or '').startswith('trading fading')
         and c.get('t', 0) - c.get('since', 0) < 3600 and c.get('since', 0) > 1797885941]   # entered after the 12-21 20:45 fix (dead_hour: no entry after a dead hour in the last 2h; was 12-18 11:52 entry_slow)
    if q:                                              # audit 12-09 07:48: entries at the fade line were sold an hour later (ANT 01:00-01:07)
        flag('MED', book, f"{len(q)} pool(s) entered and sold on 'trading fading' within 1h ({sum(c.get('pnl', 0) for c in q):+.2f}): fade entry guard gap")
    q2 = [c for c in (B.get('closed') or [])[-50:] if NOW - c.get('t', 0) < 86400 and c.get('why') == 'pays under 3x lending'
          and c.get('t', 0) - c.get('since', 0) < 3600 and c.get('since', 0) > 1797754200]   # entered after the 12-20 08:10 fix
    if q2:                                             # audit 12-20 08:08: JUP-SOL entered on its spike hour, sold 6 min later (-$3.24)
        flag('MED', book, f"{len(q2)} pool(s) entered and sold on 'pays under 3x lending' within 1h ({sum(c.get('pnl', 0) for c in q2):+.2f}): entry below the lending exit line")


def long_term():
    st = load('tracker_data/state.json')
    H = ((st or {}).get('plan') or {}).get('hist') or []       # 12-05 03:00: one junk ZEC quote made the plan total $131,496
    dep = [(e[0], float(m.group(1).replace(',', ''))) for e in (((st or {}).get('plan') or {}).get('events') or [])   # audit 12-08 22:48: the
           for m in [re.search(r'weekly deposit \$([\d,.]+)', str(e[1]))] if m] + [(e[0], -float(m.group(1).replace(',', '')))
           for e in (((st or {}).get('plan') or {}).get('events') or []) for m in [re.search(r'recorded withdrawal \$([\d,.]+)', str(e[1]))] if m]                                    # $750 weekly deposit at 21:00 read as a bad price
    for a, b in zip(H[-25:], H[-24:]):
        added = sum(x for t, x in dep if a[0] < t <= b[0])
        if a[1] > 0 and not 0.67 < (b[1] - added) / a[1] < 1.5:
            flag('HIGH', 'plan', f"plan total jumped {a[1]:,.2f} -> {b[1]:,.2f} in one hour at {time.strftime('%m-%d %H:%M', time.gmtime(b[0]))} (bad price?)")
    if not st: return
    CBk = st.get('carry_book') or {}                    # audit 12-19 10:48: a carry hour skipped on missing prices must not leave its old
    if CBk.get('last_t') and NOW - CBk['last_t'] > 2 * 3600 and CBk.get('last_ret') is not None:   # return for the plan to count again
        flag('MED', 'carry', f"carry book last ran {(NOW - CBk['last_t']) / 3600:.1f}h ago but its last return is still set (plan reserves would reuse it)")
    for k, B in [('trend book', st.get('trend_book')), ('funding income', st.get('carry2_book'))] + [(f'lab {n}', x) for n, x in (st.get('labs') or {}).items()]:
        if B and B.get('last_t') and (st.get('last_t') or 0) - B['last_t'] > 3 * 3600 and B.get('pos'):      # audit 12-28: these books only print their errors
            flag('MED', k, f"last hourly step {((st.get('last_t') or 0) - B['last_t']) / 3600:.1f}h before the tracker's (error in its step?)")
    O = st.get('lt_operator')
    if O:
        if O['last_t'] and NOW - O['last_t'] > 2.5 * 3600: flag('HIGH', 'operator', f"last hourly run {(NOW - O['last_t']) / 3600:.1f}h ago (tracker skipped?)")
        try:                                   # a tracker run that succeeded but never saved (12-02 15:30: push hit a merge conflict)
            import subprocess, datetime as dt
            r = subprocess.run(['gh', 'api', 'repos/darktaco22/Claude/actions/workflows/435966394/runs?per_page=1', '-q', '.workflow_runs[0] | .created_at + " " + (.conclusion // "")'],
                               capture_output=True, text=True, timeout=30).stdout.split()
            if r and r[-1] == 'success':
                ran = dt.datetime.strptime(r[0], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=dt.timezone.utc).timestamp()
                lt = O['last_t']               # compare with GitHub's copy, not the local one (the session merges only now and then:
                try:                           # 17:24 false alarm when the local state.json was 2h behind the branch)
                    br = 'claude/exciting-ramanujan-n6kenn'
                    subprocess.run(['git', 'fetch', '-q', 'origin', br], cwd=HERE, timeout=60)
                    g = subprocess.run(['git', 'show', f'origin/{br}:yield-router/tracker_data/state.json'], cwd=HERE, capture_output=True, text=True, timeout=60).stdout
                    lt = json.loads(g)['lt_operator']['last_t'] or lt
                except Exception: pass
                O = dict(O, last_t=lt)
                if O['last_t'] and ran - O['last_t'] > 75 * 60 and NOW - ran > 15 * 60:
                    flag('HIGH', 'operator', f"tracker run at {r[0][11:16]} succeeded but state.json still ends at {time.strftime('%H:%M', time.gmtime(O['last_t']))} (push lost: merge conflict on a tracker_data file?)")
        except Exception: pass
        if O['cash'] < -0.5: flag('HIGH', 'operator', f"negative idle cash ${O['cash']:.2f}")
        for n in ('farm_attention', 'farm_hedged'): farm(f'operator {n}', O[n])
        for z in O['zones'] + O.get('trend', []):
            sgn = 1 if z['side'] == 'long' else -1
            if sgn * (z['px'] - z['stop']) < 0: flag('HIGH', 'operator', f"{z['side']} {z['coin']} price {z['px']:.6g} beyond stop {z['stop']:.6g}, still open")
            if abs(z['stop'] / z['entry'] - 1) > 0.10: flag('MED', 'operator', f"{z['side']} {z['coin']} stop {z['stop']:.6g} is {abs(z['stop'] / z['entry'] - 1):.0%} from entry {z['entry']:.6g} (12-06: wide breakdown-short stops)")
        L = O['log'][-24:]
        for a, b in zip(L, L[1:]):
            if a['val'] and abs(b['val'] / a['val'] - 1) > 0.03:
                flag('MED', 'operator', f"value jumped {b['val'] / a['val'] - 1:+.1%} in an hour at {time.strftime('%H:%M', time.gmtime(b['t']))} (glitch or real?)")
            if NOW - b['t'] > 6 * 3600: continue         # report churn once (6h), not for a whole day after it was fixed
            for k in ('att', 'hedged'):
                gone = set(a[k]) - set(b[k])
                for c in L[L.index(b) + 1:L.index(b) + 4]:
                    if gone & set(c[k]): flag('MED', 'operator', f"{k} farm left and re-entered {gone & set(c[k])} within 3h (churn costs)")
        cl = [c for c in O.get('closed', []) if NOW - c['t'] < 86400]
        if sum(c['pnl'] < 0 for c in cl) >= 3 and sum(c['pnl'] for c in cl) < -10:
            flag('MED', 'operator', f"zone trades lost ${-sum(c['pnl'] for c in cl):.2f} in 24h over {len(cl)} trades")
        for d, x in sorted(O['days'].items())[-2:]:
            if x < -10: flag('HIGH', 'operator', f"{d}: ${x:+.2f} (big loss day: find the cause)")
    for n, B in (st.get('carry_variants') or {}).items(): farm(f'carry {n}', B)
    farm('carry book', st.get('carry_book') or {})          # audit 12-24: was not checked here (it held SOL-HYPE on the wrong loss reading)
    try: FF = json.load(open(os.path.join(HERE, 'live', 'fast_farm.json'))); FF.get('retired') or farm('fast farm', FF)
    except Exception: pass
    try:
        PB = json.load(open(os.path.join(HERE, 'live', 'chip_pairs.json'))); p_ = os.path.join(HERE, 'live', 'auto_pairs.json')
        if os.path.exists(p_): PB.update({k: B for k, B in json.load(open(p_)).items() if k.startswith('auto pairs')})
        p_ = os.path.join(HERE, 'live', 'combo.json')
        if os.path.exists(p_): PB['all in one'] = json.load(open(p_))
        p_ = os.path.join(HERE, 'live', 'combo_careful.json')
        if os.path.exists(p_): PB['all in one, careful'] = json.load(open(p_))
        p_ = os.path.join(HERE, 'live', 'combo_three.json')
        if os.path.exists(p_): PB['all in one, three parts'] = json.load(open(p_))
        p_ = os.path.join(HERE, 'live', 'combo_five.json')
        if os.path.exists(p_): PB['all in one, five parts'] = json.load(open(p_))
        p_ = os.path.join(HERE, 'live', 'weather.json')
        if os.path.exists(p_): PB['temperature markets'] = json.load(open(p_))
        p_ = os.path.join(HERE, 'live', 'weather_patient.json')
        if os.path.exists(p_): PB['temperature markets, patient'] = json.load(open(p_))
        p_ = os.path.join(HERE, 'live', 'weather_all.json')
        if os.path.exists(p_): PB['temperature markets, all prices'] = json.load(open(p_))
        for k, B in PB.items():
            if NOW - (B.get('last_t') or 0) > 2.5 * 3600: flag('MED', k, f"last hourly step {(NOW - (B.get('last_t') or 0)) / 3600:.1f}h ago")
            if B.get('stopped'): flag('MED', k, 'stopped at its loss limit')
    except FileNotFoundError: pass
    except Exception as x: flag('HIGH', 'chip pairs', f'state unreadable: {x}')
    try: farm('multi farm 5m', json.load(open(os.path.join(HERE, 'live', 'multi_farm.json'))))   # owner 12-22 idea 1
    except Exception: pass
    try:
        OA = json.load(open(os.path.join(HERE, 'live', 'op_attention.json'))); farm('operator attention 5m', OA)
        if OA.get('last_t') and NOW - OA['last_t'] > 1800: flag('HIGH', 'operator attention 5m', 'not updated for 30 min (live trader stopped?)')
        if st.get('lt_operator', {}).get('fast_att_owed', 0) > 1: flag('MED', 'operator', f"still owes ${st['lt_operator']['fast_att_owed']:.2f} to the 5-min attention farm")
    except FileNotFoundError: pass
    except Exception as e: flag('MED', 'operator attention 5m', f'cannot check: {e}')
    cb = st.get('carry_book') or {}
    if cb.get('last_t') and NOW - cb['last_t'] > 2.5 * 3600: flag('HIGH', 'carry book', 'not updated for 2.5h')


def news_rules():
    """Audit 12-08 16:48: news_hits was tightened at 15:40 without bumping NEWS_V, so a link saved under the old rules
    ('Memes Into Money' -> unrelated 'turning X into money' headlines) stayed buyable for 6h. news_rules.lock holds the
    rules' fingerprint (comments ignored) and the version; after a change: bump NEWS_V, then rewrite the lock
    (python3 audit.py --lock-news)."""
    try:
        import ast, hashlib
        src = open(os.path.join(HERE, 'live_paper.py')).read(); tree = ast.parse(src)
        # audit 12-19 13:48: news_hits calls _outcry_story (cycle 12:33) and the OUTCRY patterns; a change there changes the rules too
        # audit 12-19 16:48: and the COMPANY (lab 14:03) and CT_LINGO patterns it reads
        # audit 12-21 13:48: the CJK news checks (lab 08:03 cjk_news_hits, lab 11:03 cjk_name_hits) make 'news: ...' links too
        f = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ('news_hits', '_outcry_story', 'cjk_news_hits', 'cjk_name_hits')
             or isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') in ('OUTCRY', 'OUTCRY_HARM', 'OUTCRY_SPAM', 'COMPANY', 'CT_LINGO',
                                                                                  'CJK_SPAM', 'CJK_BOIL', 'CJK_BOILW', 'CJK_NAME_RX')]
        nv = next(n.value.value for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'NEWS_V')
        sha = hashlib.sha1(''.join(ast.dump(n) for n in f).encode()).hexdigest()[:16]
        if '--lock-news' in sys.argv:
            json.dump(dict(nv=nv, sha=sha), open(os.path.join(HERE, 'news_rules.lock'), 'w')); print(f'news rules locked: v{nv} {sha}'); return
        lk = json.load(open(os.path.join(HERE, 'news_rules.lock')))
        if sha != lk['sha'] and nv == lk['nv']:
            flag('MED', 'short', f"news_hits changed but NEWS_V is still {nv}: bump it (old sweep news links stay buyable for 6h), then python3 audit.py --lock-news")
        elif sha != lk['sha']:
            flag('MED', 'short', f"NEWS_V bumped to {nv}: run python3 audit.py --lock-news to record the new news rules")
    except Exception as e: flag('MED', 'short', f'cannot check the news rules version: {e}')


def sweep_links():
    """Audit 12-12 01:48: sweep links to a 'news: ...' topic must carry the news-rules version (nv); without it _sweep_ok drops them at
    the next sweep, so the coin leaves the trend watch 10 minutes after it was linked."""
    S = load('live/live_paper.json')
    if not S: return
    bad = [v.get('sym') for v in (S.get('sweep_matches') or {}).values() if str(v.get('topic', '')).startswith('news: ') and 'nv' not in v]
    if bad: flag('MED', 'short-term', f"{len(bad)} news sweep link(s) without a rule version (dropped at the next sweep): {', '.join(map(str, bad[:5]))}")


def finder_caches():
    """Audit 12-11 22:48: the trend finder's caches are written from several threads (runner sweep, scan, main loop). Saves are now
    atomic and merged; a cache that does not parse, or temp files left behind, means a writer broke (the next reader starts empty)."""
    import glob
    for f in ('live/narrative_cache.json', 'live/theme_links.json', 'live/coin_profiles.json'):
        p = os.path.join(HERE, f)
        if not os.path.exists(p): continue
        try: json.load(open(p))
        except Exception as e: flag('MED', f, f'finder cache does not parse ({e}): the next read starts from an empty cache')
    old = [x for x in glob.glob(os.path.join(HERE, 'live', '*.tmp')) if NOW - os.path.getmtime(x) > 600]
    if old: flag('MED', 'live/', f'{len(old)} cache temp file(s) older than 10 min (a writer died mid-save): {", ".join(os.path.basename(x) for x in old[:3])}')


def event_flood():
    """Audit 12-14 13:48: one repeated message (the lead watch's per-minute safety skips: 279 of 500) pushed every BUY / SELL / vault
    event out of the 500-event log within ~2.5 h. Flag when one kind of message (first 4 words) is over 40% of the last 3 hours' events (>= 100 of them)."""
    S = load('live/live_paper.json')
    if not S: return
    import collections
    import datetime as dt_
    def _t(e):                                         # 'MM-DD HH:MM' -> epoch (this year; a date after today is last year's)
        try:
            y = time.gmtime(NOW).tm_year; t = dt_.datetime.strptime(f'{y}-{e[:11]}', '%Y-%m-%d %H:%M').replace(tzinfo=dt_.timezone.utc).timestamp()
            return t - 365 * 86400 if t > NOW + 86400 else t
        except Exception: return 0
    ev = [e for e in (S.get('events') or [])[-500:] if NOW - _t(e) < 3 * 3600]   # only the last 3 h: old flood entries stay in the
    pat = collections.Counter(' '.join(re.sub(r'[-+]?\$?\d[\d.,]*%?', '#', e[12:]).split()[:4]) for e in ev)   # log for hours once fixed
    if pat and len(ev) >= 100:
        p_, n_ = pat.most_common(1)[0]
        if n_ > 0.4 * len(ev): flag('MED', 'short-term', f"event log flooded: {n_} of the {len(ev)} events of the last 3 h start '{p_}' (BUY / SELL history gets pushed out)")


def test_account():
    """Owner 12-14 test account (test_account.py): cash never negative, every copy still held by the main account, books add up."""
    try:
        import test_account as TA_
        for sev, msg in TA_.audit_flags(): flag(sev, 'test account', msg)
    except Exception as e: flag('MED', 'test account', f'check failed: {e}')


def big_files(root=HERE, limit=80e6):
    """Audit 01-02: live/shadow_results.jsonl grows about 6 MB a week; GitHub refuses a file over 100 MB, and then no push works at all."""
    for d in ('live', 'tracker_data'):
        for r, _, F in os.walk(os.path.join(root, d)):
            for f in F:
                n = os.path.getsize(os.path.join(r, f)) if os.path.exists(os.path.join(r, f)) else 0
                if n > limit: flag('MED', 'repository', f"{d}/{f} is {n / 1e6:.0f} MB; GitHub refuses pushes over 100 MB: move its old lines to a packed file")


if __name__ == '__main__':
    news_rules()
    if '--lock-news' in sys.argv: sys.exit(0)
    short_term(); long_term(); finder_caches(); sweep_links(); test_account(); event_flood(); big_files()
    order = {'HIGH': 0, 'MED': 1}
    for sev, book, msg in sorted(ISSUES, key=lambda x: order[x[0]]): print(f'{sev:4} [{book}] {msg}')
    print(f"{len(ISSUES)} issue(s), {sum(s == 'HIGH' for s, _, _ in ISSUES)} high" if ISSUES else 'no issues found')
    sys.exit(1 if any(s == 'HIGH' for s, _, _ in ISSUES) else 0)
