"""Find legitimate Solana coins where buyers outweigh sellers over 1h, 6h and 24h (Jupiter token data).

Legitimacy filters (all required):
  verified on Jupiter; mint and freeze authority disabled (or a 'strict'/'major' token); liquidity >= $250k;
  market cap >= $5M; first pool >= 14 days old; organic score >= 50; top holders <= 70% of supply;
  organic share of volume >= 2% and organic volume >= $500 in the last hour and $10k in 24h (so ratios mean something).
Ratios add $1,000 to both sides to damp tiny samples.
Flow, per window: organic buy volume / organic sell volume, net buyers, holder change, price change.
"Consistent buy pressure" = organic buy/sell >= 1.15 in every window (1h, 6h, 24h) and more buyers than sellers.

Usage:
  python3 flow_scanner.py            # scan now, print, save a snapshot (data/flow/snapshots.jsonl)
  python3 flow_scanner.py --loop 15 10   # every 15 min, 10 times (forward test)
  python3 flow_scanner.py --eval     # did strong buy pressure come before price gains? (needs snapshots >= 1h old)
"""
import json, os, sys, time, math, subprocess, statistics, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, 'data', 'flow'); os.makedirs(D, exist_ok=True)
LISTS = [f'{k}/{w}' for k in ('toptraded', 'toporganicscore', 'toptrending') for w in ('1h', '6h', '24h')]
SKIP = {'SOL', 'USDC', 'USDT', 'PYUSD', 'USDS', 'USDG', 'USD1', 'EURC', 'CBBTC', 'WBTC', 'ETH', 'WETH', 'JITOSOL', 'MSOL', 'JUPSOL', 'INF', 'BNSOL', 'JLP', 'HSOL', 'BBSOL', 'DSOL', 'PSOL', 'VSOL', 'JSOL', 'BSOL', 'USDE', 'FDUSD', 'SYRUPUSDC', 'CASH'}
WINDOWS = ('1h', '6h', '24h')


def get(url):
    r = subprocess.run(['curl', '-s', '-m', '40', '-A', 'Mozilla/5.0', url], capture_output=True, text=True)
    try: return json.loads(r.stdout)
    except Exception: return None


def token_list(url):
    """A Jupiter token list, or [] when the API answers with an error object (rate limit, outage)."""
    d = get(url)
    return [t for t in d if isinstance(t, dict) and t.get('id')] if isinstance(d, list) else []


def legit(t, now):
    a = t.get('audit') or {}; tags = set(t.get('tags') or [])
    fp = (t.get('firstPool') or {}).get('createdAt')
    age = (now - dt.datetime.fromisoformat(fp.replace('Z', '+00:00'))).days if fp else 0
    checks = {
        'verified': bool(t.get('isVerified')),
        'mint/freeze off': (a.get('mintAuthorityDisabled') and a.get('freezeAuthorityDisabled')) or bool(tags & {'strict', 'major'}),
        'liquidity': (t.get('liquidity') or 0) >= 2.5e5,
        'mcap': (t.get('mcap') or 0) >= 5e6,
        'age': age >= 14,
        'organic score': (t.get('organicScore') or 0) >= 50,
        'holders not concentrated': (a.get('topHoldersPercentage') or 0) <= 70,
    }
    return all(checks.values()), age


def flow(t):
    out = {}
    for w in WINDOWS:
        s = t.get(f'stats{w}') or {}
        bo, so = s.get('buyOrganicVolume') or 0, s.get('sellOrganicVolume') or 0
        b, sl = s.get('buyVolume') or 0, s.get('sellVolume') or 0
        k = 1000.0   # damp tiny samples: $217 of trades can't make a 358x ratio
        out[w] = dict(ratio=(bo + k) / (so + k), org_vol=bo + so, vol=b + sl, org_buyers=s.get('numOrganicBuyers') or 0,
                      org_share=(bo + so) / (b + sl) if b + sl > 0 else 0, net_buyers=s.get('numNetBuyers') or 0,
                      holders=s.get('holderChange'), price=s.get('priceChange') or 0)
    return out


def scan():
    now = dt.datetime.now(dt.timezone.utc)
    toks = {}
    for t in token_list('https://lite-api.jup.ag/tokens/v2/tag?query=verified'):   # full verified universe
        if (t.get('mcap') or 0) >= 5e6 and (t.get('liquidity') or 0) >= 2.5e5: toks[t['id']] = t
    for l in LISTS:
        for t in token_list(f'https://lite-api.jup.ag/tokens/v2/{l}?limit=100'):
            toks[t['id']] = t
    # also always include the plan's coins
    try:
        for c in json.load(open(os.path.join(HERE, 'plan.json')))['coins'].values():
            if c['mint'] not in toks:
                r = token_list(f"https://lite-api.jup.ag/tokens/v2/search?query={c['mint']}")
                if r: toks[c['mint']] = r[0]
    except Exception:
        pass
    rows = []
    for mint, t in toks.items():
        if (t.get('symbol') or '').upper() in SKIP: continue
        ok, age = legit(t, now)
        if not ok: continue
        f = flow(t)
        if f['24h']['org_share'] < 0.02 or f['1h']['org_vol'] < 500 or f['24h']['org_vol'] < 10000: continue
        consistent = all(f[w]['ratio'] >= 1.15 for w in WINDOWS) and f['1h']['net_buyers'] > 0
        score = sum(math.log(min(max(f[w]['ratio'], 0.2), 5)) * wt for w, wt in (('1h', 0.5), ('6h', 0.3), ('24h', 0.2)))
        rows.append(dict(name=t.get('name'), top_holders=(t.get('audit') or {}).get('topHoldersPercentage'), mint=mint, sym=t['symbol'], price=t.get('usdPrice'), mcap=t.get('mcap'), liq=t.get('liquidity'),
                         holders=t.get('holderCount'), organic=t.get('organicScore'), age=age, flow=f, score=score, consistent=consistent))
    rows.sort(key=lambda r: -r['score'])
    return dict(t=int(time.time()), rows=rows, n_seen=len(toks))


def show(s, top=25):
    print(f"{dt.datetime.fromtimestamp(s['t'], dt.timezone.utc):%Y-%m-%d %H:%M} UTC: {s['n_seen']} tokens seen, {len(s['rows'])} passed the legitimacy filters, "
          f"{sum(r['consistent'] for r in s['rows'])} with consistent buy pressure (organic buy/sell >= 1.15 in 1h, 6h and 24h)\n")
    print(f"  {'token':10} {'price':>10} {'mcap':>8} {'buy/sell 1h':>11} {'6h':>5} {'24h':>5} {'net buyers 1h':>13} {'holders 24h':>11} {'price 1h':>8} {'24h':>6} {'organic % of vol':>16}")
    for r in s['rows'][:top]:
        f = r['flow']; mark = ' *' if r['consistent'] else ''
        print(f"  {r['sym'][:10]:10} {r['price']:10.4g} ${(r['mcap'] or 0) / 1e6:6.0f}M {f['1h']['ratio']:11.2f} {f['6h']['ratio']:5.2f} {f['24h']['ratio']:5.2f} "
              f"{f['1h']['net_buyers']:13} {(f['24h']['holders'] or 0):+10.1f}% {f['1h']['price']:+7.1f}% {f['24h']['price']:+5.0f}% {f['24h']['org_share'] * 100:15.0f}%{mark}")
    print("\n  * = consistent buy pressure. Organic = Jupiter's estimate of real (non-bot) trading.")


def save(s, path=None):
    with open(path or os.path.join(D, 'snapshots.jsonl'), 'a') as fo:
        fo.write(json.dumps(dict(t=s['t'], rows=[dict(mint=r['mint'], sym=r['sym'], price=r['price'], score=r['score'], consistent=r['consistent'],
                                                       r1=r['flow']['1h']['ratio'], r6=r['flow']['6h']['ratio'], r24=r['flow']['24h']['ratio'],
                                                       p1=r['flow']['1h']['price'], p24=r['flow']['24h']['price']) for r in s['rows']])) + '\n')


def prices(mints):
    out = {}
    for i in range(0, len(mints), 50):
        d = get('https://lite-api.jup.ag/price/v3?ids=' + ','.join(mints[i:i + 50])) or {}
        out.update({m: v['usdPrice'] for m, v in d.items() if v and v.get('usdPrice')})
    return out


def evaluate(min_age_h=1.0, path=None):
    snaps = [json.loads(l) for l in open(path or os.path.join(D, 'snapshots.jsonl'))]
    now = time.time(); old = [s for s in snaps if now - s['t'] >= min_age_h * 3600]
    if not old: print('no snapshots old enough yet'); return
    mints = sorted({r['mint'] for s in old for r in s['rows']}); px = prices(mints)
    groups = {'consistent buy pressure': [], 'top 10 by flow score': [], 'bottom 10 by flow score': [], 'all legit tokens': []}
    for s in old:
        rs = [r for r in s['rows'] if r['mint'] in px and r['price']]
        fw = lambda r: px[r['mint']] / r['price'] - 1
        groups['consistent buy pressure'] += [fw(r) for r in rs if r['consistent']]
        groups['top 10 by flow score'] += [fw(r) for r in rs[:10]]
        groups['bottom 10 by flow score'] += [fw(r) for r in rs[-10:]]
        groups['all legit tokens'] += [fw(r) for r in rs]
    hrs = statistics.mean((now - s['t']) / 3600 for s in old)
    print(f"Forward test: {len(old)} snapshots, prices checked now (avg {hrs:.1f} h later)")
    for k, v in groups.items():
        if v: print(f"  {k:26} n={len(v):4}  avg {statistics.mean(v) * 100:+6.2f}%  median {statistics.median(v) * 100:+6.2f}%  up {sum(x > 0 for x in v) / len(v) * 100:3.0f}%")
    print("  Costs to chase on Solana DEXs are ~0.3-1% per round trip (fees + slippage) for these sizes.")


if __name__ == '__main__':
    if '--eval' in sys.argv:
        evaluate()
    elif '--loop' in sys.argv:
        i = sys.argv.index('--loop'); every, n = int(sys.argv[i + 1]), int(sys.argv[i + 2])
        for k in range(n):
            s = scan(); save(s); print(f"snapshot {k + 1}/{n}: {len(s['rows'])} legit, {sum(r['consistent'] for r in s['rows'])} consistent", flush=True)
            if k < n - 1: time.sleep(every * 60)
    else:
        s = scan(); save(s); show(s)
