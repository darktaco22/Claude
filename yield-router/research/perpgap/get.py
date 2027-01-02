"""Question 133: hourly premium index of the coin-months that were among the 30 busiest. Resumable, exit 3 = run it again. python3 -I get.py <hourly folder> <data folder>"""
import csv, datetime as D, glob, io, os, sys, time, urllib.error, urllib.parse, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
A, W = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/') + '/'; os.makedirs(W + 'g', exist_ok=True); T0 = time.time(); D0 = D.date(2020, 9, 1); UA = {'User-Agent': 'research-client/1.0'}
SKIP = {'USDC', 'TUSD', 'PAX', 'BUSD', 'USDS', 'USDP', 'FDUSD', 'EUR', 'GBP', 'AUD', 'DAI', 'SUSD', 'UST', 'USDE', 'USD1', 'BTCDOM', 'DEFI', 'XAU', 'XAG', 'PAXG', 'XAUT'}; DROP = set(open(A + '/../young/drop.txt').read().split())
def get(u):
    for k in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u, safe=':/?&=%'), headers=UA), timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(30 if e.code == 429 else 3 + 3 * k)
        except Exception: time.sleep(3 + 3 * k)
    raise RuntimeError('gave up')
F = [f for f in sorted(glob.glob(A + '/*USDT.npz')) if os.path.basename(f)[:-8] not in SKIP and os.path.basename(f)[:-4] not in DROP]; X = [(int(np.load(f)['a']), np.load(f)['z'][4]) for f in F]; nd = max((a + len(v)) // 24 for a, v in X); V = np.zeros((len(F), nd + 1))
for i, (a, z) in enumerate(X): v = np.zeros(nd * 24); m = min(len(v) - a, len(z)); v[a:a + m] = np.nan_to_num(z[:m]); V[i, 1:] = np.cumsum(v.reshape(nd, 24).sum(1))
top = np.zeros((len(F), nd), bool)
for d in range(30, nd): q = np.where([a // 24 + 30 <= d for a, _ in X], V[:, d] - V[:, d - 30], 0); j = np.argsort(-q, kind='stable')[:30]; top[j[q[j] > 0], d] = True
np.save(W + 'top.npy', top); open(W + 'names.txt', 'w').write('\n'.join(os.path.basename(f)[:-4] for f in F)); J = set()
for i, d in zip(*np.nonzero(top)):
    for k in (-31, 0, 2):
        if 0 <= d + k < nd: J.add((os.path.basename(F[i])[:-4], (D0 + D.timedelta(int(d + k))).strftime('%Y-%m')))
def one(x):
    s, m = x; f = f'{W}g/{s}_{m}.npy'
    if os.path.exists(f) or time.time() - T0 > 6600: return
    try:
        b = get(f'https://data.binance.vision/data/futures/um/monthly/premiumIndexKlines/{s}/1h/{s}-1h-{m}.zip'); R = []
        if b: z = zipfile.ZipFile(io.BytesIO(b)); R = [((int(r[0]) // (10 ** 6 if int(r[0]) > 10 ** 14 else 1000)) // 3600 - 18506 * 24, float(r[1]), float(r[4])) for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))) if r and r[0][:1].isdigit()]
        np.save(f + '.t.npy', np.array(R).reshape(-1, 3)); os.replace(f + '.t.npy', f)
    except Exception as e: print('later:', s, m, type(e).__name__, flush=True)
print('coins ever in', int(top.any(1).sum()), 'coin-months', len(J), flush=True)
with ThreadPoolExecutor(12) as ex: list(ex.map(one, sorted(J)))
n = sum(os.path.exists(f'{W}g/{s}_{m}.npy') for s, m in J); print(n, 'of', len(J), 'in', round(time.time() - T0), 's, empty', sum(len(np.load(f'{W}g/{s}_{m}.npy')) == 0 for s, m in J if os.path.exists(f'{W}g/{s}_{m}.npy'))); sys.exit(0 if n == len(J) else 3)
