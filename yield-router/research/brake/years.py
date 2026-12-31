"""Question 114, by year: the 30 most traded coins of each moment, and the live book's own list. python3 -I years.py <old> <young> <repo folder>"""
import json, os, sys
R_ = sys.argv[3]; H_ = os.path.dirname(os.path.abspath(__file__)); exec(open(H_ + '/test.py').read().split("def show(x)")[0].replace("A, Y_ = sys.argv[1:3]", "A, Y_ = sys.argv[1:3]"))
st = lambda x: f'{1000 * x.mean():+.2f}'
print('30 most traded, $ a day per $1,000 by year:', {k: st(y[[d.year == k for d in day]]) for k in range(2018, 2027)})
for a, b in ((2018, 2020), (2021, 2021), (2022, 2024), (2023, 2024), (2025, 2026), (2022, 2026)): k = np.array([a <= d.year <= b for d in day]); x = y[k]; print(f'  {a}-{b}: {st(x)} per risk {x.mean() / x.std(ddof=1) * 365 ** .5:+.2f} t {x.mean() / x.std(ddof=1) * len(x) ** .5:+.1f}')
U = json.load(open(R_ + '/rotation_universe.json')); live = [c for c in dict.fromkeys(U['chains'] + U['crypto_business']) if c not in ('SOL', 'ZEC')]; N = [g['core'](x.split('#')[0]) for x in g['N']]; print('live list', len(live), 'found', sum(c in N for c in live), 'missing', [c for c in live if c not in N])
P0 = g['P']; keep = np.array([c in live for c in N]); g['cv'][~keep] = 0; T, big = g['answers'](30); z, _, _ = g['run'](T, big); print('days with a missing result', int(np.isnan(z).sum()), 'coins held at most', int((T != 0).sum(0).max())); z = np.nan_to_num(z); dz = np.array(a2); print('live list (known today, so flattered):', {k: st(z[[d.year == k for d in dz]]) for k in range(2021, 2027)})
for a, b in ((2021, 2024), (2023, 2026), (2025, 2026)): k = np.array([a <= d.year <= b and d < D.date(2026, 12, 1) for d in dz]); x = z[k]; print(f'  {a}-{b}: {st(x)} per risk {x.mean() / x.std(ddof=1) * 365 ** .5:+.2f}')
