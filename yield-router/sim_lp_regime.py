"""Simulate $1,000 as a concentrated LP in Meteora's SOL-USDC DLMM pool, with and without a 'bad day' filter.

Data: the pool's real hourly candles and USD volume (GeckoTerminal), ~4 months.
Model (stated assumptions, not exact DLMM accounting):
- Position covers +/- RANGE around the entry price, concentrated-liquidity math (same as a Uniswap v3 range).
- Fee income per hour = pool volume x pool fee x (our share). Our share is set so our fee yield per dollar
  equals the pool's average (volume x fee / TVL), multiplied by how much tighter our range is than the
  pool's typical liquidity (CONC). Only earned while price is inside our range.
- Out of range -> re-center: swap back to 50/50 (pays the swap fee + slippage on half), re-deposit.
- Filter: when the trailing 24h realized volatility or 24h move is too high, exit to USDC lending
  (pays exit swap cost) and re-enter when calm again. Decisions use only past candles.
"""
import json, os, time, math, hashlib, urllib.request, collections, sys

POOL = '5rCf1DM8LjKTw4YqhnoLcngyZYeNnQqztScTogYHAS6'  # Meteora DLMM SOL-USDC, bin step 4
POOL_FEE = 0.0004       # base fee 0.04%; the dynamic fee on volatile hours is ignored (conservative)
POOL_TVL = 2_900_000    # current TVL; used as the average over the period (assumption)
SWAP_COST = 0.0008      # fee + slippage when re-centering or exiting (on the half that is swapped)
LEND_APY = 0.06
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')

def get(u):
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, hashlib.sha1(u.encode()).hexdigest() + '.json')
    if os.path.exists(f) and time.time() - os.path.getmtime(f) < 6 * 3600:
        return json.load(open(f))
    for a in range(6):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'accept': 'application/json'}), timeout=40)); break
        except urllib.error.HTTPError as e:
            if e.code != 429 or a == 5: raise
            time.sleep(10 * (a + 1))
    json.dump(d, open(f, 'w')); return d

def candles(pages=3):
    rows, before = [], ''
    for _ in range(pages):
        u = f'https://api.geckoterminal.com/api/v2/networks/solana/pools/{POOL}/ohlcv/hour?aggregate=1&limit=1000&currency=usd&token=base' + (f'&before_timestamp={before}' if before else '')
        lst = get(u)['data']['attributes']['ohlcv_list']
        if not lst: break
        rows += lst; before = lst[-1][0]
        if len(lst) < 1000: break
    seen = {}
    for t, o, h, l, c, v in rows: seen[t] = (o, h, l, c, v)
    return [(t, *seen[t]) for t in sorted(seen)]

def v3_amounts(L, p, pa, pb):
    """Token amounts (SOL, USDC) for liquidity L at price p in range [pa, pb]."""
    sp, sa, sb = math.sqrt(p), math.sqrt(pa), math.sqrt(pb)
    if p <= pa: return L * (1 / sa - 1 / sb), 0.0
    if p >= pb: return 0.0, L * (sb - sa)
    return L * (1 / sp - 1 / sb), L * (sp - sa)

def open_position(value, p, rng):
    pa, pb = p / (1 + rng), p * (1 + rng)
    x1, y1 = v3_amounts(1.0, p, pa, pb)
    L = value / (x1 * p + y1)
    return L, pa, pb

def simulate(cs, rng=0.05, conc=1.0, vol_cap=None, move_cap=None, capital=1000.0):
    value = capital; L = None; state = 'cash'
    daily = collections.defaultdict(float); recenters = 0; exits = 0; hours_in = 0
    closes = [c[4] for c in cs]
    for i in range(1, len(cs)):
        t, o, h, l, c, vol = cs[i]
        # decide using only data up to the previous candle
        bad = False
        if i > 25:
            rets = [math.log(closes[j] / closes[j - 1]) for j in range(i - 24, i)]
            rv = (sum(r * r for r in rets) / 24) ** 0.5 * math.sqrt(24 * 365)
            mv = abs(closes[i - 1] / closes[i - 25] - 1)
            bad = (vol_cap is not None and rv > vol_cap) or (move_cap is not None and mv > move_cap)
        start = value if state == 'cash' else None
        if state == 'lp':
            x, y = v3_amounts(L, o, pa, pb); start = x * o + y
            if bad:  # exit to USDC
                value = start - x * o * SWAP_COST; state = 'cash'; exits += 1
        if state == 'cash' and not bad and i > 25:
            L, pa, pb = open_position(value - value / 2 * SWAP_COST, o, rng); state = 'lp'
        if state == 'lp':
            # fees while in range; share of pool volume ~ our $ / pool TVL x concentration bonus
            if pa < c < pb:
                x, y = v3_amounts(L, c, pa, pb)
                fee = vol * POOL_FEE * ((x * c + y) / POOL_TVL) * conc * (0.05 / rng)
                hours_in += 1
            else:
                fee = 0
            x, y = v3_amounts(L, c, pa, pb)
            value = x * c + y + fee
            if not (pa < c < pb):  # re-center
                value -= value / 2 * SWAP_COST; L, pa, pb = open_position(value, c, rng); recenters += 1
            else:
                # keep fees as extra value: rebuild L to include them
                L, pa0, pb0 = L, pa, pb
                L = L * value / (x * c + y) if (x * c + y) else L
        else:
            value += value * LEND_APY / (24 * 365)
        daily[t // 86400] += value - (start if start is not None else value)
    d = list(daily.values()); days = len(d)
    hold = capital * (closes[-1] / closes[25] * 0.5 + 0.5)
    return dict(final=value, per_day=(value - capital) / days, worst=min(d), best=max(d), up=sum(1 for x in d if x > 0) / days,
                recenters=recenters, exits=exits, days=days, in_lp=hours_in / len(cs), hold5050=hold)

if __name__ == '__main__':
    cs = candles()
    days = (cs[-1][0] - cs[0][0]) / 86400
    vol_usd = sum(c[5] for c in cs) / days
    print(f"Meteora SOL-USDC (bin 4): {len(cs)} hourly candles, {days:.0f} days, SOL ${cs[0][4]:.0f} -> ${cs[-1][4]:.0f}, avg volume ${vol_usd/1e6:.1f}M/day")
    print(f"Implied pool fee yield at TVL ${POOL_TVL/1e6:.1f}M: {vol_usd*POOL_FEE/POOL_TVL*365*100:.0f}%/yr (base fee only)\n")
    print(f"  {'setup':40} {'end $':>7} {'$/day':>6} {'worst':>7} {'best':>6} {'up':>5} {'re-ctr':>6} {'exits':>5} {'in LP':>6}")
    for rng in (0.03, 0.05, 0.10):
        for vc, mc, lab in ((None, None, 'always in'), (0.6, None, 'out if 24h vol>60%'), (None, 0.04, 'out if 24h move>4%'), (0.6, 0.04, 'out if either')):
            r = simulate(cs, rng=rng, vol_cap=vc, move_cap=mc)
            print(f"  +/-{int(rng*100)}% range, {lab:26} {r['final']:7.0f} {r['per_day']:6.2f} {r['worst']:7.1f} {r['best']:6.1f} {r['up']*100:4.0f}% {r['recenters']:6} {r['exits']:5} {r['in_lp']*100:5.0f}%")
    r = simulate(cs)
    print(f"\n  For reference, just holding 50% SOL / 50% USDC: ${r['hold5050']:.0f};  USDC lending at 6%: ${1000*(1+0.06*r['days']/365):.0f}")
