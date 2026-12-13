"""Shadow books for the live paper trader: every signal is followed under several rule sets at once, on the same live
Jupiter prices, so we learn which stop / target / entry rule works without waiting for the real book to trade each one.

Each shadow is $50 of the coin, priced with a Jupiter quote at the signal (same as a real entry). Every check, one sell
quote for that $50 position gives the return path; each variant applies its own exits to that path. A pullback variant
waits for a dip before 'buying'. Tags record which entry filters the signal passed, so filters can be judged too.

State: live/shadow.json (open shadows). Finished results: live/shadow_results.jsonl (one line per shadow, all variants).
"""
import json, os, time

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'live')
STATE = os.path.join(OUT, 'shadow.json'); RESULTS = os.path.join(OUT, 'shadow_results.jsonl')
FEE = 0.05 / 50 * 2          # two $0.05 swaps on $50

# name: stop, first target, share sold there, second target or trail (fraction off the peak), max hours, pullback entry
VARIANTS = {
    'live: -25 / half +25 / +50 / 24h':  dict(stop=-0.25, t1=0.25, frac=0.5, t2=0.50, trail=None, max_h=24),
    'stop -15':                          dict(stop=-0.15, t1=0.25, frac=0.5, t2=0.50, trail=None, max_h=24),
    'stop -35':                          dict(stop=-0.35, t1=0.25, frac=0.5, t2=0.50, trail=None, max_h=24),
    'half +25, rest trails 10%':         dict(stop=-0.25, t1=0.25, frac=0.5, t2=None, trail=0.10, max_h=24),
    'half +15, rest +40':                dict(stop=-0.25, t1=0.15, frac=0.5, t2=0.40, trail=None, max_h=24),
    'all at +15, stop -15':              dict(stop=-0.15, t1=0.15, frac=1.0, t2=None, trail=None, max_h=24),
    'stop -20, half +25, trail 15%, 48h': dict(stop=-0.20, t1=0.25, frac=0.5, t2=None, trail=0.15, max_h=48),
    'pullback 10% then live rule':       dict(stop=-0.25, t1=0.25, frac=0.5, t2=0.50, trail=None, max_h=24, dip=0.10, wait_h=6),
    'hold 24h, no stop':                 dict(stop=-1.01, t1=99, frac=1.0, t2=None, trail=None, max_h=24),
    # owner 12-01 (BUFFETTCOIN): let the spike happen, then buy a set % under its real peak since the signal
    'buy 10% under the peak, live rule': dict(stop=-0.25, t1=0.25, frac=0.5, t2=0.50, trail=None, max_h=24, peak_dip=0.10, wait_h=12),
    'buy 20% under the peak, live rule': dict(stop=-0.25, t1=0.25, frac=0.5, t2=0.50, trail=None, max_h=24, peak_dip=0.20, wait_h=12),
    'buy 20% under the peak, trail 10%': dict(stop=-0.20, t1=0.25, frac=0.5, t2=None, trail=0.10, max_h=24, peak_dip=0.20, wait_h=12),
    # the viral watch's live rule (12-02): -25% stop, half at +25%, rest trails 12%, 24h
    'viral rule: -25 / half +25 / trail 12%': dict(stop=-0.25, t1=0.25, frac=0.5, t2=None, trail=0.12, max_h=24),
    # 12-03 stop-then-run (VAULT, PQC +12,523% and PqSC +429% after our stops; PQCWALLET +1,403% after we sold at +48%):
    # the live rule, but a quarter stays as a runner: out at -60%, or 30% under its best once it has doubled, or 48h
    'live + 1/4 runner after a stop':    dict(stop=-0.25, t1=0.25, frac=0.5, t2=0.50, trail=None, max_h=24, runner=0.25, runner_on='stop'),
    'live + 1/4 runner after any exit':  dict(stop=-0.25, t1=0.25, frac=0.5, t2=0.50, trail=None, max_h=24, runner=0.25, runner_on='any'),
    # owner 12-05: "if it's not going anywhere it should probably sell before the attention span runs short and price falls".
    # Live rule, plus: after N hours, if it never reached +10% and is under +5% now, sell (flat / fading coin).
    'live + sell if flat after 1h':      dict(stop=-0.25, t1=0.25, frac=0.5, t2=0.50, trail=None, max_h=24, stale_h=1, stale_peak=0.10, stale_band=0.05),
    'live + sell if flat after 2h':      dict(stop=-0.25, t1=0.25, frac=0.5, t2=0.50, trail=None, max_h=24, stale_h=2, stale_peak=0.10, stale_band=0.05),
    'live + sell if flat after 4h':      dict(stop=-0.25, t1=0.25, frac=0.5, t2=0.50, trail=None, max_h=24, stale_h=4, stale_peak=0.10, stale_band=0.05),
    'live + sell if flat after 8h':      dict(stop=-0.25, t1=0.25, frac=0.5, t2=0.50, trail=None, max_h=24, stale_h=8, stale_peak=0.10, stale_band=0.05),
}
RUNNER = dict(stop=-0.60, trail=0.30, arm=1.0, max_h=48)


def cap_tier(mcap):
    m = mcap or 0
    return 'micro (<$100k)' if m < 1e5 else 'small ($100k-1M)' if m < 1e6 else 'mid ($1-10M)' if m < 1e7 else 'large (>$10M)'


def news_tier(topic, score, viral_meme=False):
    """How strong the reason to buy is: no news (revival), a viral X post, a viral meme / social trend (Know Your Meme,
    or an X trend with >= 100k posts), or news on several source families."""
    if topic == 'revival': return 'revival (no news)'
    if topic == 'viral X post': return 'viral X post'
    if viral_meme: return 'viral meme / social trend'
    return 'strong news (score >= 14)' if (score or 0) >= 14 else 'news (score < 14)'


def segments(tags):
    """Every segment a signal belongs to; rules can be set per segment (plan.json flow_chaser.narrative_rules)."""
    out = [f"{k}:{tags[f]}" for k, f in (('cap', 'cap_tier'), ('news', 'news_tier')) if tags.get(f)]   # early shadows have no tiers
    if tags.get('topic_age_h') is not None: out.append(f"phase:{phase(tags['topic_age_h'])}")          # crowd phase (12-03)
    return out


def load():
    try: return json.load(open(STATE))
    except Exception: pass
    import backup                                      # restore the hourly backup instead of losing the open shadows (12-03)
    try: return json.load(open(STATE)) if backup.restore('shadow.json') else {}
    except Exception: return {}


def save(S):
    os.makedirs(OUT, exist_ok=True); import backup; backup.write_json(STATE, S, indent=0)   # atomic (12-03)


TOPIC_FIRST = {}          # set by live_paper each loop: topic -> first seen (for the crowd-phase tag)


def phase(h):
    return None if h is None else 'birth (<2h)' if h < 2 else 'rising (2-6h)' if h < 6 else 'crowd (6-24h)' if h < 24 else 'late (>1 day)'


def _new_var(V):
    return dict(state='wait' if V.get('dip') or V.get('peak_dip') else 'open', base=None, wpeak=0.0, realized=0.0, left=1.0, peak=0.0, half=False, result=None, exit=None)


def add(S, key, info, buy_fill):
    """Start a shadow for signal `key` (mint). info: sym, kind, tags. buy_fill: dict(units, price) from a Jupiter quote."""
    if key in S or not buy_fill: return
    tg = info.get('tags') or {}; tf = TOPIC_FIRST.get(tg.get('topic'))   # Homma crowd phase (owner 12-03): hours since the topic appeared
    if tf and 'topic_age_h' not in tg: info = dict(info, tags=dict(tg, topic_age_h=round((time.time() - tf) / 3600, 1)))
    S[key] = dict(info, t=time.time(), units=buy_fill['units'], entry=buy_fill['price'], path=[],
                  v={n: _new_var(V) for n, V in VARIANTS.items()})


def _step(V, x, ret, age_h):
    """Advance one variant given the position's return vs the signal price (ret) at age_h hours."""
    if x['result'] is not None: return
    if x['state'] == 'wait' and ret <= -0.9:                       # 12-08 fix: never 'buy' at a crash / no-route price of ~0
        x['result'] = 0.0; x['exit'] = 'crashed before entry, skipped'; return   # (ZCAT, KLED, STONK showed +97,000%)
    if x['state'] == 'wait' and V.get('peak_dip'):
        x['wpeak'] = max(x.get('wpeak', 0.0), ret)                    # highest price since the signal (as a return)
        if (1 + ret) <= (1 + x['wpeak']) * (1 - V['peak_dip']):
            x['state'] = 'open'; x['base'] = 1 + ret                  # bought peak_dip under the peak
        elif age_h >= V['wait_h']:
            x['result'] = 0.0; x['exit'] = 'no dip from the peak, skipped'
        return
    if x['state'] == 'wait':
        if ret <= -V['dip']:
            x['state'] = 'open'; x['base'] = 1 + ret             # bought on the dip
        elif age_h >= V['wait_h']:
            x['result'] = 0.0; x['exit'] = 'no dip, skipped'
        return
    base = x['base'] or 1.0
    r = (1 + ret) / base - 1                                       # return vs this variant's entry
    x['peak'] = max(x['peak'], r)
    if x['state'] == 'runner':                                     # the kept quarter (12-03)
        rp = x['rpeak'] = max(x.get('rpeak', r), r)
        if r <= RUNNER['stop'] or (rp >= RUNNER['arm'] and 1 + r <= (1 + rp) * (1 - RUNNER['trail'])) or age_h >= RUNNER['max_h']:
            x['result'] = x['realized'] + x['left'] * r - FEE; x['exit'] += ', runner out'
        return
    def end(why):                                                  # an exit; a runner variant keeps its quarter going
        if V.get('runner') and x['left'] > V['runner'] + 1e-9 and (V['runner_on'] == 'any' or why == 'stop') and age_h < RUNNER['max_h']:
            x['realized'] += (x['left'] - V['runner']) * r; x['left'] = V['runner']; x['state'] = 'runner'; x['rpeak'] = r; x['exit'] = why
        else:
            x['result'] = x['realized'] + x['left'] * r - FEE; x['exit'] = why
    if not x['half'] and r >= V['t1']:
        x['realized'] += V['frac'] * r; x['left'] -= V['frac']; x['half'] = True
        if x['left'] <= 1e-9: x['result'] = x['realized'] - FEE; x['exit'] = f'all at +{V["t1"] * 100:.0f}%'; return
    if x['half']:
        stop = max(0.0, x['peak'] - V['trail'] * (1 + x['peak'])) if V['trail'] else 0.0   # trail off the peak, never below entry
        if r <= stop:
            end('trail' if V['trail'] else 'stop at entry'); return
        if V['t2'] and r >= V['t2']:
            end('second target'); return
    elif r <= V['stop']:
        end('stop'); return
    elif V.get('stale_h') and age_h >= V['stale_h'] and x['peak'] < V['stale_peak'] and r < V['stale_band']:
        end(f"flat after {V['stale_h']}h"); return
    if age_h >= V['max_h']:
        end('time')


def replay(s):
    """Rebuild every variant from the stored path (used to repair a shadow after a bad reading is removed)."""
    s['v'] = {n: _new_var(V) for n, V in VARIANTS.items()}
    for age_h, ret in s['path']:
        for n, V in VARIANTS.items(): _step(V, s['v'][n], ret, age_h)


def update(S, sell_value):
    """Price every open shadow once (sell_value(mint, units) -> (usd, impact)) and step all variants."""
    for key in list(S):
        s = S[key]; age_h = (time.time() - s['t']) / 3600
        usd, _ = sell_value(key, s['units'])
        if usd is None:
            s['misses'] = s.get('misses', 0) + 1
            if s['misses'] < 30 and age_h < 49: continue
            usd = 0.0                                              # no route for an hour: treat as rugged
            for n, V in VARIANTS.items():                          # 12-08: rugged ends the shadow for every variant
                x = s['v'].setdefault(n, _new_var(V))
                if x['result'] is None:
                    x['result'] = (0.0 if x['state'] == 'wait' else x['realized'] - x['left'] - FEE)
                    x['exit'] = 'no route, rugged' + (' before entry' if x['state'] == 'wait' else '')
        else:
            s['misses'] = 0
        ret = usd / 50.0 - 1
        s['path'] = (s['path'] + [[round(age_h, 3), round(ret, 4)]])[-2000:]
        for n, V in VARIANTS.items(): _step(V, s['v'].setdefault(n, _new_var(V)), ret, age_h)   # variants added later join open shadows
        if all(x['result'] is not None for x in s['v'].values()):
            os.makedirs(OUT, exist_ok=True)
            with open(RESULTS, 'a') as f:
                f.write(json.dumps(dict(key=key, sym=s['sym'], kind=s['kind'], t=s['t'], tags=s.get('tags', {}),
                                        results={n: [round(x['result'], 4), x['exit']] for n, x in s['v'].items()},
                                        path=s['path'][::max(1, len(s['path']) // 150)])) + '\n')   # kept for hold-time studies (12-05)
            del S[key]


def report(path=RESULTS, tag=None):
    rows = [json.loads(l) for l in open(path)] if os.path.exists(path) else []
    if tag: rows = [r for r in rows if r['tags'].get(tag)]
    out = [f"Shadow results: {len(rows)} finished signals" + (f" with {tag}" if tag else '')]
    for n in VARIANTS:
        res = [r['results'][n][0] for r in rows if n in r['results']]
        if not res: continue
        won = sum(x > 0 for x in res)
        out.append(f"  {n:38} total {sum(res) * 50:+8.2f}$  avg {sum(res) / len(res) * 100:+6.1f}%  won {won}/{len(res)}")
    return '\n'.join(out)


def segment_report(path=RESULTS, min_n=20):
    """Each variant per segment, split into the first and second half of that segment's signals by time.
    QUALIFIES = at least min_n signals and better than the live rule in both halves."""
    rows = [json.loads(l) for l in open(path)] if os.path.exists(path) else []
    live = 'live: -25 / half +25 / +50 / 24h'; out, best = [], {}
    segs = sorted({sg for r in rows for sg in segments(r['tags'])})
    for sg in segs:
        sub = sorted([r for r in rows if sg in segments(r['tags'])], key=lambda r: r['t'])
        h = len(sub) // 2; A, B = sub[:h], sub[h:]
        avg = lambda rs, n: (lambda xs: sum(xs) / len(xs) if xs else 0)([r['results'][n][0] for r in rs if n in r['results']])
        out.append(f"{sg}  (n={len(sub)})")
        for n in VARIANTS:
            a, b = avg(A, n), avg(B, n)
            # 12-05 fix: judge each rule only on signals that carry it (rules added later had an empty first half
            # scored as 0% and 'beat' a losing live rule), compare with the live rule on those same signals,
            # and drop the single best coin so one runner can't carry it
            own = [r for r in sub if n in r['results'] and live in r['results']]
            hh = len(own) // 2; oA, oB = own[:hh], own[hh:]
            ok = (n != live and len(own) >= min_n and avg(oA, n) > avg(oA, live) and avg(oB, n) > avg(oB, live))
            if ok:
                gain = {}
                for r in own: gain[r['sym']] = gain.get(r['sym'], 0) + r['results'][n][0] - r['results'][live][0]
                ok = sum(gain.values()) - max(gain.values()) > 0
            if ok and (sg not in best or a + b > best[sg][1]): best[sg] = (n, a + b)
            out.append(f"   {n:38} avg {avg(sub, n) * 100:+6.1f}%   halves {a * 100:+6.1f}% / {b * 100:+6.1f}%" + ('   QUALIFIES' if ok else ''))
    return '\n'.join(out), {k: v[0] for k, v in best.items()}


if __name__ == '__main__':
    import sys
    if 'segments' in sys.argv:
        txt, best = segment_report(); print(txt); print('\nqualifying segment rules:', best or 'none yet'); sys.exit()
    print(report(tag=sys.argv[1] if len(sys.argv) > 1 else None))
    rows = [json.loads(l) for l in open(RESULTS)] if os.path.exists(RESULTS) else []
    for t in ('breaking', 'big', 'chg1h_up', 'chg24h_under_150', 'link_name', 'link_mention', 'revival', 'passed', 'near_miss', 'lesson_blocked'):
        sub = [r for r in rows if r['tags'].get(t)]
        if sub:
            a = [r['results']['live: -25 / half +25 / +50 / 24h'][0] for r in sub]
            print(f"  tag {t:18} n={len(sub):3}  live-rule avg {sum(a) / len(a) * 100:+6.1f}%")
