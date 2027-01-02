"""Question 146: public trades of every step. python3 get.py <out folder>   (in yield-router; uses weather_book.get with its pauses)"""
import json, os, sys, time
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'); sys.path.insert(0, B); import weather_book as W
O = sys.argv[1]; L = [json.loads(l) for l in open(B + '/live/weather_all_log.jsonl')]; A = json.load(open(B + '/live/weather_all.json')); S = [dict(x, state='settled') for x in L if x['book'] == 'all'] + [dict(x, state='open') for x in A['all']]
print('settled', sum(x['state'] == 'settled' for x in S), 'open', len(A['all']), 'account rows', sum(x['book'] == 'pos' for x in L)); ids = sorted({x['m'] for x in S}); f = O + '/markets.json'; M = json.load(open(f)) if os.path.exists(f) else {}
need = [i for i in ids if i not in M]
for i in range(0, len(need), 40):
    q = '&'.join('id=' + x for x in need[i:i + 40])
    for c in ('true', 'false'):
        for m in W.get(f'{W.G}markets?limit=100&closed={c}&{q}'): M[m['id']] = dict(c=m['conditionId'], tok=json.loads(m['clobTokenIds']), closed=m.get('closed'), pr=m.get('outcomePrices'), bid=m.get('bestBid'), ask=m.get('bestAsk'), tick=m.get('orderPriceMinTickSize'))
json.dump(M, open(f, 'w')); print('markets', len(M), 'of', len(ids), flush=True); f = O + '/trades.json'; T = json.load(open(f)) if os.path.exists(f) else {}
by = {}
for x in S: by.setdefault(x['t'] // 86400, set()).add(x['m'])
for d, m in sorted(by.items()):
    m = [x for x in sorted(m) if x in M and M[x]['c'] not in T]; since = min(x['t'] for x in S if x['t'] // 86400 == d) - 60
    for i in range(0, len(m), 5):
        cs = [M[x]['c'] for x in m[i:i + 5]]; u = f"https://data-api.polymarket.com/v2/trades?condition={','.join(cs)}&limit=500"; c = ''; R = {k: [] for k in cs}
        for page in range(40):
            r = W.get(u + c); z = r.get('data') or []
            for t in z:
                k = t.get('condition_id') or t.get('conditionId') or t.get('condition')
                if t['timestamp'] >= since and k in R: R[k].append([t['timestamp'], t['token_id'], t['side'], float(t['price']), float(t['size'])])
                elif k not in R: print('unknown condition field', list(t)); sys.exit(1)
            nx = (r.get('pagination') or {}).get('next_cursor')
            if not nx or not z or z[-1]['timestamp'] < since: break
            c = '&cursor=' + nx
        else: print('more than 40 pages', cs)
        T.update(R); json.dump(T, open(f, 'w'))
    print(time.strftime('%m-%d', time.gmtime(d * 86400)), len(m), 'markets', sum(len(v) for v in T.values()), 'trades', flush=True)
