"""Find more Solana coins like PUMP / NEET / ZEC that survived the bear market and are worth a $1,000 book.

Universe: Jupiter's verified token list (so copycat tokens are excluded). Filters: market cap >= $10M, liquidity
>= $500k, first pool >= 270 days old, organic score >= 40, not a stablecoin / LST / wrapped major.
Prices: Hyperliquid daily candles when the token has a perp, otherwise ~184 days from GeckoTerminal.
Revenue: DefiLlama protocols whose token address matches.
Output: discover_coins.txt, data/discover.json.
"""
import json, os, subprocess, time, statistics, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, 'data', 'disc'); os.makedirs(D, exist_ok=True)
SKIP_TAGS = {'lst', 'stablecoin'}
SKIP_SYM = {'SOL', 'USDC', 'USDT', 'PYUSD', 'USDS', 'USDG', 'USD1', 'FDUSD', 'USDE', 'EURC', 'CBBTC', 'WBTC', 'ETH', 'WETH',
            'ZBTC', 'XBTC', 'USDH', 'USX', 'SYRUPUSDC', 'JLP', 'BBSOL', 'JITOSOL', 'MSOL', 'JUPSOL', 'INF', 'BNSOL', 'HSOL', 'PSOL', 'DSOL', 'VSOL', 'JSOL'}


def curl(url, name, age=12 * 3600, body=None, pace=0.3):
    f = os.path.join(D, name)
    if not (os.path.exists(f) and time.time() - os.path.getmtime(f) < age):
        cmd = ['curl', '-s', '-m', '60', '-A', 'Mozilla/5.0', '-H', 'accept: application/json']
        if body: cmd += ['-H', 'Content-Type: application/json', '-d', json.dumps(body)]
        for a in range(6):
            r = subprocess.run(cmd + [url], capture_output=True, text=True)
            if r.stdout.strip().startswith(('{', '[')) and '"status":"429"' not in r.stdout:
                open(f, 'w').write(r.stdout); break
            time.sleep(10 * (a + 1))
        time.sleep(pace)
    try:
        return json.load(open(f))
    except Exception:
        return None


def daily(sym, mint, hl_names):
    if sym.upper() in hl_names or ('k' + sym.upper()) in hl_names:
        name = sym.upper() if sym.upper() in hl_names else 'k' + sym.upper()
        now = int(time.time()) * 1000
        c = curl('https://api.hyperliquid.xyz/info', f'hl_{name}.json', body={"type": "candleSnapshot", "req": {"coin": name, "interval": "1d", "startTime": now - 400 * 86400000, "endTime": now}})
        if c and len(c) > 150:
            s = {int(x['t']) // 86400000: float(x['c']) for x in c}; s.pop(max(s)); return s, name
    pools = curl(f'https://api.geckoterminal.com/api/v2/networks/solana/tokens/{mint}/pools?page=1', f'p_{mint}.json', pace=2.2)
    if not pools or not pools.get('data'): return None, None
    p = max(pools['data'], key=lambda p: float(p['attributes']['reserve_in_usd'] or 0))
    side = 'base' if p['relationships']['base_token']['data']['id'] == f'solana_{mint}' else 'quote'
    o = curl(f"https://api.geckoterminal.com/api/v2/networks/solana/pools/{p['attributes']['address']}/ohlcv/day?aggregate=1&limit=1000&currency=usd&token={side}", f'o_{mint}.json', pace=2.2)
    lst = o['data']['attributes']['ohlcv_list'] if o and o.get('data') else []
    return ({int(t) // 86400: c for t, op, h, l, c, v in lst} if len(lst) > 120 else None), None


def main():
    toks = curl('https://lite-api.jup.ag/tokens/v2/tag?query=verified', 'jup_verified.json')
    meta = curl('https://api.hyperliquid.xyz/info', 'hl_meta.json', body={"type": "meta"})
    hl_names = {a['name'] for a in meta['universe'] if not a.get('isDelisted')}
    protos = curl('https://api.llama.fi/protocols', 'llama_protocols.json', 24 * 3600) or []
    by_addr = {p['address'].split(':', 1)[1]: p['slug'] for p in protos if (p.get('address') or '').startswith('solana:')}
    now = dt.datetime.now(dt.timezone.utc)
    cands = []
    for t in toks:
        sym = (t.get('symbol') or '').upper(); tags = set(t.get('tags') or [])
        if sym in SKIP_SYM or tags & SKIP_TAGS: continue
        if (t.get('mcap') or 0) < 1e7 or (t.get('liquidity') or 0) < 5e5 or (t.get('organicScore') or 0) < 40: continue
        fp = (t.get('firstPool') or {}).get('createdAt')
        age = (now - dt.datetime.fromisoformat(fp.replace('Z', '+00:00'))).days if fp else 0
        if age < 270: continue
        cands.append((t, age))
    print(f'{len(toks)} verified tokens -> {len(cands)} pass size/age/organic filters', flush=True)
    sol, _ = daily('SOL', 'So11111111111111111111111111111111111111112', hl_names)
    rows = []
    for t, age in cands:
        sym, mint = t['symbol'], t['id']
        px, perp = daily(sym, mint, hl_names)
        if not px: print(f'  {sym}: no price history', flush=True); continue
        days = sorted(px); last = min(days[-1], max(sol)); last = max(d for d in days if d <= last)
        def chg(n, s=px):
            a = max((d for d in s if d <= last - n), default=None); b = max((d for d in s if d <= last), default=None)
            return s[b] / s[a] - 1 if a and b else None
        n = min(180, last - days[0] - 1)
        r_n, s_n, r90, s90 = chg(n), chg(n, sol), chg(90), chg(90, sol)
        hi = max(v for d, v in px.items() if d > last - 365)
        rets = [px[d] / px[d - 1] - 1 for d in days if d - 1 in px and d > last - 120]
        slug = by_addr.get(mint); rv = None
        if slug:
            f = curl(f'https://api.llama.fi/summary/fees/{slug}?dataType=dailyRevenue', f'rev_{slug}.json', 24 * 3600)
            ch = (f or {}).get('totalDataChart') or []
            if len(ch) > 60: rv = sum(v for _, v in ch[-30:])
        a = t.get('audit') or {}
        rows.append(dict(sym=sym, name=t['name'], mint=mint, perp=perp, age=age, mcap=t.get('mcap'), liq=t.get('liquidity'),
                         holders=t.get('holderCount'), organic=t.get('organicScore'), top_holders=a.get('topHoldersPercentage'),
                         mint_off=a.get('mintAuthorityDisabled'), price=px[last], window=n,
                         circ=(t.get('circSupply') or 0) / (t.get('totalSupply') or 1) if t.get('totalSupply') else None,
                         r=r_n, vs=(1 + r_n) / (1 + s_n) - 1 if r_n is not None and s_n is not None else None,
                         r90=r90, vs90=(1 + r90) / (1 + s90) - 1 if r90 is not None and s90 is not None else None,
                         from_high=px[last] / hi - 1, vol=statistics.pstdev(rets) * 365 ** 0.5 if len(rets) > 30 else None,
                         rev30=rv, launchpad=t.get('launchpad'), tags=sorted(tags & {'community', 'major', 'strict'})))
        print(f'  {sym}: ok', flush=True)
    # score: relative strength over the window and 90d, drop from high, organic activity, holders, revenue
    def z(k, sign=1):
        v = [r[k] for r in rows if r[k] is not None]; m, s = statistics.mean(v), statistics.pstdev(v) or 1
        return {id(r): sign * (r[k] - m) / s if r[k] is not None else 0 for r in rows}
    zs = [z('vs'), z('vs90'), z('from_high'), z('organic', 0.5)]
    for r in rows:
        r['score'] = sum(x[id(r)] for x in zs) + (0.5 if (r['rev30'] or 0) > 5e5 else 0) + (0.3 if (r['holders'] or 0) > 50000 else 0) - (0.5 if (r['circ'] or 1) < 0.5 else 0)
    rows.sort(key=lambda r: -r['score'])
    pct = lambda x: f'{x * 100:+5.0f}%' if x is not None else '    -'
    hdr = (f"{len(rows)} verified Solana tokens (mcap >= $10M, liquidity >= $500k, age >= 270d, organic score >= 40), {dt.date.today()}.\n"
           f"'vs SOL' = performance relative to holding SOL over the window (180 days, or ~120 for tokens without a perp).\n\n"
           f"  {'token':10} {'name':22} {'vs SOL':>7} {'90d vs SOL':>10} {'from high':>9} {'holders':>8} {'organic':>7} {'top10%':>6} {'mcap':>8} {'liq':>7} {'perp':>5} {'rev30':>7} {'circ%':>6} {'score':>6}\n")
    with open(os.path.join(HERE, 'discover_coins.txt'), 'w') as fo:
        fo.write(hdr); print(hdr)
        for r in rows:
            line = (f"  {r['sym'][:10]:10} {r['name'][:22]:22} {pct(r['vs']):>7} {pct(r['vs90']):>10} {pct(r['from_high']):>9} {(r['holders'] or 0):8,} "
                    f"{(r['organic'] or 0):7.0f} {(r['top_holders'] or 0):6.0f} ${(r['mcap'] or 0) / 1e6:6.0f}M ${(r['liq'] or 0) / 1e6:5.1f}M "
                    f"{'yes' if r['perp'] else 'no':>5} {('$%.1fM' % (r['rev30'] / 1e6)) if r['rev30'] else '-':>7} {(r['circ'] or 0) * 100:5.0f}% {r['score']:+6.2f}")
            fo.write(line + '\n'); print(line)
    json.dump(rows, open(os.path.join(HERE, 'data', 'discover.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
