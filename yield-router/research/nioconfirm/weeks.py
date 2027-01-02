"""Question 144: results of the present rule by stretch. python3 -I weeks.py <folder>"""
import sys, io, contextlib
src = open(__file__.replace('weeks.py', 'test.py')).read().split('RULES = {')[0]; O = []
for part in ('design', 'check'):
    sys.argv = ['x', sys.argv[1], part]; ns = {}; exec(src, ns); O += ns['run'](.01, 0)
t = lambda m, d, y=2026: __import__('calendar').timegm((y, m, d, 0, 0, 0)); cut = [t(10, 21), t(11, 1), t(11, 11), t(11, 21), t(12, 1), t(12, 11), t(12, 21), t(1, 3, 2027)]
import time
for a, b in zip(cut, cut[1:]): v = [x[1] for x in O if a <= x[0] < b]; print(time.strftime('%m-%d', time.gmtime(a)), 'to', time.strftime('%m-%d', time.gmtime(b - 86400)), len(v), 'trades', f'average {sum(v) / max(1, len(v)):+.1%} sum {sum(v):+.0%} won {sum(x > 0 for x in v)}')
