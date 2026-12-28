# Handoff: Meme Royale in cut paper (test, 2026-12-28)

The user asked for a video "styled like South Park" with the Meme Royale memes, and first wants **a short test; the funny story for the episode comes after that, together**.
We take the technique (construction paper cut-outs, stop motion, flapping mouths) and nothing else: no South Park characters, town, voices, logo or eye design. Own faces, own city.

- `paper.py` (Blender, Cycles): every sheet is a real cut shape with thickness, snipped edges and a paper grain, stacked a few hundredths apart so it throws a shadow. Orthographic camera.
  Puppets: `pepe`, `apu`, `chill`, `bonk`, `popcat` (joints: root, body, head, arms, hat; mouths shut/half/open; lids). Set: `city()`, `stall()`. Timing: `LINES`, `POP`, `CUTS`. A new drawing every 3 frames (8 a second).
- `sheet.sh OUT.jpg COLS f f f`: quick looks. `mix.py OUT.wav`: voices of episode 1 (`/root/ep1/vo`), its ramen shop music, paper and pop sounds; reads its timing from `paper.py`.
- Render: `blender -b --factory-startup --python-use-system-env -P paper.py -- /root/paper/f` (`SPP=8`, about 15 s a drawing at 1080p on the whole machine; one Blender uses all cores).
- The paper grain is baked once into an image: noise nodes made it three times slower.
