"""12-28: only the 'impatient buyers' half of labs/flow.py. In both tests it held up better in 2025-26 (+16 to +20% a year against +3 to +13% for both halves);
that was seen afterwards, so this book has to prove it on new days."""
from labs import _flow as F
NAME, EVERY, COST = 'with the impatient buyers', 24, 0.0015
TEXT = 'Long the coins where most of the volume is people buying at any price, short the opposite; as much long as short'


def decide(B, M, now):
    w = F.book(B, M, now, 't')
    return None if w is None else F.step(B, w)
