"""Backfill the shadow books from history: every coin the narrative scanner logged (live/ and tracker_data/ snapshot
logs) is replayed on GeckoTerminal 5-minute candles from the moment it was first seen, under every rule set in
shadow.py. Within a candle the low is applied before the high (pessimistic). Entry is the first candle's open plus
1% (a typical Jupiter price impact for $50 on these coins).

  python3 shadow_backfill.py           coins that passed the checks or missed by one check
  python3 shadow_backfill.py all       every logged coin with >= $8k liquidity (bigger sample, weaker coins)
"""
import json, os, sys, time, subprocess, collections
import shadow as SH

HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(HERE, 'data', 'gt5m'); os.makedirs(CACHE, exist_ok=True)


def get(url):
    for a in range(4):
        r = subprocess.run(['curl', '-s', '-m', '30', '-A', 'Mozilla/5.0', url], capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
            if isinstance(d, dict) and d.get('status') == 429 or 'Rate' in r.stdout[:200]: raise ValueError
            return d
        except Exception:
            time.sleep(15 * (a + 1))
    return None


def candles(mint, t0):
    f = os.path.join(CACHE, f'{mint}_{t0}.json')
    if os.path.exists(f): return json.load(open(f))
    pools = get(f'https://api.geckoterminal.com/api/v2/networks/solana/tokens/{mint}/pools?page=1')
    try: pool = pools['data'][0]['attributes']['address']
    except Exception: return []
    time.sleep(2.2)
    d = get(f'https://api.geckoterminal.com/api/v2/networks/solana/pools/{pool}/ohlcv/minute?aggregate=5&limit=1000'
            f'&before_timestamp={t0 + 50 * 3600}&currency=usd&token={mint}')
    time.sleep(2.2)
    try: bars = sorted([b for b in d['data']['attributes']['ohlcv_list'] if b[0] >= t0 - 300], key=lambda b: b[0])
    except Exception: bars = []
    json.dump(bars, open(f, 'w')); return bars


def signals(mode):
    rows = []
    for p in ('live/narrative_snapshots.jsonl', 'tracker_data/narrative_snapshots.jsonl'):
        fp = os.path.join(HERE, p)
        if os.path.exists(fp): rows += [json.loads(l) for l in open(fp)]
    first = {}
    for r in sorted(rows, key=lambda r: r['t']):
        for p in r['picks']:
            near = not p.get('ok') and len(p.get('failed') or []) == 1 and (p.get('liq') or 0) >= 4000
            keep = (p.get('ok') or near) if mode != 'all' else (p.get('liq') or 0) >= 8000
            if keep and p['mint'] not in first and p['sym'].upper() not in ('ZEC', 'CBBTC', 'WBTC', 'WLFI'):
                first[p['mint']] = dict(t=r['t'], sym=p['sym'], ok=p.get('ok'), failed=(p.get('failed') or [None])[0], p=p)
    return first


def replay(bars, t0):
    entry = bars[0][1] * 1.01
    out = {}
    for n, V in SH.VARIANTS.items():
        x = SH._new_var(V)
        for b in bars:
            age = (b[0] - t0) / 3600
            for px in (b[3], b[2]):                 # low first, then high
                SH._step(V, x, px / entry - 1, age)
            SH._step(V, x, b[4] / entry - 1, age)
            if x['result'] is not None: break
        if x['result'] is None:                     # ran out of data: mark at the last close
            x['result'] = x['realized'] + x['left'] * ((bars[-1][4] / entry - 1) / 1 if not x.get('base') else (bars[-1][4] / entry) / x['base'] - 1) - SH.FEE
            x['exit'] = 'end of data'
        out[n] = (x['result'], x['exit'])
    return out


def main():
    mode = 'all' if 'all' in sys.argv else 'pass'
    sig = signals(mode); res = []
    for mint, s in sig.items():
        bars = candles(mint, int(s['t']))
        if len(bars) < 12: continue
        r = replay(bars, int(s['t']))
        p = s['p']
        res.append(dict(sym=s['sym'], ok=s['ok'], tags=dict(chg1h_up=(p.get('chg1h') or 0) > 0, chg24h_under_150=(p.get('chg24h') or 0) < 150,
                                                         revival=p.get('topic') == 'revival', link=p.get('link') or 'name', liq=p.get('liq')), r=r, hours=len(bars) / 12))
    print(f"{len(res)} of {len(sig)} signals with 5-minute history ({mode}).\n")
    for n in SH.VARIANTS:
        v = [x['r'][n][0] for x in res]
        if v: print(f"  {n:38} total {sum(v) * 50:+8.2f}$  avg {sum(v) / len(v) * 100:+6.1f}%  won {sum(a > 0 for a in v)}/{len(v)}")
    print()
    live = 'live: -25 / half +25 / +50 / 24h'
    for tag in ('chg1h_up', 'chg24h_under_150', 'revival'):
        for val in (True, False):
            v = [x['r'][live][0] for x in res if x['tags'][tag] == val]
            if v: print(f"  {tag}={val!s:5}  n={len(v):3}  live-rule avg {sum(v) / len(v) * 100:+6.1f}%")
    v = [x['r'][live][0] for x in res if x['tags']['chg1h_up'] and x['tags']['chg24h_under_150']]
    if v: print(f"  live entry filter (1h up, 24h < +150%) n={len(v)} avg {sum(v) / len(v) * 100:+.1f}%")
    print()
    for x in sorted(res, key=lambda x: x['r'][live][0]):
        print(f"  {x['sym'][:10]:10} {'pass' if x['ok'] else 'near'} " + ' '.join(f"{x['r'][n][0] * 100:+5.0f}" for n in SH.VARIANTS) + f"   ({x['hours']:.0f}h data)")
    json.dump(res, open(os.path.join(HERE, 'live', f'shadow_backfill_{mode}.json'), 'w'))


if __name__ == '__main__':
    main()
