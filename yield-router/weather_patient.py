"""Temperature markets, patient (12-29): PAPER, $1,000. Same signal and stakes as weather_book.py (12:00 UTC, side of tomorrow's temperature steps last traded at 85-97c, $20 an event), but it does
not pay the offer: it bids one tick above the best bid, checks every 5 minutes for 12 hours and is filled only by real trades of others at its price or lower, up to their size. No fee for resting bids.
Old trades (verify/wxmaker.py), somebody else buying the other side after 12:00: 87% of the signals filled, +1.41% a trade (t 5.6), last 60 days +1.36% (t 2.3), one cent worse +0.36%; paying the
offer on the same rows +0.74%. Those numbers assume the first place in the queue, therefore the bid stands one tick above everybody (on 1-cent steps that costs the whole cent). Where no tick is free it
joins the best bid and counts only trades below its price. Found after a look at the same data. Judge: 60 days and 2,500 events, at least +1.0% a trade, t above 3 and better than paying the offer."""
import json, os, random, threading, time
import weather_book as W
FILE = os.path.join(W.HERE, 'live', 'weather_patient.json'); LOG = os.path.join(W.HERE, 'live', 'weather_patient_log.jsonl'); NAME = 'temperature markets, patient'
D = 'https://data-api.polymarket.com/v2/trades'; LOW, HOURS, POLL = 0.80, 12, 300; _T = dict(th=None, notes=[], tried=0)


def load(): return json.load(open(FILE)) if os.path.exists(FILE) else {}


def save(B): json.dump(B, open(FILE + '.tmp', 'w')); os.replace(FILE + '.tmp', FILE)


def signals(end):
    f = lambda t: time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t)); out = {}
    for off in range(0, 500, 100):
        E = W.get(f'{W.G}events?tag_slug=weather&closed=false&limit=100&offset={off}&end_date_min={f(end - 600)}&end_date_max={f(end + 600)}')
        for e in E:
            if 'temperature' not in e['title'].lower(): continue
            for m in e.get('markets') or []:
                last, tok = m.get('lastTradePrice'), json.loads(m.get('clobTokenIds') or '[]')
                if m.get('closed') or not m.get('acceptingOrders', True) or last is None or len(tok) < 2 or float(m.get('volumeNum') or 0) < W.MIN_VOL: continue
                for i, q in enumerate((float(last), 1 - float(last))):
                    if W.LO - 1e-9 <= q <= W.HI + 1e-9: out.setdefault(e['id'], []).append(dict(ev=e['id'], m=m['id'], c=m['conditionId'], q=m['question'], side=('Yes', 'No')[i], tok=tok[i], oth=tok[1 - i], last=round(q, 4)))
        if len(E) < 100: break
    return out


def enter(B, now):
    """Bids for every signal at $20 an event ('all'); the account takes events in random order while the bids and open positions stay under half of it."""
    end = now // 86400 * 86400 + 86400 + 43200; S = signals(end); ev = sorted(S); random.Random(now // 86400).shuffle(ev); tied = sum(p['cost'] for p in B['pos']); k = W.STAKE * B['val']; n = 0
    for e in ev:
        acct = tied + k <= W.TIED * B['val']; tied += k * acct; n += acct
        for b in S[e]: u = 20.0 / len(S[e]); B['bids'].append(dict(b, usd=u, left=u, acct=acct, px=None, join=False, t=now, end=end))
    B['last_day'] = now // 86400; return f"[{NAME}] bids for {len(ev)} events ({n} in the account), {len(B['bids'])} steps"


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
    if B.get('poll') and any(b['px'] for b in B['bids']):
        X = trades(sorted({b['c'] for b in B['bids'] if b['px']}), B['poll'])
        for b in B['bids']:
            if not b['px']: continue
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
        if LOW <= p <= W.HI + 1e-9: b['px'] = p
    B['poll'] = t; return n


def step(now):
    B = load() or dict(start=now, val=W.CAP, real=0.0, trades=0, pos=[], all=[], sum=[], bids=[], last_day=0, last_t=0, log=[]); notes = []; hourly = now // 3600 != B['last_t'] // 3600
    if hourly and (B['pos'] or B['all']):
        d = W.settle(B, now, LOG)
        if d: notes.append(f"[{NAME}] {d} settled, account ${B['val']:,.2f}")
    if 12 <= now % 86400 / 3600 < 14 and B['last_day'] != now // 86400: notes.append(enter(B, now)); B['poll'] = 0
    if B['bids']: poll(B, int(time.time()) if B.get('poll') else now)
    B['val'] = W.CAP + B['real'] + sum(p['now'] - p['cost'] for p in B['pos'])
    if hourly: B['log'] = (B['log'] + [[now, round(B['val'], 2)]])[-24 * 120:]
    B['last_t'] = now; save(B); return notes


def tick():
    """Called every loop by the live trader; never blocks it. Every 5 minutes while bids stand, otherwise once an hour and at 12:00 UTC."""
    out, _T['notes'] = _T['notes'], []; now = int(time.time())
    if time.time() - _T['tried'] < POLL or (_T['th'] and _T['th'].is_alive()): return out
    B = load()
    if not (B.get('bids') or now // 3600 != B.get('last_t', 0) // 3600 or (12 <= now % 86400 / 3600 < 14 and B.get('last_day') != now // 86400)): return out
    _T['tried'] = now
    def go():
        try: _T['notes'] += step(now)
        except Exception as e: _T['notes'].append(f'{NAME} error: {type(e).__name__}: {e}')
    _T['th'] = threading.Thread(target=go, daemon=True); _T['th'].start(); return out


def lines():
    try: B = load()
    except Exception as e: return [f'State file unreadable ({e}).']
    if not B: return ['Not started yet.']
    m, t, n = W.stat(B['sum']); d = max(1 / 24, (B['last_t'] - B['start']) / 86400)
    return [f"**${B['val']:,.2f}** from $1,000 ({B['val'] - W.CAP:+.2f} over {d:.1f} days), {B['trades']} settled, {len(B['pos'])} open (${sum(p['cost'] for p in B['pos']):,.0f}), {len(B['bids'])} bids standing. "
            f"All signals: {n} events settled, {m:+.2f}% a trade, t {t:.1f}. Same steps as above, bought with a waiting bid instead of the offer."]
