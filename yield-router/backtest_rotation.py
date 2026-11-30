"""Rotation backtest for the funding-gap hedge on $1,000.

Each week, score every coin using only past data, hold the top K, park the rest in lending.
Short leg: Hyperliquid or Lighter (whichever paid more over the lookback). Long leg: Gate.

Also tests:
- uneven margin (more on the short leg, since memecoins spike up more than they crash in hours)
- market signals: 7-day price momentum and volume surge, as filters on top of the spread ranking

Run:  python3 backtest_rotation.py [--coins 40]
"""
import json, math, os, sys, time, collections, itertools
import sim_spread_regime as S
from fees_compare import lighter_funding

HERE = os.path.dirname(os.path.abspath(__file__))
LIQ_COST, MM = 0.03, 0.05           # loss per liquidation (fraction of notional); maintenance margin
FEE = {'HL': 0.00015, 'LT': 0.0, 'GATE': 0.0002}  # limit-order fees per trade
LEND = 0.06
SOLANA = {'SOL', 'JUP', 'WIF', 'kBONK', 'FARTCOIN', 'PUMP', 'TRUMP', 'PENGU', 'POPCAT', 'JTO', 'PYTH', 'RAY', 'MET', 'CASHCAT', 'PONS'}


def lighter_funding_by_id(lt_id):
    import fees_compare as F
    F.LIGHTER_IDS['_tmp'] = lt_id
    return F.lighter_funding('_tmp')


def load(n_coins):
    uni = json.load(open(os.path.join(HERE, 'universe.json')))
    pick = [u for u in uni if u['hl'] in SOLANA] + [u for u in uni if u['hl'] not in SOLANA]
    pick = pick[:n_coins]
    data = {}
    for i, u in enumerate(pick):
        try:
            hl = S.hl_funding(u['hl']); lt = lighter_funding_by_id(u['lt_id'])
            g = S.gate_funding(u['gate']); c = S.hl_candles(u['hl'])
        except Exception as e:
            print(f"  skip {u['hl']}: {e}", file=sys.stderr); continue
        if len(c) < 24 * 60 or len(g) < 100:
            continue
        data[u['hl']] = dict(hl=hl, lt=lt, g=g, c=c)
        print(f"  [{i+1}/{len(pick)}] {u['hl']}: {len(c)} h", file=sys.stderr)
    return data


def trailing(f, t0, hours):
    xs = [f[t] for t in range(t0 - hours * 3600, t0, 3600) if t in f]
    return sum(xs), len(xs)


def score(d, t0, look_h):
    """Annualized trailing spread for the better short venue vs Gate. Returns (score, venue)."""
    gs, gn = trailing(d['g'], t0, look_h)
    if gn < look_h / 8 * 0.8: return None, None
    best = (None, None)
    for v in ('hl', 'lt'):
        s, n = trailing(d[v], t0, look_h)
        if n < look_h * 0.8: continue
        spread = (s - gs) / look_h * 24 * 365      # per-year, fraction
        if best[0] is None or spread > best[0]: best = (spread, v)
    return best


def vfee(v):
    return FEE['HL'] if v == 'hl' else FEE['LT']


def momentum(d, t0, h):
    c = d['c']; a, b = c.get(t0 - h * 3600), c.get(t0 - 3600)
    return (b[3] / a[3] - 1) if a and b else 0


def run(data, K=2, lev=3, short_share=0.5, look_h=168, min_score=0.05, transfer=1.0,
        filt=None, universe=None, label=''):
    coins = [c for c in data if (universe is None or c in universe)]
    hours = sorted(set.union(*[set(data[c]['c']) for c in coins]))
    hours = [t for t in hours if t >= hours[0] + look_h * 3600]
    eq = 1000.0; slots = {}   # coin -> dict(venue, notional, ref, cap)
    daily = collections.defaultdict(float); liqs = transfers = switches = 0
    for i, t in enumerate(hours):
        e0 = eq
        if i % 168 == 0:   # weekly re-selection, using data before t only
            ranked = []
            for c in coins:
                sc, v = score(data[c], t, look_h)
                if sc is None or sc < min_score: continue
                if filt == 'momentum' and momentum(data[c], t, 168) <= 0: continue
                if filt == 'no_momentum' and momentum(data[c], t, 168) > 0.15: continue
                ranked.append((sc, c, v))
            ranked.sort(reverse=True)
            want = {c: v for _, c, v in ranked[:K]}
            for c in list(slots):
                if c not in want or want[c] != slots[c]['venue']:
                    s = slots.pop(c); eq -= s['n'] * (vfee(s['venue']) + FEE['GATE']); switches += 1
            for c, v in want.items():
                if c in slots or t not in data[c]['c']: continue
                cap = eq / K
                n = lev * cap / 2
                eq -= n * (vfee(v) + FEE['GATE'])
                slots[c] = dict(venue=v, n=n, ref=data[c]['c'][t][0], cap=cap)
        idle = eq - sum(s['cap'] for s in slots.values())
        if idle > 0: eq += idle * LEND / (24 * 365)
        for c, s in slots.items():
            d = data[c]
            if t not in d['c']: continue
            o, hi, lo, cl = d['c'][t]
            n, cap = s['n'], s['cap']
            ms, ml = short_share * cap, (1 - short_share) * cap
            dist_s = ms / n - MM; dist_l = ml / n - MM   # liquidation distances (fraction of price)
            move = o / s['ref'] - 1
            if move > 0.5 * dist_s or -move > 0.5 * dist_l:   # top up the losing leg
                eq -= transfer; transfers += 1; s['ref'] = o
            if hi / s['ref'] - 1 > dist_s or 1 - lo / s['ref'] > dist_l:
                eq -= n * (LIQ_COST + FEE['GATE'] + vfee(s['venue'])); liqs += 1; s['ref'] = cl
            eq += n * d[s['venue']].get(t, 0)
            eq -= n * d['g'].get(t, 0)
        daily[t // 86400] += eq - e0
    dd = list(daily.values())
    return dict(label=label, per_day=(eq - 1000) / len(dd), up=sum(x > 0 for x in dd) / len(dd), worst=min(dd),
                liqs=liqs, transfers=transfers, switches=switches, final=eq, days=len(dd))


def show(r):
    print(f"  {r['label']:52} {r['per_day']:+6.2f}  {r['up']*100:4.0f}%  {r['worst']:+8.2f}  {r['liqs']:4}  {r['transfers']:5}  {r['switches']:4}")


if __name__ == '__main__':
    n = int(sys.argv[sys.argv.index('--coins') + 1]) if '--coins' in sys.argv else 40
    data = load(n)
    sol = [c for c in data if c in SOLANA]
    print(f"\n{len(data)} coins with enough history ({len(sol)} Solana-ecosystem). $1,000, ~{len(next(iter(data.values()))['c'])//24} days.")
    print(f"  {'setup':52} {'$/day':>6}  {'up':>4}  {'worst':>8}  {'liqs':>4}  {'moves':>5}  {'sw':>4}")
    print("  -- fixed coin, no rotation (from before, Lighter short, limit orders)")
    for c in ('kBONK', 'FARTCOIN', 'WIF'):
        if c in data: show(run(data, K=1, universe=[c], min_score=-9, label=f'{c} only, 3x'))
    print("  -- weekly rotation, all coins, 3x")
    for K in (1, 2, 3, 5):
        show(run(data, K=K, label=f'top {K}, 7-day lookback'))
    show(run(data, K=3, look_h=336, label='top 3, 14-day lookback'))
    show(run(data, K=3, universe=sol, label='top 3, Solana-ecosystem coins only'))
    print("  -- uneven margin (share on the short leg), top 3")
    for sh in (0.6, 0.7):
        for L in (3, 4):
            show(run(data, K=3, lev=L, short_share=sh, label=f'top 3, {L}x, {int(sh*100)}% margin on short'))
    print("  -- market-signal filters, top 3, 3x")
    show(run(data, K=3, filt='momentum', label='only coins up over the past 7 days'))
    show(run(data, K=3, filt='no_momentum', label='skip coins up >15% in 7 days'))
    show(run(data, K=3, min_score=0.10, label='only if trailing spread > 10%/yr'))
