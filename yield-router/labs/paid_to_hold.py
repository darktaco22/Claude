"""12-29: get paid to hold, on whole markets only (stock indexes, metals, euro, yen; no oil or gas, whose funding is only the futures roll). Long the third with the lowest average
funding of the last 21 days, short the third with the highest, equal risk, sized to a 20% yearly swing, at most 3x, the average of the last 7 days' answers.
STATUS: picked AFTER the look at 2026-03-01 to 12-28 (scratchpad/bots/macrocarry, one of 14 cuts): +$0.85 a day per $1,000 there, worst drop -13%, chance above 0 97% before counting the cuts.
The same ranking over all stock markets failed (+0.05 to -0.40). So only the days from 12-29 on count. Paper test on its own $1,000, in no other account."""
import math, statistics, time
import short_pumps as SP
from labs import _trend as T
NAME, EVERY, COST = 'paid to hold, whole markets', 24, 0.0004
TEXT = 'Buys the indexes, metals and currencies whose holders are paid most (or pay least) on Hyperliquid and shorts the ones that cost most to hold'
MARKETS = 'SP500 XYZ100 JP225 KR200 GOLD SILVER PLATINUM COPPER EUR JPY EWY EWZ'.split(); HOURS, DAYS, TARGET, MAX_GROSS, MIN_VOL, RENEW = 500, 30, 0.20, 3.0, 1e6, 7


def funding(names):
    """{market: average hourly funding of the last 500 hours}; only markets with nearly all hours."""
    out, t0 = {}, int(time.time() * 1000) - HOURS * 3600000
    for n in names:
        for k in range(2):
            try: d = SP.post({"type": "fundingHistory", "coin": n, "startTime": t0}, timeout=20)
            except Exception: d = None
            if isinstance(d, list): break
            time.sleep(15)
        if isinstance(d, list) and len(d) >= 0.95 * HOURS: out[n] = sum(float(x['fundingRate']) for x in d) / len(d)
        time.sleep(1.5)
    return out


def answer(H, F, day):
    R = {}
    for n in F:
        d = H.get(n) or {}; r = [d[u][0] / d[u - 1][0] - 1 for u in range(day - DAYS + 2, day + 1) if u in d and u - 1 in d]; v = [d[u][1] for u in range(day - DAYS + 1, day + 1) if u in d]
        if len(r) >= DAYS - 3 and statistics.median(v) >= MIN_VOL and statistics.stdev(r) > 1e-4: R[n] = r[-(DAYS - 3):]
    if len(R) < 8: return None
    o = sorted(R, key=lambda n: F[n]); k = max(2, round(len(o) / 3)); s = {n: statistics.stdev(R[n]) * math.sqrt(365) for n in R}
    x = {n: 1 / s[n] for n in o[:k]}; x.update({n: -1 / s[n] for n in o[-k:]})
    swing = statistics.stdev(sum(w * R[n][i] for n, w in x.items()) for i in range(DAYS - 3)) * math.sqrt(365); z = min(TARGET / swing, MAX_GROSS / sum(map(abs, x.values())))
    return {n: w * z for n, w in x.items()}


def decide(B, M, now):
    q = ['xyz:' + n for n in MARKETS if 'xyz:' + n in M]; H, day = T.candles(q, days=430)
    if len(H) < len(q): time.sleep(20); H, day = T.candles(q, days=430)
    F = funding([n for n in q if n in H]); a = answer(H, F, day) if len(F) >= len(MARKETS) - 1 else None
    if not a: return None                                                     # the feed gave up: try again next hour
    L = B['answers'] = (B.get('answers', []) + [{n: round(x, 4) for n, x in a.items()}])[-RENEW:]; W = {}
    for x in L:
        for n, w in x.items(): W[n] = W.get(n, 0) + w / len(L)
    return W
