"""AGENT 22: Zach McManus's story as an over-the-top spy thriller. Narration, voice A (Kokoro am_michael).

    python3 script.py <kokoro_dir> <out_dir> [speed]      -> vo.wav + vo.json (same format as films 1 and 2)

Film 3 replaces film 2's script. The user kept one part of film 2: the history beat (300,000 years, fire, the wheel,
the moon landing, a man cleaning his living room with his thoughts). Everything else is new: new framing, new jokes,
new places, new people, no chapter cards (transitions happen in camera).

Facts come from ../RESEARCH.md. Jokes land on ALS, medical bills, crypto, robots and the absurd scale of it all,
never on Zach. His wife is never named and is seen only from behind; his kids are not in it. No dates or place names are
spoken (the user, 2026-12-19: they read like a documentary and invite title cards); transitions stay in camera.
"Cyborg" is used twice only (o3, s4). Swearing is rare and deadpan, spread out (r5, f2, k4); the ending calls back the cold open: "He's technically a fucking cyborg." (the user's line), so each one lands as a surprise.
Each line: (id, spoken, caption, beat seconds after). Pronunciation: A-L-S spelled out in the spoken text (a bare "ALS." is read "alls"), "Rollinn" for Rollin'.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

LINES = [
    ('o1', "There is a computer in this man's brain.",
     "There is a computer in this man's brain.", 1.0),
    ('o2', "He's fine with it.",
     "He's fine with it.", 1.4),
    ('b1', 'Every superhero has an origin story.',
     'Every superhero has an origin story.', 0.3),
    ('b1b', 'Spider-Man got a spider bite.',
     'Spider-Man got a spider bite.', 0.5),
    ('b2', 'Zach got A-L-S.',
     'Zach got ALS.', 0.6),
    ('b3', 'Medically speaking, not great.',
     'Medically speaking, not great.', 1.0),
    ('b5', "Soon he's typing with his eyes.",
     "Soon he's typing with his eyes.", 0.3),
    ('b5b', 'One letter per stare.',
     'One letter per stare.', 0.4),
    ('b6', 'Every text is a staring contest with a computer.',
     'Every text is a staring contest with a computer.', 1.4),
    ('r1', 'Then Neuralink calls.',
     'Then Neuralink calls.', 0.4),
    ('r2', 'They need volunteers.',
     'They need volunteers.', 0.4),
    ('r3', 'A robot drills into your skull.',
     'A robot drills into your skull.', 0.3),
    ('r3b', 'And puts a computer in your brain.',
     'And puts a computer in your brain.', 0.6),
    ('r4', 'Most people hear that and run screaming.',
     'Most people hear that and run screaming.', 0.6),
    ('r5', 'Zach says: fuck it. Drill me.',
     'Zach says: "Fuck it. Drill me."', 1.4),
    ('s1', 'The surgeon is a robot.',
     'The surgeon is a robot.', 0.5),
    ('s2', 'Zach is patient number twenty-two.',
     'Zach is patient #22.', 0.4),
    ('s2b', 'So the robot has practiced.',
     'So the robot has practiced.', 1.2),
    ('s3', 'The only one sweating is the guy who presses start.',
     'The only one sweating is the guy who presses start.', 1.2),
    ('s4', 'He rolls in a man.',
     'He rolls in a man.', 0.4),
    ('s4b', 'He rolls out a cyborg.',
     'He rolls out a cyborg.', 1.2),
    ('s5', "A day later, he's using his phone.",
     "A day later, he's using his phone.", 0.3),
    ('s5b', 'No hands.',
     'No hands.', 1.0),
    ('s7', 'Doctors gave him a disease with no cure.',
     'Doctors gave him a disease with no cure.', 0.5),
    ('s8', 'So he got a firmware update.',
     'So he got a firmware update.', 1.4),
    ('f1', 'Laptop. TV. Xbox.',
     'Laptop. TV. Xbox.', 0.3),
    ('f1b', 'All with his brain.',
     'All with his brain.', 0.7),
    ('f2', 'Somewhere, a twelve year old is getting his ass kicked.',
     'Somewhere, a 12-year-old is getting his ass kicked.', 0.3),
    ('f2b', 'By a man not touching the controller.',
     'By a man not touching the controller.', 1.4),
    ('g1', 'He visits a car factory.',
     'He visits a car factory.', 0.5),
    ('g2', 'He skips a billion dollars of robots.',
     'He skips a billion dollars of robots.', 0.3),
    ('g2b', 'And goes straight to the vacuum booth.',
     'And goes straight to the vacuum booth.', 0.5),
    ('g3', 'One question.',
     'One question.', 0.5),
    ('g4', 'Can I use my own Neuralink to control your robotic vacuum cleaner?',
     '"Can I use my own Neuralink to control your robotic vacuum cleaner?"', 1.0),
    ('g5', 'Nobody has ever asked them that.',
     'Nobody has ever asked them that.', 0.5),
    ('g5b', 'They say yes.',
     'They say yes.', 1.2),
    ('h1', 'Humanity waited three hundred thousand years for this moment.',
     'Humanity waited 300,000 years for this moment.', 0.3),
    ('h2', 'Fire.',
     'Fire.', 0.45),
    ('h3', 'The wheel.',
     'The wheel.', 0.45),
    ('h4', 'The moon landing.',
     'The moon landing.', 0.6),
    ('h5', 'And now. A man cleaning his living room. With his fucking thoughts.',
     'And now: a man cleaning his living room. With his fucking thoughts.', 0.8),
    ('h6', 'The robot turns left. Then it goes forward.',
     'The robot turns left. Then it goes forward.', 0.4),
    ('h7', 'History.',
     'History.', 1.4),
    ('h8', 'His wife films it.',
     'His wife films it.', 0.4),
    ('h8b', 'The internet loses its mind.',
     'The internet loses its mind.', 1.2),
    ('k1', 'He launches a crypto coin.',
     'He launches a crypto coin.', 0.3),
    ('k2', 'Just by thinking about it.',
     'Just by thinking about it.', 0.6),
    ('k3', "Three days later, it's made him over eighty thousand dollars.",
     "3 days later, it's made him over $80,000.", 1.2),
    ('k4', 'Holy shit.',
     'Holy shit.', 1.6),            # Zach's reaction: eyebrows up, eyes glow, a speech bubble pops beside him
    ('q1', 'Now he hosts a live show from bed.',
     'Now he hosts a live show from bed.', 0.4),
    ('q1b', 'Hundreds of people tune in.',
     'Hundreds of people tune in.', 0.5),
    ('q2', 'Late night TV is concerned.',
     'Late-night TV is concerned.', 1.2),
    ('m1', "The money isn't for a yacht.",
     "The money isn't for a yacht.", 0.4),
    ('m2', "It's for medical bills.",
     "It's for medical bills.", 0.5),
    ('m3', 'And a bathroom door wide enough for his chair.',
     'And a bathroom door wide enough for his chair.', 0.6),
    ('m4', 'The plan: knock out a wall.',
     'The plan: knock out a wall.', 1.2),
    ('m5', "His wife can't work a regular job.",
     "His wife can't work a regular job.", 0.3),
    ('m5b', "She's on duty around the clock.",
     "She's on duty around the clock.", 0.5),
    ('m5c', "That's the real special forces.",
     "That's the real special forces.", 1.2),
    ('n1', 'Next up: driving his wheelchair with his mind.',
     'Next up: driving his wheelchair with his mind.', 1.0),
    ('n2', 'Dead Man Rollinn.',
     "Dead Man Rollin'.", 1.0),
    ('n3', 'Technically, a cyborg.',
     'Technically, a cyborg.', 2.6),
]

def check_pronunciation(tok):
    """Kokoro reads a bare "ALS." as "alls": the spoken text must say A-L-S, and no line may phonemize to it."""
    for lid, spoken, _, _ in LINES:
        assert 'ALS' not in spoken, f'{lid}: write A-L-S in the spoken text'
        ph = tok.phonemize(spoken, 'en-us')
        assert 'ælz' not in ph, f'{lid}: {ph}'


if __name__ == '__main__':
    from kokoro_onnx import Kokoro
    check_pronunciation(Kokoro(os.path.join(sys.argv[1], 'kokoro-v1.0.onnx'),
                               os.path.join(sys.argv[1], 'voices-v1.0.bin')).tokenizer)
    import voices
    voices.LINES = LINES
    voices.main()
