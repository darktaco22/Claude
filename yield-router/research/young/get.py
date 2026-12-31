"""Question 106: daily candles and funding of every Binance USDT perp, delisted ones included (public archive). Resumable, exit 3 = run it again. python3 -I get.py <data folder>"""
import csv, datetime as D, io, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
W = sys.argv[1].rstrip('/') + '/'; T0 = time.time(); UA = {'User-Agent': 'research-client/1.0'}; os.makedirs(W + 'c', exist_ok=True)
V = 'https://data.binance.vision/'; S3 = 'https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix='
def get(u, tries=6):
    u = urllib.parse.quote(u, safe=':/?&=%')                                                 # some coins have Chinese names
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(30 if e.code == 429 else 3 + 3 * k)
        except Exception: time.sleep(3 + 3 * k)
    raise RuntimeError('gave up')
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
def day(x): x = int(x); return (x // 1000 if x > 10 ** 14 else x) // 86400000
def one(s):
    f = W + 'c/' + s + '.json'
    if os.path.exists(f) or time.time() - T0 > 6600: return
    try:
        k = [x for x in ls(f'data/futures/um/monthly/klines/{s}/1d/') if x.endswith('.zip')]; g = [x for x in ls(f'data/futures/um/monthly/fundingRate/{s}/') if x.endswith('.zip')]; C, F = {}, {}
        for x in k:
            for r in rows(x): C[day(r[0])] = [float(r[4]), float(r[7])]                       # close, dollar volume
        for x in g:
            for r in rows(x): d = day(r[0]); F[d] = F.get(d, 0) + float(r[2])                 # funding paid during the day
        json.dump(dict(c=C, f=F), open(f + '.t', 'w')); os.replace(f + '.t', f)
    except Exception as e: print('later:', s, type(e).__name__, flush=True)
S = [p.split('/')[-2] for p in ls('data/futures/um/monthly/klines/')]; S = [s for s in S if s.endswith('USDT') and '_' not in s]; print('perps', len(S), flush=True)
with ThreadPoolExecutor(12) as ex: list(ex.map(one, S))
n = len([x for x in os.listdir(W + 'c') if x.endswith('.json')]); print(n, 'of', len(S), 'in', round(time.time() - T0), 's'); sys.exit(0 if n == len(S) else 3)
