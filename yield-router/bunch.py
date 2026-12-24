"""Real price-swing loss of a pool position (found 12-23, RESEARCH.md). Every pool book paid itself the pool's average fees per dollar
but only the loss of money spread over ALL prices (value = sqrt of the price move). Real Meteora pools bunch their money near the price: the
same average dollar that earns those fees loses about `c` times more to each move. c = (constant-product dollars that would give the
liquidity now around the price) / pool TVL, read from the pool's bins on Solana (public RPC, read-only), median about 9 on 12-23.
frac() returns the part of the position's value to take off on top of the sqrt formula, once an hour (5-minute steps would count the
price hopping between two bins as movement). Pools that cannot be read use the median."""
import base64, hashlib, json, math, os, struct, subprocess, time

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = [os.path.join(HERE, 'live', 'bunch.json'), os.path.join(HERE, 'tracker_data', 'bunch.json')]
MINE = FILES[1] if os.environ.get('GITHUB_ACTIONS') else FILES[0]      # the tracker and the live trader each write their own copy
RPC, PROG, DEFAULT, TTL = 'https://api.mainnet-beta.solana.com', 'LBUZKhRxPF3XUpBCjp4YzTKgLccjZhTSDM9YuVaPwxo', 9.0, 86400
_A = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
_P = 2 ** 255 - 19; _D = -121665 * pow(121666, _P - 2, _P) % _P


def _dec(s):
    n = 0
    for ch in s: n = n * 58 + _A.index(ch)
    return n.to_bytes(32, 'big')


def _enc(b):
    n = int.from_bytes(b, 'big'); s = ''
    while n: n, r = divmod(n, 58); s = _A[r] + s
    return '1' * (len(b) - len(b.lstrip(b'\0'))) + s


def _on_curve(b):
    y = int.from_bytes(b, 'little') & ((1 << 255) - 1)
    x2 = (y * y - 1) * pow(_D * y * y + 1, _P - 2, _P) % _P
    return y < _P and (x2 == 0 or pow(x2, (_P - 1) // 2, _P) == 1)


def _bin_array(pool, i):
    for bump in range(255, -1, -1):
        h = hashlib.sha256(b'bin_array' + _dec(pool) + struct.pack('<q', i) + bytes([bump]) + _dec(PROG) + b'ProgramDerivedAddress').digest()
        if not _on_curve(h): return _enc(h)


def _curl(url, body=None):
    cmd = ['curl', '-s', '-m', '12', url] + (['-H', 'Content-Type: application/json', '-d', json.dumps(body)] if body else [])
    return json.loads(subprocess.run(cmd, capture_output=True, text=True).stdout)


def _accounts(keys):
    r = _curl(RPC, dict(jsonrpc='2.0', id=1, method='getMultipleAccounts', params=[keys, {'encoding': 'base64'}]))
    return [base64.b64decode(v['data'][0]) if v else None for v in r['result']['value']]


def measure(pool, pl=None, sol=None, span=0.05):
    """c of one pool: the money within +-5% of the price now, against its TVL."""
    pl = pl or _curl(f'https://dlmm.datapi.meteora.ag/pools/{pool}'); lb = _accounts([pool])[0]
    act, step = struct.unpack_from('<i', lb, 76)[0], struct.unpack_from('<H', lb, 80)[0] / 1e4
    n = max(1, round(math.log(1 + span) / math.log(1 + step))); idx = list(range((act - n) // 70, (act + n) // 70 + 1))
    px, xd, yd = float(pl['current_price']), pl['token_x']['decimals'], pl['token_y']['decimals']; near = 0.0
    for i, a in zip(idx, _accounts([_bin_array(pool, i) for i in idx])):
        for j in range(70) if a else ():
            k = i * 70 + j - act
            if abs(k) <= n:
                x, y = struct.unpack_from('<QQ', a, 56 + 144 * j); near += x / 10 ** xd * px * (1 + step) ** k + y / 10 ** yd
    # audit 12-24: `near` is in quote tokens. SOL-HYPE is quoted in HYPE ($68), read as $1: c 1.0 instead of ~18, so its loss was ~18x too small
    # and three hedged books moved into it. The quote token's own $ price now counts for every pool; without one the read fails (median used).
    q = sol if sol and pl['token_y'].get('symbol') == 'SOL' else float(pl['token_y']['price'])
    if q <= 0: raise ValueError('no quote price')
    return 4 * near * q / (2 * n + 1) / (step * float(pl['tvl']))


def _load():
    C = {}
    for f in FILES:
        try:
            for k, v in json.load(open(f)).items():
                if v['t'] > (C.get(k) or {'t': 0})['t']: C[k] = v
        except Exception: pass
    return C


def factor(pool):
    """c for this pool, measured at most once a day; never under 1 (the old formula) and never over 40."""
    C = _load(); e = C.get(pool)
    if e and time.time() - e['t'] < TTL: return e['c']
    try: c, ok = min(40.0, max(1.0, measure(pool))), True
    except Exception: c, ok = (e['c'] if e else DEFAULT), False
    C[pool] = dict(c=round(c, 2), t=int(time.time()) - (0 if ok else TTL - 3 * 3600), ok=ok)      # a failed read is tried again in 3 hours
    try: open(MINE + '.tmp', 'w').write(json.dumps(C)); os.replace(MINE + '.tmp', MINE)
    except Exception: pass
    return C[pool]['c']


def loss(d, c):
    """Share of value a position bunched c times loses to a log price move d, against holding its two halves."""
    h = 2 / c; a = abs(d)                                 # money spread evenly over +-h; past the edge it is all in one token
    return c * d * d / 8 if a <= h else a / 2 - h / 4


def frac(st, pool, pair_px, now):
    """Extra loss since the last hourly mark kept in `st` (a holding), on top of the sqrt formula's own d*d/8."""
    if not pair_px or pair_px <= 0: return 0.0
    if not st.get('b_px'): st.update(b_px=pair_px, b_t=now); return 0.0
    if now - st['b_t'] < 3600: return 0.0
    d = math.log(pair_px / st['b_px']); st.update(b_px=pair_px, b_t=now)
    return min(0.25, max(0.0, loss(d, factor(pool)) - d * d / 8))
