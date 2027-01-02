# Handoff: INTO IMAGINE (Meme Royale x Imagine, "living comic" film, 1920 x 804, 24 fps)


## STATE 2027-01-02, 16:00 UTC (newest): THE GATE IS A CLOSED GLASS DOOR
- User's note on the sent film: his arms went through his body at the Meme Royale portal; have him walk into it like a closed glass door, and so learn about the quest (BRIEF.md). Done in `gate.py` (read last by film.py): `door1` (marches at it, skipping), `door2` (seen from inside the glass: BONK at 32, flat, falls, dizzy), `gate` (pokes it, lock + 0/9, nine lamps blink, he gets it, the warm light of the next hole). 25 s proof sent (walk .. store).
- Film is two bars longer: 4726 frames. `cut.NEWBARS`: score3.py goes on counting in the OLD bar numbers after the gate (RAW = True: real bars), so all later music is the same.
- `motion.solid / Act.arms` = automatic check for arms inside his body or head, printed by steps.sh (`ARMS {...}`; only Pepe). `a.free = True` brings hands and elbows out. army2, army3, race2 had the fault and are redrawn (swings end in front of the chest). Looked at and fine: bat3, ember2, hop, sam5, temple2, thanks, war3, war4, dash2, dash3.
- All rendered; the whole film (3:18, 4726 frames + fade, -12.2 LUFS, peak -1.9 dBFS, no missing, black or frozen picture before the fade) was SENT 2027-01-02 about 16:20 UTC; copy at /root/gp/Into_Imagine_full.mp4. Next: the user's notes on it.

## STATE 2027-01-02, 12:00 UTC: THE WHOLE FILM IS FINISHED
- 3:15 (4637 frames + fade), every shot on the motion layer, all clips on the disk (/root/gp/clips, 51 entries of cut.py complete). Sent copy: `CRF=23 bash final.sh OUT` (about 290 MB; the default CRF 18 makes 683 MB).
- Checked: no missing, black or frozen picture (only the fade at the end), no silent hole, -12.3 LUFS, peak -2.3 dBFS, a picture of every second looked at. Fixed last: the closing title was cut off at the top while it popped in (home.py y 136, size 100).
- To change a shot: edit, `prev.sh`, delete /root/gp/done/SHOT (or patch.py), `bash film.sh OUT`. If home/room/dive change, delete that clip and its folder first.
- SENT to the user 2027-01-02 about 12:00 UTC; the sent file is kept at /root/gp/Into_Imagine_full.mp4. Next: the user's notes on it.

## STATE 2027-01-01, late
- Fight review of the longer sam5: 0 issues, 3 passes. All game clips viewed at larger size.
- Found and fixed at full size: soldiers now hold, aim, carry and raise their rifles (`games2.Gun`), muzzle fire at the muzzle (`Flash`); race cars, drivers and the truck drawn crisp like characters (ids 12-15); the truck overtakes BETWEEN the cars and the lens goes up to Pepe; loose pieces never on a face or filling the lens (`film.tidy`).
- `patch.py SHOT a-b,c-d` redoes single pictures of a finished shot through the queue. Redone in full: army1, army2, army3, race0, race2. Patched: bat1, bat3, sam5, hop.
- The knight model carries every weapon at once: `guests.DROP` keeps one sword and one shield (all knight scenes).
- **2027-01-02, 05:07 UTC: the VM restarted and emptied /dev/shm, with 41 finished clips (they were links into memory) and the nearly finished film.** Only ride, fall, arc2, arc3 were on the disk. All code is right and was checked in pictures: nothing needs changing, only rendering. ONE command does everything and can be repeated after any stop: `bash film.sh /dev/shm/IntoImagine.mp4` (background, 7200000; exit 3 = again). Clips and done marks now live on the disk (/root/gp/clips, /root/gp/done), the list is made from cut.py. Delete a mark or use patch.py to redo a shot. `contacts.json` is current: never run contacts.py unless steps.sh ran for ALL shots (it rebuilds the file from /dev/shm/tmp/acts).
- 2027-01-02, 04:20 UTC: every shot rendered once; land (robe through the floor) and war2 (a cube over his mouth) fixed and being redrawn; `rooms.sh` running. Then `steps.sh land`, contacts.py, soundtrack.py, `final.sh`, checks, send the whole film.
- 2027-01-02, 03:50 UTC: new ending SENT with the calm handshake (the user: "No jumping on the handshake"). contacts.json and mix.wav are current.
- 2027-01-02, 03:20 UTC: ENDING SENT (door3 to home2, 30 s). Left: reveal, land, war1-4 in the queue, then rebuild the ride/room/dive/homepic/home pictures and `final.sh`.
- `bash rooms.sh` (after the queue is empty, never beside it) makes room, dive, homepic and home again. store was missing from the queue, added.
- 2027-01-02, 02:10 UTC: GAMES PART SENT (leap to ember2, 94.5 s). Next: the ending (alone to home2), then the opening and the whole film. ffmpeg's AAC overshot by 5 dB: film_part.sh and final.sh now go 2.2 dB lower with the fast coder (peak -2.2).
- 2027-01-02: race0 (no spin), army3 (raised baton), temple1 (gallop), sam5 (pale trail) and bat3 40-66 (helps him up) are drawn again; mix.wav is up to date with them. Then games part `film_part.sh /dev/shm/games.mp4 leap ember2`, then the ending.
- Then: games part to the user first (leap..ember2), then the ending, then the whole film.

## STATE 2027-01-01 night: third pass, longer cut (4637 frames, about 3:13)
The user's two newest lists (ending; games) are word for word at the end of `BRIEF.md`. Every named point is built: tackle on the boss's line, models face forward (`guests.YAW`), cars that drive, soldiers that fight, tricks on every tower jump, a real ninja fight, fork in the floor and a nod, handshakes and peace signs.
- New files, read by film.py in this order: `tricks.py` (Tricks: front spin wheel splits back sit cork layout star twist), `games7.py` (race0, race2), `games8.py` (sam1-5; choreography `blades.py`, reviewed with `../memetrix3/fights/imagine_blades.py`), `games9.py` (army3: three grenades batted away). `party.py`: peace signs, giant, nod. `thanks` is in ending.py.
- Cut: race0, army3, sam4, sam5, thanks are new; hop 133, lineup 156. `score3.py` and `sfx2.py` follow it; after another change of cut.py move their bar numbers too (temple, ember and home are typed in bars).
- Renders: `bash rq.sh /dev/shm/tmp/queue.txt` (exit 3 = again). A clip in /root/gp/clips older than 21:19 UTC of 2027-01-01 is the OLD animation, except bat1, arc2, arc3, ride, fall, door2.
- Then: `bash steps.sh SHOT...`, `python3 contacts.py`, `python3 score3.py /dev/shm/score.wav`, `python3 soundtrack.py /dev/shm/mix.wav`, `bash film_part.sh OUT FROM TO` for pieces, pictures of room/dive/home (below), `bash final.sh`.

**User's verdict on the Arcadia proof (2027-01-01): movement YES, style switches NO.** One look per place from first to last picture: `film.py` drops zoom/held/chroma/duo/invert/rays from every painted shot, `adv.was()` is off.
`arcadia.take(off)`: leap and arc1 are one 137-frame take rendered in two halves (compare pictures 69 and 0 after any change). `factory.py` (read last, like arcadia.py): bat1, bat3, bat2 rebuilt the same way (slide under the press, bobsled with the boss, baton caught in the air). `motion.Rig` now also drives the mannequin skeletons (baton, samurai, kagehira). Next: every other shot on `motion.py`, one game at a time; still whole-picture `adv.flash('pop')` calls: judge each, keep only what comes out of a hand or a hit.

## NEWEST (2027-01-01): the animation is being redone, game by game
The user on the adventure version: "Lots of glitches the animations need to be much better for everything ... The effects are kinda mis placed too" and "The glitches where the style changes with special effects needs to make sense and happen when it makes sense." (BRIEF.md, end).
Why it was weak: Pepe was ONE held pose slid along by formulas, drawings changed every second frame under a camera that moved every frame, effects sat at hand-typed coordinates, and it was judged from single stills.
- `motion.py` is the new way to move anybody (Pepe and every guest with mixamo bone names; clips from ual1/ual2): `Rig`, `Act` (path, air, play(clip) with blends, gait() driven by the ground covered, tilt, look, reach, hang, force, sq), one `bake()` per shot, `show(f)`, `report()`.
  `act.steps`, `act.hand()`, `act.joint()` give the real contacts: effects, sounds and style changes are fired from THOSE, never from typed numbers.
- `arcadia.py` = the first game on it (leap, arc1, arc2, arc3, same lengths as before, so the cut and the music stay). It is the PROOF (`bash proof.sh OUT.mp4 leap arc1 arc2 arc3`, 12.5 s), SENT 2027-01-01, waiting for the user's verdict before the other shots are redone. Everything on ones.
- Style changes: only with a cause, opening at the cause. leap: Arcadia is a sketch until his feet touch it, the paint runs out of his footprint (`style=dict(kind='water', clear=0..1, only=1, aim=point)`). arc2: one burst, out of his fist, when it closes on the rope.
- `bash prev.sh "shot from to step"`: a strip of consecutive small frames in about 35 s (/dev/shm/gp/m_SHOT.jpg). Look at the strip and the ACT lines before any full render.
- **Everything else is on it too since 2027-01-01 evening**: `factory.py` (bat1-3), `desert.py` (race1, chick, chick2), `ending.py` (alone, lineup, relay, home2 and the helpers `walkto`, `Own`, `perch`, `actor`, `cheer`, `apart`),
  `games2.py` (race2, dash1-3, army1-2), `games3.py` (hop, hop2, sam1-3), `games4.py` (temple1-2, ember1-2, `melt`, `halves`), `games5.py` (land, reveal, walk, flyby, store, door1-3, `people`), `games6.py` (war2-4). film.py reads them in this order; the last definition of a shot wins.
  war1 keeps Episode 1's reviewed duel (armies now move on every frame); ride, fall, room, dive, home are as in the adventure version.
- User's notes of that evening (word for word in BRIEF.md): no style switch anywhere, smoother, nobody floats, nobody drops through a floor, upbeat and cooler music, "lots we can fix and add into it to make it much more entertaining".
- Full size: `bash rq.sh LISTFILE` (a name a line, may grow while it runs; each shot from a frozen copy of the code; a killed process is started again; finished shots become clips, `/dev/shm/tmp/qdone_SHOT` marks them; exit 3 = same line again). Run it in the background and keep ONE preview beside it at most: two previews + render = the kernel kills the render.
- State 2027-01-01 19:00: queue running (`/dev/shm/tmp/queue.txt`, lineup first). New clips done: alone relay home2 bat1-3 leap arc1-3 (ride and fall unchanged). Old rejected clips are in /root/gp/clips_old, never cut them in. Next: send the ending (`film_part.sh ... alone home2`), then finished games, then room/dive/home pictures, `final.sh`.
- rq.sh's frozen copy must keep the tree (code imports `../memeroyale_*`); after starting a queue check within two minutes that the picture count grows.
- Cut a finished stretch with sound: `bash film_part.sh OUT.mp4 FROM TO`.
- Music: `python3 score3.py /dev/shm/score.wav` (electronic, 11 s; each game its own lead sound, drops on the story's beats). `score2.py` (orchestral) is out.
- Sounds: `bash steps.sh SHOT...` prints every planted foot, `python3 contacts.py` -> `contacts.json`, `soles(shot)` in sfx2.py puts a step on each. After changing a shot's motion run both again.

## The adventure version as sent (4016 frames, 167.3 s), newer than everything further down
**Finished 2027-01-01** and sent: 2:49, 1920 x 804, -10.4 LUFS. Waiting for the user's notes. Clips of every shot: /root/gp/clips (some are links into /dev/shm/clips: gone after a restart). To change one shot: delete its clip, step 2 for that shot, step 4.
Treatment `ADVENTURE.md`, notes `BRIEF.md`. The 55 s film is the "teaser" (TEASER=1). No Glitch, no duel: he helps people in nine games.
1. Shots: `adv.py`, `adv2.py`, `long4.homepic` in `film.py`; order in `cut.py`. Look change: figures crisper (`clear` in develop.py), `styles.py`.
2. Render, in the background, same line again on exit 3 (finished clips in /root/gp/clips are skipped):
   `LIST="land reveal walk flyby store war1 war2 war3 war4 fall ride door1 door2 leap arc1 arc2 arc3 bat1 bat3 bat2 dash1 race1 chick chick2 race2 dash2 army1 army2 hop hop2 dash3 sam1 sam2 sam3 temple1 temple2 ember1 ember2 door3 alone lineup relay home2" CRF=15 bash queue2.sh`
   To redo one shot delete its clip first. Then homepic with its pictures kept: `bash shot.sh homepic /dev/shm/full/homepic 2 1 1006`, then `python3 home.py /dev/shm/homef i n`,
   room `python3 roomwarp.py /dev/shm/room /dev/shm/roomd /dev/shm/roomf i n`, dive `python3 dive.py /dev/shm/dive /dev/shm/ride i/n` (needs the ride as pictures).
3. Sound: `python3 score2.py /dev/shm/score.wav` (original orchestral score, film time), then `python3 soundtrack.py /dev/shm/mix.wav` (song until he lands, `sfx2.py` for the rest).
4. Film: `bash final.sh OUT.mp4` (edit.py: captions, page turns, lists what is missing; adds mix.wav; checks black, frozen, loudness, quiet holes). The dive needs the first 30 ride pictures: `ffmpeg -i ride.mp4 -frames:v 30 -start_number 0 -q:v 1 /dev/shm/ride/%04d.jpg`.
No preview beside a running render of the mall: the kernel kills one of its two Blenders and the render goes on at half speed (2027-01-02, twice).
Drafts: `bash dr.sh "shot f,f"`. It refuses with "no room" when memory is short; until 2027-01-01 it hid that and showed the OLD picture. What is at a place in a picture: `PROBE=x,y`.

---------------------------------------------------------------- older: the teaser

Read `BRIEF.md` first: the user's script word for word, their notes and what is locked (photoreal room; painted ink-and-dots look for
everything inside the computer; every game goes through the same pipeline so all look like "one code", the Imagine universe).
Characters are memes, never "cartoons". The user writes the flash warning.

## Shots and cut
`cut.py` holds the cut, on the bars of the user's song (130.06 BPM): room 217 f, dive 84, ride, [battle], land, reveal, walk, flyby, store.
**battle is not in the first proof**: memes fight in the castle arena of the loading screen, the net opens in the sky and sucks Pepe up
in cubes. It goes between ride and land. Blows must pass `../memetrix3/review.py` first (reuse the reviewed Episode 1 duels).

| part | files | how |
|---|---|---|
| room | `room.py`, `roomwarp.py`, `roomfx.py` | Cycles key pictures every 12-24 frames + a depth picture every 4th frame; roomwarp re-projects them onto all 217 frames, puts the sharp game screen on the monitor, blurs by depth, film finish |
| dive | `dive.py` | 2D: screen picture -> LCD lamps -> a gap between green and blue opens on the ride (frames 60-83 show ride 0-23) |
| drawn shots | `film.py` (`@shot`), `mall.py`, `guests.py`, `gink.py`, `ink.py`, `develop.py`, `looks.py`, `post.py`, `paint.py` | Blender writes light in R/G/B + ids + depth (EXR) and Line Art strokes (JSON); `paint.py` paints, inks and dots them |
| sound | `soundtrack.py` | song stems (bridge small from the desk speaker, last chorus at the drop, hats taken out) + synthesised effects |
| film | `assemble.sh OUT.mp4` | frames by the cut + sound |

## Render (everything big in /dev/shm, which a restart empties)
    python3 mallart.py                                     # signs, windows, code (TEX=/dev/shm/gp/tex)
    queue.sh /dev/shm/full land reveal walk flyby store    # run again to fill gaps; exit 3 = run again
    room.py -- /dev/shm/roomd 0 1 depth ; room.py -- /dev/shm/room 0 1 12 80 32 0,12,24,...
    roomwarp.py /dev/shm/room /dev/shm/roomd /dev/shm/roomf i n ; dive.py /dev/shm/dive /dev/shm/ride i/n
Memory: a mall Blender is 2.5 GB, the room 4-5 GB. One room process at a time beside a pair of mall ones, or the kernel kills them.
Draft of a shot: `shot.sh SHOT OUT 1 1 503 0,40,80` (about 5 s a frame).

## Downloads (not in git)
Poly Haven props (CC0) in /dev/shm/ph, game covers and models from imaginestudio.fun and its games in /dev/shm/img and /dev/shm/cast
(`guests.py` lists the paths; packed GLBs are opened with `web/unpack.mjs`).

## Good to know
- `film.clear()` prints `CROWD Error` when two people come closer than their widths at any time of the shot. Keep it silent.
- `Guest.gait()` measures how fast a clip walks, so feet do not slide.
- Meshes are hidden while bones are set and the pen (Line Art) only runs inside `strokes()`: posing with it on crashes Blender.

## Memory (why renders died, 2027-01-01)
All commands together may use 14.0 GB (`/process_api/.../claude-code-bash`), and everything in `/dev/shm` counts. `free` looks 2 GB better than it is.
Mall or arena Blender 3.3-4.1 GB, room Blender 3.4, painter up to .9. So: two Blenders at most, never a draft beside the room and the mall together.
The kernel kills the biggest process, usually the long render and not the draft that caused it. After such a kill run the same `queue.sh` line again: it fills the gaps.

## Battlefield (`battle.py`, between ride and land; PROOF=1 leaves it out of the cut)
war1 falls out of the sky into two charging armies, Pepe and the Troll trade the reviewed blows of Episode 1's c5b; war2 close, storm, he looks up;
war3 the hole in the sky; war4 he is pulled up, the Troll waves; fall: he tumbles through the net. Before it is shown: `review.py` on c5b (`DUELS=c5b`), drafts of every shot.

State 2027-01-01 05:30: opening (19 s) and part 1 without the battlefield (40 s) were sent to the user. Fight of war1 passed `memetrix3/fights/imagine_war.py` (39 frames, 3 passes, 0 issues; `duelmap.py` holds two clean drawings).
Full size into /dev/shm/full: land, reveal, walk, flyby done; war4 war3 war2 fall rendering; then war1 (draft first), store again (camera tilts up to show the ARCADIA sign). Then `bash assemble.sh` without PROOF.

State 2027-01-01 06:20: FULL FILM FINISHED and sent (54.8 s, 1282 frames + tail, -12.0 LUFS, peak -0.8 dB, no missing or odd frames, no black or silent gaps): `CRF=23 bash assemble.sh /dev/shm/IntoImagine.mp4`. Waiting for the user's notes.
Frames live only in /dev/shm (room, dive, ride, full/*), which a VM restart empties; everything re-renders with `queue.sh`.
