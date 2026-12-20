"""The "2005 rap video" filter for Dead Man Rollin': runs on every rendered frame in post.

    python3 grade.py IN.png OUT.png [--look hype|gold|screw] [--frame N]
    python3 grade.py --dir IN_DIR OUT_DIR [--look ...]        # a whole frame sequence

What a 2005 Hype-Williams-era video looks like, and the step that fakes it:
  1. Diffusion / Pro-Mist glow: highlights bloom softly into the frame (threshold, wide + tight blur, screen-add).
  2. Bling "ting" glints: small, very bright specular hits on jewelry/chrome get a 4-point star (two long streaks,
     two short), the classic sparkle. Glints are found per frame from the image itself, so they twinkle with motion.
  3. Grade: lifted, tinted shadows and warm, glossy highlights; saturation pushed; a soft S-curve for contrast.
     - hype : glossy and saturated, cool teal shadows, warm skin (the light-bank stage, the street)
     - gold : amber/gold highlights, magenta-purple shadows (Houston night, the candy shop)
     - screw: purple-washed, desaturated, heavier glow (the chopped-and-screwed outro)
  4. Halation: a red fringe around the brightest highlights, like film.
  5. Slight chromatic aberration at the edges (the fisheye/cheap-lens look), vignette, and fine film grain.

The grain seed is the frame number, so grain moves frame to frame but a re-render of one frame is identical."""
import argparse
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

LOOKS = {
    #           lift (shadows)        gamma              gain (highlights)    sat   glow  glint  grain  contrast
    'hype':  dict(lift=(-0.010, 0.004, 0.016), gamma=(1.0, 1.0, 0.98), gain=(1.05, 1.0, 0.94), sat=1.3, glow=0.30,
                  glint=1.0, grain=0.016, contrast=0.30, halation=0.08, ca=1.0, vignette=0.32),
    'gold':  dict(lift=(0.008, -0.010, 0.014), gamma=(0.97, 1.0, 1.05), gain=(1.08, 1.0, 0.86), sat=1.25, glow=0.34,
                  glint=1.1, grain=0.018, contrast=0.30, halation=0.12, ca=1.0, vignette=0.36),
    'screw': dict(lift=(0.030, -0.005, 0.055), gamma=(1.0, 1.06, 0.95), gain=(0.98, 0.86, 1.06), sat=0.85, glow=0.50,
                  glint=0.7, grain=0.024, contrast=0.20, halation=0.06, ca=1.8, vignette=0.45),
}


def _srgb_to_lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def _lin_to_srgb(x):
    x = np.clip(x, 0, None)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def _blur(img, sigma):
    return np.stack([ndimage.gaussian_filter(img[..., c], sigma) for c in range(img.shape[-1])], -1)


def _luma(img):
    return img[..., 0] * 0.2126 + img[..., 1] * 0.7152 + img[..., 2] * 0.0722


def glow(lin, amount, scale):
    """Diffusion: everything over a soft threshold blooms; a tight and a wide blur together read as Pro-Mist."""
    y = _luma(lin)
    hi = lin * np.clip((y - 0.85) / 0.8, 0, 1)[..., None]
    tight = _blur(hi, 4 * scale)
    wide = _blur(hi, 22 * scale)
    return lin + amount * (0.55 * tight + 0.45 * wide)


def halation(lin, amount, scale):
    y = _luma(lin)
    hot = np.clip((y - 0.9) / 0.8, 0, 1)
    h = ndimage.gaussian_filter(hot, 9 * scale)
    out = lin.copy()
    out[..., 0] += amount * h
    out[..., 1] += amount * 0.25 * h
    return out


def find_glints(lin, max_n=6, scale=1.0, mask=None):
    """Small, very bright, high-contrast points (stone facets) = local maxima well above their surroundings.
    - mask (H x W, 0..1): the jewelry pass from the render (object index); glints only where it is set.
    - compact: the hot spot must be a point, not a line (a chrome rod's highlight) or an area (a lamp, the tee).
    - spaced: at least 45 px apart, strongest first, at most max_n per frame."""
    y = _luma(lin)
    size = max(5, int(9 * scale))
    peak = ndimage.maximum_filter(y, size=size) == y
    around = ndimage.uniform_filter(y, size=int(25 * scale))
    score = (y - around) * (y > (0.8 if mask is not None else 0.85))
    if mask is not None:
        score = score * (mask > 0.5)
    cand = np.argwhere(peak & (score > 0.35))
    if not len(cand):
        return []
    s = score[cand[:, 0], cand[:, 1]]
    out = []
    R = int(8 * scale)
    # with the jewelry mask, pave stones sit close together, so only reject real areas; without it, demand a point
    lim = (0.35 if mask is not None else 0.05) * (2 * R + 1) ** 2
    for i in np.argsort(-s):
        r, c = int(cand[i, 0]), int(cand[i, 1])
        win = y[max(0, r - R):r + R + 1, max(0, c - R):c + R + 1]
        if (win > 0.5 * y[r, c]).sum() > lim:
            continue                                       # a line or an area, not a point
        if any((r - a) ** 2 + (c - b) ** 2 < (45 * scale) ** 2 for a, b, _ in out):
            continue
        out.append((r, c, float(s[i])))
        if len(out) >= max_n:
            break
    return out


def star_kernel(length, angle_deg=0.0, short=0.45):
    """A 4-point star: two long streaks (horizontal and vertical, turned by angle) and a short diagonal pair."""
    L = int(length)
    n = 2 * L + 1
    k = np.zeros((n, n), np.float32)
    yy, xx = np.mgrid[-L:L + 1, -L:L + 1].astype(np.float32)
    for ang, ln, w in ((angle_deg, L, 1.0), (angle_deg + 90, L, 1.0), (angle_deg + 45, L * short, 0.5),
                       (angle_deg + 135, L * short, 0.5)):
        a = np.radians(ang)
        along = xx * np.cos(a) + yy * np.sin(a)
        across = -xx * np.sin(a) + yy * np.cos(a)
        ray = np.exp(-(across ** 2) / 0.9) * np.clip(1 - np.abs(along) / max(ln, 1), 0, 1) ** 2.2
        k = np.maximum(k, w * ray)
    k += np.exp(-(xx ** 2 + yy ** 2) / 6.0)           # soft core
    return k


def glints(lin, amount, scale, frame, mask=None):
    pts = find_glints(lin, scale=scale, mask=mask)
    if not pts or amount <= 0:
        return lin
    out = lin.copy()
    H, W = y_shape = lin.shape[:2]
    for (r, c, s) in pts:
        # twinkle: each glint pops in and fades over ~14 frames (0.58 s at 24 fps); the phase comes from a coarse
        # screen cell so a glint keeps its phase while the jewelry moves a little. A still (frame 0) shows them all.
        if frame:
            cell = (r // int(40 * scale)) * 7919 + (c // int(40 * scale)) * 104729
            h = (cell % 1000) / 1000.0
            env = max(0.0, np.sin(2 * np.pi * (frame / 14.0 + h))) ** 2
            if env < 0.05:
                continue
        else:
            env = 1.0
        L = int((34 + 46 * min(1.0, s)) * scale * (0.55 + 0.45 * env))
        k = star_kernel(L, angle_deg=8.0)
        col = lin[r, c] / max(1e-3, lin[r, c].max())
        col = 0.6 * col + 0.4                        # mostly white, a little of the stone/gold colour
        r0, c0 = r - L, c - L
        kr0, kc0 = max(0, -r0), max(0, -c0)
        r1, c1 = min(H, r + L + 1), min(W, c + L + 1)
        patch = k[kr0:kr0 + (r1 - max(0, r0)), kc0:kc0 + (c1 - max(0, c0))]
        out[max(0, r0):r1, max(0, c0):c1] += amount * 2.4 * env * patch[..., None] * col
    return out


def grade(lin, lk):
    x = np.clip(lin, 0, None)
    # work in a log-ish display space for the colour moves
    d = _lin_to_srgb(x / (1 + x * 0.15))                  # gentle highlight roll-off first
    lift = np.array(lk['lift'])
    gain = np.array(lk['gain'])
    gamma = np.array(lk['gamma'])
    d = lift + d * (gain - lift)
    d = np.clip(d, 0, None) ** (1 / gamma)
    # S-curve
    c = lk['contrast']
    d = np.clip(d, 0, 1)
    d = d + c * (d - 0.5) * (1 - np.abs(2 * d - 1)) * 2 * 0.5
    # saturation around luma, protect skin a little (less boost where r > g > b and mid-bright)
    y = _luma(d)[..., None]
    skin = np.clip((d[..., :1] - d[..., 2:3]) * 3, 0, 1) * np.clip(1 - np.abs(y - 0.55) * 2.5, 0, 1)
    s = lk['sat'] - 0.15 * skin
    d = y + (d - y) * s
    return np.clip(d, 0, 1)


def aberration(d, px):
    if px <= 0:
        return d
    H, W = d.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cy, cx = (H - 1) / 2, (W - 1) / 2
    ry, rx = (yy - cy) / cy, (xx - cx) / cx
    r2 = rx * rx + ry * ry
    out = d.copy()
    for ch, sgn in ((0, 1), (2, -1)):
        sy = yy + sgn * px * ry * r2
        sx = xx + sgn * px * rx * r2
        out[..., ch] = ndimage.map_coordinates(d[..., ch], [sy, sx], order=1, mode='nearest')
    return out


def vignette(d, amount):
    H, W = d.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 * 0.8 + ((yy - H / 2) / (H / 2)) ** 2 * 0.6)
    v = 1 - amount * np.clip(r - 0.35, 0, None) ** 1.6
    return d * np.clip(v, 0, 1)[..., None]


def grain(d, amount, frame):
    rng = np.random.default_rng(frame)
    H, W = d.shape[:2]
    g = rng.normal(0, 1, (H, W)).astype(np.float32)
    g = ndimage.gaussian_filter(g, 0.7)
    g /= g.std() + 1e-6
    y = _luma(d)
    w = amount * (0.35 + 0.65 * np.clip(1 - np.abs(y - 0.45) * 1.6, 0, 1))   # most grain in the mids
    return np.clip(d + (g * w)[..., None], 0, 1)


def apply(img_u8, look='hype', frame=0, mask=None):
    lk = LOOKS[look]
    H, W = img_u8.shape[:2]
    scale = W / 720.0
    lin = _srgb_to_lin(img_u8[..., :3].astype(np.float32) / 255.0)
    lin = glints(lin, lk['glint'], scale, frame, mask)
    lin = glow(lin, lk['glow'], scale)
    lin = halation(lin, lk['halation'], scale)
    d = grade(lin, lk)
    d = aberration(d, lk['ca'] * scale)
    d = vignette(d, lk['vignette'])
    d = grain(d, lk['grain'], frame)
    return (d * 255 + 0.5).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('dst')
    ap.add_argument('--look', default='hype', choices=sorted(LOOKS))
    ap.add_argument('--frame', type=int, default=0)
    ap.add_argument('--dir', action='store_true', help='src and dst are folders of frames')
    ap.add_argument('--mask', help='jewelry mask image (or folder of them, same names) from the object-index pass')
    a = ap.parse_args()
    if a.dir:
        os.makedirs(a.dst, exist_ok=True)
        names = sorted(f for f in os.listdir(a.src) if f.lower().endswith(('.png', '.jpg')))
        for i, f in enumerate(names):
            digits = ''.join(ch for ch in f if ch.isdigit())
            fr = int(digits) if digits else i
            mk = os.path.join(a.mask, f) if a.mask else None
            mk = np.asarray(Image.open(mk).convert('L')) / 255.0 if mk and os.path.exists(mk) else None
            out = apply(np.asarray(Image.open(os.path.join(a.src, f)).convert('RGB')), a.look, fr, mk)
            Image.fromarray(out).save(os.path.join(a.dst, os.path.splitext(f)[0] + '.png'))
        print(f'graded {len(names)} frames ({a.look}) -> {a.dst}')
    else:
        mk = np.asarray(Image.open(a.mask).convert('L')) / 255.0 if a.mask else None
        out = apply(np.asarray(Image.open(a.src).convert('RGB')), a.look, a.frame, mk)
        Image.fromarray(out).save(a.dst)


if __name__ == '__main__':
    sys.exit(main())
