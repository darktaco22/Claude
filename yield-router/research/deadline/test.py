"""Question 127, written before any price was read. python3 -I test.py made-up | <folder> design | <folder> kept <days> <low|high>"""
import calendar, datetime as D, json, random, re, statistics as S, sys
MON = {m.lower(): i for i, m in enumerate(calendar.month_abbr) if m}; PD = re.compile(r'\b(?:by|before|in)\b (?:the )?(?:end of |mid-?|early |late )?([A-Z][a-z]{2})[a-z]*\.?\s*(\d{1,2}(?!\d))?(?:st|nd|rd|th)?,?\s*(20\d\d)?', re.I); CUT = '2026-05-01'; ZONE = dict(low=(.05, .20), high=(.20, .50)); day = lambda s: D.date.fromisoformat(s[:10])
def deadline(m):
    e = day(m['end']); best = None
    for a in PD.finditer(m['q']):
        k = MON.get(a[1].lower())
        if not k: continue
        for y in ([int(a[3])] if a[3] else [e.year - 1, e.year, e.year + 1]):
            before = a[0].lower().startswith('before'); dd = int(a[2]) if a[2] and 1 <= int(a[2]) <= calendar.monthrange(y, k)[1] else (1 if before else calendar.monthrange(y, k)[1]); x = D.date(y, k, dd)
            if abs((x - e).days) <= 45 and (best is None or abs((x - e).days) < abs((best - e).days)): best = x
    return best or e
def trades(L, H, worse=.01):
    out = []
    for m in L:
        h = [(D.datetime.fromtimestamp(t, D.timezone.utc).date(), p) for t, p in H.get(m['id'], [])]
        if not h: continue
        e = deadline(m); shut = day(m['closed']) if m.get('closed') else e
        for k in (30, 14, 7):
            d = e - D.timedelta(k); past = [(a, p) for a, p in h if d - D.timedelta(7) <= a <= d]
            if shut <= d or not past or (d - past[-1][0]).days > 1 or len({p for _, p in past}) < 2: continue
            p = past[-1][1]; z = next((n for n, (lo, hi) in ZONE.items() if lo <= p < hi), None)
            if not z: continue
            c = 1 - p + worse + (m.get('fee') or 0) * p * (1 - p)
            if c < 1: out.append(dict(k=k, z=z, ev=m['ev'], t=m['title'], end=str(e), tag=m['tag'], r=((1 - m['yes']) - c) / c, p=p, yes=m['yes']))
    return out
def show(lab, T):
    E = {}
    for x in T: E.setdefault(x['ev'], []).append(x)
    v = [S.mean(x['r'] for x in y) for y in E.values()]
    if len(v) < 5: print(lab, len(v), 'events: too few'); return 0, 0
    t = S.mean(v) / S.stdev(v) * len(v) ** .5; g = {}
    for y in E.values(): g[y[0]['tag']] = g.get(y[0]['tag'], []) + [S.mean(x['r'] for x in y)]
    print(f"{lab}: {len(T)} trades, {len(v)} events, Yes cost {S.mean(x['p'] for x in T):.1%} and came {S.mean(x['yes'] for x in T):.1%}, No earned {S.mean(v):+.1%} a trade (t {t:.1f})", {a: (len(b), f'{S.mean(b):+.0%}') for a, b in g.items()}); return S.mean(v), t
if sys.argv[1] == 'made-up':
    R = random.Random(1)
    for lab, bias in (('fair prices', 1.), ('Yes 30% too dear', .7)):
        L, H = [], {}
        for i in range(3000):
            e = D.date(2025, 6, 1) + D.timedelta(R.randrange(300)); q = R.uniform(.05, .5); yes = float(R.random() < q * bias); L.append(dict(id=i, ev=i, title='x', q='x', start=str(e - D.timedelta(60)), end=str(e), closed=None, yes=yes, fee=0, tag='a')); H[i] = [(calendar.timegm((e - D.timedelta(k)).timetuple()), min(.99, max(.01, q + R.gauss(0, .002)))) for k in range(60, 0, -1)]
        T = trades(L, H)
        for z in ZONE: show(f'{lab} 30 days {z}', [x for x in T if x['k'] == 30 and x['z'] == z])
    for q, e in (('Israel x Iran ceasefire broken by June 27? ', '2025-07-16'), ('Will X happen before July 2026?', '2026-07-01'), ('in March?', '2026-04-02'), ('by December 31, 2026?', '2026-12-31'), ('Fed cut in 2026?', '2026-12-31')): print(q, deadline(dict(q=q, end=e)))
    sys.exit()
W = sys.argv[1].rstrip('/') + '/'; L = json.load(open(W + 'list.json')); H = {x['id']: x['h'] for x in map(json.loads, open(W + 'hist.jsonl'))}; kept = sys.argv[2] == 'kept'
L = [m for m in L if (str(deadline(m)) >= CUT) == kept]; print('questions', len(L), 'with prices', sum(bool(H.get(m['id'])) for m in L))
if kept:
    for w in (.01, .02): show(f'kept, {w * 100:.0f} cent worse', [x for x in trades(L, H, w) if x['k'] == int(sys.argv[3]) and x['z'] == sys.argv[4]])
else:
    T = trades(L, H)
    for k in (30, 14, 7):
        for z in ZONE: show(f'design {k} days before, Yes {z}', [x for x in T if x['k'] == k and x['z'] == z])
