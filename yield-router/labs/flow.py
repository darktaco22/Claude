"""12-28 (growth bot): trade against the crowd and with the impatient buyers, long and short, market-neutral."""
from labs import _flow as F
NAME, EVERY, COST = 'against the crowd', 24, 0.0015
TEXT = 'Long the coins most small traders bet against while buyers are impatient, short the crowded ones; as much long as short'


def decide(B, M, now):
    w = F.book(B, M, now)
    return None if w is None else F.step(B, w)
