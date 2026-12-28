"""12-28: the trend book's rule at twice the swing (40% a year instead of 20%, at most 3x), 1/7 of the way to the target every day instead of one jump a week."""
from labs import _trend as T
NAME, EVERY = 'trend, double size', 24
TEXT = 'Follows the 3-6 week trend of legitimate coins, long and short, at twice the trend book\'s size, adjusted a little every day'


def decide(B, M, now):
    H, day = T.candles(T.legit())
    if len(H) < 10: return None
    w = T.weights(H, day, target=0.40, max_gross=3.0)
    keep = {n: p['units'] * p['px'] / B['val'] for n, p in B['pos'].items() if n not in H} if B['val'] > 0 else {}   # no candles today: leave it alone
    if not B['pos'] or B['val'] <= 0: return w                # first day: go straight to the target
    cur = {n: p['units'] * p['px'] / B['val'] for n, p in B['pos'].items()}
    return {n: cur.get(n, 0) + (w.get(n, 0) - cur.get(n, 0)) / 7 if abs(w.get(n, 0)) + abs(cur.get(n, 0)) > 0.004 else 0 for n in (set(cur) | set(w)) - set(keep)} | keep
