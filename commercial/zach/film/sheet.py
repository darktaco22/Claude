"""Contact sheet: python3 sheet.py DIR OUT.jpg [thumb_w] -> one row per shot (start/middle/end)."""
import glob, os, sys
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]
tw = int(sys.argv[3]) if len(sys.argv) > 3 else 240
th = tw * 16 // 9
fs = sorted(glob.glob(f'{d}/*.png'))
rows = {}
for f in fs:
    rows.setdefault(os.path.basename(f).split('_')[0], []).append(f)
keys = sorted(rows, key=lambda k: min(rows[k]))
cols = max(len(v) for v in rows.values())
sheet = Image.new('RGB', (tw * cols * ((len(keys) + 1) // 2 > 0 and 2), th * ((len(keys) + 1) // 2)), (30, 30, 30))
for i, k in enumerate(keys):
    r, half = i // 2, i % 2
    for j, f in enumerate(rows[k]):
        im = Image.open(f).convert('RGB').resize((tw, th))
        ImageDraw.Draw(im).text((6, 6), os.path.basename(f)[:-4], fill=(255, 255, 0))
        sheet.paste(im, ((half * cols + j) * tw, r * th))
sheet.save(out, quality=88)
