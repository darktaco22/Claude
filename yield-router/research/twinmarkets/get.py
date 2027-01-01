"""Question 122: candles and funding of both sides. python3 -I get.py <folder>; resumable, under 300 weight a minute"""
import json, os, subprocess, sys, time
W = sys.argv[1].rstrip('/') + '/'; C = [f'{d}:{s}' for s in 'NVDA SNDK SOXL NBIS DRAM TSLA MSFT SKHX'.split() for d in ('io', 'xyz')] + ['PAXG', 'xyz:GOLD']; now = int(time.time() * 1000); FROM = now - 200 * 86400000
def q(b):
    for k in range(5):
        try:
            d = json.loads(subprocess.run(['curl', '-s', '-m', '25', '-H', 'Content-Type: application/json', '-d', json.dumps(b), 'https://api.hyperliquid.xyz/info'], capture_output=True, text=True).stdout)
            if isinstance(d, list): return d
        except Exception: pass
        time.sleep(65)
    return []
start = {}
for c in C:
    f = W + c.replace(':', '_') + '.json'; s = c.split(':')[-1]
    if os.path.exists(f): start.setdefault(s, json.load(open(f))['from']); continue
    K = q(dict(type='candleSnapshot', req=dict(coin=c, interval='1h', startTime=start.get(s, FROM), endTime=now))); a = K[0]['t'] if K else now; start.setdefault(s, a); time.sleep(20); F = []; t = a
    while True:
        r = q(dict(type='fundingHistory', coin=c, startTime=t)); F += r; time.sleep(10)
        if len(r) < 500: break
        t = r[-1]['time'] + 1
    json.dump(dict({'from': a}, k={str(x['t'] // 1000): (float(x['c']), float(x['v'])) for x in K}, f={str(x['time'] // 3600000 * 3600): float(x['fundingRate']) for x in F}), open(f, 'w')); print(c, len(K), 'hours', len(F), 'funding, from', time.strftime('%Y-%m-%d', time.gmtime(a / 1000)), flush=True)
print('DONE')
