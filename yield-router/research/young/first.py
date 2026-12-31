"""Question 106: first month of every coin on Binance spot (file names of the public archive only). python3 -I first.py <data folder>"""
import json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
sys.argv = [sys.argv[0], sys.argv[1]]; src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'get.py')).read().split('def rows(')[0]; exec(src)
core = lambda s: re.sub(r'^(1000000|10000|1000|1M)', '', s[:-4]); f = W + 'first.json'; R = json.load(open(f)) if os.path.exists(f) else {}
S = [p.split('/')[-2] for p in ls('data/futures/um/monthly/klines/')]; C = sorted({core(s) for s in S if s.endswith('USDT') and '_' not in s} - set(R)); have = {p.split('/')[-2] for p in ls('data/spot/monthly/klines/')}
def one(c):
    m = []
    for q in ('USDT', 'BTC', 'BUSD'):
        if c + q in have:
            k = re.findall(r'-1d-(\d{4}-\d\d)\.zip', (get(S3 + f'data/spot/monthly/klines/{c}{q}/1d/&max-keys=4') or b'').decode())
            if k: m.append(min(k))
    return c, min(m) if m else None
with ThreadPoolExecutor(10) as ex:
    for i, (c, m) in enumerate(ex.map(one, C)):
        R[c] = m
        if i % 50 == 49: json.dump(R, open(f, 'w'))
json.dump(R, open(f, 'w')); print(len(R), 'coins,', sum(v is not None for v in R.values()), 'with a spot market; before 2021:', sum(v is not None and v < '2021' for v in R.values()))
