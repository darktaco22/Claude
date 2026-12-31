"""Question 78: hourly prices of Binance, Coinbase and Upbit (public, keyless; paper research). Resumable; stops before the 2-hour cap with exit 3: run it again.
python3 -I get.py <data folder> pick | binance | coinbase | upbit"""
import csv, datetime as D, io, json, os, re, sys, time, urllib.error, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
W = sys.argv[1].rstrip('/') + '/'; STEP = sys.argv[2]; T0 = time.time(); UA = {'User-Agent': 'research-client/1.0'}
for d in ('day', 'spot', 'perp', 'fund', 'cb', 'up'): os.makedirs(W + d, exist_ok=True)
V = 'https://data.binance.vision/'; S3 = 'https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix='
A = D.datetime(2021, 1, 1, tzinfo=D.timezone.utc); Z = D.datetime(2026, 12, 1, tzinfo=D.timezone.utc); a0, z0 = int(A.timestamp()), int(Z.timestamp()); H = (z0 - a0) // 3600
MONTHS = [f'{y}-{m:02d}' for y in range(2021, 2027) for m in range(1, 13) if (y, m) < (2026, 12)]
def late(): return time.time() - T0 > 6900
def get(u, tries=6):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(30 if e.code == 429 else 3 + 3 * k)
        except Exception: time.sleep(3 + 3 * k)
    raise SystemExit('gave up on ' + u.split('?')[0])
def ls(prefix):
    out, mark = [], ''
    while True:
        s = get(S3 + prefix + ('&marker=' + mark if mark else '')).decode(); out += re.findall(r'<CommonPrefixes><Prefix>([^<]+)', s) + re.findall(r'<Key>([^<]+)</Key>', s); m = re.search(r'<NextMarker>([^<]+)', s)
        if not m: return out
        mark = m.group(1)
def rows(key):
    b = get(V + key)
    if b is None: return []
    z = zipfile.ZipFile(io.BytesIO(b)); return [r for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))) if r and r[0][:1].isdigit()]
def ms(x): x = int(x); return x // 1000 if x > 10 ** 14 else x                    # the archive switched to microseconds in 2025
def coin(sym): return re.sub(r'^(1000000|10000|1000|1M)', '', sym[:-4])
def pool(f, items, n=8):
    with ThreadPoolExecutor(n) as ex: return list(ex.map(f, items))
if STEP == 'pick':
    cb = {p['base_currency']: p['status'] for p in json.loads(get('https://api.exchange.coinbase.com/products')) if p['quote_currency'] == 'USD'}
    up = {m['market'][4:] for m in json.loads(get('https://api.upbit.com/v1/market/all')) if m['market'].startswith('KRW-')}
    syms = [p.split('/')[-2] for p in ls('data/futures/um/monthly/klines/')]; syms = [s for s in syms if s.endswith('USDT') and '_' not in s]
    S = [s for s in syms if coin(s) in cb or coin(s) in up]; print('perps', len(syms), 'with a regional market', len(S), 'coinbase', len(cb), 'delisted there', sum(v != 'online' for v in cb.values()), 'upbit won markets', len(up), flush=True)
    def one(s):
        f = W + 'day/' + s + '.json'
        if not os.path.exists(f):
            have = [k for k in ls(f'data/futures/um/monthly/klines/{s}/1d/') if k.endswith('.zip') and k[-11:-4] in MONTHS]
            json.dump({str(ms(r[0]) // 1000): float(r[7]) for k in have for r in rows(k)}, open(f + '.t', 'w')); os.replace(f + '.t', f)
        return {int(k): v for k, v in json.load(open(f)).items()}
    vol = dict(zip(S, pool(one, S))); top = {}; gone = {}
    allv = {}
    for m in MONTHS[2:]:
        t = int(D.datetime(int(m[:4]), int(m[5:]), 1, tzinfo=D.timezone.utc).timestamp()); q = {s: sum(v.get(t - 86400 * i, 0) for i in range(1, 31)) for s, v in vol.items() if v.get(t - 30 * 86400)}
        top[m] = {'cb': [s for s in sorted(q, key=q.get, reverse=True) if coin(s) in cb][:50], 'up': [s for s in sorted(q, key=q.get, reverse=True) if coin(s) in up][:50]}
    json.dump(dict(top=top, cb=cb, up=sorted(up)), open(W + 'pick.json', 'w')); c = {s for x in top.values() for s in x['cb']}; u = {s for x in top.values() for s in x['up']}
    print('coins needed: coinbase', len(c), 'upbit', len(u), 'together', len(c | u)); sys.exit()
P = json.load(open(W + 'pick.json')); C = sorted({s for x in P['top'].values() for s in x['cb']}); U = sorted({s for x in P['top'].values() for s in x['up']})
def need(side):
    "hours to load per coin: the months it is among the 50, and the two months before (its own 30-day past, listing age); BTC, ETH and the dollar coin always"
    N = {}
    for m, x in P['top'].items():
        i = MONTHS.index(m)
        for s in x[side]: N.setdefault(coin(s), set()).update(range(max(0, i - 2), i + 1))
    for c in ('BTC', 'ETH', 'USDT'): N[c] = set(range(len(MONTHS)))
    st = [(int(D.datetime(int(m[:4]), int(m[5:]), 1, tzinfo=D.timezone.utc).timestamp()) - a0) // 3600 for m in MONTHS] + [H]; out = {}
    for c, k in N.items():
        for i in sorted(k):
            w = out.setdefault(c, [])
            if w and w[-1][1] == st[i]: w[-1][1] = st[i + 1]
            else: w.append([st[i], st[i + 1]])
    return out
if STEP == 'binance':
    def one(a):
        kind, s = a; f = W + kind + '/' + s + '.npz'
        if os.path.exists(f): return 0
        if late(): return 1
        name = coin(s) + 'USDT' if kind == 'spot' else s; pre = {'spot': f'data/spot/monthly/klines/{name}/1h/', 'perp': f'data/futures/um/monthly/klines/{name}/1h/', 'fund': f'data/futures/um/monthly/fundingRate/{name}/'}[kind]
        p = np.full(H, np.nan); v = np.full(H, np.nan)
        for k in [k for k in ls(pre) if k.endswith('.zip') and k[-11:-4] in MONTHS]:
            for r in rows(k):
                i = (ms(r[0]) // 1000 - a0) // 3600
                if 0 <= i < H:
                    if kind == 'fund': p[i] = float(r[2])
                    else: p[i], v[i] = float(r[4]), float(r[7])
        np.savez_compressed(f + '.t.npz', p=p, v=v); os.replace(f + '.t.npz', f); return 0
    left = sum(pool(one, [(k, s) for s in sorted(set(C) | set(U)) for k in ('perp', 'spot', 'fund')], 8)); print('RELAUNCH' if left else 'DONE binance', left); sys.exit(3 if left else 0)
if STEP == 'coinbase':
    last = 0
    for c, win in sorted(need('cb').items(), key=lambda x: (x[0] not in ('USDT', 'BTC', 'ETH'), x[0])):
        f = W + 'cb/' + c + '.npz'
        if os.path.exists(f): continue
        p = np.full(H, np.nan); v = np.full(H, np.nan)
        for i in [j for lo, hi in win for j in range(lo, hi, 300)]:
            time.sleep(max(0, last + .36 - time.time())); last = time.time(); iso = lambda n: D.datetime.fromtimestamp(a0 + n * 3600, D.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
            b = get(f'https://api.exchange.coinbase.com/products/{c}-USD/candles?granularity=3600&start={iso(i)}&end={iso(min(i + 299, H - 1))}')
            for r in json.loads(b) if b else []:
                j = (r[0] - a0) // 3600
                if 0 <= j < H: p[j], v[j] = r[4], r[5] * r[4]
        np.savez_compressed(f + '.t.npz', p=p, v=v); os.replace(f + '.t.npz', f)
        if late(): print('RELAUNCH coinbase'); sys.exit(3)
    print('DONE coinbase')
if STEP == 'upbit':
    last = 0
    for c, win in sorted(need('up').items(), key=lambda x: (x[0] not in ('USDT', 'BTC', 'ETH'), x[0])):
        f = W + 'up/' + c + '.npz'
        if os.path.exists(f): continue
        p = np.full(H, np.nan); v = np.full(H, np.nan); win = [[a0 + lo * 3600, a0 + hi * 3600] for lo, hi in win]; to = win[-1][1]
        while win:
            while win and to <= win[-1][0]:
                win.pop()
                if win: to = min(to, win[-1][1])
            if not win: break
            time.sleep(max(0, last + .22 - time.time())); last = time.time()
            b = get(f"https://api.upbit.com/v1/candles/minutes/60?market=KRW-{c}&count=200&to={D.datetime.fromtimestamp(to, D.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}"); R = json.loads(b) if b else []
            if not R: break
            for r in R:
                t = int(D.datetime.fromisoformat(r['candle_date_time_utc'] + '+00:00').timestamp()); j = (t - a0) // 3600; to = min(to, t)
                if 0 <= j < H: p[j], v[j] = r['trade_price'], r['candle_acc_trade_price']
        np.savez_compressed(f + '.t.npz', p=p, v=v); os.replace(f + '.t.npz', f)
        if late(): print('RELAUNCH upbit'); sys.exit(3)
    print('DONE upbit')
