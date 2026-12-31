"""Question 118, step 1: records the books of the chosen markets once a minute and all their trades every 10 minutes. python3 -I rec.py <folder>. Stops after 6,600 s with exit 3 (run again); exit 0 after 5 days."""
import gzip, json, os, subprocess, sys, time
W = sys.argv[1].rstrip('/') + '/'; O = json.load(open(W + 'chosen.json')); T = [o['id'] for o in O]; near = {o['id']: o['v'] + .03 for o in O}; t0 = time.time(); F = W + 'first.txt'; bad = 0
if not os.path.exists(F): open(F, 'w').write(str(t0))
first = float(open(F).read()); lt = 0
def get(url, body=None):
    a = ['curl', '-s', '-m', '20', '-A', 'research-client/1.0', url] + (['-H', 'Content-Type: application/json', '-d', json.dumps(body)] if body is not None else [])
    try: return json.loads(subprocess.run(a, capture_output=True, text=True, timeout=25).stdout)
    except Exception: return None
def write(name, rows):
    with gzip.open(W + 'rec/' + time.strftime(name + '_%Y%m%d_%H', time.gmtime()) + '.jsonl.gz', 'at') as f: f.write(''.join(json.dumps(r, separators=(',', ':')) + '\n' for r in rows))
def trades():
    seen = json.load(open(W + 'seen.json')) if os.path.exists(W + 'seen.json') else {}; rows = []; ok = True
    for i in range(0, len(O), 20):
        c = ','.join(o['cond'] for o in O[i:i + 20]); cur = ''; since = seen.get(str(i), time.time() - 900); new = since
        for page in range(12):
            for k in range(3):
                d = get('https://data-api.polymarket.com/v2/trades?limit=500&condition_id=' + c + cur); time.sleep(4 + 8 * k)
                if isinstance(d, dict) and 'data' in d: break
            if not isinstance(d, dict) or 'data' not in d: ok = False; time.sleep(20); break
            x = [q for q in d['data'] if q['timestamp'] > since]; rows += [(q['timestamp'], q['token_id'], q['side'], q['price'], q['size'], q.get('transaction_hash', '')[:14]) for q in x]; new = max([new] + [q['timestamp'] for q in x]); nx = (d.get('pagination') or {}).get('next_cursor')
            if len(x) < len(d['data']) or not nx: seen[str(i)] = new; break
            cur = '&cursor=' + nx
        else: seen[str(i)] = new; ok = False
    write('trades', rows); json.dump(seen, open(W + 'seen.json', 'w')); return len(rows), ok
while time.time() - t0 < 6600:
    if time.time() - first > 5 * 86400: print('DONE'); sys.exit(0)
    m = time.time(); d = get('https://clob.polymarket.com/books', [{'token_id': t} for t in T]); rows = []
    if isinstance(d, list):
        for b in d:
            t = b['asset_id']; bid = sorted(((float(x['price']), float(x['size'])) for x in b['bids']), reverse=True); ask = sorted((float(x['price']), float(x['size'])) for x in b['asks'])
            if t not in near: continue
            lo, hi = (bid[0][0] if bid else 0), (ask[0][0] if ask else 1); mid = (lo + hi) / 2; rows.append((round(m), T.index(t), [(p, round(s)) for p, s in bid if p >= mid - near[t]][:60], [(p, round(s)) for p, s in ask if p <= mid + near[t]][:60]))
        write('books', rows); bad = 0
    else: bad += 1; time.sleep(min(300, 20 * bad))
    if time.time() - lt > 600: lt = time.time(); n, ok = trades(); print(time.strftime('%m-%d %H:%M', time.gmtime()), 'books', len(rows), 'trades', n, '' if ok else 'INCOMPLETE', flush=True)
    time.sleep(max(1, 60 - (time.time() - m)))
print('RELAUNCH'); sys.exit(3)
