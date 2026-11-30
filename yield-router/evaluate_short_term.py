"""Evaluate the short-term trader on real outcomes: live paper trades plus every narrative candidate the scanner
logged (bought or not), re-priced now with Jupiter. Groups show which rules help.

Usage: python3 evaluate_short_term.py [snapshot files...]   (default: live/ and tracker_data/ narrative snapshots)
"""
import json, os, sys, glob, time, statistics, collections
import flow_scanner as FS

HERE = os.path.dirname(os.path.abspath(__file__))


def load_candidates(files):
    first = {}
    for f in files:
        for line in open(f):
            try: s = json.loads(line)
            except Exception: continue
            for p in s.get('picks', []):
                if p.get('price') and p['mint'] not in first: first[p['mint']] = dict(p, t=s['t'])
    return first


def bucket_stats(rows, key, label):
    g = collections.defaultdict(list)
    for r in rows: g[key(r)].append(r['ret'])
    print(f"\n  by {label}:")
    for k, v in sorted(g.items(), key=lambda kv: -len(kv[1])):
        if len(v) < 2: continue
        print(f"    {str(k)[:34]:34} n={len(v):3}  median {statistics.median(v) * 100:+6.1f}%  avg {statistics.mean(v) * 100:+6.1f}%  "
              f"hit +25% {sum(x >= .25 for x in v) / len(v) * 100:3.0f}%  hit -25% {sum(x <= -.25 for x in v) / len(v) * 100:3.0f}%")


def main():
    files = sys.argv[1:] or [f for f in (os.path.join(HERE, 'live', 'narrative_snapshots.jsonl'), os.path.join(HERE, 'tracker_data', 'narrative_snapshots.jsonl')) if os.path.exists(f)]
    cand = load_candidates(files)
    px = FS.prices(list(cand))
    rows = []
    for m, p in cand.items():
        if m in px and p['price']:
            rows.append(dict(p, ret=px[m] / p['price'] - 1, hours=(time.time() - p['t']) / 3600))
    print(f"Narrative candidates logged: {len(cand)}, re-priced now: {len(rows)} (avg {statistics.mean(r['hours'] for r in rows):.1f} h after first seen)")
    if not rows: return
    bucket_stats(rows, lambda r: 'passed checks' if r['ok'] else 'failed checks', 'passed vs failed')
    bucket_stats(rows, lambda r: (r.get('link') or 'name match').split(':')[0], 'how it was linked')
    bucket_stats(rows, lambda r: 'n/a' if r.get('chg24h') is None else '<+50%' if r['chg24h'] < 50 else '+50-150%' if r['chg24h'] < 150 else '+150-300%' if r['chg24h'] < 300 else '>+300%', '24h move when first seen')
    bucket_stats(rows, lambda r: 'n/a' if r.get('liq') is None else '<$8k' if r['liq'] < 8e3 else '$8-30k' if r['liq'] < 3e4 else '$30-150k' if r['liq'] < 1.5e5 else '>$150k', 'liquidity when first seen')
    bucket_stats(rows, lambda r: 'n/a' if r.get('competitors') is None else '0-2 others' if r['competitors'] <= 2 else '3-10 others' if r['competitors'] <= 10 else '>10 others', 'coins chasing the same topic')
    best = sorted(rows, key=lambda r: -r['ret'])[:8]; worst = sorted(rows, key=lambda r: r['ret'])[:5]
    print("\n  biggest moves since first seen:")
    for r in best + worst:
        print(f"    {(r.get('sym') or '?')[:12]:12} {r['ret'] * 100:+7.1f}%  {'PASS' if r['ok'] else 'fail'}  topic '{r['topic']}'  via {(r.get('link') or 'name')[:40]}  "
              f"{'' if r['ok'] else 'failed: ' + ', '.join((r.get('failed') or [])[:2])}")
    lp = os.path.join(HERE, 'live', 'live_paper.json')
    if os.path.exists(lp):
        S = json.load(open(lp)); tr = S['trades']
        print(f"\nLive paper: {len(tr)} closed trades, realized ${sum(t['pnl'] for t in tr):+.2f}; open: "
              + ', '.join(f"{p['sym']} {p.get('last_ret', 0) * 100:+.1f}%" for p in S['positions'].values()))
        for t in tr: print(f"    {t['sym']:10} {t['kind']:9} {t['hours']:5.1f}h  ${t['pnl']:+.2f}  {t['reason']}")


if __name__ == '__main__':
    main()
