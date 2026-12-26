# Handoff: Meme Royale anime test, "Pepe vs Giga Chad" (28.5 s, 16:9, 24 fps)

The user asked for this test before a full episode, loves the drawn style (keep it), and asked for much more action and effects and for
anime timing (uneven, low drawing count).

## How it works
Blender renders flat data (colour, smoothed normals, ids, depth, sun) at 2880x1620, one render per *drawing*. `cel.py` paints it as cels
with ink. `comp.py` adds the sky and every effect in 2D. Nothing is interpolated between drawings.

- `shots.py`: the cut (in bars of the song), staging and cameras. `Shot.rate` = frames per drawing (3 calm, 2 action).
- `xsheet.py` + `duel.py`: the hand-posed fight. X-sheet rows are (frame, Pepe, Giga, landed blow); poses are arm and leg directions.
- `duel_nudges.json`: positions settled by the review. Run it after ANY pose change, then copy the nudges:
  `blender -b -P ../memetrix3/review.py -- ../memetrix3/fights/anime_pepe_giga.py OUT --passes 4`
  (`memetrix3/posed.py` is the review for held drawings: contact, overlap, floor, facing.) Last run: 0 issues on pass 4.
- `flat_tex.py`, `faces.py`, `sky.py`, `stage.py`, `card.py`: one-time textures in `/root/ani`. `akit.py`: Blender kit. `fxlib.py`: drawn effects.
- `sound.py`: instrumental stems cut to the film's bars plus synthesised effects (no samples, no credits needed).

## Render
`for s in <shots>: blender -b --factory-startup -P render.py -- $s` (two at a time, about 6 s per drawing), then `./finish.sh OUT.mp4`.
Quick look: `LAY=prev RES=1440x810` on render.py and comp.py.
