# "Dead Man Rollin'" music video: handoff

Two-minute vertical (720x1280) 2005 Houston rap video for the Suno track `Dead_Man_Rollin_3.m4a` (lyrics in
`../ridin/SUNO.md`). Treatment, cut table and quality gates: `TREATMENT.md`.

## Files
- `cut.py`: splices the song to 122.8 s on the bar grid (68.1 BPM half-time, bar 3.5236 s, first downbeat 0.4405 s).
  Output `/root/zach_work/rv/song_cut.wav` + `cut.json`.
- `look05.py`: Zach 2005: XXL white tee over a black thermal, baggy denim, white sneakers, iced chain + DMR medallion,
  iced gold watch, studs, gold grill, `grill_grin()`.
- `slabchair.py`: candy-blue slab power chair fitted to the measured body (swangas, whitewalls, tufted seat,
  headrest TV, underglow, popped trunk with neon DEAD MAN ROLLIN' sign and speakers). `pose_legs(z)` first.
- `slabcar.py`: the slab, an unbadged early-80s boxy luxury sedan: candy grape, cream vinyl formal roof, waterfall
  grille, quad lamps, vertical tails, bumper guards, chrome moldings, gold pinstripe, swangas on vogue whitewalls,
  popped trunk (neon DEAD MAN ROLLIN' sign, two 15" subs), tufted interior, headrest TVs, gold chain steering wheel.
  `build(trunk_open, interior)` returns root, seats (hip points for driver/passenger/rear), wheel empties, lid hinge.
- `carlook.py`: car lookdev on wet asphalt + night HDRI (`blender -b --factory-startup -P carlook.py -- OUT 24`).
- `qa_clip.py`: per-vertex clipping check. Every set and every shot must print `clean` before rendering.
- `grade.py`: the 2005 filter, run on every finished frame: Pro-Mist glow, star "ting" glints on jewelry (twinkle
  over ~14 frames; needs the jewelry mask), lifted/tinted grade, halation, edge chromatic aberration, vignette, grain.
  **The user chose `hype` for the whole video (2026-12-20)**, outro included; `gold`/`screw` stay in the file unused.
  `python3 grade.py --dir FRAMES OUT --look hype --mask MASKS`.
- `blingmask.py`: pass index 7 on all jewelry/chrome caps plus an ID Mask -> File Output node, so every render writes
  `<name>_mask####.png` next to the beauty frame. Glints only go where this mask is white.
- `lookdev.py`: lookdev stills + clipping report:
  `blender -b --factory-startup -P lookdev.py -- OUT 12` (`RV_ONLY=1,6` renders only those shots).

- `edl.py`: 65 shots on the song grid (stage 0-20 s, street hook, shop verse lines 1-6, street verse lines 7-16,
  ride hook 2, street outro), transitions for post, `beat(n)`, `beats_between()`.
- `rvkit.py`: shared kit: `zach_rv()` (Zach dressed in the fitted chair; root -> swang empty -> chair + rig, so cine
  cameras don't swing with the chair), `pose()` (head, grin, brow, eyes closed, eyes-only), `groove()` (swang/hop/nod
  per beat, head shake), `hold()`, `still_chair()`, `chip()` (blue LED snapped onto the right temple), `fisheye()`,
  `clip_gate()`.
- `build.py`: `blender -b --factory-startup -P build.py -- SET OUT.blend` (film/common reused, edl registered).
- Sets: `rv_stage.py` (light-bank wall, haze beams, cue sheet per beat), `rv_street.py` (freeway underpass, wet
  asphalt, cobra lamps, skyline, storefront signs, slab at the curb, onlookers, Bluetooth crew, cop + strobes, ROME
  sign, chair props: blinkers, umbrella drink, 90% battery screen, spinning spinners, rolling paths), `rv_shop.py`
  (candy shop garage: slab on a lift, paint booth, robot drilling a swanga with slow-mo sparks, doctor, TV cursor,
  LED marquee, wall clock 12:00, crew tiptoeing), `rv_ride.py` (scrolling freeway tile, chair strapped on the roof,
  woman driver from behind, motion blur).
- `bstill.sh SET...`: build + animatic stills + contact sheet (`WHICH=f1,f2` for chosen frames).
- Workers: `render_worker.sh JOB...` (JOB = SET or SET:k/n), `setup.sh`, `render_frames.py` (also writes the
  jewelry masks m_####.png). Launch with run_in_background, timeout 7200000; on exit 3 run it again.

## State (2026-12-21)
- Stage set built and checked (clipping clean, stills reviewed, s5/s11 fixed). Street, shop and ride first builds
  in progress; then stills review, then workers.

## State (2026-12-20)
- Look and chair done; lookdev v4/v5 clipping report clean. Sheets: `/root/zach_work/rv/lookdev4`, `lookdev5`.
- Car built (lookdev `/root/zach_work/rv/car2`, graded `*_hype.png`).
- Next: sets (light-bank stage, Houston night street, garage, slab interior), EDL on the beat grid,
  chair swang/hop + head nods, fisheye and `cine.solve` cameras, per-shot clipping gate, worker renders, post.

## Rules
- Zach does not dance with his arms (ALS). The chair swangs and hops, his head nods, his face sells it.
- The woman in the car is seen only from behind or the side and never named. No kids.
- No real brands or logos; no voice cloning.

## 2026-12-21 (evening): final-quality check and render plan

- Full-quality test (16 samples + denoise, 720x1280, CPU, sharing the machine with a build): stage f74 98 s,
  ride f2271 89 s, ride f2463 67 s. Graded with post_rv's hype look: holds up (sent to the user).
- Budget ~70-90 s/frame x 2948 frames = ~60-70 CPU-hours. Plan: 12 workers, ~245 frames each
  (stage:1/2 stage:2/2 shop:1/2 shop:2/2 ride street:1/7 .. street:7/7), branches claude/rollin-r1..r12,
  each runs `./render_worker.sh JOB` with run_in_background + timeout 7200000 and is re-run on exit 3.
  Then `./collect.sh VERSION 12` and `python3 post_rv.py /root/zach_work/rvw/frames OUT.mp4`.
- Sets reviewed today: ride (sky, darker asphalt, overpass spacing, cabin lights; headliner patch was the dash
  light), stage and shop rebuilt with the insert focus fix; street restaged (overpass moved to y 27-39, office
  window skyline, chair-prop parent inverse, crew group, rear blinkers, mirror key + focus, still chair on v14a).
- Accepted: ride jeans 0.6 cm into the seat cushion (hidden under the thigh; raising him breaks 2 cm headroom).

## Render (started 2026-12-21 19:25 UTC), commit 28b3e00b, version **09a38b71a2**

| branch | job | session |
|---|---|---|
| claude/rollin-r1 | stage:1/2 | session_011y2L9esJjErvUsfWfKnzpe (DONE 23:03, 243 frames at 7c4c2460, archived) |
| claude/rollin-r2 | stage:2/2 | session_011y2L9emgtqXUwZxEvqThfY (DONE 22:57, 486 frames at eb250af2, archived) |
| claude/rollin-r3 | shop:1/2 | session_011y2L9h62GrVPdkTTr5PVg8 (DONE 01:40, 248 frames at 55decd55, archived) |
| claude/rollin-r4 | shop:2/2 | session_011y2L9g48PHMUSX4uwe7a3U (DONE 00:22, 248 frames at 75cb01a2, archived) |
| claude/rollin-r5 | ride:1/2 | session_011y2L9h389TnuX2QByPLy4y (DONE 21:38, 344 frames at 477f2e60, archived) |
| claude/rollin-r6 | ride:2/2 | session_011y2L9iETJWHdCMNs3Ymp3G (DONE 21:13, 346 frames at 78dc37f, archived) |
| claude/rollin-r7 | street:1/7 | session_011y2L9fgb6R4x7RbcFmMHVL (DONE 23:32, 231 frames at 2a14ba1d, archived) |
| claude/rollin-r8 | street:2/7 | session_011y2L9hSFvozJMTWZetQYD7 (DONE 23:40, 232 frames at 472af996, archived) |
| claude/rollin-r9 | street:3/7 | session_011y2L9eKVoqLJCkuRzamHz1 (DONE 23:07, 231 frames at 07f6fe5a, archived) |
| claude/rollin-r10 | street:4/7 | session_011y2L9ghXv6J5J36foPMode (21:13 start refused again: r6 container not yet released; started 21:38) |
| claude/rollin-r11 | street:5/7 | session_011y2L9fpjitNUzEnvSEE2DD (started 21:38 after r5 finished) |
| claude/rollin-r12 | street:6/7 | session_011y2L9fw9Sw8GAA6ecr2N76 (started 22:57 after r2 finished). Second half (street:12/14) rendering LOCALLY since 23:07: archive r12 once its branch covers the first half (street:11/14) |
| (parent session, local) | street:7/7 | `NOPUSH=1 ./render_worker.sh street:7/7`, frames in rollin/frames_jpg/09a38b71a2 (gitignored); r13 archived. DONE 23:06, 232 frames. |

After: `./collect.sh 09a38b71a2 12`, copy the local street:7/7 frames + masks from `frames_jpg/09a38b71a2/` into
`$ZW/rvw/frames/`, check 2948 frames, then `python3 post_rv.py /root/zach_work/rvw/frames OUT.mp4`.

**23:50 UTC:** collected 2350/2948 frames into `$ZW/rvw/frames` (collect.sh plus local). Frames 1-983 are complete. QC preview
`$ZW/rvw/qc/part1_0001_0983.mp4` was sent to the user: -16.9 LUFS, true peak -2.7 dBFS, LRA 4.3. Contact sheet clean.
Missing at that point: 984-1067, 1275-1315, 1775-1908, 1983-2139, 2155-2166, 2512-2600, 2636-2716.
Re-run collect.sh once all workers are done (`cp -n` keeps the frames already copied, all from the same version).
**00:22 UTC:** r4 done. Remaining: r3 (shop:1/2, 195/248), r10 (street:4/7, 140/232), r11 (street:5/7, 107/232), r12 (street:6/7, 54/232)
plus local street:12/14 (80/116). Next local job: `NOPUSH=1 ./render_worker.sh street:20/28` (last quarter of street:5/7); archive
r11 once its branch covers street:17/28..19/28, and r12 once it covers street:11/14.
**01:59 UTC:** all 2948 frames + masks in `$ZW/rvw/frames` (local renders covered the tails of street 4/5/6). r10-r12 archived.
Final post running: `python3 post_rv.py /root/zach_work/rvw/frames /root/zach_work/rvw/DeadManRollin_final.mp4 --jobs 4`.

**DELIVERED 03:20 UTC 2026-12-22:** `$ZW/rvw/DeadManRollin_final.mp4` (2:02.8, 720x1280, 24 fps, 2947 video frames: the audio
ends 0.4 frame early, so -shortest drops the last black fade frame). Audio -15.9 LUFS integrated, true peak -2.7 dBFS,
LRA 4.3 LU (measured, not listened). Final QC caught shot r2 (back seat, frames 2209-2250) too dark, with the driver invisible:
restaged (rear-seat centre under the roof, 14 mm) and lit (cab_r2_* spots + fill keyed to r2) in rv_ride.py. That changes the
version hash, so the 42 frames were rendered from the rebuilt set into `$ZW/rvw/fix_r2/` and spliced into `$ZW/rvw/frames`
(scratch script render_range.py); all other frames are version 09a38b71a2. Every worker session is archived.
