"""What the scenes in the hospital share."""
from show import flat, plate
BED = (-2.1, -2.2, 2.1, 2.7)
ROOM = (-9.7, -5.7, 9.9, 5.2)


def beats(t):
    """Grandma's machine."""
    n = int(t * 8) % 8
    return [('part', plate('ecg', (7.27, .52, 8.83, 1.62), 300, n=n), (7.27, .52, 8.83, 1.62), [[1, 0, 0], [0, 1, 0]])]


def door_plate():
    return flat('ward_door', (-8.4, -5.2, 8.4, 4.9))
