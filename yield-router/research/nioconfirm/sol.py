"""SOL-USD minutes 10-20 to 11-30 (Coinbase). python3 -I sol.py <folder>"""
import json, subprocess, sys, time
W = sys.argv[1]; iso = lambda t: time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t)); D = {}
for a in range(1792454400, 1796083200, 300 * 60):
    for _ in range(3):
        r = subprocess.run(['curl', '-s', '-m', '20', '-A', 'research-client/1.0', f'https://api.exchange.coinbase.com/products/SOL-USD/candles?granularity=60&start={iso(a)}&end={iso(a + 299 * 60)}'], capture_output=True, text=True); time.sleep(.4)
        try: d = json.loads(r.stdout)
        except Exception: d = None
        if isinstance(d, list): break
    for c in d or []: D[c[0]] = [c[2], c[1], c[4]]
json.dump(D, open(W + '/solold.json', 'w')); print(len(D), 'of', (1796083200 - 1792454400) // 60)
