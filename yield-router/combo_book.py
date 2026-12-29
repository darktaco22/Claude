"""Everything on one $1,000 (12-28; the owner judges by one $1,000 account): PAPER, follows the hourly returns of the proven and tested books at fixed sizes,
as one cross-margined account would. The trend rule at full size, the chip pairs at 10% legs, the cloud pairs at 10% legs, the auto pairs at 0.7.
About 3.3x the money in positions at the average, long and short nearly equal. Test 07-13 to 11-30: +$6.59 a day, worst drop -9%; with half the edge gone
+$3.29, -12%. Only live days count. The books pay their own costs and funding. At 25% under its peak it stops for 90 days, then comes back at full size; the second stop is final (12-29). Run by live_paper.py; reads files only.
'all in one, careful' (12-28 evening): the same with half the pair money. On US stocks 2016 to 2026 the pair rule earned only a quarter of what 2026 shows (scratchpad
bots/oldpairs and verify/oldcheck.py). At that level the bold account makes +$1.7 a day with a 38% chance of a 25% drop within a year, the careful one +$1.1 with 4%.
'all in one, three parts' (12-29): the careful one plus the 'strong against weak stocks' account at full size, the first source that moves with neither (links -0.01 and -0.03).
Same days 2020-07 to 2026-03 (scratchpad/verify/joint3.py), $ a day per $1,000 / worst drop: without it +0.75 / -30%, with it +1.05 / -42%; 2023-26 +0.36 / -30% against +0.75 / -26%.
'all in one, five parts' (12-29 morning): the three parts plus half of 'slow trend, whole markets' and half of 'against the crowd', everything x 0.86 so that the risk stays the same. Both extra
sources missed the bar on their own; links with the others 0.0 to 0.24. Same days and same risk (scratchpad/verify/mix5.py): +1.42 / -35% against +1.05 / -42%, since 2024 +1.15 / -22% against +0.84 / -25%.
The mix was put together after seeing those years, so the live account has to prove it."""
import json, os, subprocess, time

HERE = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(HERE, 'live', 'combo.json')
W = {'trend book': 1.0, 'chip pairs': 1.0, 'cloud pairs': 0.5, 'auto pairs': 0.7}; CAP, KILL = 1000.0, 0.25
PAUSE, STOPS = 90 * 86400, 2     # after the first stop: 90 days in cash, then full size again; the second stop is final
BOOKS = {'all in one': (F, W), 'all in one, careful': (os.path.join(HERE, 'live', 'combo_careful.json'), {'trend book': 1.0, 'chip pairs': 0.5, 'cloud pairs': 0.25, 'auto pairs': 0.35}),
         'all in one, three parts': (os.path.join(HERE, 'live', 'combo_three.json'), {'trend book': 1.0, 'chip pairs': 0.5, 'cloud pairs': 0.25, 'auto pairs': 0.35, 'strong against weak stocks': 1.0}),
         'all in one, five parts': (os.path.join(HERE, 'live', 'combo_five.json'), {'trend book': 0.86, 'chip pairs': 0.43, 'cloud pairs': 0.215, 'auto pairs': 0.3, 'strong against weak stocks': 0.86,
                                                                                    'slow trend, whole markets': 0.43, 'against the crowd': 0.43})}
LABS = ('strong against weak stocks', 'slow trend, whole markets', 'against the crowd')


def load(name='all in one'): p = BOOKS[name][0]; return json.load(open(p)) if os.path.exists(p) else {}


def values():
    V = {}; j = lambda p: json.load(open(os.path.join(HERE, p))) if os.path.exists(os.path.join(HERE, p)) else {}
    for p in ('live/chip_pairs.json', 'live/auto_pairs.json'):
        for k, B in j(p).items():
            if k in W and isinstance(B, dict) and B.get('val'): V[k] = B['val']
    try:                                                     # the newest saved hourly run (audit.py fetches it every 15 min), else the local copy
        st = json.loads(subprocess.run(['git', 'show', 'origin/claude/exciting-ramanujan-n6kenn:yield-router/tracker_data/state.json'], cwd=HERE, capture_output=True, text=True, timeout=30).stdout)
    except Exception: st = j('tracker_data/state.json')
    t = (st.get('trend_book') or {}).get('val')              # a value that comes late is counted when it comes
    if t: V['trend book'] = t
    for k in LABS:
        m = ((st.get('labs') or {}).get(k) or {}).get('val')
        if m: V[k] = m
    return V


def tick():
    now = int(time.time()) // 3600 * 3600
    if time.time() - now < 420: return []            # 7 minutes past the hour: the books have made their step
    K = [k for k in BOOKS if load(k).get('last_t') != now]
    if not K: return []
    V = values(); return [n for k in K for n in run(k, V, now)]


def run(name, V, now):
    F, W = BOOKS[name]; B = load(name) or dict(start=now, val=CAP, peak=CAP, last={}, parts={}, stopped=None, log=[]); notes = []
    if B['stopped'] and B.get('stops', 1) < STOPS and now - B['stopped'] >= PAUSE:           # back in at full size after the pause (12-29, verify/stop5b.py)
        B['stopped'] = None; B['peak'] = B['val']; notes.append(f'[{name}] back in after the {PAUSE // 86400}-day pause')
    for k, v in V.items():
        if k not in W: continue
        a = B['last'].get(k); x = W[k] * (v / a - 1) if a else 0.0
        if abs(x) > 0.3: notes.append(f'[{name}] {k} jumped {v / a - 1:+.0%} in one step, not counted'); x = 0.0
        if not B['stopped']: d = B['val'] * x; B['parts'][k] = round(B['parts'].get(k, 0) + d, 4); B['step'] = B.get('step', 0) + d
        B['last'][k] = v
    B['val'] += B.pop('step', 0); B['peak'] = max(B['peak'], B['val']); B['last_t'] = now
    if not B['stopped'] and B['val'] < B['peak'] * (1 - KILL): B['stopped'] = now; B['stops'] = B.get('stops', 0) + 1; notes.append(f'[{name}] stopped {KILL:.0%} under its peak (stop {B["stops"]} of {STOPS})')
    B['log'] = (B['log'] + [[now, round(B['val'], 2)]])[-24 * 120:]; json.dump(B, open(F + '.tmp', 'w')); os.replace(F + '.tmp', F); return notes


def lines(name='all in one'):
    try: B = load(name)
    except Exception as e: return [f'State file unreadable ({e}).']
    if not B: return ['Not started yet.']
    d = max(1 / 24, (B['last_t'] - B['start']) / 86400)
    return [f"**${B['val']:,.2f}** from $1,000 ({B['val'] - CAP:+.2f} over {d:.1f} days). From: " + ', '.join(f'{k} ${v:+.2f}' for k, v in B['parts'].items()) + '.' + ('' if not B['stopped'] else ' **Stopped for good.**' if B.get('stops', 1) >= STOPS else time.strftime(' **Stopped, back in on %m-%d.**', time.gmtime(B['stopped'] + PAUSE)))]
