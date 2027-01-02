"""Question 136, step 0. python3 -I snap.py <file for the rows>"""
import json, math, sys, time, urllib.request
UA = {'User-Agent': 'research-client/1.0', 'Accept-Encoding': 'identity'}; get = lambda x, d=None: json.loads(urllib.request.urlopen(urllib.request.Request(x, data=json.dumps(d).encode() if d else None, headers=dict(UA, **({'Content-Type': 'application/json'} if d else {}))), timeout=30).read()); N = lambda x: .5 * (1 + math.erf(x / 2 ** .5)); now = time.time()
def smile(cur):
    O = {}
    for o in get(f'https://www.deribit.com/api/v2/public/get_book_summary_by_currency?currency={cur}&kind=option')['result']:
        p = o['instrument_name'].split('-')
        if o.get('mark_iv') and o.get('underlying_price'): T = time.mktime(time.strptime(p[1], '%d%b%y')) - time.timezone + 8 * 3600; O.setdefault(T, {}).setdefault(float(p[2]), []).append((o['mark_iv'] / 100, o['underlying_price'], p[3]))
    S = {}
    for T, K in O.items():                                                          # out-of-the-money side of each strike
        if T < now + 3600: continue
        F = sum(x[0][1] for x in K.values()) / len(K); S[T] = (F, sorted((math.log(k / F), next((v for v, _, c in q if (c == 'C') == (k >= F)), q[0][0])) for k, q in K.items()))
    return S
def lin(P, x):
    if x <= P[0][0]: return P[0][1]
    for (a, u), (b, v) in zip(P, P[1:]):
        if x <= b: return u + (v - u) * (x - a) / (b - a)
    return P[-1][1]
def chance(S, t, K):
    E = sorted(S); lo = [e for e in E if e <= t]; hi = [e for e in E if e > t]
    def call(k):
        def w(e): return lin(S[e][1], math.log(k / S[e][0])) ** 2 * (e - now)
        if lo and hi: a, b = lo[-1], hi[0]; q = (t - a) / (b - a); F = S[a][0] + (S[b][0] - S[a][0]) * q; v = w(a) + (w(b) - w(a)) * q
        else: e = (hi or lo[-1:])[0]; F = S[e][0]; v = w(e) * (t - now) / (e - now)
        s = math.sqrt(v / 31536000); d = math.log(F / k) / s + s / 2; return F * N(d) - k * N(d - s)
    h = K * .001; return (call(K - h) - call(K + h)) / (2 * h)
if __name__ == '__main__':
    out = []
    for cur, name in (('BTC', 'Bitcoin'), ('ETH', 'Ethereum')):
        S = smile(cur); print(cur, 'expiries', [time.strftime('%m-%d', time.gmtime(t)) for t in sorted(S)[:7]], 'forward', round(sorted(S.items())[0][1][0], 1)); ev = []
        for off in (0, 40, 80): ev += get(f'https://gamma-api.polymarket.com/events?limit=40&offset={off}&closed=false&active=true&tag_slug={name.lower()}&order=volume24hr&ascending=false'); time.sleep(2.5)
        M = [(time.mktime(time.strptime(m['endDate'], '%Y-%m-%dT%H:%M:%SZ')) - time.timezone, m) for e in ev if e['title'].startswith(f'{name} above') for m in e['markets'] if m.get('active') and not m.get('closed') and m.get('enableOrderBook')]; M = [(t, m) for t, m in M if 86400 * .9 < t - now < 7.2 * 86400]; B = {}
        ids = [i for _, m in M for i in json.loads(m['clobTokenIds'])]
        for i in range(0, len(ids), 100):
            for b in get('https://clob.polymarket.com/books', [{'token_id': x} for x in ids[i:i + 100]]): B[b['asset_id']] = b
            time.sleep(2.5)
        for t, m in M:
            K = float(''.join(c for c in (m.get('groupItemTitle') or '').replace(',', '') if c.isdigit() or c == '.')); y, n = json.loads(m['clobTokenIds']); ask = lambda x: min(((float(a['price']), float(a['size'])) for a in B.get(x, {}).get('asks', [])), default=(None, 0)); (ya, ys), (na, ns) = ask(y), ask(n); p = chance(S, t, K); sch = m.get('feeSchedule') or {}; fee = lambda q: (sch.get('rate') or 0) * (q * (1 - q)) ** (sch.get('exponent') or 1) if m.get('feesEnabled') else 0
            out.append(dict(cur=cur, end=t, K=K, fair=round(p, 4), yes=ya, ysz=ys, no=na, nsz=ns, eY=round(p - ya - fee(ya), 4) if ya else None, eN=round(1 - p - na - fee(na), 4) if na else None, fee=m.get('feesEnabled'), sch=sch, q=m['question']))
    json.dump(dict(t=now, rows=out), open(sys.argv[1], 'w')); G = [r for r in out if r['yes'] and r['no']]; print('questions', len(out), 'read in', round(time.time() - now), 's; fees on', sum(bool(r['fee']) for r in out), out[0]['sch'] if out else '')
    for c in ('BTC', 'ETH'):
        g = [r for r in G if r['cur'] == c]; use = [(r, s, e) for r in g for s, px, sz, e in (('Yes', r['yes'], r['ysz'], r['eY']), ('No', r['no'], r['nsz'], r['eN'])) if .05 <= px <= .95 and px * sz >= 50]; hit = [(r, s, e) for r, s, e in use if e >= .02]; mid = [((r['yes'] + 1 - r['no']) / 2 - r['fair']) for r in g if .05 < r['fair'] < .95]
        print(c, 'questions', len(g), 'middle of the market minus fair: mean %+.3f, typical size %.3f' % (sum(mid) / max(1, len(mid)), sum(map(abs, mid)) / max(1, len(mid))), 'between 5 and 95%:', len(mid), '| offers usable', len(use), 'with 2 cents or more', len(hit))
        for r, s, e in sorted(hit, key=lambda q: -q[2])[:8]: print('   ', r['q'][:60], s, 'at', r['yes'] if s == 'Yes' else r['no'], 'fair', r['fair'] if s == 'Yes' else round(1 - r['fair'], 3), 'edge', e)
