"""Replay the fast theme watch (live_paper.fast_watch) minute by minute on coins that ran, to see what it would have
caught, when, at what price, and with what result, and why it missed the rest.

Coins: tracker_data/runners.jsonl (daily post-mortem: +100% in 24h) plus any mints given on the command line.
For each: GeckoTerminal 1-minute candles of its biggest pool (last ~16h), the topics our scanner carried at the time
(live/ and tracker_data/ narrative_snapshots.jsonl), and the same trigger as live: a name stem of a top-25 topic,
+8% within 5 minutes, at most +150% in the last hour. Entry one minute after the trigger (30-second watch + list lag),
exits checked on 1-minute closes: stop -20%, half at +25%, rest trails 10% off its peak, 24h max.
Also replays the same entry with NO theme requirement (pure momentum), to measure what the theme gate costs or saves.
Limits: today's audit (mint/freeze, holders) is used for the safety checks; Jupiter's 5-minute lists can lag the chain.
  python3 fast_replay.py [mint ...]
"""
import json, os, re, sys, time, subprocess
import live_paper as L

HERE = os.path.dirname(os.path.abspath(__file__))


def get(url):
    for a in range(3):
        try: return json.loads(subprocess.run(['curl', '-s', '-m', '30', '-A', 'Mozilla/5.0', url], capture_output=True, text=True).stdout)
        except Exception: time.sleep(3 * (a + 1))
    return None


_INFO, _CANDLES = {}, {}   # cycle 12-12 09:33: one fetch per coin, shared by both arms (before, a failed fetch on one arm only
# flipped the comparison: TA +$182.68 landed on the gated arm at 08:03 and on the ungated arm at 09:33, 'no candle history' on the other)


def info(mint):
    if mint in _INFO: return _INFO[mint]
    _INFO[mint] = _info(mint)
    return _INFO[mint]


def _info(mint):
    d = get(f'https://api.dexscreener.com/tokens/v1/solana/{mint}') or []
    d = [x for x in d if isinstance(x, dict) and (x.get('baseToken') or {}).get('address') == mint] if isinstance(d, list) else []   # lab 12-14 11:03:
    if not d: return None                       # a pair where the coin is the QUOTE token is another coin's pool (wrong name and candles)
    p = sorted(d, key=lambda p: -((p.get('liquidity') or {}).get('usd') or 0))[0]
    return dict(pool=p['pairAddress'], name=p['baseToken'].get('name') or '', sym=p['baseToken'].get('symbol') or '', liq=(p.get('liquidity') or {}).get('usd') or 0)


def candles(pool):
    if pool in _CANDLES: return _CANDLES[pool]   # empty too: both arms must see the same data
    C = []
    for a in range(3):   # GeckoTerminal answers a rate limit with JSON and no data: wait and ask again
        d = get(f'https://api.geckoterminal.com/api/v2/networks/solana/pools/{pool}/ohlcv/minute?aggregate=1&limit=1000')
        try: C = sorted(d['data']['attributes']['ohlcv_list']); break
        except Exception: time.sleep(10 * (a + 1))
    _CANDLES[pool] = C
    return C


def topic_log():
    rows = []
    for p in (os.path.join(HERE, 'live', 'narrative_snapshots.jsonl'), os.path.join(HERE, 'tracker_data', 'narrative_snapshots.jsonl')):
        if os.path.exists(p):
            for l in open(p):
                try: r = json.loads(l); tp = r.get('topics') or list((r.get('topic_src') or {}).keys()); rows.append((r['t'], [x['topic'] if isinstance(x, dict) else x for x in tp]))
                except Exception: pass
    return sorted(rows)


def topics_at(log, t):
    prev = [x for x in log if x[0] <= t]
    return prev[-1][1][:25] if prev else []


def replay(mint, log, themed=True):
    i = info(mint)
    if not i: return dict(mint=mint, result='no pool data')
    C = candles(i['pool'])
    if len(C) < 70: return dict(mint=mint, sym=i['sym'], result='no candle history')
    trig = None; meaning = {}
    for k in range(5, len(C) - 1):
        t, o, h, l, c, v = C[k]
        c5 = c / C[k - 5][1] - 1
        c60 = c / C[max(0, k - 60)][1] - 1
        if c5 < 0.08 or c60 > 1.5: continue
        if themed:
            tps = topics_at(log, t); topic = L.theme_of(i['name'], i['sym'], L.stems(tps))
            if not topic and meaning is not None:          # as live: by meaning when the name has no topic stem
                key = tuple(tps[:40])
                if key not in meaning:
                    try:
                        import theme_linker
                        meaning[key] = theme_linker.link([dict(mint=mint, sym=i['sym'], name=i['name'])], [dict(topic=x) for x in tps[:40]]).get(mint)
                    except Exception: meaning[key] = None
                topic = meaning[key] and meaning[key][0]
        else: topic = 'none needed'
        if topic: trig = (k, topic, c5, c60); break
    if not trig:
        why = 'no theme match at the time' if themed and replay(mint, log, themed=False).get('entry') else 'never +8% in 5 minutes within +150% in the hour'
        return dict(mint=mint, sym=i['sym'], result='missed', why=why)
    k, topic, c5, c60 = trig
    e_t, e = C[k + 1][0], C[k + 1][1]
    half, peak, real = False, 0.0, 0.0
    for t, o, h, l, c, v in C[k + 1:]:
        r = c / e - 1
        if not half and r <= -0.20: return dict(mint=mint, sym=i['sym'], topic=topic, entry=time.strftime('%H:%M', time.gmtime(e_t)), result=f'stop -20% at {time.strftime("%H:%M", time.gmtime(t))}', usd=-10.0)
        if not half and r >= 0.25: half, peak, real = True, r, 0.5 * r; continue
        if half:
            peak = max(peak, r); st = max(0.0, peak - 0.10 * (1 + peak))
            if r <= st: return dict(mint=mint, sym=i['sym'], topic=topic, entry=time.strftime('%H:%M', time.gmtime(e_t)),
                                    result=f'half +25%, rest out {r * 100:+.0f}% (peak {peak * 100:+.0f}%) at {time.strftime("%H:%M", time.gmtime(t))}', usd=round(50 * (real + 0.5 * r), 2))
        if t - e_t >= 24 * 3600: break
    r = C[-1][4] / e - 1
    return dict(mint=mint, sym=i['sym'], topic=topic, entry=time.strftime('%H:%M', time.gmtime(e_t)), result=f'still open {r * 100:+.0f}%',
                usd=round(50 * (real + (0.5 if half else 1) * r), 2))


if __name__ == '__main__':
    mints = sys.argv[1:]
    if mints == ['today']:
        import runner_postmortem as RP
        mints = [r['mint'] for r in RP.todays_runners()]
    if not mints:
        p = os.path.join(HERE, 'tracker_data', 'runners.jsonl')
        mints = [json.loads(l)['mint'] for l in open(p)] if os.path.exists(p) else []
    log = topic_log(); tot = {True: 0.0, False: 0.0}
    for m in mints:
        for themed in (True, False):
            r = replay(m, log, themed); tot[themed] += r.get('usd') or 0
            print(f"{'theme gate' if themed else 'no gate   '} {r.get('sym', m[:6])!s:10} " + ' | '.join(f'{k}: {v}' for k, v in r.items() if k not in ('mint', 'sym')))
            time.sleep(2)
    print(f"\ntotal on $50 each: with theme gate ${tot[True]:+.2f}, without ${tot[False]:+.2f}")
