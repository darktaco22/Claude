"""Temperature markets, patient (12-29): PAPER, $1,000. Same signal and stakes as weather_book.py (12:00 UTC, side of tomorrow's temperature steps last traded at 85-97c, $20 an event), but it does
not pay the offer: it bids one tick above the best bid, checks every 5 minutes for 12 hours and is filled only by real trades of others at its price or lower, up to their size. No fee for resting bids.
Old trades (verify/wxmaker.py), somebody else buying the other side after 12:00: 87% of the signals filled, +1.41% a trade (t 5.6), last 60 days +1.36% (t 2.3), one cent worse +0.36%; paying the
offer on the same rows +0.74%. Those numbers assume the first place in the queue, therefore the bid stands one tick above everybody (on 1-cent steps that costs the whole cent). Where no tick is free it
joins the best bid and counts only trades below its price. Found after a look at the same data. Judge: 60 days and 2,500 events, at least +1.0% a trade, t above 3 and better than paying the offer.

'temperature markets, all prices' (12-29): the same waiting bid on ANY step and side at 5 to 95c, as long as the bid stays 2c under the corrected price 1/(1+exp(-(0.068+1.097*logit(last)))), fitted on
events before 2026-08 (own check verify/wxcal2.py after a lead of bots/wxcast). After 2026-08, 5,975 events: +4.37% a trade (t 3.5), last 60 days +6.26% (t 3.8), one cent worse +1.57% / +1.34%; without the
correction +0.19%. $5 a step, up to 4 random steps an event. When the first seller comes while the best bid stands over the limit, the step is dropped, as in the test. Same judgement.

'temperature markets, busy' (12-29): the patient rule only on steps with at least 80 trades before 12:00 UTC, $40 an event. Complete trades with sizes on days drawn at random since 2026-04 (verify/feedtest.py,
feedsize.py; first 29 days): +5.0% a trade (t 6.9), one cent dearer +3.9%, last in line +4.5%; 40 to 80 trades +2.4%, under 40 -1.3%. Trades are counted in the same public feed as in the test."""
import json, math, os, random, threading, time
import weather_book as W
BOOKS = {'temperature markets, patient': 'weather_patient', 'temperature markets, all prices': 'weather_all', 'temperature markets, busy': 'weather_busy'}; FIRST, SECOND, THIRD = BOOKS; BUSY, USD = 80, {FIRST: 20.0, THIRD: 40.0}
D = 'https://data-api.polymarket.com/v2/trades'; LOW, HOURS, POLL = 0.80, 12, 300; A, S_, EDGE, STEP = 0.068, 1.097, 0.02, 5.0; _T = {k: dict(th=None, notes=[], tried=0) for k in BOOKS}


def path(name): return os.path.join(W.HERE, 'live', BOOKS[name] + '.json')


def load(name=FIRST): return json.load(open(path(name))) if os.path.exists(path(name)) else {}


def save(name, B): F = path(name); json.dump(B, open(F + '.tmp', 'w')); os.replace(F + '.tmp', F)


def fair(q): return 1 / (1 + math.exp(-(A + S_ * math.log(q / (1 - q)))))


def signals(end, name, seed):
    f = lambda t: time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t)); out = {}
    for off in range(0, 500, 100):
        E = W.get(f'{W.G}events?tag_slug=weather&closed=false&limit=100&offset={off}&end_date_min={f(end - 600)}&end_date_max={f(end + 600)}')
        for e in E:
            if 'temperature' not in e['title'].lower(): continue
            for m in e.get('markets') or []:
                last, tok = m.get('lastTradePrice'), json.loads(m.get('clobTokenIds') or '[]')
                if m.get('closed') or not m.get('acceptingOrders', True) or last is None or len(tok) < 2 or float(m.get('volumeNum') or 0) < W.MIN_VOL: continue
                if name == SECOND:                       # any side whose place one tick over the best bid is 2c under the corrected price now
                    y, bb, ba, tick = float(last), m.get('bestBid'), m.get('bestAsk'), float(m.get('orderPriceMinTickSize') or 0.01)
                    if not 0.005 <= y <= 0.995: continue
                    for i, (q, v, bid) in enumerate(((y, fair(y), bb), (1 - y, 1 - fair(y), None if ba is None else 1 - float(ba)))):
                        lim = round(min(0.95, v - EDGE), 4)
                        if bid is not None and 0.05 <= float(bid) + tick <= lim: out.setdefault(e['id'], []).append(dict(ev=e['id'], m=m['id'], c=m['conditionId'], q=m['question'], side=('Yes', 'No')[i], tok=tok[i], oth=tok[1 - i], last=round(q, 4), lo=0.05, hi=lim))
                    continue
                for i, q in enumerate((float(last), 1 - float(last))):
                    if W.LO - 1e-9 <= q <= W.HI + 1e-9: out.setdefault(e['id'], []).append(dict(ev=e['id'], m=m['id'], c=m['conditionId'], q=m['question'], side=('Yes', 'No')[i], tok=tok[i], oth=tok[1 - i], last=round(q, 4)))
        if len(E) < 100: break
    if name == THIRD: return busy(out)
    return out if name == FIRST else {e: random.Random(f'{seed}{e}').sample(v, min(4, len(v))) for e, v in out.items()}


def busy(S):
    """Only steps with at least BUSY trades so far. Counts come 20 steps a call; where the newest 500 trades do not settle it, the undecided ones are asked again in smaller groups."""
    n, Q = {}, sorted({b['c'] for v in S.values() for b in v}); Q = [Q[i:i + 20] for i in range(0, len(Q), 20)]
    while Q:
        g = Q.pop(); r = W.get(f"{D}?condition={','.join(g)}&limit=500"); d = r.get('data') or []; k = {c: sum(x['condition_id'] == c for x in d) for c in g}
        full = not (r.get('pagination') or {}).get('next_cursor') or len(d) < 500; n.update({c: v for c, v in k.items() if full or v >= BUSY or len(g) == 1}); g = [c for c in g if c not in n]
        if g: h = max(1, len(g) // 3); Q += [g[i:i + h] for i in range(0, len(g), h)]
    return {e: k for e, v in S.items() if (k := [dict(b, n=n[b['c']]) for b in v if n[b['c']] >= BUSY])}


def enter(name, B, now):
    """Bids for every signal at $20 ($40 in 'busy') an event ('all'); the account takes events in random order while the bids and open positions stay under half of it."""
    end = now // 86400 * 86400 + 86400 + 43200; S = signals(end, name, now // 86400); ev = sorted(S); random.Random(now // 86400).shuffle(ev); tied, free = W.room(B, now); k = USD.get(name, 20.0) / W.CAP * B['val']; n = 0
    for e in ev:
        acct = tied + k <= W.TIED * B['val'] and k <= free; tied += k * acct; free -= k * acct; n += acct
        for b in S[e]: u = USD[name] / len(S[e]) if name in USD else STEP; B['bids'].append(dict(b, usd=u, left=u, acct=acct, px=None, join=False, t=now, end=end))
    B['last_day'] = now // 86400; return f"[{name}] bids for {len(ev)} events ({n} in the account), {len(B['bids'])} steps"


def trades(conds, since):
    out = []
    for i in range(0, len(conds), 20):
        u = f"{D}?condition={','.join(conds[i:i + 20])}&limit=500"; c = ''
        for _ in range(6):
            r = W.get(u + c); d = r.get('data') or []; out += [x for x in d if x['timestamp'] > since]; nx = (r.get('pagination') or {}).get('next_cursor')
            if not nx or not d or d[-1]['timestamp'] <= since: break
            c = '&cursor=' + nx
    return out


def book(B, b, sh, now):
    """sh shares filled at b['px']: into 'all', and into the account in proportion to its size."""
    for k, f in (('all', 1.0), ('pos', B['val'] / W.CAP)):
        if k == 'pos' and not b['acct']: continue
        c = sh * f * b['px']; p = next((p for p in B[k] if p['m'] == b['m'] and p['side'] == b['side'] and p['end'] == b['end']), None)
        if p: p['sh'] = round(p['sh'] + sh * f, 4); p['cost'] = round(p['cost'] + c, 4); p['now'] = round(p['now'] + c, 4); p['paid'] = round(p['cost'] / p['sh'], 4)
        else: B[k].append(dict(ev=b['ev'], m=b['m'], q=b['q'], side=b['side'], last=b['last'], paid=round(b['px'], 4), sh=round(sh * f, 4), cost=round(c, 4), t=b['t'], end=b['end'], now=round(c, 4), wait=now - b['t']))


def poll(B, now):
    """1. trades since the last look against the price that stood then, 2. new price: one tick above the best bid."""
    n = 0
    if B.get('poll') and any(b['px'] or 'hi' in b for b in B['bids']):
        X = trades(sorted({b['c'] for b in B['bids'] if b['px'] or 'hi' in b}), B['poll'])
        for b in B['bids']:
            if not b['px']:
                if 'hi' in b and any(x['timestamp'] <= now and ((x['token_id'] == b['tok'] and x['side'] == 'SELL') or (x['token_id'] == b['oth'] and x['side'] == 'BUY')) for x in X): b['left'] = 0.0     # sold over the limit: out
                continue
            lim = b['px'] - (0.00001 if b['join'] else -1e-9)
            z = sum(float(x['size']) for x in X if x['timestamp'] <= now and ((x['token_id'] == b['tok'] and x['side'] == 'SELL' and float(x['price']) <= lim) or (x['token_id'] == b['oth'] and x['side'] == 'BUY' and 1 - float(x['price']) <= lim)))
            k = min(z, b['left'] / b['px'])
            if k * b['px'] >= 0.05: book(B, b, k, now); b['left'] = round(b['left'] - k * b['px'], 4); n += 1
    B['bids'] = [b for b in B['bids'] if b['left'] >= 0.25 and now - b['t'] < HOURS * 3600]; bk = {}; t = int(time.time())
    for i in range(0, len(B['bids']), 80):
        for x in W.get(W.C + 'books', [{'token_id': b['tok']} for b in B['bids'][i:i + 80]]): bk[x['asset_id']] = x
    for b in B['bids']:
        x = bk.get(b['tok']) or {}; bids = [float(a['price']) for a in x.get('bids') or []]; asks = [float(a['price']) for a in x.get('asks') or []]; b['px'] = None
        if not bids: continue
        tick = float(x.get('tick_size') or 0.01); p = round(max(bids) + tick, 4); b['join'] = bool(asks) and p >= min(asks) - 1e-9
        if b['join']: p = max(bids)
        if b.get('lo', LOW) - 1e-9 <= p <= b.get('hi', W.HI) + 1e-9: b['px'] = p
    B['poll'] = t; return n


def step(name, now):
    B = load(name) or dict(start=now, val=W.CAP, real=0.0, trades=0, pos=[], all=[], sum=[], bids=[], last_day=0, last_t=0, log=[]); notes = []; hourly = now // 3600 != B['last_t'] // 3600
    if hourly and (B['pos'] or B['all']):
        d = W.settle(B, now, path(name)[:-5] + '_log.jsonl')
        if d: notes.append(f"[{name}] {d} settled, account ${B['val']:,.2f}")
    if 12 <= now % 86400 / 3600 < 14 and B['last_day'] != now // 86400: notes.append(enter(name, B, now)); B['poll'] = 0
    if B['bids']: poll(B, int(time.time()) if B.get('poll') else now)
    B['val'] = W.CAP + B['real'] + sum(p['now'] - p['cost'] for p in B['pos'])
    if hourly: B['log'] = (B['log'] + [[now, round(B['val'], 2)]])[-24 * 120:]
    B['last_t'] = now; save(name, B); return notes


def tick():
    """Called every loop by the live trader; never blocks it. Every 5 minutes while bids stand, otherwise once an hour and at 12:00 UTC."""
    out, now = [], int(time.time())
    for name, T in _T.items():
        n, T['notes'] = T['notes'], []; out += n
        if time.time() - T['tried'] < POLL or any(t['th'] and t['th'].is_alive() for t in _T.values()): continue          # one at a time
        B = load(name)
        if not (B.get('bids') or now // 3600 != B.get('last_t', 0) // 3600 or (12 <= now % 86400 / 3600 < 14 and B.get('last_day') != now // 86400)): continue
        T['tried'] = now
        def go(name=name, T=T):
            try: T['notes'] += step(name, now)
            except Exception as e: T['notes'].append(f'{name} error: {type(e).__name__}: {e}')
        T['th'] = threading.Thread(target=go, daemon=True); T['th'].start()
    return out


def lines(name=FIRST):
    try: B = load(name)
    except Exception as e: return [f'State file unreadable ({e}).']
    if not B: return ['Not started yet.']
    m, t, n = W.stat(B['sum']); d = max(1 / 24, (B['last_t'] - B['start']) / 86400)
    return [f"**${B['val']:,.2f}** from $1,000 ({B['val'] - W.CAP:+.2f} over {d:.1f} days), {B['trades']} settled, {len(B['pos'])} open (${sum(p['cost'] for p in B['pos']):,.0f}), {len(B['bids'])} bids standing. "
            f"All signals: {n} events settled, {m:+.2f}% a trade, t {t:.1f}. " + ('Same steps as above, bought with a waiting bid instead of the offer.' if name == FIRST else f'Like patient, but only steps with {BUSY} trades or more before 12:00 UTC, $40 an event.' if name == THIRD else 'Any step and side at 5 to 95c, bid at least 2c under the corrected last price.')]
