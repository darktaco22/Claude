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
- `qa_clip.py`: per-vertex clipping check. Every set and every shot must print `clean` before rendering.
- `grade.py`: the 2005 filter, run on every finished frame: Pro-Mist glow, star "ting" glints on jewelry (twinkle
  over ~14 frames; needs the jewelry mask), lifted/tinted grade, halation, edge chromatic aberration, vignette, grain.
  Looks: `hype` (stage, street), `gold` (candy shop, slab interior), `screw` (chopped-and-screwed outro).
  `python3 grade.py --dir FRAMES OUT --look hype --mask MASKS`.
- `blingmask.py`: pass index 7 on all jewelry/chrome caps plus an ID Mask -> File Output node, so every render writes
  `<name>_mask####.png` next to the beauty frame. Glints only go where this mask is white.
- `lookdev.py`: lookdev stills + clipping report:
  `blender -b --factory-startup -P lookdev.py -- OUT 12` (`RV_ONLY=1,6` renders only those shots).

## State (2026-12-20)
- Look and chair done; lookdev v4/v5 clipping report clean. Sheets: `/root/zach_work/rv/lookdev4`, `lookdev5`.
- Next: slab Cadillac, sets (light-bank stage, Houston night street, garage, slab interior), EDL on the beat grid,
  chair swang/hop + head nods, fisheye and `cine.solve` cameras, per-shot clipping gate, worker renders, post.

## Rules
- Zach does not dance with his arms (ALS). The chair swangs and hops, his head nods, his face sells it.
- The woman in the car is seen only from behind or the side and never named. No kids.
- No real brands or logos; no voice cloning.
