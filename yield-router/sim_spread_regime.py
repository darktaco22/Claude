"""Simulate the cross-exchange funding spread trade on $1,000 with leverage and a 'calm market' filter.

Short perp on Hyperliquid, long perp on Gate, equal size. Hourly steps over ~165 days of real data.
- Funding: Hyperliquid hourly, Gate every 8h (both real history).
- Margin is split 50/50 and re-balanced once a day (one transfer, costs TRANSFER_USD).
- If price rises enough since the last re-balance to breach the short leg's maintenance margin, the short is
  liquidated: we lose LIQ_COST of its notional (penalty + slippage), pay to re-open, and carry on.
  (Symmetric for the long leg on a fall.)
- Filter: when trailing 72h realized volatility is above VOL_CAP, cut to SAFE_LEV (or exit to lending).
- Money not in the trade earns LEND_APY.
"""
import json, urllib.request, time, collections, math, sys

import os, hashlib
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
def _fetch(req, key):
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, hashlib.sha1(key.encode()).hexdigest() + '.json')
    if os.path.exists(f) and time.time() - os.path.getmtime(f) < 6 * 3600:
        return json.load(open(f))
    for attempt in range(6):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=40)); break
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 5: raise
            time.sleep(5 * (attempt + 1))
    json.dump(d, open(f, 'w')); time.sleep(0.3); return d
def post(b):
    r = urllib.request.Request('https://api.hyperliquid.xyz/info', data=json.dumps(b).encode(), headers={'Content-Type': 'application/json'})
    return _fetch(r, json.dumps(b, sort_keys=True))
def get(u):
    return _fetch(urllib.request.Request(u, headers={'User-Agent': 'research'}), u)

NOW = int(time.time()) // 3600 * 3600; START = NOW - 165 * 86400
def hl_funding(c):
    rows, s = [], START * 1000
    while True:
        d = post({"type": "fundingHistory", "coin": c, "startTime": s})
        if not d: break
        rows += d; s = d[-1]['time'] + 1
        if len(d) < 500: break
    return {x['time'] // 3600000 * 3600: float(x['fundingRate']) for x in rows}
def hl_candles(c):
    out, s = {}, START * 1000
    while s < NOW * 1000:
        d = post({"type": "candleSnapshot", "req": {"coin": c, "interval": "1h", "startTime": s, "endTime": NOW * 1000}})
        if not d: break
        for x in d: out[x['t'] // 1000] = (float(x['o']), float(x['h']), float(x['l']), float(x['c']))
        s = d[-1]['t'] + 3600000
        if len(d) < 500: break
    return out
def gate_funding(c):
    out, to = {}, NOW
    while True:
        d = get(f'https://api.gateio.ws/api/v4/futures/usdt/funding_rate?contract={c}&limit=1000&from={START}&to={to}')
        if not d: break
        for x in d: out[x['t'] // 3600 * 3600] = float(x['r'])
        to = min(x['t'] for x in d) - 1
        if len(d) < 1000: break
    return out

REBAL_AT = 0.5; FEE = 0.0004; LIQ_COST = 0.03; TRANSFER_USD = 1.0; LEND_APY = 0.06; CAPITAL = 1000.0

def simulate(data, lev, vol_cap=None, safe_lev=0, label=''):
    h, g, cnd = data
    hours = sorted(t for t in cnd if t in h)
    eq = CAPITAL; cur_lev = 0; ref = None; liqs = 0; transfers = 0; daily = collections.defaultdict(float)
    rets = []
    for i, t in enumerate(hours):
        o, hi, lo, c = cnd[t]
        # trailing 72h realized vol (annualized) from closes, no look-ahead
        if i >= 73:
            r = [math.log(cnd[hours[j]][3] / cnd[hours[j - 1]][3]) for j in range(i - 72, i)]
            vol = (sum(x * x for x in r) / 72) ** 0.5 * math.sqrt(24 * 365)
        else:
            vol = 9
        want = lev if (vol_cap is None or vol < vol_cap) else safe_lev
        start_eq = eq
        if want != cur_lev:  # resize both legs
            eq -= abs(want - cur_lev) * eq / 2 * 2 * FEE
            cur_lev = want; ref = o
        if cur_lev:
            notional = cur_lev * eq / 2           # per leg
            # daily margin re-balance
            if ref is None: ref = o
            mm = 1 / cur_lev - 0.5 / 10            # liquidation distance (maint. margin ~ half of 10x initial)
            if abs(o / ref - 1) > mm * REBAL_AT:   # move margin only when needed
                eq -= TRANSFER_USD; transfers += 1; ref = o
            hit_short = hi / ref - 1 > mm
            hit_long = 1 - lo / ref > mm
            if hit_short or hit_long:
                liqs += 1
                eq -= notional * (LIQ_COST + 2 * FEE)  # penalty+slippage, plus re-open the leg
                ref = c
            eq += notional * h[t]                    # short on HL receives positive funding
            if t in g: eq -= notional * g[t]         # long on Gate pays positive funding
            idle = eq * max(0, 1 - 1)                # all capital is margin; lending only when flat
        else:
            eq += eq * LEND_APY / (24 * 365)
        daily[t // 86400] += eq - start_eq
    days = len(daily)
    d = list(daily.values())
    return dict(transfers=transfers, label=label, final=eq, per_day=(eq - CAPITAL) / days, liqs=liqs,
                worst_day=min(d), pos_days=sum(1 for x in d if x > 0) / days, days=days)

if __name__ == '__main__':
    coins = [('FARTCOIN', 'FARTCOIN_USDT'), ('kBONK', 'BONK_USDT'), ('WIF', 'WIF_USDT')]
    for hc, gc in coins:
        data = (hl_funding(hc), gate_funding(gc), hl_candles(hc))
        print(f"\n{hc}: $1,000, short Hyperliquid / long Gate, {LIQ_COST*100:.0f}% loss per liquidation, $1 per daily transfer")
        print(f"  {'setup':34} {'end $':>8} {'$/day':>6} {'liqs':>5} {'worst day':>10} {'days up':>8}")
        runs = [simulate(data, L, label=f'{L}x always') for L in (2, 3, 5, 8)]
        runs += [simulate(data, L, vol_cap=vc, safe_lev=0, label=f'{L}x when vol<{int(vc*100)}%, else lend') for L in (5, 8) for vc in (0.6, 0.9)]
        for r in runs:
            print(f"  {r['label']:34} {r['final']:8.0f} {r['per_day']:6.2f} {r['liqs']:5} {r['worst_day']:10.2f} {r['pos_days']*100:7.0f}%")
