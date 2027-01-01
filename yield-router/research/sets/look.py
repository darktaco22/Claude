"""Question 121 step 0, second half. python3 -I look.py <folder>: sums from the list, then the real books of every event within 1 cent of paying"""
import json, re, sys
W = sys.argv[1].rstrip('/') + '/'; src = open(__file__.rsplit('/', 1)[0] + '/step0.py').read().split('E = {}')[0]; exec(src)
E = json.load(open(W + 'events.json')); f = lambda m, p: (m.get('feeSchedule') or {}).get('rate', 0) * (p * (1 - p)) ** (m.get('feeSchedule') or {}).get('exponent', 1) if m.get('feesEnabled') else 0.
RANGE = re.compile(r'(°|or (higher|lower|more|less|above|below|fewer)|between|\d\s*[-–]\s*\d|[<>]\s*\$?\d)', re.I); R = []
for e in E.values():
    M = [m for m in e['markets'] if m.get('active') and not m.get('closed') and m.get('acceptingOrders', True) and m.get('enableOrderBook', True)]
    if len(M) < 3: continue
    won = any(m.get('closed') and '"1"' in str(m.get('outcomePrices', '')).split(',')[0] for m in e['markets']); hidden = any(not m.get('active') and not m.get('closed') for m in e['markets'])
    a = sum(m['bestBid'] - f(m, m['bestBid']) for m in M if (m.get('bestBid') or 0) > 0) - 1
    full = not hidden and not won and (any(m.get('negRiskOther') for m in M) or sum(bool(RANGE.search(m.get('groupItemTitle') or m.get('question') or '')) for m in M) >= len(M) - 0)
    b = 1 - sum(m['bestAsk'] + f(m, m['bestAsk']) for m in M) if full and all(0 < (m.get('bestAsk') or 0) < 1 for m in M) else None
    R.append((a, b, e, M))
A = sorted((r for r in R), key=lambda r: -r[0]); B = sorted((r for r in R if r[1] is not None), key=lambda r: -r[1])
print('events looked at', len(R), '| complete lists', len(B)); print('A best by the list:', [(f'{r[0]:+.3f}', r[2]['title'][:38], len(r[3])) for r in A[:8]]); print('B best by the list:', [(f'{r[1]:+.3f}', r[2]['title'][:38], len(r[3])) for r in B[:8]])
def walk(L, kind, M):
    """dollars of sure gain by buying one share of each leg again and again through the real books; kind A sells into bids, B lifts offers"""
    bk = {}; ids = [json.loads(m['clobTokenIds'])[0] for m in M]
    for k in range(0, len(ids), 50):
        for q in get('https://clob.polymarket.com/books', [dict(token_id=i) for i in ids[k:k + 50]]) or []: bk[q['asset_id']] = q
    legs = []
    for m, i in zip(M, ids):
        q = bk.get(i) or {}; side = sorted(((float(x['price']), float(x['size'])) for x in q.get('bids' if kind == 'A' else 'asks') or []), key=lambda x: -x[0] if kind == 'A' else x[0]); legs.append([m, side, 0, 0.])
    gain = cost = n = 0.; first = None
    while True:
        cur = [(l, l[1][l[2]]) for l in legs if l[2] < len(l[1])]
        if kind == 'B' and len(cur) < len(legs): break
        if kind == 'A': cur = [(l, x) for l, x in cur if x[0] - f(l[0], x[0]) > 0]; g = sum(x[0] - f(l[0], x[0]) for l, x in cur) - 1; c = len(cur) - 1 - g
        else: g = 1 - sum(x[0] + f(l[0], x[0]) for l, x in cur); c = 1 - g
        if first is None: first = g
        if g <= 0 or len(cur) < 2: break
        s = min(x[1] - l[3] for l, x in cur); gain += g * s; cost += c * s; n += s
        for l, x in cur:
            l[3] += s
            if l[3] >= x[1] - 1e-9: l[2] += 1; l[3] = 0.
    return first, gain, cost, n
S = []
for kind, L, j in (('A', A, 0), ('B', B, 1)):
    c = [r for r in L if r[j] > -.01][:25]; print(kind, 'within a cent by the list:', len([r for r in L if r[j] > -.01]))
    for r in c:
        x = walk(r, kind, r[3]); S.append((x[1], kind, r[2]['title'][:50], len(r[3]), round(r[j], 3), x)); print(f"  {kind} {r[2]['title'][:46]:46} legs {len(r[3]):3} list {r[j]:+.3f} books {x[0] if x[0] is None else round(x[0], 4)} gain ${x[1]:.2f} on ${x[2]:.0f}")
ok = [s for s in S if s[5][2] >= 20 and s[5][1] / s[5][2] >= .005]; print('worth it (0.5% and $20):', len(ok), 'dollars', round(sum(s[0] for s in ok), 2), '| all gains', round(sum(s[0] for s in S), 2))
