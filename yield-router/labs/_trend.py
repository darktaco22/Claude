"""Shared by the trend tests: closed daily candles (fetched once per run) and the trend rule of trend_book.py with its settings as arguments."""
import json, math, os, statistics, time
import short_pumps as SP

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); _C = {}


def legit():
    U = json.load(open(os.path.join(ROOT, 'rotation_universe.json')))
    return [c for c in dict.fromkeys(U['chains'] + U['crypto_business']) if c not in ('SOL', 'ZEC')]


def candles(names, days=60):
    """{coin: {day number: (close, $ volume)}}, closed days only; and the last closed day."""
    now = int(time.time() * 1000); today = now // 86400000
    for n in names:
        if _C.get(n, (0,))[0] == today: continue
        try: d = SP.post({"type": "candleSnapshot", "req": {"coin": n, "interval": "1d", "startTime": now - days * 86400000, "endTime": now}}, timeout=20)
        except Exception: d = None
        if isinstance(d, list) and d: _C[n] = (today, {c['t'] // 86400000: (float(c['c']), float(c['v']) * float(c['c'])) for c in d if c['t'] // 86400000 < today})
        time.sleep(0.9)
    return {n: _C[n][1] for n in names if _C.get(n, (0,))[0] == today}, today - 1


def weights(H, day, looks=(21, 28, 35, 42), target=0.20, max_gross=1.5, min_vol=2e6, cap=1.0):
    w, R = {}, {}
    for n, d in H.items():
        if any(day - k not in d for k in (0, *looks)): continue
        if sum(d[u][1] for u in range(day - 6, day + 1) if u in d) / 7 < min_vol: continue
        r = {u: d[u][0] / d[u - 1][0] - 1 for u in range(day - 29, day + 1) if u in d and u - 1 in d}
        if len(r) < 20: continue
        s = sum(1 if d[day][0] > d[day - k][0] else -1 for k in looks) / len(looks); v = statistics.pstdev(r.values())
        if s and v: w[n] = s / v; R[n] = r
    g = sum(map(abs, w.values()))
    if not g: return {}
    w = {n: max(-cap, min(cap, x / g)) for n, x in w.items()}
    port = [sum(x * R[n].get(u, 0) for n, x in w.items()) for u in range(day - 29, day + 1)]
    vol = statistics.pstdev(port) * math.sqrt(365); k = min(max_gross, target / vol) if vol else 0
    return {n: x * k for n, x in w.items()}
