"""Question 143: minute candles. python3 -I get.py <repo folder> <out folder>"""
import json, os, subprocess, sys, time
b, W = sys.argv[1:3]; S = json.load(open(b + '/live/live_paper.json')); N = [x for x in S['trades'] if x['sym'] == 'NIO']; pool = None
def curl(u):
    r = subprocess.run(['curl', '-s', '-m', '20', '-A', 'research-client/1.0', u], capture_output=True, text=True)
    try: return json.loads(r.stdout)
    except Exception: return None
iso = lambda t: time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t)); f = W + '/sol.json'; sol = json.load(open(f)) if os.path.exists(f) else {}
for x in N:
    a = int(x['t_in']) // 60 * 60 - 3600
    if str(a + 3600) in sol: continue
    d = curl(f'https://api.exchange.coinbase.com/products/SOL-USD/candles?granularity=60&start={iso(a)}&end={iso(a + 7200)}'); time.sleep(.4)
    for c in d if isinstance(d, list) else []: sol[str(c[0])] = [c[2], c[1], c[4]]
json.dump(sol, open(f, 'w')); print('SOL minutes', len(sol), flush=True)
G = 'https://api.geckoterminal.com/api/v2/networks/solana/'; M = '7SL2VnfYsChvog5oQY9Nmtqu1wceaMiQzWoqoLQpump'; f = W + '/pool.json'
if not os.path.exists(f):
    d = curl(G + f'tokens/{M}/pools'); p = [(float(q['attributes']['volume_usd']['h24']), float(q['attributes']['reserve_in_usd']), q['attributes']['address'], q['attributes']['name']) for q in d['data']]; p.sort(reverse=True); json.dump(p, open(f, 'w')); print(p[:4], flush=True); time.sleep(25)
pool = json.load(open(f))[0][2]; f = W + '/nio.json'; nio = json.load(open(f)) if os.path.exists(f) else {}; done = json.load(open(W + '/done.json')) if os.path.exists(W + '/done.json') else []
for x in N:
    k = int(x['t_in']) // 60 * 60
    if k in done: continue
    for go in range(4):
        d = curl(G + f'pools/{pool}/ohlcv/minute?aggregate=1&before_timestamp={k + 3660}&limit=100&currency=usd')
        try: L = d['data']['attributes']['ohlcv_list']; break
        except Exception: L = None; time.sleep(35)
    if L is None: print('no answer', k, flush=True); continue
    for c in L: nio[str(c[0])] = c[1:6]
    done.append(k); json.dump(nio, open(f, 'w')); json.dump(done, open(W + '/done.json', 'w')); time.sleep(25)
print('NIO minutes', len(nio), 'trades', len(done), 'of', len(N)); sys.exit(0 if len(done) == len(N) else 3)
