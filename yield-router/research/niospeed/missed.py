"""Question 143, part 4: falls of SOL (1% in 15 minutes, 4 h apart) since 12-14 that were not bought. python3 -I missed.py <repo folder> <out folder>"""
import json, os, subprocess, sys, time
b, W = sys.argv[1:3]; f = W + '/solall.json'; iso = lambda t: time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t)); g = lambda t: time.strftime('%m-%d %H:%M', time.gmtime(t)); A = 1797206400; Z = int(time.time()) // 60 * 60
if not os.path.exists(f):
    D = {}
    for a in range(A, Z, 300 * 60):
        for _ in range(3):
            r = subprocess.run(['curl', '-s', '-m', '20', '-A', 'research-client/1.0', f'https://api.exchange.coinbase.com/products/SOL-USD/candles?granularity=60&start={iso(a)}&end={iso(a + 299 * 60)}'], capture_output=True, text=True); time.sleep(.4)
            try: d = json.loads(r.stdout)
            except Exception: d = None
            if isinstance(d, list): break
        for c in d or []: D[c[0]] = [c[2], c[1], c[4]]
    json.dump(D, open(f, 'w'))
D = {int(k): v for k, v in json.load(open(f)).items()}; S = json.load(open(b + '/live/live_paper.json')); N = [x for x in S['trades'] if x['sym'] == 'NIO']; print('minutes', len(D), g(min(D)), 'to', g(max(D)))
held = lambda t: any(x['t_in'] - 120 <= t <= x['t_out'] for x in N); E = []; last = 0
for m in sorted(D):
    w = [D[q][2] for q in range(m - 900, m + 60, 60) if q in D]
    if len(w) < 12 or D[m][2] > 0.99 * max(w): continue
    if m - last >= 4 * 3600 and not held(m): E.append(m); last = m
    elif held(m): last = max([last] + [x['t_in'] for x in N if x['t_in'] <= m + 120])
M = [m for m in E if not any(abs(x['t_in'] - m) < 1800 for x in N)]; near = lambda m: max([x['t_in'] for x in N if x['t_in'] <= m] or [0])
print('falls by closes while not holding', len(E), '; not bought within 30 minutes', len(M))
for m in M: print('  ', g(m), f'SOL {D[m][2]:.2f}', 'hours since the last purchase', round((m - near(m)) / 3600, 1), 'SOL 1 h later', f"{D.get(m + 3600, [0, 0, 0])[2] / D[m][2] - 1:+.1%}")
