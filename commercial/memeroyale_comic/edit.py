"""The edit: clips (/root/gp/clips/NAME.mp4 + NAME.txt "first count") or picture folders in the order of cut.py -> one film, with the name of every game in a comic caption and a page turn of three panels between games.
edit.py OUT.mp4 [from shot] [to shot]     picture only; stops and lists what is missing unless HOLES=1 (black with the shot's name). edit.py --wipe A.jpg B.jpg OUT.jpg: look at the page turn
The page turn lies over the first eight frames of the new shot (the old shot's last frame is held under it), so the timing of the film never moves."""
import os
import subprocess
import sys

import cv2
import numpy as np
import cut
import hud
W, H, NW = 1920, 804, 8
DIRS = dict(room='/dev/shm/roomf', dive='/dev/shm/dive', ride='/dev/shm/ride', home='/dev/shm/homef')
NAMES = dict(leap=('ARCADIA', 'ffd24a'), bat1=('BATON FACTORY', '3dffa0'), race1=('CHICKEN SHOOTER', 'ff9a3a'), race0=('MEME RACE', '37e0ff'), army1=('WAR CITY', 'ff6a4a'), hop=('SKYHOP TOWER', 'ffa8dc'),
             sam1=('A HUNDRED BLADES', 'ff4a3a'), temple1=('TEMPLE RUSH', 'b8e04a'), ember1=('ARENA OF EMBERS', 'ffae3a'))
WIPE = ('bat1', 'dash1', 'race0', 'dash2', 'hop', 'dash3', 'temple1', 'ember1', 'door3')


def ss(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def back(x):
    """Arrives a little too far, then sits."""
    x = min(1, max(0, x)) - 1
    return 1 + 2.1 * x ** 3 + 1.1 * x ** 2


def wipe(a, b, k, flip=0):
    """a, b: pictures 0..1, k = 0..NW-1."""
    e = [(-200, -200), (W * .37, W * .30), (W * .71, W * .64), (W + 200, W + 200)]               # edges of the panels: x at the top, x at the bottom
    if flip:
        e = [(W - p, W - q) for p, q in e[::-1]]
    o = a * (1 - .35 * ss(k / 4))
    gut = 15 * (1 - ss((k - 5) / 2.6))
    for i in range(3):
        u = back((k + 1 - .9 * i) / 4.6)
        if k + 1 - .9 * i <= 0:
            continue
        dy = (1 - u) * H * 1.08 * (-1 if (i + flip) % 2 else 1)
        P = np.float32([[e[i][0], -60], [e[i + 1][0], -60], [e[i + 1][1], H + 60], [e[i][1], H + 60]]) + np.float32([0, dy])
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [np.int32(P * 16)], 255, cv2.LINE_AA, 4)
        m = m[..., None].astype(np.float32) / 255
        c = cv2.warpAffine(b, np.float32([[1, 0, 0], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        o = o * (1 - m) + c * m
        if gut > .6:
            l = np.zeros((H, W), np.uint8)
            cv2.polylines(l, [np.int32(P * 16)], True, 255, int(gut * 1.9), cv2.LINE_AA, 4)
            l = l[..., None].astype(np.float32) / 255
            o = o * (1 - l) + np.float32([.10, .04, .08]) * l
            l = np.zeros((H, W), np.uint8)
            cv2.polylines(l, [np.int32(P * 16)], True, 255, max(1, int(gut)), cv2.LINE_AA, 4)
            l = l[..., None].astype(np.float32) / 255
            o = o * (1 - l) + np.float32([.94, .98, 1.0]) * l
    return o


def frames(s, a, n):
    """BGR uint8 pictures a .. a + n - 1 of a shot, or None for each one missing."""
    c = f'/root/gp/clips/{s}.mp4'
    d = DIRS.get(s, f'/dev/shm/full/{s}')
    if os.path.exists(c):
        f0, k = map(int, open(c[:-3] + 'txt').read().split())
        if f0 <= a and a + n <= f0 + k:
            p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', c, '-vf', f'trim=start_frame={a - f0}:end_frame={a - f0 + n},scale=out_color_matrix=bt601', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
            for _ in range(n):
                q = p.stdout.read(W * H * 3)
                yield np.frombuffer(q, np.uint8).reshape(H, W, 3) if len(q) == W * H * 3 else None
            p.stdout.close()
            p.wait()
            return
    for f in range(a, a + n):
        yield cv2.imread(f'{d}/{f:04d}.jpg') if os.path.exists(f'{d}/{f:04d}.jpg') else None


def missing(L):
    o = []
    for s, a, n in L:
        c = f'/root/gp/clips/{s}.txt'
        if os.path.exists(c[:-3] + 'mp4'):
            f0, k = map(int, open(c).read().split())
            if f0 <= a and a + n <= f0 + k:
                continue
        d = DIRS.get(s, f'/dev/shm/full/{s}')
        k = sum(not os.path.exists(f'{d}/{f:04d}.jpg') for f in range(a, a + n))
        if k:
            o.append((s, k))
    return o


def main(out, A=None, B=None):
    L = cut.CUT
    N = [c[0] for c in L]
    L = L[N.index(A) if A else 0:N.index(B) + 1 if B else None]
    m = missing(L)
    print(sum(c[2] for c in L), 'frames; missing', m, flush=True)
    if m and not os.environ.get('HOLES'):
        sys.exit(1)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', os.environ.get('PRESET', 'medium'), '-crf', os.environ.get('CRF', '17'), '-tune', 'animation',
                          '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-pix_fmt', 'yuv420p', '-threads', '3', out], stdin=subprocess.PIPE)
    last, nw = None, 0
    for s, a, n in L:
        under = last
        for i, im in enumerate(frames(s, a, n)):
            if im is None:
                im = np.zeros((H, W, 3), np.uint8)
                cv2.putText(im, f'{s} {a + i}', (60, 120), 0, 2, (255, 255, 255), 3)
            w, c = s in WIPE and i < NW and under is not None, s in NAMES and 9 <= i < 50
            if w or c:
                x = im.astype(np.float32) / 255
                if c:
                    x = hud.draw(x[:, :, ::-1], [dict(kind='cap', t=NAMES[s][0], col=NAMES[s][1], age=i - 9, n=min(40, n - 10), y=724, size=58)], i)[:, :, ::-1]
                if w:
                    x = wipe(under, x, i, nw % 2)
                im = (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
            p.stdin.write(np.ascontiguousarray(im).tobytes())
        last = im.astype(np.float32) / 255
        nw += s in WIPE
    p.stdin.close()
    print('done', p.wait(), out)


if __name__ == '__main__':
    if sys.argv[1] == '--wipe':
        a, b = (cv2.resize(cv2.imread(q), (W, H)).astype(np.float32) / 255 for q in sys.argv[2:4])
        b = hud.draw(b[:, :, ::-1], [dict(kind='cap', t='ARENA OF EMBERS', col='ffae3a', age=12, n=40, y=724, size=58)], 12)[:, :, ::-1]
        g = [cv2.resize(wipe(a, b, k, 0), (960, 402), interpolation=cv2.INTER_AREA) for k in range(NW)]
        cv2.imwrite(sys.argv[4], np.vstack([np.hstack(g[i:i + 2]) for i in range(0, NW, 2)]) * 255)
    else:
        main(*sys.argv[1:4])
