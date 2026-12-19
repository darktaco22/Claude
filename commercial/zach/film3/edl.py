"""Edit decision list for film 3, "AGENT 22" (vo3/vo.json timings, 148.47 s).

Same conventions as films 1 and 2: times in seconds, frames 1-based at 24 fps (frame = round(t * 24) + 1), shots
contiguous. Every set is new (the user, 2026-12-19: nothing from films 1 and 2 except the history beat). No title
cards: scene changes happen in camera (the note after each shot says how), helped by post3.py's whip, flash and
zoom joins (TRANSITIONS below). The pause after each line is where the picture sells the joke.
"""
import math

FPS = 24
DURATION = 148.473
N_FRAMES = math.ceil(DURATION * FPS)

# id, set, start, what plays under it (gag in the beat)
_CUTS = [
    # cold open: black void, Zach now (GODSPEED look)
    ('v1', 'void', 0.00, "There is a computer in this man's brain. (ECU eyes, slow pull back)"),
    ('v2', 'void', 2.70, "He's fine with it. (MCU, dead still; a tiny blue status LED blinks behind his eye, twice)"),
    # origin, 2024: a storm on a Gulf pier (origin look, on a bench, no chair yet)
    ('p1', 'pier', 5.00, 'Every superhero has an origin story. (low hero angle, storm, wind)'),
    ('p2', 'pier', 7.70, 'Spider-Man got a spider bite. (ECU: a huge spider on a fisherman\'s hand; he looks at it)'),
    ('p3', 'pier', 9.75, 'Zach got ALS. (lightning strikes the water behind him, push in)'),
    ('p4', 'pier', 11.45, 'Medically speaking, not great. (a tiny raincloud pours on him alone)'),
    # 2025, his reading nook: the eye tracker (nook look)
    ('n1', 'nook', 13.95, "Soon he's typing with his eyes. (eye-tracker monitor on an arm)"),
    ('n2', 'nook', 15.85, 'One letter per stare. (the on-screen keyboard: one key lights)'),
    ('n3', 'nook', 17.35, 'Every text is a staring contest (ECU his eyes, western showdown)'),
    ('n4', 'nook', 19.00, 'with a computer. (ECU the tracker bar\'s red LED; a tumbleweed rolls across the desk)'),
    ('n5', 'nook', 20.40, '(beat: his eyes narrow)'),
    ('n6', 'nook', 21.35, 'Then Neuralink calls. (phone on the chair mount buzzes; push into the glow -> FLASH)'),
    # the recruitment: desert at night, black SUVs, a volunteer tent (agent look)
    ('r1', 'recruit', 23.00, 'They need volunteers. (headlights, the tent, a line of volunteers)'),
    ('r2', 'recruit', 24.65, 'A robot drills into your skull. (hologram: a drill spins up at a mannequin head)'),
    ('r3', 'recruit', 26.60, 'And puts a computer in your brain. (a chip slides into the holo brain)'),
    ('r4', 'recruit', 28.75, 'Most people hear that and run screaming. (the line scatters, a chair falls, a shoe spins)'),
    ('r5', 'recruit', 31.40, '"Fuck it. Drill me." (Zach rolls through the dust in sunglasses, slow-mo)'),
    ('r6', 'recruit', 33.25, '(an SUV door slams across the lens: black)'),
    # the clean room: a new surgical machine (gown look)
    ('c1', 'clean', 34.45, 'The surgeon is a robot. (doors part; lights clunk on bank by bank; the machine)'),
    ('c2', 'clean', 36.35, 'Zach is patient #22. (deli NOW SERVING sign flips to 22, ding)'),
    ('c3', 'clean', 38.40, 'So the robot has practiced. (21 tally marks on its flank; it spins its drill like a gunslinger)'),
    ('c4', 'clean', 41.10, 'The only one sweating is the guy who presses start. (tech in a bunny suit, sweat, big red button)'),
    ('c5', 'clean', 45.00, 'He rolls in a man. (Zach rolls in through a red laser scan)'),
    ('c6', 'clean', 46.55, 'He rolls out a cyborg. (doors, fog, backlight, slow-mo, eyes glow)'),
    ('c7', 'clean', 49.00, "A day later, he's using his phone. (recovery bay: the phone on the mount, apps open)"),
    ('c8', 'clean', 51.15, 'No hands. (CU his hands still in his lap; the phone keeps going)'),
    ('c9', 'clean', 52.95, 'Doctors gave him a disease with no cure. (wall screen: CURE 404 NOT FOUND)'),
    ('c10', 'clean', 55.55, 'So he got a firmware update. (holo progress bar over his head, 100%, eyes flash; WHIP)'),
    # Oct 2026, the den at night (den look)
    ('d1', 'den', 58.40, 'Laptop. (snap CU: the laptop wakes)'),
    ('d2', 'den', 59.00, 'TV. (snap CU: the TV pops on)'),
    ('d3', 'den', 59.60, 'Xbox. (snap CU: controller lights)'),
    ('d4', 'den', 60.45, 'All with his brain. (wide: everything running, Zach perfectly still)'),
    # the gamer beat, pushed cartoon-far (user, 2026-12-19): the kid loses, goes tomato red, spikes the controller;
    # Zach's character is still running around and Zach is laughing without touching anything
    ('g1', 'gamer', 62.15, 'Somewhere, a 12-year-old (RGB bedroom, headset, leaning into the screen, tongue out)'),
    ('g2', 'arena', 63.45, 'is getting his ass kicked. (his screen: his guy gets flattened; kill feed ELIMINATED BY DeadManRolln)'),
    ('g3', 'gamer', 64.35, '(the kid: face goes tomato red, steam out of his ears, scream)'),
    ('d5', 'arena', 64.95, "By a man (Zach's screen: his armoured hover-chair still zooming around, a victory dance, #1)"),
    ('d6', 'den', 65.95, 'not touching the controller. (Zach laughing, perfectly still; the controller untouched on the table)'),
    ('g4', 'gamer', 67.25, '(slow-mo: the kid spikes his controller; it bursts into pieces at the lens -> BLACK)'),
    # the car factory: an elevator, an assembly line, a tiny vacuum booth (factory look)
    ('a1', 'factory', 68.10, 'He visits a car factory. (freight elevator doors part on the line)'),
    ('a2', 'factory', 70.05, 'He skips a billion dollars of robots. (mechs, a walking car, robot dogs, drones: CONNECT? on every side)'),
    ('a3', 'factory', 72.50, 'And goes straight to the vacuum booth. (a folding table, one vacuum, two staff)'),
    ('a4', 'factory', 74.70, 'One question. (standoff push-in)'),
    ('a5', 'factory', 76.10, '"Can I use my own Neuralink to control your robotic vacuum cleaner?" (OTS onto the staff)'),
    ('a6', 'factory', 80.95, 'Nobody has ever asked them that. (they look at each other; one flips through a FAQ binder)'),
    ('a7', 'factory', 83.10, 'They say yes. (stiff double thumbs-up; push into the vacuum\'s black lid -> ZOOM)'),
    # kept from film 2: the history beat (its own shot ids)
    ('y1', 'history', 85.20, 'Humanity waited 300,000 years for this moment.'),
    ('y2', 'history', 88.62, 'Fire.'),
    ('y3', 'history', 89.65, 'The wheel.'),
    ('y4', 'history', 90.72, 'The moon landing. (tilt down off the Moon -> the lounge ceiling light)'),
    # the lounge, morning (lounge look)
    ('l1', 'lounge', 92.20, 'And now: a man cleaning his living room. (crane down from the ceiling light, slow-mo, choir)'),
    ('l2', 'lounge', 94.10, 'With his fucking thoughts. (CU, eyes faintly glow)'),
    ('l3', 'lounge', 96.45, 'The robot turns left. Then it goes forward. (overhead)'),
    ('l4', 'lounge', 99.40, 'History. (museum spotlight, velvet ropes pop up around the vacuum)'),
    ('l5', 'lounge', 101.45, 'His wife films it. (from behind, phone up)'),
    ('l6', 'lounge', 102.85, 'The internet loses its mind. (the phone: views racing, it starts to smoke -> SMOKE)'),
    # the coin: a launch pad at dawn (stream look: red tee, grey cap)
    ('x1', 'launch', 105.65, 'He launches a crypto coin. (the rocket with a coin for a nose, Zach in front)'),
    ('x2', 'launch', 107.40, 'Just by thinking about it. (CU, eyes glow; the rocket ignites behind him, he doesn\'t look)'),
    ('x3', 'launch', 109.25, "3 days later, it's made him over $80,000. (money rains on the pad, the counter spins)"),
    ('x4', 'launch', 113.70, 'Holy shit. (CU: eyebrows up, eyes glow, speech bubble)'),
    # the live show: his real bedroom, as in the photo (stream look)
    ('b1', 'bed', 116.05, 'Now he hosts a live show from bed. (the phone-on-tripod view, as in the photo)'),
    ('b2', 'bed', 118.35, 'Hundreds of people tune in. (chat bubbles pour out of the phone into the room)'),
    ('t1', 'studio', 120.30, 'Late-night TV is concerned. (a host at his desk watches Zach on a monitor, lowers his mug)'),
    # the money
    ('m1', 'heist', 123.20, "The money isn't for a yacht. (a yacht at sunset sails away without him)"),
    ('m2', 'heist', 124.95, "It's for medical bills. (a stack of envelopes taller than the room, tilt up)"),
    ('m3', 'heist', 126.70, 'And a bathroom door wide enough for his chair. (the chair at a narrow door, a tape measure)'),
    ('m4', 'heist', 129.45, 'The plan: knock out a wall. (blueprint, the crew, slow-mo sledgehammer, dust -> SMOKE)'),
    # the kitchen at 3 a.m.
    ('w1', 'kitchen', 132.00, "His wife can't work a regular job. (from behind at the counter, a pill organiser, 3:00)"),
    ('w2', 'kitchen', 134.20, "She's on duty around the clock. (the clock spins, the light cycles, she never moves)"),
    ('w3', 'kitchen', 136.30, "That's the real special forces. (full tactical gear, night-vision goggles, slow push)"),
    # next: an open road at sunrise (GODSPEED look)
    ('e1', 'road', 139.10, 'Next up: driving his wheelchair with his mind. (the chair starts rolling on its own)'),
    ('e2', 'road', 142.60, "Dead Man Rollin'. (low hero shot, rolling at the lens, long shadow)"),
    ('e3', 'road', 144.55, 'Technically, a cyborg. (eyes glow; crane up and away; hold)'),
]

# how post3.py joins each cut to the one before it (anything not listed is a straight cut)
TRANSITIONS = {
    'p1': 'zoom',      # into his pupil, out of the storm
    'n1': 'flash',     # lightning white -> the white tracker screen
    'r1': 'flash',     # phone glow -> headlights
    'c1': 'black',     # the door slam is in camera; a few frames of black
    'd1': 'whip',
    'g1': 'whip',
    'd5': 'whip',      # the kid's red face -> Zach's game
    'g4': 'whip',
    'a1': 'black',     # controller pieces hit the lens -> elevator doors part
    'y1': 'zoom',      # into the vacuum lid
    'l1': 'match',     # the Moon -> the ceiling light (in camera)
    'x1': 'smoke',     # the phone's smoke -> launch smoke
    'b1': 'flash',
    't1': 'whip',
    'm1': 'whip',
    'w1': 'smoke',     # the sledgehammer dust -> the kitchen
    'e1': 'flash',     # she opens the curtains -> sunrise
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


if __name__ == '__main__':
    for s in SHOTS:
        print(f"{s['id']:4} {s['set']:8} {s['t0']:6.2f}-{s['t1']:6.2f}  f{s['f0']:4}-{s['f1']:4} ({s['f1'] - s['f0'] + 1:3})"
              f"  {s['join']:5} {s['note']}")
    print(N_FRAMES, 'frames;', {k: sum(s['f1'] - s['f0'] + 1 for s in SHOTS if s['set'] == k) for k in SETS})
