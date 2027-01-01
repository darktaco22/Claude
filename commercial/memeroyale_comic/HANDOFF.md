# Handoff: INTO IMAGINE (Meme Royale x Imagine, "living comic" film, 1920 x 804, 24 fps)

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
