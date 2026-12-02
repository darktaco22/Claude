"""Paper experiments next to the carry book (owner 12-02: "This is paper money. We can take risk to find what works
until we find it."). $1,000 each, run hourly by tracker.py, same pools and prices as carry_book.py:

  spread3      hedged like the carry book, but split over the 3 best pools (less dependent on one pool's fees).
  fast_switch  hedged best pool, switches at +15 points APR instead of +30, no safety exit.
  unhedged     the legitimate-business pool with the highest fees, NO hedge (price risk kept): includes tokenized
               stocks with no perp (BRK.Bx). Exit only at -10% since entry.
  trend_lp     unhedged, but only pools whose 4h fees run above their 24h average (attention still rising);
               leaves when the 4h rate falls under half the 24h rate.
Each holding: LP value x sqrt(token move x quote move) + real pool fees x our share; hedged ones short both halves on
Hyperliquid (real funding). Moving costs 0.15% pool + 0.045% perp.
"""
import json, math, time
import carry_book as CB

VARIANTS = {
    'spread3': dict(hedged=True, n=3, switch=0.30, stop=0.005),
    'fast_switch': dict(hedged=True, n=1, switch=0.15, stop=None),
    'unhedged': dict(hedged=False, n=1, switch=0.50, stop=0.10),
    'trend_lp': dict(hedged=False, n=1, switch=0.50, stop=0.10, rising=True),
}


def unhedged_candidates():
    """Legitimate-business pools by fee rate, perp not required (xStocks 'NVDAx', 'BRK.Bx' count as stocks)."""
    U = CB.universe()
    d = CB._curl('https://dlmm.datapi.meteora.ag/pools?page=1&page_size=1000')
    out = []
    for r in (d.get('data', []) if isinstance(d, dict) else []):
        if r.get('is_blacklisted') or (r.get('tvl') or 0) < CB.MIN_TVL: continue
        x, y = r['token_x'].get('symbol', ''), r['token_y'].get('symbol', '')
        flip = x in CB.QUOTES and y not in CB.QUOTES
        tok, q = (y, x) if flip else (x, y)
        if q not in CB.QUOTES: continue
        base = CB.ALIAS.get(tok, tok)
        if not (base in U or tok.endswith('x') and tok[:-1].replace('.', '').isupper()): continue
        if base == 'SOL' and CB.QUOTES[q] == 'SOL': continue
        tvl = float(r['tvl']); f = r.get('fees') or {}
        f4, f24 = float(f.get('4h') or 0) * 6, float(f.get('24h') or 0)
        out.append(dict(pool=r['address'], name=r['name'], flip=flip, quote=CB.QUOTES[q], tvl=round(tvl),
                        fee_apr=min(f4, f24) * 365 / (tvl + CB.CAP), f4=f4, f24=f24, net=min(f4, f24) * 365 / (tvl + CB.CAP)))
    out.sort(key=lambda c: -c['net'])
    return out


def _usd(pl, flip, quote, sol):
    """USD price of the pool's non-quote token and of its quote token."""
    p = float(pl['current_price']); p = 1 / p if flip and p else p
    q = sol if quote == 'SOL' else 1.0
    return p * q, q


def _sol():
    import attention_lp; s = CB._pool(attention_lp.SOL_POOL)
    return float(s['current_price']) if s and s.get('current_price') else None


def step(name, V, B, now, hours, lend_apy, HC, UC, P, sol, notes):
    v0 = B['val']
    # mark holdings
    for h in list(B['holds']):
        if not hours: break
        pl = CB._pool(h['pool'])
        if not pl or not pl.get('tvl'): continue
        if V['hedged']:
            if h['perp'] not in P or (h['qperp'] and h['qperp'] not in P): continue
            px, pq = P[h['perp']]['px'], (P[h['qperp']]['px'] if h['qperp'] else 1.0)
        else:
            if h['quote'] == 'SOL' and not sol: continue
            px, pq = _usd(pl, h['flip'], h['quote'], sol)
        lp = h['lp'] * math.sqrt(px / h['px'] * pq / h['pq'])
        fees = float((pl.get('fees') or {}).get('4h') or 0) / 4 * hours * lp / (float(pl['tvl']) + lp)
        h['fees'] += fees; h['lp'] = lp + fees
        if V['hedged']:
            fund = h['sx'] * px * P[h['perp']]['funding_h'] * hours + (h['sq'] * pq * P[h['qperp']]['funding_h'] * hours if h['qperp'] else 0)
            h['margin'] += -h['sx'] * (px - h['px']) - h['sq'] * (pq - h['pq']) + fund
            if now - h['resized'] >= 86400:
                nx, nq = h['lp'] / 2 / px, (h['lp'] / 2 / pq if h['qperp'] else 0)
                h['margin'] -= (abs(nx - h['sx']) * px + abs(nq - h['sq']) * pq) * CB.TAKER; h.update(sx=nx, sq=nq, resized=now)
        h.update(px=px, pq=pq)
    if hours: B['cash'] *= (1 + lend_apy / 8760) ** hours
    val = lambda: B['cash'] + sum(h['lp'] + h.get('margin', 0) for h in B['holds'])
    B['val'] = val()
    # exits
    C = HC if V['hedged'] else UC
    by = {c['pool']: c for c in C}
    for h in list(B['holds']):
        hv = h['lp'] + h.get('margin', 0); c = by.get(h['pool'])
        why = None
        if V['stop'] and hv - h['entry'] < -V['stop'] * h['entry']: why = f"down {1 - hv / h['entry']:.1%} since entry"
        elif V.get('rising') and c and c['f4'] < 0.5 * c['f24']: why = 'fees fading (4h rate under half the 24h rate)'
        elif not c or c['net'] < 3 * lend_apy: why = 'pays under 3x lending'
        if why:
            B['holds'].remove(h); B['cash'] += hv * (1 - CB.POOL_COST - (2 * CB.TAKER if V['hedged'] else 0))
            B['skip'][h['pool']] = now + 86400; notes.append(f"[carry {name}] left {h['name']}: {why}")
    # entries: fill up to n holdings with the best pools not held
    pick = [c for c in C if c['net'] >= 3 * lend_apy and B['skip'].get(c['pool'], 0) < now and (not V.get('rising') or c['f4'] > c['f24'])]
    held = {h['pool'] for h in B['holds']}
    worst = min(B['holds'], key=lambda h: by.get(h['pool'], {}).get('net', -9), default=None)
    for c in pick:
        if c['pool'] in held: continue
        if len(B['holds']) >= V['n']:
            if not worst or c['net'] - by.get(worst['pool'], {}).get('net', -9) < V['switch']: break
            hv = worst['lp'] + worst.get('margin', 0); B['holds'].remove(worst)
            B['cash'] += hv * (1 - CB.POOL_COST - (2 * CB.TAKER if V['hedged'] else 0))
            notes.append(f"[carry {name}] switched out of {worst['name']}"); worst = None
        usd = B['cash'] / (V['n'] - len(B['holds']))
        v = usd * (1 - CB.POOL_COST - (CB.TAKER if V['hedged'] else 0)); B['cash'] -= usd
        if V['hedged']:
            px, pq = P[c['perp']]['px'], (P[c['qperp']]['px'] if c['qperp'] else 1.0); lp = v * 0.8
            h = dict(pool=c['pool'], name=c['name'], perp=c['perp'], qperp=c['qperp'], lp=lp, margin=v - lp, px=px, pq=pq,
                     sx=lp / 2 / px, sq=(lp / 2 / pq if c['qperp'] else 0), resized=now)
        else:
            pl = CB._pool(c['pool'])
            if not pl or (c['quote'] == 'SOL' and not sol): B['cash'] += usd; continue
            px, pq = _usd(pl, c['flip'], c['quote'], sol); h = dict(pool=c['pool'], name=c['name'], flip=c['flip'], quote=c['quote'], lp=v, px=px, pq=pq)
        h.update(entry=v, fees=0.0, since=now, exp=c['net']); B['holds'].append(h); held.add(c['pool'])
        notes.append(f"[carry {name}] into {c['name']}{' LP + hedge' if V['hedged'] else ' LP (unhedged)'}: {c['net']:.0%} APR expected")
        if len(B['holds']) >= V['n']: break
    B['val'] = val()
    day = time.strftime('%Y-%m-%d', time.gmtime(now - 3600))
    B['days'][day] = round(B['days'].get(day, 0) + B['val'] - v0, 4)


def run(state, lend_apy):
    S = state.setdefault('carry_variants', {}); notes = []
    now = int(time.time()) // 3600 * 3600
    HC, P = CB.candidates(lend_apy); UC = unhedged_candidates(); sol = _sol()
    for name, V in VARIANTS.items():
        B = S.setdefault(name, dict(start=now, val=CB.CAP, cash=CB.CAP, holds=[], last_t=None, skip={}, days={}))
        if B['last_t'] == now: continue
        hours = min(6, (now - B['last_t']) // 3600) if B['last_t'] else 0
        try: step(name, V, B, now, hours, lend_apy, HC, UC, P, sol, notes)
        except Exception as e: notes.append(f'[carry {name}] error: {e}')
        B['last_t'] = now
    return notes


def lines(state):
    S = state.get('carry_variants') or {}
    if not S: return ['Not started yet.']
    L = ['| Variant | Value | Per day | Days at +$1 | Holding |', '|---|---|---|---|---|']
    for name, B in S.items():
        days = max(1 / 24, ((B['last_t'] or B['start']) - B['start']) / 86400); pnl = B['val'] - CB.CAP
        met = sum(1 for v in B['days'].values() if v >= 1); L.append(
            f"| {name} | ${B['val']:,.2f} | {('%+.2f' % (pnl / days)) if days >= 1 else 'n/a (<1 day)'} | {met}/{len(B['days'])} | "
            f"{', '.join(h['name'] for h in B['holds']) or 'lending'} |")
    return L + ['', 'spread3: hedged, best 3 pools. fast_switch: hedged, switches at +15 pts, no safety exit. '
                    'unhedged: top-fee business pool, price risk kept, -10% exit. trend_lp: unhedged, only pools whose fees are still rising.']
