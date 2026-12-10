"""Narrative memory of the last cycle (owner 12-10: compare today's trends with the trends of previous bull markets).

Hyperliquid daily candles (data/micro/1d_*.json, ~280 perps, from 2023-01 when the exchange listed them) grouped into
narrative families (memes, AI, DeFi, L1s, L2s / infra, gaming, privacy, oracles / RWA). For every market-phase spell of the
cycle (cycle_memory.phase on BTC, decided with that day's data only) it measures each family's median coin return, its return
vs BTC, and how early it moved (first 30 / 60 days of the spell). The result says which stories led the 2023 recovery, the 2024
and 2025 bull legs and which fell hardest in the bears, so today's topics can be matched to what led last time.
Writes tracker_data/narrative_cycles.json and .md. Run: python3 narrative_memory.py
"""
import json, os, glob, statistics, collections
import bottom_signals as BS

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'tracker_data')
FAMILY = {
    'memes': 'DOGE kSHIB kPEPE kBONK kFLOKI WIF BOME BRETT POPCAT GOAT MOODENG PNUT FARTCOIN TURBO kNEIRO MEME PEOPLE SPX PENGU TRUMP '
             'MELANIA USELESS PURR CASHCAT kLUNC',
    'meme launchpads / social': 'PUMP ZORA',
    'AI': 'FET RENDER TAO WLD IO AIXBT GRIFFAIN VIRTUAL GRASS KAITO VVV 0G',
    'DeFi': 'AAVE UNI COMP CRV SUSHI SNX DYDX GMX PENDLE LDO ETHFI EIGEN REZ ENA MORPHO JUP CAKE AERO SKY SYRUP RESOLV USUAL UMA JTO '
            'RUNE APEX ASTER HYPE',
    'oracles / RWA': 'LINK PYTH TRB ONDO PAXG POLYX RSR',
    'L1s': 'ETH SOL BNB ADA AVAX DOT ATOM NEAR APT SUI SEI TIA INJ TRX XRP XLM LTC BCH BSV ETC ALGO HBAR ICP KAS CFX NEO IOTA MINA S '
           'BERA MON CELO FIL AR',
    'privacy': 'ZEC XMR DASH ZEN',
    'L2s / bridges / BTC layers': 'ARB OP STRK ZK MANTA POL MNT LINEA ALT STX MERL HEMI BABY ZETA W ZRO MOVE INIT ORDI DYM SAGA',
    'gaming / NFT': 'IMX GALA SAND AXS APE YGG BIGTIME XAI ACE SUPER GMT ANIME NXPC HMSTR NOT ME BLUR TNSR',
}
FAM_OF = {c: f for f, cs in FAMILY.items() for c in cs.split()}
# trend-finder narrative labels (decisions.narrative) -> the families that carry that kind of story
TOPIC_FAMILIES = {'AI / tech': ['AI'], 'Elon / Tesla / SpaceX': ['memes'], 'politics': ['memes'], 'animals': ['memes'],
                  'viral X post': ['memes'], 'crypto / finance': ['DeFi', 'L1s', 'oracles / RWA'], 'games / film / music': ['gaming / NFT'],
                  'calendar / holiday': ['memes'], 'news about the coin': ['memes']}


def candles():
    P = {}
    for f in glob.glob(os.path.join(HERE, 'data', 'micro', '1d_*.json')):
        c = os.path.basename(f)[3:-5]
        if c.startswith('xyz_') or c not in FAM_OF: continue
        try: rows = json.load(open(f))
        except Exception: continue
        P[c] = {int(r['t']) // 1000 // 86400: float(r['c']) for r in rows if isinstance(r, dict) and r.get('c')}
    return P


def phases():
    import cycle_memory as C
    M = C.load(); F, sc = C.build_all(M); days = M['days']; out = {}
    for i in range(31, len(days)):
        d = days[i]; ma, ma30 = M['sig'][d].get('ma200d'), M['sig'][days[i - 30]].get('ma200d')
        out[d] = C.phase(F[i], bool(ma and ma30 and ma > ma30))
    return out, {d: M['px'][d] for d in days}


def spells(ph, start, min_len=30):
    """Merged phase spells (gaps under 14 days of another phase are absorbed), from `start`."""
    S = []
    for d in sorted(x for x in ph if x >= start):
        p = ph[d]
        if S and S[-1][0] == p and d - S[-1][2] <= 14: S[-1][2] = d
        elif S and d - S[-1][2] <= 1 and S[-1][2] - S[-1][1] < 14 and len(S) > 1 and S[-2][0] == p: S.pop(); S[-1][2] = d
        else: S.append([p, d, d])
    return [s for s in S if s[2] - s[1] >= min_len]


def ret(series, a, b):
    xa = next((series[d] for d in range(a, a + 4) if d in series), None); xb = next((series[d] for d in range(b, b - 4, -1) if d in series), None)
    return xb / xa - 1 if xa and xb else None


def study():
    P = candles(); ph, btc = phases(); first = min(min(s) for s in P.values() if s)
    out = []
    for p, a, b in spells(ph, first):
        row = dict(phase=p, start=BS.date(a), end=BS.date(b), days=b - a, btc=ret(btc, a, b), families={})
        for fam in FAMILY:
            coins = [c for c in P if FAM_OF.get(c) == fam and min(P[c]) <= a + 3]
            rs = {c: ret(P[c], a, b) for c in coins}; rs = {c: r for c, r in rs.items() if r is not None}
            if len(rs) < 2: continue
            e30 = [ret(P[c], a, min(b, a + 30)) for c in rs]; e30 = [x for x in e30 if x is not None]
            best = sorted(rs.items(), key=lambda kv: -kv[1])[:3]
            row['families'][fam] = dict(n=len(rs), median=statistics.median(rs.values()), first30=statistics.median(e30) if e30 else None,
                                        up=sum(1 for r in rs.values() if r > 0), best=[(c, round(r, 2)) for c, r in best])
        out.append(row)
    return out


def write(rows):
    json.dump(rows, open(os.path.join(OUT, 'narrative_cycles.json'), 'w'), indent=1, default=str)
    pct = lambda x: '-' if x is None else f'{x * 100:+.0f}%'
    L = ['# Narrative memory: which stories led each phase of the last cycle (Hyperliquid daily closes, median coin per family)', '']
    for r in rows:
        fams = sorted(r['families'].items(), key=lambda kv: -kv[1]['median'])
        L += [f"## {r['phase'].upper()} {r['start']} .. {r['end']} ({r['days']} days), BTC {pct(r['btc'])}", '',
              '| Family | coins | median | first 30 days | up | best coins |', '|---|---|---|---|---|---|']
        L += [f"| {f} | {x['n']} | {pct(x['median'])} | {pct(x['first30'])} | {x['up']}/{x['n']} | " + ', '.join(f"{c} {pct(v)}" for c, v in x['best']) + ' |'
              for f, x in fams]
        L.append('')
    open(os.path.join(OUT, 'narrative_cycles.md'), 'w').write('\n'.join(L))
    return L


def leaders(rows, phase_names=('recovery', 'bull', 'euphoria')):
    """Families ranked by how often they beat BTC in up-phases, and by their median return there."""
    sc = collections.defaultdict(list)
    for r in rows:
        if r['phase'] not in phase_names: continue
        for f, x in r['families'].items(): sc[f].append((x['median'] - (r['btc'] or 0), x['first30']))
    return sorted(((f, sum(1 for v, _ in xs if v > 0), len(xs), statistics.median(v for v, _ in xs)) for f, xs in sc.items()),
                  key=lambda t: -t[3])


def summary_lines(rows=None):
    """For the cycle report: per phase type, which story families led each spell of the last cycle (median coin, BTC alongside)."""
    try: rows = rows or json.load(open(os.path.join(OUT, 'narrative_cycles.json')))
    except Exception: return []
    pct = lambda x: '-' if x is None else f'{x * 100:+.0f}%'
    L = ['Story memory, last cycle (Hyperliquid perps listed then, median coin per family; survivors only, so a little flattering):']
    for r in rows:
        if r['days'] < 40: continue
        fams = sorted(r['families'].items(), key=lambda kv: -kv[1]['median'])
        L.append(f"- {r['phase']} {r['start'][:7]}..{r['end'][:7]} (BTC {pct(r['btc'])}): " + ', '.join(
            f"{f} {pct(x['median'])} ({x['best'][0][0]} {pct(x['best'][0][1])})" for f, x in fams[:3]) + f"; last: {fams[-1][0]} {pct(fams[-1][1]['median'])}")
    L += ['Lessons: right after a cycle low BTC leads and most alts lag for months (2023-01..08: BTC +20%, alts -27%); the alt window came in '
          'the second recovery leg (2023-10..2024-02: every family up, +61% to +162%, most of it in the first 30 days); once BTC sat near its high '
          'most alts fell (2024-04..08, 2025-01..03); AI held up best in bears and capitulation, privacy (ZEC) led 2025 and the 2026 relief rally.']
    return L


if __name__ == '__main__':
    rows = study(); print('\n'.join(write(rows)[:80])); print('\n'.join(summary_lines(rows)))
