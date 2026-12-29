"""Runs a scene: a list of states over time, the rules of STYLE.md (blink before a line, the head turns first, poses pop, a walk rocks), 12 drawings a second. Equal drawings are rendered once."""
import json
import math
import os
import shutil
import subprocess
import sys
import zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wave
from cut import Doll, R, bpy, joint, np, setup, show, snap
import cast
from script import L, S
DPS = 12
J = json.load(open(os.environ.get('TIME', '/root/rej/time.json')))
VO = os.environ.get('VO', '/root/rej/vo3')
SCN = {k[0]: v for k, v in J['scenes'].items()}
_k = sorted(SCN.values()) + [J['end']]
SPAN = {k: (0 if k == '1' else v, _k[_k.index(v) + 1]) for k, v in SCN.items()}
T = lambda i, o=0.0: J['lines'][i][0] + o                       # start of a line
E = lambda i, o=0.0: sum(J['lines'][i]) + o                     # its end
B = lambda s, o=0.0: next(a for a, d, k in J['biz'] if k.startswith(s)) + o


def lips(i):
    """Mouth of every drawing of a line, out of its sound: loudness opens it, brightness makes it an E, darkness an O."""
    with wave.open(f'{VO}/{i}.wav') as q:
        sr, x = q.getframerate(), np.frombuffer(q.readframes(q.getnframes()), np.int16) / 32768
    n, o, f = sr // DPS, [], None
    e = np.array([np.sqrt((x[a:a + n] ** 2).mean()) for a in range(0, len(x), n)])
    e = e / (np.percentile(e, 95) + 1e-9)
    for a, v in zip(range(0, len(x), n), e):
        s = np.abs(np.fft.rfft(x[a:a + n] * np.hanning(len(x[a:a + n]))))
        f = np.fft.rfftfreq(len(x[a:a + n]), 1 / sr)
        hi, lo = s[(f > 1800) & (f < 6000)].sum(), s[(f > 150) & (f < 700)].sum() + 1e-9
        m = 'shut' if v < .13 else 'ee' if hi / lo > 1.1 else 'mid' if v < .5 else 'oo' if hi / lo < .22 else 'open'
        if o[-2:] == [m, m] and m != 'shut':                    # never one shape for long
            m = {'open': 'mid', 'mid': 'open', 'ee': 'mid', 'oo': 'mid'}[m]
        o.append(m)
    return o, e


class Stage:
    def __init__(s, n):
        s.n, (s.t0, s.t1) = n, SPAN[n]
        s.sc, s.cam = setup()
        s.w, s.ev, s.go_, s.cuts, s.fx, s.say, s.shk = {}, [], [], [], [], [], []

    # ---- building
    def add(s, name, doll=None, **st):
        s.w[name] = doll or cast.MAKE[name.rstrip('0123456789')]()
        s.ev.append((-1, len(s.ev), name, {**dict(x=0, y=-3.6, z=1, scale=1), **st}))
        return s.w[name]

    def prop(s, name, j, **st):
        st = {**dict(x=j.location[0], y=j.location[1], z=j.location[2], rot=math.degrees(j.rotation_euler[2]), scale=j.scale[1]), **st}
        s.w[name] = j
        s.ev.append((-1, len(s.ev), name, st))
        return j

    def at(s, t, names, **st):
        for n in names.split():
            s.ev.append((t, len(s.ev), n, st))

    def go(s, t, names, d, x=None, y=None, dx=0, dy=0, hop=.16, rock=6, step=2):
        """Walk: the whole card rocks from foot to foot and hops. hop=0 rock=0: slide."""
        for n in names.split():
            s.go_.append((t, d, n, x, y, dx, dy, hop, rock, step))

    def cut(s, t, x, y, w, to=None):
        """Camera from t on. to=(x, y, w): a push, spread over the shot."""
        s.cuts.append((t, (x, y, w), to))

    def shake(s, t, d, a):
        s.shk.append((t, d, a))

    def line(s, i, who, t=None, amp=1):
        s.say.append((T(i) if t is None else t, i, who, *lips(i)))

    def cycle(s, t0, t1, sets, step=2):
        """Swap whole drawings (fire, rain, static)."""
        def f(t, d):
            for k, o in enumerate(sets):
                show(o, t0 <= t < t1 and (d // step) % len(sets) == k)
        s.fx.append(f)

    # ---- running
    def state(s, t, d):
        st = {n: {} for n in s.w}
        ev = sorted([(a, k, n, 0, v) for a, k, n, v in s.ev if a <= t + .042] + [(g[0], 1e9, g[2], 1, g) for g in s.go_ if g[0] <= t + .042], key=lambda e: (e[0], e[1]))
        for a, _, n, mv, v in ev:
            q = st[n]
            if not mv:
                q.update(v)
                continue
            _, dur, _, x, y, dx, dy, hop, rock, step = v
            u = min(1, max(0, t - a) / dur) if dur else 1
            x1, y1 = q['x'] + dx if x is None else x, q['y'] + dy if y is None else y
            q['x'], q['y'] = q['x'] + (x1 - q['x']) * u, q['y'] + (y1 - q['y']) * u
            q['rot_'], q['hop_'] = (rock * (1 if (d // step) % 2 else -1), hop * abs(math.sin((d % (2 * step)) * math.pi / (2 * step)))) if u < 1 else (0, 0)
        talk = None
        for t0, i, who, m, e in s.say:
            k = int(round((t - t0) * DPS))
            if 0 <= k < len(m):
                talk = who
                st[who].update(mouth=m[k], nod=1 if e[k] > .75 and k % 4 < 2 else 0, talk=1)
            elif k in (-3, -2):
                st[who]['blink'] = 1                            # you blink before you speak
        for n, q in st.items():
            if not isinstance(s.w[n], Doll):
                continue
            h = zlib.crc32(n.encode())
            if (d + h) % 47 < 2 and not q.get('talk') and q.get('mood') != 'shock' and not q.get('stare'):
                q['blink'] = 1
            if q.get('dir') is None:                             # listeners look at whoever talks
                a = st.get(talk, {}).get('x')
                q['dir'] = 0 if a is None or talk == n or abs(a - q['x']) < 1 or abs(a - q['x']) > 16 else (1 if a > q['x'] else -1)
            q['rot'] = q.get('rot', 0) + q.get('rot_', 0)
            q['y'] += q.get('hop_', 0)
        return st

    def view(s, t, d):
        c = [k for k, v in enumerate(s.cuts) if v[0] <= t + .042]
        k = max(c, key=lambda q: s.cuts[q][0])
        t0, a, to = s.cuts[k]
        x, y, w = a
        if to:
            t1 = min([v[0] for v in s.cuts if v[0] > t0 + 1e-6] + [s.t1])
            u = max(0, t - t0) / max(.1, t1 - t0)
            x, y, w = (p + (q - p) * u for p, q in zip(a, to))
        for a0, dur, amp in s.shk:
            if a0 <= t < a0 + dur:
                f = amp * (1 - (t - a0) / dur)
                x, y = x + f * (1 if d % 2 else -1), y + f * (.7 if d % 4 < 2 else -.7)
        return round(x, 3), round(y, 3), round(w, 3)

    def draw(s, t, d):
        st = s.state(t, d)
        for n, j in s.w.items():
            q = st[n]
            if isinstance(j, Doll):
                j.pose(q, d)
            else:
                j.location = (q['x'], q['y'], q['z'])
                j.rotation_euler[2] = R(q['rot'] + q.get('rot_', 0))
                k = q['scale'] if not q.get('hide') else 1e-4
                j.scale = (k * (-1 if q.get('flip') else 1), k, 1)
        for f in s.fx:
            f(t, d)
        for n, j in s.w.items():                                 # strings hang from wherever the hands are
            for q, (c, hx, hy) in zip(getattr(j, 'cords', []), getattr(j, 'str', [])):
                if st[n].get('hide') or st[n].get('nostr'):
                    q.scale = (1e-4,) * 3
                    continue
                v, k = c.rotation_euler[2], st[n].get('scale', 1)
                x, y = c.location[0] + math.cos(v) * hx - math.sin(v) * hy, c.location[1] + math.sin(v) * hx + math.cos(v) * hy
                q.location, q.scale = (st[n]['x'] + x * k, st[n]['y'] + y * k, st[n]['z'] - .1), (1, 1, 1)
        return s.view(t, d)

    def key(s):
        """What the picture consists of; equal keys, equal picture."""
        v = []
        for o in bpy.data.objects:
            if o.type == 'EMPTY':
                v += [round(q, 3) for q in (*o.location, o.rotation_euler[2], *o.scale[:2])]
            elif o.type != 'CAMERA':
                v.append(o.hide_render)
        return zlib.crc32(repr(v).encode())

    def run(s):
        """film.py -- N OUT [stills t,t,...]"""
        a = sys.argv[sys.argv.index('--') + 1:]
        out = a[1]
        os.makedirs(out, exist_ok=True)
        s.fallback()
        if len(a) > 2:
            for q in a[2].split(';'):
                t = float(q) if q[0].isdigit() else eval(q)
                d = int(round(t * DPS))
                snap(s.sc, s.cam, f'{out}/{s.n}_{t:07.2f}.png', *s.draw(d / DPS, d))
                print('STILL', s.n, round(t, 2), flush=True)
            return
        i, n = map(int, os.environ.get('PART', '0/1').split('/'))
        d0, d1 = int(round(s.t0 * DPS)), int(round(s.t1 * DPS))
        c = np.linspace(d0, d1, n + 1).round().astype(int)
        mp4 = f'{out}/s{s.n}_{i:02d}.mkv'
        if os.path.exists(mp4):
            return print('have', mp4)
        tmp = f'/dev/shm/rej_{s.n}_{i:02d}'
        shutil.rmtree(tmp, ignore_errors=True)
        os.makedirs(tmp)
        seen, new = {}, 0
        for d in range(c[i], c[i + 1]):
            v = s.draw(d / DPS, d)
            bpy.context.view_layer.update()
            k = (v, s.key())
            p = f'{tmp}/{d - c[i]:05d}.png'
            if k in seen:
                os.link(seen[k], p)
            else:
                snap(s.sc, s.cam, p, *v)
                seen[k], new = p, new + 1
            if (d - c[i]) % 24 == 0:
                print('SCENE', s.n, 'part', i, d - c[i], '/', c[i + 1] - c[i], 'new', new, flush=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(DPS), '-i', f'{tmp}/%05d.png', '-r', '24', '-c:v', 'libx264', '-crf', '11', '-preset', 'medium', '-pix_fmt', 'yuv444p', mp4 + '.tmp.mkv'], check=True)
        os.replace(mp4 + '.tmp.mkv', mp4)
        shutil.rmtree(tmp)
        print('DONE', mp4, 'drawings', new, 'of', c[i + 1] - c[i], flush=True)

    def fallback(s):
        if not s.cuts or min(c[0] for c in s.cuts) > s.t0:
            s.cuts.insert(0, (-2, (0, 0, 16), None))
