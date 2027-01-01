"""Question 127. python3 -I get.py <folder>: list of closed events by tag, sample, daily price histories; resumable; exit 3 after 105 minutes"""
import json, os, random, re, subprocess, sys, time
W = sys.argv[1].rstrip('/') + '/'; last = [0.]; t0 = time.time(); TAGS = 'politics geopolitics world tech business crypto pop-culture'.split()
MON = 'January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec'; PAT = re.compile(rf'\b(by|before|in)\b (the )?(end of |mid-?|early |late )?(({MON})\b|20\d\d|Q[1-4]|\d{{1,2}}/\d)', re.I)
def get(u):
    for k in range(5):
        time.sleep(max(0, last[0] + 2.5 - time.time())); last[0] = time.time()
        try:
            d = json.loads(subprocess.run(['curl', '-s', '--compressed', '-m', '40', '-A', 'research-client/1.0', u], capture_output=True, text=True).stdout)
            if isinstance(d, list) or (isinstance(d, dict) and not d.get('error')): return d
        except Exception: pass
        time.sleep(6 * (k + 1))
def stop():
    if time.time() - t0 > 6300: print('RELAUNCH'); sys.exit(3)
if not os.path.exists(W + 'list.json'):
    seen = json.load(open(W + 'part.json')) if os.path.exists(W + 'part.json') else dict(done=[], m={})
    for tag in TAGS:
        for y in range(2025, 2027):
            for mo in range(1, 13):
                key = f'{tag}{y}-{mo:02d}'
                if key in seen['done']: continue
                a = f'{y}-{mo:02d}-01'; b = f'{y + (mo == 12)}-{mo % 12 + 1:02d}-01'
                for off in range(0, 2000, 100):
                    d = get(f'https://gamma-api.polymarket.com/events?closed=true&limit=100&offset={off}&tag_slug={tag}&end_date_min={a}T00:00:00Z&end_date_max={b}T00:00:00Z&order=id&ascending=true') or []
                    for e in d:
                        for m in e.get('markets') or []:
                            try: o = json.loads(m.get('outcomes') or '[]'); p = [float(x) for x in json.loads(m.get('outcomePrices') or '[]')]; c = json.loads(m.get('clobTokenIds') or '[]')
                            except Exception: continue
                            if o != ['Yes', 'No'] or len(c) != 2 or sorted(p) != [0., 1.] or not PAT.search(m.get('question') or '') or not m.get('endDate') or not (m.get('startDate') or m.get('createdAt')): continue
                            seen['m'][m['id']] = dict(ev=e['id'], title=e['title'], q=m['question'], start=m.get('startDate') or m['createdAt'], end=m['endDate'], closed=m.get('closedTime'), yes=p[0], tok=c[0], tag=tag, fee=(m.get('feeSchedule') or {}).get('rate') if m.get('feesEnabled') else 0, vol=m.get('volume'))
                    if len(d) < 100: break
                seen['done'].append(key); json.dump(seen, open(W + 'part.json', 'w')); stop()
        print(tag, 'markets so far', len(seen['m']), flush=True)
    days = lambda m: (time.mktime(time.strptime(m['end'][:10], '%Y-%m-%d')) - time.mktime(time.strptime(m['start'][:10], '%Y-%m-%d'))) / 86400; R = random.Random(127); M = [dict(m, id=i) for i, m in sorted(seen['m'].items()) if days(m) >= 20 and '2025-01-01' <= m['end'][:10] <= '2026-12-31']; R.shuffle(M); n, out = {}, []
    for m in M:
        if n.get(m['ev'], 0) < 4: n[m['ev']] = n.get(m['ev'], 0) + 1; out.append(m)
    print('fitting', len(M), 'after at most 4 per event', len(out)); json.dump(out[:1500], open(W + 'list.json', 'w'))
L = json.load(open(W + 'list.json')); f = open(W + 'hist.jsonl', 'a'); have = {json.loads(l)['id'] for l in open(W + 'hist.jsonl')}; bad = 0
for m in L:
    if m['id'] in have: continue
    stop(); h = get(f"https://data-api.polymarket.com/v2/prices-history?token_id={m['tok']}&interval=max&bucketSeconds=86400")        # the clob address was retired on 2027-01-01
    if h is None: bad += 1; print('no answer', m['id'], flush=True); assert bad < 5, 'five failed requests: look at the address'; continue
    f.write(json.dumps(dict(id=m['id'], h=[(x['timestamp'], x['price']) for x in h['data'] if x['resolution_seconds']])) + '\n'); f.flush()     # the last row (0 seconds) is the settlement, not a price
print('DONE', len(L))
