"""Paper experiments next to the carry book (owner 12-02: "This is paper money. We can take risk to find what works
until we find it."). $1,000 each, run hourly by tracker.py, same pools and prices as carry_book.py:

  spread3      hedged like the carry book, but split over the 3 best pools (less dependent on one pool's fees).
  fast_switch  hedged best pool, switches at +15 points APR instead of +30, no safety exit.
  unhedged     the legitimate-business pool with the highest fees, NO hedge (price risk kept): includes tokenized
               stocks with no perp (BRK.Bx). Exit only at -10% since entry.
  trend_lp     unhedged, but only pools whose 4h fees run above their 24h average (attention still rising);
               leaves when the 4h rate falls under half the 24h rate.
Each holding: LP value x sqrt(token move x quote move) + real pool fees x our share; hedged ones short both halves on
Hyperliquid (real funding). Moving costs 0.15% pool + 0.045% perp.
"""
import re, os, json, math, time
import bunch
import copy
import carry_book as CB
HERE = os.path.dirname(os.path.abspath(__file__))

VARIANTS = {
    # audit 12-10 13:48: spread3 switched 33 times in 8.5 days; the new pools earned $19.70 more fees than the old ones would
    # have and the moves cost $43.55 (-$23.84). The carry book's own 12-05 churn guard now applies here too: a switch must repay
    # its 0.39% round trip within 2 days (pay_h 48: >= ~71 APR points better) and lead on two hourly checks running (confirm).
    'spread3': dict(hedged=True, n=3, switch=0.30, stop=0.005, pay_h=48, confirm=True),
    'fast_switch': dict(hedged=True, n=1, switch=0.15, stop=None, pay_h=48),   # 12-25: a switch must repay itself in 2 days here too (replay -2.06 -> -0.46 $/day)
    'unhedged': dict(hedged=False, n=1, switch=0.50, stop=0.10),
    'trend_lp': dict(hedged=False, n=1, switch=0.50, stop=0.10, rising=True),
    # owner 12-05: "Once the unhedged cashes out it can put it into something like operator on bearish days like today ...
    # if it cashes out by rule on days sol is not moving much it could use the next best gainer besides operator".
    # Owner 12-05 (refined): only the paper book that looks best that day (most gain over 24h), with a profit lock.
    # Twin of unhedged (cloned from it on 12-05, same rules) whose idle cash follows that book's hourly return instead
    # of lending (park_pick).
    'unhedged_park': dict(hedged=False, n=1, switch=0.50, stop=0.10, park=True),
    # owner 12-08: "Unhedged doesn't have to switch between a singular pool ... if multiple companies are getting attention,
    # multiple positions should be made with percentages of the wallet's net worth ... switching only when one of them becomes
    # a loser ... into an already active pool or a new one for whatever new is trending." Twin of unhedged (the control):
    # up to 4 pools, one per token, each paying >= 50% APR with trading not fading (4h >= 60% of the 24h pace); shares by fee
    # pace, max 50% each (the rest re-spread over the others, else lending). No voluntary switches: a pool leaves only on the
    # unhedged exits (-10% stop, attention gone / profit lock, pays under 3x lending, SOL-falling pause); its cash goes to a
    # new qualifying pool or tops up the held ones by the same shares.
    'unhedged_multi': dict(hedged=False, n=4, switch=99.0, stop=0.10, weighted=True, wcap=0.5,
                           entry_ok=lambda c: c['net'] >= 0.5 and c['f4'] >= FADE * c['f24']),
}


def shares(rates, cap):
    """Shares proportional to fee pace, none above cap; what a capped pool can't take goes to the others (water-filling).
    The total stays under 1 when every pool is capped (the rest earns lending)."""
    W, free = {}, {k: max(0.0, r) for k, r in rates.items()}
    left = 1.0
    while free:
        tot = sum(free.values())
        if tot <= 0: break
        over = {k for k, r in free.items() if r / tot * left > cap}
        if not over:
            W.update({k: r / tot * left for k, r in free.items()}); break
        for k in over: W[k] = cap; free.pop(k)
        left = 1.0 - sum(W.values())
        if left <= 1e-9: break
    return W
PARK_STOP = 0.01                  # parked cash leaves the book at -1% from where it parked
PARK_COST = 0.001                 # paper cost each time the parked cash moves to a different book


_LAST = {}


def UC_all():
    return _LAST.get('uc', [])


def unhedged_candidates():
    """Legitimate-business pools by fee rate, perp not required (xStocks 'NVDAx', 'BRK.Bx' count as stocks)."""
    U = CB.universe()
    d = CB._curl('https://dlmm.datapi.meteora.ag/pools?page=1&page_size=1000')
    out = []
    for r in (d.get('data', []) if isinstance(d, dict) else []):
        if r.get('is_blacklisted') or (r.get('tvl') or 0) < CB.MIN_TVL: continue
        x, y = r['token_x'].get('symbol', ''), r['token_y'].get('symbol', '')
        flip = x in CB.QUOTES and y not in CB.QUOTES
        tok, q = (y, x) if flip else (x, y)
        if q not in CB.QUOTES: continue
        base = CB.ALIAS.get(tok, tok)
        if not (base in U or tok.endswith('x') and tok[:-1].replace('.', '').isupper()): continue
        if base == 'SOL' and CB.QUOTES[q] == 'SOL': continue
        tvl = float(r['tvl']); f = r.get('fees') or {}
        f4, f24 = float(f.get('4h') or 0) * 6, float(f.get('24h') or 0)
        f1, f30 = float(f.get('1h') or 0) * 24, float(f.get('30m') or 0) * 48
        out.append(dict(pool=r['address'], name=r['name'], flip=flip, quote=CB.QUOTES[q], tvl=round(tvl), f1=f1, f30=f30,
                        fee_apr=min(f4, f24) * 365 / (tvl + CB.CAP), f4=f4, f24=f24, net=min(f4, f24) * 365 / (tvl + CB.CAP),
                        net_now=min(f1, f4) * 365 / (tvl + CB.CAP),
                        # trend lab 12-02 14:04: a spike's first hour (last hour > 1.5x the 24h pace) ranked on that hour
                        # instead of min(1h, 4h), which hid NVDA-USDC (Huang story, 1h 4.9x: 143% APR shown as 36%)
                        net_spike=(f1 if f1 > 1.5 * f24 else min(f1, f4)) * 365 / (tvl + CB.CAP)))
    out.sort(key=lambda c: -c['net'])
    _LAST['uc'] = out
    return out


def fee_rate_h(pl, hours):
    """Pool fees per hour over the window that matches the time since the last mark (was always the 4h average, which
    overstated fees in a fading pool and understated them in a spike)."""
    f = pl.get('fees') or {}
    for w, n in (('30m', 0.5), ('1h', 1), ('2h', 2), ('4h', 4), ('12h', 12), ('24h', 24)):
        if hours <= n * 1.25 and f.get(w) is not None: return float(f[w] or 0) / n
    return float(f.get('24h') or 0) / 24


def give_back(h, gain):
    """Profit lock on a holding: after reaching +3%, leave when half of the best gain is given back."""
    h['gain_peak'] = max(h.get('gain_peak', 0), gain)
    if h['gain_peak'] >= TAKE_AT and gain <= GIVE_BACK * h['gain_peak']: return f"locked profit {gain:+.1%} after a best of {h['gain_peak']:+.1%}"


ENTRY_F1 = 0.67   # audit 12-09 07:48: entry guard's last-hour cut (exit cut is 1/3); see fading(). Audit 12-10 10:48: 0.45 -> 0.67
# (the 'steady' line). The guard only acts when the last 4h are ALREADY under the exit's 60% line, so the exit then hangs on the
# noisy last-hour pace alone: both 5-min farms entered HYPE-USDC 10:39 at 1h 0.54x / 4h 0.41x and were sold on 'trading fading'
# 18 min later (-$4.44, the audit's guard-gap check). Pools with a busy 4h (ZEC-USDC 08:14: 1h 0.66x, 4h 1.16x) are unaffected.


def fading(c, f1_cut=1 / 3):
    """Owner 12-02: exit on fading TRADING, not fading news (BRK.Bx 12-01/02: hourly volume fell 18x in 4 hours while
    Buffett stayed the #1 news topic). Last hour under a third of the 24h pace, and the last 4h under 60% of it.
    Entries use f1_cut=ENTRY_F1 (audit 12-09 07:48): a guard on the exit's own line let both 5-min farms re-enter ANT-USDC at
    07:28 with the last hour at 0.34x and the last 4h at 0.23x of the 24h pace, one quiet hour from a fade exit. Entries at
    0.33-0.45x: 6 decisions, 5 fade exits, -$26.52; at 0.45-0.67x: 8 decisions, no fade exits, +$125.51."""
    return bool(c) and c['f24'] > 0 and c.get('f1', c['f4']) < c['f24'] * f1_cut and c['f4'] < FADE * c['f24']


def entry_slow(c):
    """Entry guard of the fade-exit books (attention farms). Self-audit 12-12 02:44 (fixed 02:46): the last hour under ENTRY_F1 (0.67x) of the 24h pace
    blocks the entry whatever the last 4h (before: only with the 4h already under the exit's 60% line). Both 5-min farms entered
    ZEC-USDC 12-12 01:39 at 1h 0.62x / 4h 0.78x and were sold on 'trading fading' 55 min later (-$4.27). Since the 12-09 guard:
    entries at 1h < 0.67x 6 decisions (3 entries x 2 twin books, ZEC x2, HYPE), 0 won, -$30.66; at >= 0.67x 8, 4 won, -$24.27."""
    return bool(c) and c['f24'] > 0 and (c.get('f1', c['f4']) < ENTRY_F1 * c['f24']
                                         or c.get('f30') is not None and c['f30'] < QUIET_F30 * c['f24']
                                         or c.get('f1') is not None and c['f4'] < FADE * c['f24'] and c['f1'] < SPIKE_F1 * c['f24'])


_PACES = [0.0, []]


def dead_hour(c, now, back=7200):
    """Audit 12-21 20:43: a pool whose last hour was dead (under the fade exit's 1/3 line of its 24h pace) in any 15-min pace snapshot of the
    last 2h (live/pool_paces.jsonl) trades in bursts: one burst lifts the 30 min, 1h and 4h paces over every entry_slow line and the fade
    exit sells it when the burst leaves the window. Both 5-min farms took NVDA-USDC on such a burst (research 20:03 at 1h 1.35x / 4h 1.01x /
    30 min 2.7x; the pool's last hour had been 0 from 18:16 to 19:24) and the research farm was sold 38 min later (-$2.38, no fees).
    7 days of decisions (pool_paces from 12-14): entries after a dead hour 8 (4 per book), 0 won, -$33.09, fees $0.95 (SPCX, JUP-SOL,
    SKHY x2, NVDA x2, MU, ANT-SOL); the other 12 won 5, -$22.58, fees $6.89. A pool with no snapshot (not in the top 20) is not judged."""
    if now - _PACES[0] > 300:
        rows = []
        try:
            for ln in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live', 'pool_paces.jsonl')):
                try: d = json.loads(ln)
                except Exception: continue
                if (d.get('t') or 0) > now - 6 * 3600: rows += [(d['t'], r[1], r[3], r[5]) for r in d.get('p') or [] if len(r) >= 6]
        except Exception: pass
        _PACES[0], _PACES[1] = now, rows
    return any(now - back <= t <= now and pool == c.get('pool') and f24 > 0 and f1 < f24 / 3 for t, pool, f1, f24 in _PACES[1])


SPIKE_F1 = 1.5    # 12-18 14:35: a pool whose last 4h are already under the fade exit's 60% line is one quiet hour from a fade exit unless
# its last hour is a fresh spike (>= 1.5x). The operator's 5-min farm took MU-USDC 13:07 at 1h 0.70x / 4h 0.58x and the day lock sold it
# 1.4h later (-$8.69, fees $0.12). 7 days of pace snapshots, candidates passing the other checks: 4h < 0.6x without a spike -> 25% faded
# within 2h, 32% within 4h (n=100, 17 pools, 5 days); 4h < 0.6x with a 1h spike -> 0% within 2h (n=7, kept open); 4h >= 0.6x -> 1.7%
# and 6.5% (n=2,165). The fade books' own entries of that kind: 5, -$35.46. Holds back 4.4% of candidate snapshots.
QUIET_F30 = 0.05   # audit 12-18 11:51: the fast farm entered ANT-USDC 11:05 on a 1h spike (1.54x the 24h pace) whose trades had already
# ended (last 30 min: $0), earned $0.00 and was sold on 'trading fading' 33 min later (-$2.53). 7 days of 15-min pace snapshots
# (live/pool_paces.jsonl, hot candidates passing the 1h guard): last 30 min under 0.05x the 24h pace -> 6 of 120 faded within the
# hour (5%); all others 2 of 1,847 (0.1%). The check only waits for trading to show again (a resumed spike enters 5-15 min later).


def held_cand(h, C, P=None):
    """A held pool that left the candidate list (12-02: BRK.Bx-SOL TVL $295k, just under the $300k entry floor) is judged
    on its own data, not treated as paying nothing. Hedged rows keep their perp fields from the holding."""
    pl = CB._pool(h['pool'])
    if not pl or not pl.get('tvl'): return None
    tvl = float(pl['tvl']); f = pl.get('fees') or {}
    f4, f24 = float(f.get('4h') or 0) * 6, float(f.get('24h') or 0)
    f1, f30 = float(f.get('1h') or 0) * 24, float(f.get('30m') or 0) * 48
    fee = min(f4, f24) * 365 / (tvl + CB.CAP); rest = 0.0
    if P and h.get('perp') in P and (not h.get('qperp') or h['qperp'] in P):   # 12-25: a hedged pool off the list also pays its swing loss (was fees only)
        hs = CB.hedge_side(h['perp'], h.get('qperp'), h['pool'], P); rest = hs[0] - hs[1] - 365 * CB.TAKER * 0.1 if hs else 0.0
    return dict(pool=h['pool'], name=h['name'], tvl=round(tvl), fee_apr=fee, f4=f4, f24=f24, f1=f1, f30=f30, net=fee + rest, net24=f24 * 365 / (tvl + CB.CAP) + rest,
                net_now=min(f1, f4) * 365 / (tvl + CB.CAP), off_list=True,   # fees decide stay vs leave
                net_spike=(f1 if f1 > 1.5 * f24 else min(f1, f4)) * 365 / (tvl + CB.CAP))


def _usd(pl, flip, quote, sol):
    """USD price of the pool's non-quote token and of its quote token."""
    p = float(pl['current_price']); p = 1 / p if flip and p else p
    q = sol if quote == 'SOL' else 1.0
    return p * q, q


SOL_DROP = 0.05   # owner OK 12-05: no new unhedged SOL-paired LP when SOL is down more than 5% in 24h (12-04: trend_lp -$37 on
                  # SPCX-SOL and SOL-HYPE as SOL fell). The original 'unhedged' keeps its clean data (owner 12-04).
SOL_BAND = 0.01   # cycle 12-11 03:33: new SOL-paired entries need SOL above -4% (exits stay at -5%). One hourly reading on a still-forming
                  # candle decides both: 12-11 02:00 SOL -5.1% forced trend_lp (-$11.28) and unhedged_multi (-$2.40) out of SOL-HYPE an hour
                  # after entering it, and at 03:23 (about -4.9%) unhedged_multi went straight into HYPE-SOL again
_SOL24 = {}


def sol_24h():
    """SOL's 24h change from Hyperliquid hourly candles (cached per hour); None if unavailable."""
    h = int(time.time()) // 3600
    if h not in _SOL24:
        end = int(time.time() * 1000)
        d = CB._curl('https://api.hyperliquid.xyz/info', {"type": "candleSnapshot", "req": {"coin": "SOL", "interval": "1h",
                                                          "startTime": end - 26 * 3600 * 1000, "endTime": end}})
        try: _SOL24.clear(); _SOL24[h] = float(d[-1]['c']) / float(d[-25]['c']) - 1
        except Exception: return None
    return _SOL24[h]


def sol_paired(c):
    return c.get('quote') == 'SOL' or 'SOL' in c['name'].split('-')


def _sol():
    import attention_lp; s = CB._pool(attention_lp.SOL_POOL)
    return float(s['current_price']) if s and s.get('current_price') else None


TOPIC_WORDS = {'BRK.Bx': ('buffett', 'berkshire'), 'BRK': ('buffett', 'berkshire'), 'ANT': ('anthropic', 'claude'), 'SPCX': ('spacex', 'elon', 'musk'),
               'NVDA': ('nvidia', 'huang', 'jensen'), 'TSLA': ('tesla', 'elon', 'musk')}
TAKE_AT, GIVE_BACK, FADE = 0.03, 0.5, 0.6


def words_for(sym):
    """Story words for a token or perp: its own name, the owner's TOPIC_WORDS, and the company/chain names that
    news_short maps to the same ticker (nvidia/huang -> NVDA, solana -> SOL). xStocks drop the trailing x (NVDAx)."""
    import news_short as NS
    base = sym.split(':')[-1]; base = base[:-1] if base.endswith('x') and len(base) > 3 else base
    w = set(TOPIC_WORDS.get(sym, ())) | set(TOPIC_WORDS.get(base, ())) | {base.lower()}
    w |= {k for k, v in list(NS.STOCKS.items()) + list(NS.CRYPTO.items()) if v == base}
    return tuple(x for x in w if len(x) >= 2)


def topic_score(topics, sym):
    """Trend-finder score of the story behind a token (0 = not in today's topics)."""
    words = words_for(sym)
    if not words: return 0
    pat = re.compile(r'(?<![a-z0-9])(' + '|'.join(re.escape(w) for w in words) + r')(?![a-z0-9])')   # whole words: MU must not match 'museum'
    return max([t.get('score', 0) for t in topics or [] if pat.search(t.get('topic', '').lower())] or [0])


def attention_exit(h, c, sol_c, topics, gain):
    """Owner 12-02 (Berkshire on the Buffett news): pull out once enough profit is made and the attention is gone.
    Enough profit: +3% on the holding. Attention gone: the story's trend score under half its peak since entry (or out of
    today's topics) AND the pool's last-4h trading under 60% of its 24h pace; for SOL pairs SOL's own pool fading counts too.
    Also locks profit: after reaching +3%, leave if half of the best gain is given back."""
    tok = h['name'].replace('-SOL', '').replace('-USDC', '').replace('SOL-', '').replace('USDC-', '')
    sc = topic_score(topics, tok); h['topic_peak'] = max(h.get('topic_peak', 0), sc); h['gain_peak'] = max(h.get('gain_peak', 0), gain)
    pool_fading = bool(c) and c['f4'] < FADE * c['f24']
    sol_fading = h.get('quote') == 'SOL' and bool(sol_c) and sol_c['f4'] < FADE * sol_c['f24']
    story_gone = sc < 0.5 * h['topic_peak'] or sc == 0
    h['attention'] = dict(topic=sc, topic_peak=h['topic_peak'], pool_4h_vs_24h=round(c['f4'] / c['f24'], 2) if c and c['f24'] else None,
                          sol_4h_vs_24h=round(sol_c['f4'] / sol_c['f24'], 2) if sol_c and sol_c['f24'] else None)
    if gain >= TAKE_AT and story_gone and (pool_fading or sol_fading):
        return f"took profit {gain:+.1%}: attention gone (story score {sc:.0f} vs peak {h['topic_peak']:.0f}, trading {'fading' if pool_fading else 'SOL fading'})"
    if h['gain_peak'] >= TAKE_AT and gain <= GIVE_BACK * h['gain_peak']:
        return f"locked profit {gain:+.1%} after a best of {h['gain_peak']:+.1%}"
    return None



def features(c, topics, now):
    """The conditions a decision was made under, so the journal can learn which conditions pay (owner 12-02: "learn from
    the data you are accumulating"). stage: where the pool's trading was vs its 24h pace (spike / steady / fading)."""
    if not c: return {}
    r = c.get('f1', c.get('f4', 0)) / max(c.get('f24', 0), 1e-9)
    return dict(stage='spike' if r >= 1.5 else 'fading' if r < 0.67 else 'steady', pace=round(r, 2),
                pace4=round(c.get('f4', 0) / max(c.get('f24', 0), 1e-9), 2),   # audit 12-09 07:48: the fade rule's 4h side
                story=topic_score(topics, c['name'].split('-')[0] if c['name'].split('-')[0] not in CB.QUOTES else c['name'].split('-')[-1]),
                quote=c.get('quote'), net_now=round(c.get('net_now', c.get('net', 0)), 3), hour=time.gmtime(now).tm_hour)


def lessons():
    """tracker_data/lessons.json, written by decisions.py from every closed decision (all books, so the experiments
    teach the operator)."""
    try: return json.load(open(os.path.join(HERE, 'tracker_data', 'lessons.json')))
    except Exception: return {}


def vehicle_for(name, V):
    """Per token: the vehicle that has done better on this token's pools (owner 12-02: switch decisions 'in the same
    token if need be'). Only once both vehicles have >= 3 closed decisions on it; else the book's default."""
    L = lessons().get('vehicle', {}).get(name.split('-')[0])
    return L['best'] if L and L.get('ready') else None


def lesson_ok(c, topics, now):
    """False when the conditions of this entry (stage x story) have lost money with enough evidence: >= 6 closed
    decisions over >= 2 pools and >= 2 days, average < 0 and under 40% won. Never blocks on thin data."""
    f = features(c, topics, now); k = f"{f.get('stage')}|{'story' if f.get('story') else 'no story'}"
    L = lessons().get('buckets', {}).get(k)
    return not (L and L.get('verdict') == 'avoid')


def _tok(name):
    """The pool's non-quote token: 'ANT-USDC' and 'ANT-SOL' -> 'ANT'; 'SOL-HYPE' -> 'HYPE'."""
    a, b = (name.split('-', 1) + [''])[:2]
    return b if a in CB.QUOTES else a


def record(B, name, h, cash_out, why, now, c=None, topics=None):
    """Decision journal (owner 12-02: "note our most profitable decisions every day"): one row per closed holding,
    with the conditions at entry (feat) and at exit (feat_out)."""
    paid = h.get('paid', h['entry'])
    veh = 'LP + hedge' if h.get('perp') else 'LP + SOL short' if h.get('ssol') else 'LP (unhedged)'
    gain = cash_out - paid
    if B.get('bank_on') and gain > 0:                 # owner 12-02: "take the 10 we made and put it away" (lending, not redeployed)
        B['cash'] -= gain; B['banked'] = B.get('banked', 0) + gain
    if B.get('dip_on') and gain > 0 and h.get('px') and not why.startswith('switched'):   # "wait for a drop and re-open the LP"
        B.setdefault('reentry', {})[_tok(h['name'])] = dict(px=h['px'], t=now, name=h['name'])   # per TOKEN: every ANT pool waits
    B['closed'] = (B.get('closed', []) + [dict(book=name, what=f"{h['name']} {veh}", pool=h.get('pool'), token=h['name'].split('-')[0],
                                               veh=veh, since=h.get('since'), t=now, paid=round(paid, 2),
                                               out=round(cash_out, 2), pnl=round(cash_out - paid, 2), fees=round(h.get('fees', 0), 2),
                                               why=why, exp=h.get('exp'), feat=h.get('feat', {}),
                                               feat_out=features(c, topics, now) if c else {})])[-300:]

def step(name, V, B, now, hours, lend_apy, HC, UC, P, sol, notes, topics=None, sol_c=None):
    # the value NOW, not the last stored mark: cash moved in or out between steps (operator sweeping idle cash into its
    # hedged farm, zone trades taking it back) is not a day gain or loss. 12-03: a sweep counted as +$169 'today', so the
    # day lock fired once the zone trades took cash back, sold the farm (costs) and kept it out all day.
    v0 = B['cash'] + B.get('banked', 0) + sum(h['lp'] + h.get('margin', 0) for h in B['holds'])
    # mark holdings
    for h in list(B['holds']):
        if not hours: break
        pl = CB._pool(h['pool'])
        if not pl or not pl.get('tvl'): continue
        if V['hedged']:
            if h['perp'] not in P or (h['qperp'] and h['qperp'] not in P): continue
            px, pq = P[h['perp']]['px'], (P[h['qperp']]['px'] if h['qperp'] else 1.0)
        else:
            if h['quote'] == 'SOL' and not sol: continue
            px, pq = _usd(pl, h['flip'], h['quote'], sol)
        lp = h['lp'] * math.sqrt(px / h['px'] * pq / h['pq'])
        fees = fee_rate_h(pl, hours) * hours * lp / (float(pl['tvl']) + lp)
        h['fees'] += fees; h['lp'] = lp + fees
        x = h['lp'] * bunch.frac(h, h['pool'], px / pq if pq else 0, now)   # owner 12-23 research: the real price-swing loss of bunched money
        h['lp'] -= x; h['swing'] = h.get('swing', 0) + x
        if V['hedged']:
            fund = h['sx'] * px * P[h['perp']]['funding_h'] * hours + (h['sq'] * pq * P[h['qperp']]['funding_h'] * hours if h['qperp'] else 0)
            h['margin'] += -h['sx'] * (px - h['px']) - h['sq'] * (pq - h['pq']) + fund
            if now - h['resized'] >= 86400:
                nx, nq = h['lp'] / 2 / px, (h['lp'] / 2 / pq if h['qperp'] else 0)
                h['margin'] -= (abs(nx - h['sx']) * px + abs(nq - h['sq']) * pq) * CB.TAKER; h.update(sx=nx, sq=nq, resized=now)
        h.update(px=px, pq=pq)
        if h.get('ssol') and sol:                     # SOL leg hedged with a SOL short (owner 12-02: price risk here is SOL)
            h['margin'] += -h['ssol'] * (sol - h['sol0']) + h['ssol'] * sol * P.get('SOL', {}).get('funding_h', 0) * hours; h['sol0'] = sol
            if now - h.get('resized', now) >= 86400:
                n = h['lp'] / 2 / sol; h['margin'] -= abs(n - h['ssol']) * sol * CB.TAKER; h.update(ssol=n, resized=now)
        if V.get('range') and not V['hedged']:          # DLMM range of k bins: out of range earns nothing, so re-centre
            bs = float((pl.get('pool_config') or {}).get('bin_step') or 0) / 1e4
            if bs > 0:
                k = max(1, round(V['range'] / bs)); r = px / pq
                h.setdefault('center', r); h['bins'] = k; h['bin_step'] = bs
                if not h['center'] / (1 + bs) ** k <= r <= h['center'] * (1 + bs) ** k:
                    h['lp'] *= 1 - CB.POOL_COST; h['center'] = r; h['recentres'] = h.get('recentres', 0) + 1
                    notes.append(f"[carry {name}] {h['name']} left its {k}-bin range ({bs:.2%} bins): re-centred on the new price")
    pr = B.pop('_park_ret', None)
    if pr is not None: B['cash'] *= 1 + pr                # parked cash followed another book this hour (owner 12-05)
    if hours: B['cash'] *= (1 + (0 if pr is not None else lend_apy) / 8760) ** hours; B['banked'] = B.get('banked', 0) * (1 + lend_apy / 8760) ** hours
    B['bank_on'] = bool(V.get('bank')); B['dip_on'] = V.get('dip_reentry')
    val = lambda: B['cash'] + B.get('banked', 0) + sum(h['lp'] + h.get('margin', 0) for h in B['holds'])
    B['val'] = val()
    # exits
    C = HC if V['hedged'] else UC
    by = {c['pool']: c for c in C}
    for h in B['holds']:                 # held pools off the list are scored on their own data (switches and exits alike)
        if h['pool'] not in by:
            hc = held_cand(h, C, P if V['hedged'] else None)
            if hc: by[h['pool']] = hc
    # owner 12-06 approved: pause the unhedged experiments while SOL is falling (> 5% down in 24h): leave SOL-paired pools and
    # take no new entries; the original 'unhedged' stays the untouched control (owner 12-04)
    sol_pause = not V['hedged'] and name in VARIANTS and name != 'unhedged' and (sol_24h() or 0) < -SOL_DROP
    for h in list(B['holds']):
        hv = h['lp'] + h.get('margin', 0); c = by.get(h['pool'])
        why = None; ban = 3 * 3600                    # a weak hour only pauses a pool; stops and take-profits pause it a day
        h['missing'] = 0 if c else h.get('missing', 0) + (1 if hours else 0)
        if V['stop'] and hv - h['entry'] < -V['stop'] * h['entry']: why = f"down {1 - hv / h['entry']:.1%} since entry"; ban = 86400
        elif sol_pause and sol_paired(h) and not h.get('ssol'): why = f"SOL {sol_24h():+.1%} in 24h: unhedged SOL pools paused"
        elif V.get('fade') and fading(c):
            why = f"trading fading (last hour {c.get('f1', 0) / max(c['f24'], 1e-9):.0%} of the 24h pace)"; ban = 6 * 3600
        elif V.get('fade') and (why := give_back(h, hv / h['entry'] - 1)): ban = 6 * 3600
        elif not V['hedged'] and not V.get('fade') and (why := attention_exit(h, c, sol_c, topics, hv / h['entry'] - 1)): ban = 86400
        elif not c:                                   # pool missing from one data pull (API hiccup): hold up to 3 hours
            if h['missing'] >= 3: why = 'no pool data for 3 hours'
        elif V.get('rising') and c['f4'] < 0.5 * c['f24']: why = 'fees fading (4h rate under half the 24h rate)'
        elif V['hedged']:                             # 12-25: in at entry_bar, out only when the whole day's pace pays less than lending (replay in RESEARCH)
            if c.get('net24', c['net']) < lend_apy: why = 'pays under lending on its 24h pace'
        elif c['net'] < 3 * lend_apy: why = 'pays under 3x lending'
        if why:
            out = hv * (1 - CB.POOL_COST - (2 * CB.TAKER if V['hedged'] or h.get('ssol') else 0))
            B['holds'].remove(h); B['cash'] += out; record(B, name, h, out, why, now, c, topics)
            B['skip'][h['pool']] = now + ban; notes.append(f"[carry {name}] left {h['name']}: {why}")
    # entries: fill up to n holdings with the best pools not held
    dk = time.strftime('%Y-%m-%d', time.gmtime(now - 3600)); dpk = (B.get('day_peak') or {}).get(dk, 0)
    # audit 12-06: count the entry/switch costs too (01:37 the fast farm switched JUP-SOL -> NVDA-USDC with the day at +$3.5,
    # the costs took it to +$1.26 < half the $5.11 peak and the lock sold NVDA the same step, -$2.95)
    ecost = (B.get('cash', 0) + sum(h['lp'] + h.get('margin', 0) for h in B['holds'])) * 2 * (CB.POOL_COST + CB.TAKER)
    locked = V.get('day_lock', True) and dpk >= 5 and (B.get('days') or {}).get(dk, 0) - ecost < 0.5 * dpk   # the day lock would fire at once:
    # no entry (12-02 22:03: the fast farm re-entered PUMP-SOL after the 1h pause and the lock sold it the same step, costs twice)
    sol_dn = not V['hedged'] and name != 'unhedged' and (sol_24h() or 0) < -(SOL_DROP - SOL_BAND)
    key = 'net_spike' if V.get('spike_rank') else 'net_now' if V.get('rank_now') else 'net'
    if V.get('rank_now'): C = sorted(C, key=lambda c: -c.get(key, c['net']))
    # audit 12-20 08:08: the books ranked on the spike hour / last hour (key net_spike / net_now) entered pools whose own net
    # (min of the 4h and 24h pace) was already under the 'pays under 3x lending' exit line: the research farm went into JUP-SOL
    # at 08:02 on a 1.97x spike hour (28% shown, net 14.2%) and the exit sold it at the next check, 6 min later (-$3.24, no fees).
    # Such an entry can only pay the round trip, so a pool must also clear the exit line on its own net.
    bar = CB.entry_bar(lend_apy) if V['hedged'] else 3 * lend_apy
    pick = [c for c in C if c.get(key, c['net']) >= bar and c['net'] >= bar and B['skip'].get(c['pool'], 0) < now and (not V.get('rising') or c['f4'] > c['f24'])
            and (not V.get('entry_ok') or V['entry_ok'](c)) and (not V.get('learn') or lesson_ok(c, topics, now))
            and not (V.get('fade') and (entry_slow(c) or dead_hour(c, now)))   # cycle 12-09 06:33 / audit 07:48: no entry at or near the fade-exit line; audit 12-21 20:43: nor after a dead hour
            and not (sol_dn and sol_paired(c))] \
        if not V.get('block') and not locked and not sol_pause and B.get('block_until', 0) < now and (B['cash'] >= 10 or B['holds']) else []
    RE = B.get('reentry') or {}
    for k in [k for k, r in RE.items() if now - r['t'] > 12 * 3600]: del RE[k]   # no dip within 12h: normal rules again
    if RE and V.get('dip_reentry'):
        keep = []
        for c in pick:
            r = RE.get(_tok(c['name']))
            if not r: keep.append(c); continue
            pl = CB._pool(c['pool'])
            if not pl or (c['quote'] == 'SOL' and not sol): continue
            px = _usd(pl, c['flip'], c['quote'], sol)[0]
            if px <= r['px'] * (1 - V['dip_reentry']):
                notes.append(f"[carry {name}] {c['name']} dipped {px / r['px'] - 1:.1%} below our profit-taking exit: re-opening the LP")
                del RE[_tok(c['name'])]; keep.append(c)
        pick = keep
    held = {h['pool'] for h in B['holds']}
    worst = min(B['holds'], key=lambda h: by.get(h['pool'], {}).get('net', -9), default=None)
    rate_of = lambda pool: max(0.0, (by.get(pool) or {}).get(key, (by.get(pool) or {}).get('net', 0)) or 0)
    if V.get('weighted'):                             # unhedged_multi: one pool per token, shares by fee pace (owner 12-08)
        toks = {_tok(h['name']) for h in B['holds']}; new = []
        for c in pick:
            if c['pool'] in held or _tok(c['name']) in toks or len(B['holds']) + len(new) >= V['n']: continue
            new.append(c); toks.add(_tok(c['name']))
        pick = new
        W = shares({**{h['pool']: rate_of(h['pool']) for h in B['holds']}, **{c['pool']: max(0.0, c.get(key, c['net'])) for c in new}}, V['wcap'])
        tv0 = val()
    want = None                                       # confirm: the pool that would replace a held one this check
    for c in pick:
        if c['pool'] in held: continue
        if len(B['holds']) >= V['n']:
            cur_k = by.get(worst['pool'], {}).get(key, -9)
            # a switch must beat the held pool by the switch margin AND by 30% (12-02: at 1,000s of % APR, +50 points is hour-to-hour
            # noise; the twin flipped between the two ANT-USDC pools 3 times in an hour at ~$1.5 a switch)
            if not worst or c.get(key, c['net']) - cur_k < V['switch'] or (cur_k > 0 and c.get(key, c['net']) < 1.3 * cur_k): break
            # audit 12-07 10:48: the 5-min attention farm switched 7 times by 08:22 (held 11-73 min each), earning $0.83 in fees and
            # paying ~$2 a switch: -$20.41. A switch must also pay back its own round-trip cost from the extra fee pace within pay_h hours.
            sw_cost = 2 * CB.POOL_COST + (2 * CB.TAKER if V['hedged'] or worst.get('ssol') or c.get('quote') == 'SOL' else 0)
            if V.get('pay_h') and (c.get(key, c['net']) - cur_k) * V['pay_h'] / 8760 < sw_cost: break
            # owner 12-08 (approved: stop the farm churn): 12-07 the fast farm switched 7 times in 11 h (held 20 min - 3 h), -$48.81 on
            # $2.35 of fees: spike-hour paces never lasted. A voluntary switch now needs the held pool kept >= min_hold_h, and the payback
            # is also judged on the new pool's 24h pace. Stops, fades and profit locks still exit at once.
            if V.get('min_hold_h') and now - (worst.get('since') or 0) < V['min_hold_h'] * 3600: break
            if V.get('pay_h') and (min(c.get(key, c['net']), c['net']) - min(cur_k, by.get(worst['pool'], {}).get('net', cur_k))) * V['pay_h'] / 8760 < sw_cost: break
            if V.get('confirm'):                  # carry book rule (12-05 churn): the same leader on two hourly checks running
                want = c['pool']
                if B.get('sw_lead') != c['pool']: break
                want = None
            hv = worst['lp'] + worst.get('margin', 0); B['holds'].remove(worst)
            out = hv * (1 - CB.POOL_COST - (2 * CB.TAKER if V['hedged'] or worst.get('ssol') else 0))
            B['cash'] += out; record(B, name, worst, out, f"switched to {c['name']}", now, by.get(worst['pool']), topics)
            notes.append(f"[carry {name}] switched out of {worst['name']}"); worst = None
        if V.get('day_lock', True):          # 12-03: a switch (or an exit above) can push the day under half its best; the lock
            dn = (B.get('days') or {}).get(dk, 0) + val() - v0      # below would then sell the new pool in the same step and the
            # audit 12-06 01:48: count the entry and the lock's exit cost too (NVDA-USDC entered at day +$2.6 vs best $5.11,
            # the entry cost took it under half and the lock sold it at once, -$2.95)
            dn -= B['cash'] / max(1, V['n'] - len(B['holds'])) * (2 * CB.POOL_COST + 3 * CB.TAKER)
            if max(dpk, dn) >= 5 and dn < 0.5 * max(dpk, dn): break  # costs are paid twice (trend_lp SOL-HYPE -2.99 at 06:00)
        usd = min(B['cash'], W.get(c['pool'], 0) * tv0) if V.get('weighted') else B['cash'] / (V['n'] - len(B['holds']))
        if usd < 10: break
        v = usd * (1 - CB.POOL_COST - (CB.TAKER if V['hedged'] else 0)); B['cash'] -= usd
        if V['hedged']:
            px, pq = P[c['perp']]['px'], (P[c['qperp']]['px'] if c['qperp'] else 1.0); lp = v * 0.8
            h = dict(pool=c['pool'], name=c['name'], perp=c['perp'], qperp=c['qperp'], lp=lp, margin=v - lp, px=px, pq=pq,
                     sx=lp / 2 / px, sq=(lp / 2 / pq if c['qperp'] else 0), resized=now)
        else:
            pl = CB._pool(c['pool'])
            if not pl or (c['quote'] == 'SOL' and not sol): B['cash'] += usd; continue
            px, pq = _usd(pl, c['flip'], c['quote'], sol); h = dict(pool=c['pool'], name=c['name'], flip=c['flip'], quote=c['quote'], lp=v, px=px, pq=pq)
            if V.get('sol_hedge') and c['quote'] == 'SOL' and 'SOL' in P and vehicle_for(c['name'], V) != 'LP (unhedged)':
                lp = v * 0.9; h.update(lp=lp, margin=v - lp, ssol=lp / 2 / sol, sol0=sol, resized=now); h['margin'] -= lp / 2 * CB.TAKER
        h.update(entry=v, paid=usd, fees=0.0, since=now, exp=c['net'], feat=features(c, topics, now)); B['holds'].append(h); held.add(c['pool'])
        notes.append(f"[carry {name}] into {c['name']}{' LP + hedge' if V['hedged'] else ' LP + SOL short' if h.get('ssol') else ' LP (unhedged)'}: "
                     f"{c.get(key, c['net']):.0%} APR expected")
        if len(B['holds']) >= V['n']: break
    if V.get('confirm'): B['sw_lead'] = want
    gate = not V.get('block') and not locked and not sol_pause and B.get('block_until', 0) < now
    if V.get('weighted') and B['holds'] and gate and B['cash'] >= max(20, 0.05 * val()):
        # cash from a loser's exit (or a cap) tops up the held pools toward their shares; no top-up while the day lock or a pause is on
        tv = val(); Wh = shares({h['pool']: rate_of(h['pool']) for h in B['holds']}, V['wcap'])
        room = {h['pool']: max(0.0, Wh.get(h['pool'], 0) * tv - (h['lp'] + h.get('margin', 0))) for h in B['holds']}
        tot = min(B['cash'], sum(room.values()))
        if tot >= max(20, 0.05 * tv):
            sc = tot / sum(room.values()); added = []
            for h in B['holds']:
                a = room[h['pool']] * sc
                if a < 1: continue
                v = a * (1 - CB.POOL_COST); B['cash'] -= a; h['lp'] += v; h['entry'] += v; h['paid'] = h.get('paid', h['entry'] - v) + a
                added.append(f"{h['name']} ${a:.0f}")
            if added: notes.append(f"[carry {name}] topped up toward the shares: {', '.join(added)}")
    elif not V.get('weighted') and B['holds'] and len(B['holds']) >= V['n'] and B['cash'] >= 20 and not V.get('block'):   # slots full: add spare cash to the holdings
        cost = CB.POOL_COST + (CB.TAKER if V['hedged'] else 0); add = B['cash'] / len(B['holds']); B['cash'] = 0.0
        for h in B['holds']:
            v = add * (1 - cost); h['entry'] += v; h['paid'] = h.get('paid', h['entry'] - v) + add
            if V['hedged']:
                h['lp'] += v * 0.8; h['margin'] += v * 0.2; h['sx'] += v * 0.4 / h['px']; h['sq'] += (v * 0.4 / h['pq'] if h['qperp'] else 0)
            else: h['lp'] += v
        notes.append(f"[carry {name}] added ${add * len(B['holds']):.0f} of spare cash to {', '.join(h['name'] for h in B['holds'])}")
    B['val'] = val()
    day = time.strftime('%Y-%m-%d', time.gmtime(now - 3600))
    B['days'][day] = round(B['days'].get(day, 0) + B['val'] - v0, 4)
    # daily profit lock (owner 12-02: "we've made good money off it today, I just don't want to lose it"): once a book is up
    # >= $5 on the day it keeps at least half of its best gain that day; below that it exits to cash, records the decision
    # and pauses new entries for an hour. (12-02: the 5-min farm reached +$19.67 on the ANT spike, then gave it all back.)
    pk = max((B.get('day_peak') or {}).get(day, 0), B['days'][day]); B['day_peak'] = {day: pk}
    if V.get('day_lock', True) and pk >= 5 and B['days'][day] < 0.5 * pk and B['holds']:
        v1 = B['val']
        for h in list(B['holds']):
            hv = h['lp'] + h.get('margin', 0); out = hv * (1 - CB.POOL_COST - (2 * CB.TAKER if V['hedged'] or h.get('ssol') else 0))
            B['holds'].remove(h); B['cash'] += out; record(B, name, h, out, f"day profit lock (day +${B['days'][day]:.2f} vs best +${pk:.2f})", now)
        B['block_until'] = now + 3600; B['val'] = val(); B['days'][day] = round(B['days'][day] + B['val'] - v1, 4)
        notes.append(f"[carry {name}] day profit lock: up ${B['days'][day]:.2f} today vs a best of ${pk:.2f}; sold to cash, new entries paused 1h")


def run(state, lend_apy):
    S = state.setdefault('carry_variants', {}); notes = []
    now = int(time.time()) // 3600 * 3600
    HC, P = CB.candidates(lend_apy); UC = unhedged_candidates(); sol = _sol()
    if not P or not UC or not sol:   # cycle 12-19 09:33: no decisions on missing data (as fast_farm); the next good hour catches up
        notes.append('[carry variants] pool or hedge prices unavailable (feed down): no change this hour'); return notes
    topics = state.get('last_topics') or []
    sol_c = max((c for c in UC_all() if c['name'] in ('SOL-USDC', 'USDC-SOL')), key=lambda c: c['tvl'], default=None)
    if 'unhedged_park' not in S and 'unhedged' in S:     # start as an exact copy of unhedged so the two compare from here on
        S['unhedged_park'] = dict(copy.deepcopy(S['unhedged']), cloned=S['unhedged'].get('last_t'), cloned_val=S['unhedged'].get('val'))
    for name, V in VARIANTS.items():
        B = S.setdefault(name, dict(start=now, val=CB.CAP, cash=CB.CAP, holds=[], last_t=None, skip={}, days={}))
        if B['last_t'] == now: continue
        if V.get('park'):
            try: park_ret(state, B, now, sol, notes, name)
            except Exception as e: notes.append(f'[carry {name}] park error: {e}')
        hours = min(6, (now - B['last_t']) // 3600) if B['last_t'] else 0
        try: step(name, V, B, now, hours, lend_apy, HC, UC, P, sol, notes, topics, sol_c)
        except Exception as e: notes.append(f'[carry {name}] error: {e}')
        B['last_t'] = now
        if V.get('park'):
            try: park_pick(state, B, now, sol, notes, name)
            except Exception as e: notes.append(f'[carry {name}] park error: {e}')
    return notes


def park_vals(state):
    """Current value of every paper book the parked cash may follow (owner 12-05: compare all the paper books)."""
    import longterm_operator as LO
    v = {}
    try: v['operator'] = LO.value(state['lt_operator'])
    except Exception: pass
    if (state.get('carry_book') or {}).get('val'): v['carry book'] = state['carry_book']['val']
    if (state.get('allocator') or {}).get('val'): v['allocator'] = state['allocator']['val']
    for n, B in (state.get('carry_variants') or {}).items():
        if n not in ('unhedged', 'unhedged_park') and B.get('val'): v[n] = B['val']
    return v


def park_ret(state, B, now, sol, notes, name):
    """Before the step: the hour's return of the book the cash is parked in."""
    pk = B.get('park')
    if not pk: return
    cur = park_vals(state).get(pk['book'])
    if cur and pk.get('ref'): B['_park_ret'] = cur / pk['ref'] - 1; pk['ref'] = cur


def park_pick(state, B, now, sol, notes, name):
    """After the step. Owner 12-05: "Only the book that looks best for that day. Compare all the paper books and see which
    has the most gains and put it into that. Keep a rule ... that keeps profit for whatever book it's placed in, so the
    profit only goes up and we never lose it once it's gained."
    - One book per day: the paper book with the biggest gain over the last 24h, chosen when the cash first parks that day.
    - Profit lock: once the parked cash is up, any hour that ends below its best value takes it out to lending (keeping
      the gain) for the rest of the day; also out at -1% from where it parked (PARK_STOP)."""
    vals = park_vals(state)
    H = B.setdefault('park_hist', {})
    for k, v in vals.items(): H.setdefault(k, []).append([now, v]); H[k] = [x for x in H[k] if now - x[0] <= 25 * 3600]
    day = time.strftime('%Y-%m-%d', time.gmtime(now))
    pk = B.get('park')
    if pk:                                                 # parked last hour: profit lock / stop
        c = B['cash']; pk['peak'] = max(pk.get('peak', pk['entry']), c)
        why = None
        # audit 12-24: cash that has just moved into a pool is not a loss (it was logged as 'down 100% since parking' and blocked parking for the day)
        if B['holds']: B['park'] = None; return
        if pk['peak'] > pk['entry'] and c < pk['peak']: why = f"profit lock (best +${pk['peak'] - pk['entry']:.2f}, kept +${c - pk['entry']:.2f})"
        elif c < pk['entry'] * (1 - PARK_STOP): why = f"down {1 - c / pk['entry']:.1%} since parking"
        if why:
            B['park_done'] = day; notes.append(f"[carry {name}] unparked from the {pk['book']}: {why}; lending for the rest of the day")
            B.setdefault('park_log', []).append(dict(t=now, book=pk['book'], entry=round(pk['entry'], 2), out=round(c, 2), why=why)); B['park_log'] = B['park_log'][-60:]
            B['park'] = None
            return
        if B.get('park_day', [None])[0] == day: return    # same day: stay with the day's book
        B['park'] = None                                   # new day: pick the day's best book again (below)
    if B['holds'] or B['cash'] < 10 or B.get('park_done') == day: return
    gain = {k: h[-1][1] / h[0][1] - 1 for k, h in H.items() if k in vals and len(h) >= 2 and now - h[0][0] >= 12 * 3600}
    if not gain: return                                    # not enough history yet: stay in lending
    if B.get('park_day', [None])[0] == day: book = B['park_day'][1]   # one book per day
    else:
        book = max(gain, key=gain.get); B['park_day'] = [day, book]
    if gain.get(book, 0) <= 0: return                      # the best book lost money over 24h: stay in lending
    if not pk or pk['book'] != book: B['cash'] *= 1 - PARK_COST
    notes.append(f"[carry {name}] parked ${B['cash']:,.2f} with the {book} (best paper book over 24h, {gain[book]:+.2%})")
    B['park'] = dict(book=book, ref=vals[book], t=now, entry=B['cash'], peak=B['cash'])

def lines(state):
    S = state.get('carry_variants') or {}
    if not S: return ['Not started yet.']
    L = ['| Variant | Value | Per day | Days at +$1 | Holding |', '|---|---|---|---|---|']
    for name, B in S.items():
        days = max(1 / 24, ((B['last_t'] or B['start']) - B['start']) / 86400); pnl = B['val'] - CB.CAP
        met = sum(1 for v in B['days'].values() if v >= 1); L.append(
            f"| {name} | ${B['val']:,.2f} | {('%+.2f' % (pnl / days)) if days >= 1 else 'n/a (<1 day)'} | {met}/{len(B['days'])} | "
            f"{', '.join(h['name'] + (' (%+.1f%%, story %s/%s, pool 4h/24h %s, SOL 4h/24h %s)' % ((h['lp'] + h.get('margin', 0)) / h['entry'] * 100 - 100, (h.get('attention') or {}).get('topic'), (h.get('attention') or {}).get('topic_peak'), (h.get('attention') or {}).get('pool_4h_vs_24h'), (h.get('attention') or {}).get('sol_4h_vs_24h')) if h.get('attention') else '') for h in B['holds']) or (('parked with ' + B['park']['book']) if B.get('park') else 'lending')} |")
    return L + ['', 'spread3: hedged, best 3 pools. fast_switch: hedged, switches at +15 pts, no safety exit. '
                    'unhedged: top-fee business pool, price risk kept, -10% exit, takes profit at +3% once the story and trading fade (or locks it if half the gain is given back). trend_lp: unhedged, only pools whose fees are still rising. '
                    'unhedged_multi (owner 12-08): up to 4 attention pools at once (one per token, >= 50% APR, trading not fading), shares by fee pace (max 50% each); a pool leaves only as a loser (unhedged exits), its cash goes to a new trending pool or the held ones. '
                    'unhedged_park (owner 12-05): copy of unhedged from 12-05; when it is all cash, the cash follows the paper book with the most gain over 24h (one book a day), out to lending as soon as it gives back any gain (profit lock) or is down 1%.']
