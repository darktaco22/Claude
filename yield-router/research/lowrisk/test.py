"""Question 120. python3 -I test.py <data folder> design | kept <variant>. Needs the unpacked Ken French csv files"""
import glob, statistics as S, sys
W = sys.argv[1].rstrip('/') + '/'
def table(name, heads, title=None):
    """month -> row of floats, from the first table (or the one under `title`) whose rows start with yyyymm"""
    L = open(glob.glob(W + name + '*.[cC][sS][vV]')[0], encoding='latin-1').read().split('\n'); i = 0
    if title: i = next(k for k, l in enumerate(L) if title in l)
    out, cols = {}, None
    for l in L[i:]:
        p = [q.strip() for q in l.split(',')]
        if p[0].isdigit() and len(p[0]) == 6 and len(p) > 1: out[p[0]] = [float(q) / 100 for q in p[1:] if q]
        elif out: break
        elif len(p) > 1: cols = p[1:]
    return out, cols
FF, c = table('F-F_Research_Data_Factors', 0); iM, iR = c.index('Mkt-RF'), c.index('RF'); MO, _ = table('F-F_Momentum', 0)
def beta(y, x):
    mx, my = S.mean(x), S.mean(y); return sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)
def rule(v):
    P, c = table(f'Portfolios_Formed_on_{v}', 0, 'Value Weight'); lo, hi = [k for k, n in enumerate(c) if n.replace(' ', '').lower() in ('lo20', 'quint1')][0], [k for k, n in enumerate(c) if n.replace(' ', '').lower() in ('hi20', 'quint5')][0]
    M = [m for m in sorted(P) if m in FF and P[m][lo] > -.99 and P[m][hi] > -.99]; turn = .08 if v == 'BETA' else .30; raw, R = {}, {}; A = {m: (P[m][lo] - FF[m][iR], P[m][hi] - FF[m][iR], FF[m][iM]) for m in M}; Z = {}
    for k in range(36, len(M)):
        w = [A[m] for m in M[k - 36:k]]; bl, bh = (max(.3, beta([q[j] for q in w], [q[2] for q in w])) for j in (0, 1)); m = M[k]; Z[m] = (1 / bl, 1 / bh); raw[m] = A[m][0] / bl - A[m][1] / bh
    K = sorted(raw)
    for k in range(36, len(K)):
        m = K[k]; sd = S.pstdev([raw[q] for q in K[k - 36:k]]) * 12 ** .5; g = sum(Z[m]); s = min(.10 / sd, 3 / g); R[m] = s * raw[m] - s * g * turn * 2 * .00095
    return R
def stat(x): return S.mean(x) / S.pstdev(x) * 12 ** .5
def link(x, y): return beta(x, y) * S.pstdev(y) / S.pstdev(x)
def show(lab, R, a, b):
    K = [m for m in sorted(R) if a <= m <= b]; x = [R[m] for m in K]; mo = [MO[m][0] for m in K]; c = p = 1.; dd = 0
    for q in x: c *= 1 + q; p = max(p, c); dd = min(dd, c / p - 1)
    y = [u / S.pstdev(mo) + v / S.pstdev(x) for u, v in zip(mo, x)]; best2 = sum(sorted(x)[-2:])
    print(f'{lab} {K[0]}-{K[-1]}: per risk {stat(x):.2f} (t {S.mean(x) / S.pstdev(x) * len(x) ** .5:.1f}), {S.mean(x) * 12:+.1%} a year = ${S.mean(x) * 12000 / 365:+.2f} a day per $1,000, swing {S.pstdev(x) * 12 ** .5:.0%}, worst drop {dd:.0%}, months up {sum(q > 0 for q in x) / len(x):.0%}, link with momentum {link(x, mo):+.2f}, momentum alone {stat(mo):.2f}, half and half {stat(y):.2f}, without the two best months {(sum(x) - best2) / len(x) * 12:+.1%} a year')
if __name__ == '__main__':
    if sys.argv[2] == 'design':
        for v in ('BETA', 'VAR', 'RESVAR'): show(v, rule(v), '196607', '200412')
    else:
        R = rule(sys.argv[3]); e = max(R); show('kept ' + sys.argv[3], R, '200501', e); show('  first half', R, '200501', '201512'); show('  second half', R, '201601', e)
