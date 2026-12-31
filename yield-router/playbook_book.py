"""Forward strategy books (owner 12-10: "preparation for the bull market strategy"; CLAUDE.md 'Next': run the playbook as a
live paper book so it is measured forward, not only in backtests). Run hourly by tracker.py; decides once a day.

Six paper books, $1,000 each, on BTC and SOL:
  'cycle + trend'  strategy_book.p_combo: spot while the coin closes above BOTH its 50- and 200-day averages (1.5x in the
                   'recovery' phase), the cycle playbook's bear defence under them (hedged coin, or USDC lending when shorts
                   pay funding), the live staged mix (reserve buys in thirds as the plan's bottom stages fire) otherwise.
                   Backtest 12-10: best whole-history war chest on BTC ($2.77M vs hold $0.96M from $331k of deposits).
  'trend 1.5x'     the trend rule with 1.5x in recovery: best BTC 2-year windows (median $2,511, worst $1,043, beat the live
                   rule in 29/32 start dates).
  'hold'           staked coin, the yardstick.
The decision uses only yesterday's closes (Hyperliquid daily candles), BTC's MVRV (Coin Metrics), fear & greed
(alternative.me), the last 7 days of Hyperliquid funding and the plan's fired bottom stages, the same inputs as the backtest
(strategy_book.phase_of / POLICIES), so forward and backtest numbers compare. The SOL book rule already runs forward as the
'SOL allocator' (allocator_book.py).
Sleeves, valued hourly: spot = coin (+ staking on SOL 6%/yr), hedge = 2/3 coin + 1/3 margin short (price-neutral: staking and
the live funding), lend = the live USDC lending rate; a negative lend (1.5x) borrows at the lending rate + 3%/yr. 0.2% per
dollar moved. Paper only.
"""
import time, json, subprocess
import short_pumps as SP

CAP, MOVE_COST, BORROW_X, DAY = 1000.0, 0.002, 0.03, 86400
STAKE = {'BTC': 0.0, 'SOL': 0.06}
POL = {'cycle + trend': 'cycle + trend, 1.5x in recovery', 'trend 1.5x': 'trend rule, 1.5x in recovery', 'hold': 'hold staked coin'}


def closes(coin, days=420):
    now = int(time.time()) * 1000
    d = SP.post({"type": "candleSnapshot", "req": {"coin": coin, "interval": "1d", "startTime": now - days * DAY * 1000, "endTime": now}}, timeout=30)
    try: return [float(x['c']) for x in d][:-1]            # closed days only
    except Exception: return []


def fund7(coin):
    """7-day Hyperliquid funding, per year (as longterm_allocator's fund7)."""
    d = SP.post({"type": "fundingHistory", "coin": coin, "startTime": (int(time.time()) - 7 * DAY) * 1000}, timeout=30)
    try: return sum(float(x['fundingRate']) for x in d) * 365 / 7
    except Exception: return 0.0


def market():
    """BTC MVRV (yesterday) and fear & greed (latest daily value); None when a source is down (the phase rule skips it)."""
    out = dict(mvrv=None, fng=None)
    try:
        d = json.loads(_get('https://api.alternative.me/fng/?limit=1&format=json'))
        out['fng'] = int(d['data'][0]['value'])
    except Exception: pass
    try:
        s = time.strftime('%Y-%m-%d', time.gmtime(time.time() - 6 * DAY))
        d = json.loads(_get(f'https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=CapMVRVCur&start_time={s}'))
        v = [float(x['CapMVRVCur']) for x in d.get('data', []) if x.get('CapMVRVCur') not in (None, '')]
        if v: out['mvrv'] = v[-1]
    except Exception: pass
    return out


def _get(url):
    return subprocess.run(['curl', '-s', '-m', '30', url], capture_output=True, text=True).stdout


def features(cl, mk, f7):
    """longterm_allocator._features from a list of daily closes ending yesterday."""
    if len(cl) < 215: return None
    p = cl[-1]
    f = dict(p=p, ma50=sum(cl[-50:]) / 50, ma200=sum(cl[-200:]) / 200, ma200_prev=sum(cl[-214:-14]) / 200,
             fng=mk.get('fng'), mvrv=mk.get('mvrv'), fund7=f7, hi365=max(cl[-365:]))
    f['dd'] = 1 - p / f['hi365'] if f['hi365'] else 0
    n = 0
    for k in range(30):                                     # consecutive closes above both averages
        c = cl[:len(cl) - k]
        if len(c) >= 200 and c[-1] > sum(c[-50:]) / 50 and c[-1] > sum(c[-200:]) / 200: n += 1
        else: break
    f['above_both_days'] = n
    return f


def mids():
    try: return {k: float(v) for k, v in SP.post({"type": "allMids"}, timeout=20).items()}
    except Exception: return {}


def funding_now():
    try:
        meta, ctx = SP.post({"type": "metaAndAssetCtxs"}, timeout=20)
        return {a['name']: float(c.get('funding') or 0) for a, c in zip(meta['universe'], ctx)}
    except Exception: return {}


def run(state, lend_apy, stages):
    import strategy_book as SB
    P = state.setdefault('playbook', dict(started=int(time.time()) // 3600 * 3600, books={}, last_t=None, last_px={}, day=None, log=[]))
    now = int(time.time()) // 3600 * 3600; notes = []
    M = mids(); FH = funding_now()
    px = {c: M.get(c) for c in ('BTC', 'SOL')}
    if not all(px.values()): return notes
    hours = max(0, min(6, (now - P['last_t']) // 3600)) if P['last_t'] else 0
    if P['last_t']:                                   # check 12-31: also in a second run of the same hour, else that price move is lost
        for name, B in P['books'].items():
            c = B['coin']; r = px[c] / P['last_px'][c]; s = STAKE[c]; fh = FH.get(c, 0.0)
            g = dict(spot=r * (1 + s / 8760) ** hours, hedge=1 + 2 / 3 * (s / 8760 * hours + fh * hours),
                     lend=(1 + (lend_apy if B['mix'].get('lend', 0) >= 0 else lend_apy + BORROW_X) / 8760) ** hours)
            parts = {k: B['val'] * w * g[k] for k, w in B['mix'].items()}; B['val'] = sum(parts.values())
            if B['val'] > 0: B['mix'] = {k: v / B['val'] for k, v in parts.items()}
    P['last_t'] = now; P['last_px'] = px
    day = time.strftime('%Y-%m-%d', time.gmtime(now))
    if P['day'] == day: return notes
    mk = market(); row = dict(day=day, mvrv=mk['mvrv'], fng=mk['fng'], stages=stages, coins={})
    for c in ('BTC', 'SOL'):
        f = features(closes(c), mk, fund7(c))
        if not f: return notes                                 # retry next hour
        ph = SB.phase_of(f); st = dict(stages=stages, prev=None, contra=0)
        row['coins'][c] = dict(phase=ph, p=round(f['p'], 2), ma50=round(f['ma50'], 2), ma200=round(f['ma200'], 2), dd=round(f['dd'], 3),
                               fund7=round(f['fund7'], 4), acts={})
        for short, pol in POL.items():
            name = f'{c} {short}'
            t = {k: round(v, 4) for k, v in SB.POLICIES[pol](f, st).items() if abs(v) > 1e-9}
            B = P['books'].get(name)
            if not B:
                B = P['books'][name] = dict(coin=c, val=CAP, mix=dict(t), start=day)
                act = 'opened'
            elif set(t) != set(B['mix']) or any(abs(t[k] - B['mix'].get(k, 0)) > 0.02 for k in t):
                moved = sum(abs(t.get(k, 0) - B['mix'].get(k, 0)) for k in set(t) | set(B['mix'])) / 2 * B['val']
                B['val'] -= moved * MOVE_COST; B['mix'] = dict(t); act = f'moved ${moved:,.0f}'
                notes.append(f"[playbook] {name}: {ph}: {_mix(t)} ({act})")
            else: act = 'no change'
            row['coins'][c]['acts'][short] = dict(mix=t, act=act, val=round(B['val'], 2))
    P['day'] = day; P['log'] = (P['log'] + [row])[-120:]
    return notes


def _mix(m):
    return ', '.join(f"{k} {v * 100:.0f}%" for k, v in m.items() if abs(v) > 0.005) or '-'


def lines(state):
    try: return _lines(state)
    except Exception as e: return [f'(strategy books: {e})']        # audit 12-10: never break the status page


def _lines(state):
    P = state.get('playbook')
    if not P or not P.get('books'): return ['Not started yet.']
    L = [f"Forward test of the backtested bull-preparation rules (paper, $1,000 each, since {time.strftime('%Y-%m-%d', time.gmtime(P['started']))}): "
         "'cycle + trend' = spot over both the 50- and 200-day averages (1.5x in recovery), hedged / lending in bears, staged "
         "buys otherwise; 'trend 1.5x' = the trend rule; 'hold' = the yardstick.", '',
         '| Book | Value | vs hold | Now holding | Phase |', '|---|---|---|---|---|']
    last = (P.get('log') or [{}])[-1].get('coins', {})
    for name, B in P['books'].items():
        h = P['books'].get(f"{B['coin']} hold") or B
        L.append(f"| {name} | ${B['val']:,.2f} | {B['val'] - h['val']:+,.2f} | {_mix(B['mix'])} | {(last.get(B['coin']) or {}).get('phase', '?')} |")
    return L


if __name__ == '__main__':
    import sys
    if 'dry' in sys.argv:
        st = {}; print(run(st, 0.04, 0)); print('\n'.join(lines(st))); print(json.dumps(st['playbook']['log'], indent=1)[:2500])
