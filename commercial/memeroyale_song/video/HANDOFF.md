# Handoff: "Meme Royale" music video

- Concept, rules and sources: `TREATMENT.md`. Song: `../` (lyrics, Suno sheet). Mix: `/root/mrv/song/song.wav`, decoded from the user's upload.
- Code: `kit.py` (scene kit), `reg.py` (`@shot(id, bar0, bar1, **grade)`), `shots_a.py` (bars 0-32), `shots_b.py` (32-end),
  `render.py` (build in memory + render), `grade.py` (B&W finish), `pack.py` (EXR -> small log JPEG + mask), `sheet.py` (contact sheets).
- After editing a shot: `blender -b --factory-startup -P dump_edl.py`, then
  `blender -b --factory-startup -P render.py -- OUT ids --stills --pct 40 --samples 8` and `python3 sheet.py OUT x.jpg ids`.
- Final render: `./render_worker.sh A-B` on workers, frames in `frames_jpg/<version>/` on the worker branches only.
- Then `python3 finish.py` (grade + grain + encode with the song).

## State (2026-12-24)

- All 4,093 frames rendered. Most are version `79df905471` on `claude/mrv-r1` to `claude/mrv-r9`; shots without chains may come from
  `187ef2d7c3` (`d3e7a401` changed the chain fit, the TV screens and nothing else). The first share was rendered in the main session.
- `v7b` (frames 1036-1053) was re-rendered afterwards with Giga's chain, in the main session only. To rebuild it: `render.py -- OUT v7b`.
- Per-shot exposure trims live in `finish.py` (`TRIM`).
