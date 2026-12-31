"""Question 112: 5-minute bars of dollar coins from the Binance archive. python3 -I get.py <folder>"""
import io, re, subprocess, sys, time, zipfile, os
import numpy as np
from concurrent.futures import ThreadPoolExecutor
W = sys.argv[1].rstrip('/') + '/'; NAMES = 'USDC PAX USDP TUSD BUSD FDUSD USD1 RLUSD XUSD USDS USDSB USDE DAI SUSD UST'.split(); get = lambda u: subprocess.run(['curl', '-s', '-m', '60', '--retry', '2', u], capture_output=True).stdout
def one(a):
    s, f = a; b = get(f'https://data.binance.vision/data/spot/monthly/klines/{s}/5m/{f}')
    try: z = zipfile.ZipFile(io.BytesIO(b)); t = z.read(z.namelist()[0]).decode().split('\n')
    except Exception: return f, None
    o = []
    for l in t:
        q = l.split(',')
        if len(q) > 8 and q[0].isdigit(): u = int(q[0]); o.append((u // 1000000 if u > 10 ** 14 else u // 1000, float(q[3]), float(q[4]), float(q[7]), int(q[8])))
    return f, o
for n in NAMES:
    if os.path.exists(W + n + '.npy'): continue
    s = n + 'USDT'; L = sorted(set(re.findall(rf'{s}-5m-\d{{4}}-\d\d\.zip(?=<)', get(f'https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=data/spot/monthly/klines/{s}/5m/').decode())))
    with ThreadPoolExecutor(8) as ex: R = list(ex.map(one, [(s, f) for f in L]))
    bad = [f for f, o in R if o is None]; x = np.array([y for f, o in R if o for y in o]); np.save(W + n + '.npy', x); print(n, 'months', len(L), 'failed', bad, 'bars', len(x), flush=True)
