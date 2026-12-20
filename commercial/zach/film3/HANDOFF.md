# Zach film 3 "Agent 22": state and render plan

Script locked (TREATMENT.md, edl.py: 3564 frames, 148.5 s). All 17 sets build, and their stills passed review on
2026-12-20 (sheets in the scratchpad, `bstill.sh`).

## Render (started 2026-12-20 01:28 UTC, all 3564 frames collected 04:27 UTC; every worker archived)

Commit 932f6663, version **a36492e837** (hash of the render inputs; `render_worker.sh` prints it). Any change to an
f3_*.py, kit, textures or common.py changes the version. Only render a new version on purpose.

| branch | jobs | frames | session |
|---|---|---|---|
| claude/zach3-r1 | clean:1/2 | 288 | session_011y2L9hWRxiQ5KpFSJB4wJn |
| claude/zach3-r2 | clean:2/2 | 287 | session_011y2L9eJVGuqhRss5vVcEpw |
| claude/zach3-r3 | factory:1/2 arena | 250 | DONE 02:59 (026d0656), archived |
| claude/zach3-r4 | factory:2/2 gamer | 272 | DONE 03:12 (cf780859), archived |
| claude/zach3-r5 | lounge:1/2 den | 283 | session_011y2L9drowMc1X548PXmWgG |
| claude/zach3-r6 | lounge:2/2 bed | 263 | session_011y2L9fAnD8M41Thwg2kz7E |
| claude/zach3-r7 | recruit | 275 | DONE 02:31 (8c74739e), archived |
| claude/zach3-r8 | launch | 249 | DONE 02:26 (01971aa8), archived |
| claude/zach3-r9 | road | 226 | DONE 02:05 (91c92f46), archived |
| claude/zach3-r10 | nook | 217 | session_011y2L9f4A6aaSXh7ruMjMCT (running since 02:28) |
| (parent session, local) | pier | 215 | DONE 03:00 (local), r11 session archived |
| claude/zach3-r12 | heist | 211 | session_011y2L9iMF68whJ9z72vsUhA (running since 02:33) |
| claude/zach3-r13 | kitchen studio | 240 | session_011y2L9gBTAK78o91YRfTL7a (running since 03:01) |
| (parent session, local) | history void | 288 | DONE 02:30 (`NOPUSH=1 ./render_worker.sh history void`); frames in film3/frames_jpg/a36492e837 (gitignored) |

Refused sessions keep their prompt. Once some workers finish, send each one short message asking it to start. Don't
create new sessions for the same work.

## Patch: factory signs (after version a36492e837)

The booth and line signs rendered mirrored (both planes faced away from the cameras). f3_factory.py is fixed (rot 90, 0,
0), so the repo's factory now hashes to a new version. Only a1 and a3-a7 show the signs: those frames were re-rendered
in the parent session into `$ZW/f3w/fix_factory/` (PNG). After collect.sh, overwrite those frame numbers in
`$ZW/f3/frames/` with the patch frames, converted to JPEG. Everything else stays version a36492e837.

## After the render

1. `./collect.sh a36492e837 13`, then copy the local history/void JPEGs from `frames_jpg/a36492e837/` into
   `$ZW/f3/frames/`. Check the count is 3564.
2. `python3 post3.py` handles joins, HUDs, captions (small, placed per shot), the speech bubble and the SFX mix.
3. QC: caption placement on real frames, each join, the levels (narration about 6 dB over the effects). Report the mix
   as unlistened.
4. Deliver with SendUserFile. Never put frames_jpg on the working branch.

## Clean cut (no cursing)

The user asked for a second version with no cursing. The picture and timing stay the same; only four narration lines and
the x4 speech bubble change:

| line | original | clean |
|---|---|---|
| r5 | "Fuck it. Drill me." | "Forget it. Drill me." |
| f2 | "...getting his ass kicked." | "...getting his butt kicked." |
| h5 | "With his fucking thoughts." | "With his actual thoughts." |
| k4 | "Holy shit." (bubble HOLY SHIT) | "Holy cow." (bubble HOLY COW) |

1. `python3 clean_vo.py $ZW/kokoro $ZW/vo3 $ZW/vo3_clean` re-voices those four lines and drops each one into its
   original slot of vo.wav, so every shot keeps its timing.
2. Generate the bubble (gfx3.py writes `f3_bubble_clean.png`). Then build the launch set with `F3_CLEAN=1` to
   `$ZW/f3w/set_launch_clean.blend` and render frames 2736-2785 (where the bubble is up in x4) into
   `$ZW/f3w/fix_clean/`.
3. Copy `$ZW/f3/frames` to `$ZW/f3/frames_clean` and overwrite 2736-2785 with the clean frames (JPEG).
4. `VO_DIR=$ZW/vo3_clean FRAMES_DIR=$ZW/f3/frames_clean python3 post3.py zach_film3_clean.mp4`

## Delivered 2026-12-20

- `zach_film3.mp4` (final, factory signs patched) and `zach_film3_clean.mp4` (no cursing) are in the parent session's
  scratchpad. Both are 148.5 s, 1080x1920, with 0 missing frames. Levels for both: narration -22.2 dBFS rms, effects
  -30.2 (-32.7 under speech), peak -1.0. Neither mix has been listened to.
- Known nit: in the last ~18 frames of r5 (780-798), the tent sign's back is in shot, and its "free snacks" line reads
  mirrored at the top right. It is cropped and on screen for under a second. The fix is to make the tent sign
  one-sided, then re-render 780-798.
