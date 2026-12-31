"""Question 100: first candles on Upbit / Coinbase, and the hourly perp prices still missing. python3 -I get.py <regions data folder> upbit | coinbase | perp"""
import csv, datetime as D, io, json, os, re, sys, time, urllib.error, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
W = sys.argv[1].rstrip('/') + '/'; STEP = sys.argv[2]; UA = {'User-Agent': 'research-client/1.0'}; coin = lambda s: re.sub(r'^(1000000|10000|1000|1M)', '', s[:-4]); S = sorted(f[:-5] for f in os.listdir(W + 'day') if f.endswith('.json')); C = sorted({coin(s) for s in S}); P = json.load(open(W + 'pick.json')); last = [0]
def get(u, gap=0):
    for k in range(6):
        if gap: time.sleep(max(0, last[0] + gap - time.time())); last[0] = time.time()
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(30 if e.code == 429 else 3 + 3 * k)
        except Exception: time.sleep(3 + 3 * k)
    raise SystemExit('gave up')
if STEP == 'upbit':
    out = {}; up = set(P['up']); q = lambda kind, c, n, to: json.loads(get(f'https://api.upbit.com/v1/candles/{kind}?market=KRW-{c}&count={n}&to={to}', .23) or b'[]')
    for c in C:
        if c not in up: continue
        m = q('months', c, 200, '2027-01-01T00:00:00Z')
        if not m: continue
        t = D.datetime.fromisoformat(m[-1]['candle_date_time_utc']); d = q('days', c, 40, (t + D.timedelta(35)).strftime('%Y-%m-%dT%H:%M:%SZ')); t = D.datetime.fromisoformat(d[-1]['candle_date_time_utc']); h = q('minutes/60', c, 30, (t + D.timedelta(1)).strftime('%Y-%m-%dT%H:%M:%SZ')); out[c] = h[-1]['candle_date_time_utc']
    json.dump(out, open(W + 'first_up.json', 'w')); print('upbit first candles', len(out))
if STEP == 'coinbase':
    out = {}
    for c in C:
        if c not in P['cb']: continue
        a = D.datetime(2021, 1, 1)
        while a < D.datetime(2026, 12, 1):
            b = get(f"https://api.exchange.coinbase.com/products/{c}-USD/candles?granularity=86400&start={a.isoformat()}Z&end={(a + D.timedelta(299)).isoformat()}Z", .37); r = json.loads(b) if b else []
            if r:
                t = D.datetime.fromtimestamp(min(x[0] for x in r), D.timezone.utc); h = json.loads(get(f"https://api.exchange.coinbase.com/products/{c}-USD/candles?granularity=3600&start={t.strftime('%Y-%m-%dT%H:%M:%SZ')}&end={(t + D.timedelta(hours=30)).strftime('%Y-%m-%dT%H:%M:%SZ')}", .37) or b'[]')
                out[c] = D.datetime.fromtimestamp(min(x[0] for x in h) if h else t.timestamp(), D.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S'); break
            a += D.timedelta(300)
    json.dump(out, open(W + 'first_cb.json', 'w')); print('coinbase first candles', len(out))
if STEP == 'perp':
    a0 = int(D.datetime(2021, 1, 1, tzinfo=D.timezone.utc).timestamp()); H = 51840; ms = lambda x: int(x) // 1000 if int(x) > 10 ** 14 else int(x)
    def one(a):
        k, s = a; f = W + k + '/' + s + '.npz'
        if os.path.exists(f): return
        pre = f'data/futures/um/monthly/' + (f'klines/{s}/1h/' if k == 'perp' else f'fundingRate/{s}/'); x = get('https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=' + pre).decode(); p = np.full(H, np.nan); v = np.full(H, np.nan)
        for key in re.findall(r'<Key>([^<]+\.zip)</Key>', x):
            if not '2021-01' <= key[-11:-4] < '2026-12': continue
            z = zipfile.ZipFile(io.BytesIO(get('https://data.binance.vision/' + key)))
            for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))):
                if r and r[0][:1].isdigit():
                    i = (ms(r[0]) // 1000 - a0) // 3600
                    if 0 <= i < H: p[i] = float(r[2] if k == 'fund' else r[4]); v[i] = np.nan if k == 'fund' else float(r[7])
        np.savez_compressed(f + '.t.npz', p=p, v=v); os.replace(f + '.t.npz', f)
    with ThreadPoolExecutor(8) as ex: list(ex.map(one, [(k, s) for s in S for k in ('perp', 'fund')]))
    print('perps', len(os.listdir(W + 'perp')), 'funding', len(os.listdir(W + 'fund')))
