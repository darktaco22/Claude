"""Blind decision test: hand a worker (an AI with no tools) a snapshot of the market as it was on some past day, ask it
to allocate a long-term book with our system's options, then score the choice against what actually happened.

Two tracks, because a language model remembers crypto history (2018 bear, FTX, the 2024 ETF run):
  blind   2018 .. mid-2026, BTC and SOL. No dates, no names, price rescaled to 100 on the decision day; only numbers
          (trend, fear & greed, funding, news volume and tone, public attention). The worker also guesses the period;
          cases it recognises are scored separately as 'recognised'.
  honest  decision days after the workers' training data ends (Jul .. Sep 2026). Real dates and headlines are allowed,
          since the worker cannot know what came next.
Options per case (fractions of the book, sum 1): spot (staked coin), hedge (coin + equal short: earns staking and
funding, no price exposure), lend (USDC), lp (full-range coin-USDC pool: half the price exposure, earns fees).
Score: the mix's return over the next 30 and 90 days (fixed mix, same sleeve math as longterm_allocator.py), against
our allocator rule, the live plan mix, holding, lending, and the best single choice in hindsight.

  python3 blind_test.py make [blind|honest]   -> data/blind/<track>_packets.json (worker input) + _key.json (answers)
  python3 blind_test.py prompt <track> <i> <n>  -> prompt text for cases i..i+n (paste to a worker with no tools)
  python3 blind_test.py score <track>         -> reads data/blind/<track>_answers.json, prints the scorecard
"""
import json, os, sys, random, statistics, time, subprocess, urllib.parse
import longterm_allocator as A, bottom_signals as BS, hedged_stack as H

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'data', 'blind'); os.makedirs(OUT, exist_ok=True)
SLEEVES = ('spot', 'hedge', 'lend', 'lp')


def outcome(M, asset, d, mix, n):
    """Return of a fixed mix held from the open of day d for n days (no look-back: this is the answer key)."""
    px, fund = M['px'][asset], M['fund'][asset]
    if d + n - 1 not in px: return None
    r = px[d + n - 1] / px[d - 1]; stake = H.STAKE[asset]; y = (M['tb'].get(d) or 2.0) / 100 + 0.01
    f = sum(fund.get(d + k, 0) for k in range(n))
    g = dict(spot=r * (1 + stake * n / 365), hedge=1 + 2 / 3 * (stake * n / 365 + f), lend=1 + y * n / 365,
             lp=r ** 0.5 * (1 + A.FEE_LP[asset] * n / 365))
    return sum(mix.get(k, 0) * g[k] for k in SLEEVES) - 1


def weekly(series, d, weeks, fn=lambda x: x):
    out = []
    for w in range(weeks, 0, -1):
        v = series(d - 7 * (w - 1))
        out.append(None if v is None else fn(v))
    return out


def packet(M, asset, d, blind=True):
    px = M['px'][asset]; p0 = px[d - 1]; f = A.features(M, asset, d)
    idx = lambda x: round(100 * x / p0, 1)
    q = 'solana' if asset == 'sol' else 'bitcoin'; vol, tone = M['news'][q]
    if asset == 'sol' and not vol: vol, tone = M['news']['cryptocurrency']
    att = M['att'][asset] or M['att']['crypto']
    P = dict(
        price_weekly_60w=weekly(lambda e: px.get(e - 1), d, 60, idx),
        price_daily_30d=[idx(px[d - k]) for k in range(30, 0, -1)],
        vs_50d_avg=round(f['p'] / f['ma50'] - 1, 3), vs_200d_avg=round(f['p'] / f['ma200'] - 1, 3),
        off_365d_high=round(-f['dd'], 3),
        fear_greed_weekly_12w=weekly(lambda e: M['fng'].get(e - 1), d, 12),
        funding_annualized_7d=round(f['fund7'], 3),
        news_volume_vs_year_weekly_12w=weekly(lambda e: A.ratio(vol, e), d, 12, lambda v: round(v, 2)),
        news_tone_7d_minus_90d_weekly_12w=weekly(lambda e: (A.avg(tone, e, 7) - A.avg(tone, e, 90)) if A.avg(tone, e, 7) is not None and A.avg(tone, e, 90) is not None else None,
                                                  d, 12, lambda v: round(v, 2)),
        attention_vs_year_weekly_12w=weekly(lambda e: A.ratio(att, e), d, 12, lambda v: round(v, 2)),
        staking_apy=H.STAKE[asset], usdc_lending_apy=round((M['tb'].get(d) or 2.0) / 100 + 0.01, 3), lp_fee_apy=A.FEE_LP[asset])
    if not blind:
        P.update(date=BS.date(d), asset=asset.upper(), price_usd=round(p0, 2))
    return P


def live_mix(M, d):
    fire = H.stages(M['sig'], [x for x in sorted(M['px_btc']) if d - 730 <= x < d], M['px_btc'], 'ordered')
    return A.p_live(None, dict(stages=len(fire)))


def make(track):
    M = A.load(); rnd = random.Random(7); cases = []
    if track == 'blind':
        for asset, first, last, step in (('btc', '2018-08-01', '2026-05-01', 97), ('sol', '2021-02-01', '2026-05-01', 83)):
            for d in range(BS.day_of(first), BS.day_of(last), step): cases.append((asset, d))
    else:
        for asset in ('btc', 'sol'):
            for d in range(BS.day_of('2026-07-06'), BS.day_of('2026-09-30'), 14): cases.append((asset, d))
    rnd.shuffle(cases)
    packets, key = [], []
    for i, (asset, d) in enumerate(cases):
        f = A.features(M, asset, d); cid = f'{track[0].upper()}{i + 1:02d}'
        pk = packet(M, asset, d, blind=(track == 'blind')); pk['case'] = cid
        if track == 'honest': pk['headlines_7d'] = headlines(asset, d)
        packets.append(pk)
        rule = A.p_sp_noeuph(f, dict(stages=len(H.stages(M['sig'], [x for x in sorted(M['px_btc']) if d - 730 <= x < d], M['px_btc'], 'ordered'))))
        base = dict(rule=rule, live=live_mix(M, d), hold=dict(spot=1), lend=dict(lend=1))
        res = {n: {h: outcome(M, asset, d, m, h) for h in (30, 90)} for n, m in base.items()}
        best = {h: max(outcome(M, asset, d, {s: 1}, h) or -9 for s in SLEEVES) for h in (30, 90)}
        key.append(dict(case=cid, asset=asset, date=BS.date(d), day=d, baselines=res, best_single=best,
                        sleeves={h: {s: outcome(M, asset, d, {s: 1}, h) for s in SLEEVES} for h in (30, 90)}))
    json.dump(packets, open(os.path.join(OUT, f'{track}_packets.json'), 'w'))
    json.dump(key, open(os.path.join(OUT, f'{track}_key.json'), 'w'), indent=0)
    print(f'{len(packets)} {track} cases written to {OUT}')


def headlines(asset, d, n=12):
    """Top GDELT headlines in the 7 days before the decision day (slow: GDELT allows one request per 5+ seconds)."""
    f = os.path.join(OUT, f'hl_{asset}_{d}.json')
    if os.path.exists(f): return json.load(open(f))
    q = urllib.parse.quote('solana' if asset == 'sol' else '(bitcoin OR crypto)')
    s, e = time.strftime('%Y%m%d000000', time.gmtime((d - 7) * 86400)), time.strftime('%Y%m%d000000', time.gmtime(d * 86400))
    for a in range(6):
        time.sleep(20 * (a + 1))
        out = subprocess.run(['curl', '-s', '-m', '60', '-A', 'Mozilla/5.0', f'https://api.gdeltproject.org/api/v2/doc/doc?query={q}%20sourcelang:english&mode=artlist&format=json&maxrecords=40&sort=hybridrel&startdatetime={s}&enddatetime={e}'],
                             capture_output=True, text=True).stdout
        try:
            arts = json.loads(out).get('articles') or []
            seen, hl = set(), []
            for x in arts:
                t = x.get('title', '').strip()
                if t and t.lower()[:50] not in seen: seen.add(t.lower()[:50]); hl.append(f"{x.get('seendate', '')[:8]} {x.get('domain', '')}: {t}")
            json.dump(hl[:n], open(f, 'w')); return hl[:n]
        except Exception:
            continue
    return []


GUIDE = """You are the decision-maker for one long-term crypto book (paper money). For each case you see the market as it
was on one day, and nothing after it. Decide how to split the book for the next 30-90 days between:
  spot  = the coin itself, staked (earns staking_apy)
  hedge = coin + an equal short: no price exposure, earns staking + funding (funding_annualized_7d: positive = shorts are paid)
  lend  = USDC lending (usdc_lending_apy)
  lp    = full-range coin-USDC pool: half the price exposure, loses a little in big moves, earns lp_fee_apy
Fractions must add to 1. Goal: end with the most dollars; avoid big losses in bear markets, but holding cash or hedges
through a bull market is also a loss.

What our research found over 2018-2026 (median move over the next 90 days after a signal; small samples):
  - Extreme greed (>= 80) was followed by MORE gains (+28-30%): euphoria is momentum, not a sell signal.
  - Peak fear (<= 15) with price 50%+ under its 1-year high: -5% to -6%. Panic lows come early.
  - Bad-news bursts (news tone a point under its 90-day norm): +19-25%. Bad news tended to mark dips.
  - Public attention collapsing (<= 0.6x its yearly median): -15%, up only 19% of the time. Bears drag on.
  - News volume 2x normal on an alt: -16%.
  - Price above BOTH the 50-day and 200-day averages: holding the coin beat hedging; below them: hedging or lending
    protected the book.
Data notes: prices are an index (decision day = 100); weekly lists run oldest -> newest; None = no data.
news_volume/attention are ratios to their past-year median (1.0 = normal). news_tone is the 7-day average tone minus
the 90-day average (negative = news worse than usual).

Reply with ONLY a JSON list, one object per case:
{"case": "...", "spot": 0.0, "hedge": 0.0, "lend": 0.0, "lp": 0.0, "confidence": 1-5,
 "reason": "one sentence", "guess_period": "which asset and month/year you think this is, or 'unknown'"}
Do not use any tools. Judge only from the data given."""


def prompt(track, i, n):
    P = json.load(open(os.path.join(OUT, f'{track}_packets.json')))[i:i + n]
    return GUIDE + '\n\nCASES:\n' + '\n'.join(json.dumps(p, separators=(',', ':')) for p in P)


def run(track, size=9):
    """Send every batch to a fresh Claude worker started with NO tools (claude -p --tools "" in an empty folder, no MCP
    servers): it sees only the prompt, so it cannot look anything up. Answers -> data/blind/<track>_answers.json."""
    P = json.load(open(os.path.join(OUT, f'{track}_packets.json'))); ans, meta = [], []
    empty = os.path.join(OUT, 'empty'); os.makedirs(empty, exist_ok=True)
    for i in range(0, len(P), size):
        for attempt in range(3):
            r = subprocess.run(['claude', '-p', '--tools', '', '--strict-mcp-config', '--output-format', 'json'], input=prompt(track, i, size),
                               capture_output=True, text=True, cwd=empty, timeout=900)
            try:
                o = json.loads(r.stdout); txt = o['result']; u = o.get('usage', {}).get('server_tool_use', {})
                a = json.loads(txt[txt.index('['):txt.rindex(']') + 1])
                ans += a; meta.append(dict(batch=i, n=len(a), web=u, cost=o.get('total_cost_usd'))); print(f'batch {i}: {len(a)} answers, server tools {u}'); break
            except Exception as e:
                print(f'batch {i} attempt {attempt}: {e}; {r.stdout[:200]} {r.stderr[:200]}')
    json.dump(ans, open(os.path.join(OUT, f'{track}_answers.json'), 'w'), indent=0)
    json.dump(meta, open(os.path.join(OUT, f'{track}_runs.json'), 'w'), indent=0)


def score(track):
    key = {k['case']: k for k in json.load(open(os.path.join(OUT, f'{track}_key.json')))}
    ans = json.load(open(os.path.join(OUT, f'{track}_answers.json')))
    rows = []
    for a in ans:
        k = key.get(a['case'])
        if not k: continue
        tot = sum(a.get(s, 0) for s in SLEEVES) or 1
        mix = {s: a.get(s, 0) / tot for s in SLEEVES}
        g = a.get('guess_period', 'unknown').lower()
        yr = k['date'][:4]
        recog = g != 'unknown' and yr in g and k['asset'] in g.replace('bitcoin', 'btc').replace('solana', 'sol')
        r = {h: (sum(mix[s] * k['sleeves'][str(h)][s] for s in SLEEVES) if k['sleeves'][str(h)]['spot'] is not None else None) for h in (30, 90)}
        rows.append(dict(case=a['case'], asset=k['asset'], date=k['date'], mix=mix, r=r, k=k, recog=recog, conf=a.get('confidence'), reason=a.get('reason', '')))
    H_ = lambda d, h: d[str(h)] if str(h) in d else d[h]
    for label, sub in (('all cases', rows), ('not recognised', [r for r in rows if not r['recog']]), ('recognised period', [r for r in rows if r['recog']])):
        if not sub: continue
        print(f"\n{label}: {len(sub)} cases")
        for h in (30, 90):
            ok = [r for r in sub if r['r'][h] is not None]
            if not ok: continue
            m = lambda xs: statistics.mean(xs) * 100
            w = [r['r'][h] for r in ok]
            print(f"  next {h}d: worker avg {m(w):+6.1f}%  | our rule {m([H_(r['k']['baselines']['rule'], h) for r in ok]):+6.1f}%  live mix {m([H_(r['k']['baselines']['live'], h) for r in ok]):+6.1f}%  "
                  f"hold {m([H_(r['k']['baselines']['hold'], h) for r in ok]):+6.1f}%  lend {m([H_(r['k']['baselines']['lend'], h) for r in ok]):+6.1f}%  best-in-hindsight {m([H_(r['k']['best_single'], h) for r in ok]):+6.1f}%")
            print(f"            worker beat our rule in {sum(r['r'][h] > H_(r['k']['baselines']['rule'], h) + 1e-9 for r in ok)}/{len(ok)}, "
                  f"beat holding in {sum(r['r'][h] > H_(r['k']['baselines']['hold'], h) for r in ok)}/{len(ok)}; worst case worker {min(w) * 100:+.1f}% vs rule {min(H_(r['k']['baselines']['rule'], h) for r in ok) * 100:+.1f}%")
    print('\nper case (90d):')
    for r in sorted(rows, key=lambda r: r['date']):
        k = r['k']; b = k['baselines']
        print(f"  {r['case']} {r['asset'].upper()} {r['date']}{' (recognised)' if r['recog'] else ''}: worker " +
              '/'.join(f"{s} {r['mix'][s] * 100:.0f}" for s in SLEEVES if r['mix'][s] > 0.004) +
              f" -> {r['r'][90] * 100:+.1f}%  rule {H_(b['rule'], 90) * 100:+.1f}%  hold {H_(b['hold'], 90) * 100:+.1f}%  | {r['reason'][:90]}"
              if H_(b['rule'], 90) is not None else f"  {r['case']} {r['date']}: 90d not reached yet")


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'make': make(sys.argv[2] if len(sys.argv) > 2 else 'blind')
    elif cmd == 'prompt': print(prompt(sys.argv[2], int(sys.argv[3]), int(sys.argv[4])))
    elif cmd == 'score': score(sys.argv[2])
    elif cmd == 'run': run(sys.argv[2])
