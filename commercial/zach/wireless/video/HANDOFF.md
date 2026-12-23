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
About 78 CPU-hours at 32 samples. Workers push to their own branches; collect with `./collect.sh 233bd786ec 9`.

The account runs about 10 cloud sessions at once (the 9 workers + this one); more were refused at start, and archiving
old idle sessions did not free a slot. So r10-r16 were archived unstarted and the rest of the work was queued onto the
running workers as fine chunks (house in 24ths, orbit in 12ths, ~1.2 h each).

Rebalanced 02:50 UTC (2014/4781 frames done): r3's relic:3/3 runs ~120 s/frame (~16 h), so it was split into ninths
(relic:3/3 = relic:7-9/9) and the queues were redistributed so all finish ~8.5 h later (~11:30 UTC). Each worker runs
its next jobs after its current command prints WORKER-DONE:
r1 house 9,10/24 · r2 house 11,16 · r3 (restarted) relic:7/9 8/9 house:17 · r4 house 22,23 · r5 (running orbit 1-3/12)
then house 24 · r6 relic:9/9 orbit:4/12 · r7 orbit 7,8,5/12 house 15 · r8 house 18,19,12,13 · r9 house 20,21,14 ·
parent golf (done), orbit 9-12/12, then orbit:6/12. Progress per chunk: `python3 prog.py` logic in the parent session
(git ls-tree per branch against edl.frames_of + PART slicing).

Rebalanced again 05:51 UTC (3907/4781 done, all faster than estimated): r9 finished, so orbit:5/12 and 6/12 were split
into 24ths. r7 restarted with orbit:8/12 orbit:9/24; r9 house:15/24 orbit:10/24; r8 then orbit:11/24 12/24; parent
orbit:11/12 12/12. Expected finish ~07:30 UTC.

Third rebalance 06:28 UTC (4248/4781): last unstarted chunks halved into 48ths/24ths. r2 restarted house:11/24
house:31/48; r3 house:48/48 orbit:24/24; r4 then house:32/48; r5 then house:47/48 (not 24/24); parent orbit:11/12
orbit:23/24. Expected finish ~07:50 UTC.

**DELIVERED 08:40 UTC 2026-12-23** (share copy sent; workers r1-r9 archived, frames stay on their branches). **RENDERED + GRADED 08:20 UTC:** all 4781 frames collected (`$ZW/wdw/frames`), graded to 1080p
(`$ZW/wdw/graded`, stats.json caches the per-shot levels). Master `$ZW/wdw/WirelessDrip_final.mp4` (1920x1080, 24 fps,
4781 frames, 3:19.2, x264 CRF 16, AAC 320k from the Opus track, 874 MB); share copy `$ZW/wdw/WirelessDrip_share.mp4`
(CRF 19, 10 Mbps cap). Audio unchanged: -15.6 LUFS integrated, true peak -3.3 dBFS, LRA 4.6 LU (not listened to).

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
| (parent, local) | golf, then orbit:9-12/12 | `NOPUSH=1 ./render_worker.sh ...`, frames in frames_jpg/233bd786ec (gitignored) |
