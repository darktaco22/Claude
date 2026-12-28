"""12-28 (intraday bot's follow-up): after Bitcoin falls 3% or more within one closed hour, wait one hour, buy the legitimate-coin basket with half the
account and hold 72 hours. 2020-24 and 2025-26 both bounced (about +3.5% in 24h before costs), but on only 15 days since 2025 and this version was picked
after seeing them, so only new crashes can prove it. A new crash while holding restarts the 72 hours."""
import time
import short_pumps as SP
from labs import _trend as T
NAME, EVERY = 'buy after a Bitcoin crash hour', 1
TEXT = 'When Bitcoin drops 3% or more in an hour, buys the solid coins an hour later and holds 3 days; in cash the rest of the time'
FALL, WAIT, HOLD, SIZE = 0.03, 3600, 72 * 3600, 0.5


def last_crash(C, now):
    """Close time (s) of the newest closed 1h candle that fell FALL or more from its open; None if none."""
    t = [c['t'] // 1000 + 3600 for c in C if c['t'] // 1000 + 3600 <= now and float(c['c']) / float(c['o']) - 1 <= -FALL]
    return max(t) if t else None


def decide(B, M, now):
    C = SP.post({"type": "candleSnapshot", "req": {"coin": "BTC", "interval": "1h", "startTime": (now - WAIT - HOLD - 7200) * 1000, "endTime": now * 1000}}, timeout=20)
    if not isinstance(C, list) or not C: return None                       # no candles: keep what we have
    t = last_crash(C, now); active = bool(t and t + WAIT <= now < t + WAIT + HOLD)
    if active and not B['pos']:
        L = [n for n in T.legit() if n in M and M[n][2] > 5e6]
        B['why'] = f"BTC fell 3%+ in the hour to {time.strftime('%m-%d %H:%M', time.gmtime(t))}"
        return {n: SIZE / len(L) for n in L} if L else None
    waiting = bool(t and now < t + WAIT + HOLD)                             # a new crash within its waiting hour: keep holding
    return {} if B['pos'] and not active and not waiting else None
