"""Edit decision list for "Dead Man Rollin'" (the 2:03 cut of the Suno song, song_cut.wav, 122.816 s).

Conventions as films 1-3: times in seconds of the cut, frames 1-based at 24 fps (frame = round(t * 24) + 1), shots
contiguous. The cut sits on one bar grid: downbeats at k * BAR (the splices removed whole bars), beats every BEAT.
Cuts land on beats (intro, hooks) or on the first word of each verse line (whisper word times, cut_words.json), so
every gag hits its line. Sets: stage (intro), street (hook 1, verse lines 7-16, outro), shop (verse lines 1-6),
ride (hook 2). Grade: hype for the whole video (the user, 2026-12-20).
"""
import math

FPS = 24
DURATION = 122.816
N_FRAMES = math.ceil(DURATION * FPS)
BAR = 3.5236
BEAT = BAR / 4


def beat(n):
    return n * BEAT


# id, set, start (s), picture
_CUTS = [
    # ---- spoken intro: the light-bank stage
    ('s1', 'stage', beat(0), 'Black; one row of light tubes pops on per beat; Zach a silhouette in smoke (EWS, slow push)'),
    ('s2', 'stage', beat(2), '"Ladies and gentlemen": MS, low, three-quarter, banks strobing behind'),
    ('s3', 'stage', beat(5), '"patient number twenty-two": CU his temple, the chip LED blinks blue on "twenty-two"'),
    ('s4', 'stage', beat(8), 'WS orbit, banks flicker, haze beams'),
    ('s5', 'stage', beat(10), '"No hands": ECU his iced hands resting in his lap, the watch glints'),
    ('s6', 'stage', beat(13), '"dead": fisheye low from the floor'),
    ('s7', 'stage', beat(14), '"dead": profile MCU, hard rim'),
    ('s8', 'stage', beat(15), '"dead man": high angle, the chair hops'),
    ('s9', 'stage', 13.80, '"ROLLIN\'": fisheye grill grin, every bank on full'),
    ('s10', 'stage', beat(18), 'WS arc, smoke rolling, Zach swangin\''),
    ('s11', 'stage', beat(20), 'Worm\'s-eye on the swangas while the chair swangs'),
    ('s12', 'stage', beat(22), 'MCU head nod, grill flash'),
    # ---- hook 1: the street under the freeway
    ('h1', 'street', beat(23), '"They see him rollin\'": EWS, Zach swangin\' toward us, the slab behind, crane down'),
    ('h2', 'street', beat(25), '"they starin\'": two onlookers stop and stare'),
    ('h3', 'street', beat(26), 'Low MS, grill grin'),
    ('h4', 'street', beat(27), '"Chip in his skull": CU temple, the LED blinks blue, push in'),
    ('h5', 'street', beat(29), '"he ain\'t carin\'": fisheye low wide, swang'),
    ('h6', 'street', beat(30), '"Waitin\' to catch him typin\'": an onlooker with a flip phone, waiting, eyes on his hands'),
    ('h7', 'street', beat(32), 'ECU his still hands, watch glint'),
    ('h8', 'street', beat(33), '"nah": CU slow head shake, grill grin'),
    ('h9', 'street', beat(35), 'Wide three-quarter with the slab\'s trunk popped, the chair hops'),
    ('h10', 'street', beat(37), '"nah": fisheye head shake'),
    # ---- verse 1: one gag per line (A = the gag, B = Zach's reaction)
    ('v1a', 'shop', 34.12, '"computer in the dome": CU orbit, the chip glows through his temple'),
    ('v1b', 'shop', 35.88, 'WS the candy shop: paint booth, robot arm, the slab on the lift'),
    ('v2a', 'shop', 37.32, '"Robot did the drillin\'": the robot arm drills a chrome rim, sparks, slow-mo'),
    ('v2b', 'shop', 39.08, '"back by dinner": MS grill grin, sparks behind'),
    ('v3a', 'shop', 40.78, '"Doc said A.L.S.": the doctor with a clipboard'),
    ('v3b', 'shop', 42.54, '"cool, what\'s next?": CU brow up, grin'),
    ('v4a', 'shop', 44.52, '"move the mouse with his mind": the shop TV, a cursor gliding by itself'),
    ('v4b', 'shop', 46.28, '"he don\'t even flex": MCU dead still, only his eyes move'),
    ('v5a', 'shop', 47.82, '"telepathy": an LED marquee scrolls ... TUESDAY ...'),
    ('v5b', 'shop', 49.58, 'WS Zach under the marquee, unbothered'),
    ('v6a', 'shop', 51.62, '"nap by noon": the shop clock hits 12:00'),
    ('v6b', 'shop', 53.38, 'Zach asleep in the chair, the crew tiptoes past'),
    ('v7a', 'street', 54.78, '"hands-free": three guys flex 2005 Bluetooth earpieces, blue LEDs blinking'),
    ('v7b', 'street', 56.54, '"brand new": CU Zach, not impressed'),
    ('v8a', 'street', 58.42, '"hands been on vacation": ECU his hands in his lap, a tiny umbrella drink on the armrest'),
    ('v8b', 'street', 60.18, 'WS chillin\', the slab behind'),
    ('v9a', 'street', 62.04, '"Cop pull him over": the cop walks up, flashlight, red and blue strobes'),
    ('v9b', 'street', 63.80, '"keep your hands where I can see \'em": CU Zach in the strobes'),
    ('v10a', 'street', 65.56, '"Officer, respectfully": the flashlight finds the grill, grin flash'),
    ('v10b', 'street', 67.32, '"I\'d love to free \'em": the cop lowers the light, defeated'),
    ('v11a', 'street', 69.10, '"think and drive": tracking beside Zach rolling, no hands'),
    ('v11b', 'street', 70.86, 'Low front, rolling at the lens'),
    ('v12a', 'street', 72.54, '"Lane change on a thought": amber blinkers on the chair, it drifts over a lane line'),
    ('v12b', 'street', 74.30, '"turn signal on a vibe": high angle, the blinker ticking'),
    ('v13a', 'street', 76.10, '"sittin\' low, rims on chrome": fisheye ECU, a swanga spinning'),
    ('v13b', 'street', 77.86, 'Low angle, the chair hops on the kick'),
    ('v14a', 'street', 79.70, '"Battery on ninety": the joystick screen reads 90%'),
    ('v14b', 'street', 81.46, '"roll to Rome": a road sign ROME 5,382 MI, Zach rolls past'),
    ('v15a', 'street', 83.24, '"Chip blinkin\' blue like a cop in the mirror": the slab\'s mirror, his temple blinks blue'),
    ('v15b', 'street', 85.00, 'CU the blue blink, push'),
    ('v16', 'street', 86.62, '"the whole picture get clearer": hero EWS low, slab, freeway; static clears in post'),
    # ---- hook 2: the ride
    ('r1', 'ride', 90.24, '"They see him rollin\'": tracking the slab on the freeway, his chair strapped on the roof'),
    ('r2', 'ride', 92.00, '"they starin\'": inside, from the back seat: the driver from behind, Zach riding passenger'),
    ('r3', 'ride', 93.76, '"Chip in his skull": fisheye from the dash, grill grin'),
    ('r4', 'ride', 95.52, 'Outside, low front: swangas poking, lights streaming'),
    ('r5', 'ride', 97.28, '"typin\'": his hands still in his lap, city lights sliding over the watch'),
    ('r6', 'ride', 99.04, 'High crane over the roof: the chair strapped down, candy paint'),
    ('r7', 'ride', 100.80, '"nah": fisheye, head shake'),
    ('r8', 'ride', 102.56, 'Behind: trunk popped, the neon sign riding away'),
    # ---- outro: slowed down, ghost trails in post
    ('o1', 'street', 104.608, '"Dead Man Rollin\'": EWS under the freeway, slow swang in the haze'),
    ('o2', 'street', 108.13, 'Low slow arc, grill grin, trunk glow behind'),
    ('o3', 'street', 111.66, 'The neon sign, Zach rolls through frame'),
    ('o4', 'street', 115.18, 'He rolls away under the freeway; crane up; fade to black'),
]

# joins done in post (anything not listed is a straight cut)
TRANSITIONS = {
    'h1': 'flash',     # stage white-out -> the street
    'v1a': 'whip',
    'v7a': 'whip',
    'v16': 'static',   # TV static that clears ("the whole picture get clearer")
    'r1': 'flash',
    'o1': 'flash',
}


def frame_of(t):
    return int(round(t * FPS)) + 1


SHOTS = []
for i, (sid, st, t0, note) in enumerate(_CUTS):
    t1 = _CUTS[i + 1][2] if i + 1 < len(_CUTS) else DURATION
    f0 = frame_of(t0)
    f1 = frame_of(t1) - 1 if i + 1 < len(_CUTS) else N_FRAMES
    SHOTS.append({'id': sid, 'set': st, 't0': t0, 't1': t1, 'f0': f0, 'f1': f1, 'note': note,
                  'join': TRANSITIONS.get(sid, 'cut')})

SETS = sorted({s['set'] for s in SHOTS}, key=lambda n: [s['set'] for s in SHOTS].index(n))


def shot(sid):
    return next(s for s in SHOTS if s['id'] == sid)


def beats_between(t0, t1, every=1.0, offset=0.0):
    """Beat times (cut seconds) in [t0, t1): every=1 each beat, 0.5 each eighth; offset in beats."""
    k = math.ceil((t0 / BEAT) - offset - 1e-9)
    out = []
    while (k + offset) * BEAT < t1:
        out.append((k + offset) * BEAT)
        k += every
    return out


if __name__ == '__main__':
    for s in SHOTS:
        print(f"{s['id']:5} {s['set']:7} {s['t0']:7.2f}-{s['t1']:7.2f}  f{s['f0']:4}-{s['f1']:4} ({s['f1'] - s['f0'] + 1:3})"
              f"  {s['join']:6} {s['note']}")
    print(N_FRAMES, 'frames;', {k: sum(s['f1'] - s['f0'] + 1 for s in SHOTS if s['set'] == k) for k in SETS})
