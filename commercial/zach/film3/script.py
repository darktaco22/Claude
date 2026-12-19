"""AGENT 22: Zach McManus's story as an over-the-top spy thriller. Narration, voice A (Kokoro am_michael).

    python3 script.py <kokoro_dir> <out_dir> [speed]      -> vo.wav + vo.json (same format as films 1 and 2)

Film 3 replaces film 2's script. The user kept one part of film 2: the history beat (300,000 years, fire, the wheel,
the moon landing, a man cleaning his living room with his thoughts). Everything else is new: new framing, new jokes,
new places, new people, no chapter cards (transitions happen in camera).

Facts come from ../RESEARCH.md. Jokes land on ALS, medical bills, crypto, robots and the absurd scale of it all,
never on Zach. His wife is never named and is seen only from behind; his kids are not in it. No dates or place names are
spoken (the user, 2026-12-19: they read like a documentary and invite title cards); transitions stay in camera.
"Cyborg" is used twice only (o4, s4). Swearing is rare and deadpan (o4, r5, f2, k4), so each one lands as a surprise.
Each line: (id, spoken, caption, beat seconds after). Pronunciation: A-L-S spelled out in the spoken text (a bare "ALS." is read "alls"), "Rollinn" for Rollin'.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

LINES = [
    ('o1', 'Most people use their brain to forget why they walked into a room.',
     'Most people use their brain to forget why they walked into a room.', 0.4),
    ('o2', 'Zach uses his to play Xbox, launch a crypto coin, and drive a robot vacuum.',
     'Zach uses his to play Xbox, launch a crypto coin, and drive a robot vacuum.', 0.3),
    ('o3', "Because there's a computer in it.",
     "Because there's a computer in it.", 0.7),
    ('o4', 'Technically, that makes him a cyborg. An actual fucking cyborg.',
     'Technically, that makes him a cyborg. An actual fucking cyborg.', 1.2),
    ('b1', 'Every superhero has an origin story. Most get bitten by a radioactive spider.',
     'Every superhero has an origin story. Most get bitten by a radioactive spider.', 0.4),
    ('b2', 'Zach got A-L-S.',
     'Zach got ALS.', 0.4),
    ('b3', 'Which, medically speaking, is not great.',
     'Which, medically speaking, is not great.', 0.8),
    ('b4', 'His muscles start quitting one by one, like interns at a bad startup.',
     'His muscles start quitting one by one, like interns at a bad startup.', 1.0),
    ('b5', "Soon he's in a power chair, typing with his eyes. One letter per stare.",
     "Soon he's in a power chair, typing with his eyes. One letter per stare.", 0.3),
    ('b6', 'Writing happy birthday takes until your next birthday.',
     'Writing "happy birthday" takes until your next birthday.', 1.2),
    ('r1', 'Then the future calls.',
     'Then the future calls.', 0.4),
    ('r2', 'Neuralink is looking for volunteers.',
     'Neuralink is looking for volunteers.', 0.2),
    ('r3', 'The pitch: a robot drills a hole in your skull and shoves a computer in your brain.',
     'The pitch: a robot drills a hole in your skull and shoves a computer in your brain.', 0.5),
    ('r4', 'Most people hear that and run screaming.',
     'Most people hear that and run screaming.', 0.4),
    ('r5', 'Zach says: fuck it. Drill me.',
     'Zach says: "Fuck it. Drill me."', 1.2),
    ('s1', 'The surgeon, naturally, is also a robot.',
     'The surgeon, naturally, is also a robot.', 0.3),
    ('s2', 'It stitches sixty-four threads into his brain, with the steady hands of something that has never had coffee.',
     'It stitches 64 threads into his brain, with the steady hands of something that has never had coffee.', 0.5),
    ('s3', 'The only one sweating is the guy whose whole job is pressing start.',
     'The only one sweating is the guy whose whole job is pressing "start".', 1.0),
    ('s4', 'He rolls in a man. He rolls out a cyborg.',
     'He rolls in a man. He rolls out a cyborg.', 1.0),
    ('s5', "A day later, he's controlling his phone. Just by thinking.",
     "A day later, he's controlling his phone. Just by thinking.", 0.5),
    ('s6', 'Let that sink in. There is a computer in his head. And it works.',
     'Let that sink in. There is a computer in his head. And it works.', 1.2),
    ('s7', 'Doctors gave him a disease with no cure.',
     'Doctors gave him a disease with no cure.', 0.4),
    ('s8', 'So he got a firmware update instead.',
     'So he got a firmware update instead.', 1.2),
    ('f1', 'Laptop. TV. Xbox. All with his brain.',
     'Laptop. TV. Xbox. All with his brain.', 0.3),
    ('f2', 'Somewhere, a twelve year old is getting his ass kicked by a man with no hands on the controller.',
     'Somewhere, a 12-year-old is getting his ass kicked by a man with no hands on the controller.', 1.2),
    ('g1', 'Then he rolls into a car factory so big it has its own weather.',
     'Then he rolls into a car factory so big it has its own weather.', 0.4),
    ('g2', 'Past a billion dollars of robots, straight to the vacuum booth.',
     'Past a billion dollars of robots, straight to the vacuum booth.', 0.3),
    ('g3', 'One question.',
     'One question.', 0.4),
    ('g4', 'Can I use my own Neuralink to control your robotic vacuum cleaner?',
     '"Can I use my own Neuralink to control your robotic vacuum cleaner?"', 0.8),
    ('g5', 'Nobody has ever asked them that. They say yes.',
     'Nobody has ever asked them that. They say yes.', 1.0),
    ('h1', 'Humanity waited three hundred thousand years for this moment.',
     'Humanity waited 300,000 years for this moment.', 0.3),
    ('h2', 'Fire.',
     'Fire.', 0.45),
    ('h3', 'The wheel.',
     'The wheel.', 0.45),
    ('h4', 'The moon landing.',
     'The moon landing.', 0.6),
    ('h5', 'And now. A man cleaning his living room. With his thoughts.',
     'And now: a man cleaning his living room. With his thoughts.', 0.6),
    ('h6', 'The robot turns left. Then it goes forward.',
     'The robot turns left. Then it goes forward.', 0.4),
    ('h7', 'History.',
     'History.', 1.4),
    ('h8', "His wife is filming. The first video they've ever edited together. Within days, the whole planet has seen it.",
     "His wife is filming. The first video they've ever edited together. Within days, the whole planet has seen it.", 1.0),
    ('k1', 'Then he launches a crypto coin.',
     'Then he launches a crypto coin.', 0.2),
    ('k2', 'No hands. No keyboard. Just a thought.',
     'No hands. No keyboard. Just a thought.', 0.4),
    ('k3', 'Three days later, it has made him over eighty thousand dollars.',
     '3 days later, it has made him over $80,000.', 0.5),
    ('k4', 'Holy shit.',
     'Holy shit.', 1.4),
    ('q1', 'These days he hosts a live show from his bed. Hundreds of people show up.',
     'These days he hosts a live show from his bed. Hundreds of people show up.', 0.4),
    ('q2', 'Late night TV is concerned.',
     'Late-night TV is concerned.', 1.0),
    ('m1', "And the money? It's not for a yacht.",
     "And the money? It's not for a yacht.", 0.3),
    ('m2', "It's for medical bills.",
     "It's for medical bills.", 0.6),
    ('m3', 'And the most important mission yet: a bathroom door wide enough for his chair.',
     'And the most important mission yet: a bathroom door wide enough for his chair.', 0.4),
    ('m4', 'The plan: break in, knock out a wall, and widen a doorway.',
     'The plan: break in, knock out a wall, and widen a doorway.', 1.0),
    ('m5', "His wife can't work a regular job. She's on duty around the clock. That's the real special forces.",
     "His wife can't work a regular job. She's on duty around the clock. That's the real special forces.", 1.0),
    ('n1', 'Next up: driving his wheelchair with his mind.',
     'Next up: driving his wheelchair with his mind.', 0.5),
    ('n2', 'Which is great. Until he gets distracted thinking about tacos.',
     'Which is great. Until he gets distracted thinking about tacos.', 0.4),
    ('n3', 'And the chair just leaves.',
     'And the chair just leaves.', 1.4),
    ('n4', 'Dead Man Rollinn. Mostly on purpose.',
     "Dead Man Rollin'. Mostly on purpose.", 2.4),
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
