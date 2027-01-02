"""Question 129. python3 -I get.py <folder>: coins, pools, 15-minute bars, SOL; resumable; exit 3 after 105 minutes"""
import json, os, subprocess, sys, time
W = sys.argv[1].rstrip('/') + '/'; t0 = time.time(); last = {}; GT = 'https://api.geckoterminal.com/api/v2/networks/solana/'; A, Z = 1795305600, 1798848000       # 2026-11-22, 2027-01-02
NIO = '7SL2VnfYsChvog5oQY9Nmtqu1wceaMiQzWoqoLQpump'
def get(u, gap):
    for k in range(60):
        stop()
        h = u.split('/')[2]; time.sleep(max(0, last.get(h, 0) + gap - time.time())); last[h] = time.time(); r = subprocess.run(['curl', '-s', '--compressed', '-m', '40', '-A', 'research-client/1.0', '-w', '\n%{http_code}', u], capture_output=True, text=True).stdout; body, _, code = r.rpartition('\n')
        if code == '200':
            try: return json.loads(body)
            except Exception: pass
        if code == '404': return None
        if k % 10 == 0: print('  refused', code, u[:110], flush=True)
        time.sleep(35)                                                          # the address is shared: wait calmly, never more than one request at a time
    raise SystemExit('no answer after 60 tries: nothing saved for this coin')     # a refused request must never count as 'no prices'
def stop():
    if time.time() - t0 > 6300: print('RELAUNCH'); sys.exit(3)
if not os.path.exists(W + 'sol.json'):
    s = {}
    for a in range(A - 86400, Z, 300 * 900):
        for x in get(f'https://api.exchange.coinbase.com/products/SOL-USD/candles?granularity=900&start={a}&end={min(Z, a + 299 * 900)}', .5) or []: s[x[0]] = x[4]
    json.dump(sorted(s.items()), open(W + 'sol.json', 'w')); print('SOL bars', len(s), flush=True)
if not os.path.exists(W + 'coins.json'):
    U = {}; J = 'https://lite-api.jup.ag/tokens/v2/'
    for p in ['toptraded/24h?limit=100', 'toporganicscore/24h?limit=100', f'search?query={NIO}'] + [f'search?query={q}' for q in ('bear', 'crash', 'short', 'inverse', 'dump', 'down', 'rekt', 'red')]:
        for d in get(J + p, 3) or []: U[d['id']] = d
    out = []
    for i, d in U.items():
        g = set(d.get('tags') or []); v = (d.get('stats24h') or {}).get('buyVolume', 0) + (d.get('stats24h') or {}).get('sellVolume', 0); c = (d.get('firstPool') or {}).get('createdAt') or '2099'
        if i != NIO and (c > '2026-11-03' or (d.get('liquidity') or 0) < 80000 or v < 30000 or g & {'lst', 'stable', 'stables', 'xstocks', 'stocks', 'ondo', 'bridged'} or .97 < (d.get('usdPrice') or 0) < 1.03 or i == 'So11111111111111111111111111111111111111112' or 'SOL' in d['symbol'].upper() or 'BTC' in d['symbol'].upper() or 'ETH' in d['symbol'].upper() or 'USD' in d['symbol'].upper()): continue
        out.append(dict(id=i, sym=d['symbol'], name=d['name'], liq=d.get('liquidity'), vol=v, born=c, org=d.get('organicScore') or 0))
    out.sort(key=lambda d: (d['id'] != NIO, -d['vol'])); out = out[:50]; print(len(U), 'seen,', len(out), 'kept', [d['sym'] for d in out], flush=True)
    for k in range(0, len(out), 25):
        r = get(GT + 'tokens/multi/' + ','.join(d['id'] for d in out[k:k + 25]) + '?include=top_pools', 25); P = {p['id']: p for p in r.get('included', [])}
        for t in r['data']:
            d = next(x for x in out if x['id'] == t['attributes']['address']); L = [P[x['id']] for x in t['relationships']['top_pools']['data'] if x['id'] in P]; L.sort(key=lambda p: -float(p['attributes'].get('reserve_in_usd') or 0))
            for p in L:
                b, q = (p['relationships'][s]['data']['id'].split('_', 1)[1] for s in ('base_token', 'quote_token')); o = q if b == d['id'] else b
                if o in ('So11111111111111111111111111111111111111112', 'EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v', 'Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB'): d.update(pool=p['attributes']['address'], side='base' if b == d['id'] else 'quote', sol=o.startswith('So1')); break
    json.dump([d for d in out if d.get('pool')], open(W + 'coins.json', 'w')); print('with a pool', sum('pool' in d for d in out), flush=True)
os.makedirs(W + 'bars', exist_ok=True)
for d in json.load(open(W + 'coins.json')):
    f = W + 'bars/' + d['id'] + '.json'
    if os.path.exists(f): continue
    b, end = {}, Z
    while end > A:
        stop(); r = get(GT + f"pools/{d['pool']}/ohlcv/minute?aggregate=15&limit=1000&currency=token&token={d['side']}&before_timestamp={end}", 25); L = ((r or {}).get('data') or {}).get('attributes', {}).get('ohlcv_list') or []
        if not L: break
        b.update({x[0]: x[4] for x in L}); m = min(x[0] for x in L)
        if m >= end: break
        end = m
    json.dump(sorted(b.items()), open(f, 'w')); print(d['sym'], len(b), flush=True)
print('DONE')
