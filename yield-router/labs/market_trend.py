"""12-29: slow trend on 13 whole-market perps (stock indexes, metals, oil, euro, yen, bonds), long and short. Each market: average of the signs of its past 3, 6 and 12 month
change (65, 130, 261 weekdays), equal risk (60-weekday swing), book sized to a 20% yearly swing, at most 4x in all (the lab accounts cut at 3x), average of the last 20 weekdays' answers.
STATUS: did NOT pass the frozen test of bots/macro (the pick of the design years, 12 months only, made 0.29 return per risk in 2015-11 to 2026-03, 0.30 was needed). This rule, its
neighbour, made 0.61 in 1991-2015 and 0.50 after, worst drop -50% and -42%; simply holding the same 13 markets made 0.61 after 2015. Paper test only, on its own
$1,000 and as a small part of 'all in one, five parts' (combo_book.py), where it counts because it moves with none of the other sources.
Checked 01-01 (RESEARCH question 125) on 9 of the markets, 2018 to 2026 with costs: only 0.21 return per risk, worst drop -41%. Plan with little.
market_closes.json: closes before each perp was listed (funds, FRED, World Bank monthly averages for copper and platinum), scaled to the perp; later days come from the perp's own candles."""
import json, math, os, statistics, time
from labs import _trend as T
NAME, EVERY, COST = 'slow trend, whole markets', 24, 0.0003
TEXT = 'Follows the 3 to 12 month direction of stock indexes, metals, oil, euro, yen and bonds, long and short, a little adjusted every day'
MARKETS = 'SP500 XYZ100 JP225 EWY GOLD SILVER PLATINUM COPPER CL BRENTOIL EUR JPY TLT'.split()
LOOKS, VOL, RENEW, TARGET, MAX_GROSS = (65, 130, 261), 60, 20, 0.20, 4.0
week = lambda u: (u + 3) % 7 < 5


def series(old, candles, days):
    """closes on the weekdays `days`: the file before the perp's first candle, the perp from then on; a missing day keeps the last close; a split is taken out."""
    first = min(candles); out, last, f = [], None, 1.0
    for u in days:
        x = candles[u][0] if u in candles else (old.get(u) if u < first else None)
        if x and last and not 0.6 < x / last < 1.6: f *= last / x      # a split, as in labs.mark
        last = x or last; out.append((x or last) * f if last else None)
    return out


def answer(S, i):
    """{market: weight} from closes up to position i of the weekday list."""
    raw, R = {}, {}
    for n, s in S.items():
        if i < LOOKS[-1] or s[i - LOOKS[-1]] is None: continue
        r = [s[k] / s[k - 1] - 1 for k in range(i - VOL + 1, i + 1)]; v = statistics.stdev(r) * math.sqrt(261)
        g = sum((s[i] > s[i - k]) - (s[i] < s[i - k]) for k in LOOKS) / len(LOOKS)
        if v > 1e-4 and g: raw[n] = g / v; R[n] = r
    if not raw: return {}
    swing = statistics.pstdev(sum(w * R[n][k] for n, w in raw.items()) for k in range(VOL)) * math.sqrt(261)
    k = min(TARGET / swing if swing else 0, MAX_GROSS / sum(map(abs, raw.values())))
    return {n: w * k for n, w in raw.items()}


def weights(S, last):
    W = {}
    for i in range(last - RENEW + 1, last + 1):
        for n, x in answer(S, i).items(): W[n] = W.get(n, 0) + x / RENEW
    return W


def decide(B, M, now):
    F = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'market_closes.json'))); num = F.pop('days')
    names = [n for n in MARKETS if 'xyz:' + n in M]; q = ['xyz:' + n for n in names]
    H, day = T.candles(q, days=430)
    if len(H) < len(q): time.sleep(20); H, day = T.candles(q, days=430)
    if len(H) < max(10, 0.8 * len(MARKETS)): return None                  # the feed gave up half way: try again next hour
    days = [u for u in range(day - 460, day + 1) if week(u)][-(LOOKS[-1] + RENEW + 1):]; S = {}
    for n in names:
        if 'xyz:' + n not in H: continue
        s = series(dict(zip(num, F.get(n, []))), H['xyz:' + n], days)
        if s[-1]: S[n] = s
    w = weights(S, len(days) - 1)
    return {'xyz:' + n: x for n, x in w.items()} if w else None
