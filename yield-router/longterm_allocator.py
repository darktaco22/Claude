"""Daily allocator for the long-term books: each day choose how much of a book sits in
  spot   the coin itself (staked where possible: SOL ~6%/yr)
  hedge  staked coin + equal short perp (2/3 coin, 1/3 margin): no price exposure, earns staking + funding
  lend   USDC lending (3-month T-bill + 1%/yr, a stand-in for Aave/Kamino USDC history)
  lp     full-range coin-USDC liquidity pool: value moves with sqrt(price) (half the exposure, impermanent loss
         built in) and earns trading fees (assumed 15%/yr SOL-USDC, 8%/yr BTC-USDC; checked at half)
using only what was known that day: price trend (50/200-day averages), Fear & Greed, perp funding, news volume and
tone (GDELT article counts since 2017), public attention (Wikipedia page views since 2015), BTC MVRV, and the
reversal stages the live plan uses. Decisions use yesterday's data and apply to today's move.

Every policy is run from a new start date every 3 months (BTC 2018-2026, SOL 2020-2026), 2 years each (or to now),
so each is judged across bull, bear and chop starts, not one lucky window. Costs: 0.2% of every dollar moved.
A policy is a keeper only if it beats the live rule in most windows AND its worst window is not much worse.
Run: python3 longterm_allocator.py           (backtest table)
     python3 longterm_allocator.py today     (today's readings and each policy's mix)
"""
import json, os, sys, time, subprocess, statistics, collections, urllib.parse
import bottom_signals as BS
import hedged_stack as H

D = BS.D; DAY = 86400
MOVE_COST, FEE_LP = 0.002, {'btc': 0.08, 'sol': 0.15}


# ---------- history of 'what was happening then' ----------
def fetch(url, name, ua='Mozilla/5.0', max_age=20 * 3600, check=None):
    f = os.path.join(D, name)
    if os.path.exists(f) and time.time() - os.path.getmtime(f) < max_age:
        try:
            r = json.load(open(f))
            if not check or check(r): return r
        except Exception: pass
    for a in range(6):
        out = subprocess.run(['curl', '-s', '-m', '90', '-A', ua, url], capture_output=True, text=True).stdout
        try:
            r = json.loads(out)
            if not check or check(r):
                json.dump(r, open(f, 'w')); return r
        except Exception: pass
        time.sleep(6 * (a + 1))
    try: return json.load(open(f))
    except Exception: return None


def wiki(article):
    end = time.strftime('%Y%m%d', time.gmtime(time.time() - 2 * DAY))
    u = (f'https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/'
         f'{urllib.parse.quote(article, safe="")}/daily/20150701/{end}')
    r = fetch(u, f'wiki_{"".join(c for c in article if c.isalnum())}.json', ua='yield-router-research/0.1 (paper research)',
              check=lambda r: isinstance(r, dict) and r.get('items'))
    return {BS.day_of(f"{x['timestamp'][:4]}-{x['timestamp'][4:6]}-{x['timestamp'][6:8]}"): x['views'] for x in (r or {}).get('items', [])}


def gdelt(query, mode):
    end = time.strftime('%Y%m%d000000', time.gmtime())
    u = f'https://api.gdeltproject.org/api/v2/doc/doc?query={query}&mode={mode}&format=json&startdatetime=20170101000000&enddatetime={end}'
    time.sleep(6)                                       # GDELT allows one request per 5 seconds
    r = fetch(u, f'gdelt_{query}_{mode}.json', check=lambda r: isinstance(r, dict) and r.get('timeline'))
    out = {}
    for x in ((r or {}).get('timeline') or [{}])[0].get('data', []):
        # volume as a share of everything GDELT saw that day: GDELT's own coverage fell ~90% in Oct-Nov 2026
        v = x['value'] / x['norm'] * 1e4 if mode == 'timelinevolraw' and x.get('norm') else x['value']
        out[BS.day_of(f"{x['date'][:4]}-{x['date'][4:6]}-{x['date'][6:8]}")] = v
    return out


def load():
    days_btc, px_btc, mvrv, hr, fng, st, fund_btc, cpi, fed, m2 = BS.load()
    P, sig = BS.build(days_btc, px_btc, mvrv, hr, fng, st, fund_btc, cpi, fed, m2)
    tb = BS.ffill(BS.fred('DTB3'), range(min(px_btc), max(px_btc) + 1))
    sol_raw = BS.coinmetrics('sol', 'PriceUSD', start='2020-05-01')['PriceUSD']
    sol = {d: v for d, v in BS.ffill(sol_raw, range(min(sol_raw), max(sol_raw) + 1)).items() if v}
    hl_sol = H.hl_funding_daily('SOL', BS.day_of('2023-05-01'))
    fund_sol = {d: hl_sol.get(d, fund_btc.get(d, 0)) for d in sol}
    news = {q: (gdelt(q, 'timelinevolraw'), gdelt(q, 'timelinetone')) for q in ('bitcoin', 'cryptocurrency', 'solana')}
    att = {'btc': wiki('Bitcoin'), 'sol': wiki('Solana (blockchain platform)'), 'crypto': wiki('Cryptocurrency')}
    return dict(px={'btc': px_btc, 'sol': sol}, fund={'btc': fund_btc, 'sol': fund_sol}, fng=fng, mvrv=mvrv, tb=tb,
                sig=sig, px_btc=px_btc, news=news, att=att)


def avg(series, d, n, lag=1):
    xs = [series.get(d - k) for k in range(lag, lag + n)]; xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if len(xs) >= n * 0.6 else None


def ratio(series, d, short=7, long=365):
    """Recent level vs the past year's median (1.0 = normal; 3.0 = three times the usual attention)."""
    a = avg(series, d, short)
    xs = [series.get(d - k) for k in range(short + 1, long + 1)]; xs = [x for x in xs if x]
    return a / statistics.median(xs) if a and len(xs) > long * 0.5 else None


_F = {}


def features(M, asset, d):
    if (asset, d) not in _F: _F[asset, d] = _features(M, asset, d)
    return _F[asset, d]


def _features(M, asset, d):
    px = M['px'][asset]; p = px.get(d - 1)
    if not p: return None
    q = 'solana' if asset == 'sol' else 'bitcoin'
    vol, tone = M['news'][q]
    if asset == 'sol' and not vol: vol, tone = M['news']['cryptocurrency']
    f = dict(p=p, ma50=avg(px, d, 50), ma200=avg(px, d, 200), fng=M['fng'].get(d - 1) or M['fng'].get(d - 2),
             fund7=sum(M['fund'][asset].get(d - k, 0) for k in range(1, 8)) * 365 / 7,
             news=ratio(vol, d), tone7=avg(tone, d, 7), tone90=avg(tone, d, 90),
             hype=ratio(M['att'][asset] or M['att']['crypto'], d) or ratio(M['att']['crypto'], d),
             mvrv=M['mvrv'].get(d - 1), hi365=max(px.get(d - k, 0) for k in range(1, 366)))
    f['dd'] = 1 - p / f['hi365'] if f['hi365'] else 0
    f['ma200_prev'] = avg(px, d - 14, 200)
    n = 0                                              # consecutive closes above both averages, up to yesterday
    for k in range(1, 31):
        q = px.get(d - k); a50, a200 = avg(px, d - k + 1, 50), avg(px, d - k + 1, 200)
        if q and a50 and a200 and q > a50 and q > a200: n += 1
        else: break
    f['above_both_days'] = n
    return f


# ---------- policies: features -> target mix ----------
def mix(spot=0, hedge=0, lend=0, lp=0):
    return dict(spot=spot, hedge=hedge, lend=lend, lp=lp)


def up(f):   return f['ma200'] and f['p'] > f['ma200']
def up50(f): return f['ma50'] and f['p'] > f['ma50']


def euphoria(f):
    """Crowd at its most excited: extreme greed plus attention or news far above normal."""
    return (f['fng'] or 50) >= 80 and ((f['hype'] or 1) >= 2.5 or (f['news'] or 1) >= 2.0)


def capitulation(f):
    """Fear at its worst while price is deep under its high: the zone where past cycles bottomed."""
    return (f['fng'] or 50) <= 15 and f['dd'] >= 0.5


def news_shock(f):
    """Sudden burst of coverage with clearly worse tone than usual (exchange collapse, hack, ban)."""
    return (f['news'] or 1) >= 2.0 and f['tone7'] is not None and f['tone90'] is not None and f['tone7'] < f['tone90'] - 1.0


def p_live(f, st):          # live plan: 60% hedged stack unhedged in thirds by stages, 40% reserve buys in thirds
    k = st['stages'] / 3
    return mix(spot=0.6 * k + 0.4 * k, hedge=0.6 * (1 - k), lend=0.4 * (1 - k))


def p_hold(f, st):   return mix(spot=1)
def p_trend(f, st):  return mix(spot=1) if up(f) else mix(hedge=1)


def p_trend_carry(f, st):
    if up(f): return mix(spot=1)
    return mix(hedge=1) if f['fund7'] > -0.02 else mix(lend=1)      # shorts paying funding: sit in USDC instead


def p_trend_lp(f, st):
    if up(f) and up50(f): return mix(spot=1)
    if not up(f) and not up50(f): return mix(hedge=1) if f['fund7'] > -0.02 else mix(lend=1)
    return mix(lp=1)                                                 # mixed trend = chop: earn fees


def p_sentiment(f, st):
    m = p_trend_carry(f, st)
    if up(f) and euphoria(f): return mix(spot=0.5, lend=0.5)        # take half off when the crowd is euphoric
    if not up(f) and capitulation(f): return mix(spot=0.5, hedge=0.5)   # buy half in the panic
    return m


def p_full(f, st):
    if news_shock(f) and not capitulation(f): return mix(hedge=1)   # bad-news burst: get flat first, think later
    m = p_trend_lp(f, st)
    if up(f) and euphoria(f): return mix(spot=0.5, lend=0.5)
    if not up(f) and capitulation(f): return mix(spot=0.5, hedge=0.5)
    return m


def p_stages_plus(f, st):
    """Live plan, plus: above the 200-day average and no euphoria, the hedged part comes off (the live plan stays
    hedged through whole bull markets when no bear-market stage fires)."""
    m = p_live(f, st)
    if up(f) and up50(f) and not euphoria(f): return mix(spot=1)
    if up(f) and euphoria(f): return mix(spot=0.5, lend=0.5)
    return m


def released(f, st, band=0.03):
    """Uptrend confirmed with a band so the 200-day line doesn't flip the book back and forth: on when price is 3%
    above the 200-day and above the 50-day average; off only when 3% below the 200-day."""
    was = (st.get('prev') or {}).get('spot', 0) >= 0.999
    if was: return f['p'] > f['ma200'] * (1 - band)
    return f['p'] > f['ma200'] * (1 + band) and up50(f)


def bored(f):
    """Attention collapsed: page views at <= 60% of the past year's median (BTC: up 90 days later only 19% of the
    time since 2018). Interest leaving is how bears drag on."""
    return (f['hype'] or 1) <= 0.6


def p_release2(f, st):
    """Live plan + banded trend release; euphoria is NOT sold (greed >= 80 was followed by more gains)."""
    return mix(spot=1) if released(f, st) else p_live(f, st)


def p_release_bored(f, st):
    """As above, but no release while attention has collapsed."""
    return mix(spot=1) if released(f, st) and not bored(f) else p_live(f, st)


def p_release_contra(f, st):
    """As release2, and each bad-news episode below the 200-day average (news tone a point under its 90-day norm;
    followed by gains in 62-75% of cases) counts like a reversal stage: 1/3 more of the book moves into the coin."""
    if released(f, st): return mix(spot=1)
    return p_live(f, dict(st, stages=min(3, st['stages'] + st.get('contra', 0))))


def p_release_lp(f, st):
    """release2, with the lending reserve in the coin-USDC pool while price is above its 200-day (fees on chop)."""
    if released(f, st): return mix(spot=1)
    m = p_live(f, st)
    if up(f): m = mix(spot=m['spot'], hedge=m['hedge'], lp=m['lend'])
    return m


def p_sp_noeuph(f, st):
    m = p_live(f, st)
    return mix(spot=1) if up(f) and up50(f) else m


def p_sp_bored(f, st):
    m = p_live(f, st)
    if up(f) and up50(f) and not bored(f): return mix(spot=1) if not euphoria(f) else mix(spot=0.5, lend=0.5)
    return m


def p_sp_lp(f, st):
    m = p_stages_plus(f, st)
    if m['spot'] < 1 and up(f): m = mix(spot=m['spot'], hedge=m['hedge'], lp=m['lend'])   # reserve earns pool fees above the 200d
    return m


def p_sp_contra(f, st):
    if up(f) and up50(f): return mix(spot=1) if not euphoria(f) else mix(spot=0.5, lend=0.5)
    return p_live(f, dict(st, stages=min(3, st['stages'] + st.get('contra', 0))))


# ---- candidates from the blind test (blind_test.py): patterns in the worker's overrides that beat the rule ----
def base_release(f, st):
    return mix(spot=1) if up(f) and up50(f) else p_live(f, st)


def p_r_funding(f, st):
    """Release rule; outside the release, the hedge moves to USDC lending while shorts pay funding (7d < 0)."""
    m = base_release(f, st)
    if m['hedge'] and f['fund7'] < 0: m = mix(spot=m['spot'], lend=m['lend'] + m['hedge'])
    return m


def p_r_dip(f, st):
    """Release rule; a dip under the 50-day while above a rising 200-day keeps half the book in the coin."""
    m = base_release(f, st)
    rising = f.get('ma200_prev') and f['ma200'] > f['ma200_prev']
    if up(f) and not up50(f) and rising and m['spot'] < 0.5:
        rest = 1 - 0.5; tot = m['hedge'] + m['lend'] or 1
        m = mix(spot=0.5, hedge=rest * m['hedge'] / tot, lend=rest * m['lend'] / tot)
    return m


def p_r_carry(f, st):
    """Release rule; while released, a quarter of the book is hedged when funding pays shorts > 30%/yr."""
    m = base_release(f, st)
    if m['spot'] == 1 and f['fund7'] > 0.30: m = mix(spot=0.75, hedge=0.25)
    return m


def p_r_all(f, st):
    m = p_r_dip(f, st)
    if m['spot'] == 1 and f['fund7'] > 0.30: m = mix(spot=0.75, hedge=0.25)
    if m['hedge'] and f['fund7'] < 0: m = mix(spot=m['spot'], lend=m['lend'] + m['hedge'], lp=m['lp'])
    return m


# ---- release confirmation (fix for the Aug-2026 whipsaw: released 08-31, then -24% / -30%) ----
def _above_days(f): return f.get('above_both_days', 0)


def p_rc_rising(f, st):
    """Release only while the 200-day average itself is rising (vs 14 days ago)."""
    ok = up(f) and up50(f) and f.get('ma200_prev') and f['ma200'] > f['ma200_prev']
    return mix(spot=1) if ok else p_live(f, st)


def p_rc_cross(f, st):
    """Release only while the 50-day average is above the 200-day (golden cross)."""
    ok = up(f) and up50(f) and f['ma50'] > f['ma200']
    return mix(spot=1) if ok else p_live(f, st)


def p_rc_days(n):
    def pol(f, st):
        return mix(spot=1) if up(f) and up50(f) and _above_days(f) >= n else p_live(f, st)
    return pol


def p_rc_half(f, st):
    """Step in: half the hedge comes off when price is above both averages; all of it once the 50d is above the 200d."""
    if up(f) and up50(f):
        if f['ma50'] > f['ma200']: return mix(spot=1)
        m = p_live(f, st); h = m['hedge'] / 2
        return mix(spot=m['spot'] + h + m['lend'] / 2, hedge=h, lend=m['lend'] / 2)
    return p_live(f, st)


POLICIES = {'live: stages only': p_live, 'hold staked coin': p_hold, 'trend 200d: spot / hedge': p_trend,
            'trend + carry (lend when shorts pay)': p_trend_carry, 'trend + LP in chop': p_trend_lp,
            'trend + carry + sentiment': p_sentiment, 'all: news shock, LP, sentiment': p_full,
            'stages + trend release': p_stages_plus, 'stages + banded release (no euphoria sell)': p_release2,
            'banded release, not while bored': p_release_bored, 'banded release + buy bad-news dips': p_release_contra,
            'banded release + LP reserve': p_release_lp, 'release, no euphoria sell': p_sp_noeuph,
            'release, not while bored': p_sp_bored, 'release + LP reserve': p_sp_lp, 'release + buy bad-news dips': p_sp_contra,
            'release + lend when shorts pay': p_r_funding, 'release + half coin on uptrend dips': p_r_dip,
            'release + harvest high funding': p_r_carry, 'release + all three worker patterns': p_r_all,
            'release only while 200d rising': p_rc_rising, 'release only after golden cross': p_rc_cross,
            'release after 7 days above both': p_rc_days(7), 'release after 14 days above both': p_rc_days(14),
            'half release, full after golden cross': p_rc_half}


# ---------- simulation ----------
def simulate(M, asset, policy, start, end, fee_lp=None, log=None):
    px, fund = M['px'][asset], M['fund'][asset]
    stake = H.STAKE[asset]; fee = FEE_LP[asset] if fee_lp is None else fee_lp
    days = [d for d in range(start, end + 1) if d in px and d - 1 in px]
    fire = H.stages(M['sig'], [d for d in sorted(M['px_btc']) if start <= d <= end], M['px_btc'], 'ordered')
    hold = mix(lend=1); val = 1000.0; target = None; contra, last_c = 0, -999; peak, mdd, moved, changes = 1000.0, 0.0, 0.0, 0
    for d in days:
        f = features(M, asset, d)
        if f and f['ma200'] and not up(f) and f['tone7'] is not None and f['tone90'] is not None and f['tone7'] < f['tone90'] - 1 and d - last_c >= 30:
            contra += 1; last_c = d
        st = dict(stages=sum(1 for x in fire.values() if x <= d - 1), prev=target, contra=contra)
        if f and f['ma200']:
            t = policy(f, st)
            if t != target:
                cur = {k: hold[k] * val for k in hold}; tot = sum(cur.values())
                new = dict(t)
                if target and abs(t['spot'] - target['spot']) < 1e-9:      # only the hedge/lend/lp split changed: leave the coin alone
                    rest = 1 - t['spot']; held = hold['spot']; o = sum(t[k] for k in t if k != 'spot') or 1
                    new = {k: (held if k == 'spot' else (1 - held) * t[k] / o) for k in t} if rest > 0 else new
                turn = sum(abs(new[k] * tot - cur[k]) for k in new) / 2
                val -= turn * MOVE_COST; moved += turn; hold = new; changes += 1
                if log is not None: log.append((d, t, f))
                target = t
        r = px[d] / px[d - 1]
        y = (M['tb'].get(d) or 2.0) / 100 + 0.01
        g = dict(spot=r * (1 + stake / 365), hedge=1 + 2 / 3 * (stake / 365 + fund.get(d, 0)), lend=1 + y / 365,
                 lp=r ** 0.5 * (1 + fee / 365))
        parts = {k: hold[k] * val * g[k] for k in hold}; val = sum(parts.values())
        hold = {k: parts[k] / val for k in parts} if val > 0 else hold
        peak = max(peak, val); mdd = max(mdd, 1 - val / peak)
    p0, p1 = px[days[0]], px[days[-1]]
    return dict(val=val, coins=val / p1, coins_hold=1000 / p0, mdd=mdd, changes=changes, moved=moved, end=days[-1])


def windows(M, asset):
    first = BS.day_of('2018-07-01') if asset == 'btc' else BS.day_of('2021-01-01')   # 200d avg + news history needed
    last = max(M['px'][asset])
    return [(s, min(s + 730, last)) for s in range(first, last - 180, 91)]


def main(fee_scale=1.0):
    M = load()
    print(f"Each policy starts with $1,000 every 3 months and runs 2 years (or to now). LP fees x{fee_scale}.\n")
    allres = collections.defaultdict(list)
    for asset in ('btc', 'sol'):
        W = windows(M, asset)
        print(f"{asset.upper()}: {len(W)} windows, {BS.date(W[0][0])} .. {BS.date(W[-1][0])}")
        print(f"   {'policy':38} {'median $':>9} {'worst $':>8} {'best $':>8} {'beats live':>10} {'beats hold':>10} {'med. worst drop':>15} {'moves/yr':>8}")
        base = {w: simulate(M, asset, p_live, *w, fee_lp=FEE_LP[asset] * fee_scale) for w in W}
        hold = {w: simulate(M, asset, p_hold, *w) for w in W}
        table = {}
        for name, pol in POLICIES.items():
            R = {w: simulate(M, asset, pol, *w, fee_lp=FEE_LP[asset] * fee_scale) for w in W}
            v = [R[w]['val'] for w in W]
            bl = sum(R[w]['val'] > base[w]['val'] for w in W); bh = sum(R[w]['val'] > hold[w]['val'] for w in W)
            yrs = sum((e - s) / 365 for s, e in W)
            print(f"   {name:38} {statistics.median(v):9,.0f} {min(v):8,.0f} {max(v):8,.0f} {bl:6}/{len(W):<3} {bh:6}/{len(W):<3} "
                  f"{statistics.median(R[w]['mdd'] for w in W) * 100:14.0f}% {sum(R[w]['changes'] for w in W) / yrs:8.1f}")
            table[name] = R
            for w in W: allres[name].append((asset, w, R[w]['val'] / base[w]['val'], R[w]['val'] / hold[w]['val']))
        print('   per start (value after 2y, $):  ' + '  '.join(BS.date(w[0])[2:7] for w in W))
        for name, pol in POLICIES.items():
            print(f"   {name[:30]:30} " + ' '.join(f"{table[name][w]['val']:6,.0f}" for w in W))
        print()
    print("Across both coins: value vs the live rule (median, worst window)")
    for name, rs in allres.items():  # noqa
        a = [x[2] for x in rs]
        print(f"   {name:38} median {(statistics.median(a) - 1) * 100:+6.1f}%   worst {(min(a) - 1) * 100:+6.1f}%   "
              f"beats live in {sum(x > 1 for x in a)}/{len(a)}")


def today():
    M = load(); out = {}
    for asset in ('sol', 'btc'):
        d = max(M['px'][asset]) + 1; f = features(M, asset, d)
        fire = H.stages(M['sig'], [x for x in sorted(M['px_btc']) if x >= BS.day_of('2025-10-06')], M['px_btc'], 'ordered')
        st = dict(stages=len(fire))
        flags = [n for n, fn in (('euphoria', euphoria), ('capitulation', capitulation), ('news shock', news_shock)) if fn(f)]
        out[asset] = dict(features={k: (round(v, 3) if isinstance(v, float) else v) for k, v in f.items()}, flags=flags,
                          mixes={n: p(f, st) for n, p in POLICIES.items()})
    return out


if __name__ == '__main__':
    if 'today' in sys.argv: print(json.dumps(today(), indent=1))
    else: main(float(sys.argv[1]) if len(sys.argv) > 1 else 1.0)
