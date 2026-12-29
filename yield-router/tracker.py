#!/usr/bin/env python3
"""Paper-trading tracker for the whole plan (plan.json): lending reserve, hedged stacks, buy ladders, funding-gap hedge,
market mood, reversal stages, watchlist and alerts.

Run once an hour (cron, GitHub Actions, or `--loop`). Each run:
  1. Snapshots live data: funding on Hyperliquid, Lighter, Gate (+ Binance/Bybit via Lighter's feed),
     open interest / volume / premium from Hyperliquid, CoinGecko trending, DexScreener boosted tokens.
  2. Appends it to tracker_data/snapshots.jsonl (the history needed to later test if socials help).
  3. Updates a pretend $1,000 portfolio (no real orders): accrues funding, checks liquidation distance,
     charges modeled costs, and once a week re-picks the top tokens by trailing 7-day spread.
  4. Writes tracker_data/daily.csv and tracker_data/status.md.

No keys, no wallets, no orders. Usage:
  python3 tracker.py            # one update
  python3 tracker.py --loop     # update every hour until stopped
"""
import json, os, sys, time, csv, math, urllib.request, urllib.error, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'tracker_data')
CFG = dict(capital=1000.0, top_k=1, lev=3, short_share=0.5, look_h=168, min_score=0.05,
           liq_cost=0.03, mm=0.05, transfer_usd=1.0, lend_apy=0.06,
           fee={'hl': 0.00015, 'lt': 0.0, 'gate': 0.0002})
UA = {'User-Agent': 'yield-router-tracker/0.1', 'Content-Type': 'application/json', 'accept': 'application/json'}


def http(url, body=None, tries=4):
    for a in range(tries):
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers=UA)
            return json.load(urllib.request.urlopen(req, timeout=30))
        except urllib.error.HTTPError as e:
            if e.code != 429 or a == tries - 1: raise
            time.sleep(5 * (a + 1))


def utc(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc)


def norm(sym):
    """Map venue symbols to one name: kBONK / 1000BONK / BONK -> BONK."""
    for p in ('1000', 'k'):
        if sym.startswith(p) and sym[len(p):].isupper() and len(sym) > len(p) + 1:
            return sym[len(p):]
    return sym


# ---------- live data ----------
def snap_hyperliquid():
    meta, ctx = http('https://api.hyperliquid.xyz/info', {"type": "metaAndAssetCtxs"})
    out = {}
    for a, c in zip(meta['universe'], ctx):
        if a.get('isDelisted'): continue
        px = float(c['markPx'] or 0)
        out[norm(a['name'])] = dict(hl_name=a['name'], funding_h=float(c['funding']), px=px,
                                    oi_usd=float(c['openInterest']) * px, vol24=float(c['dayNtlVlm']),
                                    premium=float(c.get('premium') or 0),
                                    chg24=(px / float(c['prevDayPx']) - 1) if float(c['prevDayPx'] or 0) else 0)
    return out


def snap_lighter_feed():
    """Lighter publishes current rates (per 8h) for itself, Binance, Bybit and Hyperliquid."""
    out = {}
    for x in http('https://mainnet.zklighter.elliot.ai/api/v1/funding-rates')['funding_rates']:
        out.setdefault(norm(x['symbol']), {})[x['exchange']] = x['rate'] / 8   # -> per hour
        out[norm(x['symbol'])]['lt_id'] = x['market_id']
    return out


def snap_gate():
    out = {}
    for c in http('https://api.gateio.ws/api/v4/futures/usdt/contracts'):
        h = (c.get('funding_interval') or 28800) / 3600
        out[norm(c['name'].replace('_USDT', ''))] = dict(gate_name=c['name'], funding_h=float(c['funding_rate']) / h)
    return out


def snap_social():
    trending = {}
    try:
        for i, c in enumerate(http('https://api.coingecko.com/api/v3/search/trending')['coins']):
            trending[c['item']['symbol'].upper()] = i + 1
    except Exception as e:
        print('coingecko:', e, file=sys.stderr)
    boosted = {}
    try:
        boosts = [b for b in http('https://api.dexscreener.com/token-boosts/top/v1') if b.get('chainId') == 'solana']
        addrs = [b['tokenAddress'] for b in boosts][:30]
        if addrs:
            pairs = http('https://api.dexscreener.com/tokens/v1/solana/' + ','.join(addrs))
            sym = {p['baseToken']['address']: p['baseToken']['symbol'].upper() for p in pairs}
            for b in boosts:
                s = sym.get(b['tokenAddress'])
                if s: boosted[s] = boosted.get(s, 0) + (b.get('totalAmount') or 0)
    except Exception as e:
        print('dexscreener:', e, file=sys.stderr)
    return dict(cg_trending=trending, dex_boosted=boosted)


def fred_csv(series):
    import csv as _csv
    url = f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}'
    try:
        txt = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read().decode()
    except Exception:   # some proxies drop urllib's connection to FRED; curl works there
        import subprocess
        txt = subprocess.run(['curl', '-s', '-m', '40', url], capture_output=True, text=True, check=True).stdout
    return [(d, float(v)) for d, v in list(_csv.reader(txt.splitlines()))[1:] if v not in ('.', '')]


# What worked in each phase, 2022-2026 (analog_2022.py, annualized, 1x, before costs)
PLAYBOOK = {
    '1 Bear + Fed hiking': 'Long BTC -13%/yr, short BTC -14%/yr (violent rallies hurt both), single-venue hedge -2%, lending +4%. '
                           'Use: stablecoin lending as the core, plus the cross-exchange gap hedge on 1 token at 3x or less. No directional bets.',
    '2 Bear, Fed paused/cutting': 'Long BTC +9%/yr, short BTC -26%, lending +4%. Use: lending + gap hedge; start small BTC buys only once BTC is back above its 200-day average.',
    '3 Recovery (above 200d, not greedy)': 'Long BTC +60%/yr, long SOL +39%, hedge +7%. Use: long tilt plus the gap hedge. Shorts lost 46-68%/yr.',
    '4 Bull (above 200d, greed)': 'Long SOL +87%/yr, long BTC +48%, hedge +11% (funding is richest). Use: hedge at full size plus long exposure.',
}


def snap_macro():
    out = {}
    try:
        f = http('https://api.alternative.me/fng/?limit=1&format=json')['data'][0]
        out['fear_greed'] = int(f['value']); out['fear_greed_label'] = f['value_classification']
    except Exception as e:
        print('fear&greed:', e, file=sys.stderr)
    try:
        now = int(time.time()) * 1000
        c = http('https://api.hyperliquid.xyz/info', {"type": "candleSnapshot", "req": {"coin": "BTC", "interval": "1d", "startTime": now - 60 * 86400000, "endTime": now}})
        closes = [float(x['c']) for x in c][:-1]
        out['btc'] = closes[-1]; out['btc_ma50'] = sum(closes[-50:]) / len(closes[-50:])
    except Exception as e:
        print('btc trend:', e, file=sys.stderr)
    try:
        now = int(time.time()) * 1000
        c = http('https://api.hyperliquid.xyz/info', {"type": "candleSnapshot", "req": {"coin": "BTC", "interval": "1d", "startTime": now - 400 * 86400000, "endTime": now}})
        closes = [float(x['c']) for x in c][:-1]
        out['btc_ma200'] = sum(closes[-200:]) / 200; out['btc_high365'] = max(float(x['h']) for x in c[-365:])
        fed = fred_csv('DFEDTARU'); cpi = fred_csv('CPIAUCSL')
        out['fed'] = fed[-1][1]; out['fed_6m_ago'] = [v for d, v in fed if d <= (dt.date.today() - dt.timedelta(days=182)).isoformat()][-1]
        yoy = lambda i: (cpi[i][1] / cpi[i - 12][1] - 1) * 100
        out['cpi_yoy'] = yoy(len(cpi) - 1); out['cpi_yoy_6m_ago'] = yoy(len(cpi) - 7)
        f30 = http('https://api.alternative.me/fng/?limit=30&format=json')['data']
        out['fng30'] = sum(int(x['value']) for x in f30) / len(f30)
        bear = out['btc'] < out['btc_ma200']; hiking = out['fed'] > out['fed_6m_ago']
        out['phase'] = ('1 Bear + Fed hiking' if bear and hiking else '2 Bear, Fed paused/cutting' if bear
                        else '3 Recovery (above 200d, not greedy)' if out['fng30'] < 60 else '4 Bull (above 200d, greed)')
    except Exception as e:
        print('phase:', e, file=sys.stderr)
    return out


def snapshot():
    t = int(time.time()) // 3600 * 3600
    hl, lf, gate, social = snap_hyperliquid(), snap_lighter_feed(), snap_gate(), snap_social()
    coins = {}
    for s in set(hl) & set(gate) & set(lf):
        f = lf[s]
        coins[s] = dict(**hl[s], lt_id=f.get('lt_id'), gate_name=gate[s]['gate_name'],
                        f_hl=hl[s]['funding_h'], f_lt=f.get('lighter'), f_gate=gate[s]['funding_h'],
                        f_binance=f.get('binance'), f_bybit=f.get('bybit'),
                        cg_rank=social['cg_trending'].get(s), boosted=social['dex_boosted'].get(s, 0))
    return dict(t=t, coins=coins, social=social, macro=snap_macro(), hl=hl)


# ---------- trailing history for weekly selection (same rules as backtest_rotation.py) ----------
def trailing_scores(snap, look_h):
    end = snap['t']; start = end - look_h * 3600
    ranked = []
    for s, c in snap['coins'].items():
        if c['vol24'] < 1e6 or c.get('lt_id') is None: continue   # skip illiquid
        try:
            g = http(f"https://api.gateio.ws/api/v4/futures/usdt/funding_rate?contract={c['gate_name']}&limit=200&from={start}&to={end}")
            gsum = sum(float(x['r']) for x in g)
            h = http('https://api.hyperliquid.xyz/info', {"type": "fundingHistory", "coin": c['hl_name'], "startTime": start * 1000})
            hsum = sum(float(x['fundingRate']) for x in h if x['time'] // 1000 < end)
            l = http(f"https://mainnet.zklighter.elliot.ai/api/v1/fundings?market_id={c['lt_id']}&resolution=1h&start_timestamp={start}&end_timestamp={end}&count_back={look_h}")
            lsum = sum(float(x['rate']) / 100 * (1 if x['direction'] == 'long' else -1) for x in l.get('fundings', []))
        except Exception as e:
            print(f'history {s}:', e, file=sys.stderr); continue
        yr = 24 * 365 / look_h
        for venue, v in (('hl', hsum), ('lt', lsum)):
            ranked.append(((v - gsum) * yr, s, venue))
        time.sleep(0.2)
    best = {}
    for sc, s, v in sorted(ranked, reverse=True):
        best.setdefault(s, (sc, v))
    return sorted(((sc, s, v) for s, (sc, v) in best.items()), reverse=True)


# ---------- paper portfolio ----------
def load_state():
    p = os.path.join(OUT, 'state.json')
    if os.path.exists(p): return json.load(open(p))
    return dict(equity=CFG['capital'], positions={}, last_t=None, last_select=None, liqs=0, transfers=0,
                switches=0, started=None, log=[])


def update(state, snap):
    t = snap['t']; C = CFG
    if state['last_t'] == t: return state, 'already updated this hour'
    hours = 1 if state['last_t'] is None else min(6, (t - state['last_t']) // 3600)
    note = []
    eq0 = state['equity']
    # 1. accrue funding / lending since last update
    for s, p in list(state['positions'].items()):
        c = snap['coins'].get(s)
        if not c: continue
        short_f = c['f_hl'] if p['venue'] == 'hl' else (c['f_lt'] or 0)
        state['equity'] += p['n'] * (short_f - c['f_gate']) * hours
        # liquidation / margin top-up check on hourly mark price
        move = c['px'] / p['ref'] - 1
        dist_s = C['short_share'] * p['cap'] / p['n'] - C['mm']
        dist_l = (1 - C['short_share']) * p['cap'] / p['n'] - C['mm']
        if move > dist_s or -move > dist_l:
            state['equity'] -= p['n'] * (C['liq_cost'] + C['fee'][p['venue']] + C['fee']['gate'])
            state['liqs'] += 1; p['ref'] = c['px']; note.append(f'{s} leg liquidated (paper)')
        elif move > 0.5 * dist_s or -move > 0.5 * dist_l:
            state['equity'] -= C['transfer_usd']; state['transfers'] += 1; p['ref'] = c['px']; note.append(f'{s} margin moved')
    idle = state['equity'] - sum(p['cap'] for p in state['positions'].values())
    if idle > 0: state['equity'] += idle * C['lend_apy'] / (24 * 365) * hours
    # 2. weekly re-selection
    if state['last_select'] is None or t - state['last_select'] >= 7 * 86400:
        ranked = trailing_scores(snap, C['look_h'])
        want = {s: v for sc, s, v in [r for r in ranked if r[0] >= C['min_score']][:C['top_k']]}
        for s in list(state['positions']):
            p = state['positions'][s]
            if s not in want or want[s] != p['venue']:
                state['equity'] -= p['n'] * (C['fee'][p['venue']] + C['fee']['gate'])
                del state['positions'][s]; state['switches'] += 1; note.append(f'closed {s}')
        for s, v in want.items():
            if s in state['positions']: continue
            cap = state['equity'] / C['top_k']; n = C['lev'] * cap / 2
            state['equity'] -= n * (C['fee'][v] + C['fee']['gate'])
            state['positions'][s] = dict(venue=v, n=n, cap=cap, ref=snap['coins'][s]['px'], opened=t)
            note.append(f'opened {s} (short on {"Hyperliquid" if v == "hl" else "Lighter"}, long on Gate)')
        state['last_select'] = t
        state['ranking'] = [dict(coin=s, venue=v, score_pct=round(sc * 100, 1)) for sc, s, v in ranked[:10]]
    state['last_t'] = t; state['started'] = state['started'] or t
    state['log'] = (state['log'] + [dict(t=t, equity=round(state['equity'], 4), delta=round(state['equity'] - eq0, 4), note=note)])[-24 * 30:]
    return state, '; '.join(note) or 'ok'


def macro_line(m):
    if not m: return 'unavailable'
    parts = []
    if 'fear_greed' in m: parts.append(f"Fear & Greed **{m['fear_greed']}** ({m['fear_greed_label']})")
    if 'btc' in m:
        parts.append(f"BTC ${m['btc']:,.0f} vs 50-day avg ${m['btc_ma50']:,.0f} ({'below: downtrend' if m['btc'] < m['btc_ma50'] else 'above: uptrend'})")
    parts.append('In extreme fear the hedge still worked historically (gap +8.8%/yr), but more coins had negative funding.')
    lines = ['. '.join(parts)]
    if 'phase' in m:
        lines += ['', f"**Phase: {m['phase']}.** {PLAYBOOK[m['phase']]}", '',
                  '2022 turning-point checklist (in 2022-23 these came in roughly this order before the recovery):', '',
                  '| Signal | 2022-23 | Now |', '|---|---|---|',
                  f"| Inflation peaks and starts falling | CPI peaked Jun 2022 (9.0%) | CPI {m['cpi_yoy']:.1f}%, {m['cpi_yoy'] - m['cpi_yoy_6m_ago']:+.1f} pts vs 6 months ago {'✅' if m['cpi_yoy'] < m['cpi_yoy_6m_ago'] - 0.3 else '❌'} |",
                  f"| Capitulation: extreme fear | F&G hit 6 (Jun 2022) | F&G 30-day avg {m['fng30']:.0f} {'✅' if m['fng30'] < 15 else '❌'} |",
                  f"| Deep drawdown | BTC -73% from high at the Nov 2022 bottom | BTC {m['btc'] / m['btc_high365'] - 1:+.0%} from 12-month high {'✅' if m['btc'] / m['btc_high365'] - 1 < -0.6 else '❌'} |",
                  f"| BTC back above its 200-day average | Jan 13 2023 | ${m['btc']:,.0f} vs ${m['btc_ma200']:,.0f} {'✅' if m['btc'] > m['btc_ma200'] else '❌'} |",
                  f"| Fed stops hiking | Last hike Jul 2023 (6 months after the turn) | Fed {m['fed']:.2f}%, {m['fed'] - m['fed_6m_ago']:+.2f} in 6 months {'✅' if m['fed'] <= m['fed_6m_ago'] else '❌'} |",
                  '', 'One past cycle is a guide, not a forecast. The 2026 hikes are far smaller than 2022 (+0.25 vs +4.25 points).']
    return '\n'.join(lines)


def bottom_watch():
    """Daily: recompute the bottom signals (bottom_signals.py) and describe the 3-stage buying plan."""
    f = os.path.join(OUT, 'bottom_now.json')
    def age(path):   # stored timestamp, not file mtime (a git checkout resets mtimes)
        try: return time.time() - json.load(open(path)).get('computed', 0)
        except Exception: return 1e9
    if age(f) > 20 * 3600:
        try:
            import io, contextlib, bottom_signals
            with contextlib.redirect_stdout(io.StringIO()): bottom_signals.main()
        except Exception as e:
            print('bottom watch:', e, file=sys.stderr)
    if not os.path.exists(f): return ['unavailable']
    b = json.load(open(f)); s, r = b['signals'], b['readings']
    cap = s['MVRV < 1'] or s['Funding capitulation (< -5%/yr)']
    tick = lambda x: '✅' if x else '❌'
    return [f"Data as of {b['date']}. BTC ${b['price']:,.0f}, {r['drawdown']*100:.0f}% from its all-time high. "
            f"Backtest (2018, 2020, 2022): this plan paid 22-73% above the exact bottom and turned $1k into $4.5-4.9k two years after it.", '',
            '| Stage (1/3 each) | Trigger | Now |', '|---|---|---|',
            f"| 1 Capitulation | MVRV < 1 or funding < -5%/yr (funding fired 10 days before the 2022 bottom; MVRV 5 months early) | MVRV {r['mvrv']:.2f}, funding {r['fund30']:+.1f}%/yr {tick(cap)} |",
            f"| 2 Inflation clearly falling | CPI down >1 pt over 6 months (fired 1-65 days after each bottom) | CPI {r['cpi']:.1f}% {tick(s['Inflation falling (CPI 6m chg < -1)'])} |",
            f"| 3 Trend turns | BTC back above its 200-day average after 30+ days below | ${b['price']:,.0f} vs ${r['ma200d']:,.0f} {tick(b['price'] > r['ma200d'])} |",
            '', f"Other context: below the 200-week average (${r['ma200w']:,.0f}) {tick(s['Below 200-week avg'])} - rare, but in 2022 it fired 5 months early.",
            'Long-term buys only; this is a plan to test on paper, not a prediction.']


def write_outputs(state, snap):
    os.makedirs(OUT, exist_ok=True)
    json.dump(state, open(os.path.join(OUT, 'state.json'), 'w'), indent=1)
    keep = ('px', 'oi_usd', 'vol24', 'premium', 'chg24', 'f_hl', 'f_lt', 'f_gate', 'f_binance', 'f_bybit', 'cg_rank', 'boosted')
    compact = dict(t=snap['t'], coins={s: [None if c[k] is None else round(c[k], 9 if k.startswith('f_') or k == 'premium' else 4) for k in keep]
                                        for s, c in snap['coins'].items()}, fields=keep, macro=snap.get('macro'))
    with open(os.path.join(OUT, 'snapshots.jsonl'), 'a') as f:
        f.write(json.dumps(compact, separators=(',', ':')) + '\n')
    # daily rollup
    import plan_engine
    plan = plan_engine.load_plan()
    days = {}
    for t, total, *_ in (state.get('plan') or {}).get('hist', []):
        days[utc(t).strftime('%Y-%m-%d')] = total
    with open(os.path.join(OUT, 'daily.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['date_utc', 'plan_total_end', 'pnl_day'])
        prev = (plan.get('capital_total') or sum(c.get('capital', plan['capital_per_coin']) for c in plan['coins'].values())) + plan.get('gap_hedge_capital', 0)
        for d in sorted(days):
            w.writerow([d, round(days[d], 2), round(days[d] - prev, 2)]); prev = days[d]
    # human summary
    run_days = max(1e-9, (state['last_t'] - state['started']) / 86400)
    hot = sorted(((c['f_hl'] - c['f_gate']) * 24 * 365 * 100, s, c) for s, c in snap['coins'].items() if c['vol24'] > 1e6)[::-1][:8]
    lines = [f"# Paper plan tracker (no real money)", '',
             f"Updated {utc(state['last_t']):%Y-%m-%d %H:00} UTC. Settings: plan.json.", '',
             '## CYCLE MEMORY: today vs earlier cycles (owner 12-10: prepare for the bull market)', '',
             *__import__('cycle_memory').lines(), '',
             '## EVERY BOOK, EVERY DAY: which make money every day (owner 12-10: highest profit every single day)', '',
             *__import__('book_ledger').status_lines(), '',
             '## LONG-TERM: coin books', '',
             *plan_engine.lines(state, snap), '',
             '## LONG-TERM: SOL daily allocator (paper, next to the live SOL book)', '',
             *__import__('allocator_book').lines(state, (state['plan'].get('_view') or {}).get('vals', {}).get('SOL')), '',
             '## LONG-TERM: trend book, long and short (owner 12-23; paper)', '',
             *__import__('trend_book').lines(state), '',
             '## Lab books (every tested strategy, $1,000 each, paper)', '', *__import__('labs').lines(state), '',
             '### Funding income (small Hyperliquid coins)', '', *__import__('carry2_book').lines(state), '',
             '### All in one: every tested strategy on the same $1,000', '', *__import__('combo_book').lines(), '', 'Careful version (half the pair money):', *__import__('combo_book').lines('all in one, careful'), '', 'Three parts (careful version plus strong against weak stocks):', *__import__('combo_book').lines('all in one, three parts'), '', 'Five parts (three parts plus a small share of the slow market trend and of the crowd rule, same risk):', *__import__('combo_book').lines('all in one, five parts'), '',
             '### Temperature markets (Polymarket, real offers, once a day at 12:00 UTC)', '', *__import__('weather_book').lines(), '', 'Patient version (waiting bids, filled only by real trades):', *__import__('weather_patient').lines(), '', 'All prices (waiting bids 2c under the corrected price):', *__import__('weather_patient').lines('temperature markets, all prices'), '', 'Busy (waiting bids, only steps with 80 trades or more before 12:00 UTC):', *__import__('weather_patient').lines('temperature markets, busy'), '',
             '### Chip-stock pairs (live trader, right after every full hour)', '', *__import__('chip_pairs').lines('chip pairs'), '', *__import__('chip_pairs').lines('chip pairs, double size'), '', *__import__('chip_pairs').lines('chip pairs, calm bigger'), '', *__import__('chip_pairs').lines('cloud pairs'), '', *__import__('chip_pairs').lines('asia pairs'), '', *__import__('auto_pairs').lines('auto pairs'), '', *__import__('auto_pairs').lines('auto pairs, random twin'), '', *__import__('auto_pairs').lines('auto pairs, no loners'), '', *__import__('auto_pairs').lines('auto pairs, calm bigger'), '',
             '## LONG-TERM: strategy books, forward test (owner 12-10: bull-market preparation rules measured live; paper)', '',
             *__import__('playbook_book').lines(state), '',
             '## LONG-TERM: narrative coins to watch (like NEET)', '',
             *__import__('narrative_screen').lines(), '',
             '## LONG-TERM: operator (farms fees where the attention is, trades support/resistance zones, lends only parked profit; paper)', '',
             *__import__('longterm_operator').lines(state), '',
             '## LONG-TERM: carry book ($1/day target without price risk: best hedged pool or lending, paper)', '',
             *__import__('carry_book').lines(state), '',
             '## LONG-TERM: wallet ($1,000 spread daily across the avenues that are working; paper)', '',
             *__import__('wallet_book').lines(state), '',
             '## LONG-TERM: carry experiments ($1,000 paper each: riskier ways to earn pool fees)', '',
             *__import__('carry_variants').lines(state), '',
             '## LONG-TERM: attention LP (pool fees on trending assets, paper)', '',
             *__import__('attention_lp').lines(state), '',
             '## SHORT-TERM: runner book (paper): trending legit coins with organic buying; profits banked and fed to the long-term books', '',
             *__import__('flow_book').lines(state), '',
             '## SHORT-TERM: bad-news shorts (paper, measuring)', '',
             *__import__('news_short').lines(state), '',
             '## SHORT-TERM: pump-short sleeve (paper): short meme perps after a pump starts to fade', '',
             *__import__('pump_short').lines(state), '',
             '## Trend finder: runner post-mortem (daily self-check of the sources)', '',
             *['    ' + l for l in __import__('runner_postmortem').report().splitlines()[:14]], '',
             '## Market mood', '',
             macro_line(snap.get('macro') or {}), '',
             '## Bottom watch: 3-stage long-term buying plan', '',
             *bottom_watch(), '',
             '## Support map', '',
             *plan_engine.support_lines(), '',
             '## Watchlist', '',
             *plan_engine.watch_lines(), '',
             '## Funding-gap hedge', '',
             ("Off (plan.json gap_hedge_capital = 0); the equity below is left over from before the 12-01 restart. " if CFG['capital'] < 1 else
              f"**Equity ${state['equity']:.2f}** (start ${CFG['capital']:.0f}), "
              + (f"avg **${(state['equity'] - CFG['capital']) / run_days:+.2f}/day**. " if run_days >= 1 else "avg $/day shown after the first full day. "))
             + f"Liquidations {state['liqs']}, margin moves {state['transfers']}, switches {state['switches']}.", '',
             '### Positions', '', '| Token | Short on | Notional/leg | Opened |', '|---|---|---|---|']
    for s, p in state['positions'].items():
        lines.append(f"| {s} | {'Hyperliquid' if p['venue'] == 'hl' else 'Lighter'} | ${p['n']:.0f} | {utc(p['opened']):%m-%d %H:00} |")
    lines += ['', '### Right now: biggest Hyperliquid-vs-Gate gaps (annualized)', '',
              '| Token | Gap | Lighter | Binance | Bybit | OI | 24h chg | CoinGecko trending | DexScreener boost |',
              '|---|---|---|---|---|---|---|---|---|']
    for g, s, c in hot:
        a = lambda x: f"{x * 24 * 365 * 100:+.0f}%" if x is not None else '-'
        lines.append(f"| {s} | {g:+.0f}% | {a(c['f_lt'])} | {a(c['f_binance'])} | {a(c['f_bybit'])} | ${c['oi_usd'] / 1e6:.0f}M | {c['chg24'] * 100:+.1f}% | {c['cg_rank'] or '-'} | {c['boosted'] or '-'} |")
    open(os.path.join(OUT, 'status.md'), 'w').write('\n'.join(lines) + '\n')


TRADER_DOWN_H = 4     # 12-18: the live trader sat stopped 12-15 05:51 -> 12-18 11:04 (78h) and nobody was told


def trader_heartbeat(state, plan, plan_engine, now=None):
    """The live trader (live_paper.py) updates live/op_attention.json every 5 minutes and the session commits it about
    hourly. When the committed copy is older than TRADER_DOWN_H, the trader or its session has stopped: alert once per
    outage (kind 'trader_down') so the owner can open the session, which relaunches it. Returns a note for the run log."""
    now = now or time.time()
    try: last = json.load(open(os.path.join(HERE, 'live', 'op_attention.json'))).get('last_t') or 0
    except Exception: return ''
    hb = state.setdefault('trader_heartbeat', {})
    age_h = (now - last) / 3600
    if age_h < TRADER_DOWN_H:
        if hb.get('down_since'): hb.clear(); return '; live trader running again'
        return ''
    if hb.get('down_since') == last: return ''
    hb['down_since'] = last
    plan_engine.alert(plan, 'trader_down', f"[live trader] no update for {age_h:.0f}h (last {time.strftime('%m-%d %H:%M', time.gmtime(last))} UTC): "
                      'the short-term trader and the 5-min farms are stopped. Open the Claude session to relaunch it.', [])
    return f'; live trader silent {age_h:.0f}h (alerted)'


def once():
    import plan_engine
    plan = plan_engine.load_plan()
    CFG['capital'] = plan.get('gap_hedge_capital', 0) or 1e-9
    snap = snapshot()
    bottom_watch()   # refresh daily signals before the plan reads them
    state = load_state()
    prev_pos = set(state.get('positions', {}))
    if plan.get('gap_hedge_capital'):
        state, msg = update(state, snap)
    else:                                   # funding-gap hedge switched off (real size): close it out once, then skip it
        msg = ''
        if state.get('positions'):
            state.setdefault('gap_archive', dict(closed=snap['t'], equity=state.get('equity'), positions=list(state['positions'])))
            state['positions'] = {}; msg = 'funding-gap hedge closed (off at real size)'
        state['last_t'] = snap['t']
    if set(state['positions']) != prev_pos and prev_pos:
        plan_engine.alert(plan, 'gap_switch', f"[plan] Funding-gap hedge now on: {', '.join(state['positions']) or 'nothing (lending)'}", [])
    msg += ''.join('; ' + n for n in plan_engine.run(state, snap, state['equity']))
    msg += trader_heartbeat(state, plan, plan_engine)
    try:
        import flow_book
        msg += ''.join('; ' + n for n in flow_book.run(state, plan_engine.lending_rate()['apy'], lambda k, m: plan_engine.alert(plan, k, m, [])))
    except Exception as e:
        print('flow book:', e, file=sys.stderr)
    try:
        import runner_postmortem          # once a day: which sources found the coins that ran, learn weights + missed words
        msg += ''.join('; ' + n for n in runner_postmortem.run())
    except Exception as e:
        print('runner post-mortem:', e, file=sys.stderr)
    try:
        import cycle_memory             # owner 12-10: compare today with earlier cycles (bull-market preparation), remember every day's trends
        msg += ''.join('; ' + n for n in cycle_memory.run())
    except Exception as e:
        print('cycle memory:', e, file=sys.stderr)
    try:
        import allocator_book           # SOL: daily allocator (live mix, hedge off in confirmed uptrends), compared with the live SOL book
        msg += ''.join('; ' + n for n in allocator_book.run(state, snap.get('hl', {}), plan_engine.lending_rate()['apy'], len(state['plan'].get('fired') or {})))
    except Exception as e:
        print('allocator:', e, file=sys.stderr)
    try:
        import trend_book               # owner 12-23: long/short 3-6 week trend of legitimate coins (paper research book)
        msg += ''.join('; ' + n for n in trend_book.run(state))
    except Exception as e:
        print('trend book:', e, file=sys.stderr)
    try:
        import carry2_book              # 12-28: funding income on small Hyperliquid coins, $1,000 paper test
        msg += ''.join('; ' + n for n in carry2_book.run(state))
    except Exception as e:
        print('funding income:', e, file=sys.stderr)
    try:
        import house_book               # 12-28: Hyperliquid's own vault and the hedged JLP pool, $1,000 paper each (shown with the lab books)
        msg += ''.join('; ' + n for n in house_book.run(state))
    except Exception as e:
        print('house books:', e, file=sys.stderr)
    try:
        import labs                     # owner 12-28: every tested strategy as its own $1,000 paper book
        msg += ''.join('; ' + n for n in labs.run(state))
    except Exception as e:
        print('labs:', e, file=sys.stderr)
    try:
        import playbook_book            # owner 12-10: the backtested bull-preparation rules (cycle + trend, trend 1.5x) run forward on BTC and SOL
        msg += ''.join('; ' + n for n in playbook_book.run(state, plan_engine.lending_rate()['apy'], len(state['plan'].get('fired') or {})))
    except Exception as e:
        print('playbook book:', e, file=sys.stderr)
    try:
        import narrative_screen          # once a day: coins like NEET (long-running narratives) to watch
        W = json.load(open(narrative_screen.OUT)) if os.path.exists(narrative_screen.OUT) else {}
        if time.time() - W.get('t', 0) > 20 * 3600:
            keep, _ = narrative_screen.run(); msg += f"; [narrative watch] {len(keep)} coins: " + ', '.join(str(r['sym']) for r in keep[:8])
    except Exception as e:
        print('narrative screen:', e, file=sys.stderr)
    try:
        import attention_lp             # earn pool fees on a trending asset (first: ANT, tokenized Anthropic stock)
        msg += ''.join('; ' + n for n in attention_lp.run(state, plan_engine.lending_rate()['apy']))
    except Exception as e:
        print('attention lp:', e, file=sys.stderr)
    try:
        import carry_book               # owner 12-02: at least $1/day on the long-term side without losing: hedged pool fees
        msg += ''.join('; ' + n for n in carry_book.run(state, plan_engine.lending_rate()['apy']))
    except Exception as e:
        print('carry book:', e, file=sys.stderr)
    try:
        import longterm_operator        # owner 12-02: flexible long-term operator, re-decides every hour
        msg += ''.join('; ' + n for n in longterm_operator.run(state, plan_engine.lending_rate()['apy']))
    except Exception as e:
        print('operator:', e, file=sys.stderr)
    try:
        import carry_variants           # owner 12-02: paper, so take risk to find what works
        msg += ''.join('; ' + n for n in carry_variants.run(state, plan_engine.lending_rate()['apy']))
    except Exception as e:
        print('carry variants:', e, file=sys.stderr)
    try:
        import wallet_book              # owner 12-08: one $1,000 wallet spread daily across the avenues that are working
        msg += ''.join('; ' + n for n in wallet_book.run(state, plan_engine.lending_rate()['apy']))
    except Exception as e:
        print('wallet:', e, file=sys.stderr)
    try:
        import decisions                # owner 12-02: note the most profitable decisions every day (tracker_data/decision_journal.md)
        decisions.write(st=state)
    except Exception as e:
        print('decision journal:', e, file=sys.stderr)
    try:
        import news_short               # paper: short perps on corroborated bad news (measuring before real use)
        msg += ''.join('; ' + n for n in news_short.run(state, state.get('last_topics') or []))
    except Exception as e:
        print('news short:', e, file=sys.stderr)
    try:
        import pump_short
        msg += ''.join('; ' + n for n in pump_short.run(state, snap.get('hl', {})))
    except Exception as e:
        print('pump short:', e, file=sys.stderr)
    try:
        import book_ledger              # owner 12-10: every book's value every hour since 11-30 -> which books make money every day
        book_ledger.append(state); book_ledger.write()
    except Exception as e:
        print('book ledger:', e, file=sys.stderr)
    write_outputs(state, snap)
    print(f"{utc(snap['t']):%Y-%m-%d %H:00} plan ${state['plan']['_view']['total']:.2f}  {msg}")


if __name__ == '__main__':
    if '--loop' in sys.argv:
        while True:
            try: once()
            except Exception as e: print('update failed:', e, file=sys.stderr)
            time.sleep(3600 - time.time() % 3600 + 30)
    else:
        once()
