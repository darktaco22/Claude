"""Cycle memory (owner 12-10): "The whole reason for watching trends is to compare them to past data and trends of previous
bull markets. The strategy is not a bear market strategy, it is preparation for the bull market... The trends being watched
need to be logged and remembered, any matches to similar conditions of previous bear markets need to be highlighted and
treated accordingly to our strategy."

Every day this module
  1. fingerprints the market with only what was known that day (BTC drawdown from its high, price vs the 200-day and
     200-week averages, MVRV, 30-day Fear & Greed, 30/90-day returns, stablecoin supply growth, public attention
     (Wikipedia 'Bitcoin' views vs their past year), perp funding, days since the last halving);
  2. finds the most similar days of EARLIER cycles (2014-2025, nothing from the last 365 days) and shows what BTC and SOL did
     next (30 / 90 / 180 / 365 days, worst drop in the next 90 days) and where that day sat in its cycle (days after the
     top / before or after the bottom, found from the price history itself);
  3. names today's phase (capitulation / bear / correction / recovery / bull / euphoria) and the playbook for it (PLAYBOOK:
     accumulate and protect in the bear so there is more to compound in the bull; scale up as the bull is confirmed);
  4. remembers: one row per day in tracker_data/cycle_days.jsonl (fingerprint, phase, analogs) and one row per topic per day
     in tracker_data/trend_memory.jsonl (score, hours seen, sources, narrative family, market phase that day), never
     deleted, so today's trends can later be compared with what trended in earlier phases.
Writes tracker_data/cycle_report.md (shown in status.md). Paper research only.
Run: python3 cycle_memory.py          (report for today)
     python3 cycle_memory.py backtest (how well 'nearest past days' predicted the next 90/180 days, no look-ahead)
"""
import json, os, sys, time, math, statistics, collections
import bottom_signals as BS

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'tracker_data')
DAYS_LOG = os.path.join(OUT, 'cycle_days.jsonl'); TREND_LOG = os.path.join(OUT, 'trend_memory.jsonl')
REPORT = os.path.join(OUT, 'cycle_report.md')
HALVINGS = [BS.day_of(x) for x in ('2012-11-28', '2016-07-09', '2020-05-11', '2024-04-20')]
# feature: weight (cycle position and valuation weigh most: they separate a late-bear low from a mid-bull dip)
W = dict(dd=2.0, p200d=1.5, p200w=1.5, mvrv=2.0, fng30=1.0, r30=0.5, r90=1.0, st90=0.75, att=0.75, fund30=0.5, cyc=2.0)
LABEL = dict(dd='drop from the high', p200d='vs 200-day avg', p200w='vs 200-week avg', mvrv='MVRV', fng30='fear & greed (30d)',
             r30='30-day return', r90='90-day return', st90='stablecoin supply 90d', att='attention vs past year', fund30='funding %/yr',
             cyc='days since halving')
PLAYBOOK = {
    'capitulation': ("ACCUMULATE + PROTECT", "Late-bear lows: the cheapest prices of a cycle come with the most fear. Keep every day "
                     "positive and bank profits in USDC (the war chest); buy core coins only at support levels and in stages; keep "
                     "hedges; no leverage. Target 0.10% of the whole book a day ($1+), positive every day, never give back gains."),
    'bear': ("DEFEND + BUILD THE WAR CHEST", "Price under its 200-day average: hedge, lend, farm fees hedged, small short-term "
             "sizes, take profit fast and bank it. Watch for capitulation signs to start staged buys."),
    'correction': ("STAY HEDGED, WAIT", "A pullback that is not yet a bear: keep positions small and hedged until price is back "
                   "over its 200-day average or falls into bear territory."),
    'recovery': ("SCALE IN", "Price back over its 200-day average after a long bear: release hedges in stages, move banked "
                 "profit into core spot while price is over BOTH its 50- and 200-day averages, up to 1.5x only in this phase (BTC "
                 "2-year windows: median $2,511 from $1,000, worst $1,043, beat the live plan 29/32), short-term sizes 1.5x. "
                 "Target 0.40% of the whole book a day (history: BTC +0.33-0.49%, SOL +0.22-0.36%)."),
    'bull': ("COMPOUND", "Confirmed bull (over a rising 200-day average, near the high): core spot 1x while over the 50/200-day "
             "averages, NO leverage (1.5x in this phase lost: it includes the topping months, BTC only +0.02%/day, alts fell near "
             "BTC's high), hedges and carry earn funding (~16%/yr), LP fees ~1.4x the usual volume, meme sizes 2x on "
             "trend-linked coins. Target 0.50% of the whole book a day."),
    'euphoria': ("HARVEST", "Extreme greed / MVRV over 3: the best days of the cycle (SOL +1.7-2.1%/day, funding 35-40%/yr, "
                 "volume 2.6x) - stay in while price holds its 50-day average, take profit in stages, bank to USDC for the next "
                 "cycle on the first close under it. Target 1% of the whole book a day."),
}

# Daily targets (owner 12-10: "They should be higher"): a share of the WHOLE real book (long-term + short-term) per day, so the
# dollar target grows with the war chest. From history (RESEARCH 12-10 'strategy book'): whole-history runs with weekly deposits
# earned per day, geometric, in recovery BTC +0.33% (+0.49% at 1.5x) / SOL +0.22-0.36%, bull SOL +0.26-0.28%, euphoria
# BTC +0.59% / SOL +1.7-2.1%, capitulation BTC +0.20%; Hyperliquid funding paid to shorts (our hedges, carry) ~16%/yr on
# BTC/SOL in recovery and bull, 35-40% in euphoria, ~0 in bears; SOL trading volume (LP fees) vs its own 1-year median x0.5 in
# capitulation, x0.9 recovery, x1.4 bull, x2.6 euphoria. Bull and euphoria add the short-term trader's 2x meme sizes on top.
TARGET_PCT = {'capitulation': 0.001, 'bear': 0.0005, 'correction': 0.0005, 'recovery': 0.004, 'bull': 0.005, 'euphoria': 0.01}
TARGET_MIN = 1.0                 # never below $1/day (owner 12-02: at least $1/day without losing)
WEEKLY_DEPOSITS = 0.0            # owner 12-11 stopped the short-term $750 a week, 12-14 the long-term $750 too (was 1500)


def book_now():
    """The real book today: long-term coin books (last status.md total) + the short-term trader (live state or its backup)."""
    import re, gzip
    lt = st = None
    try:
        for l in open(os.path.join(OUT, 'status.md')):
            m = re.search(r'\*\*Total \$([\d,]+\.?\d*)\*\*', l)
            if m: lt = float(m.group(1).replace(',', '')); break
    except Exception: pass
    for f, op in ((os.path.join(HERE, 'live', 'live_paper.json'), open), (os.path.join(HERE, 'live', 'backup', 'live_paper.json.gz'), gzip.open)):
        try:
            S = json.load(op(f, 'rt'))
            st = S['working'] + S['banked'] + sum(p['usd'] * (1 + p.get('last_ret', 0)) for p in S['positions'].values()); break
        except Exception: continue
    return lt, st


# What each phase paid in the past (measured 12-10 from our stored data: strategy_book.war_chest geometric per-day returns,
# data/micro Hyperliquid daily funding of 57 perps since 2023-05, Coinbase daily $ volume vs its own trailing 1-year median).
PHASE_PAID = [  # phase, BTC/day, SOL/day, funding paid to shorts BTC / SOL / alt median per year, SOL volume vs normal
    ('capitulation', '+0.20%', '-0.04%..+0.08%', '+3% / -3% / +3%', 'x0.49'),
    ('bear', '-0.15% unhedged, 0 hedged', '-0.16% unhedged, +0.02% hedged', '+4% / -4% / -4%', 'x0.63'),
    ('recovery', '+0.33% (1.5x: +0.49%)', '+0.22..0.36%', '+17% / +20% / +14%', 'x0.86'),
    ('bull', '+0.02%', '+0.26..0.28%', '+17% / +16% / +14% (WIF, TAO, POPCAT 100-200%)', 'x1.42'),
    ('euphoria', '+0.59%', '+1.7..2.1%', '+35% / +40% / +41%', 'x2.63'),
]


def paid_lines():
    return ['What each phase paid before (whole-history runs with weekly deposits; funding = what our hedges and carry earn):', '',
            '| Phase | BTC per day | SOL per day | Funding to shorts BTC / SOL / alts per year | SOL trading vs normal (LP fees) |',
            '|---|---|---|---|---|'] + [f"| {' | '.join(r)} |" for r in PHASE_PAID]


def target_lines(phase_now):
    lt, st = book_now(); book = (lt or 0) + (st or 0)
    if book <= 0: return []
    dep = WEEKLY_DEPOSITS > 0
    L = [f"**Daily targets by phase** (share of the whole real book: long-term ${lt or 0:,.0f} + short-term ${st or 0:,.0f} = "
         f"${book:,.0f}; " + (f"the war chest grows ${WEEKLY_DEPOSITS:,.0f}/week from deposits before any profit):" if dep else
                              "no weekly deposits since 12-14 (owner), so the war chest grows only from profit):"), '',
         '| Phase | Per day | Today |' + (' In 3 months | In 6 months |' if dep else ''), '|---|---|---|' + ('---|---|' if dep else '')]
    for ph in ('capitulation', 'bear', 'correction', 'recovery', 'bull', 'euphoria'):
        p = TARGET_PCT[ph]; cell = lambda b: f"${max(TARGET_MIN, b * p):,.0f}"
        mark = ' **(now)**' if ph == phase_now else ''
        L.append(f"| {ph}{mark} | {p * 100:.2f}% | {cell(book)} |" + (f" {cell(book + 13 * WEEKLY_DEPOSITS)} | {cell(book + 26 * WEEKLY_DEPOSITS)} |" if dep else ''))
    L += ['', "Past capitulations turned into a lasting recovery 30-239 days after they began (2015, 2018, 2020, 2022); this "
              "one began ~2026-11-11. Targets are averages to steer by, not promises: single days swing several percent."]
    return L


def _sma(xs, n): return BS.sma(xs, n)


def load():
    """Daily series (by day number) of everything the fingerprint needs. Cached sources (data/macro)."""
    days, px, mvrv, hr, fng, st, fund, cpi, fed, m2 = BS.load()
    P, sig = BS.build(days, px, mvrv, hr, fng, st, fund, cpi, fed, m2)
    try:
        sol_raw = BS.coinmetrics('sol', 'PriceUSD', start='2020-05-01')['PriceUSD']
        sol = {d: v for d, v in BS.ffill(sol_raw, range(min(sol_raw), max(sol_raw) + 1)).items() if v}
    except Exception: sol = {}
    try:
        import longterm_allocator as LA
        att = LA.wiki('Bitcoin')
    except Exception: att = {}
    st_d = BS.ffill(st, days)
    return dict(days=days, P=P, px=px, sig=sig, fng=fng, st=st_d, sol=sol, att=att)


def fingerprint(M, i):
    """Features of day index i, from data known that day (None where a source did not exist yet)."""
    days, P, sig = M['days'], M['P'], M['sig']; d = days[i]; s = sig[d]; f = {}
    f['dd'] = s['drawdown']
    f['p200d'] = P[i] / s['ma200d'] - 1 if s.get('ma200d') else None
    f['p200w'] = P[i] / s['ma200w'] - 1 if s.get('ma200w') else None
    f['mvrv'] = math.log(s['mvrv']) if s.get('mvrv') else None
    f['fng30'] = s.get('fng30')
    f['r30'] = P[i] / P[i - 30] - 1 if i >= 30 else None
    f['r90'] = P[i] / P[i - 90] - 1 if i >= 90 else None
    a, b = M['st'].get(d), M['st'].get(d - 90)
    f['st90'] = a / b - 1 if a and b and b > 1e9 else None
    att = M['att']
    if att and d - 1 in att:
        now30 = [att[x] for x in range(d - 30, d) if x in att]; yr = [att[x] for x in range(d - 365, d) if x in att]
        f['att'] = math.log(statistics.mean(now30) / statistics.median(yr)) if len(now30) > 20 and len(yr) > 300 else None
    else: f['att'] = None
    f['fund30'] = s.get('fund30')
    hv = [h for h in HALVINGS if h <= d]
    f['cyc'] = (d - hv[-1]) if hv else None
    return f


def scales(M, F):
    """Each feature's spread over history (std), so distances weigh features evenly before W."""
    out = {}
    for k in W:
        xs = [f[k] for f in F if f.get(k) is not None]
        out[k] = statistics.pstdev(xs) if len(xs) > 100 else 1.0
    return out


def distance(a, b, sc):
    num = den = 0.0; n = 0
    for k, w in W.items():
        if a.get(k) is None or b.get(k) is None: continue
        z = (a[k] - b[k]) / (sc[k] or 1.0); num += w * z * z; den += w; n += 1
    return math.sqrt(num / den) if n >= 6 and den else None


def cycle_marks(M):
    """Tops (an all-time high followed by a 50%+ fall before the next high) and bottoms (the low between a top and the next
    all-time high), from the price history itself."""
    days, P = M['days'], M['P']; tops, bottoms = [], []
    ath_i = 0; low_i = None
    for i in range(1, len(days)):
        if P[i] > P[ath_i]:
            if low_i is not None and P[low_i] <= 0.5 * P[ath_i]: tops.append(ath_i); bottoms.append(low_i)
            ath_i = i; low_i = None
        elif low_i is None or P[i] < P[low_i]: low_i = i
    if low_i is not None and P[low_i] <= 0.5 * P[ath_i]: tops.append(ath_i); bottoms.append(low_i)   # the current bear: low so far
    return [days[i] for i in tops], [days[i] for i in bottoms]


def where_in_cycle(d, tops, bottoms, last_day):
    """'bear: 345 days after the 2014-01-06 top, 28 days before the 2015-01-14 bottom' style label (hindsight, for analogs).
    tops[k] pairs with bottoms[k] (the low of that top's bear market)."""
    for k, t in enumerate(tops):
        b = bottoms[k]; t_next = tops[k + 1] if k + 1 < len(tops) else None
        if t <= d <= b:
            return (f"bear: {d - t} days after the {BS.date(t)} top, {b - d} days before the {BS.date(b)} bottom" if b <= last_day - 30
                    else f"bear: {d - t} days after the {BS.date(t)} top (bottom not known yet)")
        if b < d and (t_next is None or d < t_next):
            return f"after the low: {d - b} days after the {BS.date(b)} bottom" + (f", {t_next - d} days before the {BS.date(t_next)} top" if t_next else '')
    return 'before the first marked top'


def phase(f, ma_rising):
    """Today's phase from today's data only (no hindsight)."""
    dd, p2, mv, fg = f.get('dd') or 0, f.get('p200d'), f.get('mvrv'), f.get('fng30')
    if p2 is None: return 'unknown'
    if (mv is not None and mv > math.log(3)) or (fg is not None and fg > 75 and p2 > 0.3): return 'euphoria'
    if p2 > 0: return 'bull' if ma_rising and dd > -0.3 else 'recovery'
    if dd < -0.4 and ((mv is not None and mv < 0) or (fg is not None and fg < 20)): return 'capitulation'
    return 'bear' if dd < -0.2 else 'correction'


def analogs(M, i, F, sc, k=6, gap=365, spread=90):
    """Most similar days of earlier cycles: best day per episode (days within `spread` of a better match are skipped)."""
    days = M['days']; d = days[i]; cand = []
    for j in range(len(days)):
        if days[j] > d - gap: break
        x = distance(F[i], F[j], sc)
        if x is not None: cand.append((x, j))
    cand.sort(); out = []
    for x, j in cand:
        if any(abs(days[j] - days[o[1]]) < spread for o in out): continue
        out.append((x, j))
        if len(out) >= k: break
    return out


def forward(M, j):
    days, P, sol = M['days'], M['P'], M['sol']; d = days[j]; r = {}
    for h in (30, 90, 180, 365):
        if j + h < len(days): r[f'btc_{h}'] = P[j + h] / P[j] - 1
        if d in sol and d + h in sol: r[f'sol_{h}'] = sol[d + h] / sol[d] - 1
    if j + 90 < len(days): r['btc_low90'] = min(P[j:j + 91]) / P[j] - 1
    return r


def build_all(M):
    F = [fingerprint(M, i) for i in range(len(M['days']))]
    return F, scales(M, F)


def today(M=None, write=True):
    M = M or load(); F, sc = build_all(M); days, P = M['days'], M['P']; i = len(days) - 1; d = days[i]
    ma = M['sig'][d].get('ma200d'); ma30 = M['sig'][days[i - 30]].get('ma200d')
    ph = phase(F[i], bool(ma and ma30 and ma > ma30))
    tops, bottoms = cycle_marks(M)
    A = []
    for x, j in analogs(M, i, F, sc):
        A.append(dict(day=BS.date(days[j]), dist=round(x, 2), where=where_in_cycle(days[j], tops, bottoms, d), phase=phase(F[j], bool(
            M['sig'][days[j]].get('ma200d') and M['sig'][days[j - 30]].get('ma200d') and M['sig'][days[j]]['ma200d'] > M['sig'][days[j - 30]]['ma200d'])),
            fwd={k: round(v, 3) for k, v in forward(M, j).items()}, btc=round(P[j])))
    row = dict(day=BS.date(d), computed=int(time.time()), btc=round(P[i]), phase=ph, f={k: (round(v, 4) if isinstance(v, float) else v) for k, v in F[i].items()},
               analogs=A, top=BS.date(tops[-1]) if tops else None, low_so_far=BS.date(bottoms[-1]) if bottoms else None)
    if write:
        old = [json.loads(l) for l in open(DAYS_LOG)] if os.path.exists(DAYS_LOG) else []
        if not old or old[-1]['day'] != row['day']:
            with open(DAYS_LOG, 'a') as f: f.write(json.dumps(row) + '\n')
        else:                                             # same day: refresh the row (data for the day may have completed)
            old[-1] = row; open(DAYS_LOG, 'w').write(''.join(json.dumps(r) + '\n' for r in old))
        open(REPORT, 'w').write(report(row, M, F, i))
    return row


BULL_STARTS = ['2015-10-11', '2019-04-02', '2020-04-29', '2023-01-13', '2023-10-16']   # recovery spells that ran +49..+126% in 180 days
FALSE_STARTS = ['2019-07-16', '2026-08-19']                                              # reclaims that failed


def bull_signals(M, F, i):
    """The bull-start checklist on day index i (data known that day)."""
    days, P, sig = M['days'], M['P'], M['sig']; s = sig[days[i]]; f = F[i]
    ma, ma_p = s.get('ma200d'), sig[days[i - 20]].get('ma200d'); ma50 = statistics.mean(P[i - 49:i + 1])
    return {'BTC above its 200-day avg': bool(ma and P[i] > ma), '200-day avg rising': bool(ma and ma_p and ma > ma_p),
            '50-day avg over the 200-day': bool(ma and ma50 > ma), 'fear & greed (30d) over 50': (s.get('fng30') or 0) > 50,
            'funding over +5%/yr': (s.get('fund30') or 0) > 5, 'stablecoin supply +2% in 90 days': (f.get('st90') or 0) > 0.02,
            'MVRV over 1.2': (s.get('mvrv') or 0) > 1.2, 'attention over its past year': (f.get('att') or -1) > 0}


def checklist_lines(M, F, i):
    days = M['days']; idx = {d: k for k, d in enumerate(days)}; now = bull_signals(M, F, i)
    def at(dt_, plus=30):
        k = idx.get(BS.day_of(dt_));  k = None if k is None or k + plus >= len(days) else k + plus
        return bull_signals(M, F, k) if k is not None else {}
    T = {x: at(x) for x in BULL_STARTS}; Fs = {x: at(x) for x in FALSE_STARTS}
    L = [f"Bull-start checklist: **{sum(now.values())}/8 on today**. Past starts, 30 days after BTC first reclaimed its 200-day average "
         f"(real bull starts {', '.join(x[:7] for x in BULL_STARTS)}; failed {', '.join(x[:7] for x in FALSE_STARTS)}):", '',
         '| Signal | today | on in real starts | on in failed starts |', '|---|---|---|---|']
    for k, v in now.items():
        L.append(f"| {k} | {'yes' if v else 'no'} | {sum(1 for x in T.values() if x.get(k))}/{len(T)} | {sum(1 for x in Fs.values() if x.get(k))}/{len(Fs)} |")
    L += ['', 'The reclaim of the 200-day average came first in every real start, but the 2026-08 reclaim failed: stablecoin growth, '
          'funding and attention were missing then. Scale in on the reclaim in stages; go to full bull sizing once the 200-day average '
          'is rising and stablecoins are growing.']
    return L


def _pct(x): return '-' if x is None else f'{x * 100:+.0f}%'



def report(row, M, F, i):
    f = row['f']; ph = row['phase']; name, what = PLAYBOOK.get(ph, ('-', ''))
    L = [f"Cycle memory ({row['day']}): BTC ${row['btc']:,}, phase **{ph.upper()}** -> playbook **{name}**", '',
         what, '',
         'Today: ' + ', '.join(f"{LABEL[k]} " + (f"{f[k]:.2f}" if k in ('fng30', 'fund30') else f"{f[k]:.0f}" if k == 'cyc' else
                                                 f"{math.exp(f[k]):.2f}" if k == 'mvrv' else f"{f[k] * 100:+.0f}%")
                               for k in W if f.get(k) is not None), '',
         'Most similar days of earlier cycles (nothing from the last 365 days) and what came next:', '',
         '| Day | Match | Where it was in its cycle | BTC +30d | +90d | +180d | +365d | worst drop in 90d | SOL +90d | SOL +365d |',
         '|---|---|---|---|---|---|---|---|---|---|']
    for a in row['analogs']:
        w = a['fwd']
        L.append(f"| {a['day']} | {a['dist']:.2f} | {a['where']} | {_pct(w.get('btc_30'))} | {_pct(w.get('btc_90'))} | {_pct(w.get('btc_180'))} | "
                 f"{_pct(w.get('btc_365'))} | {_pct(w.get('btc_low90'))} | {_pct(w.get('sol_90'))} | {_pct(w.get('sol_365'))} |")
    r365 = [a['fwd']['btc_365'] for a in row['analogs'] if 'btc_365' in a['fwd']]
    r90 = [a['fwd']['btc_90'] for a in row['analogs'] if 'btc_90' in a['fwd']]
    lo = [a['fwd']['btc_low90'] for a in row['analogs'] if 'btc_low90' in a['fwd']]
    if r365:
        L += ['', f"Across these matches: BTC a year later {_pct(statistics.median(r365))} median ({sum(1 for x in r365 if x > 0)}/{len(r365)} up), "
              f"90 days later {_pct(statistics.median(r90))}; worst drop within 90 days {_pct(min(lo))} (median {_pct(statistics.median(lo))}). "
              "Evidence for the playbook, not a forecast: each match is one past episode."]
    try: L += [''] + target_lines(ph) + [''] + paid_lines()
    except Exception as e: L += ['', f'(daily targets unavailable: {e})']
    try: L += [''] + checklist_lines(M, F, i)
    except Exception as e: L += ['', f'(bull-start checklist unavailable: {e})']
    try:
        import narrative_memory as NM
        L += [''] + NM.summary_lines()
    except Exception: pass
    bear_hits = [a for a in row['analogs'] if a['where'].startswith('bear') or a['where'].startswith('after the low')]
    if bear_hits:
        L += ['', '**MATCH with earlier bear markets (late bear / around the cycle low):** ' + '; '.join(f"{a['day']} ({a['where']})" for a in bear_hits)]
    return '\n'.join(L) + '\n'


# ---------- trend memory: every topic, every day, with the market phase it trended in ----------
def remember_trends(day=None, phase_now=None):
    """Append one row per topic for `day` (default: yesterday UTC) from the hourly scan snapshots and the live pulse history.
    Idempotent: a day already remembered is skipped."""
    day = day or time.strftime('%Y-%m-%d', time.gmtime(time.time() - 86400))
    have = set()
    if os.path.exists(TREND_LOG):
        for l in open(TREND_LOG):
            try: have.add(json.loads(l)['day'])
            except Exception: pass
    if day in have: return 0
    t0 = BS.day_of(day) * 86400; t1 = t0 + 86400
    T = collections.defaultdict(lambda: dict(score=0.0, hours=0, sources=set(), coins=set()))
    snap = os.path.join(OUT, 'narrative_snapshots.jsonl')
    if os.path.exists(snap):
        for l in open(snap):
            try: r = json.loads(l)
            except Exception: continue
            if not t0 <= (r.get('t') or 0) < t1: continue
            for tp, src in (r.get('topic_src') or {}).items():
                T[tp]['hours'] += 1; T[tp]['sources'] |= set(src if isinstance(src, list) else [])
            for k, tp in enumerate(r.get('topics') or [], 1):        # ranked topic names (dicts in older rows)
                tp = tp.get('topic') if isinstance(tp, dict) else tp
                if tp: T[tp]['rank'] = min(T[tp].get('rank', 99), k)
            for p in r.get('picks') or []:
                if p.get('topic') and p.get('ok'): T[p['topic']]['coins'].add(p.get('sym') or '?')
    try:
        H = json.load(open(os.path.join(HERE, 'live', 'topic_history.json')))
        for tp, pts in H.items():
            xs = [s for t, s in pts if t0 <= t < t1]
            if xs: T[tp]['score'] = max(T[tp]['score'], max(xs)); T[tp]['hours'] = max(T[tp]['hours'], len(xs) // 3)
    except Exception: pass
    try: import decisions as DC; fam = lambda tp: DC.narrative(tp)
    except Exception: fam = lambda tp: None
    if phase_now is None:
        try: phase_now = json.loads(open(DAYS_LOG).readlines()[-1])['phase']
        except Exception: phase_now = None
    rows = [dict(day=day, topic=tp, score=round(x['score'], 1), best_rank=x.get('rank'), hours=x['hours'], sources=sorted(x['sources'])[:8],
                 coins=sorted(x['coins'])[:8], family=fam(tp), phase=phase_now)
            for tp, x in T.items() if tp and (x['score'] >= 8 or x['hours'] >= 6 or x.get('rank', 99) <= 20)]
    rows = sorted(rows, key=lambda r: (r['best_rank'] or 99, -r['score'], -r['hours']))[:120]   # the day's 120 strongest topics
    with open(TREND_LOG, 'a') as f:
        for r in rows: f.write(json.dumps(r) + '\n')
    return len(rows)


def run():
    """Hourly tracker hook: once a day, compare today with earlier cycles and remember yesterday's trends."""
    try: last = json.loads(open(DAYS_LOG).readlines()[-1])
    except Exception: last = None
    if last and time.time() - last.get('computed', 0) < 20 * 3600: return []
    row = today(); n = remember_trends(phase_now=row['phase'])
    notes = [f"[cycle] phase {row['phase']} ({PLAYBOOK.get(row['phase'], ('-',))[0]}); closest earlier days: "
             + ', '.join(a['day'] for a in row['analogs'][:3]) + f"; trend memory +{n} topics"]
    if last and last.get('phase') != row['phase']:
        notes.append(f"[cycle] PHASE CHANGE {last['phase']} -> {row['phase']}: playbook {PLAYBOOK.get(row['phase'], ('-',))[0]}")
    return notes


def lines():
    """status.md section."""
    try: return open(REPORT).read().rstrip().splitlines()
    except Exception: return ['not computed yet']


def backfill_trends(M=None):
    """Trend memory for every day the scan snapshots cover (from 2026-11-30), each with that day's market phase."""
    M = M or load(); F, sc = build_all(M); days = M['days']; idx = {d: i for i, d in enumerate(days)}
    first = json.loads(open(os.path.join(OUT, 'narrative_snapshots.jsonl')).readline())['t'] // 86400
    n = 0
    for d in range(first, int(time.time()) // 86400):
        i = idx.get(d) or idx.get(d - 1)
        if i is None: continue
        ma, ma30 = M['sig'][days[i]].get('ma200d'), M['sig'][days[i - 30]].get('ma200d')
        n += remember_trends(BS.date(d), phase(F[i], bool(ma and ma30 and ma > ma30)))
    return n


def trend_recall(topics, days_back=3650):
    """For today's topics: earlier days they trended (from trend memory), and the market phase then."""
    if not os.path.exists(TREND_LOG): return {}
    seen = collections.defaultdict(list)
    for l in open(TREND_LOG):
        try: r = json.loads(l)
        except Exception: continue
        seen[r['topic']].append((r['day'], r.get('phase'), r.get('score')))
    return {t: seen[t] for t in topics if t in seen}


def backtest(M=None):
    """No look-ahead check: for each month since 2019, did the median of its analogs' next-90/180-day BTC returns point the
    same way as what actually happened? Analogs only come from days at least 365 days earlier."""
    M = M or load(); F, sc = build_all(M); days, P = M['days'], M['P']; hit = collections.Counter(); rows = []
    for i in range(len(days)):
        d = days[i]
        if d < BS.day_of('2019-01-01') or BS.date(d)[8:] != '01' or i + 180 >= len(days): continue
        A = analogs(M, i, F, sc)
        for h in (90, 180):
            fw = [forward(M, j).get(f'btc_{h}') for _, j in A]; fw = [x for x in fw if x is not None]
            if len(fw) < 3: continue
            pred = statistics.median(fw); real = P[i + h] / P[i] - 1
            hit[(h, 'n')] += 1; hit[(h, 'ok')] += (pred > 0) == (real > 0)
            rows.append((BS.date(d), h, pred, real))
    for h in (90, 180):
        print(f"{h}-day direction right {hit[(h, 'ok')]}/{hit[(h, 'n')]} months")
    big = [(dd, h, p, r) for dd, h, p, r in rows if h == 180 and abs(p) > 0.3]
    print(f"strong calls (|median| > 30%, 180d): {sum(1 for _, _, p, r in big if (p > 0) == (r > 0))}/{len(big)} right")
    return rows


if __name__ == '__main__':
    if 'backtest' in sys.argv: backtest()
    elif 'backfill' in sys.argv: print('trend memory rows added:', backfill_trends())
    else:
        row = today(); print(open(REPORT).read())
        print('trend memory rows added:', remember_trends(phase_now=row['phase']))
