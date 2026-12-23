"""Paper 'attention LP' book, run hourly by tracker.py: earn pool fees on an asset while attention (and trading
volume) is high. First case: ANT (Anthropic - Backpack Securities, tokenized Anthropic stock) while Anthropic trends.

$1,000 each, followed side by side from the same start:
  lp        $1,000 in the ANT-USDC Meteora DLMM pool. Value = $1,000 x sqrt(price / entry price) (constant-product
            approximation: half the price exposure, impermanent loss built in) + fees. Fees per hour = the pool's real
            fees over the last hours (Meteora data API) x our share of the pool (our value / (pool TVL + ours)).
  lp_hedged the same LP + a short of the LP's ANT half on Hyperliquid (xyz:ANT), resized daily: no price exposure;
            pays or earns the real hourly funding (positive funding pays shorts); 0.045% taker fee per resize.
  spot      $1,000 of ANT held.
Exit rule for the LP books (checked every hour): when the pool's fees over the last 4h fall below 3x the USDC lending
rate the LP books go to lending; they return when fees are back above 5x. (Was: 24h volume < 2x TVL, which took ZEC
out of a pool paying ~120% APR.) Paper only.
"""
import json, os, time, subprocess, math
import bunch

TARGETS = {'ANT': dict(pool='3p56hq3LRGtzREyEqfr7RxTt9v4UHiTezY6YLpw4kM3E', perp='xyz:ANT', dex='xyz', topic='anthropic'),
           # 12-02: Berkshire's tokenized stock while Buffett's death is the top story (pool fees ~1,000% APR on the day).
           # Paired with SOL and no Berkshire perp: LP and spot books only.
           'BRK.Bx': dict(pool='Bxmqw98rbnVUBX4FdzqZVY1HiYwsomh2oek93dkHeers', perp=None, quote='SOL', topic='warren buffett', take_profit=True),
           # 12-02: ZEC (a long-term plan coin) pays ~120% APR in pool fees and +11% funding to shorts: the fee vehicle
           # the hedged ZEC book could use instead of plain spot + short.
           'ZEC': dict(pool='9ToMYnmEeYKc1AWYAFo8yjPKM1bt3vPhgw1U6qh9RxBd', perp='ZEC', dex='', topic='zcash'),
           # 12-10 (owner: "highest profitability every single day"): deep pools that trade every day whatever the news, as
           # steady hedged books for the vault (book ledger: hedged pool + short books were green 8/8 days; the ANT pool above
           # thinned to $25k TVL). 12-10 03:30: SOL-USDC $2.3M TVL, fees ~81%/yr; cbBTC-USDC $1.3M, ~63%; HYPE-USDC $1.2M, ~77%.
           'SOL': dict(pool='BGm1tav58oGcsQJehL9WXBFXF7D27vZsKefj4xJKD5Y', perp='SOL', dex='', topic=None),
           'BTC': dict(pool='7ubS3GccjhQY99AYNKXjNJqnXjaokEdfdV915xnCb96r', perp='BTC', dex='', topic=None),
           'HYPE': dict(pool='ANCx141SujgVdbKz9NTEH8F38qWsnyyXsVju64aU3qLB', perp='HYPE', dex='', topic=None),
           # 12-10 04:28: the deepest hedged pools paying most now (carry_book.candidates: fees capped at the 24h pace, minus hedge
           # loss from 30-day volatility, plus funding): SK Hynix-USDC $2.0M TVL ~258%/yr net, Micron-USDC $3.4M ~240%, and the
           # deeper ANT-USDC pool ($431k, ~156%; the ANT book above sits in a pool that thinned to $25k, so the vault dropped it)
           'SKHY': dict(pool='DPAU7wDyMXDgNAfzQYMfyNqmTjzcoRsSPA2LeGH71hgi', perp='xyz:SKHY', dex='xyz', topic=None),
           'MU': dict(pool='13MEx6gjRadJNUdmToaGSzgeWHLH7FzScUQS9Mc5nYF5', perp='xyz:MU', dex='xyz', topic=None),
           'ANT2': dict(pool='7VwJchiKpGR1W3AiDiwDWwV5V2eLjaxeCBGH6cA5Ax9d', perp='xyz:ANT', dex='xyz', topic=None)}
SOL_POOL = '5rCf1DM8LjKTw4YqhnoLcngyZYeNnQqztScTogYHAS6'
CAP, OUT_X, IN_X, TAKER = 1000.0, 3.0, 5.0, 0.00045   # leave the pool below 3x the lending rate, come back above 5x


def _post(body):
    try: return json.loads(subprocess.run(['curl', '-s', '-m', '30', '-H', 'Content-Type: application/json', '-d', json.dumps(body),
                                           'https://api.hyperliquid.xyz/info'], capture_output=True, text=True).stdout)
    except Exception: return None


def pool(addr):
    try: return json.loads(subprocess.run(['curl', '-s', '-m', '30', f'https://dlmm.datapi.meteora.ag/pools/{addr}'], capture_output=True, text=True).stdout)
    except Exception: return None


def perp(name, dex):
    if not name: return None
    d = _post({"type": "metaAndAssetCtxs", **({"dex": dex} if dex else {})})
    try:
        for a, c in zip(d[0]['universe'], d[1]):
            if a['name'] == name: return dict(px=float(c['markPx']), funding_h=float(c['funding']))
    except Exception: pass
    return None


def run(state, lend_apy):
    B = state.setdefault('attention_lp', {}); notes = []
    now = int(time.time()) // 3600 * 3600
    for sym, T in TARGETS.items():
        P = pool(T['pool']); H = perp(T.get('perp'), T.get('dex', ''))
        if not P or not P.get('tvl'): continue
        q = 1.0                                               # quote token in USD (USDC = 1; SOL-paired pools use SOL's price)
        if T.get('quote') == 'SOL':
            SP = pool(SOL_POOL)
            if not SP or not SP.get('current_price'): continue
            q = float(SP['current_price'])
        px = float(P['current_price']) * q; tvl = float(P['tvl']); vol24 = float((P.get('volume') or {}).get('24h') or 0)
        fees4 = float((P.get('fees') or {}).get('4h') or 0); turnover = vol24 / tvl if tvl else 0
        b = B.get(sym)
        if not b:
            b = B[sym] = dict(start=now, last_t=now, entry=px, last_px=px, lp=dict(val=CAP, fees=0.0, out=False), spot=dict(units=CAP / px),
                              hedged=dict(val=CAP, fees=0.0, funding=0.0, short=CAP / 2 / px, out=False, na=not T.get('perp')), log=[], last_q=q)
            notes.append(f"[attention LP] opened {sym} books at ${px:.2f}: pool TVL ${tvl:,.0f}, 24h volume {turnover:.1f}x TVL")
            continue
        hours = max(0, min(6, (now - b['last_t']) // 3600))
        if not hours: continue
        lq = b.get('last_q', 1.0)
        r = math.sqrt(px / b['last_px'] * q / lq)             # LP value moves with sqrt(price of x * price of the quote token)
        bf = bunch.frac(b, T['pool'], px / q if q else 0, now)   # owner 12-23 research: the real price-swing loss of bunched money
        for k in ('lp', 'hedged'):
            x = b[k]
            if x.get('na'): continue
            if x['out']: x['val'] *= (1 + lend_apy / 8760) ** hours; continue
            x['val'] *= r * (1 - bf)
            f = fees4 / 4 * hours * x['val'] / (tvl + x['val']); x['val'] += f; x['fees'] += f
        h = b['hedged']
        if not h['out'] and H:
            pnl = -h['short'] * (px - b['last_px']) + h['short'] * px * H['funding_h'] * hours
            h['val'] += pnl; h['funding'] += h['short'] * px * H['funding_h'] * hours
            if now - b.get('resized', b['start']) >= 86400:          # daily: short = the LP's ANT half
                new = h['val'] / 2 / px; h['val'] -= abs(new - h['short']) * px * TAKER; h['short'] = new; b['resized'] = now
        fee_apr = fees4 / 4 * 8760 / tvl if tvl else 0      # what the pool pays now (last 4h), vs lending: decided every hour
        if T.get('take_profit') and not b['lp']['out'] and not b['lp'].get('locked'):   # owner 12-02: Berkshire on the Buffett news
            import carry_variants as CV
            f = P.get('fees') or {}; c = dict(f4=float(f.get('4h') or 0) * 6, f24=float(f.get('24h') or 0))
            SP = pool(SOL_POOL) or {}; sf = SP.get('fees') or {}
            sc = dict(f4=float(sf.get('4h') or 0) * 6, f24=float(sf.get('24h') or 0)) if sf else None
            w = b.setdefault('watch', dict(name=f"{sym}-{T.get('quote', 'USDC')}", quote=T.get('quote', 'USDC')))
            why = CV.attention_exit(w, c, sc, state.get('last_topics') or [], b['lp']['val'] / CAP - 1)
            if why:
                b['lp']['out'] = b['lp']['locked'] = True; b['lp']['val'] *= 0.9985
                notes.append(f"[attention LP] {sym} lp: {why}: moved to USDC lending")
        for k in ('lp', 'hedged'):
            x = b[k]
            if x.get('na') or x.get('locked'): continue
            if not x['out'] and fee_apr < OUT_X * lend_apy:
                x['out'] = True; notes.append(f"[attention LP] {sym} {k}: pool fees {fee_apr:.0%} APR < {OUT_X}x lending: moved to USDC lending")
            elif x['out'] and fee_apr >= IN_X * lend_apy:
                x['out'] = False; notes.append(f"[attention LP] {sym} {k}: pool fees back to {fee_apr:.0%} APR: back into the pool")
                if k == 'hedged': x['short'] = x['val'] / 2 / px; b['resized'] = now
        b['last_t'], b['last_px'], b['last_q'] = now, px, q
        b['log'] = (b['log'] + [dict(t=now, px=px, tvl=round(tvl), turnover=round(turnover, 2), fees4=round(fees4, 2),
                                     lp=round(b['lp']['val'], 2), hedged=round(h['val'], 2), spot=round(b['spot']['units'] * px, 2),
                                     funding_h=H and H['funding_h'])])[-24 * 30:]
    return notes


def lines(state):
    B = state.get('attention_lp') or {}
    if not B: return ['Not started yet.']
    L = ['Earn pool fees on an asset while attention and volume are high (paper, $1,000 per book). LP value = sqrt(price move) + '
         'real pool fees x our share; hedged = LP + short of the asset half on Hyperliquid (real funding). LP books exit to lending '
         'when pool fees fall below 3x the lending rate (back in above 5x); BRK.Bx is paired with SOL and has no perp to hedge with.', '', '| Asset | Since | Price | LP | LP + hedge | Spot | Fees earned | Volume/TVL 24h |', '|---|---|---|---|---|---|---|---|']
    for sym, b in B.items():
        e = b['log'][-1] if b['log'] else dict(px=b['entry'], turnover=0)
        L.append(f"| {sym} | {time.strftime('%m-%d %H:00', time.gmtime(b['start']))} | ${b['entry']:.2f} -> ${b['last_px']:.2f} | "
                 f"${b['lp']['val']:,.2f}{' (out)' if b['lp']['out'] else ''} | {'no perp' if b['hedged'].get('na') else '$%s%s' % (format(b['hedged']['val'], ',.2f'), ' (out)' if b['hedged']['out'] else '')} | "
                 f"${b['spot']['units'] * b['last_px']:,.2f} | ${b['lp']['fees']:,.2f} / ${b['hedged']['fees']:,.2f} (funding ${b['hedged']['funding']:+,.2f}) | {e.get('turnover', 0):.1f}x |")
    return L
