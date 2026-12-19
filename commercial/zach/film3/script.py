"""AGENT 22: Zach McManus's story as an over-the-top spy thriller. Narration, voice A (Kokoro am_michael).

    python3 script.py <kokoro_dir> <out_dir> [speed]      -> vo.wav + vo.json (same format as films 1 and 2)

Film 3 replaces film 2's script. The user kept one part of film 2: the history beat (300,000 years, fire, the wheel,
the moon landing, a man cleaning his living room with his thoughts). Everything else is new: new framing, new jokes,
new places, new people, no chapter cards (transitions happen in camera).

Facts come from ../RESEARCH.md. Jokes land on ALS, medical bills, crypto, robots and the absurd scale of it all,
never on Zach. His wife is never named and is seen only from behind; his kids are not in it. Unconfirmed places
(Phoenix, Barrow) are not named: the surgery is "location: classified".
Each line: (id, spoken, caption, beat seconds after). Pronunciation: A-L-S spelled out in the spoken text (a bare "ALS." is read "alls"), "Rollinn" for Rollin'.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

LINES = [
    # cold open: a dark briefing room, a hologram of the Earth, push in on Texas
    ("o1", "Planet Earth. Eight billion people.", "Planet Earth. 8 billion people.", 0.3),
    ("o2", "Only one of them has played Xbox, launched a cryptocurrency, and vacuumed his living room, "
           "using nothing but his fucking brain.",
     "Only one of them has played Xbox, launched a cryptocurrency, and vacuumed his living room, "
     "using nothing but his fucking brain.", 0.5),
    ("o3", "Neuralink calls him patient twenty-two.", "Neuralink calls him patient #22.", 0.3),
    ("o4", "Technically, that makes him a cyborg. An actual, fucking, cyborg.",
     "Technically, that makes him a cyborg. An actual. Fucking. Cyborg.", 1.2),       # eyes glow, bass hit
    ("o5", "We call him Agent twenty-two.", "We call him Agent 22.", 1.0),
    # origin: the Gulf at Corpus Christi, a storm rolling in
    ("b1", "Every hero has an origin story. Most get bitten by a radioactive spider.",
     "Every hero has an origin story. Most get bitten by a radioactive spider.", 0.4),
    ("b2", "Zach got A-L-S. Corpus Christi, Texas, twenty twenty-four.",
     "Zach got ALS. Corpus Christi, Texas, 2024.", 0.3),                              # thunder
    ("b3", "Which, medically speaking, is complete bullshit.",
     "Which, medically speaking, is complete bullshit.", 0.8),
    ("b4", "His muscles start quitting, one by one, like interns at a bad startup.",
     "His muscles start quitting, one by one, like interns at a bad startup.", 1.0),
    ("b5", "Soon it's a power chair, and a computer he types on with his eyes.",
     "Soon it's a power chair, and a computer he types on with his eyes.", 0.3),
    ("b6", "One letter per stare. Writing happy birthday takes until your next fucking birthday.",
     "One letter per stare. Writing \"happy birthday\" takes until your next fucking birthday.", 1.2),
    # the recruitment: night desert highway, black SUVs
    ("r1", "Then the future calls.", "Then the future calls.", 0.4),
    ("r2", "Neuralink is looking for volunteers.", "Neuralink is looking for volunteers.", 0.2),
    ("r3", "The pitch: a robot drills a hole in your skull and shoves a computer in your brain.",
     "The pitch: a robot drills a hole in your skull and shoves a computer in your brain.", 0.5),
    ("r4", "Most people hear that and run screaming.", "Most people hear that and run screaming.", 0.4),
    ("r5", "Zach says: fuck it. Drill me.", "Zach says: \"Fuck it. Drill me.\"", 1.2),   # doors slam, convoy rolls
    # the operation: a white clean-room chamber, laser grid, a giant robot surgeon
    ("s1", "Location: classified. Surgeon: a goddamn robot.", "Location: classified. Surgeon: a goddamn robot.",
     0.4),
    ("s2", "It drills into his skull and stitches sixty-four threads into his brain, with the steady hands of "
           "something that has never had coffee.",
     "It drills into his skull and stitches 64 threads into his brain, with the steady hands of something that "
     "has never had coffee.", 0.5),
    ("s3", "The only one sweating is the guy whose whole job is pressing start.",
     "The only one sweating is the guy whose whole job is pressing \"start\".", 1.0),
    ("s4", "He rolls in a man. He rolls out a cyborg.", "He rolls in a man. He rolls out a cyborg.", 1.0),
    ("s5", "Twenty-eight hours later, Zach moves a cursor on his phone. With his mind.",
     "28 hours later, Zach moves a cursor on his phone. With his mind.", 0.5),
    ("s6", "Let that sink in. There is a computer in his head. And it fucking works.",
     "Let that sink in. There is a computer in his head. And it fucking works.", 1.2),
    ("s7", "In the movies, the spy gets his gadgets from a guy in a lab coat.",
     "In the movies, the spy gets his gadgets from a guy in a lab coat.", 0.3),
    ("s8", "Zach is the gadget.", "Zach is the gadget.", 1.2),                        # eyes glow
    # field tests at his new house: whip pans
    ("f1", "Laptop. TV. Xbox. All mind controlled.", "Laptop. TV. Xbox. All mind-controlled.", 0.3),
    ("f2", "Somewhere, a twelve year old is getting his ass kicked by a man with no hands on the controller.",
     "Somewhere, a 12-year-old is getting his ass kicked by a man with no hands on the controller.", 1.2),
    # the big one: Giga Texas
    ("g1", "October. Giga Texas. A factory so big it has its own weather.",
     "October. Giga Texas. A factory so big it has its own weather.", 0.5),
    ("g2", "Zach rolls past a billion dollars of robots, straight to the vacuum booth.",
     "Zach rolls past a billion dollars of robots, straight to the vacuum booth.", 0.3),
    ("g3", "One question.", "One question.", 0.4),
    ("g4", "Can I use my own Neuralink to control your robotic vacuum cleaner?",
     "\"Can I use my own Neuralink to control your robotic vacuum cleaner?\"", 0.8),
    ("g5", "Nobody has ever asked them that. Because nobody else is a goddamn cyborg. They say yes.",
     "Nobody has ever asked them that. Because nobody else is a goddamn cyborg. They say yes.", 1.0),
    # kept from film 2: the history beat
    ("h1", "Humanity waited three hundred thousand years for this moment.",
     "Humanity waited 300,000 years for this moment.", 0.3),
    ("h2", "Fire.", "Fire.", 0.45),
    ("h3", "The wheel.", "The wheel.", 0.45),
    ("h4", "The moon landing.", "The moon landing.", 0.6),
    ("h5", "And now. A man cleaning his living room. With his thoughts.",
     "And now: a man cleaning his living room. With his thoughts.", 0.6),
    ("h6", "The robot turns left. Then it goes forward.", "The robot turns left. Then it goes forward.", 0.4),
    ("h7", "History.", "History.", 1.4),
    ("h8", "His wife films it. Their first video edit ever. It goes around the world.",
     "His wife films it. Their first video edit ever. It goes around the world.", 1.0),
    # the coin: a launch pad at dawn
    ("k1", "December fifteenth. Zach launches a coin.", "December 15th. Zach launches a coin.", 0.2),
    ("k2", "No hands. No keyboard. Just a thought.", "No hands. No keyboard. Just a thought.", 0.4),
    ("k3", "Four hundred and thirteen people strap in with him.", "413 people strap in with him.", 0.3),
    ("k4", "Three and a half hours later, it's up three hundred and eighty-two times.",
     "3.5 hours later, it's up 382x.", 0.4),
    ("k5", "Every single passenger lands richer than they took off. In crypto, that's not a launch. "
           "That's a fucking miracle.",
     "Every single passenger lands richer than they took off. In crypto, that's not a launch. "
     "That's a fucking miracle.", 0.8),
    ("k6", "That's two moon landings in one video.", "That's two moon landings in one video.", 1.2),
    # headquarters: the bed at the centre of a command bunker
    ("q1", "Now he goes live from bed, and hundreds of people tune in.",
     "Now he goes live from bed, and hundreds of people tune in.", 0.4),
    ("q2", "Late night TV is shitting itself.", "Late-night TV is shitting itself.", 1.0),
    # the loot: a bathroom, planned like a heist
    ("m1", "And the money? It's not for a yacht.", "And the money? It's not for a yacht.", 0.3),
    ("m2", "It's for medical bills. Which in America are scarier than a robot drilling your skull.",
     "It's for medical bills. Which in America are scarier than a robot drilling your skull.", 0.8),
    ("m3", "And the most important mission yet: a bathroom door wide enough for his chair.",
     "And the most important mission yet: a bathroom door wide enough for his chair.", 0.4),
    ("m4", "The plan: break in, knock out a wall, and widen a goddamn doorway.",
     "The plan: break in, knock out a wall, and widen a goddamn doorway.", 1.0),    # slow-mo sledgehammers
    ("m5", "His wife can't work a regular job. She's on duty around the clock. That's the real special forces.",
     "His wife can't work a regular job. She's on duty around the clock. That's the real special forces.", 1.0),
    # next mission: an open Texas road at sunrise
    ("n1", "Next mission: driving the wheelchair. With his mind.",
     "Next mission: driving the wheelchair. With his mind.", 0.5),
    ("n2", "Every curb in Texas just felt a chill.", "Every curb in Texas just felt a chill.", 1.0),
    ("n3", "Agent twenty-two. Part man. Part machine. All Dead Man Rollinn.",
     "Agent 22. Part man. Part machine. All Dead Man Rollin'.", 0.4),
    ("n4", "Mission: ongoing.", "Mission: ongoing.", 2.4),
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
