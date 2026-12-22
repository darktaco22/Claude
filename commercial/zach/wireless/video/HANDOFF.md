# Wireless Drip music video: handoff

16:9 music video for the user's Suno track "Wireless Drip 3" (199.2 s, 129.58 BPM). Concept, reference study and grade
targets: `TREATMENT.md`. Nothing visual is reused from "Dead Man Rollin'".

## State (2026-12-22)
- `edl.py`: 125 shots on the beat grid (4781 frames, 24 fps), sets relic / terrace / golf / house / orbit.
- Lookdev done: stone bust (`relic.py`, `relic_look.py`), wardrobe costa + noir and the GT chair (`drip.py`,
  `drip_look.py`), the pearl GT roadster (`gt_car.py`, `car_look.py`).
- Sets: `set_relic.py`, `set_terrace.py`, `set_golf.py`, `set_house.py`, `set_orbit.py`; kit `wkit.py`; builder
  `build.py`; animatic stills `stills.py` (MIDONLY=1 for one still per shot).
- Finish: `look.py` (per-shot levels to the chapter targets, halation, weave, grain, vignette, 1080p, supers, title).
- Workers: `render_worker.sh JOB...` (JOB = SET or SET:k/n), `setup.sh`, `render_frames.py`. Frames go to
  `frames_jpg/<version>/` on the worker's own branch (never merged to main).

## Commands
    blender -b --factory-startup -P build.py -- terrace $ZW/wdw/set_terrace.blend
    MIDONLY=1 blender -b $ZW/wdw/set_terrace.blend -P stills.py -- OUTDIR 50 8
    python3 look.py FRAMES OUT --jobs 4
    ffmpeg -framerate 24 -i OUT/g_%04d.jpg -i song.m4a -map 0:v -map 1:a -c:v libx264 -preset slow -crf 16 \
        -pix_fmt yuv420p -c:a copy -shortest wireless_drip.mp4

## Notes
- Camera placement re-evaluates the scene every frame: `wkit.lighten` turns heavy shell modifiers off in the
  viewport while a set builds (`restore_heavy` before save). Without it the terrace build took 50+ minutes.
- `stills.py` takes a shot's end from the next marker (shots of one set are often contiguous).
- Point props by their geometry, not `matrix_world.translation`: relic objects are built in world space with the
  origin at 0 (`set_relic.centroid`).
- HDRI rotation: `270 - (u - 0.5) * 360` puts the plate's sun at +Y (probe-checked). The house uses `SUN_AZ = -75`
  (side light on Zach, clear of the house shadow); terrace and golf keep the sun at +Y behind Zach (backlit gold).
- Orbit Earth: NASA public-domain mosaic `assets/earth_3840.jpg` (source in `assets/EARTH_SOURCE.txt`),
  `earth_rotation()` puts the Bahamas and Florida under the camera.
- Inserts that the costume hides were re-aimed: v5 is a chain macro, m19 the Cuban links (sleeves cover the bangle).
- Stills reviewed (2026-12-22): relic, golf, orbit good; terrace and house good after the fixes above.
- Next: test-frame timing at final samples, motion checks (roll, putt, car_away, typing, birds), workers, grade,
  encode, QC sheet.

## Render (started 2026-12-22 23:15 UTC), commit 32ef19ab, version **233bd786ec**, 32 samples + OIDN

Measured per frame at 20/48 samples: relic 25/47 s, terrace 39/80, golf 30/53, house 53/114, orbit 38/78.
About 78 CPU-hours at 32 samples. Workers push to their own branches; collect with `./collect.sh 233bd786ec 16`.

| branch | job | session |
|---|---|---|
| claude/wdrip-r1 | relic:1/3 | session_011y2L9hwGhGokuhgRPxunGP |
| claude/wdrip-r2 | relic:2/3 | session_011y2L9gdMA1fqBp1nEDtnjY |
| claude/wdrip-r3 | relic:3/3 | session_011y2L9fKCTriAFFwx3vkKQC |
| claude/wdrip-r4 | terrace:1/4 | session_011y2L9iQfTsiLu1drGw6gJg |
| claude/wdrip-r5 | terrace:2/4 | session_011y2L9dzK98GSciLBcbjHaw |
| claude/wdrip-r6 | terrace:3/4 | session_011y2L9hVpkEsgvkozXyrUth |
| claude/wdrip-r7 | terrace:4/4 | session_011y2L9hftyeNbnaHkyaKkTt |
| claude/wdrip-r8 | house:1/6 | session_011y2L9eZvDv4Nctfqcgm9iA |
| claude/wdrip-r9 | house:2/6 | session_011y2L9iUVeWY5q2L7RiKK5j |
| claude/wdrip-r10 | house:3/6 | session_011y2L9i8kktAX1AL1JQNrWJ (start refused: session limit; message it when a slot frees) |
| claude/wdrip-r11 | house:4/6 | session_011y2L9hFGtSbY66LkC5w37s (refused, waiting) |
| claude/wdrip-r12 | house:5/6 | session_011y2L9hNcekbCVtQrBfZc6U (refused, waiting) |
| claude/wdrip-r13 | house:6/6 | session_011y2L9fnjRSNqeGCp6P4VMB (refused, waiting) |
| claude/wdrip-r14 | orbit:1/3 | session_011y2L9g6CeXgGZQAdop8DU6 (refused, waiting) |
| claude/wdrip-r15 | orbit:2/3 | session_011y2L9f67fbffQjBFr5mmEd (refused, waiting) |
| claude/wdrip-r16 | orbit:3/3 | session_011y2L9gpxf6rs3CSM6vPHHZ (refused, waiting) |
| (parent, local) | golf | `NOPUSH=1 ./render_worker.sh golf`, frames in frames_jpg/233bd786ec (gitignored) |
