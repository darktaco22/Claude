"""Question 109: hourly candles of Binance USDT spot coins that never had a perp. python3 -I get.py <output folder>   Resumable, exit 3 = run it again."""
import os, re, sys
import numpy as np
O_ = sys.argv[1].rstrip('/') + '/'; os.makedirs(O_, exist_ok=True); src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../young/get.py')).read().split('def one(')[0]; sys.argv = ['x', O_]; exec(src)
A0 = int(D.datetime(2020, 9, 1, tzinfo=D.timezone.utc).timestamp()) // 3600; NH = int(D.datetime(2026, 12, 1, tzinfo=D.timezone.utc).timestamp()) // 3600 - A0; core = lambda s: re.sub(r'^(1000000|10000|1000|1M)', '', s[:-4])
NO = set('USDC BUSD TUSD FDUSD USDP PAX DAI UST USTC USDS USDSB SUSD EUR GBP AUD TRY BRL RUB UAH NGN JPY AEUR EURI XUSD USD1 USDE BFUSD RLUSD USDD USDJ GUSD FRAX PYUSD PAXG XAUT WBTC WBETH BETH BNSOL WBNB BTCB U KRW USDF USAT'.split())
def one(s):
    f = O_ + s + '.npz'
    if os.path.exists(f) or time.time() - T0 > 6600: return
    try:
        k = [x for x in ls(f'data/spot/monthly/klines/{s}/1h/') if x.endswith('.zip') and x[-11:-4] >= '2020-09']; Z = np.full((5, NH), np.nan, np.float32)
        for x in k:
            for r in rows(x):
                t = int(r[0]); i = (t // 1000 if t > 10 ** 14 else t) // 3600000 - A0
                if 0 <= i < NH: Z[:, i] = float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7])
        g = np.where(np.isfinite(Z[3]))[0]; a, b = (g[0], g[-1] + 1) if len(g) else (0, 0); np.savez(f + '.t.npz', a=a, z=Z[:, a:b]); os.replace(f + '.t.npz', f)
    except Exception as e: print('later:', s, type(e).__name__, flush=True)
perp = {core(p.split('/')[-2]) for p in ls('data/futures/um/monthly/klines/') if p.split('/')[-2].endswith('USDT')}; S = [p.split('/')[-2] for p in ls('data/spot/monthly/klines/')]
S = sorted(s for s in S if s.endswith('USDT') and s[:-4] not in NO and core(s) not in perp and not re.search(r'(UP|DOWN|BULL|BEAR)USDT$', s)); print('spot coins without a perp', len(S), flush=True)
with ThreadPoolExecutor(12) as ex: list(ex.map(one, S))
n = len([x for x in os.listdir(O_) if x.endswith('USDT.npz')]); print(n, 'of', len(S), 'in', round(time.time() - T0), 's'); sys.exit(0 if n >= len(S) else 3)
