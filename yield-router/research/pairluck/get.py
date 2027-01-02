"""Question 139: all hourly candles of the pair names, one name every 22 s (Hyperliquid weight under 300 a minute). python3 get.py <folder>"""
import json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); import chip_pairs as C
W = sys.argv[1]; now = int(time.time()) // 3600 * 3600
for n in C.COINS:
    f = f'{W}/{n}.json'
    if os.path.exists(f): continue
    t = time.time(); d = C.post({'type': 'candleSnapshot', 'req': {'coin': 'xyz:' + n, 'interval': '1h', 'startTime': (now - 4990 * 3600) * 1000, 'endTime': now * 1000}}, 40)
    if isinstance(d, list) and d: json.dump({int(c['t']) // 1000: float(c['c']) for c in d if int(c['t']) // 1000 < now}, open(f, 'w')); print(n, len(d), time.strftime('%m-%d', time.gmtime(int(d[0]['t']) / 1000)), flush=True)
    else: print('later:', n, flush=True)
    time.sleep(max(0, 22 - (time.time() - t)))
sys.exit(0 if all(os.path.exists(f'{W}/{n}.json') for n in C.COINS) else 3)
