"""python3 pack.py EXR_DIR OUT_DIR : finished EXR frames -> f_####.jpg (8-bit log luma, channel mix baked) + m_####.png
(subject mask, half size). The EXR is deleted once both files are written."""
import json, os, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grade as G
src, dst = sys.argv[1:3]
E = json.load(open(HERE + '/edl.json'))
def one(name):
    f = int(name[2:6])
    m = next(s for s in E if s['f0'] <= f <= s['f1'])
    rgb, idx = G.read(f'{src}/{name}')
    im = Image.fromarray(((idx > 0.5) * 255).astype(np.uint8))
    im.resize((im.width // 2, im.height // 2), Image.BOX).quantize(8).save(f'{dst}/m_{f:04d}.png', optimize=True)
    t = f'{dst}/t_{f:04d}.jpg'
    Image.fromarray(G.pack(rgb, m['grade'].get('mix', 'pan'), f)).save(t, quality=94)
    os.replace(t, f'{dst}/f_{f:04d}.jpg')
    os.remove(f'{src}/{name}')
if __name__ == '__main__':
    n = sorted(x for x in os.listdir(src) if x.startswith('f_') and x.endswith('.exr'))
    with Pool(3) as p:
        p.map(one, n)
    print('packed', len(n))
