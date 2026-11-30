"""Sample best bid / best ask every second on Hyperliquid, Lighter, Gate and Pacifica for a few coins.
Writes data/micro/books_<start>.jsonl: one line per second {t, coin: {venue: [bid, ask]}}.
Usage: python3 micro_sampler.py [seconds]   (default 600)
"""
import json, os, sys, time, urllib.request, concurrent.futures as cf

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'data', 'micro'); os.makedirs(OUT, exist_ok=True)
COINS = {'SOL': dict(hl='SOL', lt=2, gate='SOL_USDT', pac='SOL'), 'BTC': dict(hl='BTC', lt=1, gate='BTC_USDT', pac='BTC'),
         'PUMP': dict(hl='PUMP', lt=None, gate='PUMP_USDT', pac='PUMP'), 'WIF': dict(hl='WIF', lt=5, gate='WIF_USDT', pac='WIF'),
         'ZEC': dict(hl='ZEC', lt=None, gate='ZEC_USDT', pac='ZEC')}
H = {'Content-Type': 'application/json', 'User-Agent': 'research'}


def j(url, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers=H)
    return json.load(urllib.request.urlopen(req, timeout=5))


def lighter_ids():
    ob = j('https://mainnet.zklighter.elliot.ai/api/v1/orderBooks')['order_books']
    m = {o['symbol']: o['market_id'] for o in ob}
    for c, v in COINS.items(): v['lt'] = m.get(c, m.get('1000' + c))


def hl(coin):
    d = j('https://api.hyperliquid.xyz/info', {"type": "l2Book", "coin": coin})['levels']
    return float(d[0][0]['px']), float(d[1][0]['px'])


def lt(mid):
    d = j(f'https://mainnet.zklighter.elliot.ai/api/v1/orderBookOrders?market_id={mid}&limit=1')
    return float(d['bids'][0]['price']), float(d['asks'][0]['price'])


def pac(sym):
    d = j(f'https://api.pacifica.fi/api/v1/book?symbol={sym}')['data']['l']
    return float(d[0][0]['p']), float(d[1][0]['p'])


def gate_all():
    out = {}
    for t in j('https://api.gateio.ws/api/v4/futures/usdt/tickers'):
        if t.get('highest_bid') and t.get('lowest_ask'): out[t['contract']] = (float(t['highest_bid']), float(t['lowest_ask']))
    return out


def tick(pool):
    jobs = {('gate', '*'): pool.submit(gate_all)}
    for c, v in COINS.items():
        jobs[('hl', c)] = pool.submit(hl, v['hl'])
        jobs[('pac', c)] = pool.submit(pac, v['pac'])
        if v['lt'] is not None: jobs[('lt', c)] = pool.submit(lt, v['lt'])
    res = {}
    for k, f in jobs.items():
        try: res[k] = f.result(timeout=6)
        except Exception: res[k] = None
    g = res.get(('gate', '*')) or {}
    row = {}
    for c, v in COINS.items():
        row[c] = {k: res.get((k, c)) for k in ('hl', 'lt', 'pac')}
        row[c]['gate'] = g.get(v['gate'])
    return row


def main(seconds):
    lighter_ids()
    f = open(os.path.join(OUT, f'books_{int(time.time())}.jsonl'), 'w')
    end = time.time() + seconds
    with cf.ThreadPoolExecutor(16) as pool:
        while time.time() < end:
            t0 = time.time()
            f.write(json.dumps(dict(t=round(t0, 2), **tick(pool))) + '\n'); f.flush()
            time.sleep(max(0, 1 - (time.time() - t0)))
    print('done', f.name)


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 600)
