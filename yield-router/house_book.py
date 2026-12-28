"""House books (vaults bot 12-28, yearly returns checked against Hyperliquid's own record), $1,000 PAPER each, marked hourly from public data. Same record shape as the lab books, so the lab scoreboard shows them.

'HLP vault': $1,000 in Hyperliquid's own market-making and liquidation vault. Marked with the vault's P&L line (deposits are not in it) over its account value.
  Expect 3-8% a year in quiet times plus rare jackpots when many traders are liquidated (10-2025 +9%, 01/02-2026 +7%). Money is locked 4 days after a deposit.
'JLP pool, hedged': 75% in Jupiter's JLP token, 25% margin; SOL, ETH and BTC shorted by the last 45 days' sensitivity of JLP to them (daily, legs under 5% off wait).
  2024 +49%, 2025 +20%, 2026 +5%: the income has shrunk to about the lending rate. Costs 0.095% per $ of perps, 0.3% per $ of JLP, real hourly funding.
Paper only: reads api.hyperliquid.xyz/info and coins.llama.fi, sends nothing else. Missing data: the book keeps its last value and catches up."""
import json, subprocess, time
CAP, HLP, JLP = 1000.0, '0xdfc24b077bc1425ad1dea75bcb6f8158e10df303', 'solana:27G8MtK7VtTcCHkpASjSDdkWWYfoqT6ggEuKidVJidD4'
A, WIN, SHARE, BAND, PERP, SPOT = ('SOL', 'ETH', 'BTC'), 45, 0.75, 0.05, 0.00095, 0.003
N1, N2 = 'HLP vault', 'JLP pool, hedged'


def _curl(url, body=None):
    try: return json.loads(subprocess.run(['curl', '-s', '-m', '25', *(['-H', 'Content-Type: application/json', '-d', json.dumps(body)] if body else []), url], capture_output=True, text=True).stdout)
    except Exception: return None


def hl(body): return _curl('https://api.hyperliquid.xyz/info', body)


def ols(X, y):
    """Least squares with an intercept, no numpy: solves the normal equations; returns the slopes."""
    X = [list(r) + [1.0] for r in X]; k = len(X[0]); M = [[sum(r[i] * r[j] for r in X) for j in range(k)] + [sum(r[i] * v for r, v in zip(X, y))] for i in range(k)]
    for i in range(k):
        p = max(range(i, k), key=lambda q: abs(M[q][i])); M[i], M[p] = M[p], M[i]
        if abs(M[i][i]) < 1e-14: return None
        for q in range(k):
            if q != i: f = M[q][i] / M[i][i]; M[q] = [a - f * b for a, b in zip(M[q], M[i])]
    return [M[i][k] / M[i][i] for i in range(k - 1)]


def betas(now):
    """Slopes of JLP's daily return on SOL, ETH and BTC over the last 45 closed days, each kept between 0 and 1. None if data is missing."""
    day = now // 86400; d = _curl(f'https://coins.llama.fi/chart/{JLP}?start={(day - WIN - 3) * 86400}&span={WIN + 4}&period=1d&searchWidth=600')
    P = ((d or {}).get('coins', {}).get(JLP) or {}).get('prices') or []; J = {}
    for x in P:
        k = round(x['timestamp'] / 86400)                    # price at 00:00 of day k = close of day k-1
        if abs(x['timestamp'] - k * 86400) < 3600: J[k - 1] = x['price']
    C = {}
    for a in A:
        c = hl({"type": "candleSnapshot", "req": {"coin": a, "interval": "1d", "startTime": (day - WIN - 3) * 86400000, "endTime": now * 1000}})
        if not isinstance(c, list) or not c: return None
        C[a] = {x['t'] // 86400000: float(x['c']) for x in c if x['t'] // 86400000 < day}; time.sleep(0.3)
    X, y = [], []
    for u in range(day - WIN, day):
        if all(v in J and all(v in C[a] for a in A) for v in (u - 1, u)): X.append([C[a][u] / C[a][u - 1] - 1 for a in A]); y.append(J[u] / J[u - 1] - 1)
    b = ols(X, y) if len(y) >= 20 else None
    return [min(1.0, max(0.0, v)) for v in b] if b else None


def _new(now): return dict(start=now, val=CAP, pos={}, last_t=None, dec=None, funding=0.0, costs=0.0, log=[])


def run_hlp(S, now):
    B = S.setdefault(N1, _new(now))
    if B['last_t'] == now: return []
    v = hl({"type": "vaultDetails", "vaultAddress": HLP}); p = dict((v or {}).get('portfolio') or []).get('allTime') or {}
    try: pnl, av = float(p['pnlHistory'][-1][1]), float(p['accountValueHistory'][-1][1])
    except Exception: return []
    if av <= 0: return ['[lab HLP vault] the vault shows no money: check it']
    notes = []
    if B.get('pnl') is not None:
        r = (pnl - B['pnl']) / max(B['av'], 1); B['val'] *= max(0, 1 + r)
        if r < -0.005: notes.append(f"[lab {N1}] the vault lost {-r:.1%} since the last mark")
    else: B['dec'] = now; notes.append(f'[lab {N1}] put $1,000 in')
    B.update(pnl=pnl, av=av, last_t=now, open=bool(v.get('allowDeposits'))); B['log'] = (B['log'] + [[now, round(B['val'], 2)]])[-24 * 120:]
    return notes


def run_jlp(S, now):
    B = S.setdefault(N2, _new(now))
    if B['last_t'] == now: return []
    q = _curl(f'https://coins.llama.fi/prices/current/{JLP}'); q = ((q or {}).get('coins') or {}).get(JLP) or {}; m = hl({"type": "metaAndAssetCtxs"})
    try: M = {a['name']: (float(c['markPx']), float(c.get('funding') or 0)) for a, c in zip(m[0]['universe'], m[1]) if a['name'] in A}; jp = float(q['price'])
    except Exception: return []
    if len(M) < 3 or jp <= 0 or now - q.get('timestamp', 0) > 3 * 3600: return []             # an old JLP price would show a false gain or loss
    hours = min(24, (now - B['last_t']) // 3600) if B['last_t'] else 0; notes = []
    for n, p in B['pos'].items():
        px = jp if n == 'JLP' else M[n][0]; fund = 0 if n == 'JLP' else -p['units'] * px * M[n][1] * hours
        B['val'] += p['units'] * (px - p['px']) + fund; B['funding'] += fund; p['px'] = px
    B['last_t'] = now; day = now // 86400
    if B['dec'] is None or B['dec'] // 86400 != day:
        b = betas(now)
        if b and B['val'] > 0:
            c = 0.0; j = B['pos'].get('JLP', dict(units=0.0, px=jp)); held = j['units'] * jp
            if abs(held / B['val'] - SHARE) > 0.10: d = SHARE * B['val'] - held; c += abs(d) * SPOT; held += d; B['pos']['JLP'] = dict(units=held / jp, px=jp)
            for a, k in zip(A, b):
                old = (B['pos'].get(a) or {}).get('units', 0.0); gap = -k * held - old * M[a][0]
                if abs(gap) > BAND * held: c += abs(gap) * PERP; B['pos'][a] = dict(units=-k * held / M[a][0], px=M[a][0])
            if c: notes.append(f"[lab {N2}] JLP ${held:,.0f}, short " + ', '.join(f"{a} ${-(B['pos'].get(a) or {}).get('units', 0) * M[a][0]:,.0f}" for a in A) + f', cost ${c:.2f}')
            B['val'] -= c; B['costs'] += c; B['dec'] = now; B['betas'] = [round(x, 3) for x in b]
    B['log'] = (B['log'] + [[now, round(B['val'], 2)]])[-24 * 120:]
    return notes


def run(state, now=None):
    now = (now or int(time.time())) // 3600 * 3600; S = state.setdefault('labs', {}); out = []
    for f in (run_hlp, run_jlp):
        try: out += f(S, now)
        except Exception as e: out.append(f'[lab house books] {f.__name__} failed: {type(e).__name__}: {e}')
    return out


def lines(state):
    S = state.get('labs') or {}; out = ['| House book | $1,000 is now | Days | Funding | Costs |', '|---|---|---|---|---|']
    for n in (N1, N2):
        B = S.get(n)
        if B and B['last_t']: out.append(f"| {n} | ${B['val']:,.2f} | {(B['last_t'] - B['start']) / 86400:.1f} | {B['funding']:+.2f} | {B['costs']:.2f} |")
    return out if len(out) > 2 else ['House books: not started yet.']


if __name__ == '__main__': s = {}; print(run(s)); print('\n'.join(lines(s))); print(json.dumps(s)[:900])
