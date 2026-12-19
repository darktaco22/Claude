"""DEAD MAN ROLLIN': the (unnecessarily dramatic) full story of Zach McManus. Narration, voice A (Kokoro am_michael).

    python3 script.py <kokoro_dir> <out_dir> [speed]      -> vo.wav + vo.json (same format as film 1)

Every fact comes from ../RESEARCH.md. The jokes land on ALS, America, crypto, Texas and the absurd scale of it all;
never on Zach. His wife is never named; his kids are not in it. Each line: (id, spoken, caption, beat seconds after).
Pronunciation fixes from film 1: ALS as written, "Eelahn" for Elon, "Rollinn" for Rollin'.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

LINES = [
    # cold open, trailer voice
    ("i1", "This is Zach McManus.", "This is Zach McManus.", 0.4),
    ("i2", "Neuralink patient number twenty-two.", "Neuralink patient #22.", 0.3),
    ("i3", "And this is the most unnecessarily dramatic story ever told, about a man and his vacuum cleaner.",
     "And this is the most unnecessarily dramatic story ever told, about a man and his vacuum cleaner.", 2.6),  # TITLE
    # 1 diagnosis
    ("c1", "Corpus Christi, Texas. March, twenty twenty-four.", "Corpus Christi, Texas. March 2024.", 0.3),
    ("doc", "A doctor walks in with the news.", "A doctor walks in with the news.", 0.2),
    ("als", "ALS.", "ALS.", 1.5),                                       # thunder, lightning, triple zoom
    ("lying", "Most people would take that lying down.", "Most people would take that lying down.", 0.4),
    ("stream", "Zach would eventually take it lying down too. But only to livestream.",
     "Zach would eventually take it lying down too. But only to livestream.", 1.2),
    # 2 the 5k
    ("fivek", "Zach and his family organize a five K to fight ALS.",
     "Zach and his family organize a 5K to fight ALS.", 0.3),
    ("km", "Five kilometers. In Texas. In May.", "Five kilometers. In Texas. In May.", 0.4),
    ("vol", "Voluntarily.", "Voluntarily.", 1.2),                       # slow-mo stampede, sweat
    ("hash", "Hashtag End ALS. Help us fight the good fight.", "#EndALS. \"Help us fight the good fight!\"", 0.8),
    # 3 the chair
    ("chair", "The power wheelchair arrives. Top speed: aggressive stroll.",
     "The power wheelchair arrives. Top speed: aggressive stroll.", 1.0),
    ("eye", "Then an eye-tracking computer. You type by staring at one letter. At a time.",
     "Then an eye-tracking computer. You type by staring at one letter. At a time.", 0.4),
    ("text", "Sending one text takes longer than the five K.", "Sending one text takes longer than the 5K.", 1.3),
    # 4 the implant
    ("reason", "So Zach does what any reasonable person would do.",
     "So Zach does what any reasonable person would do.", 0.2),
    ("drill", "He volunteers to let one of Eelahn's robots put a computer in his brain.",
     "He volunteers to let one of Elon's robots put a computer in his brain.", 0.3),
    ("purpose", "On purpose.", "On purpose.", 1.4),                     # drill whine, sparks
    ("threads", "The robot sews in tiny threads. Each one thinner than a human hair.",
     "The robot sews in tiny threads. Each one thinner than a human hair.", 0.4),
    ("beard", "His beard has never felt so threatened.", "His beard has never felt so threatened.", 1.1),
    ("speaker", "One thousand and twenty-four electrodes. He's basically a Bluetooth speaker with a beard.",
     "1,024 electrodes. He's basically a Bluetooth speaker with a beard.", 1.1),
    # 5 28 hours later
    ("cursor", "Twenty-eight hours later, in a hotel room, Zach moves a cursor. With his mind.",
     "28 hours later, in a hotel room, Zach moves a cursor. With his mind.", 0.7),      # cursor inches, choir
    ("laugh", "And he laughs. He laughs so hard, he's still laughing about it today.",
     "And he laughs. He laughs so hard, he's still laughing about it today.", 0.4),
    ("decades", "Scientists spent decades on this technology.", "Scientists spent decades on this technology.", 0.2),
    ("fair", "He used it to laugh at a mouse pointer. Honestly? Fair.",
     "He used it to laugh at a mouse pointer. Honestly? Fair.", 1.2),
    # 6 home
    ("devices", "Laptop. Phone. TV. Xbox. All with his brain.", "Laptop. Phone. TV. Xbox. All with his brain.", 0.4),
    ("gamer", "Somewhere, a teenager online is losing to a man who isn't even holding a controller.",
     "Somewhere, a teenager online is losing to a man who isn't even holding a controller.", 1.2),
    ("league", "His review of the old eye tracker? Not even in the same league.",
     "His review of the old eye tracker? \"Not even in the same league.\"", 1.0),
    # 7 the vacuum
    ("takeover", "October. The X Takeover, at Giga Texas.", "October. The X Takeover, at Giga Texas.", 0.2),
    ("booth", "Zach rolls up to the robot vacuum booth with one question.",
     "Zach rolls up to the robot vacuum booth with one question.", 0.3),
    ("quote", "Can I use my own Neuralink to control your robotic vacuum cleaner?",
     "\"Can I use my own Neuralink to control your robotic vacuum cleaner?\"", 0.8),
    ("never", "Nobody had ever asked them that. Mostly because nobody else had a computer in their head.",
     "Nobody had ever asked them that. Mostly because nobody else had a computer in their head.", 0.4),
    ("yes", "They said yes.", "They said yes.", 1.0),
    ("humanity", "Humanity waited three hundred thousand years for this moment.",
     "Humanity waited 300,000 years for this moment.", 0.3),
    ("fire", "Fire.", "Fire.", 0.45),
    ("wheel", "The wheel.", "The wheel.", 0.45),
    ("moon", "The moon landing.", "The moon landing.", 0.6),
    ("now", "And now. A man cleaning his living room. With his thoughts.",
     "And now: a man cleaning his living room. With his thoughts.", 0.6),   # slow-mo hero vacuum
    ("left", "The robot turns left. Then it goes forward.", "The robot turns left. Then it goes forward.", 0.4),
    ("history", "History.", "History.", 1.4),
    ("wife", "His wife films it. Their first video edit ever.", "His wife films it. Their first video edit ever.", 0.3),
    ("world", "It goes around the world.", "It goes around the world.", 1.0),
    # 8 the crew
    ("friend", "He meets a friend who knows exactly what he's going through.",
     "He meets a friend who knows exactly what he's going through.", 0.3),
    ("roll", "Two power chairs. Side by side. Down a city street at night.",
     "Two power chairs. Side by side. Down a city street at night.", 0.3),
    ("fast", "Basically Fast and Furious. If fast was six miles an hour, and everyone was extremely polite.",
     "Basically Fast & Furious. If fast was 6 miles an hour and everyone was extremely polite.", 1.3),
    # 9 the coin
    ("launch", "December fifteenth. Zach launches a meme coin. With his mind.",
     "December 15th. Zach launches a meme coin. With his mind.", 0.8),     # eyes glow
    ("follow", "Four hundred and thirteen people follow him in.", "413 people follow him in.", 0.3),
    ("chart", "The chart goes up three hundred and eighty-two times, in three and a half hours.",
     "The chart goes up 382x, in 3.5 hours.", 0.6),
    ("every", "Every single one of them makes money.", "Every single one of them makes money.", 0.4),
    ("crypto", "In crypto.", "In crypto.", 0.8),
    ("econ", "Three economists fainted. One is still on the floor.",
     "Three economists fainted. One is still on the floor.", 1.2),
    # 10 the office
    ("live", "Now he goes live from bed, and hangs out with all of them.",
     "Now he goes live from bed and hangs out with all of them.", 0.3),
    ("commute", "The commute is zero feet. The dress code is blanket.",
     "The commute is zero feet. The dress code is blanket.", 1.1),
    # 11 the money
    ("where", "And where does the money go? Medical bills.", "And where does the money go? Medical bills.", 0.3),
    ("bath", "And a wheelchair-accessible bathroom.", "And a wheelchair-accessible bathroom.", 1.0),   # heavenly reveal
    ("recap", "That's right. He put a computer in his brain, and launched a cryptocurrency with his thoughts.",
     "That's right. He put a computer in his brain and launched a cryptocurrency with his thoughts.", 0.3),
    ("pay", "To pay for a bathroom.", "To pay for a bathroom.", 1.0),
    ("america", "America.", "America.", 1.4),
    # 12 what's next
    ("next", "Next up: driving the wheelchair. With his mind.", "Next up: driving the wheelchair. With his mind.", 0.6),
    ("warned", "San Antonio pedestrians, you have been warned.", "San Antonio pedestrians: you have been warned.", 1.2),
    ("end", "Dead Man Rollinn. He's just getting started.", "Dead Man Rollin'. He's just getting started.", 2.4),
]

# chapter cards (shown on screen, not spoken): first line of each chapter -> (number, title)
CHAPTERS = {'c1': (1, 'THE NEWS'), 'fivek': (2, 'THE 5K'), 'chair': (3, 'THE CHAIR'), 'reason': (4, 'THE ROBOT'),
            'cursor': (5, '28 HOURS LATER'), 'devices': (6, 'HOME'), 'takeover': (7, 'THE VACUUM'),
            'friend': (8, 'THE CREW'), 'launch': (9, 'THE COIN'), 'live': (10, 'THE OFFICE'),
            'where': (11, 'THE MONEY'), 'next': (12, "WHAT'S NEXT")}

if __name__ == '__main__':
    import voices
    voices.LINES = LINES
    voices.main()
