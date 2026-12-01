"""Attention rotation for the long-term books: move the money to whatever has the attention, rotate out when it fades.

Universe: every Hyperliquid perp (crypto) with daily candles; volume is the attention measure that exists for every
asset historically (24h notional volume vs its own 60-day median = 'attention ratio').
Each day (decisions on yesterday's close, no look-ahead):
  candidates: attention ratio >= A_IN, price above its 20-day average, 7-day return > 0, 60-day median volume >= $5M
  hold up to K assets (equal weight), ranked by attention ratio; an asset leaves when its attention ratio < A_OUT or
  it closes under its 20-day average; empty slots sit in USDC lending (5%/yr). Long perp at 1x: pays/earns real
  hourly funding summed per day; 0.1% per trade.
Compared with: hold SOL, hold BTC, and a 50/50 mix of rotation + SOL. Scored by period (each 6 months) and overall.
Caveat: delisted coins are not in today's universe (survivor bias: real results would be worse).
  python3 rotation_backtest.py
"""
import json, os, time, statistics, collections, sys
import short_pumps as SP

D = SP.D; DAY = 86400
COST, LEND = 0.001, 0.05


def daily(coin):
    f = os.path.join(D, f"1d_{coin.replace(':', '_')}.json")
    if not os.path.exists(f) or time.time() - os.path.getmtime(f) > 20 * 3600:
        now = int(time.time()) * 1000
        d = SP.post({"type": "candleSnapshot", "req": {"coin": coin, "interval": "1d", "startTime": now - 1400 * DAY * 1000, "endTime": now}})
        json.dump(d or [], open(f, 'w')); time.sleep(0.25)
    try: return {x['t'] // 1000 // DAY: (float(x['c']), float(x['v']) * float(x['c'])) for x in json.load(open(f))}
    except Exception: return {}


def funding_daily(coin, start_day):
    f = os.path.join(D, f"fundd_{coin.replace(':', '_')}.json")
    if os.path.exists(f) and time.time() - os.path.getmtime(f) < 20 * 3600: return {int(k): v for k, v in json.load(open(f)).items()}
    out, s = collections.defaultdict(float), start_day * DAY * 1000
    for _ in range(80):
        d = SP.post({"type": "fundingHistory", "coin": coin, "startTime": s})
        if not d: break
        for x in d: out[x['time'] // 1000 // DAY] += float(x['fundingRate'])
        s = d[-1]['time'] + 1
        if len(d) < 500: break
        time.sleep(0.15)
    json.dump(out, open(f, 'w')); return dict(out)


class LazyFunding(dict):
    """Funding history fetched only for coins the rotation actually holds."""
    def __init__(self, start): super().__init__(); self.start = start
    def get(self, c, default=None):
        if c not in self: self[c] = funding_daily(c, self.start)
        return dict.get(self, c, default)


def universe():
    """Businesses only (rotation_universe.json): tokenized stocks/indices, revenue protocols, major chains. No memes."""
    U = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rotation_universe.json')))
    return U['stocks'] + U['crypto_business'] + U['chains']


def load():
    coins = universe()
    data = {}
    for c in coins:
        d = daily(c)
        if len(d) >= 120: data[c] = d
    return data


def run(data, fund, K=3, A_IN=2.5, A_OUT=1.3, start=None, end=None, exclude=(), trail=None, max_chase=None, cool=0):
    days = sorted({d for v in data.values() for d in v})
    start = start or days[0] + 70; end = end or days[-1]
    val, hold, trades, peak, mdd = 1000.0, {}, 0, 1000.0, 0.0
    best, stopped = {}, {}          # safety net: best close since entry; coins stopped out (no re-entry for `cool` days)
    for d in [x for x in days if start <= x <= end]:
        # today's returns for holdings (decided yesterday)
        new = 0.0; cash = val * (1 - len(hold) / K)
        for c, w in hold.items():
            p0, p1 = data[c].get(d - 1, (None,))[0], data[c].get(d, (None,))[0]
            r = p1 / p0 if p0 and p1 else 1.0
            new += val / K * (r - fund.get(c, {}).get(d, 0.0))        # long pays positive funding
        val = new + cash * (1 + LEND / 365)
        peak = max(peak, val); mdd = max(mdd, 1 - val / peak)
        # decide for tomorrow on today's close
        def ind(c):
            s = data[c]; p = s.get(d, (None, 0))[0]
            if not p: return None
            vols = [s[d - k][1] for k in range(1, 61) if d - k in s]; ps = [s[d - k][0] for k in range(0, 20) if d - k in s]
            if len(vols) < 40 or len(ps) < 15: return None
            med = statistics.median(vols); att = statistics.mean([s[d - k][1] for k in range(0, 2) if d - k in s]) / med if med else 0
            r7 = p / s[d - 7][0] - 1 if d - 7 in s else 0
            return dict(att=att, above=p > sum(ps) / len(ps), r7=r7, med=med)
        I = {c: ind(c) for c in data if c not in exclude}
        for c in list(hold):
            x = I.get(c); p = data[c].get(d, (None,))[0]
            if p: best[c] = max(best.get(c, p), p)
            hit = trail and p and p < best[c] * (1 - trail)            # fell `trail` from its best close: to USDC
            if not x or x['att'] < A_OUT or not x['above'] or hit:
                del hold[c]; best.pop(c, None); val -= val / K * COST; trades += 1
                if hit: stopped[c] = d
        cand = sorted([c for c, x in I.items() if x and c not in hold and x['att'] >= A_IN and x['above'] and x['r7'] > 0 and x['med'] >= 5e6
                       and (max_chase is None or x['r7'] <= max_chase) and d - stopped.get(c, -999) >= cool],
                      key=lambda c: -I[c]['att'])
        for c in cand[:K - len(hold)]:
            hold[c] = 1; best[c] = data[c][d][0]; val -= val / K * COST; trades += 1
    return dict(val=val, mdd=mdd, trades=trades)


def hold_val(s, start, end):
    ds = [d for d in sorted(s) if start <= d <= end]
    return 1000 * s[ds[-1]][0] / s[ds[0] - 1][0] if ds and ds[0] - 1 in s else None


def main():
    data = load()
    start_all = min(data['SOL']) + 70; last = max(data['SOL'])
    fund = LazyFunding(start_all)
    print(f"{len(data)} perps, {time.strftime('%Y-%m-%d', time.gmtime(start_all * DAY))} .. {time.strftime('%Y-%m-%d', time.gmtime(last * DAY))}\n")
    periods = [(s, min(s + 182, last)) for s in range(start_all, last - 60, 182)]
    print(f"{'period':23} {'SOL hold':>9} {'BTC hold':>9} " + ' '.join(f'{f"K{k} in{a}":>10}' for k, a in ((3, 2.5), (3, 2.0), (5, 2.5), (1, 3.0))))
    tot = collections.defaultdict(list)
    for s, e in periods + [(start_all, last)]:
        row = [hold_val(data['SOL'], s, e), hold_val(data['BTC'], s, e)]
        for k, a in ((3, 2.5), (3, 2.0), (5, 2.5), (1, 3.0)):
            r = run(data, fund, K=k, A_IN=a, start=s, end=e); row.append(r['val']); tot[(k, a)].append(r)
        lab = ('ALL ' if (s, e) == (start_all, last) else '') + time.strftime('%Y-%m-%d', time.gmtime(s * DAY)) + '..' + time.strftime('%m-%d', time.gmtime(e * DAY))
        print(f"{lab:23} " + ' '.join(f"{(x or 0):9,.0f}" if i < 2 else f"{x:10,.0f}" for i, x in enumerate(row)))
    r = run(data, fund, start=start_all, end=last)
    print(f"\nK3 in2.5 overall: worst drop {r['mdd'] * 100:.0f}%, {r['trades']} trades")


def run_vehicles(data, fund, K=3, A_IN=2.5, A_OUT=1.3, start=None, end=None, trail=0.20, max_chase=0.5, fee_k=0.001, lp_mode='hedged', choose=True):
    """Rotation where each held asset is re-assigned a vehicle every day:
      spot      trend strong (close above its 20d and 50d averages, 7d return > 0)
      LP        attention still high but the trend stalls (above the 50d, below the 20d): full-range pool, value moves
                with sqrt(price); fee income per day = fee_k x attention ratio (volume vs its 60d median), i.e. 0.1%/day
                at normal volume with fee_k=0.001 (assumption, also run at half). lp_mode 'hedged' shorts the pool's
                coin half on the perp (no price exposure, pays/earns funding).
      exit      below the 50d, attention < A_OUT, or the trailing stop: USDC lending, slot rotates.
    choose=False holds every position as spot (the plain rotation) for comparison. 0.1% per switch."""
    days = sorted({d for v in data.values() for d in v})
    start = start or days[0] + 70; end = end or days[-1]
    val, hold, peak, mdd, trades = 1000.0, {}, 1000.0, 0.0, 0
    best, stopped, use = {}, {}, collections.Counter()
    def ma(c, d, n):
        xs = [data[c][d - k][0] for k in range(n) if d - k in data[c]]
        return sum(xs) / len(xs) if len(xs) >= n * 0.7 else None
    for d in [x for x in days if start <= x <= end]:
        new = 0.0; cash = val * (1 - len(hold) / K)
        for c, veh in hold.items():
            p0, p1 = data[c].get(d - 1, (None,))[0], data[c].get(d, (None,))[0]
            r = p1 / p0 if p0 and p1 else 1.0; f = fund.get(c, {}).get(d, 0.0); slot = val / K; use[veh] += 1
            if veh == 'spot': new += slot * (r - f)
            else:
                med = statistics.median([data[c][d - k][1] for k in range(1, 61) if d - k in data[c]] or [1])
                att = data[c].get(d, (0, 0))[1] / med if med else 1
                g = r ** 0.5 + fee_k * min(att, 10)
                if veh == 'lp_hedged': g += -0.5 * (r - 1) + 0.5 * f      # short the coin half: removes ~half the move, earns funding
                new += slot * g
        val = new + cash * (1 + LEND / 365)
        peak = max(peak, val); mdd = max(mdd, 1 - val / peak)
        def ind(c):
            s = data[c]; p = s.get(d, (None, 0))[0]
            if not p: return None
            vols = [s[d - k][1] for k in range(1, 61) if d - k in s]
            if len(vols) < 40: return None
            med = statistics.median(vols); att = statistics.mean([s[d - k][1] for k in range(0, 2) if d - k in s]) / med if med else 0
            m20, m50 = ma(c, d, 20), ma(c, d, 50)
            if not m20 or not m50: return None
            return dict(p=p, att=att, m20=m20, m50=m50, r7=p / s[d - 7][0] - 1 if d - 7 in s else 0, med=med)
        I = {c: ind(c) for c in data}
        for c in list(hold):
            x = I.get(c)
            if x: best[c] = max(best.get(c, x['p']), x['p'])
            hit = x and trail and x['p'] < best[c] * (1 - trail)
            if not x or x['att'] < A_OUT or x['p'] < x['m50'] or hit:
                del hold[c]; best.pop(c, None); val -= val / K * COST; trades += 1
                if hit: stopped[c] = d
                continue
            veh = 'spot' if (not choose or (x['p'] > x['m20'] and x['r7'] > 0)) else ('lp_hedged' if lp_mode == 'hedged' else 'lp')
            if veh != hold[c]: hold[c] = veh; val -= val / K * COST; trades += 1
        cand = sorted([c for c, x in I.items() if x and c not in hold and x['att'] >= A_IN and x['p'] > x['m20'] and x['r7'] > 0 and x['med'] >= 5e6
                       and (max_chase is None or x['r7'] <= max_chase) and d - stopped.get(c, -999) >= 7], key=lambda c: -I[c]['att'])
        for c in cand[:K - len(hold)]:
            hold[c] = 'spot'; best[c] = I[c]['p']; val -= val / K * COST; trades += 1
    return dict(val=val, mdd=mdd, trades=trades, use={k: round(v / max(1, sum(use.values())), 2) for k, v in use.items()})


def vehicles():
    data = load(); start_all = min(data['SOL']) + 70; last = max(data['SOL']); fund = LazyFunding(start_all)
    periods = [(s, min(s + 182, last)) for s in range(start_all, last - 60, 182)]
    V = [('rotation, spot only (trail 20%, no chase >50%)', dict(choose=False)),
         ('daily vehicle: spot / LP+hedge / USDC', dict()),
         ('daily vehicle: spot / LP (unhedged) / USDC', dict(lp_mode='lp')),
         ('daily vehicle, LP fees at half', dict(fee_k=0.0005)),
         ('daily vehicle, no trailing stop', dict(trail=None))]
    print('6-month periods ($1,000 each) | overall | worst drop | time in each vehicle')
    for name, kw in V:
        vals = [run_vehicles(data, fund, start=s, end=e, **kw)['val'] for s, e in periods]
        r = run_vehicles(data, fund, start=start_all, end=last, **kw)
        print(f"{name:48} " + ' '.join(f'{v:6,.0f}' for v in vals) + f" | {r['val']:7,.0f} | {r['mdd'] * 100:3.0f}% | won {sum(v > 1000 for v in vals)}/{len(vals)} | {r['use']}")
    print(f"{'hold SOL':48} " + ' '.join(f"{hold_val(data['SOL'], s, e) or 0:6,.0f}" for s, e in periods) + f" | {hold_val(data['SOL'], start_all, last):7,.0f}")
    print(f"{'hold BTC':48} " + ' '.join(f"{hold_val(data['BTC'], s, e) or 0:6,.0f}" for s, e in periods) + f" | {hold_val(data['BTC'], start_all, last):7,.0f}")


def nets():
    """Safety-net variants on the K=3 rotation: trailing stop to USDC, no-chase cap on the 7-day run, cool-off."""
    data = load(); start_all = min(data['SOL']) + 70; last = max(data['SOL']); fund = LazyFunding(start_all)
    periods = [(s, min(s + 182, last)) for s in range(start_all, last - 60, 182)]
    V = [('no net', {}), ('trail 15%', dict(trail=0.15)), ('trail 25%', dict(trail=0.25)), ('no chase >50%/7d', dict(max_chase=0.5)),
         ('no chase >30%/7d', dict(max_chase=0.3)), ('trail 15% + no chase >50%', dict(trail=0.15, max_chase=0.5)),
         ('trail 20% + no chase >50% + 7d cool-off', dict(trail=0.20, max_chase=0.5, cool=7))]
    print('period values ($1,000 each, 6-month periods) | overall | worst drop')
    for name, kw in V:
        vals = [run(data, fund, K=3, A_IN=2.5, start=s, end=e, **kw)['val'] for s, e in periods]
        r = run(data, fund, K=3, A_IN=2.5, start=start_all, end=last, **kw)
        print(f"{name:40} " + ' '.join(f'{v:6,.0f}' for v in vals) + f" | {r['val']:7,.0f} | {r['mdd'] * 100:3.0f}%  won {sum(v > 1000 for v in vals)}/{len(vals)}")
    print(f"{'hold SOL':40} " + ' '.join(f"{hold_val(data['SOL'], s, e) or 0:6,.0f}" for s, e in periods) + f" | {hold_val(data['SOL'], start_all, last):7,.0f}")
    print(f"{'hold BTC':40} " + ' '.join(f"{hold_val(data['BTC'], s, e) or 0:6,.0f}" for s, e in periods) + f" | {hold_val(data['BTC'], start_all, last):7,.0f}")


if __name__ == '__main__':
    nets() if 'nets' in sys.argv else vehicles() if 'vehicles' in sys.argv else main()
