"""AGENT 22: Zach McManus's story as an over-the-top spy thriller. Narration, voice A (Kokoro am_michael).

    python3 script.py <kokoro_dir> <out_dir> [speed]      -> vo.wav + vo.json (same format as films 1 and 2)

Film 3 replaces film 2's script. The user kept one part of film 2: the history beat (300,000 years, fire, the wheel,
the moon landing, a man cleaning his living room with his thoughts). Everything else is new: new framing, new jokes,
new places, new people, no chapter cards (transitions happen in camera).

Facts come from ../RESEARCH.md. Jokes land on ALS, medical bills, crypto, robots and the absurd scale of it all,
never on Zach. His wife is never named and is seen only from behind; his kids are not in it. Unconfirmed places
(Phoenix, Barrow) are not named: the surgery is "location: classified".
Each line: (id, spoken, caption, beat seconds after). Pronunciation: ALS as written, "Rollinn" for Rollin'.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

LINES = [
    # cold open: a dark briefing room, a hologram of the Earth, push in on Texas
    ("o1", "Planet Earth. Eight billion people.", "Planet Earth. 8 billion people.", 0.3),
    ("o2", "Only one of them has played Xbox, launched a cryptocurrency, and vacuumed his living room, "
           "using nothing but his brain.",
     "Only one of them has played Xbox, launched a cryptocurrency, and vacuumed his living room, "
     "using nothing but his brain.", 0.5),
    ("o3", "Neuralink calls him patient twenty-two.", "Neuralink calls him patient #22.", 0.3),
    ("o4", "We call him Agent twenty-two.", "We call him Agent 22.", 1.2),          # eyes glow, bass hit
    # origin: the Gulf at Corpus Christi, a storm rolling in
    ("b1", "Every hero has an origin story. Most get bitten by a radioactive spider.",
     "Every hero has an origin story. Most get bitten by a radioactive spider.", 0.4),
    ("b2", "Zach got ALS. Corpus Christi, Texas, twenty twenty-four.",
     "Zach got ALS. Corpus Christi, Texas, 2024.", 0.4),                            # thunder
    ("b3", "His muscles start quitting, one by one, like interns at a bad startup.",
     "His muscles start quitting, one by one, like interns at a bad startup.", 1.0),
    ("b4", "Soon it's a power chair, and a computer he types on with his eyes.",
     "Soon it's a power chair, and a computer he types on with his eyes.", 0.3),
    ("b5", "One letter per stare. Writing happy birthday takes until your next birthday.",
     "One letter per stare. Writing \"happy birthday\" takes until your next birthday.", 1.2),
    # the recruitment: night desert highway, black SUVs
    ("r1", "Then the future calls.", "Then the future calls.", 0.4),
    ("r2", "Neuralink is looking for volunteers. For a brain implant.",
     "Neuralink is looking for volunteers. For a brain implant.", 0.3),
    ("r3", "Requirements: nerves of steel, total trust in robots, and a skull you don't mind sharing.",
     "Requirements: nerves of steel, total trust in robots, and a skull you don't mind sharing.", 0.7),
    ("r4", "Zach says yes.", "Zach says yes.", 1.0),                                  # doors slam, convoy rolls
    # the operation: a white clean-room chamber, laser grid, a giant robot surgeon
    ("s1", "Location: classified. Surgeon: a robot.", "Location: classified. Surgeon: a robot.", 0.4),
    ("s2", "It stitches sixty-four threads into his brain, with the steady hands of something that has never "
           "had coffee.",
     "It stitches 64 threads into his brain, with the steady hands of something that has never had coffee.", 0.6),
    ("s3", "The only one sweating is the guy whose whole job is pressing start.",
     "The only one sweating is the guy whose whole job is pressing \"start\".", 1.1),
    ("s4", "Twenty-eight hours later, Zach moves a cursor on his phone. With his mind.",
     "28 hours later, Zach moves a cursor on his phone. With his mind.", 0.5),
    ("s5", "In the movies, the spy gets his gadgets from a guy in a lab coat.",
     "In the movies, the spy gets his gadgets from a guy in a lab coat.", 0.3),
    ("s6", "Zach is the gadget.", "Zach is the gadget.", 1.2),                         # eyes glow
    # field tests at his new house: whip pans
    ("f1", "Laptop. TV. Xbox. All mind controlled.", "Laptop. TV. Xbox. All mind-controlled.", 0.3),
    ("f2", "Somewhere, a twelve year old is filing a complaint about a player with no hands on the controller.",
     "Somewhere, a 12-year-old is filing a complaint about a player with no hands on the controller.", 1.1),
    # the big one: Giga Texas
    ("g1", "October. Giga Texas. A factory so big it has its own weather.",
     "October. Giga Texas. A factory so big it has its own weather.", 0.5),
    ("g2", "Zach rolls past a billion dollars of robots, straight to the vacuum booth.",
     "Zach rolls past a billion dollars of robots, straight to the vacuum booth.", 0.3),
    ("g3", "One question.", "One question.", 0.4),
    ("g4", "Can I use my own Neuralink to control your robotic vacuum cleaner?",
     "\"Can I use my own Neuralink to control your robotic vacuum cleaner?\"", 0.8),
    ("g5", "Nobody has ever asked them that. They say yes.", "Nobody has ever asked them that. They say yes.", 1.0),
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
    ("k5", "Every single passenger lands richer than they took off.",
     "Every single passenger lands richer than they took off.", 0.4),
    ("k6", "That's two moon landings in one video.", "That's two moon landings in one video.", 1.2),
    # headquarters: the bed at the centre of a command bunker
    ("q1", "Now he goes live from bed, and hundreds of people tune in.",
     "Now he goes live from bed, and hundreds of people tune in.", 0.4),
    ("q2", "Late night TV is panicking.", "Late-night TV is panicking.", 1.0),
    # the loot: a bathroom, planned like a heist
    ("m1", "And the money? It's not for a yacht.", "And the money? It's not for a yacht.", 0.3),
    ("m2", "It's for medical bills. And the most important mission yet.",
     "It's for medical bills. And the most important mission yet.", 0.3),
    ("m3", "A bathroom door wide enough for his chair.", "A bathroom door wide enough for his chair.", 0.4),
    ("m4", "The plan: break in, knock out a wall, and widen a doorway.",
     "The plan: break in, knock out a wall, and widen a doorway.", 1.0),          # slow-mo sledgehammers
    ("m5", "His wife can't work a regular job. She's on duty around the clock. That's the real special forces.",
     "His wife can't work a regular job. She's on duty around the clock. That's the real special forces.", 1.0),
    # next mission: an open Texas road at sunrise
    ("n1", "Next mission: driving the wheelchair. With his mind.",
     "Next mission: driving the wheelchair. With his mind.", 0.5),
    ("n2", "Every curb in Texas just felt a chill.", "Every curb in Texas just felt a chill.", 1.0),
    ("n3", "Agent twenty-two. Dead Man Rollinn.", "Agent 22. Dead Man Rollin'.", 0.4),
    ("n4", "Mission: ongoing.", "Mission: ongoing.", 2.4),
]

if __name__ == '__main__':
    import voices
    voices.LINES = LINES
    voices.main()
