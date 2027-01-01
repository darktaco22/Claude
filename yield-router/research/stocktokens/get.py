"""Question 119: hourly candles of stock tokens (GeckoTerminal) and their perps (Hyperliquid). python3 -I get.py <folder>; resumable; exit 3 after 100 minutes"""
import json, os, subprocess, sys, time
W = sys.argv[1].rstrip('/') + '/'; T = 'TSLA NVDA SPY QQQ MSTR CRCL HOOD GOOGL AAPL COIN AMZN META PLTR AMD'.split(); PERP = dict(SPY='SP500', QQQ='XYZ100'); t0 = time.time(); last = [0.]
def gt(path):
    for k in range(4):
        time.sleep(max(0, last[0] + 25 - time.time())); last[0] = time.time()
        try:
            d = json.loads(subprocess.run(['curl', '-s', '-m', '25', '-A', 'research-client/1.0', 'https://api.geckoterminal.com/api/v2' + path], capture_output=True, text=True).stdout)
            if 'data' in d: return d['data']
        except Exception: pass
        time.sleep(40 * (k + 1))
def hl(body):
    for k in range(4):
        try:
            d = json.loads(subprocess.run(['curl', '-s', '-m', '25', '-H', 'Content-Type: application/json', '-d', json.dumps(body), 'https://api.hyperliquid.xyz/info'], capture_output=True, text=True).stdout)
            if isinstance(d, list): return d
        except Exception: pass
        time.sleep(65)
for s in T:
    if time.time() - t0 > 6000: print('RELAUNCH'); sys.exit(3)
    if os.path.exists(W + s + '.json'): continue
    P = gt(f'/search/pools?query={s}x&network=solana') or []; c = []
    for p in P:
        a = p['attributes']; n = a['name'].split(' / ')
        if n[0] == s + 'x' and n[1].split()[0] in ('USDC', 'USDT', 'SOL'): c.append((float(a.get('reserve_in_usd') or 0), float((a.get('volume_usd') or {}).get('h24') or 0), a['address'], a['name'], p['relationships']['base_token']['data']['id']))
    c.sort(key=lambda x: -x[1]); print(s, [(round(x[0]), round(x[1]), x[3]) for x in c[:4]], flush=True)
    if not c: json.dump(dict(pool=None), open(W + s + '.json', 'w')); continue
    best = c[0]; O = {}; before = int(time.time())
    for k in range(9):
        d = gt(f'/networks/solana/pools/{best[2]}/ohlcv/hour?aggregate=1&limit=1000&currency=usd&token=base&before_timestamp={before}'); L = ((d or {}).get('attributes') or {}).get('ohlcv_list') or []
        for q in L: O[q[0]] = q[1:]
        if len(L) < 900: break
        before = min(q[0] for q in L)
    m = 'xyz:' + PERP.get(s, s); now = int(time.time() * 1000); K = hl(dict(type='candleSnapshot', req=dict(coin=m, interval='1h', startTime=now - 5000 * 3600000, endTime=now))) or []; F = []; st = now - 210 * 86400000
    for k in range(12):
        f = hl(dict(type='fundingHistory', coin=m, startTime=st)) or []; F += f; time.sleep(3)
        if len(f) < 500: break
        st = f[-1]['time'] + 1
    json.dump(dict(pool=best, token=O, perp={str(q['t'] // 1000): (float(q['o']), float(q['c']), float(q['v'])) for q in K}, funding={str(q['time'] // 3600000 * 3600): float(q['fundingRate']) for q in F}), open(W + s + '.json', 'w')); print('  token hours', len(O), 'perp hours', len(K), 'funding', len(F), flush=True)
print('DONE')
