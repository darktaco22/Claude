"""Question 108: hourly candles of every Binance USDT perp coin, dead ones included. python3 -I get.py <young data folder> <output folder>   Resumable, exit 3 = run it again."""
import os, sys
import numpy as np
OUTF = sys.argv[2].rstrip('/') + '/'; YF = sys.argv[1].rstrip('/') + '/'; os.makedirs(OUTF, exist_ok=True); src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../young/get.py')).read().split('def one(')[0]; sys.argv = ['x', YF]; exec(src)
A0 = int(D.datetime(2020, 9, 1, tzinfo=D.timezone.utc).timestamp()) // 3600; NH = int(D.datetime(2026, 12, 1, tzinfo=D.timezone.utc).timestamp()) // 3600 - A0; BAD = set(open(YF + 'drop.txt').read().split())
def one(s):
    f = OUTF + s + '.npz'
    if os.path.exists(f) or time.time() - T0 > 6600: return
    try:
        k = [x for x in ls(f'data/futures/um/monthly/klines/{s}/1h/') if x.endswith('.zip') and x[-11:-4] >= '2020-09']; Z = np.full((5, NH), np.nan, np.float32)
        for x in k:
            for r in rows(x):
                t = int(r[0]); i = (t // 1000 if t > 10 ** 14 else t) // 3600000 - A0
                if 0 <= i < NH: Z[:, i] = float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7])
        g = np.where(np.isfinite(Z[3]))[0]; a, b = (g[0], g[-1] + 1) if len(g) else (0, 0); np.savez(f + '.t.npz', a=a, z=Z[:, a:b]); os.replace(f + '.t.npz', f)      # open, high, low, close, dollar volume
    except Exception as e: print('later:', s, type(e).__name__, flush=True)
S = sorted(x[:-5] for x in os.listdir(YF + 'c') if x.endswith('.json') and x[:-5] not in BAD); print('coins', len(S), flush=True)
with ThreadPoolExecutor(12) as ex: list(ex.map(one, S))
n = len([x for x in os.listdir(OUTF) if x.endswith('USDT.npz')]); print(n, 'of', len(S), 'in', round(time.time() - T0), 's'); sys.exit(0 if n >= len(S) else 3)
