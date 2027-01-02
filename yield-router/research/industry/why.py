"""Question 149, side check on the design years only: when is the vote rule ahead of holding? python3 -I why.py <folder>"""
import sys, io, contextlib, pathlib
src = pathlib.Path(__file__).with_name('test.py').read_text().split("if mode == 'fake'")[0]; sys.argv = ['x', sys.argv[1], 'none']; exec(src)
i = (D >= 19630101) & (D <= 20041231); M = np.nanmean(R, 1); P = np.cumprod(1 + M); dd = P / np.maximum.accumulate(P) - 1; dd = np.concatenate([[0, 0], dd[:-2]])
v, gv = book(R, RF, 'V'); h, gh = book(R, RF, 'H'); v, h = v * .2 / (v[i].std() * 252 ** .5), h * .2 / (h[i].std() * 252 ** .5)
for a, b in ((-.05, .01), (-.15, -.05), (-.9, -.15)):
    k = i & (dd > a) & (dd <= b); print(f'market {a:+.0%} to {b:+.0%} from its high: {k.sum() / i.sum():.0%} of days; rule {v[k].sum():+.2f}, holding {h[k].sum():+.2f}, ahead {v[k].sum() - h[k].sum():+.2f} (x start money, 42 years); held {gv[k].mean():.2f}x against {gh[k].mean():.2f}x')
