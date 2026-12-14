"""Find coins like NEET: memes with a strong, long-running narrative that keeps pulling buyers back. Run daily.

The news for these often arrives after they are already pumping, so they are watched in advance and bought by the
long-term books on the owner's rule: when SOL/BTC (or the coin) reaches a support level AND attention returns.

Candidates: Jupiter's 24h top organic / top traded / top trending lists (plus coins already on the watch).
Kept when: 9+ months old, market cap $5M-$1B, liquidity >= $250k, >= 10k holders, organic score high/medium, mint and
freeze authority off, not a stock, stablecoin or a business token already in the long-term universe.
Scored on its full daily history (GeckoTerminal, main pool):
  comebacks   separate rallies of +100% or more off a 30-day low (the narrative keeps coming back)
  survived    fell 50%+ from a high at least once and is now 2x+ off the low after it (holders bought it back)
  steady      share of days with real volume (>= $50k)
Writes tracker_data/narrative_watch.json; status.md shows it. python3 narrative_screen.py
"""
import json, os, time, subprocess, statistics

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'tracker_data', 'narrative_watch.json')
SKIP = {'SOL', 'WSOL', 'USDC', 'USDT', 'JUP', 'BONK'}


def get(url):
    for a in range(3):
        try: return json.loads(subprocess.run(['curl', '-s', '-m', '30', '-A', 'Mozilla/5.0', url], capture_output=True, text=True).stdout)
        except Exception: time.sleep(5 * (a + 1))
    return None


def candidates():
    found = {}
    for l in ('toporganicscore/24h', 'toptraded/24h', 'toptrending/24h'):
        for t in get(f'https://lite-api.jup.ag/tokens/v2/{l}?limit=100') or []:
            if isinstance(t, dict) and t.get('id'): found[t['id']] = t
    try:                                                    # owner's picks are always checked
        picks = list(json.load(open(os.path.join(HERE, 'rotation_universe.json'))).get('meme_exceptions', {}).values())
        for m in [p['mint'] for p in picks] + list(json.load(open(OUT)).get('watch', {})) if os.path.exists(OUT) else [p['mint'] for p in picks]:
            if m not in found:
                j = get(f'https://lite-api.jup.ag/tokens/v2/search?query={m}')
                if j: found[m] = j[0]
    except Exception: pass
    return found


def history(mint):
    d = get(f'https://api.dexscreener.com/tokens/v1/solana/{mint}') or []
    d = [x for x in d if isinstance(x, dict) and (x.get('baseToken') or {}).get('address') == mint] if isinstance(d, list) else []   # lab 12-14 11:03
    if not d: return []
    pool = sorted(d, key=lambda p: -((p.get('liquidity') or {}).get('usd') or 0))[0]['pairAddress']
    out, before = {}, None
    for _ in range(6):                                  # pages of ~6 months (GeckoTerminal caps each request)
        time.sleep(2.2)                                 # ~30 requests a minute
        g = get(f'https://api.geckoterminal.com/api/v2/networks/solana/pools/{pool}/ohlcv/day?limit=1000' + (f'&before_timestamp={before}' if before else '')) or {}
        try: L = g['data']['attributes']['ohlcv_list']
        except Exception: break
        if not L: break
        for c in L: out[c[0]] = c
        oldest = min(c[0] for c in L)
        if before and oldest >= before: break
        before = oldest
        if len(L) < 150: break
    return [out[k] for k in sorted(out)]


_SOL = {}


def sol_daily():
    """SOL daily closes by day (Hyperliquid), to judge how a coin holds up against the market."""
    if not _SOL:
        import short_pumps as SP
        now = int(time.time()) * 1000
        for x in SP.post({"type": "candleSnapshot", "req": {"coin": "SOL", "interval": "1d", "startTime": now - 1000 * 86400000, "endTime": now}}) or []:
            _SOL[x['t'] // 86400000] = float(x['c'])
    return _SOL


def relative(C):
    """How the coin held up vs SOL: return vs SOL over 90/180 days and since its first day, and its worst drop
    over the last 180 days compared with SOL's worst drop over the same days (< 1.0 = fell less than the market)."""
    S = sol_daily(); out = {}
    days = {int(c[0]) // 86400: c[4] for c in C}; last = max(days)
    def ret(series, a, b):
        xs = [series.get(a + k) for k in range(0, 3)]; ys = [series.get(b - k) for k in range(0, 3)]
        x = next((v for v in xs if v), None); y = next((v for v in ys if v), None)
        return y / x - 1 if x and y else None
    for n in (90, 180):
        c, s = ret(days, last - n, last), ret(S, last - n, last)
        out[f'vs_sol_{n}'] = round((1 + c) / (1 + s) - 1, 2) if c is not None and s is not None else None
    first = min(days); c, s = ret(days, first, last), ret(S, first, last)
    out['vs_sol_life'] = round((1 + c) / (1 + s) - 1, 2) if c is not None and s is not None else None
    def dd(series, a, b):
        hi, worst = 0, 0
        for d in range(a, b + 1):
            v = series.get(d)
            if v: hi = max(hi, v); worst = max(worst, 1 - v / hi)
        return worst
    cd, sd = dd(days, last - 180, last), dd(S, last - 180, last)
    out['dd_vs_sol'] = round(cd / sd, 2) if sd else None
    return out


def score(C):
    closes = [c[4] for c in C]; vols = [c[5] for c in C]
    comebacks, last = 0, -99
    for i in range(30, len(closes)):
        lo = min(closes[i - 30:i])
        if lo and closes[i] / lo >= 2 and i - last > 30: comebacks += 1; last = i
    hi, survived, low_after = 0, False, None
    for p in closes:
        if p > hi: hi, low_after = p, None
        elif hi and p <= hi * 0.5: low_after = p if low_after is None else min(low_after, p)
    if low_after and closes[-1] >= 2 * low_after: survived = True
    steady = sum(v >= 5e4 for v in vols) / len(vols) if vols else 0
    return dict(comebacks=comebacks, survived=survived, steady=round(steady, 2), days=len(C),
                from_high=round(closes[-1] / max(closes) - 1, 2), score=comebacks + 2 * survived + 2 * steady)


def run():
    U = json.load(open(os.path.join(HERE, 'rotation_universe.json')))
    biz = set(U['crypto_business']) | set(U['chains'])
    rows = []
    for m, t in candidates().items():
        sym = (t.get('symbol') or '').upper(); a = t.get('audit') or {}; name = (t.get('name') or '').lower()
        created = t.get('createdAt'); age = (time.time() - time.mktime(time.strptime(created[:19], '%Y-%m-%dT%H:%M:%S'))) / 86400 if created else 0
        if (sym in SKIP or sym in biz or any(w in name for w in ('xstock', 'securities', 'prestocks', 'ondo', 'usd'))
                or age < 270 or not (5e6 <= (t.get('mcap') or 0) <= 1e9) or (t.get('liquidity') or 0) < 2.5e5
                or (t.get('holderCount') or 0) < 1e4 or t.get('organicScoreLabel') not in ('high', 'medium')
                or not a.get('mintAuthorityDisabled') or not a.get('freezeAuthorityDisabled')):
            continue
        C = history(m)
        if len(C) < 180: continue
        s = score(C); s.update(relative(C))
        s['score'] += 2 * ((s.get('vs_sol_180') or 0) > 0) + ((s.get('dd_vs_sol') or 9) < 1.2)
        rows.append(dict(mint=m, sym=t.get('symbol'), name=t.get('name'), age_d=round(age), mcap=round(t.get('mcap') or 0),
                         holders=t.get('holderCount'), **s))
    rows.sort(key=lambda r: -r['score'])
    # the narrative keeps coming back with real volume, AND it holds up against the market (not just a dead cat)
    keep = [r for r in rows if r['comebacks'] >= 2 and r['steady'] >= 0.8 and (r.get('vs_sol_180') or -1) > -0.25]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    try: old = json.load(open(OUT))
    except Exception: old = {}
    day = time.strftime('%Y-%m-%d')
    streak = {m: (old.get('streak', {}).get(m, 0) + (old.get('day') != day)) or 1 for m in (r['mint'] for r in keep)}
    hold = old.get('holders', {})                         # community growth: daily holder counts
    for r in rows:
        h = [x for x in hold.get(r['mint'], []) if x[0] != day] + [[day, r['holders']]]; hold[r['mint']] = h[-90:]
        past = [x for x in h if x[0] <= time.strftime('%Y-%m-%d', time.gmtime(time.time() - 30 * 86400))]
        r['holders_30d'] = round(r['holders'] / past[-1][1] - 1, 3) if past and past[-1][1] else None
    json.dump(dict(t=int(time.time()), day=day, watch={r['mint']: r for r in keep}, checked=len(rows), streak=streak, holders=hold), open(OUT, 'w'), indent=1)
    added = add_books(keep, streak)
    return keep, rows


def add_books(keep, streak, need=3, max_books=5):
    """A coin kept 3 days running gets a long-term community book in plan.json (accumulated like SOL)."""
    p = os.path.join(HERE, 'plan.json'); P = json.load(open(p)); added = []
    have = {c.get('mint') for c in P['coins'].values()}
    n = sum(1 for c in P['coins'].values() if c.get('community'))
    for r in keep:
        if r['mint'] in have or streak.get(r['mint'], 0) < need or n >= max_books: continue
        sym = str(r['sym']).upper()
        P['coins'][sym] = dict(mint=r['mint'], traction_gate=True, community=True, auto=True,
                               why=f"auto: narrative_screen kept {streak[r['mint']]} days running: {r['comebacks']} comebacks, {r['holders']:,} holders, "
                                   f"{(r.get('vs_sol_life') or 0) * 100:+.0f}% vs SOL since launch")
        n += 1; added.append(sym)
    if added: json.dump(P, open(p, 'w'), indent=1)
    return added


def lines():
    try: W = json.load(open(OUT))
    except Exception: return ['Not run yet.']
    L = ["Coins like NEET: 9+ months old, 2+ comebacks of +100% off a 30-day low, real volume on 80%+ of days, holding up vs SOL (180 days no worse than -25%). "
         f"Bought only when SOL/BTC or the coin reaches a support level AND attention returns. Checked {W.get('checked', 0)} candidates "
         f"on {time.strftime('%Y-%m-%d', time.gmtime(W['t']))}.", '',
         '| Coin | Age | Market cap | Holders (30d) | Comebacks | vs SOL 90d / 180d / since launch | Worst drop vs SOL\'s (180d) | Attention now |', '|---|---|---|---|---|---|---|---|']
    import plan_engine
    pc = lambda x: f'{x * 100:+.0f}%' if x is not None else '-'
    for r in list(W['watch'].values())[:12]:
        tr = plan_engine.traction(r['mint']) or {}
        att = (f"{tr.get('vol_ratio', 0):.1f}x volume, {'above' if tr.get('above_7d') else 'below'} 7d avg, holders {tr.get('holders_24h', 0):+.1f}%"
               + (' **ATTENTION BACK**' if tr.get('ok') else '')) if tr else '-'
        L.append(f"| {r['sym']} | {r['age_d']}d | ${r['mcap']:,.0f} | {r['holders']:,} ({pc(r.get('holders_30d'))}) | {r['comebacks']} | {pc(r.get('vs_sol_90'))} / {pc(r.get('vs_sol_180'))} / {pc(r.get('vs_sol_life'))} | {r.get('dd_vs_sol') or '-'}x | {att} |")
    return L


if __name__ == '__main__':
    keep, rows = run()
    print(f'{len(rows)} candidates passed the filters; {len(keep)} kept')
    for r in rows[:25]:
        print(f"  {'KEEP' if r in keep else '    '} {r['sym']!s:10} {r['age_d']:4}d mcap ${r['mcap']:>13,} holders {r['holders']:>7,} comebacks {r['comebacks']} "
              f"steady {r['steady']:.2f} from high {r['from_high'] * 100:+.0f}% | vs SOL 90d {r.get('vs_sol_90')} 180d {r.get('vs_sol_180')} life {r.get('vs_sol_life')} | worst drop vs SOL {r.get('dd_vs_sol')}x")
