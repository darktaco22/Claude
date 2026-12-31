"""Question 118, step 0. python3 -I snap.py <folder>: one snapshot of all reward markets and their order books"""
import json, subprocess, sys, time
W = sys.argv[1].rstrip('/') + '/'; C = 'https://clob.polymarket.com'
def call(path, body=None):
    for k in range(3):
        a = ['curl', '-s', '-m', '40', '-A', 'research-client/1.0', C + path] + (['-H', 'Content-Type: application/json', '-d', json.dumps(body)] if body is not None else [])
        try: return json.loads(subprocess.run(a, capture_output=True, text=True, timeout=50).stdout)
        except Exception: time.sleep(5)
    return None
M, cur = [], ''
while cur != 'LTE=' and len(M) < 20000:
    d = call('/sampling-markets?next_cursor=' + cur)
    if not d or 'data' not in d: print('stopped at', len(M), str(d)[:120]); break
    M += [m for m in d['data'] if (m.get('rewards') or {}).get('rates') and not m.get('closed')]; cur = d.get('next_cursor') or 'LTE='; time.sleep(1.5)
json.dump(M, open(W + 'markets.json', 'w')); rate = lambda m: sum(r['rewards_daily_rate'] for r in m['rewards']['rates']); M.sort(key=rate, reverse=True); print('reward markets', len(M), 'paid a day in all $%.0f' % sum(map(rate, M)), 'top rates', [rate(m) for m in M[:8]])
T = [t['token_id'] for m in M for t in m['tokens'][:1]]; B = {}
for i in range(0, len(T), 200):
    d = call('/books', [{'token_id': t} for t in T[i:i + 200]])
    if not isinstance(d, list): print('books', i, str(d)[:120]); break
    for b in d: B[b['asset_id']] = dict(t=b.get('timestamp'), bids=b['bids'], asks=b['asks'])
    time.sleep(1.5)
json.dump(B, open(W + 'books.json', 'w')); print('books', len(B))
