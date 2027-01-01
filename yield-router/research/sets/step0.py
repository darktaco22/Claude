"""Question 121 step 0. python3 -I step0.py <folder>: all open one-winner events of Polymarket, then real books of those whose prices look too good"""
import json, subprocess, sys, time
W = sys.argv[1].rstrip('/') + '/'; last = [0.]
def get(u, body=None):
    for k in range(4):
        time.sleep(max(0, last[0] + 2.5 - time.time())); last[0] = time.time()
        a = ['curl', '-s', '--compressed', '-m', '30', '-A', 'research-client/1.0', u] + (['-H', 'Content-Type: application/json', '-d', json.dumps(body)] if body is not None else [])
        try:
            d = json.loads(subprocess.run(a, capture_output=True, text=True).stdout)
            if isinstance(d, list) or (isinstance(d, dict) and not d.get('error')): return d
        except Exception: pass
        time.sleep(5 * (k + 1))
E = {}
for off in range(0, 6000, 100):
    d = get(f'https://gamma-api.polymarket.com/events?closed=false&active=true&limit=100&offset={off}&order=volume24hr&ascending=false')
    if not d: break
    for e in d:
        if e.get('negRisk') and len(e.get('markets') or []) > 2: E[e['id']] = e
    if len(d) < 100: break
json.dump(E, open(W + 'events.json', 'w')); print('one-winner events', len(E), 'markets', sum(len(e['markets']) for e in E.values()), 'pages to', off)
m = next(iter(E.values()))['markets'][0]; print({k: m.get(k) for k in m if 'fee' in k.lower() or k in ('bestBid', 'bestAsk', 'orderMinSize', 'orderPriceMinTickSize', 'negRisk', 'negRiskOther')})
