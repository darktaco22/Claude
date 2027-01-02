"""Temperature markets (12-29): PAPER, $1,000. Every day at 12:00 UTC it buys, at the real offers on Polymarket's public book, the side of tomorrow's 'highest / lowest temperature' steps
that costs 85 to 97 cents (nearly always No on one step). $20 for each $1,000 per event, split over its steps, at most half the account tied up, events in random order.
Lead of bots/predmkt, own check verify/wx.py on 9,049 events: +0.80% a trade at the first offer (last 60 days +1.00%), +0.07% at the dearest fill of that hour, -0.31% one cent worse.
So it hangs on one cent, which only real offers can settle. Every qualifying offer is also logged on paper ('all'), not only the ones the account takes. Judge: 60 days and 2,500 events,
at least +1.0% a trade and t above 3, otherwise out.
STOPPED 12-29 17:50: that lead came from a table without the steps that ended above $20,000 of volume (known only later; favourites lose 13% there). On every step of 268 days (bots/wxwhen, verify/leak2.py):
+0.43% (t 2.0) at the first offer, +0.24% (t 1.1) with a waiting bid. No new buys; open steps are paid out. Read-only public calls (gamma-api, clob); no orders. Run by live_paper.py in a background thread."""
import gzip, json, os, random, threading, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE, 'live', 'weather.json'); LOG = os.path.join(HERE, 'live', 'weather_log.jsonl')
NAME = 'temperature markets'; OPEN = False; CAP, STAKE, TIED, LO, HI, MIN_VOL = 1000.0, 0.02, 0.5, 0.85, 0.97, 100.0
G, C = 'https://gamma-api.polymarket.com/', 'https://clob.polymarket.com/'; _T = dict(th=None, notes=[], tried=0)


def load():
    return json.load(open(FILE)) if os.path.exists(FILE) else {}


def save(B):
    json.dump(B, open(FILE + '.tmp', 'w')); os.replace(FILE + '.tmp', FILE)


def get(url, data=None):
    for i in range(4):
        time.sleep(1.1)
        try:
            r = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None, headers=dict({'User-Agent': 'research-client/1.0', 'Accept': 'application/json', 'Accept-Encoding': 'gzip'}, **({'Content-Type': 'application/json'} if data is not None else {})))
            x = urllib.request.urlopen(r, timeout=20); b = x.read(); return json.loads(gzip.decompress(b) if x.headers.get('Content-Encoding') == 'gzip' else b)      # big pages come compressed only
        except Exception:
            if i == 3: raise
            time.sleep(4 * (i + 1))


def offers(end):
    """[(event id, title, market id, question, side, last price, token, fee rate, gap)] of the temperature steps ending at `end` whose side was last traded and is offered at 85-97c."""
    f = lambda t: time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t)); out = []
    for off in range(0, 500, 100):
        E = get(f'{G}events?tag_slug=weather&closed=false&limit=100&offset={off}&end_date_min={f(end - 600)}&end_date_max={f(end + 600)}')
        for e in E:
            if 'temperature' not in e['title'].lower(): continue
            for m in e.get('markets') or []:
                bid, ask, last, tok = m.get('bestBid'), m.get('bestAsk'), m.get('lastTradePrice'), json.loads(m.get('clobTokenIds') or '[]')
                if m.get('closed') or not m.get('acceptingOrders', True) or last is None or len(tok) < 2 or float(m.get('volumeNum') or 0) < MIN_VOL: continue
                fee = float((m.get('feeSchedule') or {}).get('rate') or 0)
                for side, q, a, t in (('Yes', float(last), ask, tok[0]), ('No', 1 - float(last), None if bid is None else 1 - float(bid), tok[1])):
                    if a is not None and LO - 1e-9 <= q <= HI + 1e-9 and LO - .02 <= float(a) <= HI + .02:
                        out.append((e['id'], e['title'], m['id'], m['question'], side, round(q, 4), t, fee, None if bid is None or ask is None else round(float(ask) - float(bid), 4)))
        if len(E) < 100: return out
    return out


def fill(asks, usd, rate):
    """Walk the offers up to 97c for `usd` (fee included): (shares, $ spent with fee, average price without fee)."""
    n = cost = gross = 0.0
    for p, z in asks:
        if p > HI + 1e-9 or usd - cost < 0.01: break
        c = p + rate * p * (1 - p); k = min(z, (usd - cost) / c); n += k; cost += k * c; gross += k * p
    return n, cost, gross / n if n else 0.0


def room(B, now):
    """(money in markets still running, free cash). 12-29: yesterday's markets end at 12:00 too but pay out hours later; counted as tied up they would have blocked every second day."""
    return sum(p['cost'] for p in B['pos'] if p['end'] > now), CAP + B['real'] - sum(p['cost'] for p in B['pos'])


def enter(B, now):
    end = now // 86400 * 86400 + 86400 + 43200; O = offers(end); bk = {}
    for i in range(0, len(O), 80):
        for x in get(C + 'books', [{'token_id': o[6]} for o in O[i:i + 80]]): bk[x['asset_id']] = sorted((float(a['price']), float(a['size'])) for a in x.get('asks') or [])
    S = {}
    for o in O:
        a = bk.get(o[6]) or []
        if a and LO - 1e-9 <= a[0][0] <= HI + 1e-9: S.setdefault(o[0], []).append((o, a))
    ev = sorted(S); random.Random(now // 86400).shuffle(ev); tied, free = room(B, now); n = 0
    for e in ev:
        for book, usd in (('all', 20.0), ('pos', STAKE * B['val'])):
            if book == 'pos' and (tied + usd > TIED * B['val'] or usd > free): continue
            for o, a in S[e]:
                sh, cost, avg = fill(a, usd / len(S[e]), o[7])
                if cost < 1: continue
                B[book].append(dict(ev=e, m=o[2], q=o[3], side=o[4], last=o[5], offer=a[0][0], paid=round(avg, 4), gap=o[8], sh=round(sh, 4), cost=round(cost, 4), t=now, end=end, now=round(cost, 4)))
                if book == 'pos': tied += cost; free -= cost
            n += book == 'pos'
    B['last_day'] = now // 86400; return f'[{NAME}] {len(ev)} events with an offer at 85-97c, {n} bought at the offer, ${tied:,.0f} tied up'


def settle(B, now, log=None):
    ids = sorted({p['m'] for k in ('pos', 'all') for p in B[k]}); M = {}
    for i in range(0, len(ids), 50):
        q = '&'.join('id=' + x for x in ids[i:i + 50])
        for closed in ('true', 'false'):
            for m in get(f'{G}markets?limit=100&closed={closed}&{q}'): M[m['id']] = m
    done = 0
    for k in ('pos', 'all'):
        keep = []
        for p in B[k]:
            m = M.get(p['m']); pr = json.loads((m or {}).get('outcomePrices') or '[]')
            if len(pr) < 2: keep.append(p); continue
            x = float(pr[p['side'] == 'No'])
            if m.get('closed') and x in (0.0, 0.5, 1.0):
                g = p['sh'] * x - p['cost']; row = dict(p, book=k, won=x, r=round(g / p['cost'], 5), closed=now); row.pop('now')
                if k == 'pos': B['real'] += g; B['trades'] += 1; done += 1
                else: B['sum'].append([p['ev'], p['t'] // 86400, round(g / p['cost'], 5), round(p['cost'], 2)]); open(log or LOG, 'a').write(json.dumps(row) + '\n')
            else:
                q = m.get('bestBid') if p['side'] == 'Yes' else None if m.get('bestAsk') is None else 1 - float(m['bestAsk'])
                p['now'] = round(p['sh'] * x, 4); p['low'] = round(p['sh'] * (x if m.get('closed') else float(q or 0)), 4); keep.append(p)      # low: what the best bid would pay now
        B[k] = keep
    B['val'] = CAP + B['real'] + sum(p['now'] - p['cost'] for p in B['pos']); return done


def step(now):
    B = load() or dict(start=now, val=CAP, real=0.0, trades=0, pos=[], all=[], sum=[], last_day=0, last_t=0, log=[]); notes = []
    if B['pos'] or B['all']:
        d = settle(B, now)
        if d: notes.append(f"[{NAME}] {d} settled, account ${B['val']:,.2f}")
    if OPEN and 12 <= now % 86400 / 3600 < 14 and B['last_day'] != now // 86400: notes.append(enter(B, now)); B['val'] = CAP + B['real'] + sum(p['now'] - p['cost'] for p in B['pos'])
    B['last_t'] = now; B['log'] = (B['log'] + [[now, round(B['val'], 2)]])[-24 * 120:]; save(B); return notes


def tick():
    """Called every loop by the live trader; never blocks it. Works once an hour, at 12:00 UTC at once."""
    out, _T['notes'] = _T['notes'], []; now = int(time.time()); B = load() if time.time() - _T['tried'] > 300 else None
    if B is None or (_T['th'] and _T['th'].is_alive()): return out
    due = now // 3600 != B.get('last_t', 0) // 3600 or (OPEN and 12 <= now % 86400 / 3600 < 14 and B.get('last_day') != now // 86400)
    if not due: return out
    _T['tried'] = now
    def go():
        try: _T['notes'] += step(now)
        except Exception as e: _T['notes'].append(f'{NAME} error: {type(e).__name__}: {e}')
    _T['th'] = threading.Thread(target=go, daemon=True); _T['th'].start(); return out


def stat(rows):
    """Mean per event in % (steps of one event weighted by the money in them), t with the days as clusters, events."""
    E = {}
    for e, d, r, c in rows: E.setdefault((d, e), []).append((r, c))
    X = {k: sum(r * c for r, c in v) / sum(c for _, c in v) for k, v in E.items()}; n = len(X)
    if n < 2: return 0.0, 0.0, n
    m = sum(X.values()) / n; D = {}
    for (d, _), r in X.items(): D[d] = D.get(d, 0) + r - m
    s = sum(v * v for v in D.values()) ** .5 / n; return 100 * m, m / s if s > 0 and len(D) > 2 else 0.0, n


def lines():
    try: B = load()
    except Exception as e: return [f'State file unreadable ({e}).']
    if not B: return ['Not started yet.']
    m, t, n = stat(B['sum']); d = max(1 / 24, (B['last_t'] - B['start']) / 86400)
    return [('' if OPEN else 'STOPPED 12-29 (no edge on complete data), open steps are paid out. ') + f"**${B['val']:,.2f}** from $1,000 ({B['val'] - CAP:+.2f} over {d:.1f} days), {B['trades']} settled, {len(B['pos'])} open (${sum(p['cost'] for p in B['pos']):,.0f}). "
            f"All qualifying offers: {n} events settled, {m:+.2f}% a trade, t {t:.1f}. Tomorrow's temperature steps bought at 85-97c at the real offer."]
