"""Which Solana tokens held up best in the 2025-26 bear market, and which have real (and steady) revenue?

Prices: GeckoTerminal daily candles from each token's most liquid pool (USD). Revenue: DefiLlama.
Scores use only past data. Output: resilience_screen.txt and data/screen.json (for the watcher).
"""
import json, os, subprocess, time, statistics, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, 'data', 'gt'); os.makedirs(D, exist_ok=True)
TOKENS = {  # symbol: (mint, DefiLlama revenue slug or None, has perp on Hyperliquid/Lighter/Pacifica)
    'SOL': ('So11111111111111111111111111111111111111112', None, True),
    'JitoSOL': ('J1toso1uCk3RLmjorhTtrVwY9HJ7X8V9yYac6Y7kGCPn', 'jito', False),
    'cbBTC': ('cbbtcf3aa214zXHbiAZQwf4122FBYbraNdFqgw4iMij', None, True),
    'ZEC': ('A7bdiYdS5GjqGFtxf17ppRHtDKPkkRqbKtR27dxvQXaS', None, True),
    'PUMP': ('pumpCmXqMfrsAkQ5r49WcJnRayYRqmXz6ae8H7H9Dfn', 'pump.fun', True),
    'NEET': ('Ce2gx9KGXJ6C9Mp5b5x1sn9Mg87JwEbrQby4Zqo3pump', None, False),
    'JUP': ('JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN', 'jupiter', True),
    'JTO': ('jtojtomepa8beP8AuQc6eXt5FriJwfFMwQx2v2f9mCL', 'jito', True),
    'RAY': ('4k3Dyjzvzp8eMZWUXbBCjEvwSkkk59S5iCNLY3QrkX6R', 'raydium', True),
    'KMNO': ('KMNo3nJsBXfcpJTVhZcXLW7RmTwTt4GVFE7suUBo9sS', 'kamino', False),
    'MET': ('METvsvVRapdj9cFLzq4Tr43xK4tAjQfwX76z3n6mWQL', 'meteora', True),
    'ORCA': ('orcaEKTdK7LKz57vaAYr9QeNsVEPfiu6QeMU1kektZE', 'orca', False),
    'HNT': ('hntyVP6YFm1Hg25TN9WGLqM12b8TQmcknKrdu1oxWux', 'helium', True),
    'RENDER': ('rndrizKT3MK1iimdxRdWabcF7Zg7AR5T4nud4EkHBof', None, True),
    'PYTH': ('HZ1JovNiVvGrGNiiYvEozEVgZ58xaU3RKwX8eACQBCt3', None, True),
    'BONK': ('DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263', 'bonkfun', True),
    'WIF': ('EKpQGSJtjMFqKZ9KQanSqYXRcF8fBopzLHYxdM65zcjm', None, True),
    'FARTCOIN': ('9BB6NFEcjBCtnNLFko2FqVQBq8HHM13kCyYcdQbgpump', None, True),
    'PENGU': ('2zMMhcVQEXDtdE6vsFS7S7D5oUodfJHE8vd1gnBouauv', None, True),
    'TRUMP': ('6p6xgHyF7AeE6TZkSmFsko444wqoP15icUSqi2jfGiPN', None, True),
    'POPCAT': ('7GCihgDB8fe6KNjn2MYtkzZcRjQy3t9GHdC8uHYmW2hr', None, True),
}


def curl(url, name, max_age=12 * 3600):
    f = os.path.join(D, name)
    if not (os.path.exists(f) and time.time() - os.path.getmtime(f) < max_age):
        for a in range(5):
            r = subprocess.run(['curl', '-s', '-m', '60', '-A', 'Mozilla/5.0', '-H', 'accept: application/json', url], capture_output=True, text=True)
            body = r.stdout.strip()
            limited = '"status":"429"' in body or '"error_code":429' in body or 'exceeded the Rate Limit' in body or body.startswith('{"errors"')
            if r.returncode == 0 and body.startswith(('{', '[')) and not limited:      # never cache a rate-limit or error reply
                open(f, 'w').write(r.stdout); break
            time.sleep(8 * (a + 1))
        time.sleep(2.2)   # GeckoTerminal free tier ~30 req/min
    try: return json.load(open(f)) if os.path.exists(f) else None
    except Exception: return None


HL_NAME = {'SOL': 'SOL', 'cbBTC': 'BTC', 'ZEC': 'ZEC', 'PUMP': 'PUMP', 'JUP': 'JUP', 'JTO': 'JTO', 'RAY': 'RAY', 'MET': 'MET',
           'HNT': 'HNT', 'RENDER': 'RENDER', 'PYTH': 'PYTH', 'BONK': 'kBONK', 'WIF': 'WIF', 'FARTCOIN': 'FARTCOIN',
           'PENGU': 'PENGU', 'TRUMP': 'TRUMP', 'POPCAT': 'POPCAT'}


def hl_daily(coin):
    now = int(time.time()) * 1000
    body = json.dumps({"type": "candleSnapshot", "req": {"coin": coin, "interval": "1d", "startTime": now - 400 * 86400000, "endTime": now}})
    f = os.path.join(D, f'hl_{coin}.json')
    if not os.path.exists(f) or time.time() - os.path.getmtime(f) > 12 * 3600:
        r = subprocess.run(['curl', '-s', '-m', '60', '-H', 'Content-Type: application/json', '-d', body, 'https://api.hyperliquid.xyz/info'], capture_output=True, text=True)
        if r.stdout.startswith('['): open(f, 'w').write(r.stdout)
        time.sleep(0.5)
    try:
        c = json.load(open(f))
    except Exception:
        return None
    s = {int(x['t']) // 86400000: float(x['c']) for x in c}
    s.pop(max(s), None)   # drop today's unfinished candle
    return s if len(s) > 120 else None


def history(sym, mint):
    if sym in HL_NAME:
        h = hl_daily(HL_NAME[sym])
        if h:
            pools = curl(f'https://api.geckoterminal.com/api/v2/networks/solana/tokens/{mint}/pools?page=1', f'{sym}_pools.json')
            liq = sum(float(p['attributes']['reserve_in_usd'] or 0) for p in (pools or {}).get('data', [])[:5])
            return h, liq
    pools = curl(f'https://api.geckoterminal.com/api/v2/networks/solana/tokens/{mint}/pools?page=1', f'{sym}_pools.json')
    if not pools or not pools.get('data'): return None, None
    ps = sorted(pools['data'], key=lambda p: -float((p['attributes'].get('volume_usd') or {}).get('h24') or 0))
    p = ps[0]; side = 'base' if p['relationships']['base_token']['data']['id'] == f'solana_{mint}' else 'quote'
    o = curl(f"https://api.geckoterminal.com/api/v2/networks/solana/pools/{p['attributes']['address']}/ohlcv/day?aggregate=1&limit=1000&currency=usd&token={side}", f'{sym}_ohlcv.json')
    rows = sorted(o['data']['attributes']['ohlcv_list']) if o and o.get('data') else []
    return {int(t) // 86400: c for t, _, _, _, c, _ in rows}, sum(float(x['attributes']['reserve_in_usd'] or 0) for x in ps[:5])


def revenue(slug):
    if not slug: return None
    f = os.path.join(D, f'rev_{slug}.json')
    if not os.path.exists(f) or time.time() - os.path.getmtime(f) > 12 * 3600:
        subprocess.run(['curl', '-s', '-m', '60', '-o', f, f'https://api.llama.fi/summary/fees/{slug}?dataType=dailyRevenue'])
    try:
        d = json.load(open(f)); ch = [(int(t) // 86400, v) for t, v in d.get('totalDataChart', [])]
    except Exception:
        return None
    if len(ch) < 200: return None
    last90 = sum(v for t, v in ch[-90:]); prev90 = sum(v for t, v in ch[-180:-90])
    return dict(rev30=sum(v for t, v in ch[-30:]), rev_trend=(last90 / prev90 - 1) if prev90 else None)


def main():
    today = int(time.time()) // 86400
    sol = hl_daily('SOL')
    out = []
    for sym, (mint, slug, perp) in TOKENS.items():
        px, liq = history(sym, mint)
        if not px or len(px) < 100:
            print(f'  {sym}: not enough price history'); continue
        last = min(max(px), max(sol))
        last = max(d for d in px if d <= last)
        def chg(n):
            a = max([d for d in px if d <= last - n] or [None]) if any(d <= last - n for d in px) else None
            return px[last] / px[a] - 1 if a else None
        def rel(n):
            c = chg(n); a = max([d for d in sol if d <= last - n] or [0])
            sl = max(d for d in sol if d <= last)
            return (1 + c) / (sol[sl] / sol[a]) - 1 if c is not None and a in sol else None
        hi = max(v for d, v in px.items() if d > last - 365); lo = min(v for d, v in px.items() if d > last - 180)
        rets = [px[d] / px[d - 1] - 1 for d in sorted(px) if d - 1 in px and d > last - 90]
        vol = statistics.pstdev(rets) * (365 ** 0.5) if len(rets) > 20 else None
        rv = revenue(slug)
        out.append(dict(sym=sym, mint=mint, perp=perp, price=px[last], liq=liq, c90=chg(90), c180=chg(180), r90=rel(90), r180=rel(180),
                        from_high=px[last] / hi - 1, from_low=px[last] / lo - 1, vol=vol,
                        rev30=rv['rev30'] if rv else None, rev_trend=rv['rev_trend'] if rv else None, days=len(px)))
    # resilience score: relative strength vs SOL (180d, 90d), smaller drop from the 12m high, lower volatility, revenue
    def z(vals):
        v = [x for x in vals if x is not None]; m, s = statistics.mean(v), statistics.pstdev(v) or 1
        return [(x - m) / s if x is not None else 0 for x in vals]
    cols = dict(r180=1.0, r90=1.0, from_high=1.0, vol=-0.5)
    zs = {k: z([o[k] for o in out]) for k in cols}
    for i, o in enumerate(out):
        o['score'] = sum(w * zs[k][i] for k, w in cols.items()) + (0.5 if o['rev30'] and o['rev30'] > 1e6 else 0) + (0.3 if o['rev_trend'] and o['rev_trend'] > 0 else 0)
    out.sort(key=lambda o: -o['score'])
    pct = lambda x: f'{x*100:+5.0f}%' if x is not None else '    -'
    print(f"Solana token resilience, {dt.date.today()} (SOL ${sol[max(sol)]:.2f}). 'vs SOL' = performance relative to holding SOL.\n")
    print(f"  {'token':9} {'price':>11} {'180d':>6} {'vs SOL':>7} {'90d':>6} {'vs SOL':>7} {'from 12m high':>14} {'vol/yr':>7} {'rev 30d':>9} {'rev trend':>9} {'liquidity':>10} {'perp':>5} {'score':>6}")
    for o in out:
        print(f"  {o['sym']:9} {o['price']:11.4g} {pct(o['c180'])} {pct(o['r180']):>7} {pct(o['c90'])} {pct(o['r90']):>7} {pct(o['from_high']):>14} "
              f"{(o['vol'] or 0)*100:6.0f}% {('$%.1fM' % (o['rev30']/1e6)) if o['rev30'] else '-':>9} {pct(o['rev_trend']):>9} ${o['liq']/1e6:8.1f}M {'yes' if o['perp'] else 'no':>5} {o['score']:+6.2f}")
    json.dump(out, open(os.path.join(HERE, 'data', 'screen.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
