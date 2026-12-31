"""Question 118, step 1: freeze the markets. python3 -I pick.py <folder>. 40 best by today's snapshot (1 cent away, at most 2 per story, gap up to 6 cents) + 40 calm ones drawn by a fixed seed ($3 to $60 a day per $1,000, ends in over 30 days)."""
import json, random, sys
W = sys.argv[1].rstrip('/') + '/'; O = [o for o in json.load(open(W + 'step0.json')) if o['lab'] == '1 cent' and o['cost'] <= 210]; M = {m['tokens'][0]['token_id']: m for m in json.load(open(W + 'markets.json'))}
story = lambda o: M[o['id']].get('neg_risk_market_id') or ' '.join(o['q'].split()[:4]); n, out = {}, []
for o in sorted(O, key=lambda o: -o['per']):
    if o['gap'] <= .06 and n.get(story(o), 0) < 2 and len(out) < 40: n[story(o)] = n.get(story(o), 0) + 1; out.append(dict(o, group='best'))
L = [o for o in O if 3 <= o['per'] <= 60 and o['left'] > 30 and o['gap'] <= .06 and not n.get(story(o))]; random.Random(118).shuffle(L)
for o in L:
    if n.get(story(o), 0) < 1 and sum(x['group'] == 'calm' for x in out) < 40: n[story(o)] = 1; out.append(dict(o, group='calm'))
for o in out: m = M[o['id']]; o.update(cond=m['condition_id'], tick=m['minimum_tick_size'], oth=m['tokens'][1]['token_id'], tags=m.get('tags', [])[:6], end=m['end_date_iso'])
json.dump(out, open(W + 'chosen.json', 'w')); print(len(out)); [print(f"{o['group']} ${o['per']:.0f} pays {o['rate']:g} mid {o['mid']:.2f} gap {o['gap']:.3f} min {o['ms']} ends {o['left']}d {o['q']}") for o in out[:22] + out[40:52]]
