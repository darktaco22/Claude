"""Question 141, second part (descriptive): each lab book against SOL and BTC held, from its first step. python3 -I market.py <ledger> <smh>"""
import sys; src = open(__file__.replace('market.py', 'test.py')).read().split("for label, t0 in")[0]; exec(src)
T, R = table(1798545600); s, b = R['playbook SOL hold'], R['playbook BTC hold']; print('SOL held', f'{100 * (np.prod(1 + s) - 1):+.1f}%', 'BTC held', f'{100 * (np.prod(1 + b) - 1):+.1f}%', 'steps', len(s))
for k in sorted(R, key=lambda k: -np.sum(R[k])):
    if not (k.startswith('lab ') or k in ('trend book', 'bad-news shorts', 'coin books (real)', 'short-term trader (real)', 'pump shorts')): continue
    x = R[k]; A = np.column_stack([np.ones(len(s)), b]); w, *_ = np.linalg.lstsq(A, x, rcond=None); e = x - A @ w; se = math.sqrt(e @ e / (len(x) - 2) * np.linalg.inv(A.T @ A)[0, 0])
    print(f"{k[:42]:42} total {1000 * np.sum(x):+6.1f}$  of it from Bitcoin {1000 * w[1] * np.sum(b):+6.1f}$  own {1000 * w[0] * len(x):+6.1f}$ (t {w[0] / se:+.1f})  moves {w[1]:+.2f} per 1 of Bitcoin, link {np.corrcoef(x, b)[0, 1]:+.2f}")
