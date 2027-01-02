"""Question 133: real funding payments for the same coin-months. Exit 3 = run it again. python3 -I fund.py <data folder>"""
import csv, glob, io, os, sys, time, urllib.error, urllib.parse, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
W = sys.argv[1].rstrip('/') + '/'; os.makedirs(W + 'f', exist_ok=True); T0 = time.time(); J = [os.path.basename(f)[:-4] for f in glob.glob(W + 'g/*.npy')]
def one(x):
    s, m = x.rsplit('_', 1); f = f'{W}f/{x}.npy'; u = f'https://data.binance.vision/data/futures/um/monthly/fundingRate/{s}/{s}-fundingRate-{m}.zip'
    if os.path.exists(f) or time.time() - T0 > 6600: return
    for k in range(6):
        try: b = urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u, safe=':/'), headers={'User-Agent': 'research-client/1.0'}), timeout=40).read(); break
        except urllib.error.HTTPError as e:
            if e.code == 404: b = None; break
            time.sleep(30 if e.code == 429 else 3 + 3 * k)
        except Exception: time.sleep(3 + 3 * k)
    else: print('later:', x, flush=True); return
    R = []
    if b: z = zipfile.ZipFile(io.BytesIO(b)); R = [(round(int(r[0]) / 3.6e6) - 18506 * 24, float(r[-1])) for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))) if r and r[0][:1].isdigit()]
    np.save(f + '.t.npy', np.array(R).reshape(-1, 2)); os.replace(f + '.t.npy', f)
with ThreadPoolExecutor(12) as ex: list(ex.map(one, sorted(J)))
h = [x for x in J if os.path.exists(f'{W}f/{x}.npy')]; print(len(h), 'of', len(J), 'in', round(time.time() - T0), 's, empty', sum(len(np.load(f'{W}f/{x}.npy')) == 0 for x in h)); sys.exit(0 if len(h) == len(J) else 3)
