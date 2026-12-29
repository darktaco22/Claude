"""Lab books: every strategy worth a live test runs here as its own $1,000 PAPER book, side by side (owner 12-28: "automatically begin the test ...
if it works, it works. Bring that to me"). One module per strategy with
  NAME                       short name (ledger shows it as 'lab <NAME>')
  TEXT                       one plain sentence: what it does
  EVERY                      hours between decisions
  decide(B, M, now)          -> {coin: weight of the book, + long / - short} or None (no decision now: keep the positions)
The engine below marks every hour with live Hyperliquid prices and funding, trades to the target and charges COST per $ traded. A module that fails
leaves its book untouched and prints the error; it never stops the tracker. Switched off = listed in OFF: positions are sold once with costs, then the value is frozen and the history kept."""
import importlib, os, pkgutil, time
import short_pumps as SP

CAP, COST, MAX_GROSS = 1000.0, 0.00095, 3.0
OFF = {'trend, coins + stocks + commodities': '12-28: the 3-6 week rule lost about 3% a year on indexes, oil, gold and currencies in 2001-24'}   # name -> why


def markets():
    """{coin: (mark, hourly funding, day $ volume)} for the main market and the 'xyz' stock / commodity market (names keep the 'xyz:' prefix)."""
    M = {}
    for dex in ('', 'xyz'):
        try:
            m, ctx = SP.post(dict({"type": "metaAndAssetCtxs"}, **({'dex': dex} if dex else {})), timeout=20)
            for a, c in zip(m['universe'], ctx):
                if c.get('markPx'): M[a['name']] = (float(c['markPx']), float(c.get('funding') or 0), float(c.get('dayNtlVlm') or 0))
        except Exception: pass
    return M


def modules():
    out = []
    for m in sorted(x.name for x in pkgutil.iter_modules([os.path.dirname(os.path.abspath(__file__))]) if not x.name.startswith('_')):
        try: out.append(importlib.import_module(f'labs.{m}'))
        except Exception as e: print(f'lab {m}: import failed ({type(e).__name__}: {e})')
    return out


def mark(B, M, now):
    hours = min(24, (now - B['last_t']) // 3600) if B['last_t'] else 0
    for n, p in B['pos'].items():                            # a coin missing from the feed keeps its last price until it is back
        if n not in M: continue
        px, f = M[n][:2]; r = px / p['px']
        if n.startswith('xyz:') and not 0.6 < r < 1.6:                      # a stock split is not a gain or loss (same rule as the pair books)
            k = next((q for z in (2, 3, 4, 5, 6, 8, 10, 15, 20, 25, 50, 100) for q in (z, 1 / z) if abs(r * q - 1) < 0.05), None)
            if k: p['units'] *= k; p['px'] /= k
        fund = -p['units'] * px * f * hours
        B['val'] += p['units'] * (px - p['px']) + fund; B['funding'] += fund; p['px'] = px
    B['last_t'] = now


def trade(B, M, w, now, cost=None):
    """Trade to weights w (share of the book). Coins without a live price are left as they are. Returns $ traded."""
    g = sum(map(abs, w.values()))
    if g > MAX_GROSS: w = {n: x * MAX_GROSS / g for n, x in w.items()}
    val, new, turn, c = max(B['val'], 0), {}, 0.0, 0.0
    for n in set(B['pos']) | set(w):
        old = B['pos'].get(n)
        if n not in M:
            if old: new[n] = old
            continue
        units = val * w.get(n, 0) / M[n][0]; d = abs(units - (old or {}).get('units', 0)) * M[n][0]
        if old and w.get(n) and d < 5 and units * old['units'] > 0: new[n] = old; continue          # not worth a $5 trade
        turn += d; c += d * (cost or (COST if M[n][2] >= 5e6 or ':' in n else 0.00195))      # thin coins cost more, as in trend_book
        if units: new[n] = dict(units=units, px=M[n][0])
    B['val'] -= c; B['costs'] += c; B['pos'] = new; B['turn'] = B.get('turn', 0) + turn
    return turn


def run(state, M=None):
    now = int(time.time()) // 3600 * 3600; S = state.setdefault('labs', {}); notes = []
    mods = [m for m in modules() if m.NAME not in OFF or (S.get(m.NAME) or {}).get('pos')]
    if not mods or all((S.get(m.NAME) or {}).get('last_t') == now for m in mods): return notes
    M = M or markets()
    if 'BTC' not in M: return notes                         # audit 12-28: with only the stock feed up, a day's decision was marked done without trading
    for m in mods:
        B = S.setdefault(m.NAME, dict(start=now, val=CAP, pos={}, last_t=None, dec=None, funding=0.0, costs=0.0, log=[]))
        if B['last_t'] == now: continue
        try:
            mark(B, M, now)
            if m.NAME in OFF:
                t = trade(B, M, {}, now, getattr(m, 'COST', None)); B['log'] = (B['log'] + [[now, round(B['val'], 2)]])[-24 * 120:]
                notes.append(f"[lab {m.NAME}] stopped, sold ${t:,.0f}, final value ${B['val']:,.2f}"); continue
            if B['dec'] is None or now - B['dec'] >= m.EVERY * 3600:
                w = m.decide(B, M, now)
                if w is not None:
                    t = trade(B, M, w, now, getattr(m, 'COST', None)); B['dec'] = now
                    if t > 0: notes.append(f"[lab {m.NAME}] {sum(p['units'] > 0 for p in B['pos'].values())} long, {sum(p['units'] < 0 for p in B['pos'].values())} short, traded ${t:,.0f}")
        except Exception as e: notes.append(f"[lab {m.NAME}] failed: {type(e).__name__}: {e}")
        B['log'] = (B['log'] + [[now, round(B['val'], 2)]])[-24 * 120:]
    return notes


def values(state): return {f'lab {k}': B['val'] for k, B in (state.get('labs') or {}).items() if isinstance(B, dict) and B.get('val')}


def lines(state):
    S = state.get('labs') or {}; T = {m.NAME: getattr(m, 'TEXT', '') for m in modules()}
    T.update({'HLP vault': "Hyperliquid's own market-making vault (money locked 4 days)", 'JLP pool, hedged': "Jupiter's trading pool with its coins shorted"})
    if not S: return ['No lab books yet.']
    out = ['Every strategy under test runs here with its own $1,000 (paper), with real funding and trading costs. A new test starts by itself; losers are stopped.', '',
           '| Test | $1,000 is now | Days | Funding | Costs | Positions | What it does |', '|---|---|---|---|---|---|---|']
    for k, B in sorted(S.items(), key=lambda x: -x[1]['val']):
        d = max(1 / 24, ((B['last_t'] or B['start']) - B['start']) / 86400); P = B['pos'].values()
        out.append(f"| {k}{' (stopped: ' + OFF[k] + ')' if k in OFF else ''} | ${B['val']:,.2f} | {d:.1f} | {B['funding']:+.2f} | {B['costs']:.2f} | "
                   f"{sum(p['units'] > 0 for p in P)} long, {sum(p['units'] < 0 for p in P)} short, ${sum(abs(p['units'] * p['px']) for p in P):,.0f} | {T.get(k, '')} |")
    return out
