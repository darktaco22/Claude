"""NIO minutes from 10-21 to 11-30 (GeckoTerminal, 1,000 a call, 45 s apart). python3 -I allnio.py <folder>; exit 3 = run again"""
import json, os, subprocess, sys, time
W = sys.argv[1]; pool = json.load(open(W + '/pool.json'))[0][2]; f = W + '/nioold.json'; s = json.load(open(f)) if os.path.exists(f) else dict(before=1796083200, bars={}); bad = 0
while s['before'] > 1792540800:
    r = subprocess.run(['curl', '-s', '-m', '30', '-A', 'research-client/1.0', f"https://api.geckoterminal.com/api/v2/networks/solana/pools/{pool}/ohlcv/minute?aggregate=1&before_timestamp={s['before']}&limit=1000&currency=usd"], capture_output=True, text=True)
    try: L = json.loads(r.stdout)['data']['attributes']['ohlcv_list']
    except Exception:
        bad += 1; print('refused', bad, r.stdout[:100], flush=True)
        if bad > 15: sys.exit(3)
        time.sleep(90); continue
    if not L or min(c[0] for c in L) >= s['before']: break            # nothing older
    for c in L: s['bars'][str(c[0])] = c[1:6]
    s['before'] = min(c[0] for c in L); json.dump(s, open(f, 'w')); print(time.strftime('%m-%d %H:%M', time.gmtime(s['before'])), len(s['bars']), flush=True); time.sleep(45)
print('done', len(s['bars']))
