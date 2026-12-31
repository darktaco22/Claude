"""Question 118, step 1: waiting orders in the recorded books. python3 -I sim.py <folder> | made-up"""
import glob, gzip, json, math, random, sys
def simulate(o, books, trades, half, shares=200):
    """o: rate, v (max spread), ms (min size), tick. books: [(t, bids, asks)] by time, trades: [(t, 'B' or 'S' as the taker did with the first outcome, price, size)]. Returns (days, result)."""
    v, ms, tick = o['v'], o['ms'], o['tick']; n = max(ms, shares); d = max(tick, v / 2 if half else .01); inv = cash = rew = 0.; bq = aq = None; fills = []; k = 0; mids = []; day = {}; gap = .02; last = None
    for i, (t, bids, asks) in enumerate(books):
        end = books[i + 1][0] if i + 1 < len(books) else t + 60
        if end - t > 180: end = t + 60                                  # a hole in the recording: orders are taken out
        bb = next((p for p, s in bids if s >= ms), None); aa = next((p for p, s in asks if s >= ms), None); val0 = cash + inv * (last if last is not None else .5) + rew
        if bb is None or aa is None or aa <= bb: bq = aq = None; mids.append((t, last)); continue
        mid = (bb + aa) / 2; gap = aa - bb; last = mid; mids.append((t, mid)); b = math.floor((mid - d) / tick + 1e-6) * tick; a = math.ceil((mid + d) / tick - 1e-6) * tick; bs, as_ = min(n, n - inv), min(n, n + inv); bs = bs if bs >= ms and b > 0 else 0; as_ = as_ if as_ >= ms and a < 1 else 0
        at = lambda L, p: sum(s for q, s in L if abs(q - p) < tick / 2)
        qb = at(bids, b); qa = at(asks, a); bq = [b, bs, min(qb, bq[2]) if bq and abs(bq[0] - b) < tick / 2 else qb]; aq = [a, as_, min(qa, aq[2]) if aq and abs(aq[0] - a) < tick / 2 else qa]
        w = lambda p: max(0., (v - abs(p - mid)) / v) ** 2; s1, s2 = bs * w(b), as_ * w(a); q = min(s1, s2); q = max(q, max(s1, s2) / 3) if .1 <= mid <= .9 else q
        oth = max(sum(s * w(p) for p, s in bids if s >= ms), sum(s * w(p) for p, s in asks if s >= ms)); r = o['rate'] / 86400 * (end - t) * q / (q + oth) if q > 0 else 0; rew += r
        while k < len(trades) and trades[k][0] <= t + 2: k += 1          # two seconds until our orders stand
        while k < len(trades) and trades[k][0] <= end:
            tt, side, p, s = trades[k]; k += 1; x = bq if side == 'S' else aq; through = p < x[0] - tick / 2 if side == 'S' else p > x[0] + tick / 2; same = abs(p - x[0]) <= tick / 2
            if x[1] <= 0 or not (through or same): continue
            if same: u = min(x[2], s); x[2] -= u; s -= u
            f = min(x[1], s)
            if f <= 0: continue
            x[1] -= f; sg = 1 if side == 'S' else -1; inv += sg * f; cash -= sg * f * x[0]; fills.append((tt, sg, x[0], f))
        D = int((t - books[0][0]) // 86400); day[D] = day.get(D, 0) + cash + inv * mid + rew - val0
    fin = -abs(inv) * gap / 2; T = (books[-1][0] - books[0][0]) / 86400; cost = n * (1 - 2 * d)
    def out(h):
        z = []; j = 0
        for tt, sg, p, f in fills:
            while j < len(mids) and mids[j][0] < tt + h: j += 1
            if j < len(mids) and mids[j][1] is not None: z.append((sg * (mids[j][1] - p) * f, f))
        return 100 * sum(x for x, _ in z) / max(1, sum(f for _, f in z)) if z else float('nan')
    tr = cash + inv * (last or 0) + fin; return dict(days=T, cost=cost, rew=rew, trade=tr, per=(rew + tr) / cost * 1000 / T, rper=rew / cost * 1000 / T, fills=len(fills), shares=sum(f[3] for f in fills), h1=out(3600), d1=out(86400), inv=inv, day={x: y / cost * 1000 for x, y in day.items()})
def table(R, name):
    if not R: return
    m = lambda k: sum(r[k] for r in R) / len(R); s = sorted(r['per'] for r in R); days = sorted({x for r in R for x in r['day']}); print(f"{name}: {len(R)} markets, {m('days'):.2f} days | $ a day per $1,000: all {m('per'):+.2f} = rewards {m('rper'):+.2f} + trading {m('per') - m('rper'):+.2f}; with half the rewards {m('per') - m('rper') / 2:+.2f}; typical market {s[len(s) // 2]:+.2f}; markets up {sum(x > 0 for x in s) / len(s):.0%}; without the best 3 {sum(s[:-3]) / max(1, len(s) - 3):+.2f} | fills {m('fills'):.1f} a market; after an hour {sum(r['h1'] * r['shares'] for r in R if r['h1'] == r['h1']) / max(1, sum(r['shares'] for r in R if r['h1'] == r['h1'])):+.2f} cents a share, after a day {sum(r['d1'] * r['shares'] for r in R if r['d1'] == r['d1']) / max(1, sum(r['shares'] for r in R if r['d1'] == r['d1'])):+.2f} | by day", [round(sum(r['day'].get(x, 0) for r in R) / len(R), 1) for x in days])
def madeup(informed, seed):
    g = random.Random(seed); p = .5; B, T = [], []; t = 0
    for i in range(3 * 1440):
        mid = round(p, 2); B.append((t, [(round(mid - .01 * k, 2), 300) for k in range(1, 5)], [(round(mid + .01 * k, 2), 300) for k in range(1, 5)])); old = p; p = min(.9, max(.1, p + g.gauss(0, .002)))
        if g.random() < .004: p = min(.9, max(.1, p + g.choice((-.06, .06))))
        if g.random() < .15: side = g.choice('BS') if not informed or abs(p - old) < .03 else ('B' if p > old else 'S'); q = round(mid + (.01 if side == 'B' else -.01), 2); T.append((t + 30, side, q, g.choice((50, 200, 800))))
        if informed and abs(p - old) >= .03:
            side = 'B' if p > old else 'S'
            for k in range(1, 5): T.append((t + 40, side, round(mid + (.01 * k if side == 'B' else -.01 * k), 2), 300))
        t += 60
    return B, T
if __name__ == '__main__' and sys.argv[1] == 'made-up':
    o = dict(rate=20, v=.035, ms=50, tick=.01)
    for inf in (False, True):
        for h in (False, True): table([simulate(o, *madeup(inf, s), h) for s in range(20)], f"made-up, {'news runs over the orders' if inf else 'trades know nothing'}, {'half of max_spread' if h else '1 cent'}")
elif __name__ == '__main__':
    W = sys.argv[1].rstrip('/') + '/'; O = json.load(open(W + 'chosen.json')); BK = {i: [] for i in range(len(O))}; TR = {i: {} for i in range(len(O))}; side = {}
    for i, o in enumerate(O): side[o['id']] = (i, 0); side[o['oth']] = (i, 1)
    def rows(p):
        for f in sorted(glob.glob(W + 'rec/' + p + '_*.gz')):
            with gzip.open(f, 'rt') as z:
                try:
                    for l in z: yield json.loads(l)
                except EOFError: pass
    for t, i, b, a in rows('books'): BK[i].append((t, b, a))
    for ts, tok, sd, p, s, tx in rows('trades'):
        if tok in side: i, no = side[tok]; buy = (sd == 'BUY') != bool(no); TR[i][(ts, tx, tok, sd, p, s)] = (ts, 'B' if buy else 'S', 1 - p if no else p, s)
    print('minutes recorded', max(len(x) for x in BK.values()), 'trades', sum(map(len, TR.values())))
    if len(sys.argv) > 2 and sys.argv[2] == 'counts': sys.exit()
    for grp in ('best', 'calm'):
        for h in (False, True): table([simulate(o, BK[i], sorted(TR[i].values()), h) for i, o in enumerate(O) if o['group'] == grp and len(BK[i]) > 100], f"{grp}, {'half of max_spread' if h else '1 cent'}")
