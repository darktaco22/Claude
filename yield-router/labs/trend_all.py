"""12-28: one trend rule over everything liquid on Hyperliquid that is legitimate: coins plus the stock, index, commodity and currency perps ('xyz' market)."""
from labs import _trend as T
NAME, EVERY = 'trend, coins + stocks + commodities', 24 * 7
TEXT = 'The same 3-6 week trend rule on coins, big stocks, indexes, gold, silver, oil and currencies together'
WORLD = ['XYZ100', 'SP500', 'NVDA', 'ANT', 'MU', 'GOOGL', 'AAPL', 'MSFT', 'AMZN', 'META', 'TSLA', 'AMD', 'COIN', 'HOOD', 'PLTR', 'INTC', 'SKHX', 'SMSN',
         'GOLD', 'SILVER', 'COPPER', 'PLATINUM', 'CL', 'BRENTOIL', 'NATGAS', 'EUR', 'JPY']


def decide(B, M, now):
    H, day = T.candles(T.legit() + ['xyz:' + n for n in WORLD if 'xyz:' + n in M])
    if sum(n.startswith('xyz:') for n in H) < 10 or sum(not n.startswith('xyz:') for n in H) < 10: return None
    return T.weights(H, day, min_vol=1e6, target=0.20, max_gross=2.0, cap=0.15)
