"""12-29: strong against weak US stocks on Hyperliquid's cheap-fee 'xyz' market. Past 12 months without the last one: long the best fifth, short the worst
fifth, equal risk, the average of the last 20 trading days' answers (1/20 moves a day), sized to a 20% yearly swing.
Evidence (scratchpad/bots/stockmom, own code verify/mom12.py), 60 volatile busy stocks 2016-12 to 2026-03, delisted ones in, 3 bp a side and funding paid: return per risk 0.67
(bot) and 0.57 (own), +$0.33 to 0.37 a day per $1,000, worst drop 21-27%, 2023 lost, no link to the coin trend or the pairs. big calm S&P 500 stocks 0.0 in 2000-15, 0.2 since.
Older years, file without most companies that went bust (verify/momwiki.py): 1996-2015 0.66 to 0.70, 2001-2015 0.36 to 0.46, worst drop 49% (2008-07 to 2009-09, made good in 2014). Plan with +$0.2 to 0.3 a day.
stock_closes.json: split-adjusted closes to 2026-12-24 for the time before a stock's perp was listed; later days come from the perp's own candles.
Brake (12-29, verify/brake_*.py): no shorts while the S&P 500 is under its level of two years ago, when beaten-down stocks bounce hardest. On 3 to 7% of days; 1995-2015 return per risk
0.70 -> 0.81, worst drop 49% -> 36%; 2016-26 0.57 -> 0.60 to 0.68, 27% -> 25 to 26%. sp500_old.json: S&P 500 closes to 2026-03-31, later ones from its own market.
New Year pause (12-31, RESEARCH question 96): no positions from the last close of December until three January trading days are over. The past year's losers jump then: best minus
worst tenth -3.2% in those 3 days 1964-2005 (t -6.0, best ahead in 5 of 42 years), -1.9% 2006-26 (t -1.6, 6 of 21 years; without 2009, where the brake was on, -0.9%, t -1.2).
Caution (01-01, RESEARCH question 120): momentum over ALL US stocks (Ken French factor) gave only 0.10 return per risk in 2005-26, so the edge rests on volatile, busy names. Plan with +$0.15 a day.
SPCX is not in it: before June 2026 that ticker was another fund; it joins once its perp has a year of candles."""
import json, math, os, statistics, time
from labs import _trend as T
NAME, EVERY, COST = 'strong against weak stocks', 24, 0.0004
TEXT = 'Buys the US stocks that did best over the past year (last month left out) and shorts the worst ones, a little adjusted every day'
SHARE, RENEW, TARGET, MAX_GROSS, MIN_VOL = 0.2, 20, 0.20, 2.5, 2e6
SPLITS = (2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25, 30, 40, 50, 100)
LATER = ('SPCX', 'CBRS')      # US stocks without a year of their own prices yet


def series(file, candles):
    """{day number: close} on weekdays, old days from the file, later ones from the perp; stock splits taken out going back from today.
    A real crash or jump comes with a rush of trading, a split does not: over 3 times the usual $ volume it stays in."""
    last = max(file, default=-1); s = dict(file); s.update({d: c[0] for d, c in candles.items() if d > last and (d + 3) % 7 < 5})
    ds = sorted(s); out, f = {}, 1.0
    for i in range(len(ds) - 1, -1, -1):
        out[ds[i]] = s[ds[i]] * f
        if i:
            r = s[ds[i]] / s[ds[i - 1]]
            v = [candles[u][1] for u in ds[max(0, i - 20):i] if u in candles]; rush = ds[i] in candles and len(v) >= 5 and candles[ds[i]][1] > 3 * statistics.median(v)
            if ds[i] > last and not 0.55 < r < 1.8 and not rush: f *= min((q for k in SPLITS for q in (k, 1 / k) if abs(r / q - 1) < (0.07 if k == 2 else 0.15)), key=lambda q: abs(math.log(r / q)), default=1.0)      # TSLA 5:1 came with +12%
    return out


def answer(S, day):
    """{name: weight} of one day's list, long and short side each half of the book; uses closes up to `day` only."""
    past = {}
    for n, s in S.items():
        a, b = (next((s[u] for u in range(day - k, day - k - 8, -1) if u in s), None) for k in (365, 30)); d = [u for u in sorted(s) if u <= day][-61:]
        if a and b and len(d) == 61 and day - d[-1] < 6:
            v = statistics.pstdev(math.log(s[y] / s[x]) for x, y in zip(d, d[1:]))
            if v > 0: past[n] = (b / a, v)
    r = sorted(past, key=lambda n: past[n][0]); k = round(len(r) * SHARE); w = {}
    if len(r) < 15: return {}
    for side, g in ((-1, r[:k]), (1, r[-k:])):
        t = sum(1 / past[n][1] for n in g); w.update({n: side * 0.5 / past[n][1] / t for n in g})
    return w


def below_two_years_ago(day, candles, old):
    """True when yesterday's S&P 500 close is under the one two years earlier; no data: False, the account goes on as usual."""
    s = {**{d: c[0] for d, c in candles.items()}, **old}; a, b = (next((s[u] for u in range(k, k - 8, -1) if u in s), None) for k in (day, day - 730))
    return bool(a and b and a < b)


def weights(S, day, brake=False):
    days = [u for u in range(day, day - 40, -1) if (u + 3) % 7 < 5][:RENEW]; W = {}
    A = [a for a in (answer(S, u) for u in days) if a]
    if len(A) < RENEW: return {}
    for a in A:
        for n, x in a.items(): W[n] = W.get(n, 0) + x / RENEW
    if brake: W = {n: x for n, x in W.items() if x > 0}
    back = [u for u in range(day - 90, day + 1) if (u + 3) % 7 < 5]; p = []
    for x, y in zip(back, back[1:]):
        if sum(x in S[n] and y in S[n] for n in W) > 0.8 * len(W): p.append(sum(w * (S[n][y] / S[n][x] - 1) for n, w in W.items() if x in S[n] and y in S[n]))      # holidays: no closes, no day
    vol = statistics.pstdev(p[-60:]) * math.sqrt(252) if len(p) >= 40 else 0; g = sum(map(abs, W.values()))
    k = min(MAX_GROSS / g, TARGET / vol) if vol and g else 0
    return {n: x * k for n, x in W.items()}


def new_year(now):
    """True from the last US stock close of December (21:00 UTC) until the third trading day of January has closed."""
    c = time.gmtime(now - 21 * 3600); wd = lambda y, m, d: (int(time.mktime((y, m, d, 12, 0, 0, 0, 0, 0)) - time.timezone) // 86400 + 3) % 7      # last day whose close is behind us; Monday = 0
    if c.tm_mon == 12: return not any(wd(c.tm_year, 12, d) < 5 for d in range(c.tm_mday + 1, 32))
    return c.tm_mon == 1 and sum(wd(c.tm_year, 1, d) < 5 and not (d == 2 and wd(c.tm_year, 1, 1) == 6) for d in range(2, c.tm_mday + 1)) < 3      # 1 January on a Sunday: closed on Monday


def decide(B, M, now):
    if new_year(now): return {}
    F = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stock_closes.json'))); num = [int(time.mktime(time.strptime(d + ' UTC', '%Y-%m-%d %Z')) - time.timezone) // 86400 for d in F.pop('days')]
    names = [n for n in (*F, *LATER) if 'xyz:' + n in M]; need = min(800, max(40, now // 86400 - num[-1] + 10)); q = ['xyz:SP500'] + ['xyz:' + n for n in names]
    H, day = T.candles(q, days=need)
    if len(H) < len(q): time.sleep(20); H, day = T.candles(q, days=need)      # the feed answers 'too many calls' now and then; answered names are kept
    if len(H) < 0.8 * len(names): return None                  # the feed gave up half way: try again next hour
    S = {}
    for n in names:
        c = H.get('xyz:' + n) or {}; v = [c[u][1] for u in range(day - 29, day + 1) if u in c]
        if v and sum(v) / len(v) >= MIN_VOL: S[n] = series({d: x for d, x in zip(num, F.get(n, [])) if x}, c)
    try:
        old = {int(time.mktime(time.strptime(d + ' UTC', '%Y-%m-%d %Z')) - time.timezone) // 86400: x for d, x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sp500_old.json'))).items()}
        brake = below_two_years_ago(day, H.get('xyz:SP500') or {}, old)
    except Exception: brake = False
    w = weights(S, day, brake)
    return {'xyz:' + n: x for n, x in w.items()} if w else None
