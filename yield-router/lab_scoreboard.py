"""What $1,000 put into every paper book would be worth now (owner 12-28: "making the most that we can out of $1,000 ... No more, no less").

python3 lab_scoreboard.py  -> live/lab_scoreboard.md. Each book's daily returns (book_ledger, deposits taken out) are chained from $1,000, so books of
different sizes compare. SINCE_FIX: pool books before 12-23 15:00 counted too little price loss (bunch.py), so pool books are also shown from 12-24 on,
and only that column counts as evidence for them. TESTS: every running test with its start, what it replaced and the next check date."""
import json, os, time
import book_ledger as BL

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'live', 'lab_scoreboard.md')
SINCE_FIX = '2026-12-24'
NOTPOOL = ('SOL allocator', 'playbook', 'trend book', 'bad-news', 'pump shorts', 'runner book', 'short-term trader', 'coin books', 'lab ')
CLOSED = {'wallet_signals': 'signals off 01-02, all in lending', 'fast farm (research)': 'closed 12-28', 'lab trend, coins + stocks + commodities': 'stopped 12-28', 'lab temperature markets': 'stopped 12-29', 'lab temperature markets, patient': 'stopped 12-29'}
TESTS = [('Long-term cash: 1.5x trend, a quarter lent', '12-28', 'the unhedged farm', '01-04'),
         ('Test account: a quarter per trade', '12-28', 'half per trade', '01-04'),
         ('Trend book (long and short, legit coins)', '12-23', 'new', '01-20')]
f = os.path.join(HERE, 'live', 'lab_tests.json')            # tests added later: [[name, start, instead of, check date], ...]
if os.path.exists(f): TESTS += [tuple(x) for x in json.load(open(f))]


def chain(d, since=''):
    v = pk = 1000.0; dd = 0.0; r = []
    for k in sorted(d):
        if k < since or not d[k]['start'] or d[k]['start'] <= 0: continue
        x = d[k]['pnl'] / d[k]['start']; v *= 1 + x; pk = max(pk, v); dd = min(dd, v / pk - 1); r.append(x)
    return dict(v=v, dd=dd, n=len(r), green=sum(x > 0 for x in r), day=(v - 1000) / len(r) if r else 0.0)


def main():
    D = BL.daily(); rows = []
    for b, d in D.items():
        pool = not b.startswith(NOTPOOL); a = chain(d); c = chain(d, SINCE_FIX)
        rows.append((c['v'] if c['n'] else 0, b, pool, a, c))
    rows.sort(reverse=True)
    L = [f"# What $1,000 in each paper book is worth ({time.strftime('%m-%d %H:%M', time.gmtime())} UTC)", '',
         "Paper money. 'Since 12-24' is the honest column for pool books: before that their price losses were counted too low.", '',
         '| Book | Since 12-24 | $ a day | Up days | Worst drop | Since its start | Days |', '|---|---|---|---|---|---|---|']
    for _, b, pool, a, c in rows:
        note = f" ({CLOSED[b]})" if b in CLOSED else ''
        L.append(f"| {b}{note} | ${c['v']:,.0f} | {c['day']:+.2f} | {c['green']}/{c['n']} | {c['dd']:.1%} | " + (f"${a['v']:,.0f}" + (' (overstated)' if pool else '')) + f" | {a['n']} |")
    L += ['', '## Running tests', '', '| Test | Since | Instead of | Next check |', '|---|---|---|---|'] + [f"| {n} | {s} | {o} | {c} |" for n, s, o, c in TESTS]
    open(OUT, 'w').write('\n'.join(L) + '\n'); return L


if __name__ == '__main__': print('\n'.join(main()))
