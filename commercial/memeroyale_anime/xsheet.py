"""X-sheet of the hand-posed fight: which drawing is up at which frame. Shared by the renderer, the review and the compositor."""
# shot: [(frame, pepe, giga, contact)]
P_, G_ = 'pepe', 'giga'
SHEET = dict(
    leap=[(0, ('leapback', (-3.4, 0, .30), 10, 'shout'), ('leapback', (3.3, 0, .15), 10, 'smirk'), None),
          (3, ('leapback', (-2.6, 0, .75), 14, 'shout'), ('leapback', (2.5, 0, .45), 12, 'smirk'), None),
          (6, ('leapback', (-1.9, 0, 1.05), 18, 'shout'), ('leapback', (1.9, 0, .65), 14, 'smirk'), None),
          (9, ('leapback', (-1.45, 0, 1.15), 20, 'shout'), ('leapback', (1.5, 0, .70), 16, 'smirk'), None)],
    clash=[(0, ('fist', (-.80, 0, 1.16), 20, 'shout'), ('fist', (.88, 0, .72), 14, 'smirk'), (P_, 'RightHand', G_, 'RightHand', (-.16, 0, 0))),
           (17, ('off', (-1.35, 0, 1.00), -14, 'angry'), ('off', (1.35, 0, .55), -10, 'smirk'), None),
           (20, ('off', (-1.75, 0, .60), -10, 'angry'), ('off', (1.75, 0, .25), -8, 'smirk'), None),
           (23, ('duck', (-2.0, 0, 0), 0, 'angry'), ('off', (1.95, 0, 0), 0, 'smirk'), None)],
    rush=[(0, ('punchR', (-.62, 0, 0), 4, 'shout'), ('rock1', (.30, 0, 0), 0, 'serious'), (P_, 'RightHand', G_, 'Spine1', (-.15, 0, 0)))] +
         [(2 + 2 * i, ('punchL' if i % 2 == 0 else ('upR' if i % 4 == 3 else 'punchR'), (-.62, 0, 0), 4, 'shout'), ('rock2' if i % 2 == 0 else 'rock1', (.30, 0, 0), 0, 'serious'),
           (P_, 'LeftHand' if i % 2 == 0 else 'RightHand', G_, 'Spine1', (-.15, 0, 0))) for i in range(12)] +
         [(27, ('upR', (-.62, 0, .14), 2, 'shout'), ('rock1', (.30, 0, 0), 0, 'brow'), (P_, 'RightHand', G_, 'Spine2', (-.18, 0, .05)))],
    swing=[(0, ('punchR', (-.95, 0, 0), 0, 'shock'), ('wind', (.35, 0, 0), 4, 'smirk'), None),
           (8, ('duck', (-1.12, 0, 0), 0, 'shock'), ('swing', (.28, 0, 0), 12, 'smirk'), None)],
    vanish=[(0, ('duck', (-1.12, 0, 0), 0, 'angry'), ('swing', (.28, 0, 0), 12, 'smirk'), None),
            (3, ('duck', (-20, 0, 0), 0, 'angry'), ('swing', (.28, 0, 0), 12, 'serious'), None),
            (6, ('duck', (-20, 0, 0), 0, 'angry'), ('stand', (.28, 0, 0), 0, 'wide'), None)],
    dive=[(0, ('spin', (-1.7, 0, 3.75), 60, 'angry'), ('stand', (.30, 0, 0), 0, 'serious'), None),
          (2, ('spin', (-1.65, 0, 3.85), 180, 'angry'), ('stand', (.30, 0, 0), 0, 'serious'), None),
          (4, ('spin', (-1.6, 0, 3.9), 300, 'angry'), ('stand', (.30, 0, 0), 0, 'serious'), None),
          (6, ('kickR', (-2.1, 0, 2.9), -14, 'shout'), ('stand', (.30, 0, 0), 0, 'serious'), None),
          (10, ('kickR', (-1.35, 0, 2.05), -10, 'shout'), ('stand', (.30, 0, 0), 0, 'serious'), None),
          (11, ('kickR', (-.62, 0, 1.18), -6, 'shout'), ('cheek', (.34, 0, 0), -3, 'serious'), (P_, 'RightFoot', G_, 'Head', (-.05, .13, .05)))],
    bored=[(0, ('kickR', (-.62, 0, 1.18), -6, 'shout'), ('cheek', (.34, 0, 0), -3, 'serious'), (P_, 'RightFoot', G_, 'Head', (-.05, .13, .05))),
           (8, ('kickR', (-.62, 0, 1.18), -6, 'shock'), ('cheek', (.34, 0, 0), -3, 'brow'), (P_, 'RightFoot', G_, 'Head', (-.05, .13, .05)))],
    punch=[(0, ('kickR', (-.95, 0, .85), -2, 'shock'), ('gutwind', (.45, 0, 0), 6, 'smirk'), None),
           (5, ('folded', (-.80, 0, .60), 10, 'shock'), ('gut', (.18, 0, 0), 6, 'smirk'), (G_, 'RightHand', P_, 'Spine', (.30, -.03, .07))),
           (16, ('flung', (-2.6, 0, .85), -20, 'shock'), ('gut', (.18, 0, 0), 6, 'smirk'), None),
           (18, ('flung', (-5.2, 0, 1.0), -34, 'shock'), ('gut', (.18, 0, 0), 6, 'smirk'), None)])


def start(shot, n):
    """First frame of the drawing on screen at frame n."""
    return max(d[0] for d in SHEET[shot] if d[0] <= n)
