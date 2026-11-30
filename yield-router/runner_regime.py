"""Can a market filter tell the runner trader when to trade? (only information available at the time)
  breadth k : enter only if at least k OTHER coins gave a trending signal in the previous 48 hours
  SOL trend : enter only if SOL's close is above its 20-day (480-hour) average
Exit: all at +25% / -15% stop / 72h; profits banked. Scored on each half separately."""
import runner_targets as RT, runner_portfolio as RP, runner_exits as RX

data, sig, n = RP.events()
sol = RT.hourly('SOL')[-n:]
ma = [None] * n
for i in range(480, n): ma[i] = sum(x[3] for x in sol[i - 480:i]) / 480
X = RX.EXITS['all at +25%, stop -15%']; mid = n // 2


def filtered(rule):
    out = []
    for i, c in sig:
        if rule[0] == 'breadth':
            others = {cc for j, cc in sig if i - 48 <= j < i and cc != c}
            if len(others) < rule[1]: continue
        if rule[0] == 'sol' and (ma[i - 1] is None or sol[i - 1][3] <= ma[i - 1]): continue
        if rule[0] == 'both':
            others = {cc for j, cc in sig if i - 48 <= j < i and cc != c}
            if len(others) < rule[1] or ma[i - 1] is None or sol[i - 1][3] <= ma[i - 1]: continue
        out.append((i, c))
    return out


print(f"$1,000, 10 slots, all at +25% / -15% / 72h, profits banked. P&L per half (~{mid // 24} days each).\n")
print(f"  {'filter':40} {'signals':>7} {'1st half':>10} {'2nd half':>10} {'total':>8}")
for rule, name in ((('none',), 'no filter'), (('breadth', 2), '>= 2 other coins trending (48h)'), (('breadth', 4), '>= 4 other coins trending (48h)'),
                   (('breadth', 6), '>= 6 other coins trending (48h)'), (('sol',), 'SOL above its 20-day average'),
                   (('both', 4), '>= 4 others trending AND SOL uptrend')):
    s = sig if rule[0] == 'none' else filtered(rule)
    a, na = RX.sim(data, s, 0, mid, 10, X); b, nb = RX.sim(data, s, mid, n, 10, X)
    print(f"  {name:40} {len(s):7} {a:+9.0f}$ {b:+9.0f}$ {a + b:+7.0f}$   ({na} / {nb} trades)")


if __name__ == '__main__':
    print("\nFull period, recommended setup: 10 slots of $100, enter only when SOL is above its 20-day average AND >= 4 other")
    print("memecoins trended in the last 48h; exit half at +25% (stop -> entry), rest at +50%, -15% stop, 72h max; profits banked.")
    X2 = RX.EXITS['half +25%, rest +50% (stop->entry)']
    for name, s in (('recommended filters', filtered(('both', 4))), ('no filter (for comparison)', sig)):
        import collections
        cash_curve = []
        tot, nt = RX.sim(data, s, 0, n, 10, X2)
        print(f"  {name:28} P&L {tot:+6.0f}$ over {n // 24} days ({tot / (n / 24):+.2f}$/day), {nt} trades")
