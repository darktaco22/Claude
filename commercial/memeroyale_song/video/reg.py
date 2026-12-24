"""Shot registry: @shot(id, bar0, bar1, **grade) and frame numbers on the song's grid (24 fps, 1-based)."""
import math
FPS, T0, BAR = 24, 0.297, 4 * 60 / 130.06
DURATION = 170.575
N_FRAMES = int(math.floor(DURATION * FPS))
SHOTS = {}


class Shot:
    def __init__(self, id, b0, b1, fn, grade):
        self.id, self.b0, self.b1, self.fn = id, b0, b1, fn
        fr = lambda b: 1 if b <= 0 else min(N_FRAMES + 1, int(round((T0 + b * BAR) * FPS)) + 1)
        self.f0, self.f1 = fr(b0), fr(b1) - 1
        self.mb = grade.pop('mb', False)
        self.samples = grade.pop('samples', 12)
        self.shake = grade.pop('shake', 0.16)
        self.grade = grade


def shot(id, b0, b1, **grade):
    def deco(fn):
        assert id not in SHOTS, id
        SHOTS[id] = Shot(id, b0, b1, fn, grade)
        return fn
    return deco


def all_shots():
    try:
        import shots_a, shots_b  # noqa: F401,E401
    except ImportError as e:
        if 'shots_b' not in str(e):
            raise
    return sorted(SHOTS.values(), key=lambda s: s.f0)
