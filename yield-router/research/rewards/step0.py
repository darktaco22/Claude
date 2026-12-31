"""Question 118, step 0. python3 -I step0.py <folder>: our share of the rewards from one snapshot. Books are of the first outcome; a bid there equals an offer on the other one."""
import datetime as D, json, sys
W = sys.argv[1].rstrip('/') + '/'; M = json.load(open(W + 'markets.json')); B = json.load(open(W + 'books.json')); now = D.datetime.now(D.timezone.utc); O = []; why = {}
def no(k): why[k] = why.get(k, 0) + 1
for m in M:
    r = sum(x['rewards_daily_rate'] for x in m['rewards']['rates']); v = m['rewards']['max_spread'] / 100; ms = m['rewards']['min_size']; b = B.get(m['tokens'][0]['token_id']); tick = m['minimum_tick_size']
    if not b or not b['bids'] or not b['asks']: no('no book'); continue
    try: left = (D.datetime.fromisoformat(m['end_date_iso'].replace('Z', '+00:00')) - now).total_seconds() / 86400
    except Exception: left = None
    if left is None or left < 3: no('ends within 3 days or no date'); continue
    if m.get('game_start_time'):
        g = (D.datetime.fromisoformat(m['game_start_time'].replace('Z', '+00:00')) - now).total_seconds() / 86400
        if g < 3: no('game soon'); continue
    bid = sorted(((float(x['price']), float(x['size'])) for x in b['bids']), reverse=True); ask = sorted((float(x['price']), float(x['size'])) for x in b['asks'])
    bb = next((p for p, s in bid if s >= ms), None); aa = next((p for p, s in ask if s >= ms), None)            # middle after leaving out orders too small to count
    if bb is None or aa is None or aa <= bb: no('no two sides'); continue
    mid = (bb + aa) / 2
    if not .05 <= mid <= .95: no('under 5 or over 95 cents'); continue
    sc = lambda L: sum(s * max(0, (v - abs(p - mid)) / v) ** 2 for p, s in L if s >= ms and abs(p - mid) <= v); q1, q2 = sc(bid), sc(ask)
    for lab, dist in (('1 cent', .01), ('half', v / 2)):
        dist = max(dist, tick); 
        if dist >= v: continue
        n = max(ms, 200 / 1.0); w = ((v - dist) / v) ** 2; share = n * w / (n * w + max(q1, q2)); share2 = n * w / (n * w + (q1 + q2) / 2); cost = n * (1 - 2 * dist); O.append(dict(q=m['question'][:70], rate=r, mid=round(mid, 3), gap=round(aa - bb, 3), v=v, ms=ms, left=round(left), lab=lab, cost=cost, usd=r * share, per=r * share / cost * 1000, q1=q1, q2=q2, id=m['tokens'][0]['token_id'], neg=m.get('neg_risk')))
print('left out', why, '| usable', len({o['id'] for o in O}))
for lab in ('1 cent', 'half'):
    L = sorted((o for o in O if o['lab'] == lab and o['cost'] <= 210), key=lambda o: -o['per']); print(f'\n{lab} from the middle: markets {len(L)}, middle one ${L[len(L) // 2]["per"]:.2f} a day per $1,000; ten best together ${sum(o["usd"] for o in L[:10]) / sum(o["cost"] for o in L[:10]) * 1000:.2f}; best 50: ${sum(o["usd"] for o in L[:50]) / sum(o["cost"] for o in L[:50]) * 1000:.2f}; best 200: ${sum(o["usd"] for o in L[:200]) / sum(o["cost"] for o in L[:200]) * 1000:.2f}')
    for o in L[:14]: print(f"  ${o['per']:7.2f} | pays {o['rate']:5g} a day | mid {o['mid']:.3f} gap {o['gap']:.3f} max {o['v']:.3f} min {o['ms']} | ends {o['left']} d | scores {o['q1']:.0f}/{o['q2']:.0f} | {o['q']}")
json.dump(O, open(W + 'step0.json', 'w'))
