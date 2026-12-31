"""Question 75, step 2: fills of the candidate accounts (public data). Resumable, exit 3 = run it again. python3 -I fills.py <data folder>"""
import json, os, sys, time, urllib.error, urllib.request
W = sys.argv[1].rstrip('/') + '/'; T0 = time.time(); os.makedirs(W + 'f', exist_ok=True); U = json.load(open(W + 'cand.json'))['union']; F0 = 1727740800000; last = [0, 0]; n429 = 0      # from 2024-10-01
def post(q):
    global n429
    for k in range(8):
        time.sleep(max(0, last[0] + last[1] - time.time())); last[0] = time.time()
        try: r = json.loads(urllib.request.urlopen(urllib.request.Request('https://api.hyperliquid.xyz/info', json.dumps(q).encode(), {'Content-Type': 'application/json', 'User-Agent': 'research-client/1.0'}), timeout=60).read()); last[1] = max(6, (20 + len(r) / 20) / 290 * 60); return r       # under 300 weight a minute
        except urllib.error.HTTPError as e:
            if e.code == 429: n429 += 1; time.sleep(65)
            else: time.sleep(20)
        except Exception: time.sleep(20)
    return None
def hold(x):
    "median hours of the closed positions, and how many"
    op, D = {}, []
    for y in sorted(x, key=lambda y: (y['time'], y['tid'])):
        a = float(y['startPosition']); b = a + (1 if y['side'] == 'B' else -1) * float(y['sz']); c = y['coin']
        if abs(b) < 1e-9 * max(1, abs(a)) or a * b < 0:
            if c in op: D.append((y['time'] - op.pop(c)) / 36e5)
            if a * b < 0: op[c] = y['time']
        elif abs(a) < 1e-12: op[c] = y['time']
    D.sort(); return (D[len(D) // 2] if D else 1e9), len(D)
keep = ('coin', 'px', 'sz', 'side', 'time', 'startPosition'); fast = 0
for i, a in enumerate(U):
    f = W + 'f/' + str(i) + '.json'
    if os.path.exists(f): continue
    if time.time() - T0 > 6800: print('RELAUNCH', len(os.listdir(W + 'f')), 'of', len(U), '429s', n429); sys.exit(3)
    x = post({'type': 'userFills', 'user': a, 'aggregateByTime': True})
    if x is None: print('gave up on one', flush=True); continue
    span = (max(y['time'] for y in x) - min(y['time'] for y in x)) / 864e5 if x else 0; R = {}
    if len(x) >= 2000 and span < 20: json.dump({'a': a, 'fast': span, 'x': []}, open(f, 'w')); continue               # 100 fills a day or more: not a slow account
    for y in x: R[(y['tid'], y['time'])] = y
    h, k = hold(x)
    if len(x) >= 2000 and k >= 20 and h < 6: json.dump({'a': a, 'fast': span, 'x': []}, open(f, 'w')); continue               # 12-31 11:05: clearly fast, the rest of its history is not needed (of the first 32 accounts none of these was slow over its whole history)
    if len(x) >= 2000:
        s = F0; end = min(y['time'] for y in x)
        for _ in range(6):
            z = post({'type': 'userFillsByTime', 'user': a, 'startTime': s, 'endTime': end, 'aggregateByTime': True}) or []
            for y in z: R[(y['tid'], y['time'])] = y
            if len(z) < 2000: break
            s = max(y['time'] for y in z) + 1
    json.dump({'a': a, 'fast': None, 'x': [[y[k] for k in keep] for y in sorted(R.values(), key=lambda y: (y['time'], y['tid']))]}, open(f + '.t', 'w')); os.replace(f + '.t', f)
print('DONE', len(os.listdir(W + 'f')), '429s', n429)
