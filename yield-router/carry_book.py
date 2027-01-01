"""Paper 'carry book' for the long-term trader, run hourly by tracker.py. Owner's goal (12-02): the long-term side
should make at least $1 a day on $1,000 without losing money. That is ~37% a year, about 7x USDC lending. The only
place that pays this without betting on price is pool fees on busy pools, with the price hedged away on Hyperliquid.

Every hour it scores every candidate and holds the best one (or USDC lending):
  candidates  Meteora DLMM pools with TVL >= $300k, paired with USDC/USDT or SOL, whose other token is a legitimate
              business (rotation_universe.json: tokenized stocks, revenue protocols, chains) and has a Hyperliquid perp
              to hedge with. No memes (owner's rule).
  expected net APR = pool fees (the lower of the last 4h and 24h, annualised, our share)
                   + funding earned by the shorts (half the value in the token, half in SOL for SOL pairs)
                   - hedging loss: a delta-hedged pool loses ~ variance/8 per day (daily vol of the pair from 30 days
                     of Hyperliquid candles), which is the 'impermanent loss' that hedging cannot remove
                   - hedge costs (daily resize).
  switch      only if the best candidate beats the current holding by 30+ points of APR (moving costs ~0.3%).
  safety      a vehicle that has lost more than 0.5% of the book since entry is left for lending and skipped for 24h;
              if nothing repays its own way in and out within a day (entry_bar), the book lends.
Paper value per hour: LP x sqrt(change of token price x change of quote price) + real pool fees x our share; shorts
pay/earn the real price move and hourly funding; perp fees 0.045% per trade, pool entry/exit 0.15%.
"""
import json, os, time, math, subprocess
import bunch

HERE = os.path.dirname(os.path.abspath(__file__))
CAP, TARGET_DAY, MIN_TVL, SWITCH_PTS, STOP_FRAC = 1000.0, 1.0, 3e5, 0.30, 0.005
TAKER, POOL_COST = 0.00045, 0.0015
QUOTES = {'USDC': 'USDC', 'USDT': 'USDC', 'SOL': 'SOL'}
ALIAS = {'cbBTC': 'BTC', 'WBTC': 'BTC', 'zBTC': 'BTC', 'WETH': 'ETH', 'JitoSOL': 'SOL', 'mSOL': 'SOL', 'jupSOL': 'SOL'}
CACHE = os.path.join(HERE, 'tracker_data', 'carry_vol.json')


def _curl(url, body=None):
    cmd = ['curl', '-s', '-m', '60', url] + (['-H', 'Content-Type: application/json', '-d', json.dumps(body)] if body else [])
    try: return json.loads(subprocess.run(cmd, capture_output=True, text=True).stdout)
    except Exception: return None


def universe():
    U = json.load(open(os.path.join(HERE, 'rotation_universe.json')))
    ok = {s.split(':')[1]: s for s in U['stocks']}
    ok.update({s: s for s in U['crypto_business'] + U['chains'] + ['ZEC']})   # ZEC: a long-term plan coin with a perp
    return ok


def perps():
    out = {}
    for dex in ('', 'xyz'):
        d = _curl('https://api.hyperliquid.xyz/info', {"type": "metaAndAssetCtxs", **({"dex": dex} if dex else {})})
        try:
            for a, c in zip(d[0]['universe'], d[1]): out[a['name']] = dict(px=float(c['markPx']), funding_h=float(c['funding']))
        except Exception: pass
    return out


def daily_vol(name, quote_perp=None):
    """Daily volatility of the pair (token / quote) from 30 daily candles; cached for a day."""
    C = {}
    try: C = json.load(open(CACHE))
    except Exception: pass
    key = f'{name}/{quote_perp}'
    if key in C and time.time() - C[key]['t'] < 86400: return C[key]['vol']
    end = int(time.time() * 1000); start = end - 31 * 86400 * 1000

    def closes(n):
        d = _curl('https://api.hyperliquid.xyz/info', {"type": "candleSnapshot", "req": {"coin": n, "interval": "1d", "startTime": start, "endTime": end}})
        return {c['t']: float(c['c']) for c in d} if isinstance(d, list) else {}
    a = closes(name); b = closes(quote_perp) if quote_perp else None
    ts = sorted(t for t in a if b is None or t in b)
    px = [a[t] / (b[t] if b else 1) for t in ts]
    rets = [math.log(px[i] / px[i - 1]) for i in range(1, len(px))]
    if len(rets) < 10: return C[key]['vol'] if key in C else None   # audit 12-26: a failed candle call keeps yesterday's reading; None dropped the pool from the list
    m = sum(rets) / len(rets); vol = math.sqrt(sum((r - m) ** 2 for r in rets) / (len(rets) - 1))
    C[key] = dict(t=time.time(), vol=vol); os.makedirs(os.path.dirname(CACHE), exist_ok=True); json.dump(C, open(CACHE, 'w'))
    return vol


PAY_DAYS = 1          # 01-01 review: 2 -> 1. Since 12-25 the three entries (ANT at 85 to 128% a year) all lost, $7.73; the step fixed then for that case
def entry_bar(lend_apy):
    """Net APR a hedged pool must show before a book goes in from lending: its lead over lending repays the way in and out within PAY_DAYS
    (a switch: 2 days). 12-25: books went in at 3x lending (15%, about 11 days to repay 0.4%) and out on the first hour under the
    same line; replay on 42 pools x 29 days: spread3 -$4.51 a day per $1,000 that way, +$0.25 with this bar and the 24h exit (24h net < lending)."""
    return lend_apy + (2 * POOL_COST + 3 * TAKER) * 365 / PAY_DAYS


def hedge_side(perp, qperp, pool, P):
    """(funding, price-swing loss) per year of a hedged pool dollar; None without a volatility reading."""
    vol = daily_vol(perp, qperp)
    if vol is None: return None
    return (0.5 * P[perp]['funding_h'] * 8760 + (0.5 * P[qperp]['funding_h'] * 8760 if qperp else 0),
            vol ** 2 / 8 * 365 * bunch.factor(pool))   # 12-23: x how bunched the pool's money is (was 1: money spread over all prices)


def candidates(lend_apy, keep=None):
    """Hedged pools ranked by net APR. Returns (pools, perps); perps is {} when either feed failed (no data, not 'nothing pays').
    keep: the pool the book holds; it stays on the list under the $300k entry floor, marked off_list (scored, never entered)."""
    U = universe(); P = perps()
    d = _curl('https://dlmm.datapi.meteora.ag/pools?page=1&page_size=1000')
    rows = d.get('data', []) if isinstance(d, dict) else []
    if not rows or not P: return [], {}
    out = []
    for r in rows:
        if r.get('is_blacklisted') or (r.get('tvl') or 0) < MIN_TVL and r.get('address') != keep: continue
        x, y = r['token_x'].get('symbol', ''), r['token_y'].get('symbol', '')
        flip = x in QUOTES and y not in QUOTES
        tok, q = (y, x) if flip else (x, y)
        if q not in QUOTES: continue
        base = ALIAS.get(tok, tok[:-1] if tok.endswith('x') and tok[:-1] in U else tok)
        if base not in U or base == 'SOL' and QUOTES[q] == 'SOL': continue
        perp = U[base]; qperp = 'SOL' if QUOTES[q] == 'SOL' else None
        if perp not in P or (qperp and qperp not in P): continue
        tvl = float(r['tvl']); f = r.get('fees') or {}
        fee_apr = min(float(f.get('4h') or 0) * 6, float(f.get('24h') or 0)) * 365 / (tvl + CAP)
        hs = hedge_side(perp, qperp, r['address'], P)
        if hs is None: continue
        funding, hedge_loss = hs; rest = funding - hedge_loss - 365 * TAKER * 0.1; net = fee_apr + rest
        out.append(dict(pool=r['address'], name=r['name'], perp=perp, qperp=qperp, flip=flip, tvl=round(tvl), fee_apr=fee_apr,
                        funding=funding, hedge_loss=hedge_loss, net=net, net24=float(f.get('24h') or 0) * 365 / (tvl + CAP) + rest, price=float(r['current_price']), off_list=tvl < MIN_TVL))
    out.sort(key=lambda c: -c['net'])
    return out, P


def _pool(addr):
    return _curl(f'https://dlmm.datapi.meteora.ag/pools/{addr}')


def _usd_price(h, P):
    """Token price in USD from the hedge perps (keeps the LP and the shorts on the same prices)."""
    return P[h['perp']]['px'], (P[h['qperp']]['px'] if h['qperp'] else 1.0)


def run(state, lend_apy):
    B = state.setdefault('carry_book', dict(start=int(time.time()) // 3600 * 3600, val=CAP, hold=None, last_t=None, skip={}, days={}, log=[]))
    now = int(time.time()) // 3600 * 3600; notes = []
    if B['last_t'] == now: return notes
    # cycle 12-19 09:33: no decision on missing data. Hyperliquid's info API answered 502 at 09:33, so perps() was {} and candidates()
    # empty: this book would have left ANT-SOL as 'nothing pays 3x lending' (~0.4% out, again to come back). The 5-min farms already
    # skip such a check (fast_farm: 'if not UC or not P'); here the hour is skipped and the next good hour catches up (up to 6h).
    C, P = candidates(lend_apy, keep=(B.get('hold') or {}).get('pool'))
    if not P:   # audit 12-19 10:48: and the plan's reserves (plan_engine.carry_return, run before this) earn lending for the gap,
        B['last_ret'] = None   # not the previous hour's return a second time (a 0.4% switch cost would have counted twice)
        notes.append('[carry] pool or hedge prices unavailable (feed down): no change this hour'); return notes
    hours = min(6, (now - B['last_t']) // 3600) if B['last_t'] else 0
    h = B['hold']
    v0 = B['val']
    # 1. mark the current holding to market
    if hours and h:
        pl = _pool(h['pool'])
        if h['perp'] in P and (not h['qperp'] or h['qperp'] in P) and pl and pl.get('tvl'):
            px, pq = _usd_price(h, P)
            lp = h['lp'] * math.sqrt(px / h['px'] * pq / h['pq'])
            fees = float((pl.get('fees') or {}).get('4h') or 0) / 4 * hours * lp / (float(pl['tvl']) + lp)
            short = -h['sx'] * (px - h['px']) - h['sq'] * (pq - h['pq'])
            fund = h['sx'] * px * P[h['perp']]['funding_h'] * hours + (h['sq'] * pq * P[h['qperp']]['funding_h'] * hours if h['qperp'] else 0)
            x = lp * bunch.frac(h, h['pool'], px / pq if pq else 0, now)   # owner 12-23 research: the real price-swing loss of bunched money
            h['swing'] = h.get('swing', 0) + x
            h.update(lp=lp + fees - x, px=px, pq=pq); h['fees'] += fees; h['funding'] += fund
            h['margin'] += short + fund
            B['val'] = h['lp'] + h['margin']
            if now - h['resized'] >= 86400:                  # daily: shorts = the pool's two halves again
                nx, nq = h['lp'] / 2 / px, (h['lp'] / 2 / pq if h['qperp'] else 0)
                cost = (abs(nx - h['sx']) * px + abs(nq - h['sq']) * pq) * TAKER
                h['margin'] -= cost; B['val'] -= cost; h.update(sx=nx, sq=nq, resized=now)
    elif hours:
        B['val'] *= (1 + lend_apy / 8760) ** hours
    # 2. safety: a holding down more than 0.5% of the book since entry goes to lending and is skipped for 24h
    if h and B['val'] - h['entry_val'] < -STOP_FRAC * CAP:
        notes.append(f"[carry] left {h['name']}: down ${h['entry_val'] - B['val']:.2f} since entry, safety exit to lending")
        B['skip'][h['pool']] = now + 86400; B['val'] *= 1 - POOL_COST - TAKER; B['hold'] = h = None
    # 3. choose (C, P fetched at the top)
    C = [c for c in C if B['skip'].get(c['pool'], 0) < now]
    # cycle 12-19 12:33: a held pool under the $300k entry floor is scored on its own data, as carry_variants.held_cand does for the
    # other pool books (12-02 BRK.Bx-SOL), not as paying nothing (cur_net -1 forced a move): 12-19 12:38 ANT-SOL at $267k TVL (fees still
    # ~79% APR) -> SOL-HYPE cost $4.61, ~5 days to repay against the 2-day rule, and SOL-HYPE itself sits at $301k.
    E = [c for c in C if not c.get('off_list')]
    best = E[0] if E and E[0]['net'] >= entry_bar(lend_apy) else None
    cur = next((c for c in C if h and c['pool'] == h['pool']), None)
    small = bool(cur and cur.get('off_list') and cur['tvl'] < MIN_TVL / 2)   # a pool that lost over half the floor is left, as before
    if small: cur = None
    # audit 12-26: a held pool missing from one data pull (no volatility reading, a short pool page) is held for up to 3 hours, as in the
    # other pool books. It counted as paying -100%, so the book sold it at once (0.4%, about $4, and as much again to come back).
    if h: h['missing'] = 0 if cur or small else h.get('missing', 0) + (1 if hours else 0)
    blind = bool(h and not cur and not small and h['missing'] < 3)
    cur_net = cur['net'] if cur else (lend_apy if not h else -1)
    # 12-05 churn: cbBTC-USDC -> cbBTC-SOL -> cbBTC-USDC in 2 hours cost $8.25 (each move ~0.44% = $4.4) on a noisy 4h fee pace.
    # A move out of a pool now needs (a) the gain to repay the move within 2 days and (b) the same leader on two hourly checks.
    need = SWITCH_PTS if not h else max(SWITCH_PTS, (2 * POOL_COST + 3 * TAKER) * 365 / 2)
    lead_ok = not h or B.get('lead') == (best and best['pool'])
    B['lead'] = best and best['pool'] if best and h and best['pool'] != h['pool'] else None
    if best and (not h or best['pool'] != h['pool']) and best['net'] - cur_net >= need and lead_ok and not blind:
        if h: B['val'] *= 1 - POOL_COST - 2 * TAKER
        v = B['val'] * (1 - POOL_COST - TAKER)
        px, pq = P[best['perp']]['px'], (P[best['qperp']]['px'] if best['qperp'] else 1.0)
        lp = v * 0.8                                         # 20% kept as perp margin (shorts at ~1.25x leverage on the hedge)
        B['hold'] = h = dict(pool=best['pool'], name=best['name'], perp=best['perp'], qperp=best['qperp'], lp=lp, margin=v - lp,
                             px=px, pq=pq, sx=lp / 2 / px, sq=(lp / 2 / pq if best['qperp'] else 0), resized=now, since=now,
                             entry_val=v, fees=0.0, funding=0.0, exp=best['net'])
        B['val'] = v
        notes.append(f"[carry] into {best['name']} LP + hedge: expected {best['net']:.0%} APR (fees {best['fee_apr']:.0%}, funding "
                     f"{best['funding']:+.0%}, hedging loss -{best['hedge_loss']:.0%})")
    elif h and not blind and (cur['net24'] if cur else -1) < lend_apy:   # 12-25: out only when the whole day's pace pays less than lending (was 3x lending on min(4h, 24h))
        B['val'] *= 1 - POOL_COST - 2 * TAKER
        notes.append(f"[carry] left {h['name']}: its 24h pace pays less than lending, back to USDC lending"); B['hold'] = h = None
    B['last_ret'] = (B['val'] / v0 - 1) if hours else None    # the plan's reserves earn this (plan_engine.carry_return)
    day = time.strftime('%Y-%m-%d', time.gmtime(now - 3600))   # costs of moving count in the day's P&L too
    B['days'][day] = round(B['days'].get(day, 0) + B['val'] - v0, 4)
    B['last_t'] = now; B['top'] = [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in c.items() if k in ('name', 'net', 'fee_apr', 'funding', 'hedge_loss', 'tvl')} for c in E[:5]]
    B['log'] = (B['log'] + [dict(t=now, val=round(B['val'], 2), hold=h and h['name'])])[-24 * 60:]
    return notes


def lines(state):
    B = state.get('carry_book')
    if not B: return ['Not started yet.']
    days = max(1 / 24, (B['last_t'] - B['start']) / 86400) if B.get('last_t') else 1 / 24
    pnl = B['val'] - CAP; h = B.get('hold')
    L = [f"**${B['val']:,.2f}** from ${CAP:,.0f} ({pnl:+.2f} over {days:.1f} days{', %+.2f/day' % (pnl / days) if days >= 1 else ''}; target +${TARGET_DAY:.2f}/day, never down). "
         f"Now: {('%s LP + hedge (fees $%.2f, funding $%+.2f, expected %.0f%% APR)' % (h['name'], h['fees'], h['funding'], h['exp'] * 100)) if h else 'USDC lending'}.",
         'Rule: hold the market-neutral pool (fees + funding - hedging loss) that pays most among legitimate-business pools with a perp hedge, '
         'else USDC lending; switch at +30 points APR (out of a held pool: repaid within 2 days and the same leader 2 hours running); safety exit at -0.5%.', '']
    if B.get('days'):
        L += ['| Day | P&L | Target met |', '|---|---|---|'] + [f"| {d} | ${v:+.2f} | {'yes' if v >= TARGET_DAY else 'no'} |" for d, v in sorted(B['days'].items())[-7:]] + ['']
    if B.get('top'):
        L += ['Best candidates now:', '', '| Pool | Expected net APR | Fees | Funding | Hedging loss | TVL |', '|---|---|---|---|---|---|']
        L += [f"| {c['name']} | {c['net']:.0%} | {c['fee_apr']:.0%} | {c['funding']:+.0%} | -{c['hedge_loss']:.0%} | ${c['tvl']:,} |" for c in B['top']]
    return L


if __name__ == '__main__':
    C, _ = candidates(0.055)
    for c in C[:15]:
        print(f"{c['name']:18} net {c['net']:6.0%}  fees {c['fee_apr']:6.0%}  funding {c['funding']:+5.0%}  hedge loss -{c['hedge_loss']:4.0%}  tvl ${c['tvl']:,}")
