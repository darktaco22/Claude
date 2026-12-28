"""Fast attention farm (owner 12-02: aim for $50/day on the long-term side by tracking news efficiently).

The hourly operator (GitHub Action) enters a news spike an hour or more late, and spikes are short: BRK.Bx-SOL on the
Buffett story did ~$3.6M of trading at 23:00 and ~$0.2M by 03:00 (12-01/02). This paper book ($1,000) runs inside
live_paper.py every 5 minutes with the operator's attention rules (carry_variants.step, operator ATT_V): enter a
legitimate-business pool when its story is in the trend finder's topics or its trading spikes (last hour > 1.5x the 24h
pace), ranked by the current fee pace; SOL-paired pools get a SOL short; 3% bin range re-centred; 8% loss stop; leave
when trading fades. Idle cash earns lending. If it beats the hourly attention farm, the operator moves to this speed.
State: live/fast_farm.json. Paper only.
"""
import json, os, time
import carry_book as CB, carry_variants as CV, longterm_operator as LO

HERE = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(HERE, 'live', 'fast_farm.json')
EVERY, CAP, LEND = 300, 1000.0, 0.055


# owner 12-28 ("All of the 1, 2, 3s that you had earlier, go ahead and do"): the research twin is closed. -$192 since 12-02, up on 8 of 24
# days. The operator's 5-min farm (run_operator) and the multi-pool copy (run_multi) go on.
RETIRED = True


def retire(B, now):
    """Sell what is left once (exit costs paid, journal rows written) and freeze the book."""
    if B.get('retired'): return []
    for h in list(B['holds']):
        out = (h['lp'] + h.get('margin', 0)) * (1 - CB.POOL_COST - (2 * CB.TAKER if h.get('perp') or h.get('ssol') else 0))
        B['holds'].remove(h); B['cash'] += out; CV.record(B, 'fast farm', h, out, 'book retired (owner 12-28)', now)
    v = B['cash'] + (B.get('banked') or 0); day = time.strftime('%Y-%m-%d', time.gmtime(now))
    B['days'][day] = round(B['days'].get(day, 0) + v - B['val'], 4); B['val'] = v; B['retired'] = B['last_t'] = now
    json.dump(B, open(F, 'w'))
    return [f"[fast farm] research book retired at ${v:,.2f} (owner 12-28)"]


_IN = {}


def _inputs():
    """Pools, perps and the SOL price, fetched once per 5-min tick and shared by the three farms (cached 120 s), so the
    multi-pool copy (owner 12-22) adds no extra Meteora / Hyperliquid calls."""
    t = time.time()
    if _IN.get('t') and t - _IN['t'] < 120 and _IN.get('UC') and _IN.get('P') and _IN.get('sol'): return _IN['UC'], _IN['P'], _IN['sol']
    UC = CV.unhedged_candidates(); P = CB.perps(); sol = CV._sol()
    if UC and P and sol: _IN.update(t=t, UC=UC, P=P, sol=sol)
    return UC, P, sol


def load():
    try: return json.load(open(F))
    except Exception: return dict(start=int(time.time()), val=CAP, cash=CAP, holds=[], last_t=None, skip={}, days={}, log=[])


def run(topics):
    """topics: [{'topic','score'}] from the live trend finder. Returns event notes."""
    B = load(); now = int(time.time())
    if RETIRED: return retire(B, now)
    if B['last_t'] and now - B['last_t'] < EVERY: return []
    hours = (now - B['last_t']) / 3600 if B['last_t'] else 0
    hours = min(hours, 6)
    UC, P, sol = _inputs(); notes = []
    if not UC or not P or not sol: return []
    hot = lambda c: CV.topic_score(topics, LO.tok(c['name'])) > 0 or c['f4'] > 1.5 * c['f24'] or c.get('f1', 0) > 1.5 * c['f24']
    # trend lab 12-02: A/B vs the operator's 5-min farm (same rules), ranking a spike's first hour on that hour (spike_rank)
    CV.step('fast farm', dict(**LO.ATT_V, entry_ok=hot, spike_rank=True), B, now, hours, LEND, [], UC, P, sol, notes, topics, None)
    B['last_t'] = now
    B['log'] = (B['log'] + [dict(t=now, val=round(B['val'], 2), holds=[h['name'] for h in B['holds']])])[-2000:]
    json.dump(B, open(F, 'w'))
    return notes


def lines():
    B = load(); d = (time.time() - B['start']) / 86400
    out = [f"fast farm ${B['val']:,.2f} ({B['val'] - CAP:+.2f}{', %+.2f/day' % ((B['val'] - CAP) / d) if d >= 1 else ''}) in "
           + (', '.join(h['name'] for h in B['holds']) or 'lending')]
    return out + [f"  {k}: ${v:+.2f}" for k, v in sorted(B['days'].items())[-7:]]


# ---------- The operator's attention farm, every 5 minutes (owner 12-02: "Yes" to moving it into the live loop, after
# "whatever has the attention receives the volume"). The hourly operator (GitHub Action) gets into a news pool up to an
# hour late; this book IS the operator's attention farm from now on. It starts with 70% of the operator's value (its
# spike share); the operator's next hourly run takes that capital out of its own book once (lt_operator.fast_att) and
# from then on counts this book's value. Rules: the operator's (ATT_V: story or trading spike, SOL-paired pools get a
# SOL short, fade exit, profit give-back, 8% stop, learning gate), plus the lead-story preference and rotation into a
# clearly bigger story. The operator's profit-lock pause (derisk_until) is honoured. State: live/op_attention.json.
OPF = os.path.join(HERE, 'live', 'op_attention.json')
OP_SHARE = 0.7


def op_load():
    try: return json.load(open(OPF))
    except Exception: return None


def op_state():
    try: return json.load(open(os.path.join(HERE, 'tracker_data', 'state.json'))).get('lt_operator') or {}
    except Exception: return {}


def run_operator(topics):
    B = op_load(); now = int(time.time()); O = op_state()
    if B is None:
        if not O: return []
        cap = round(OP_SHARE * LO.value(O), 2)
        B = dict(start=now, capital=cap, val=cap, cash=cap, holds=[], last_t=None, skip={}, days={}, log=[], closed=[])
        json.dump(B, open(OPF, 'w'))
        return [f"[operator attention 5m] started with ${cap:,.2f} (70% of the operator's ${LO.value(O):,.2f}); the operator hands it over on its next hourly run"]
    if B['last_t'] and now - B['last_t'] < EVERY: return []
    hours = min((now - B['last_t']) / 3600, 6) if B['last_t'] else 0
    UC, P, sol = _inputs(); notes = []
    if not UC or not P or not sol: return []
    derisk = O.get('derisk_until', 0) > now
    try:   # lab 12-12 20:03: pool fee-pace history (this farm's view every 15 min, kept 7 days) so a rule for spikes that last
        # (JUP-SOL 20:07: f1 7,709 / f4 3,945 vs f24 1,386, 4x SOL-HYPE per $, the farm stayed: the 12-08 payback rule judges the 24h
        # pace) can be replayed before it trades. Measurement only.
        if now - B.get('pace_t', 0) >= 900:
            B['pace_t'] = now; PF = os.path.join(HERE, 'live', 'pool_paces.jsonl')
            row = dict(t=now, sol=round(sol, 3), held=[h['pool'] for h in B['holds']],
                       p=[[c['name'], c['pool'], round(c.get('tvl') or 0), round(c.get('f1') or 0), round(c.get('f4') or 0),
                           round(c.get('f24') or 0), round(c.get('f30') or 0)] for c in UC[:20]])
            old_ = [l for l in (open(PF).read().splitlines() if os.path.exists(PF) else []) if l.strip()]
            keep = [l for l in old_ if (json.loads(l).get('t') or 0) > now - 7 * 86400] + [json.dumps(row)]
            open(PF + '.tmp', 'w').write('\n'.join(keep) + '\n'); os.replace(PF + '.tmp', PF)
    except Exception: pass
    hot = lambda c: CV.topic_score(topics, LO.tok(c['name'])) > 0 or c['f4'] > 1.5 * c['f24'] or c.get('f1', 0) > 1.5 * c['f24']
    L = LO.lead_story(topics, UC, P); lead = L[2] if L else None
    for h in list(B['holds']):            # a clearly bigger story with a paying pool: rotate into it (operator rule)
        cur = next((c for c in UC if c['pool'] == h['pool']), None) or CV.held_cand(h, UC) or {}
        if lead and lead['pool'] != h['pool'] and lead.get('net_now', lead['net']) >= 5 * LEND \
                and lead.get('net_now', lead['net']) >= 0.5 * cur.get('net_now', cur.get('net', 0)) \
                and CV.topic_score(topics, LO.tok(h['name'])) * LO.TREND['beat'] < L[1] \
                and now - (h.get('since') or 0) >= LO.ATT_V.get('min_hold_h', 0) * 3600 \
                and min(lead.get('net_now', lead['net']), lead['net']) - cur.get('net', 0) > 0 \
                and (lead.get('net_now', lead['net']) - cur.get('net_now', cur.get('net', 0))) * LO.ATT_V.get('pay_h', 0) / 8760 \
                >= 2 * CB.POOL_COST + (2 * CB.TAKER if h.get('ssol') or lead.get('quote') == 'SOL' else 0):
            # audit 12-07 13:48: rotations skipped the pay_h payback rule: ZEC -> ANT 12:28, ANT -> NVDA 13:00 (32 min later),
            # NVDA -> ANT 13:17; ~$12.5 lost in 50 min on ~$0.6 of fees. A rotation must now pay back its cost within pay_h hours too.
            out = (h['lp'] + h.get('margin', 0)) * (1 - CB.POOL_COST - (2 * CB.TAKER if h.get('ssol') else 0))
            B['holds'].remove(h); B['cash'] += out; B['skip'][h['pool']] = now + 6 * 3600
            CV.record(B, 'operator attention 5m', h, out, f"rotated to '{L[0]}'", now, cur, topics)
            notes.append(f"[operator attention 5m] rotated out of {h['name']} into the bigger story '{L[0]}' ({lead['name']})")
    prefer = (lead['pool'] if lead and not B['holds'] and B['skip'].get(lead['pool'], 0) < now
              and lead.get('net_now', lead['net']) >= 3 * LEND else None)
    entry_ok = (lambda c: c['pool'] == prefer) if prefer else hot
    CV.step('operator attention 5m', dict(**LO.ATT_V, entry_ok=entry_ok, block=derisk), B, now, hours, LEND, [], UC, P, sol, notes, topics, None)
    B['last_t'] = now
    B['log'] = (B['log'] + [dict(t=now, val=round(B['val'], 2), holds=[h['name'] for h in B['holds']])])[-2000:]
    json.dump(B, open(OPF, 'w'))
    return notes


# ---------- Owner 12-22 ("Start idea 1"): the multi-pool book's rules at the 5-minute farm's speed, as a separate $1,000 paper
# copy beside the operator's 5-min farm (which stays as it is). Daily review 12-20: the hourly multi-pool book (carry_variants
# 'unhedged_multi': up to 4 pools, one per token, shares by fee pace, max 50% each, each sold on its own when its trading
# fades / the attention is gone, -10% stop, pays under 3x lending) was up 11 of 12 days (+$13/day) while the operator's 5-min
# farm, one pool at a time, was up 9 of 16. Same rules as the hourly book, checked every 5 min instead of every hour.
# Measurement only: if it beats the operator's 5-min farm on green days and $/day over two weeks, the farm takes its rules.
# State: live/multi_farm.json (committed with live/; the book ledger reads it). Paper only.
MF = os.path.join(HERE, 'live', 'multi_farm.json')


def multi_load():
    try: return json.load(open(MF))
    except Exception: return None


def run_multi(topics):
    B = multi_load(); now = int(time.time()); notes = []
    if B is None:
        B = dict(start=now, val=CAP, cash=CAP, holds=[], last_t=None, skip={}, days={}, log=[])
        notes.append(f"[multi farm 5m] started: ${CAP:,.0f} paper copy of the 5-min farm on the multi-pool book's rules (owner 12-22)")
    if B['last_t'] and now - B['last_t'] < EVERY: return notes
    hours = min((now - B['last_t']) / 3600, 6) if B['last_t'] else 0
    UC, P, sol = _inputs()
    if not UC or not P or not sol: return notes
    sol_c = max((c for c in UC if c['name'] in ('SOL-USDC', 'USDC-SOL')), key=lambda c: c['tvl'], default=None)
    CV.step('multi farm 5m', dict(CV.VARIANTS['unhedged_multi']), B, now, hours, LEND, [], UC, P, sol, notes, topics, sol_c)
    B['last_t'] = now
    B['log'] = (B['log'] + [dict(t=now, val=round(B['val'], 2), holds=[h['name'] for h in B['holds']])])[-2000:]
    open(MF + '.tmp', 'w').write(json.dumps(B)); os.replace(MF + '.tmp', MF)
    return notes
