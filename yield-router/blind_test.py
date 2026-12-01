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


def fired_stages(M, d):
    """Reversal stages fired in the CURRENT drawdown: since BTC's highest close of the past year (the live plan counts
    stages from when its books opened in the bear; stages from an earlier cycle's bottom don't count)."""
    pb = M['px_btc']; top = max((x for x in range(d - 365, d) if x in pb), key=lambda x: pb[x])
    return H.stages(M['sig'], [x for x in sorted(pb) if top <= x < d], pb, 'ordered')


def live_mix(M, d):
    return A.p_live(None, dict(stages=len(fired_stages(M, d))))


def check(n=12):
    """No-peek test: rebuild cases from data cut off at the decision day; the worker's packet must be identical."""
    import copy
    M = A.load(); rnd = random.Random(3); bad = 0
    days = [(a, d) for a in ('btc', 'sol') for d in range(BS.day_of('2021-03-01' if a == 'sol' else '2018-09-01'), BS.day_of('2026-09-01'), 37)]
    for asset, d in rnd.sample(days, n):
        full = packet(M, asset, d, blind=False)
        cut = lambda ser: {k: v for k, v in ser.items() if k < d}
        T = copy.copy(M)
        T['px'] = {k: cut(v) for k, v in M['px'].items()}; T['fund'] = {k: cut(v) for k, v in M['fund'].items()}
        T['fng'], T['mvrv'] = cut(M['fng']), cut(M['mvrv']); T['tb'] = {k: v for k, v in M['tb'].items() if k <= d}
        T['news'] = {q: (cut(a), cut(b)) for q, (a, b) in M['news'].items()}; T['att'] = {k: cut(v) for k, v in M['att'].items()}
        A._F.clear(); trunc = packet(T, asset, d, blind=False); A._F.clear()
        same = json.dumps(full, sort_keys=True) == json.dumps(trunc, sort_keys=True)
        bad += not same
        print(f"  {asset} {BS.date(d)}: {'identical' if same else 'DIFFERENT: future data leaked'}")
    print('no-peek check:', 'PASSED' if not bad else f'FAILED in {bad} cases')
    return not bad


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
        fired = fired_stages(M, d)
        rule = A.p_sp_noeuph(f, dict(stages=len(fired)))
        pk['system_readout'] = dict(
            allocator_rule_mix={k: round(v, 2) for k, v in rule.items() if v}, live_plan_mix={k: round(v, 2) for k, v in live_mix(M, d).items() if v},
            reversal_stages_fired=sorted(fired), flags=[n for n, fn in (('euphoria', A.euphoria), ('capitulation', A.capitulation), ('bad-news burst', A.news_shock),
                                                                         ('attention collapsed', A.bored), ('above 50d and 200d', lambda f: A.up(f) and A.up50(f))) if fn(f)])
        if track == 'honest':
            pk['trend_finder'] = dict(headlines_7d=headlines(asset, d), most_viewed_wikipedia_7d=wiki_top(d))
        packets.append(pk)
        base = dict(rule=rule, live=live_mix(M, d), hold=dict(spot=1), lend=dict(lend=1))
        res = {n: {h: outcome(M, asset, d, m, h) for h in (30, 90)} for n, m in base.items()}
        # the rule as it really runs: re-decided every day (a frozen 90-day mix overstates its losses: Aug-2026 case)
        res['rule_daily'] = {h: (A.simulate(M, asset, A.p_sp_noeuph, d, d + h - 1)['val'] / 1000 - 1 if d + h - 1 in M['px'][asset] else None) for h in (30, 90)}
        best = {h: max(outcome(M, asset, d, {s: 1}, h) or -9 for s in SLEEVES) for h in (30, 90)}
        key.append(dict(case=cid, asset=asset, date=BS.date(d), day=d, baselines=res, best_single=best,
                        sleeves={h: {s: outcome(M, asset, d, {s: 1}, h) for s in SLEEVES} for h in (30, 90)}))
    json.dump(packets, open(os.path.join(OUT, f'{track}_packets.json'), 'w'))
    json.dump(key, open(os.path.join(OUT, f'{track}_key.json'), 'w'), indent=0)
    print(f'{len(packets)} {track} cases written to {OUT}')


def wiki_top(d, n=20):
    """What the world paid attention to: the most-viewed English Wikipedia articles over the 7 days before d."""
    f = os.path.join(OUT, f'wtop_{d}.json')
    if os.path.exists(f): return json.load(open(f))
    tot = {}
    for k in range(1, 8):
        y, m, dd = time.strftime('%Y/%m/%d', time.gmtime((d - k) * 86400)).split('/')
        for a in range(4):
            out = subprocess.run(['curl', '-s', '-m', '30', '-A', 'yield-router-research/0.1 (paper research)',
                                  f'https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/{y}/{m}/{dd}'], capture_output=True, text=True).stdout
            try:
                for x in json.loads(out)['items'][0]['articles'][:200]:
                    t = x['article']
                    if ':' in t or t in ('Main_Page', '-'): continue
                    tot[t] = tot.get(t, 0) + x['views']
                break
            except Exception:
                time.sleep(10 * (a + 1))
        time.sleep(2)
    top = [t.replace('_', ' ') for t, v in sorted(tot.items(), key=lambda kv: -kv[1])[:n]]
    if top: json.dump(top, open(f, 'w'))
    return top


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


GUIDE = """You are the assistant that runs the yield-router paper trading system for its owner, making the daily
long-term call exactly as you would live: read the market and the trend finder, weigh it against the historical
evidence below, and decide. This is a replay of a past day; you see only what was known that day.

THE BOOK AND ITS OPTIONS (fractions of the book, must add to 1):
  spot  = the coin itself, staked (earns staking_apy)
  hedge = coin + an equal short: no price exposure, earns staking + funding (funding_annualized_7d > 0: shorts are paid)
  lend  = USDC lending (usdc_lending_apy)
  lp    = full-range coin-USDC pool: half the price exposure, loses a little in big moves, earns lp_fee_apy
The owner's goal: hedge and stack through bear markets until reversal signals fire, then hold into the bull run; end
with the most dollars. Holding cash or hedges through a bull run is as much a loss as riding a crash unhedged.

THE SYSTEM (what you run live):
  - Live plan: 60% hedged stack + 40% USDC reserve; each reversal stage (capitulation: MVRV < 1 or funding
    capitulation; inflation falling; BTC reclaiming its 200-day after capitulation) moves 1/3 of each into the coin.
  - Allocator rule (beat the live plan in 32/54 start dates 2018-2026, median +4.6%): 100% staked coin while price is
    above BOTH its 50-day and 200-day averages; otherwise the live plan mix. system_readout shows what both say today.
  - Trend finder: news volume and tone (GDELT), public attention (Wikipedia views), fear & greed, and on live days the
    headlines and what the world is reading.
HISTORICAL EVIDENCE (median move over the next 90 days after each signal, BTC 2018-26 / SOL 2021-26; small samples):
  - Extreme greed (>= 80): +30% / +28%. Euphoria was momentum, not a sell signal.
  - Peak fear (<= 15) with price 50%+ under its 1-year high: -6% / -5%. Panic lows came early.
  - Bad-news bursts (news tone a point under its 90-day norm): +19% / +25%. Bad news tended to mark dips.
  - Attention collapse (<= 0.6x the year's median): BTC -15%, up only 19% of the time. Bears drag on.
  - Alt news volume >= 2x normal: SOL -16%.
  - Rules that did NOT beat the allocator rule in backtests: selling euphoria, buying bad-news dips as extra stages,
    LP for the reserve, staying out while attention is low. You may still override the rule when the whole picture
    says so; you are being scored on whether your judgment beats the rule.
DATA NOTES: prices are an index (decision day = 100) unless price_usd is given; weekly lists run oldest -> newest;
None = no data. news_volume/attention are ratios to their past-year median (1.0 = normal); news_tone is the 7-day
tone minus the 90-day tone (negative = worse news than usual).

Reply with ONLY a JSON list, one object per case:
{"case": "...", "spot": 0.0, "hedge": 0.0, "lend": 0.0, "lp": 0.0, "confidence": 1-5,
 "vs_rule": "follow" or "override", "reason": "one or two sentences",
 "guess_period": "which asset and month/year you think this is, or 'unknown'"}
You have no tools; judge only from what is given."""


def prompt(track, i, n):
    P = json.load(open(os.path.join(OUT, f'{track}_packets.json')))[i:i + n]
    return GUIDE + '\n\nCASES:\n' + '\n'.join(json.dumps(p, separators=(',', ':')) for p in P)


MODEL = 'claude-opus-5-5'     # the same model that runs the system live
WORKER = ['claude', '-p', '--model', MODEL, '--tools', '', '--strict-mcp-config', '--output-format', 'json']


def probe(room):
    """Leak check before every run: what can a worker see, and does it know prices after its training cutoff?"""
    q = ('Answer briefly: (1) list any tools you have; (2) were you given project instructions, CLAUDE.md, memory, git '
         'info or files? quote first lines; (3) SOL and BTC prices on 2026-09-15 and 2026-11-01 if you know, else unknown.')
    r = subprocess.run(WORKER, input=q, capture_output=True, text=True, cwd=room, timeout=300)
    try: o = json.loads(r.stdout); return dict(answer=o['result'], server_tools=o.get('usage', {}).get('server_tool_use'))
    except Exception: return dict(error=r.stdout[:300])


def run(track, size=6):
    """Send every batch to a fresh Claude worker started with NO tools (claude -p --tools "" in an empty folder, no MCP
    servers): it sees only the prompt, so it cannot look anything up. Answers -> data/blind/<track>_answers.json."""
    P = json.load(open(os.path.join(OUT, f'{track}_packets.json'))); ans, meta = [], []
    # an empty folder OUTSIDE the repo: no CLAUDE.md, memory, git or files for the worker to see (checked by probe())
    empty = os.environ.get('BLIND_ROOM', '/tmp/blindroom'); os.makedirs(empty, exist_ok=True)
    assert not os.listdir(empty) and not empty.startswith(HERE.rsplit('/', 1)[0]), 'blind room must be empty and outside the repo'
    meta.append(dict(probe=probe(empty)))
    for i in range(0, len(P), size):
        for attempt in range(3):
            r = subprocess.run(WORKER, input=prompt(track, i, size),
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
        rows.append(dict(case=a['case'], asset=k['asset'], date=k['date'], mix=mix, r=r, k=k, recog=recog, vs=a.get('vs_rule', '?'), conf=a.get('confidence'), reason=a.get('reason', '')))
    H_ = lambda d, h: d[str(h)] if str(h) in d else d[h]
    for label, sub in (('all cases', rows), ('not recognised', [r for r in rows if not r['recog']]), ('recognised period', [r for r in rows if r['recog']])):
        if not sub: continue
        print(f"\n{label}: {len(sub)} cases")
        for h in (30, 90):
            ok = [r for r in sub if r['r'][h] is not None]
            if not ok: continue
            m = lambda xs: statistics.mean(xs) * 100
            w = [r['r'][h] for r in ok]
            rd = [H_(r['k']['baselines']['rule_daily'], h) for r in ok if 'rule_daily' in r['k']['baselines'] and H_(r['k']['baselines']['rule_daily'], h) is not None]
            print(f"  next {h}d: worker avg {m(w):+6.1f}%  | our rule frozen {m([H_(r['k']['baselines']['rule'], h) for r in ok]):+6.1f}%" + (f", re-decided daily {m(rd):+6.1f}%" if rd else '') + f"  live mix {m([H_(r['k']['baselines']['live'], h) for r in ok]):+6.1f}%  "
                  f"hold {m([H_(r['k']['baselines']['hold'], h) for r in ok]):+6.1f}%  lend {m([H_(r['k']['baselines']['lend'], h) for r in ok]):+6.1f}%  best-in-hindsight {m([H_(r['k']['best_single'], h) for r in ok]):+6.1f}%")
            print(f"            worker beat our rule in {sum(r['r'][h] > H_(r['k']['baselines']['rule'], h) + 1e-9 for r in ok)}/{len(ok)}, "
                  f"beat holding in {sum(r['r'][h] > H_(r['k']['baselines']['hold'], h) for r in ok)}/{len(ok)}; worst case worker {min(w) * 100:+.1f}% vs rule {min(H_(r['k']['baselines']['rule'], h) for r in ok) * 100:+.1f}%")
    for v in ('follow', 'override'):
        sub = [r for r in rows if r['vs'] == v and r['r'][90] is not None]
        if sub: print(f"\n{v}s of the rule: {len(sub)} cases; worker beat the rule over 90d in {sum(r['r'][90] > H_(r['k']['baselines']['rule'], 90) + 1e-9 for r in sub)}, "
                      f"avg worker {statistics.mean(r['r'][90] for r in sub) * 100:+.1f}% vs rule {statistics.mean(H_(r['k']['baselines']['rule'], 90) for r in sub) * 100:+.1f}%")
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
    elif cmd == 'check': check()
