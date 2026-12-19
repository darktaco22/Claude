"""Edit decision list for the Zach film: every shot, cut to the measured narration (vo.json).

Times in seconds on the film's timeline; frames are 1-based at 24 fps (frame = round(t * 24) + 1). Shots are contiguous.
Comedic beats (narration pauses) are held inside a shot so the picture keeps playing while the voice waits.
"""
import math

FPS = 24
DURATION = 81.948
N_FRAMES = math.ceil(DURATION * FPS)

# id, set, start, line it plays under (for notes)
_CUTS = [
    ('c1', 'clinic', 0.00, 'If a doctor tells you you have ALS'),
    ('c2', 'clinic', 2.00, 'most people start a bucket list'),
    ('c3', 'clinic', 4.37, "That's a mistake. (beat)"),
    ('s1', 'street', 5.86, "Zach's username is Dead Man Rollin'"),
    ('s2', 'street', 8.44, "nowhere near done"),
    ('s3', 'street', 10.00, "with the rollin' part (beat)"),
    ('s4', 'street', 11.67, 'There are three steps.'),
    ('o1', 'or', 13.22, "First, let one of Elon's robots"),
    ('o2', 'or', 14.90, 'open up your skull'),
    ('o3', 'or', 16.36, "Relax. What's the worst that could happen?"),
    ('o4', 'or', 18.20, '(beat: sparks, eyes light up)'),
    ('h1', 'hotel', 19.80, '28 hours later, move a cursor'),
    ('h2', 'hotel', 21.40, 'with your mind'),
    ('h3', 'hotel', 23.40, "Laugh so hard you're still laughing"),
    ('h4', 'hotel', 25.55, 'The first man in history'),
    ('h5', 'hotel', 27.50, 'emotional over a mouse pointer (beat)'),
    ('x1', 'hall', 30.35, 'Second, roll up to a robot vacuum company'),
    ('x2', 'hall', 32.30, 'and ask if you can'),
    ('x3', 'hall', 34.00, 'drive it with your brain'),
    ('x4', 'hall', 35.82, "They'll say yes."),
    ('x5', 'hall', 37.60, 'Nobody says no to a guy with Bluetooth in his head (beat)'),
    ('l1', 'living', 41.00, 'Sit perfectly still'),
    ('l2', 'living', 42.70, 'while it cleans your whole living room'),
    ('l3', 'living', 44.37, "You've been practicing. (long beat)"),
    ('l4', 'living', 47.21, 'Your wife films it.'),
    ('l5', 'living', 49.00, 'Her first video edit ever.'),
    ('p1', 'phones', 50.06, 'It goes around the world. (beat)'),
    ('n1', 'coin', 52.35, 'Third, launch a meme coin.'),
    ('n2', 'coin', 54.00, 'With your mind. (beat)'),
    ('n3', 'coin', 55.93, '400 people follow you in.'),
    ('n4', 'coin', 58.20, 'Every single one of them makes money.'),
    ('n5', 'coin', 60.38, 'In crypto.'),
    ('b1', 'lab', 61.67, "Scientists still can't explain it."),
    ('b2', 'lab', 63.30, '(beat)'),
    ('r1', 'bedroom', 64.82, 'Then go live from bed and talk to all of them.'),
    ('r2', 'bedroom', 67.54, 'The bed is the office now.'),
    ('r3', 'bedroom', 69.50, 'The commute is zero feet. (beat)'),
    ('k1', 'kitchen', 71.75, 'Put the money toward the medical bills'),
    ('k2', 'kitchen', 74.00, 'because even with a computer in your brain, in America'),
    ('k3', 'kitchen', 77.00, 'you still need a GoFundMe. (beat)'),
    ('c4', 'clinic', 79.90, 'And if a doctor tells you you have ALS- (loop)'),
]


def frame_of(t):
    return int(round(t * FPS)) + 1


SHOTS = []
for i, (sid, st, t0, note) in enumerate(_CUTS):
    t1 = _CUTS[i + 1][2] if i + 1 < len(_CUTS) else DURATION
    f0 = frame_of(t0)
    f1 = frame_of(t1) - 1 if i + 1 < len(_CUTS) else N_FRAMES
    SHOTS.append({'id': sid, 'set': st, 't0': t0, 't1': t1, 'f0': f0, 'f1': f1, 'note': note})

SETS = sorted({s['set'] for s in SHOTS}, key=lambda n: [s['set'] for s in SHOTS].index(n))


def shot(sid):
    return next(s for s in SHOTS if s['id'] == sid)


if __name__ == '__main__':
    for s in SHOTS:
        print(f"{s['id']:3} {s['set']:8} {s['t0']:6.2f}-{s['t1']:6.2f}  f{s['f0']:4}-{s['f1']:4} ({s['f1'] - s['f0'] + 1:3})  {s['note']}")
    print(N_FRAMES, 'frames;', {k: sum(s['f1'] - s['f0'] + 1 for s in SHOTS if s['set'] == k) for k in SETS})
