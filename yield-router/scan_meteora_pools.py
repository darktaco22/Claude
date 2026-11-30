"""Download Meteora DLMM pool list (creation time, tokens, TVL, volume) for a pool-creation history."""
import json, os, time, urllib.request, sys
UA = {'User-Agent': 'Mozilla/5.0 (research)', 'accept': 'application/json'}
fetch = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'meteora')
os.makedirs(OUT, exist_ok=True)
first = fetch('https://dlmm.datapi.meteora.ag/pools?page=1&page_size=1000')
pages = first['pages']; print('pages', pages, 'total', first['total'], flush=True)
for p in range(1, pages + 1):
    f = os.path.join(OUT, f'p{p}.json')
    if os.path.exists(f): continue
    for a in range(6):
        try:
            d = fetch(f'https://dlmm.datapi.meteora.ag/pools?page={p}&page_size=1000'); break
        except Exception as e:
            time.sleep(3 * (a + 1))
    else:
        print('failed page', p, flush=True); continue
    rows = [dict(a=x['address'], x=x['token_x']['symbol'], xm=x['token_x']['address'], y=x['token_y']['symbol'], c=x['created_at'],
                 tvl=x['tvl'], v24=x['volume']['24h'], bin=x['pool_config']['bin_step']) for x in d['data']]
    json.dump(rows, open(f, 'w'))
    if p % 10 == 0: print('page', p, flush=True)
    time.sleep(0.2)
print('done', flush=True)
