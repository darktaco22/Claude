"""Question 110: hourly candles of all Binance USDT spot coins, 2017-08 to 2020-08, dead ones included. python3 -I get.py <output folder>   Resumable, exit 3 = run it again."""
import os, re, sys
import numpy as np
O_ = sys.argv[1].rstrip('/') + '/'; os.makedirs(O_, exist_ok=True); src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../young/get.py')).read().split('def one(')[0]; sys.argv = ['x', O_]; exec(src)
A0 = int(D.datetime(2017, 8, 1, tzinfo=D.timezone.utc).timestamp()) // 3600; NH = int(D.datetime(2020, 9, 1, tzinfo=D.timezone.utc).timestamp()) // 3600 - A0
NO = set('USDC BUSD TUSD USDP PAX DAI UST USTC USDS USDSB SUSD EUR GBP AUD TRY BRL RUB UAH NGN PAXG WBTC U BKRW IDRT BIDR'.split())
def one(s):
    f = O_ + s + '.npz'
    if os.path.exists(f) or os.path.exists(f + '.none') or time.time() - T0 > 6600: return
    try:
        k = [x for x in ls(f'data/spot/monthly/klines/{s}/1h/') if x.endswith('.zip') and x[-11:-4] <= '2020-08']
        if not k: open(f + '.none', 'w').close(); return
        Z = np.full((5, NH), np.nan, np.float32)
        for x in k:
            for r in rows(x):
                i = int(r[0]) // 3600000 - A0
                if 0 <= i < NH: Z[:, i] = float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7])
        np.savez(f + '.t.npz', z=Z); os.replace(f + '.t.npz', f)
    except Exception as e: print('later:', s, type(e).__name__, flush=True)
S = [p.split('/')[-2] for p in ls('data/spot/monthly/klines/')]; S = sorted(s for s in S if s.endswith('USDT') and s[:-4] not in NO and not re.search(r'(UP|DOWN|BULL|BEAR)USDT$', s)); print('spot coins', len(S), flush=True)
with ThreadPoolExecutor(12) as ex: list(ex.map(one, S))
q = os.listdir(O_); n = len([x for x in q if x.endswith('USDT.npz')]); m = len([x for x in q if x.endswith('.none')]); print(n, 'loaded,', m, 'younger, of', len(S), 'in', round(time.time() - T0), 's'); sys.exit(0 if n + m >= len(S) else 3)
