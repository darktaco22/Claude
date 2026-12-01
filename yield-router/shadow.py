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
}


def load():
    try: return json.load(open(STATE))
    except Exception: return {}


def save(S):
    os.makedirs(OUT, exist_ok=True); json.dump(S, open(STATE, 'w'), indent=0)


def _new_var(V):
    return dict(state='wait' if V.get('dip') else 'open', base=None, realized=0.0, left=1.0, peak=0.0, half=False, result=None, exit=None)


def add(S, key, info, buy_fill):
    """Start a shadow for signal `key` (mint). info: sym, kind, tags. buy_fill: dict(units, price) from a Jupiter quote."""
    if key in S or not buy_fill: return
    S[key] = dict(info, t=time.time(), units=buy_fill['units'], entry=buy_fill['price'], path=[],
                  v={n: _new_var(V) for n, V in VARIANTS.items()})


def _step(V, x, ret, age_h):
    """Advance one variant given the position's return vs the signal price (ret) at age_h hours."""
    if x['result'] is not None: return
    if x['state'] == 'wait':
        if ret <= -V['dip']:
            x['state'] = 'open'; x['base'] = 1 + ret             # bought on the dip
        elif age_h >= V['wait_h']:
            x['result'] = 0.0; x['exit'] = 'no dip, skipped'
        return
    base = x['base'] or 1.0
    r = (1 + ret) / base - 1                                       # return vs this variant's entry
    x['peak'] = max(x['peak'], r)
    if not x['half'] and r >= V['t1']:
        x['realized'] += V['frac'] * r; x['left'] -= V['frac']; x['half'] = True
        if x['left'] <= 1e-9: x['result'] = x['realized'] - FEE; x['exit'] = f'all at +{V["t1"] * 100:.0f}%'; return
    if x['half']:
        stop = max(0.0, x['peak'] - V['trail'] * (1 + x['peak'])) if V['trail'] else 0.0   # trail off the peak, never below entry
        if r <= stop:
            x['result'] = x['realized'] + x['left'] * r - FEE; x['exit'] = 'trail' if V['trail'] else 'stop at entry'; return
        if V['t2'] and r >= V['t2']:
            x['result'] = x['realized'] + x['left'] * r - FEE; x['exit'] = 'second target'; return
    elif r <= V['stop']:
        x['result'] = x['left'] * r - FEE; x['exit'] = 'stop'; return
    if age_h >= V['max_h']:
        x['result'] = x['realized'] + x['left'] * r - FEE; x['exit'] = 'time'


def update(S, sell_value):
    """Price every open shadow once (sell_value(mint, units) -> (usd, impact)) and step all variants."""
    for key in list(S):
        s = S[key]; age_h = (time.time() - s['t']) / 3600
        usd, _ = sell_value(key, s['units'])
        if usd is None:
            s['misses'] = s.get('misses', 0) + 1
            if s['misses'] < 30 and age_h < 49: continue
            usd = 0.0                                              # no route for an hour: treat as rugged
        else:
            s['misses'] = 0
        ret = usd / 50.0 - 1
        s['path'] = (s['path'] + [[round(age_h, 3), round(ret, 4)]])[-2000:]
        for n, V in VARIANTS.items(): _step(V, s['v'][n], ret, age_h)
        if all(x['result'] is not None for x in s['v'].values()):
            os.makedirs(OUT, exist_ok=True)
            with open(RESULTS, 'a') as f:
                f.write(json.dumps(dict(key=key, sym=s['sym'], kind=s['kind'], t=s['t'], tags=s.get('tags', {}),
                                        results={n: [round(x['result'], 4), x['exit']] for n, x in s['v'].items()})) + '\n')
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


if __name__ == '__main__':
    import sys
    print(report(tag=sys.argv[1] if len(sys.argv) > 1 else None))
    rows = [json.loads(l) for l in open(RESULTS)] if os.path.exists(RESULTS) else []
    for t in ('chg1h_up', 'chg24h_under_150', 'link_name', 'link_mention', 'revival', 'passed', 'near_miss'):
        sub = [r for r in rows if r['tags'].get(t)]
        if sub:
            a = [r['results']['live: -25 / half +25 / +50 / 24h'][0] for r in sub]
            print(f"  tag {t:18} n={len(sub):3}  live-rule avg {sum(a) / len(a) * 100:+6.1f}%")
