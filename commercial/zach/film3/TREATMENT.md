# AGENT 22: film 3 treatment (2026-12-19)

The user's notes on film 2:
- The script was too close to film 1.
- The sets were film 1's rooms with new decorations.
- The chapter title cards and transitions didn't work. They want seamless, movie-style transitions ("an elevator
  door closing, then opening on a whole new scene").

**Kept from film 2, at the user's request:** the history beat (300,000 years, fire, the wheel, the moon landing,
a man cleaning his living room with his thoughts) and its desert, campfire, stone-wheel and moon shots. The globe
shot for "it goes around the world" also stays, because it belongs to that part.

**Everything else is new.**
- The tone is a deadpan action-movie parody. The visuals are spy and heist cinema, and the narrator treats a robot
  vacuum like a nuclear launch. No dates or places are spoken or shown as titles (the user, 2026-12-19).
- It looks like a heist or spy movie: teal and orange grading, hard rim light, haze, lens flares and slow push-ins.
- The script is in `script.py`, voice A, 3:31.
- The tone is 18+ at the user's request (2026-12-19): swearing and cyborg jokes ("an actual fucking cyborg",
  "fuck it, drill me") that show how wild this is. The jokes still never put Zach down. His wife's line stays
  sincere.
- ALS is spelled A-L-S in the spoken text: Kokoro read a bare "ALS." as "alls" in film 2. `script.py` checks every
  line before recording.
- The drilling (scene 5) looks nothing like film 1 or 2's operating room. It's a round white clean room with a
  red laser grid, a giant robot arm and techs in bunny suits.

Every set is built from scratch. Film 1 and film 2's living room, bedroom, hotel, clinic, hall, operating room,
lab, kitchen, street, coin city and race are not used.

## Scenes, sets and people

| # | Lines | New set | People | Look |
|---|-------|---------|--------|------|
| 1 | o1–o3 | **Cold open, deadpan**: an extreme close-up of Zach's eyes, perfectly still, slowly pulling back through "There is a computer in this man's brain. He's fine with it." On "cyborg", a faint glow behind his eyes | Zach | Dark, one hard key light, haze |
| 2 | b1–b3 | **The Gulf at Corpus Christi**: a pier at dusk, storm clouds, waves, a pickup by the water | Zach at the end of the pier | Steel blue, lightning |
| 3 | b5–b7 | **His new house** (modern single-storey San Antonio home, used again in 6 and 9): a reading nook with the eye tracker | Zach | Warm lamp, night |
| 4 | r1–r4 | **Desert highway at night**: three black SUVs, headlights, dust | Two drivers in black, sunglasses at night | Sodium orange, blue moon |
| 5 | s1–s6 | **The clean room**: a round white chamber, a red laser grid, a giant white robot arm surgeon over the chair | Techs in full white bunny suits and visors | Clinical white, red lasers |
| 6 | f1–f2 | **His new house, living room**: TV wall, Xbox, laptop | Zach | Night, screen glow |
| 7 | g1–g5 | **Giga Texas**: a huge factory hall, orange assembly robots, a freight elevator, then the vacuum booth | The Matic team (new people: a tall man in a hoodie, a woman with a ponytail and lanyard), crowd | Hazy daylight shafts |
| 8 | h1–h4 | History (kept from film 2) | | |
| 9 | h5–h8 | **His new house, living room** by day: the robot turns left, then forward. His wife films from behind | Zach, his wife (from behind) | Morning sun |
| 10 | h8 end | Globe (kept from film 2) | | |
| 11 | k1–k6 | **Launch pad at dawn**: a gantry, a rocket with the DMR wheelchair logo, the Moon. "Over $80,000 in 3 days" (his pump.fun total, about $82.3K by 18 Dec; film 1's 413/382x lines are not reused) | Launch crew in orange flight suits | Pink dawn, smoke |
| 12 | q1–q2 | **The command bunker**: his bed (white wedge pillow, wood bookcase headboard) at the centre of a ring of giant screens with live chat | Zach | Dark, screen light |
| 13 | m1–m4 | **The heist**: a blueprint table under a hanging lamp, then a narrow bathroom doorway knocked through in slow motion | A construction crew in hard hats and hi-vis vests | Night, then dust in work lights |
| 14 | m5 | **The kitchen at 3 a.m.**: his wife from behind, pouring coffee, a clock on the wall | His wife (from behind) | Blue night, one warm light |
| 15 | n1–n3 | **Open road at sunrise**: Zach in his chair on the centre line, perfectly still, long shadow. One slow crane up and away on the last line, then hold | Zach | Gold sunrise |

## Transitions: in camera, no title cards

| From → to | Transition |
|-----------|------------|
| 1 → 2 | Push into Zach's eye; the reflection becomes the storm over the Gulf. |
| 2 → 3 | A lightning flash whites out the frame, and the white becomes the eye-tracker screen. |
| 3 → 4 | His phone lights up on the armrest; the camera pushes into the glow, which becomes SUV headlights. |
| 4 → 5 | An SUV door slams shut across the lens (black). The clean-room doors slide open. |
| 5 → 6 | Whip pan off the robot; the blur lands on his TV. |
| 6 → 7 | **Elevator.** The TV goes black. Pull back: it's freight-elevator doors at Giga Texas, which open on the hall. |
| 7 → 8 | The camera pushes into the vacuum's black lid. Out of that black: the desert dawn of 300,000 years ago. |
| 8 → 9 | The Moon tilts down into the round ceiling light of his living room. |
| 9 → 10 | His wife's phone screen pulls out to the globe (as in film 2). |
| 10 → 11 | The globe turns to Texas at dawn and the camera dives to the launch pad. |
| 11 → 12 | The rocket flies to the Moon. Pull back: the Moon is on one screen of the bunker around his bed. |
| 12 → 13 | The screens go dark; the blueprint slides in under the same frame. |
| 13 → 14 | A dust cloud fills the frame and clears into the kitchen. |
| 14 → 15 | His wife opens the curtains; the sunlight becomes the sunrise on the road. |

Inside scenes, cuts are motivated by moves: push-ins on the big lines, low hero angles, over-the-shoulder at the
booth, a crane up at the end. All shots are planned with `cine.py`.

## The "Holy shit" beat (user, 2026-12-19)
After "3 days later, it's made him over $80,000", the narrator says "Holy shit." The picture plays it as Zach's
reaction:
- a hard cut to a close-up of him at the launch pad;
- his eyebrows go up and his eyes glow, with a bass hit;
- a comic-style speech bubble pops beside his head reading "Holy shit."

It's the narrator's voice, not a voice made up for Zach.


## User notes, 2026-12-19 (evening)

- Push hyperbole: deadpan narration, absurd visuals. Not realistic, over the top in spots.
- Factory: a showroom of crazy tech he could control (mechs, a walking car, robot dogs, drones; CONNECT? prompts).
  He picks the vacuum, and everything droops.
- "Run screaming": the drill robot does its thing, a guy literally screams and runs, and the camera pans over to Zach
  chilling. Fuck it, drill me.
- Subtitles were in the way in film 2. Make them smaller and move them per shot to clear the action. Emphasise the
  key words.
