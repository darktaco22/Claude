"""What the scenes in Room 204 share. Everybody stands close to the wall (feet at -1.75), so that heads are seen against the wall and not against the floor."""
import act
from show import at, flat, plate, stack
BED = (-2.1, -2.2, 2.1, 2.7)
ROOM = (-9.7, -5.7, 9.9, 5.2)
BX, GX, YB, KB = 1.5, 6.15, -1.3, .85                              # Brayden's bed, Grandma's, their height and size
UP, DOWN = -2.0, -2.3                                              # a patient sitting up, lying down
ECG = (7.27, .52, 8.83, 1.62)


def beats(t, rate=1.0, flat_=0, batt=0):
    """Grandma's machine. rate: beats against normal."""
    n = 0 if flat_ else int(t * 8 * rate) % 8
    return [('part', plate('ecg', ECG, 300, n=n, **(dict(flat=1) if flat_ else {}), **(dict(batt=batt) if batt else {})), ECG, [[1, 0, 0], [0, 1, 0]])]


def room(t, q, bare=0, rate=1.0, flat_=0, batt=0, window=()):
    """window: layers seen through the window only."""
    beds = [(YB, [at('bed_b', BED, BX, YB, KB), at('bed_b', BED, GX, YB, KB)]), (YB - .10, [at('bed_f', BED, BX, YB, KB), at('bed_f', BED, GX, YB, KB, c='c89ab8', n=1)])]
    o = [flat('ward', ROOM, **(dict(bare=1, later=1) if bare else {}))]
    if window:
        o.append(('inside', [[-4.44, .9], [-3.28, .9], [-3.28, 3.0], [-4.44, 3.0]], list(window)))
        o.append(('inside', [[-3.22, .9], [-2.06, .9], [-2.06, 3.0], [-3.22, 3.0]], list(window)))
    return o + beats(t, rate, flat_, batt) + stack(q, beds)


def patient(p):
    p.zy = YB - .05
    return p
