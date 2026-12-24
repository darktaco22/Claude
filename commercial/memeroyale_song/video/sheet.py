"""Graded contact sheet of whatever frames exist: python3 sheet.py FRAMES OUT.jpg [ids] [cols]"""
import os, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade as G
import json
src, out = sys.argv[1:3]
ids = sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] != 'all' else None
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 6
meta = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'edl.json')))
def one(a):
    f, m = a
    rgb, idx = G.read(f'{src}/f_{f:04d}.exr')
    h, w = idx.shape
    y = G.finish(rgb, idx, f, size=(w, h), **m['grade'])
    im = Image.fromarray((G.add_grain(y, f, 0.02) * 255).astype('uint8')).resize((480, 270), Image.LANCZOS)
    ImageDraw.Draw(im).text((4, 2), f"{m['id']} {f}  w{(y > 0.9).mean() * 100:.0f} b{(y < 0.03).mean() * 100:.0f}", fill=255 if y[:20, :200].mean() < .5 else 0)
    return np.asarray(im)
if __name__ == '__main__':
    jobs = [(f, m) for m in meta if not ids or m['id'] in ids for f in range(m['f0'], m['f1'] + 1) if os.path.exists(f'{src}/f_{f:04d}.exr')]
    with Pool(4) as p:
        ims = p.map(one, jobs)
    while len(ims) % cols:
        ims.append(np.zeros((270, 480), 'uint8'))
    Image.fromarray(np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)])).save(out, quality=88)
    print(len(jobs), 'stills')
