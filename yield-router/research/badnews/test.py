"""Question 124. python3 -I test.py <folder> <tracker_data/state.json>; loads hourly candles once (8 s apart), then both tests"""
import json, os, random, statistics as S, subprocess, sys, time
W = sys.argv[1].rstrip('/') + '/'; T = json.load(open(sys.argv[2]))['news_short']['trades']; H = 3600; A = sorted({t['asset'] for t in T}) + ['xyz:XYZ100', 'BTC', 'xyz:SP500']; C = {}
t0 = int(time.mktime((2026, 11, 30, 0, 0, 0, 0, 0, 0))) * 1000
for c in dict.fromkeys(A):
    f = W + c.replace(':', '_') + '.json'
    if not os.path.exists(f):
        for k in range(4):
            d = json.loads(subprocess.run(['curl', '-s', '-m', '25', '-H', 'Content-Type: application/json', '-d', json.dumps(dict(type='candleSnapshot', req=dict(coin=c, interval='1h', startTime=t0, endTime=int(time.time() * 1000)))), 'https://api.hyperliquid.xyz/info'], capture_output=True, text=True).stdout or 'null')
            if d: break
            time.sleep(65)
        json.dump({str(x['t'] // 1000 + H): float(x['c']) for x in d}, open(f, 'w')); time.sleep(8)      # key = the hour at which the close is known
    C[c] = {int(k): v for k, v in json.load(open(f)).items()}
def short(c, h):
    """(move, hours) of the book's rule from hour h on hourly closes"""
    x = C[c]; stop = .08 if c.startswith('xyz:') else .12
    if h not in x: return None
    for k in range(1, 73):
        q = h + k * H
        if q not in x: continue
        m = x[q] / x[h] - 1
        if m >= stop or m <= -.10 or k == 72: return m, k
    return None
pnl = lambda m: -100 * m - .09; a, b = 1796083200, 1798502400 + 86400; R = random.Random(7); real = []; pool = {}
for t in T:
    r = short(t['asset'], t['t_in'] // H * H); real.append(r)
for c in {t['asset'] for t in T}: pool[c] = [pnl(r[0]) for h in range(a, b, H) for r in [short(c, h)] if r]
print('trades', len(T), 'booked $%.2f' % sum(t['pnl'] for t in T), 'replayed $%.2f' % sum(pnl(r[0]) for r in real if r), 'not replayed', sum(r is None for r in real))
print('average of a random short, $ a trade:', {c: (round(S.mean(v), 2), sum(t['asset'] == c for t in T)) for c, v in sorted(pool.items())}); ok = [(t, r) for t, r in zip(T, real) if r]; tot = sum(pnl(r[0]) for _, r in ok); D = sorted(sum(R.choice(pool[t['asset']]) for t, _ in ok) for _ in range(20000)); print('random entries, same names: mean $%.2f, middle half %.2f to %.2f; chance to do as well %.1f%%' % (S.mean(D), D[5000], D[15000], 100 * sum(d >= tot for d in D) / len(D)))
for lab, mk in (('Nasdaq / BTC', 'xyz:XYZ100'), ('S&P / BTC', 'xyz:SP500')):
    Z = []
    for t in T:
        m = mk if t['asset'].startswith('xyz:') else 'BTC'; i, o = t['t_in'] // H * H, t['t_out'] // H * H
        if t['asset'] == 'BTC' or i not in C[m] or o not in C[m]: continue
        Z.append(-100 * (t['move'] - (C[m][o] / C[m][i] - 1)) - .18)
    print(f'hedged with {lab}: {len(Z)} trades, ${S.mean(Z):+.2f} a trade, t {S.mean(Z) / S.stdev(Z) * len(Z) ** .5:.2f}, won {sum(z > 0 for z in Z) / len(Z):.0%}')
