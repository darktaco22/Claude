# Handoff: Meme Royale in cut paper (test, 2026-12-28)

The user asked for a video "styled like South Park" with the Meme Royale memes, and first wants **a short test; the funny story for the episode comes after that, together**.
We take the technique (construction paper cut-outs, stop motion, flapping mouths) and nothing else: no South Park characters, town, voices, logo or eye design. Own faces, own city.

- `paper.py` (Blender, Cycles): every sheet is a real cut shape with thickness, snipped edges and a paper grain, stacked a few hundredths apart so it throws a shadow. Orthographic camera.
  Puppets: `pepe`, `apu`, `chill`, `bonk`, `popcat` (joints: root, body, head, arms, hat; mouths shut/half/open; lids). Set: `city()`, `stall()`. Timing: `LINES`, `POP`, `CUTS`. A new drawing every 3 frames (8 a second).
- `sheet.sh OUT.jpg COLS f f f`: quick looks. `mix.py OUT.wav`: voices of episode 1 (`/root/ep1/vo`), its ramen shop music, paper and pop sounds; reads its timing from `paper.py`.
- Render: `blender -b --factory-startup --python-use-system-env -P paper.py -- /root/paper/f` (`SPP=8`, about 15 s a drawing at 1080p on the whole machine; one Blender uses all cores).
- The paper grain is baked once into an image: noise nodes made it three times slower.

## Episode "REJECTED" (about 6 minutes, started 2026-12-28)
The memes try to get the game into the app stores: Apple (Ternus on Tim Cook's strings, thirty percent, a leg), Google (paradise, then Sundar and a gift card scam), a basement of testers,
and as the last hope Solana HQ with Toly, who is far too clever for them. Swearing, dark and crude humour; real company names, paper signs instead of official logos, original voices for the CEOs.
Agreed with the user: Sundar has a clear Indian accent, played straight. The callers are Stanford bros and the joke is that Google knows every search: no "Indians are scammers" joke.
- `rejected/script.py` lines, acting, stage business. `voices.py` takes (qtts venv, float32, run again on exit 3) -> `pick.py score|plan|make` -> `radio.py OUT.wav` (radio play + `/root/rej/time.json`, the film's clock).
- Order: voices and radio play first, the user listens, then puppets and sets.
- Voices, second style (the user: the first "still feels a bit anime styled"): `plain.py` (flat, no acting), `refs.py` (one invented reference voice a character) -> `locked.py` (every line in that voice,
  Qwen3-TTS 0.6B Base in `/root/qtts/base`) -> `/root/rej/vq3` -> `pick.py score|make` -> `/root/rej/vo3`. The user picked **Toly 2** (`TOLY_0`) and **Sundar A** (`sundar.py`: Kokoro hm_omega with English
  phonemes turned into Indian English; the engine's 4.8 kHz whistle is notched out, an r before a consonant is dropped, "a.m." is "A M"). Memes play 9 % fast (`FAST` in pick.py), CEOs at normal speed.

### Picture (2026-12-29): the user asked to understand that show's animation style first -> `rejected/STYLE.md` (sources and our rules). Read it before touching a shot.
- `cut.py` engine: flat sheets with emission only, no lamps, a hard shadow card under each sheet; class `Doll` (mouth, lid, brow and pose swaps). `cast.py`: everybody. `sets.py`: all places, 40 units apart in a scene.
- `stage.py`: runs a scene from states over time: `at` (pop to a state), `go` (rocking walk, or a slide), `cut` (camera), `line` (mouth from the sound, blink before speaking). 12 drawings a second, equal drawings rendered once.
- `film.py -- <scene 1-8> OUT ["T('a01',.5);B('YANK')"]`: every shot; with times it makes stills. Everything hangs on `/root/rej/time.json`, written by `radio.py OUT.wav`: change a voice or a pause, run radio.py, then render again.
- `render.sh`: all parts to `/root/rej/film/s<scene>_<part>.mkv`, about 2 s a drawing at 1080p; exit 3 = run again; delete a part to redo it. `join.sh` puts picture and sound together.
- The show's 5 minutes minimum is the user's rule: 5:06 now. No characters, town, logo or voices of the other show; company names on handmade signs.
- **First full version delivered 2026-12-29** (5:06, 1080p24, -14.2 LUFS). Waiting for the user's notes. To change a shot: edit `film.py`, look at stills, delete that part in `/root/rej/film`, `render.sh`, `join.sh`.

## REJECTED was turned down (2026-12-29): "didn't like the writing at all ... the style doesn't look anything like South Park"
Do not build on `rejected/` story or look. New start in `brayden/`, **nothing gets animated before the user approves script and look**:
- `brayden/SCRIPT.md`: new episode "SAVE BRAYDEN" (Bonk invents a dying kid; every scene is caused by the one before: therefore / but, never "and then").
- **The user on the look (2026-12-29): "Everything needs to look like it was cut out of construction paper", characters and settings.** `brayden/look.py` `P()`: every piece is snipped (short straight cuts, `snip`),
  has a tight shadow, a light cut edge and strong paper fibre; `T()` glues every letter on separately, a little crooked; `torn()` tears a sheet so the white core shows; tape on posters. Walls and floors in `rooms.py`
  are separate sheets and tiles. No black outlines, no printed-looking type, no flat digital shapes anywhere.
- **The user (2026-12-29): "You can use real meme royale gameplay in it. So the game is realistic but everything else needs to be South Park styled."** Whenever the game is seen (monitor, phones, news, cold open) it is real
  footage: `stage.py` lays it into paper screens (`rooms.MONITOR`, `rooms.PHONE`). Clips in `/root/bray/game`, cut from `output/meme-royale-seeker-blender.mp4` (wide, cinematic: 4.0-6.05 God Candle, 15.0-16.9 victory) and
  `output/meme-royale-noob-vs-pro.mp4` / `meme-royale-tip2-splash.mp4` (phone layout with the real HUD, 2.4-8.6 and 12.7-19; the two captions are taken out with `delogo=x=420:y=90:w=250:h=130,delogo=x=670:y=510:w=310:h=120`).
- Learned from three recordings the user sent: dialogue shots hold 7-19 s (fast cuts only in a montage), bodies almost still, a hand glides 3-4 frames and stays, mouths change every second frame, listeners only move their eyes,
  walking is a stiff rock. Each scene is ONE insane idea said with total seriousness that gets worse, in long natural runs of speech, not a string of one-liners.
- **Pipeline (whole episode):** `lines.py` (script of all nine scenes, pauses, `GAPW` = breaths inside a line; env `SC=n` picks the scene) -> `voices.py refs|say|sundar|diane` (qtts venv) + `voice.py score|plan|make` (scene 1's takes are pinned)
  -> `words.py` (word times, only new takes) -> `SC=n clock.py` (`/root/bray/time<n>.json`) -> `scene<n>.py` (who does what on which word, `shot(...)` = camera) -> `mix.py n` (scene 1 inside it, 2-9 in `score.py`) -> `master.py` (one gain for the episode)
  -> `render.sh "1 2 ..."` (parts in `/dev/shm/bp`, films in `/root/bray/film`) -> `join.sh OUT.mp4`.
  Engine: `act.py` (tags, gestures, moods, walks, hops, small and grown bodies, `hold`, `out`, `beard`, `made`, `sit`, `cover`), `show.py` (shots and layers for scenes 2-9). Cut-outs: `puppets.py` (memes), `people.py` (grown-ups), `places.py` + `rooms.py` (sets, props).
  Test pictures: `stills.sh "5" ` = one per shot, `stills.sh 5 "A('e05',.6);SUN+.3"` = moments -> `/dev/shm/st5`. `mock.py DIR` + `BRAY=DIR` = lay out scenes with stand-in timing before the voices exist.
- **The user (2026-12-29): "Sure build the rest" (scenes 2-9) and "Pepe's little dotted eyes are not seen because of his eyelids".** Pupils now lie on top of the lids and always clear of them (`puppets.eye`), for everybody, scene 1 too.
- Reusable from `rejected/`: voices (Toly 2, Sundar A), `radio.py`, `pick.py`.
- **Scene 1 delivered 2026-12-29 (1:07, `/root/bray/scene1.mp4`), the user: "This is much more funny".** Scenes 2-9 of `SCRIPT.md` were then rewritten by the same rules (v2, sent to the user, waiting for the go). `brayden/render.sh OUT.mp4` does everything after `mix.py`.
- **The user on Scene 1 (2026-12-29): "Just work on their animations"**: hands up and down as they talk, little jumps and wiggles when upset, comedic pauses, emotions, camera shots like the Amazon clip; "separate cut outs of a side
  and back profile depending on the direction they are facing"; use the camera more. Done in the pipeline above. Next scenes use the same engine.
- **The user (2026-12-29): Apple, Google and Solana sets must resemble the real headquarters.** Photos researched, features and links in `brayden/PLACES.md`.
- **Scene 1 with the acting pass sent 2026-12-29** (1:34, `/root/bray/scene1_act.mp4`, new ending: they all walk out, Pepe last). Waiting for: is the acting right, and the go for scenes 2-9.
- **The user (2026-12-29): "Needs a lot more details like South Park."** plus five hospital stills, a crowd still and a recording (a store car park). Done for all nine scenes: `brayden/clutter.py` (about 70 small props and `d_<set>()` = what stands in each set;
  `dress(globals())` at the end of `rooms.py` and `places.py` wraps the set functions, `f.bare` = without it), `puppets.dress_body/legs/head`, `people.dress_person`, nine more people for crowds. After any change: delete `/dev/shm/bp/*.png`.

Arms (2026-12-29, user: "they have elbows and can move arms and hands better"): `limb.py` + `act.gesture()`. In a scene `arms=` takes a letter (R L S U W C P D O ...), an old pair of swings, or six numbers (upper, fore, wrist, left then right); `hands=('point', None)` orders shapes. Letters get varied phrase by phrase, numbers stay as written. After a change in `limb.py` delete the `arm` parts in `/dev/shm/bp`.

Vocal range (2026-12-29, user: "Need more vocal range too. Like when he says 'no it's not'... he needs to scream it with anger"): `brayden/mood.py`. Every character got yelling, panicking, excited and quiet recordings of the same invented voice (`refs`), the best
match is kept (`choose`), `say TAKES` records the 75 lines in `MOODS` as takes 5 and up (sound of the mood recording, identity of the calm one). `MOODS` = mood, dB against normal talk, push 0-1 (rasp, bite, walls). Calm lines are frozen in `picks.json`. `voice.py plan|make` does the rest;
`act.py` reads the same table: from +5 dB the head and fists shake and the mouth stays huge, from -2 dB down the body goes small. Then `post.sh` and `render.sh`. Chill Guy, Cook, the nurse, Brayden and Sundar stay flat on purpose.
Order on this machine: the voice model alone or beside at most two Blenders, in bfloat16 (float32 was killed for memory three times). `/root/bray/film` is a link to `/dev/shm/film`.

**Full episode "SAVE BRAYDEN" (2026-12-29, 10:55, 1080p24, all nine scenes with elbows, detail pass and vocal range).** Checked (-14.7 LUFS, peak -1.5 dB, no black, frozen or silent stretches) and sent to the user as `Save_Brayden_1080p.mp4` and `Save_Brayden_phone.mp4` (720p); the masters are in `/dev/shm/film` and vanish with a VM restart: then `post.sh`, `render.sh "1 2 3 4 5 6 7 8 9"`, `join.sh`.
Waiting for the user's notes. To change one shot: edit `scene<n>.py`, delete `/root/bray/film/s<n>.mp4`, `render.sh "<n>"`, `join.sh`. Idea told to the user: publish it only after the app stores have approved the game.

## The user on the full episode (2026-12-29): "pretty horrible when it comes to audio and animation", "needs lots of fixing"
Also: "Pepe screams too much. The mom screams too much." / "The apple part is pretty bad as well. I think some of the script needs to be changed. I didn't really laugh much at all. The Indian Google dev was pausing too much." / "Keep finding ways to make it funnier ... South Park uses a lot of stereotypes ..."
Measured against the clips the user sent: their picture is completely still in 48-60 % of the frames (ours 29-49 %), big movement in 4-19 % (ours 23-41 %), 128-171 words a minute (ours 111-133), voices jump 4-11 semitones up (ours 10-24). Their heads stand in front of a wall in a coloured room, whole people in frame, shots hold.
- The user, 2026-12-29: "Let's not make fun of who's playing the game. Also let's not make it a kids game necessarily because you have to be 18 or older to buy crypto..." -> **Brayden is 27, has a job, a Civic and a dog, and is the only sane person; never the butt of a joke. The game is good, it just isn't on phones. No children as players, no "it's kinda shit".** The Brayden puppet, his voice and the "dying kid" lines of scene 1 (`n01`, `n03`, `a07`, `a11`, `a18`, `a19`) still have to be changed.
- `brayden/SCRIPT.md` is version 4 (about 7 minutes, three loud moments in the episode, Mom never raises her voice). Sundar: "Indians are scammers" stays out as the punchline; the memes think it, are scared of looking racist, and get robbed because of that; the callers are blond Stanford bros.
- **Scene 3 (Apple) is rebuilt first as the proof**, lines `k01-k39`; scenes 1, 2, 4-9 in `lines.py` / `scene<n>.py` are still version 2 and get redone the same way after the user has seen it.
- New: `act.STILL = 1` (one head position a phrase, a hand at most every 1.6 s, no body sway, blink before speaking), `voice.CALM = 1` (nobody pushed, `LEVEL` = a few dB), room `places.john_office`, prop `box`, John's own voice (`JOHN` in `voices.py`). Voice models in bfloat16.
- 2026-12-30: Apple proof sent (`proof.sh 3` makes it: 105.7 s, 63 % still, 175 words a minute, -14.5 LUFS). Waiting for the user. `SKIPVOICE=1 ./proof.sh 3` after a change of timing or picture only.
- 2026-12-30, the user on the proof: "Tim's mouth doesn't move correctly to his voice" -> `act.py` froze COOK's mouth on 'small' (old gag, removed) and all mouths came from loudness. Now `lips.py` (run by `proof.sh`; needs `/dev/shm/w2v`, download again after a VM restart: config.json, vocab.json, preprocessor_config.json, pytorch_model.bin of facebook/wav2vec2-lv-60-espeak-cv-ft). v2 of the Apple scene sent; waiting for the user.
- **The new Apple scene was approved (2026-12-30): "That's good".** Scenes 1, 2, 4-9 are being redone the same way. Rules that came out of it: people stand at feet y -1.75 with k .78, camera centre about feet + 1.4 (memes) or + 1.65 (grown-ups), so heads are in front of the wall and never of the floor; locked cameras; whoever talks is looked at; everybody still until their turn; `./proof.sh N` makes one finished scene.
- Quick look at the staging before the voices exist: `python3 mock.py DIR`, then `BRAY=DIR python3 run.py N LAYERS shots`, and `LOW=.3 SPP=5 ./parts.sh LAYERS LAYERS/stillpartsN.json`, `SC=N python3 stage.py LAYERS stills OUT` (LOW = small parts; use an own layer folder, never `/dev/shm/bp`).
- The voice model and Blender fight over the 4 cores: run Blender with `nice -n 19` beside it.

**Second full episode "SAVE BRAYDEN" sent 2026-12-30 (11:40, 1080p24, 16800 frames, script version 4, every scene in the approved Apple style).** Checked: -14.5 LUFS, peak -1.4 dB, picture and sound the same length, no black stretch, nothing frozen for 4 s, no silence; a recogniser finds 96 % of the words in the finished mix; still 33-67 % a scene (1 and 5 have the news ticker and the game on the wall in the picture). Files: `/dev/shm/film/Save_Brayden_v2_1080p.mp4` and `_phone.mp4` (gone after a VM restart; the phone one is also in the scratchpad). **Waiting for the user's notes.**
- Order from nothing: per scene `clock.py`, `lips.py` (alone), `mix.py n`; then `render.sh "9 6 4 7 1 2 8 3 5"` (about 4700 parts, a bit over 2 h: run it again when it is cut off), `check.sh N`, `master.py`, `join.sh OUT`.
- One scene at a time in `stage.py`: two together ran out of memory (`CACHE`, 170 pictures).
- A part that Blender cannot draw stops all parts after it. `render.sh` then says "No such file ... .png": draw the missing ones by hand to see the error (it was a mouth shape the newsreader did not have).

## The user on the second full episode (2026-12-30), what the third one changes
"The characters are standing on top chairs and such ... Their paths need to be realistic ... Might be better to have some of them sitting." / "needs more background music ... sympathetic music to sell the grandma being actually sick" / "the grandma needs to sound more elderly" / "Needs more filler music or sounds. It's a little too silent." / "At Apple ... Tim set his box in the ground and be texting and have audible found tapping sounds or notifications that interfere with the meeting." / "I don't like the whole cat in the box narrative ... the joke for toly at Solana should be they simply can't understand how advanced he is when it comes to crypto."
- **Floor**: the feet line of a scene (y -1.75) is in front of everything painted on the wall sheet. All furniture feet are at y -1.5 or higher, anything nearer is its own layer (`things=`). `ground.py N` checks every scene, four times a second, against its floor plan (`PLAN`: change it with the set). Seats: a pose `sit=(kind, colour, width)` in `show.py` draws the seat (`places.seat`) and lifts the person onto it. Chill Guy sits nearly everywhere, Tim Cook has a ladder in scene 9.
- **Sound**: `beds.py` (run by `mix.py` after the scene's own cues) = music under every scene plus what the place sounds like (`far_phone`, `page`, `typing`, `steps`, `car` ...). `HUSH` = the only holes, for jokes that need one. `grandma()` is her theme, the same tune in scenes 2, 4, 5, 8. `BRAY=<mock dir> python3 mix.py N` tests it without voices. Between the lines a scene sits about 12 dB under the talking.
- **Grandma**: `ELDER_0.wav` = her old reference put through `old.py` (tremor, breath, thinner voice, slower), and `voice.py make` treats every finished line again (`OLD=1.15`; an age model says about 70, the old one 34). Needs pyworld in `/dev/shm/pylib2` (`pip install --target`, plus a stub `pkg_resources.py` with `get_distribution`).
- **Scene 7** from `w15` and **scene 8** are new: nobody is told not to look at Brayden any more. Toly explains it well, and they still cannot even ask a question; in the corridor people have come to see a dying man who is fine, and the beep is Grandma's.
- Line ids must end in a digit: a letter at the end means "chorus" to `mix.py` (0.6 volume).
- `/` is almost full: music cues are written to `/dev/shm/cues`.
