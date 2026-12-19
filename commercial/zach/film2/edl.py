"""Edit decision list for film 2, "DEAD MAN ROLLIN'": the unnecessarily dramatic full story (vo2/vo.json timings).

Same conventions as film 1: times in seconds, frames 1-based at 24 fps (frame = round(t * 24) + 1), shots contiguous,
comedic beats held inside a shot while the picture keeps playing.
"""
import math

FPS = 24
DURATION = 203.448
N_FRAMES = math.ceil(DURATION * FPS)

# id, set, start, what plays under it
_CUTS = [
    # cold open
    ('i1', 'living', 0.00, 'This is Zach McManus. (low hero push)'),
    ('i2', 'living', 1.69, 'Neuralink patient #22. (CU)'),
    ('i3', 'living', 3.68, 'most unnecessarily dramatic story ever told (crane up)'),
    ('i4', 'living', 6.40, 'about a man and his vacuum cleaner (vacuum past the lens)'),
    ('t1', 'title', 9.40, "TITLE: DEAD MAN ROLLIN' slams in, sparks"),
    # 1 the news
    ('c1', 'clinic', 11.82, 'Corpus Christi, Texas. March 2024. (storm at the window)'),
    ('c2', 'clinic', 14.98, 'A doctor walks in with the news.'),
    ('c3', 'clinic', 16.73, 'ALS. (zoom 1, lightning)'),
    ('c4', 'clinic', 17.15, '(zoom 2)'),
    ('c5', 'clinic', 17.60, '(zoom 3)'),
    ('c6', 'clinic', 18.05, '(Zach deadpan)'),
    ('c7', 'clinic', 18.74, 'Most people would take that lying down.'),
    ('c8', 'clinic', 21.01, 'Zach would eventually take it lying down too.'),
    ('b1', 'bedroom', 23.10, 'But only to livestream. (LIVE)'),
    # 2 the 5k
    ('r1', 'race', 25.90, 'Zach and his family organize a 5K'),
    ('r2', 'race', 27.60, 'to fight ALS (banner)'),
    ('r3', 'race', 29.40, 'Five kilometers. (stampede, low)'),
    ('r4', 'race', 30.40, 'In Texas. In May. (the sun)'),
    ('r5', 'race', 31.87, 'Voluntarily. (sweat, slow-mo)'),
    ('r6', 'race', 33.97, '#EndALS. Help us fight the good fight! (finish line)'),
    # 3 the chair
    ('s1', 'street', 37.49, 'The power wheelchair arrives.'),
    ('s2', 'street', 39.10, 'Top speed: aggressive stroll. (walker overtakes)'),
    ('e1', 'living', 41.57, 'Then an eye-tracking computer.'),
    ('e2', 'living', 43.30, 'You type by staring at one letter.'),
    ('e3', 'living', 44.70, 'At a time. (screen)'),
    ('e4', 'living', 45.98, 'Sending one text takes longer than the 5K. (day to night)'),
    # 4 the robot
    ('o1', 'or', 49.68, 'So Zach does what any reasonable person would do.'),
    ('o2', 'or', 52.60, "He volunteers to let one of Elon's robots"),
    ('o3', 'or', 54.40, 'put a computer in his brain.'),
    ('o4', 'or', 56.56, 'On purpose. (sparks)'),
    ('o5', 'or', 58.72, 'The robot sews in tiny threads. (macro)'),
    ('o6', 'or', 60.70, 'Each one thinner than a human hair. (thread vs hair)'),
    ('o7', 'or', 62.78, 'His beard has never felt so threatened.'),
    ('o8', 'or', 65.72, '1,024 electrodes.'),
    ('o9', 'or', 67.40, "He's basically a Bluetooth speaker with a beard."),
    # 5 28 hours later
    ('h1', 'hotel', 71.54, '28 hours later, in a hotel room,'),
    ('h2', 'hotel', 73.60, 'Zach moves a cursor. With his mind.'),
    ('h3', 'hotel', 76.36, 'And he laughs.'),
    ('h4', 'hotel', 77.60, "He laughs so hard he's still laughing about it today. (room shakes)"),
    ('a1', 'lab', 80.19, 'Scientists spent decades on this technology.'),
    ('h5', 'hotel', 82.57, 'He used it to laugh at a mouse pointer.'),
    ('h6', 'hotel', 84.10, 'Honestly? Fair.'),
    # 6 home
    ('d1', 'living', 86.66, 'Laptop.'),
    ('d2', 'living', 87.30, 'Phone.'),
    ('d3', 'living', 87.90, 'TV.'),
    ('d4', 'living', 88.40, 'Xbox.'),
    ('d5', 'living', 88.90, 'All with his brain.'),
    ('d6', 'living', 89.95, 'Somewhere, a teenager online is losing'),
    ('d7', 'living', 92.20, "to a man who isn't even holding a controller."),
    ('d8', 'living', 95.66, 'His review of the old eye tracker?'),
    ('d9', 'living', 97.10, '"Not even in the same league."'),
    # 7 the vacuum
    ('x1', 'hall', 99.95, 'October. The X Takeover, at Giga Texas.'),
    ('x2', 'hall', 102.56, 'Zach rolls up to the robot vacuum booth'),
    ('x3', 'hall', 104.20, 'with one question.'),
    ('x4', 'hall', 106.00, '"Can I use my own Neuralink'),
    ('x5', 'hall', 108.00, 'to control your robotic vacuum cleaner?"'),
    ('x6', 'hall', 110.65, 'Nobody had ever asked them that.'),
    ('x7', 'hall', 112.80, 'Mostly because nobody else had a computer in their head.'),
    ('x8', 'hall', 115.83, 'They said yes.'),
    ('y1', 'history', 117.64, 'Humanity waited 300,000 years for this moment.'),
    ('y2', 'history', 120.96, 'Fire.'),
    ('y3', 'history', 121.93, 'The wheel.'),
    ('y4', 'history', 122.94, 'The moon landing.'),
    ('v1', 'living', 124.44, 'And now:'),
    ('v2', 'living', 125.50, 'a man cleaning his living room. With his thoughts.'),
    ('v3', 'living', 128.06, 'The robot turns left.'),
    ('v4', 'living', 129.30, 'Then it goes forward.'),
    ('v5', 'living', 130.86, 'History.'),
    ('v6', 'living', 132.89, 'His wife films it.'),
    ('v7', 'living', 134.10, 'Their first video edit ever. (phone insert in post)'),
    ('p1', 'phones', 135.71, 'It goes around the world.'),
    # 8 the crew
    ('n1', 'night', 137.94, "He meets a friend who knows exactly what he's going through."),
    ('n2', 'night', 141.15, 'Two power chairs. Side by side.'),
    ('n3', 'night', 142.80, 'Down a city street at night.'),
    ('n4', 'night', 144.75, 'Basically Fast & Furious.'),
    ('n5', 'night', 146.70, 'If fast was 6 miles an hour (walker overtakes)'),
    ('n6', 'night', 148.60, 'and everyone was extremely polite. (they wait at the crossing)'),
    # 9 the coin
    ('k1', 'coin', 151.62, 'December 15th.'),
    ('k2', 'coin', 153.10, 'Zach launches a meme coin. With his mind.'),
    ('k3', 'coin', 155.80, '413 people follow him in.'),
    ('k4', 'coin', 158.43, 'The chart goes up 382x'),
    ('k5', 'coin', 160.50, 'in 3.5 hours. (it hits the moon)'),
    ('k6', 'coin', 163.03, 'Every single one of them makes money.'),
    ('k7', 'coin', 165.15, 'In crypto.'),
    ('a2', 'lab', 166.71, 'Three economists fainted.'),
    ('a3', 'lab', 168.30, 'One is still on the floor.'),
    # 10 the office
    ('b2', 'bedroom', 170.64, 'Now he goes live from bed'),
    ('b3', 'bedroom', 172.30, 'and hangs out with all of them.'),
    ('b4', 'bedroom', 174.00, 'The commute is zero feet.'),
    ('b5', 'bedroom', 175.50, 'The dress code is blanket.'),
    # 11 the money
    ('m1', 'kitchen', 177.97, 'And where does the money go?'),
    ('m2', 'kitchen', 179.40, 'Medical bills. (PAID)'),
    ('w1', 'bath', 180.48, 'And a wheelchair-accessible bathroom. (heavenly)'),
    ('m3', 'kitchen', 183.11, "That's right. He put a computer in his brain"),
    ('k8', 'coin', 185.40, 'and launched a cryptocurrency with his thoughts.'),
    ('w2', 'bath', 187.88, 'To pay for a bathroom.'),
    ('n7', 'night', 190.02, 'America. (flag, fireworks)'),
    # 12 what's next
    ('s3', 'street', 192.06, 'Next up: driving the wheelchair.'),
    ('s4', 'street', 193.60, 'With his mind. (eyes)'),
    ('s5', 'street', 195.13, 'San Antonio pedestrians:'),
    ('s6', 'street', 196.40, 'you have been warned. (they dive)'),
    ('t2', 'title', 198.80, "Dead Man Rollin'. He's just getting started."),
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
