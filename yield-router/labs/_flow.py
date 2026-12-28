"""Shared by the order-flow tests (growth bot 12-28; rule frozen before its one look at 2025-26, see RESEARCH.md 12-28).
Who is buying, read from Binance's free daily archive (data.binance.vision, out at about 07-08:30 UTC for the day before):
  crowd = the long / short ratio by number of ACCOUNTS (small traders): bet against it;  taker = share of the $ volume bought by impatient buyers: go with it.
Each day the coins are ranked by the mean of six ranks (both numbers over 1, 7 and 28 days). Long the best fifth, short the worst fifth, 1/volatility sizes,
both sides with the same market beta, 20% yearly swing (60 days), at most 2x, 1/7 of the book renewed a day, moves under 1% of the book skipped."""
import bisect, datetime as dt, gzip, io, json, math, os, statistics as S, subprocess, tempfile, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.environ.get('FLOW_CACHE') or os.path.join(ROOT, 'tracker_data', 'flow_cache.json.gz')      # the hourly run only saves tracker_data
URL, NEED, LOOKS, OUT = 'https://data.binance.vision/data/futures/um/daily/', 68, (1, 7, 28), ('SOL', 'ZEC', 'PAXG', 'USDC')
MEME = set('''DOGE SHIB PEPE BONK FLOKI WIF BOME MEME PEOPLE ORDI TURBO NEIRO NEIROETH MYRO POPCAT MEW BRETT GOAT PNUT MOODENG CHILLGUY BAN HIPPO DOGS FARTCOIN PENGU
TRUMP MELANIA CASHCAT PONS USELESS VINE SPX GRIFFAIN ZEREBRO JELLY JELLYJELLY HMSTR CAT CATI YZY PURR LAUNCHCOIN ANIME MOG BABYDOGE CHEEMS RATS SATS WHY BOB TST TUT MUBARAK
AI16Z AIXBT ACT NOT PUMPFUN HPOS LUNC USTC BROCCOLI GIGGLE SIREN KOMA MEMEFI PONKE SLERF TOSHI DEGEN PIPPIN SWARMS BANANAS31 STONK NEET'''.split())
ds = lambda d: str(dt.date(1970, 1, 1) + dt.timedelta(d))
bare = lambda n: n[1:] if n[0] == 'k' and n[1:].isupper() else n
symbol = lambda n: ('1000' + n[1:] if n[0] == 'k' and n[1:].isupper() else n) + 'USDT'


def fetch(jobs):
    """[(coin, day, 'k' or 'm')] -> {(coin, day, kind): bytes or None (not there)}; 24 at a time with curl."""
    out = {}
    with tempfile.TemporaryDirectory() as td:
        for a in range(0, len(jobs), 1500):
            J = jobs[a:a + 1500]; cfg = []
            for i, (n, d, k) in enumerate(J):
                s = symbol(n); p = f'klines/{s}/1d/{s}-1d-{ds(d)}.zip' if k == 'k' else f'metrics/{s}/{s}-metrics-{ds(d)}.zip'
                cfg.append(f'url = "{URL}{p}"\noutput = "{td}/{a + i}"')
            subprocess.run(['curl', '-s', '-f', '-Z', '--parallel-max', '24', '--retry', '2', '-m', '300', '-K', '-'], input='\n'.join(cfg).encode(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for i, j in enumerate(J):
                try: out[j] = open(f'{td}/{a + i}', 'rb').read()
                except OSError: out[j] = None
    return out


def parse(kind, raw):
    """'k' -> [close, $ volume, $ volume bought by takers]; 'm' -> day's mean account long / short ratio."""
    try:
        z = zipfile.ZipFile(io.BytesIO(raw)); rows = [l.split(',') for l in z.read(z.namelist()[0]).decode().split('\n') if l[:1].isdigit()]
        if kind == 'k': p = rows[0]; return [float(p[4]), float(p[7]), float(p[10])]
        v = [float(p[6]) for p in rows if p[6] not in ('', '""')]; return round(sum(v) / len(v), 5)
    except Exception: return None


def data(coins, day):
    """{coin: {day: [close, $vol, taker $, crowd]}} for the last NEED days; keeps a small file so that only new days are downloaded."""
    try: X = {n: {int(d): r for d, r in v.items()} for n, v in json.load(gzip.open(CACHE, 'rt')).items()}
    except Exception: X = {}
    jobs = []
    for n in coins:
        v = X.setdefault(n, {})
        for d in range(day - NEED + 1, day + 1):
            r = v.get(d)
            if r is None or (r[0] is None and d >= day - 3): jobs.append((n, d, 'k'))
            if d > day - 35 and (r is None or (r[3] is None and d >= day - 3)): jobs.append((n, d, 'm'))
    got = fetch(jobs)
    for (n, d, k), raw in got.items():
        r = X[n].setdefault(d, [None, None, None, None]); y = parse(k, raw) if raw else None
        if y is not None: r[:3] = y if k == 'k' else r[:3]
        if y is not None and k == 'm': r[3] = y
    X = {n: {d: r for d, r in v.items() if d > day - NEED - 5} for n, v in X.items()}; X = {n: v for n, v in X.items() if any(r[0] for r in v.values())}
    if jobs:
        try:
            with gzip.open(CACHE + '.t', 'wt') as f: json.dump(X, f, separators=(',', ':'))
            os.replace(CACHE + '.t', CACHE)
        except OSError: pass
    return {n: X[n] for n in coins if n in X}


def published(day):
    g = fetch([('BTC', day, 'k'), ('BTC', day, 'm')]); return all(g.values())


def pct(v):
    """{coin: value} -> {coin: percentile rank, ties averaged, 1 = highest}"""
    s = sorted(v.values()); n = len(s); return {c: (bisect.bisect_left(s, x) + bisect.bisect_right(s, x) + 1) / 2 / n for c, x in v.items()}


def target(X, day, use='ct', q=0.2, swing=0.20, max_gross=2.0, long_ok=lambda n: bare(n) not in MEME):
    """The book decided on the close of `day`."""
    R, vol, U = {}, {}, []
    for n, v in X.items():
        c = {d: v[d][0] for d in range(day - 61, day + 1) if d in v and v[d][0]}
        r = {d: c[d] / c[d - 1] - 1 for d in c if d - 1 in c}; w = [r[d] for d in range(day - 29, day + 1) if d in r]
        if len(r) < 48 or len(w) < 25 or day not in c: continue
        dv = [v[d][1] for d in range(day - 29, day + 1) if d in v and v[d][1]]
        if sum(dv) / max(len(dv), 1) < 1e7: continue
        R[n] = r; vol[n] = max(S.pstdev(w), 0.005); U.append(n)
    if len(U) < 15: return None
    F = {}
    for k in LOOKS:
        lo = range(day - k + 1, day + 1); cr, tk = {}, {}
        for n in U:
            a = [math.log(X[n][d][3]) for d in lo if d in X[n] and X[n][d][3]]; b = [X[n][d][1:3] for d in lo if d in X[n] and X[n][d][1]]
            if len(a) >= max(1, int(k * .6)): cr[n] = -sum(a) / len(a)
            if len(b) >= max(1, int(k * .8)): tk[n] = sum(t for _, t in b) / sum(x for x, _ in b)
        F['c', k], F['t', k] = pct(cr), pct(tk)
    F = {k: f for k, f in F.items() if k[0] in use}               # c = crowd, t = taker buyers
    if min(len(f) for f in F.values()) < 15: return None          # a day with half the files: wait
    score = pct({n: sum(f[n] for f in F.values() if n in f) / sum(n in f for f in F.values()) for n in U if any(n in f for f in F.values())})
    days = range(day - 59, day + 1); mk = {d: S.fmean(max(-.5, min(1, R[n][d])) for n in U if d in R[n]) for d in days if any(d in R[n] for n in U)}
    def beta(n):
        z = [(mk[d], R[n][d]) for d in days if d in mk and d in R[n]]; mx = S.fmean(a for a, _ in z); my = S.fmean(b for _, b in z); vx = sum((a - mx) ** 2 for a, _ in z)
        return max(.3, min(2.5, .5 + .5 * sum((a - mx) * (b - my) for a, b in z) / vx)) if vx else 1.0
    L = {n: 1 / vol[n] for n in score if score[n] > 1 - q and long_ok(n)}; H = {n: 1 / vol[n] for n in score if score[n] <= q}
    if not L or not H: return None
    sl, sh = sum(L.values()), sum(H.values()); L = {n: x / sl for n, x in L.items()}; H = {n: x / sh for n, x in H.items()}
    bl, bh = sum(x * beta(n) for n, x in L.items()), sum(x * beta(n) for n, x in H.items()); a = bh / (bl + bh)
    w = {**{n: x * a for n, x in L.items()}, **{n: -x * (1 - a) for n, x in H.items()}}
    s = S.pstdev(sum(x * R[n].get(d, 0) for n, x in w.items()) for d in days) * math.sqrt(365); k = min(max_gross, swing / s) if s else 0
    return {n: x * k for n, x in w.items()}


def coins(B, M):
    """Hyperliquid coins trading about $1M a day or more (slow average kept in the book), without SOL, ZEC, gold and dollars."""
    E = B.setdefault('liq', {})
    for n, x in M.items():
        if ':' not in n and n not in OUT: E[n] = round(E[n] + (x[2] - E[n]) / 15) if n in E else round(x[2])
    for n in [n for n in E if E[n] < 3e5 or n not in M]: del E[n]
    return sorted(n for n, v in E.items() if v >= (7e5 if n in B['pos'] else 1e6))


def book(B, M, now, use='ct'):
    """Mean of the last seven days' targets, or None when yesterday's files are not out yet."""
    day = int(now) // 86400 - 1
    if not published(day): return None
    C = coins(B, M); X = data(C, day)
    X = {n: v for n, v in X.items() if v.get(day) and v[day][0] and abs(M[n][0] / v[day][0] - 1) < 0.4}      # the same coin on both exchanges
    T = [t for t in (target(X, day - k, use) for k in range(7)) if t]
    if len(T) < 4: return None
    return {n: sum(t.get(n, 0) for t in T) / len(T) for n in {n for t in T for n in t}}


def step(B, w, band=0.01):
    """Move a coin only when it is 1% of the book ($10, Hyperliquid's smallest order) away from its target; leftovers under 1% are closed."""
    cur = {n: p['units'] * p['px'] / B['val'] for n, p in B['pos'].items()} if B['val'] > 0 else {}
    out = {n: w.get(n, 0) if abs(w.get(n, 0) - cur.get(n, 0)) >= band else cur.get(n, 0) for n in set(w) | set(cur)}
    return {n: x for n, x in out.items() if x and not (n not in w and abs(x) < band)}
