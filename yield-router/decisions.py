"""Decision journal (owner 12-02: "make sure we are noting our most profitable decisions every day so we can determine
what will consistently bring in money").

Reads every book's saved state and writes:
  tracker_data/decision_journal.md   today's $ per book, today's best and worst decisions, open positions, and two
                                     leaderboards (by book over all days; by kind of decision over all closed ones)
  tracker_data/decision_days.jsonl   one row per book per day ($ that day), kept forever, so "consistent" is measurable
Run hourly by tracker.py (long-term books) and by the scheduled cycles (they also refresh live/short_trades.json from
the git-ignored live trader state). Usage: python3 decisions.py [backfill]
"""
import json, os, re, subprocess, sys, time
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(HERE, *a)
# the hourly Action owns tracker_data/; local runs (cycles, tests) write their journal to live/ (one writer per file, 12-02)
TD = 'tracker_data' if os.environ.get('GITHUB_ACTIONS') else 'live'
DAY = lambda t: time.strftime('%Y-%m-%d', time.gmtime(t))


def _load(p, d=None):
    try: return json.load(open(P(p)))
    except Exception: return d


def books(st):
    """{book: dict(days, closed, holds)} for every long-term book."""
    B = {}
    O = st.get('lt_operator') or {}
    if O:
        B['operator (all)'] = dict(days=O.get('days', {}), closed=[], holds=[])
        for k, lab in (('farm_attention', 'operator attention'), ('farm_hedged', 'operator hedged')):
            F = O.get(k) or {}
            B[lab] = dict(days={}, closed=F.get('closed', []), holds=F.get('holds', []))
        z = [dict(book='operator trades', what=f"{c.get('kind', 'zone')} {c['side']} {c['coin']}", t=c['t'], pnl=c['pnl'], why=c.get('why', ''))
             for c in O.get('closed', [])]
        B['operator trades'] = dict(days={}, closed=z, holds=[dict(name=f"{x.get('kind', 'zone')} {x['side']} {x['coin']}", paid=x['margin'],
                                                                  value=x['margin'] + (1 if x['side'] == 'long' else -1) * x['size'] * (x['px'] - x['entry']) + x['funding'])
                                                             for x in O.get('zones', []) + O.get('trend', [])])
    for n, V in (st.get('carry_variants') or {}).items():
        B[f'experiment {n}'] = dict(days=V.get('days', {}), closed=V.get('closed', []), holds=V.get('holds', []))
    cb = st.get('carry_book') or {}
    if cb: B['carry book'] = dict(days=cb.get('days', {}), closed=[], holds=[])
    OA = _load('live/op_attention.json')
    if OA: B['operator attention (5 min)'] = dict(days=OA.get('days', {}), closed=OA.get('closed', []), holds=OA.get('holds', []))
    FF = _load('live/fast_farm.json')
    if FF: B['fast farm (5 min)'] = dict(days=FF.get('days', {}), closed=FF.get('closed', []), holds=FF.get('holds', []))
    for n, b in B.items():                        # one label per book (rows carry the book's own short name)
        if n != 'operator trades': b['closed'] = [dict(c, book=n) for c in b['closed']]
    return B


def short_term():
    """Closed short-term trades: from the live state when present (local), else the committed copy."""
    S = _load('live/live_paper.json')
    if S:
        T = [dict(book='short-term', what=f"{t['sym']} ({t.get('kind') or t.get('src') or 'theme'})", t=t['t_out'], pnl=round(t['pnl'], 2),
                  why=t.get('reason', ''), topic=(t.get('feat') or {}).get('topic'), feat=t.get('feat', {}), kindx=t.get('kind'), mint=t.get('mint'), t_out=t['t_out'])
             for t in S.get('trades', [])]
        json.dump(T[-500:], open(P('live', 'short_trades.json'), 'w'))
        return T
    return _load('live/short_trades.json', [])


def upsert_days(B, short):
    path = P(TD, 'decision_days.jsonl')
    rows = {}
    if os.path.exists(path):
        for l in open(path):
            r = json.loads(l); rows[(r['day'], r['book'])] = r
    for n, b in B.items():
        for d, x in (b['days'] or {}).items(): rows[(d, n)] = dict(day=d, book=n, usd=round(x, 2))
    sd = defaultdict(float)
    for t in short: sd[DAY(t['t'])] += t['pnl']
    for d, x in sd.items(): rows[(d, 'short-term (closed trades)')] = dict(day=d, book='short-term (closed trades)', usd=round(x, 2))
    with open(path, 'w') as f:
        for k in sorted(rows): f.write(json.dumps(rows[k]) + '\n')
    return list(rows.values())


def kind(c):
    """Group a decision by what it was and why it ended, so the leaderboard says which KIND of decision pays."""
    w = c.get('what', '')
    veh = next((v for v in ('LP + SOL short', 'LP + hedge', 'LP (unhedged)', 'trend long', 'trend short', 'rotation short',
                            'zone long', 'zone short') if v in w), None)
    if not veh: veh = w.split(' ', 1)[-1] if c.get('book') == 'short-term' else w
    why = (c.get('why') or '').split(' (')[0].split(':')[0]
    why = 'switched' if why.startswith('switched') else 'rotated' if why.startswith('rotated') else why[:40]
    return f"{c.get('book', '').split(' (')[0]}: {veh}, exit '{why}'"


def learn(closed):
    """Turn closed decisions into lessons the long-term books use (owner 12-02: "learn from the data you are
    accumulating ... rotate properly and switch our decisions accordingly in the same token"). Returns and saves
    tracker_data/lessons.json:
      buckets   entry conditions (stage of the pool's trading x story or not): n, avg return, won %, pools, days, verdict.
                'avoid' only with >= 6 decisions over >= 2 pools and >= 2 days, avg < 0 and < 40% won; 'favour' mirrors it.
      vehicle   per token: LP (unhedged) vs LP + SOL short, average return per $; 'ready' once each has >= 3 decisions.
      holds     return by hours held, to see whether we leave too early or too late."""
    LP = [c for c in closed if c.get('paid') and c.get('veh')]
    B = defaultdict(list)
    for c in LP:
        f = c.get('feat') or {}
        if f: B[f"{f.get('stage')}|{'story' if f.get('story') else 'no story'}"].append(c)
    buckets = {}
    for k, xs in B.items():
        r = [x['pnl'] / x['paid'] for x in xs]; won = sum(x > 0 for x in r) / len(r)
        pools = len({x.get('pool') for x in xs}); days = len({DAY(x['t']) for x in xs}); avg = sum(r) / len(r)
        enough = len(xs) >= 6 and pools >= 2 and days >= 2
        buckets[k] = dict(n=len(xs), avg=round(avg, 4), won=round(won, 2), pools=pools, days=days, usd=round(sum(x['pnl'] for x in xs), 2),
                          verdict='avoid' if enough and avg < 0 and won < 0.4 else 'favour' if enough and avg > 0 and won >= 0.6 else 'learning')
    V = defaultdict(lambda: defaultdict(list))
    for c in LP:
        if c['veh'] in ('LP (unhedged)', 'LP + SOL short') and c.get('token'): V[c['token']][c['veh']].append(c['pnl'] / c['paid'])
    veh = {}
    for t, d in V.items():
        st = {v: dict(n=len(r), avg=round(sum(r) / len(r), 4)) for v, r in d.items()}
        ready = len(st) == 2 and all(x['n'] >= 3 for x in st.values())
        veh[t] = dict(st, ready=ready, best=max(st, key=lambda v: st[v]['avg']) if ready else None)
    H = defaultdict(list)
    for c in LP:
        if c.get('since'):
            h = (c['t'] - c['since']) / 3600; H['<2h' if h < 2 else '2-8h' if h < 8 else '>8h'].append(c['pnl'] / c['paid'])
    holds = {k: dict(n=len(r), avg=round(sum(r) / len(r), 4)) for k, r in H.items()}
    out = dict(updated=int(time.time()), buckets=buckets, vehicle=veh, holds=holds, decisions=len(LP))
    json.dump(out, open(P(TD, 'lessons.json'), 'w'), indent=1)
    return out


def age_bucket(h):
    """How new or old a coin is at the decision (owner 12-02)."""
    if h is None: return 'unknown'
    return ('under 1h' if h < 1 else '1-6h' if h < 6 else '6-24h' if h < 24 else '1-7 days' if h < 168 else
            '7-30 days' if h < 720 else 'over 30 days (old coin)')


NARR_CATS = [   # owner 12-08: which narratives and stories bring the most profit (short-term trader)
    ('AI / tech', r'\b(ai|a\.i|openai|anthropic|claude|grok|gpt|chatgpt|nvidia|jensen|huang|quantum|robot|agi|gemini|deepseek|tech)\b'),
    ('Elon / Tesla / SpaceX', r'\b(elon|musk|tesla|spacex|doge|starship|xai)\b'),
    ('politics', r'\b(trump|vance|biden|election|president|congress|senate|white house|government|maga|obama)\b'),
    ('crypto / finance', r'\b(bitcoin|btc|sol|solana|coinbase|zcash|saylor|strategy|buffett|warren|berkshire|stock|fed|market|crypto|jupiter|pump|binance|etf)\b'),
    ('calendar / holiday', r'\b(christmas|xmas|holiday|thanksgiving|halloween|new year|santa)\b'),
    ('animals', r'\b(hippo|dog|cat|leopard|penguin|monkey|animal|zoo|bird|frog)\b'),
    ('sports', r'\b(nfl|nba|seahawks|cowboys|football|soccer|super bowl|ufc)\b'),
    ('games / film / music', r'\b(gta|grand theft|game|gaming|fortnite|avengers|movie|film|song|music|album|netflix|anime|gamestop|spotify)\b')]


def narrative(topic, kind=None):
    """Narrative type of a buy's story (owner 12-08), from its topic text and buy kind."""
    t = (topic or '').lower()
    if kind == 'big account': return 'big-account post'   # audit 12-13 04:48: shadow-only 1M+ follower posts (cycle 03:33)
    if kind == 'breaking': return 'breaking news post'      # audit 12-08 13:48: shadow-only breaking-news finds (author, no topic) were filed under 'viral X post'
    if kind in ('viral', 'second wave') or t.startswith('viral story') or t.startswith('@'): return 'viral X post'
    if kind == 'nio': return 'NIO (SOL falling)'
    if t.startswith('news: '): return 'news about the coin'
    for c, pat in NARR_CATS:
        if re.search(pat, t): return c
    return 'other' if t else 'no topic'


def story_size(rank, topic=None):
    # audit 12-08 07:48: 99 = 'not in the ranked list' and coin-first news / viral X post / revival carry a placeholder rank
    # (99 or 5), not a story rank; counting them binned a viral X post as 'story #11+' and tipped that bucket to 'avoid'
    tp = str(topic or '')
    if rank is None or rank >= 99 or tp.startswith('news: ') or tp in ('viral X post', 'revival'): return None
    return 'top 3 story' if rank <= 3 else 'story #4-10' if rank <= 10 else 'story #11+'


def practice_by_narrative():
    """Finished shadow (practice) signals by narrative and story size: the live rule's result on every signal, bought or not."""
    import json as _j
    G = dict(narr=defaultdict(list), size=defaultdict(list))
    try:
        for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live', 'shadow_results.jsonl')):
            x = _j.loads(l); tg = x.get('tags') or {}
            live = next((v for k, v in (x.get('results') or {}).items() if k.startswith('live')), None)
            if not live: continue
            G['narr'][narrative(tg.get('topic') or (('@' + tg['author']) if tg.get('author') else None), x.get('kind'))].append(live[0])
            if story_size(tg.get('rank'), tg.get('topic')): G['size'][story_size(tg.get('rank'), tg.get('topic'))].append(live[0])
    except Exception: pass
    return {d: {k: dict(n=len(v), avg=sum(v) / len(v), won=sum(r > 0 for r in v) / len(v)) for k, v in g.items()} for d, g in G.items()}


def learn_short(trades):
    """Short-term lessons (owner 12-02: "apply the same learning to the short term trader"): closed trades grouped by
    kind (fast / lowcap / narrative / runner / nio) x market-cap tier x how fresh the news was (< 3h since the topic
    first appeared). 'avoid' (skip) needs >= 8 trades over >= 4 coins and >= 2 days, avg < 0 and < 35% won; 'favour'
    (1.5x size) the mirror with >= 55% won."""
    B = defaultdict(list)
    for t in trades:
        f = t.get('feat') or {}
        k = f"{t.get('kind')}|{f.get('cap_tier')}|{'fresh' if f.get('fresh') else 'older'}"
        B[k].append(t)
    out = {}
    for k, xs in B.items():
        r = [x['pnl'] for x in xs]; won = sum(x > 0 for x in r) / len(r)
        coins = len({x.get('mint') for x in xs}); days = len({DAY(x['t_out']) for x in xs})
        enough = len(xs) >= 8 and coins >= 4 and days >= 2; avg = sum(r) / len(r)
        out[k] = dict(n=len(xs), avg_usd=round(avg, 2), won=round(won, 2), coins=coins, days=days, usd=round(sum(r), 2),
                      verdict='avoid' if enough and avg < 0 and won < 0.35 else 'favour' if enough and avg > 0 and won >= 0.55 else 'learning')
    S2 = defaultdict(list)                       # by trend state at the buy: does 'noise' lose and 'confirmed' pay? (owner 12-02)
    for t in trades:
        st = (t.get('feat') or {}).get('trend_state')
        if st: S2[st].append(t)
    states = {}
    for k, xs in S2.items():
        r = [x['pnl'] for x in xs]; won = sum(x > 0 for x in r) / len(r); avg = sum(r) / len(r)
        enough = len(xs) >= 8 and len({x.get('mint') for x in xs}) >= 4 and len({DAY(x['t_out']) for x in xs}) >= 2
        states[k] = dict(n=len(xs), avg_usd=round(avg, 2), won=round(won, 2), usd=round(sum(r), 2),
                         verdict='avoid' if enough and avg < 0 and won < 0.35 else 'favour' if enough and avg > 0 and won >= 0.55 else 'learning')
    A = defaultdict(list)                        # by coin age at the buy (owner 12-02: how new or old the coin is)
    for t in trades:
        if (t.get('feat') or {}).get('coin_age_h', 'x') != 'x': A[age_bucket(t['feat'].get('coin_age_h'))].append(t)
    ages = {}
    for k, xs in A.items():
        r = [x['pnl'] for x in xs]; won = sum(x > 0 for x in r) / len(r); avg = sum(r) / len(r)
        enough = len(xs) >= 8 and len({x.get('mint') for x in xs}) >= 4 and len({DAY(x['t_out']) for x in xs}) >= 2
        ages[k] = dict(n=len(xs), avg_usd=round(avg, 2), won=round(won, 2), usd=round(sum(r), 2),
                       verdict='avoid' if enough and avg < 0 and won < 0.35 else 'favour' if enough and avg > 0 and won >= 0.55 else 'learning')
    E = defaultdict(list)                        # scheduled event behind the topic at the buy (12-02): does buying ahead of it pay?
    for t in trades:
        f = t.get('feat') or {}
        if 'event' in f:
            try: dd = (time.mktime(time.strptime(f['event'], '%Y-%m-%d')) - t.get('t_in', t['t_out'])) / 86400 if f['event'] else None
            except Exception: dd = None
            E['no event' if dd is None else 'event within 1 day' if dd <= 1 else 'event in 2-3 days'].append(t)
    events = {}
    for k, xs in E.items():
        r = [x['pnl'] for x in xs]; won = sum(x > 0 for x in r) / len(r); avg = sum(r) / len(r)
        enough = len(xs) >= 8 and len({x.get('mint') for x in xs}) >= 4 and len({DAY(x['t_out']) for x in xs}) >= 2
        events[k] = dict(n=len(xs), avg_usd=round(avg, 2), won=round(won, 2), usd=round(sum(r), 2),
                         verdict='avoid' if enough and avg < 0 and won < 0.35 else 'favour' if enough and avg > 0 and won >= 0.55 else 'learning')
    H = defaultdict(list)                        # Homma (owner 12-03): the crowd's attention cycle. Hours since the topic first appeared
    for t in trades:                             # at the buy: birth / rising / crowd / late. Measured only; no skips until proven.
        h = (t.get('feat') or {}).get('topic_age_h')
        if h is not None: H['birth (under 2h)' if h < 2 else 'rising (2-6h)' if h < 6 else 'crowd (6-24h)' if h < 24 else 'late (over 1 day)'].append(t)
    phases = {}
    for k, xs in H.items():
        r = [x['pnl'] for x in xs]; won = sum(x > 0 for x in r) / len(r); avg = sum(r) / len(r)
        phases[k] = dict(n=len(xs), avg_usd=round(avg, 2), won=round(won, 2), usd=round(sum(r), 2), coins=len({x.get('mint') for x in xs}))
    E = defaultdict(list)                        # owner 12-03: entry A/B on fresh stories (at the signal vs the 20%-under-peak dip)
    for t in trades:
        e = (t.get('feat') or {}).get('entry') or ('dip' if 'dip entry' in (t.get('why') or '') else None)
        if e and t.get('t_in', 0) >= 1796307000: E[e].append(t)   # from the A/B start (12-03 14:30 UTC)
    EV = [t for t in trades if (t.get('feat') or {}).get('evergreen')]   # owner 12-03: evergreen-theme buys, by result
    if EV: E['evergreen theme (any entry)'] = EV
    for t in trades:                             # owner OK 12-05: shadow a stricter trend watch (narrative 2/3+ only); 12-04 trend-watch
        if t.get('kind') == 'trend watch' and t.get('t_in', 0) >= 1796342400:   # buys went 0 for 6. From 12-04 00:00 UTC; measured only
            st = (t.get('feat') or {}).get('strength') or 0
            E['trend watch: strict keeps (2/3+)' if st >= 2 else 'trend watch: strict skips (under 2/3)'].append(t)
    entries = {k: dict(n=len(xs), won=round(sum(x['pnl'] > 0 for x in xs) / len(xs), 2), usd=round(sum(x['pnl'] for x in xs), 2))
               for k, xs in E.items()}
    HB = defaultdict(list)                       # owner 12-05: hold times. How long a coin was held, by result and exit reason, so
    for t in trades:                             # flat coins can be sold before the attention fades (shadow 'sell if flat' variants)
        h = t.get('hours')
        if h is None: continue
        HB['under 1h' if h < 1 else '1-3h' if h < 3 else '3-8h' if h < 8 else '8-24h' if h < 23.9 else 'time limit (24h+)'].append(t)
    holds = {}
    for k, xs in HB.items():
        r = [x['pnl'] for x in xs]; why = defaultdict(int)
        for x in xs: why[re.sub(r'[ +\-]?\d.*', '', x.get('reason') or '?').strip() or '?'] += 1
        holds[k] = dict(n=len(xs), won=round(sum(v > 0 for v in r) / len(r), 2), usd=round(sum(r), 2), avg_usd=round(sum(r) / len(r), 2),
                        exits=dict(sorted(why.items(), key=lambda kv: -kv[1])[:4]))
    W = [t['hours'] for t in trades if t.get('hours') is not None and t['pnl'] > 0]; Lo = [t['hours'] for t in trades if t.get('hours') is not None and t['pnl'] <= 0]
    med = lambda v: round(sorted(v)[len(v) // 2], 2) if v else None
    holds['_median hours'] = dict(winners=med(W), losers=med(Lo))
    for t in trades:                             # owner 12-05: live A/B of flat exits (0 = off, else sell if flat after N hours)
        fh = (t.get('feat') or {}).get('flat_h', 2 if (t.get('reason') or '').startswith('flat after 2h') else None)   # the 4 sold 03:46 under the 2h rule
        if fh is not None: E[f"flat exit: {'off' if not fh else f'after {fh}h'}"].append(t)
    entries = {k: dict(n=len(xs), won=round(sum(x['pnl'] > 0 for x in xs) / len(xs), 2), usd=round(sum(x['pnl'] for x in xs), 2))
               for k, xs in E.items()}
    NB, SB = defaultdict(list), defaultdict(list)   # owner 12-08: which narratives / how big a story pays; same evidence bar as above
    for t in trades:
        f = t.get('feat') or {}
        NB[narrative(f.get('topic'), t.get('kind'))].append(t)
        if story_size(f.get('rank'), f.get('topic')): SB[story_size(f.get('rank'), f.get('topic'))].append(t)
    def table(G):
        o = {}
        for k, xs in G.items():
            r = [x['pnl'] for x in xs]; won = sum(x > 0 for x in r) / len(r); avg = sum(r) / len(r)
            coins = len({x.get('mint') for x in xs}); days = len({time.strftime('%Y-%m-%d', time.gmtime(x.get('t_out', 0))) for x in xs})
            tc = defaultdict(int)
            for i, x in enumerate(xs): tc[(x.get('feat') or {}).get('topic') or f'none{i}'] += 1
            one_story = max(tc.values()) / len(xs)            # not driven by one story (12-08: 8 of 11 'crypto / finance' were Buffett copies)
            enough = len(xs) >= 8 and coins >= 4 and days >= 2 and one_story <= 0.5
            o[k] = dict(n=len(xs), avg_usd=round(avg, 2), won=round(won, 2), usd=round(sum(r), 2), coins=coins, days=days, one_story=round(one_story, 2),
                        verdict='avoid' if enough and avg < 0 and won < 0.35 else 'favour' if enough and avg > 0 and won >= 0.55 else 'learning')
        return o
    narratives, sizes = table(NB), table(SB)
    return dict(updated=int(time.time()), buckets=out, states=states, ages=ages, events=events, phases=phases, entries=entries, holds=holds,
                narratives=narratives, sizes=sizes, trades=len(trades))


VIRAL_RULE = 'viral rule: -25 / half +25 / trail 12%'


def viral_dims(f):
    """The conditions a viral-post decision is judged on (owner 12-02: "we need a learner for viral watch trades too")."""
    v = f.get('views') or 0; pa = f.get('post_age_h'); c1 = f.get('c1') or 0
    return {'views': '5M+' if v >= 5e6 else '1-5M' if v >= 1e6 else 'under 1M (likes only)',
            'post age': 'unknown' if pa is None else 'under 6h' if pa < 6 else '6-24h' if pa < 24 else 'over 24h',
            'coin 1h move': 'under +30%' if c1 < 30 else '+30-100%' if c1 < 100 else 'over +100%',
            'market cap': f.get('cap_tier') or 'unknown',
            'creator wallet': 'mass launcher (> 50 launches)' if f.get('override') else 'normal',
            'momentum at signal': 'dipping' if f.get('dipping') else 'rising',
            'coin age': age_bucket(f.get('coin_age_h'))}


def learn_viral(trades, shadows=None, results_path=None):
    """Learns from real viral buys AND every viral find the shadows follow (bought or skipped), so it gets data fast.
    Outcome of a shadow = its result under the viral watch's own rule, as soon as that variant finishes. One table per
    condition; a value is 'avoid' (skip) or 'favour' (1.25x size per favoured condition, max 1.5x) with >= 8 samples,
    >= 4 coins, >= 2 days, avg < 0 and < 35% won / avg > 0 and >= 55% won. 'momentum at signal: dipping' turning
    'favour' lets the watch buy dips (the momentum filter learns too)."""
    S = []
    for t in trades:
        if t.get('kind') == 'viral' and t.get('feat'): S.append((t['mint'], t['t_out'], t['pnl'] / 50.0, t['feat']))
    import shadow as SHM
    for k, s in (shadows if shadows is not None else SHM.load()).items():
        if s.get('kind') != 'viral': continue
        x = (s.get('v') or {}).get(VIRAL_RULE) or {}
        if x.get('result') is not None: S.append((k, s['t'], x['result'], s.get('tags') or {}))
    try:
        for l in open(results_path or SHM.RESULTS):
            r = json.loads(l)
            if r.get('kind') == 'viral' and VIRAL_RULE in r.get('results', {}): S.append((r['key'], r['t'], r['results'][VIRAL_RULE][0], r.get('tags') or {}))
    except FileNotFoundError: pass
    seen = set(); rows = []
    for k, t, ret, f in S:                               # one outcome per coin and day (a real trade wins over its shadow)
        if (k, DAY(t)) in seen: continue
        seen.add((k, DAY(t))); rows.append((k, t, ret, f))
    T = defaultdict(lambda: defaultdict(list))
    for k, t, ret, f in rows:
        for dim, val in viral_dims(f).items(): T[dim][val].append((k, t, ret))
    out = {}
    for dim, vals in T.items():
        for val, xs in vals.items():
            r = [x[2] for x in xs]; won = sum(x > 0 for x in r) / len(r); avg = sum(r) / len(r)
            enough = len(xs) >= 8 and len({x[0] for x in xs}) >= 4 and len({DAY(x[1]) for x in xs}) >= 2
            out.setdefault(dim, {})[val] = dict(n=len(xs), avg=round(avg, 4), won=round(won, 2),
                                                verdict='avoid' if enough and avg < 0 and won < 0.35 else 'favour' if enough and avg > 0 and won >= 0.55 else 'learning')
    return dict(updated=int(time.time()), samples=len(rows), dims=out)


def write(now=None, st=None):
    now = now or time.time(); today = DAY(now)
    st = st or _load('tracker_data/state.json', {}); B = books(st); short = short_term()
    days = upsert_days(B, short)
    closed = [c for b in B.values() for c in b['closed']] + short + _load('tracker_data/decision_backfill.json', [])
    L = [f'# Decision journal (updated {time.strftime("%m-%d %H:%M", time.gmtime(now))} UTC)', '',
         'What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.', '',
         f'## Today ({today}): $ per book', '', '| Book | $ today |', '|---|---|']
    td = sorted([r for r in days if r['day'] == today], key=lambda r: -r['usd'])
    L += [f"| {r['book']} | {r['usd']:+.2f} |" for r in td] or ['| (none yet) | |']
    tc = sorted([c for c in closed if DAY(c['t']) == today], key=lambda c: -c['pnl'])
    L += ['', '## Today\'s closed decisions, best first', '']
    L += [f"- {c['pnl']:+.2f}  {c.get('book')}: {c.get('what')}"
          + (f" held {(c['t'] - c['since']) / 3600:.1f}h" if c.get('since') else '')
          + (f", fees {c['fees']:+.2f}" if c.get('fees') else '') + f" (exit: {c.get('why', '')})" for c in tc] or ['- none closed yet today']
    op = []
    for n, b in B.items():
        for h in b['holds']:
            v = h.get('value', h.get('lp', 0) + h.get('margin', 0)); paid = h.get('paid', h.get('entry', v))
            op.append((v - paid, n, h.get('name'), (now - h['since']) / 3600 if h.get('since') else None, h.get('fees', 0)))
    L += ['', '## Open now (unrealized, best first)', '']
    L += [f"- {x[0]:+.2f}  {x[1]}: {x[2]}" + (f" for {x[3]:.1f}h" if x[3] is not None else '') + (f", fees so far {x[4]:+.2f}" if x[4] else '')
          for x in sorted(op, key=lambda x: -x[0])] or ['- nothing open']
    # leaderboard by book: consistency over days
    bd = defaultdict(list)
    for r in days: bd[r['book']].append(r['usd'])
    L += ['', '## Consistency by book (all days so far)', '', '| Book | days | total $ | avg $/day | days up | worst day |', '|---|---|---|---|---|---|']
    for n, xs in sorted(bd.items(), key=lambda kv: -sum(kv[1]) / len(kv[1])):
        L.append(f"| {n} | {len(xs)} | {sum(xs):+.2f} | {sum(xs) / len(xs):+.2f} | {sum(x > 0 for x in xs)}/{len(xs)} | {min(xs):+.2f} |")
    # leaderboard by kind of decision
    kd = defaultdict(list)
    for c in closed: kd[kind(c)].append(c['pnl'])
    L += ['', '## Which kinds of decision pay (all closed decisions)', '', '| Decision | n | won | total $ | avg $ |', '|---|---|---|---|---|']
    for k, xs in sorted(kd.items(), key=lambda kv: -sum(kv[1]))[:25]:
        L.append(f"| {k} | {len(xs)} | {sum(x > 0 for x in xs)}/{len(xs)} | {sum(xs):+.2f} | {sum(xs) / len(xs):+.2f} |")
    Ls = learn(closed)
    L += ['', '## Lessons the long-term books act on (tracker_data/lessons.json)', '',
          f"{Ls['decisions']} LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,",
          "fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.", '',
          '| Entry conditions | n | avg return | won | pools | days | $ | verdict |', '|---|---|---|---|---|---|---|---|']
    L += [f"| {k} | {b['n']} | {b['avg']:+.2%} | {b['won']:.0%} | {b['pools']} | {b['days']} | {b['usd']:+.2f} | {b['verdict']} |"
          for k, b in sorted(Ls['buckets'].items(), key=lambda kv: -kv[1]['usd'])] or ['| (conditions are recorded from 12-02 13:00 on) | | | | | | | |']
    L += ['', 'Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):', '']
    L += [f"- {t}: " + ', '.join(f"{v} {x['n']}x avg {x['avg']:+.2%}" for v, x in d.items() if isinstance(x, dict))
          + (f" -> use {d['best']}" if d['ready'] else ' (learning)') for t, d in Ls['vehicle'].items()] or ['- none yet']
    L += ['', 'Return by time held: ' + ', '.join(f"{k} {x['n']}x avg {x['avg']:+.2%}" for k, x in sorted(Ls['holds'].items()))]
    SL = learn_short([dict(c, kind=c.get('kindx') or c.get('what', '').split('(')[-1].rstrip(')'), t_out=c.get('t_out', c['t'])) for c in short])
    L += ['', '## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)', '',
          '| Bucket | n | avg $ | won | coins | days | $ | verdict |', '|---|---|---|---|---|---|---|---|']
    L += [f"| {k} | {b['n']} | {b['avg_usd']:+.2f} | {b['won']:.0%} | {b['coins']} | {b['days']} | {b['usd']:+.2f} | {b['verdict']} |"
          for k, b in sorted(SL['buckets'].items(), key=lambda kv: -kv[1]['usd'])] or ['| none yet | | | | | | | |']
    L += ['', '## Short-term lessons by coin age at the buy', '', '| Coin age | n | avg $ | won | $ | verdict |', '|---|---|---|---|---|---|']
    L += [f"| {k} | {b['n']} | {b['avg_usd']:+.2f} | {b['won']:.0%} | {b['usd']:+.2f} | {b['verdict']} |" for k, b in SL.get('ages', {}).items()] or ['| none yet | | | | | |']
    try:                                         # owner 12-08: narratives and story size, real trades (verdicts) + practice trades (shadows)
        PR = practice_by_narrative()
        L += ['', '## Short-term lessons by narrative (owner 12-08: which stories bring the most profit)', '',
              '| Narrative | real trades | won | real $ | verdict | practice trades | practice avg | practice won |', '|---|---|---|---|---|---|---|---|']
        for k, b in sorted(SL.get('narratives', {}).items(), key=lambda kv: -kv[1]['usd']):
            p = PR['narr'].get(k) or {}
            L.append(f"| {k} | {b['n']} | {b['won']:.0%} | {b['usd']:+.2f} | {b['verdict']} | {p.get('n', 0)} | "
                     f"{p['avg']:+.1%} | {p['won']:.0%} |" if p else f"| {k} | {b['n']} | {b['won']:.0%} | {b['usd']:+.2f} | {b['verdict']} | 0 | | |")
        L += ['', '| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |', '|---|---|---|---|---|---|---|']
        for k, b in SL.get('sizes', {}).items():
            p = PR['size'].get(k) or {}
            L.append(f"| {k} | {b['n']} | {b['won']:.0%} | {b['usd']:+.2f} | {b['verdict']} | {p.get('n', 0)} | "
                     + (f"{p['avg']:+.1%} |" if p else " |"))
    except Exception as e:
        L += ['', f'Narrative lessons unavailable: {e}']
    try:
        VL = learn_viral([dict(c, kind=c.get('kindx'), t_out=c.get('t_out', c['t'])) for c in short])
        L += ['', f"## Viral watch lessons ({VL['samples']} outcomes: real viral buys + every viral find shadow-traded under the viral rule)", '',
              '| Condition | Value | n | avg return | won | verdict |', '|---|---|---|---|---|---|']
        L += [f"| {dim} | {val} | {b['n']} | {b['avg']:+.1%} | {b['won']:.0%} | {b['verdict']} |"
              for dim, vals in VL['dims'].items() for val, b in sorted(vals.items())] or ['| none yet | | | | | |']
    except Exception as e:
        L += ['', f'Viral watch lessons unavailable: {e}']
    L += ['', 'A decision kind needs several winning days across different stories before it gets more money (evidence first).']
    open(P(TD, 'decision_journal.md'), 'w').write('\n'.join(L) + '\n')
    return L


def backfill(day):
    """Rebuild closed holdings for one day from the hourly state.json commits (before books recorded them). A close is
    priced from the sleeve's value at the snapshot where it vanished: that value minus the holdings that stayed, minus
    the cash it had, plus the cost of any new entry, split over the closes by their last-seen size."""
    log = subprocess.run(['git', 'log', '--reverse', f'--since={day}T00:00:00Z', '--format=%H %ct', '--', 'tracker_data/state.json'],
                         capture_output=True, text=True, cwd=HERE).stdout.split('\n')
    prev = {}; out = []
    sv = lambda F: F.get('cash', 0) + sum(h['lp'] + h.get('margin', 0) for h in F.get('holds', []))
    for line in filter(None, log):
        sha, ct = line.split(); ct = int(ct)
        try: st = json.loads(subprocess.run(['git', 'show', f'{sha}:yield-router/tracker_data/state.json'], capture_output=True, text=True, cwd=HERE).stdout)
        except Exception: continue
        if DAY(ct) != day: continue
        O = st.get('lt_operator') or {}
        sleeves = {f'experiment {n}': V for n, V in (st.get('carry_variants') or {}).items()}
        sleeves.update({lab: O[k] for k, lab in (('farm_attention', 'operator attention'), ('farm_hedged', 'operator hedged')) if O.get(k)})
        for lab, F in sleeves.items():
            if lab in prev:
                P0 = prev[lab]; now_pools = {h['pool'] for h in F.get('holds', [])}
                gone = [h for h in P0.get('holds', []) if h['pool'] not in now_pools]
                if gone:
                    old_pools = {h['pool'] for h in P0.get('holds', [])}
                    stay = sum(h['lp'] + h.get('margin', 0) for h in F['holds'] if h['pool'] in old_pools)
                    new_cost = sum(h['entry'] * 0.0015 / 0.9985 for h in F['holds'] if h['pool'] not in old_pools)
                    total = sv(F) - stay - P0.get('cash', 0) + new_cost
                    w = sum(h['lp'] + h.get('margin', 0) for h in gone) or 1
                    for h in gone:
                        v = h['lp'] + h.get('margin', 0)
                        # experiments keep their own cash; operator sleeves hand cash to the book, so use the last hourly mark there
                        o = total * v / w if lab.startswith('experiment') else v * 0.9985
                        veh = 'LP + hedge' if h.get('perp') else 'LP + SOL short' if h.get('ssol') else 'LP (unhedged)'
                        out.append(dict(book=lab, what=f"{h['name']} {veh}", veh=veh, token=h['name'].split('-')[0], pool=h.get('pool'), since=h.get('since'), t=ct, paid=round(h['entry'], 2), out=round(o, 2),
                                        pnl=round(o - h['entry'], 2), fees=round(h.get('fees', 0), 2), why='closed (rebuilt from hourly state' + ('' if lab.startswith('experiment') else ', approx: last hourly mark') + ')', exp=h.get('exp')))
            prev[lab] = F
    return out


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'backfill':
        d = sys.argv[2] if len(sys.argv) > 2 else DAY(time.time())
        rows = backfill(d)
        old = [r for r in _load('tracker_data/decision_backfill.json', []) if DAY(r['t']) != d]
        json.dump(old + rows, open(P('tracker_data', 'decision_backfill.json'), 'w'))   # its own file: never races the tracker's state.json
        print(f'{len(rows)} closed holdings rebuilt for {d}'); [print(' ', r['book'], r['what'], r['pnl']) for r in rows]
    print('\n'.join(write()))
