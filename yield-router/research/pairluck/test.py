"""Question 139. python3 test.py <folder>   (in yield-router)"""
import json, os, random, sys, time
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'); sys.path.insert(0, B); import chip_pairs as C
W = sys.argv[1]; H = {n: {int(t): p for t, p in json.load(open(f'{W}/{n}.json')).items()} for n in C.COINS}; LIVE = json.load(open(B + '/live/chip_pairs.json')); C.funding = lambda *a: 0.0; C.note_trade = lambda *a, **k: None; C.STEP = {}; g = lambda t: time.strftime('%m-%d %H:%M', time.gmtime(t)); END = max(max(h) for h in H.values()) + 3600
def replay(key, t0, t1):
    L = LIVE[key]; cost = L['costs'] / L['traded']; S, V = {}, {}; names = C.BOOKS[key][3]
    for now in range(t0, t1 + 1, 3600):
        m = {n: (H[n][now - 3600], 0.0, cost, True) for n in names if now - 3600 in H[n]}
        C.run(S, key, now, m, H)
        if key in S: V[now] = S[key]['val']
    return V, S[key]
R = {}
for key in ('chip pairs', 'cloud pairs', 'asia pairs'):
    L = LIVE[key]; t0, t1 = L['start'], min(L['last_t'] // 3600 * 3600, END); v, s = replay(key, t0, t1); live = L['val'] - L['funding']; print(f"{key}: live {g(t0)} to {g(t1)} {live - 1000:+.2f} without funding, rule on the same hours {s['val'] - 1000:+.2f}; opened {L['opened']} / {s['opened']}, cost per $ {1e4 * L['costs'] / L['traded']:.1f} bp")
    first = sorted(min(H[n]) for n in C.BOOKS[key][3])[1] + 26 * 3600; v, s = replay(key, first, 1798430400); T = sorted(v); h = (t1 - t0) // 3600; r = {a: v[a + h * 3600] / v[a] - 1 for a in T if a + h * 3600 in v}; days = (T[-1] - T[0]) / 86400; mean = (v[T[-1]] / v[T[0]] - 1) / len(T) * h; x = live / 1000 - 1; q = list(r.values())
    print(f"   replay {g(T[0])} to {g(T[-1])}: {s['val'] - 1000:+.0f} $ in {days:.0f} days ({(s['val'] - 1000) / days:+.2f} a day), stopped {s['stopped']}; stretches of {h} h: average {sum(q) / len(q):+.2%}, as bad as live {sum(a <= x for a in q) / len(q):.1%}; with an average of zero {sum(a - sum(q) / len(q) <= x for a in q) / len(q):.1%}"); R[key] = (v, x, h)
h = min(x[2] for x in R.values()); K = set.intersection(*(set(x[0]) for x in R.values())); q = [sum(x[0][a + h * 3600] / x[0][a] - 1 for x in R.values()) / 3 for a in sorted(K) if a + h * 3600 in K]; x = sum(a[1] for a in R.values()) / 3; m = sum(q) / len(q)
print(f'together: live {x:+.2%}; {len(q)} stretches of {h} h: average {m:+.2%}, as bad {sum(a <= x for a in q) / len(q):.1%}; with an average of zero {sum(a - m <= x for a in q) / len(q):.1%}; by half:', [f'{sum(a <= x for a in z) / len(z):.1%}' for z in (q[:len(q) // 2], q[len(q) // 2:])])
