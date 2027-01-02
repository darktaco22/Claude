"""Question 143, fair check: all moments a faster check could have bought, also those after which SOL came back. python3 -I events.py <repo folder> <folder>"""
import json, os, subprocess, sys, time
b, W = sys.argv[1:3]; iso = lambda t: time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t)); g = lambda t: time.strftime('%m-%d %H:%M', time.gmtime(t)); A = 1796083200; f = W + '/solall.json'; D = {int(k): v for k, v in json.load(open(f)).items()}
if min(D) > A + 3600:
    for a in range(A, min(D), 300 * 60):
        r = subprocess.run(['curl', '-s', '-m', '20', '-A', 'research-client/1.0', f'https://api.exchange.coinbase.com/products/SOL-USD/candles?granularity=60&start={iso(a)}&end={iso(a + 299 * 60)}'], capture_output=True, text=True); time.sleep(.4)
        try: d = json.loads(r.stdout)
        except Exception: d = []
        for c in d if isinstance(d, list) else []: D[c[0]] = [c[2], c[1], c[4]]
    json.dump(D, open(f, 'w'))
def events(j, hi, gap=4 * 3600):
    E, last = [], 0
    for m in sorted(D):
        if m - last < gap: continue
        w = [D[q][hi] for q in range(m - 900, m + 60, 60) if q in D]
        if len(w) >= 12 and D[m][j] <= 0.99 * max(w): E.append(m); last = m
    return E
T, C = events(1, 0), events(2, 2); print(g(min(D)), 'to', g(max(D)), len(D), 'minutes; lows against highs', len(T), 'events; closes', len(C)); both = [(t, min((c for c in C if 0 <= c - t <= 4 * 3600), default=None)) for t in T]
print('touch first, then by closes after (min):', sorted((c - t) // 60 for t, c in both if c is not None)); print('touch never confirmed by closes within 4 h:', [g(t) for t, c in both if c is None]); json.dump(dict(touch=T, close=C), open(W + '/events.json', 'w'))
