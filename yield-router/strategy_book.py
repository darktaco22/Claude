"""Strategy book (owner 12-10): the bull-market PREPARATION strategy as a paper book, tested on every cycle we have.

The playbook (cycle_memory.PLAYBOOK) by phase, decided each day from that day's data only:
  capitulation  ACCUMULATE + PROTECT: the live staged buys (reserve buys in thirds as the bottom signals fire), rest hedged
  bear          DEFEND: hedged coin (or USDC lending when shorts pay funding)
  correction    the live mix
  recovery      SCALE IN: all spot (phase returns since 2014: BTC +0.21%/day, SOL +0.35%/day geometric)
  bull          COMPOUND: all spot; the 'lev' variant holds 1.5x in a confirmed bull (borrowing at the lending rate + 3%/yr)
  euphoria      HARVEST: stay in while price holds its 50-day average, all to USDC on the first close under it
Judged with longterm_allocator's harness: $1,000 from a new start every 3 months (BTC from 2018-07, SOL from 2021-01), 2 years
each, 0.2% per dollar moved; and over the whole history in one run with weekly deposits (the war chest).
Run: python3 strategy_book.py [policy names]   (windows table + whole-history run; LA.fetch re-downloads history older than 20h,
     so set LA.fetch.__defaults__ max_age high to run from the cache when GDELT is slow)
Results 12-10 (RESEARCH 12-10 03:16): best BTC 2-year rule 'trend rule, 1.5x in recovery' (median $2,511, worst $1,043); best whole
history 'cycle + trend, 1.5x in recovery' (BTC $2.77M vs hold $0.96M from $331k of deposits); on SOL the SOL book rule keeps the
best 2-year median ($2,850). Leverage in 'bull' loses (that label includes the topping months).
"""
import sys, math, statistics, collections
import longterm_allocator as LA
import bottom_signals as BS

mix = LA.mix


def phase_of(f):
    """cycle_memory.phase from the allocator's features (365-day high instead of the all-time high)."""
    p, ma = f['p'], f['ma200']
    if not ma: return 'unknown'
    above = p > ma; rising = bool(f.get('ma200_prev') and ma > f['ma200_prev']); dd = f.get('dd') or 0
    mv, fg = f.get('mvrv'), f.get('fng')
    if (mv and mv > 3) or (fg is not None and fg >= 80 and p > 1.3 * ma): return 'euphoria'
    if above: return 'bull' if rising and dd < 0.3 else 'recovery'
    if dd >= 0.4 and ((mv and mv < 1) or (fg is not None and fg <= 20)): return 'capitulation'
    return 'bear' if dd >= 0.2 else 'correction'


def _bear(f):
    return mix(hedge=1) if f['fund7'] > -0.02 else mix(lend=1)


def p_cycle(f, st, lev=1.0, harvest=True):
    ph = phase_of(f)
    if ph == 'capitulation': return LA.p_live(f, st)
    if ph == 'bear': return _bear(f)
    if ph == 'correction': return LA.p_live(f, st)
    if ph == 'euphoria':
        if harvest and f['ma50'] and f['p'] < f['ma50']: return mix(lend=1)
        return mix(spot=1)
    if ph == 'bull' and lev > 1: return mix(spot=lev, lend=1 - lev)
    return mix(spot=1)


POLICIES = {
    'live: stages only': LA.p_live,
    'hold staked coin': LA.p_hold,
    'SOL book rule (spot above 50d+200d)': lambda f, st: mix(spot=1) if LA.up(f) and LA.up50(f) else LA.p_live(f, st),
    'cycle playbook': p_cycle,
    'cycle playbook, 1.5x in bull': lambda f, st: p_cycle(f, st, lev=1.5),
    'cycle playbook, no harvest': lambda f, st: p_cycle(f, st, harvest=False),
    'trend rule, 1.5x in recovery': lambda f, st: (mix(spot=1.5, lend=-0.5) if phase_of(f) == 'recovery' else mix(spot=1))
                                    if LA.up(f) and LA.up50(f) else LA.p_live(f, st),
    'cycle + trend, 1.5x in recovery': lambda f, st: p_combo(f, st),
}


def p_combo(f, st, lev=1.5):
    """12-10 combination of the two winners: the trend rule's spot (above the 50- and 200-day averages; 1.5x in recovery) and
    the cycle playbook's bear defence (hedged / lending under the 200-day average instead of the live staged mix)."""
    if LA.up(f) and LA.up50(f):
        return mix(spot=lev, lend=1 - lev) if phase_of(f) == 'recovery' else mix(spot=1)
    ph = phase_of(f)
    if ph == 'bear': return _bear(f)
    return LA.p_live(f, st)


def windows_table(M):
    out = {}
    for asset in ('btc', 'sol'):
        W = LA.windows(M, asset)
        base = {w: LA.simulate(M, asset, LA.p_live, *w) for w in W}
        hold = {w: LA.simulate(M, asset, LA.p_hold, *w) for w in W}
        print(f"{asset.upper()}: {len(W)} two-year windows from {BS.date(W[0][0])}")
        print(f"   {'policy':38} {'median $':>9} {'worst $':>8} {'best $':>8} {'beats live':>10} {'beats hold':>10} {'med. worst drop':>15}")
        for name, pol in POLICIES.items():
            R = {w: LA.simulate(M, asset, pol, *w) for w in W}; v = [R[w]['val'] for w in W]
            out[(asset, name)] = R
            print(f"   {name:38} {statistics.median(v):9,.0f} {min(v):8,.0f} {max(v):8,.0f} "
                  f"{sum(R[w]['val'] > base[w]['val'] for w in W):6}/{len(W):<3} {sum(R[w]['val'] > hold[w]['val'] for w in W):6}/{len(W):<3} "
                  f"{statistics.median(R[w]['mdd'] for w in W) * 100:14.0f}%")
        print()
    return out


def war_chest(M, asset, pol, start, weekly=750.0, end=None):
    """Whole-history run with $1,000 at the start and `weekly` added every 7 days (the owner's deposits; each deposit joins the
    current mix at the 0.2% move cost). Returns the end value, what was put in, and $ earned per day in each phase (the
    phase the policy saw that day) - the daily targets come from this. Same daily return model as longterm_allocator.simulate."""
    import hedged_stack as H
    end = end or max(M['px'][asset]); px, fund = M['px'][asset], M['fund'][asset]; stake = H.STAKE[asset]; fee = LA.FEE_LP[asset]
    days = [d for d in range(start, end + 1) if d in px and d - 1 in px]
    fire = H.stages(M['sig'], [d for d in sorted(M['px_btc']) if start <= d <= end], M['px_btc'], 'ordered')
    hold = mix(lend=1); val = 1000.0; put = 1000.0; target = None; per = collections.defaultdict(lambda: [0.0, 0, 0.0]); peak = 0.0; mdd = 0.0
    for n, d in enumerate(days):
        if n and n % 7 == 0: val += weekly * (1 - LA.MOVE_COST); put += weekly
        f = LA.features(M, asset, d); ph = phase_of(f) if f and f['ma200'] else 'unknown'
        st = dict(stages=sum(1 for x in fire.values() if x <= d - 1), prev=target, contra=0)
        if f and f['ma200']:
            t = pol(f, st)
            if t != target:
                turn = sum(abs(t[k] - hold.get(k, 0)) for k in t) / 2 * val
                val -= turn * LA.MOVE_COST; hold = dict(t); target = t
        r = px[d] / px[d - 1]; y = (M['tb'].get(d) or 2.0) / 100 + 0.01
        g = dict(spot=r * (1 + stake / 365), hedge=1 + 2 / 3 * (stake / 365 + fund.get(d, 0)), lend=1 + (y if hold.get('lend', 0) >= 0 else y + 0.03) / 365,
                 lp=r ** 0.5 * (1 + fee / 365))
        v0 = val; parts = {k: hold[k] * val * g[k] for k in hold}; val = sum(parts.values())
        hold = {k: parts[k] / val for k in parts} if val > 0 else hold
        per[ph][0] += val - v0; per[ph][1] += 1; per[ph][2] += math.log(val / v0) if v0 > 0 and val > 0 else 0
        peak = max(peak, val); mdd = max(mdd, 1 - val / peak if peak else 0)
    return val, put, per, mdd


if __name__ == '__main__':
    M = LA.load()
    windows_table(M)
    for asset, start in (('btc', '2018-07-01'), ('sol', '2021-01-01')):
        for name in [n for n in POLICIES if n in sys.argv[1:]] or ('hold staked coin', 'trend rule, 1.5x in recovery', 'cycle playbook', 'cycle + trend, 1.5x in recovery'):
            book, put, per, mdd = war_chest(M, asset, POLICIES[name], BS.day_of(start))
            print(f"{asset.upper()} from {start}, $1,000 + $750/week, {name}: ${book:,.0f} from ${put:,.0f} put in (worst drop {mdd:.0%})")
            print('    per day by phase (% of book, geometric): ' + ', '.join(f"{k} {math.exp(v[2] / max(1, v[1])) - 1:+.3%} ({v[1]}d)" for k, v in sorted(per.items(), key=lambda kv: -kv[1][1])))
