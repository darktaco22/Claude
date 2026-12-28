# Handoff: Meme Royale in cut paper (test, 2026-12-28)

The user asked for a video "styled like South Park" with the Meme Royale memes, and first wants **a short test; the funny story for the episode comes after that, together**.
We take the technique (construction paper cut-outs, stop motion, flapping mouths) and nothing else: no South Park characters, town, voices, logo or eye design. Own faces, own city.

- `paper.py` (Blender, Cycles): every sheet is a real cut shape with thickness, snipped edges and a paper grain, stacked a few hundredths apart so it throws a shadow. Orthographic camera.
  Puppets: `pepe`, `apu`, `chill`, `bonk`, `popcat` (joints: root, body, head, arms, hat; mouths shut/half/open; lids). Set: `city()`, `stall()`. Timing: `LINES`, `POP`, `CUTS`. A new drawing every 3 frames (8 a second).
- `sheet.sh OUT.jpg COLS f f f`: quick looks. `mix.py OUT.wav`: voices of episode 1 (`/root/ep1/vo`), its ramen shop music, paper and pop sounds; reads its timing from `paper.py`.
- Render: `blender -b --factory-startup --python-use-system-env -P paper.py -- /root/paper/f` (`SPP=8`, about 15 s a drawing at 1080p on the whole machine; one Blender uses all cores).
- The paper grain is baked once into an image: noise nodes made it three times slower.

## Episode "REJECTED" (about 6 minutes, started 2026-12-28)
The memes try to get the game into the app stores: Apple (Ternus on Tim Cook's strings, thirty percent, a leg), Google (paradise, then Sundar and a gift card scam), a basement of testers,
and as the last hope Solana HQ with Toly, who is far too clever for them. Swearing, dark and crude humour; real company names, paper signs instead of official logos, original voices for the CEOs.
Agreed with the user: Sundar has a clear Indian accent, played straight. The callers are Stanford bros and the joke is that Google knows every search: no "Indians are scammers" joke.
- `rejected/script.py` lines, acting, stage business. `voices.py` takes (qtts venv, float32, run again on exit 3) -> `pick.py score|plan|make` -> `radio.py OUT.wav` (radio play + `/root/rej/time.json`, the film's clock).
- Order: voices and radio play first, the user listens, then puppets and sets.
- Voices, second style (the user: the first "still feels a bit anime styled"): `plain.py` (flat, everyday, no acting), `refs.py` (one invented reference voice a character, VoiceDesign) -> `locked.py`
  (every line in that voice, Qwen3-TTS 0.6B Base in `/root/qtts/base`) -> `/root/rej/vq3`; `sample.py` = A plain / B sped up 9 %. Waiting for the user's choice, then all 110 lines and `radio.py` again (it still reads `/root/rej/vo`; the new ones go to `vo3`).
