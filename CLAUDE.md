# Notes for Claude sessions in this repo

## Long-running jobs (renders, RIFE, setup): never launch them detached

Cloud sessions run in a VM that **shuts down about 10 minutes after a turn ends unless a tracked background task is
running**. Anything started with `setsid`, `nohup`, `&` or `disown` is invisible to the tool runner and dies when the VM
stops. That is why renders kept "stopping"; nothing crashed. Full evidence: `commercial/degens/RENDERING.md`.

- Launch every job that outlives a turn with Bash `run_in_background: true` and `timeout: 7200000` (the 2-hour maximum).
- Jobs longer than 2 hours run in chunks. `render_part.sh` / `render_list.py` stop cleanly before the cap
  (`RENDER_BUDGET`, default 6600 s) and exit **3** with `RELAUNCH`. When the completion notification arrives with exit
  3, run the same command again; finished frames are never rendered twice.
- Don't poll with 15-minute checks. The completion notification wakes the session. One fallback check of an hour or
  more is enough.
- Give each job its own work folder or a freshly built `scene.blend`. Progress marks (`part_A_B.txt.done`) older than
  the scene are dropped automatically.
- Workers (other sessions) follow the same rules. Put "launch with run_in_background, timeout 7200000; on exit 3 run it
  again" in every worker prompt.

## Blender work: read the playbook first

Before any Blender scene or render task, read `commercial/tools/PLAYBOOK.md` and `commercial/tools/README.md`. They hold
the lessons and reusable tools from earlier renders (lighting, lenses, camera shake, scanned assets, fire). When a
render teaches something new, add it there in the same commit.

## Cameras: cinematic shots, Blender only

The user wants Blender kept (no Unreal Engine) and better cinematography in every future render. Plan shots with
`commercial/tools/cine.py` (shot sizes, angles, moves, thirds, over-the-shoulder, rack focus) and run `cine.solve()` on
each shot. Follow "Camera language" in the playbook: varied sizes and angles, no jump cuts, 180-degree rule, motivated
moves (push on big moments, arc for depth, low angle for heroes).

## Work in progress

"The Final" (2-minute film): state, render plan and next steps are in `commercial/final/HANDOFF.md`. Read it before
continuing that film.

"Deployed" (2.5-minute drop ship comedy): state and render plan are in `commercial/deployed/HANDOFF.md`.

Zach film 3 "Agent 22" (vertical comedy, rendering on workers): state, worker map and post steps are in
`commercial/zach/film3/HANDOFF.md`.

Zach music video "Dead Man Rollin'" (2005 Houston, Suno track): state and plan are in
`commercial/zach/rollin/HANDOFF.md`.

Zach music video "Wireless Drip" (16:9, stone relic / gold hour / black and white / orbit): state and plan are in
`commercial/zach/wireless/video/HANDOFF.md`.

Meme Royale anime test "Pepe vs Giga Chad" (28.5 s, cel-shaded, held drawings): how it works and how to re-render are in
`commercial/memeroyale_anime/HANDOFF.md`.

"Meme Royale" music video (16:9, black and white, the game's memes): state and plan are in
`commercial/memeroyale_song/video/HANDOFF.md`.

Meme Royale episode 1 "The Red Candle" (about 5 minute anime episode, third cut, 141 shots): how it works, render and re-render steps are in
`commercial/memeroyale_ep1/HANDOFF.md`.

Meme Royale cut-paper comedy "SAVE BRAYDEN": fourth version finished 2026-12-31 (12:24; new Grandma voice, Apple Watch and upgrade jokes, call centre, head massage with the hat fetched back). Every version before it, and the older "REJECTED", is dead. State, notes and how to redraw a scene: `commercial/memeroyale_paper/HANDOFF.md`.

Meme Royale x Imagine film "Into Imagine" (photoreal room, through the pixels, Imagine mall, nine games; painted living-comic look): the 2:49 adventure version was sent 2027-01-01
and the user rejected its animation. Every shot was redone on the motion layer (`motion.py`), with new scenes; the finished 3:15 film was sent 2027-01-02; since then the gate was rebuilt (he walks into it like a closed glass door). State, pipeline and next steps: top of `commercial/memeroyale_comic/HANDOFF.md`, the user's script and notes in `BRIEF.md` beside it.

## Fight animation: every fight goes through the 3-pass review before anyone sees it

The user found the fights "extremely buggy" when they were judged by eye from contact sheets. Rule since 2026-11-30:
no fight animation is shown or rendered for the film until it has passed
`commercial/memetrix3/review.py` (at least 3 passes, the 2nd and 3rd stricter):

    blender -b -P commercial/memetrix3/review.py -- commercial/memetrix3/fights/<fight>.py <outdir> [--video]

Each pass solves the choreography (`choreo.solve`), checks every frame (`qa.check`: facing, pops, floor, floating,
knees, foot sliding, skinned-mesh overlap, strike contact), renders the worst frames from three angles, and turns
knobs (`choreo.TUNE`) for the next pass. Read `review.md` and look at every `pass*_worst.jpg` before reporting; after
the user sees a result, run the review again on whatever they flagged. Choreography lives in `fights/*.py` (build()).
Hand-posed anime fights (held drawings) provide `posed()` instead; the same command then runs `memetrix3/posed.py`.

## Episode 3 autopilot

The user wants Episode 3 worked on continuously without check-ins. A scheduled task ("Memetrix III autopilot")
wakes the working session every hour. Every session, scheduled or not, starts from
`commercial/memetrix3/WORKPLAN.md` (standing rules, prioritised backlog, dated log), works the top item, hunts and
fixes glitches itself, commits, and appends a short log entry before ending its turn.
