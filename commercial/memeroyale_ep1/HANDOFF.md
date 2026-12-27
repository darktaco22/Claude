# Handoff: MEME ROYALE episode 1, "The Red Candle" (third cut: about 5 min 5 s, 16:9, 24 fps, 141 shots)

The user asked for a full 3-5 minute episode after the test in `../memeroyale_anime`: story, lots of characters, cinematic anime cameras, action, effects,
"as professional as a true anime". Notes that rule it: the test was "a little too choppy" (so twos for characters, ones for fast action and every
camera move), its sound was fine, and the drawn style must stay. Characters are memes, never "cartoons".

Read first: `TREATMENT.md` (story), `ANIME_BIBLE.md` (researched rules for timing, cameras, fights, effects).

## Third cut (2026-12-27)
User notes: hi-hats out, music and effects never vanish under speech, closer and more inventive fight cameras, relay fights where teamwork moves the camera and every
location is used, no circle of heroes, more effects (the user writes the flash warning, so the flash guard is off), This Is Fine needs eyes.
- `act_v3.py`: new cameras (`CUTS`, `Mount`) and effects for both big fights, new shots bff and c7d. `act_v4.py`: the same for the rest of the film. `act_brawl.py`: relay battles bg1, bg2.
- `eyes3.py`: eyes painted into the textures (called by `paint_all.py`). `parts.sh LAY SHOT FROM TO STEP`: one long shot in two Blenders.
- Sound: song only in opening and credits, `escore.bed()` under everything, music ducks 2.5 dB at most, `esound.strike()` = one sound a hero.
- Status: rendered, composited and encoded 2026-12-27 (`finish.sh`, `KEEPMIX=1` when only pictures changed). The mix was measured (no holes, no sudden falls), not listened to.
- Adding a shot can make a later shot one frame longer (rounding): its last drawing is then missing. `clips.py` says `ready N of 141`; run `erender.py -- <shot>` without FRESH.
- Effects over a face were the last thing found: blade trails (`efx.edge`) go behind the people, `J['hid']` hides the glow of an eye that something stands in front of.
- `todo.py` lists the shots that have to be rendered again. Relay blows: `../memetrix3/review_relay.sh` (writes `reach.json`), new duels: `../memetrix3/review_ep1.sh bff c7d`.

## Second cut (2026-12-27)
The user found the first cut's voices poor and its fights too slow ("in anime they are much quicker, with lots more going on"). Changes:
- `act_x.py`: 21 fast fight shots, slotted in with `after = 'c05'` / `instead = 'c09'` (`core.place`). Poses in `poses.FAST`.
- `vdesign.py` (acted voices from written descriptions) -> `vscore.py` (checks) -> `vpick.py` (chooses, treats, writes `$EP/vo`). `voices.py` (Kokoro) now only makes the crowd's "Hold!".
  After new voices: re-render every shot that uses `talk(` (mouths) and re-composite every shot with a line (subtitles).
- `cut.py`: old bar -> new bar for the score and the song. `esound.fights()`: one sound a blow, from the hit tables.
- Fight review: `../memetrix3/review_ep1.sh "c5b,c7c" "c05,c9a" "c7b" "bfb" "cge,cgb"` (four passes, exact contact by ray cast).

## How it works
Everything is timed in bars of the user's song (`core.BAR` = 1.8453 s). `core.load()` puts the shots of `act_a, act_op, act_b ... act_g` in order.
A shot is a small class: `bars`, `set`, `light`, `rate` (frames per drawing), `CAM` keys, `cast()`, and `fx(c)` for the 2D side.

1. `erender.py` (Blender): one flat data render per drawing, painted by `ecel.py` -> `$EP/lay/<shot>/NNNN_{c,m}.png` + `.json` (joints, eyes).
2. `ecomp.py` / `clips.py`: moves the plate with the camera on ones, adds sky (`esky.py`), drawn effects (`efx.py`), finishing, subtitles -> `$EP/clips/<shot>.mkv`.
3. `escore.py` (MIDI score, needs `fluidsynth fluid-soundfont-gm` and `mido`), `esound.py` (song stems + effects + voices), `voices.py` (Kokoro).
4. `finish.sh OUT.mp4`: clips, `eguard.py` (dims only the highlights that strobe, into `$EP/clips_g`), `echeck.py` (lengths, blanks, flash safety), sound, encode.

Textures (once): `export.py`, `paint_all.py`, `efaces.py`, `art.py` into `/root/ep1` (not in git; rebuild in a new container).

## Render
    EP=/root/ep1 LAY=lay RES=2560x1440 PART=0/2 blender -b --factory-startup --python-use-system-env -P erender.py -- all      # and PART=1/2 beside it
Tracked background job, 3385 drawings, about 3 hours on 4 cores with two Blenders. Exit 3 means run it again. One shot again: `FRESH=1 ... -- b05`.
Quick look: `ACTS=act_c ./still.sh OUT.jpg 4 3 c05,c06`. Frames of finished clips: `sheet.py OUT.jpg 6 12 f12` (`RUN=start,step` for consecutive ones).

Run `python3 preflight.py` before any long render. After an effects-only edit: `FORCE=1 python3 clips.py SHOT`, then `finish.sh`.
Status 2026-12-27: second cut finished as `MemeRoyale_Ep1_The_Red_Candle_v2.mp4` (6,831 frames, -14 LUFS, worst flash second under 11 %).
First cut, 2026-12-26: rendered, all 119 shots reviewed, flash check under the limit, delivered as `MemeRoyale_Ep1_The_Red_Candle.mp4`.

## Fights
The duels (c05, c5b, c06, c7b, c7c, c9a, cgb, cge, c15, c16, bfb) are hand-posed (`poses.py`) and goes through the 3-pass review after ANY pose change:
`blender -b -P ../memetrix3/review.py -- ../memetrix3/fights/ep1_troll.py OUTDIR --passes 4` (writes `duel_nudges.json`).
Last run: 1 issue left on pass 4 (3.4 cm of robe overlap in c06, inside the speed lines).

## Good to know
- Heading 0 = north (+y), 180 = facing a camera in the south. `turn` z positive turns left. The Whale as a backdrop: scale 420 at (0, 640, z).
- Troll and Whale have no hand bones; `ekit.Rig.joints()` makes them up.
- Voices are synthetic stock voices, nobody is imitated. Effects are synthesised. The score is original.
