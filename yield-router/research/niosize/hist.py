"""Question 142: money used in NIO's older trades, from the hourly backups in git. python3 -I hist.py <repo folder> <out.json>"""
import json, subprocess, gzip, time, sys
b, out = sys.argv[1:3]; S = json.load(open(b + '/live/live_paper.json')); N = [x for x in S['trades'] if x['sym'] == 'NIO']; need = {round(x['t_in']): x for x in N if not x.get('usd0')}
cs = [c.split() for c in subprocess.run(['git', '-C', b, 'log', '--format=%H %ct', '--reverse', '--', 'live/backup/live_paper.json.gz', 'live/live_paper.json'], capture_output=True, text=True).stdout.split('\n') if c]; got = {}; seen = 0
for h, ct in cs:
    ct = int(ct)
    if not any(k - 60 <= ct <= x['t_out'] + 600 for k, x in need.items() if k not in got): continue
    for path, gz in (('live/backup/live_paper.json.gz', 1), ('live/live_paper.json', 0)):
        r = subprocess.run(['git', '-C', b, 'show', f'{h}:yield-router/{path}'], capture_output=True).stdout
        if not r: continue
        try: d = json.loads(gzip.decompress(r) if gz else r)
        except Exception: continue
        seen += 1
        for p in d['positions'].values():
            if p.get('sym') == 'NIO':
                t = p.get('t_in') or p.get('t') or p.get('opened'); got.setdefault(round(t) if t else -ct, {k: v for k, v in p.items() if isinstance(v, (int, float, str))})
        break
print('commits read', seen, 'positions', len(got)); print(list(got.items())[:1]); json.dump(got, open(out, 'w'))
