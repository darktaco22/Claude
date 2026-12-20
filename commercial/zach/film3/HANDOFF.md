# Zach film 3 "Agent 22": state and render plan

Script locked (TREATMENT.md, edl.py: 3564 frames, 148.5 s). All 17 sets build, and their stills passed review on
2026-12-20 (sheets in the scratchpad, `bstill.sh`).

## Render (started 2026-12-20 01:28 UTC)

Commit 932f6663, version **a36492e837** (hash of the render inputs; `render_worker.sh` prints it). Any change to an
f3_*.py, kit, textures or common.py changes the version. Only render a new version on purpose.

| branch | jobs | frames | session |
|---|---|---|---|
| claude/zach3-r1 | clean:1/2 | 288 | session_011y2L9hWRxiQ5KpFSJB4wJn |
| claude/zach3-r2 | clean:2/2 | 287 | session_011y2L9eJVGuqhRss5vVcEpw |
| claude/zach3-r3 | factory:1/2 arena | 251 | session_011y2L9eiMikuSsq5N8BNsYW |
| claude/zach3-r4 | factory:2/2 gamer | 271 | session_011y2L9h8MuMnA2L54mEuhg7 |
| claude/zach3-r5 | lounge:1/2 den | 283 | session_011y2L9drowMc1X548PXmWgG |
| claude/zach3-r6 | lounge:2/2 bed | 263 | session_011y2L9fAnD8M41Thwg2kz7E |
| claude/zach3-r7 | recruit | 275 | session_011y2L9hCxEkhbbfJr2WrEc4 |
| claude/zach3-r8 | launch | 249 | session_011y2L9fN4ctqeywxAZqfor7 |
| claude/zach3-r9 | road | 226 | DONE 02:05 (91c92f46), archived |
| claude/zach3-r10 | nook | 217 | session_011y2L9f4A6aaSXh7ruMjMCT (asked to start 02:05 in r9's slot) |
| claude/zach3-r11 | pier | 215 | session_011y2L9fF7QrQuQXbnitSz3K (start refused: session limit) |
| claude/zach3-r12 | heist | 211 | session_011y2L9iMF68whJ9z72vsUhA (start refused: session limit) |
| claude/zach3-r13 | kitchen studio | 240 | session_011y2L9gBTAK78o91YRfTL7a (start refused: session limit) |
| (parent session, local) | history void | 288 | `NOPUSH=1 ./render_worker.sh history void`; frames in film3/frames_jpg/a36492e837 (gitignored) |

Refused sessions keep their prompt. Once some workers finish, send each one short message asking it to start. Don't
create new sessions for the same work.

## After the render

1. `./collect.sh a36492e837 13`, then copy the local history/void JPEGs from `frames_jpg/a36492e837/` into
   `$ZW/f3/frames/`. Check the count is 3564.
2. `python3 post3.py` handles joins, HUDs, captions (small, placed per shot), the speech bubble and the SFX mix.
3. QC: caption placement on real frames, each join, the levels (narration about 6 dB over the effects). Report the mix
   as unlistened.
4. Deliver with SendUserFile. Never put frames_jpg on the working branch.
