"""Question 75, step 1: portfolio histories of a random draw of Hyperliquid accounts (public data, paper research). Resumable; stops before the 2-hour cap with exit 3: run it again.
Drawn by all-time volume class only, never by profit. Public addresses: nobody is looked up, only the first 6 characters are ever printed. python3 get.py <data folder>"""
import json, os, random, sys, time, urllib.error, urllib.request
W = sys.argv[1].rstrip('/') + '/'; T0 = time.time(); os.makedirs(W + 'd', exist_ok=True); UA = {'User-Agent': 'research-client/1.0'}
def fetch(u, f):
    if not os.path.exists(W + f):
        b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=180).read(); open(W + f, 'wb').write(b); print(f, len(b) >> 20, 'MB', flush=True)
    return json.load(open(W + f))
if not os.path.exists(W + 'sample.json'):
    bad = set()
    def walk(x):
        if isinstance(x, dict):
            for k, y in x.items():
                if k == 'vaultAddress': bad.add(str(y).lower())
                elif k == 'childAddresses': bad.update(str(a).lower() for a in y or [])
                else: walk(y)
        elif isinstance(x, list):
            for y in x: walk(y)
    walk(fetch('https://stats-data.hyperliquid.xyz/Mainnet/vaults', 'vaults.json')); r = fetch('https://stats-data.hyperliquid.xyz/Mainnet/leaderboard', 'lb.json')['leaderboardRows']
    C = [(0, 1e7, 300), (1e7, 2e7, 600), (2e7, 5e7, 800), (5e7, 2e8, 800), (2e8, 1e9, 500), (1e9, 1e18, 300)]; P = [[] for _ in C]; nv = 0
    for q in r:
        a = q['ethAddress'].lower(); x = float(dict(q['windowPerformances'])['allTime']['vlm'])
        if a in bad: nv += 1; continue
        for i, (lo, hi, n) in enumerate(C):
            if lo <= x < hi: P[i].append((a, i, x))
    R = random.Random(20261229); out = []
    for p, (lo, hi, n) in zip(P, C): p.sort(); out += R.sample(p, min(n, len(p)))
    R.shuffle(out); json.dump(out, open(W + 'sample.json', 'w')); print('on the list', len(r), 'vault addresses', len(bad), 'of them on the list', nv, 'classes', [len(p) for p in P], 'drawn', len(out), flush=True)
L = json.load(open(W + 'sample.json')); F = W + 'd/pf.jsonl'; done = {json.loads(l)['a'] for l in open(F)} if os.path.exists(F) else set()
f = open(F, 'a'); n429 = 0; last = 0
for a, c, x in L:
    if a in done: continue
    if time.time() - T0 > 6900: print('RELAUNCH', len(done), 'of', len(L), '429s', n429); sys.exit(3)
    for k in range(8):
        time.sleep(max(0, last + 6.3 - time.time())); last = time.time()          # 20 weight a call: 190 a minute of the 1,200 shared with the trader
        try:
            d = json.loads(urllib.request.urlopen(urllib.request.Request('https://api.hyperliquid.xyz/info', json.dumps({'type': 'portfolio', 'user': a}).encode(), {'Content-Type': 'application/json', **UA}), timeout=30).read()); break
        except urllib.error.HTTPError as e:
            if e.code == 429: n429 += 1; time.sleep(65)
            else: time.sleep(20)
        except Exception: time.sleep(20)
    else: print('gave up', a[:6], flush=True); continue
    q = {k: v for k, v in d or [] if k in ('allTime', 'perpAllTime', 'month', 'perpMonth')}
    f.write(json.dumps({'a': a, 'c': c, 't': int(time.time() * 1000), 'h': {k: {'av': v['accountValueHistory'], 'pnl': v['pnlHistory'], 'vlm': v['vlm']} for k, v in q.items()}}, separators=(',', ':')) + '\n'); f.flush(); done.add(a)
print('DONE', len(done), '429s', n429)
