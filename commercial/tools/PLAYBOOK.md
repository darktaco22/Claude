# Blender playbook (read this before starting any render job)

Claude does not remember earlier sessions. This file and the code beside it are the memory: add to it whenever a
render teaches something, so the next session starts from here.

## Look
- **Light from behind.** Key the subject from a low sun behind or to the side (rim light), then lift faces with a
  soft fill. Front-lit toy characters look flat. Key fill lights on only for the shots that need them; their pools
  show in wide shots.
- **Sky.** Nishita sky + sun lamp gives clean dawn/dusk; its sun direction is `(sin r, cos r)` so
  `sun_rotation = 180° − lamp heading`. For realism use a Poly Haven HDRI (`polyhaven.py`), "puresky" variants have a
  clear horizon.
- **Lenses.** 50–135 mm with f/1.8–2.8 for characters; wide lenses only for establishing shots. Oval bokeh:
  `cam.data.dof.aperture_ratio = 1.6`.
- **Depth.** Mist pass mixed with a warm colour at 0.3–0.4, never more (it turns beige). Floating dust motes near
  camera sell scale.
- **Emissives.** Keep glowing objects under strength ~1 and let the finish bloom them. Above that they clip to
  white and lose colour (seen in the eruption and timber shots of Natural History).
- **Ground.** Hand-made blade grass reads as plastic. Use scanned grass/flowers through `scatter.py`, mixed sizes,
  and exclude areas under props.
- **Fire/smoke.** Sphere puffs look like balls. Best: downloaded CC0 volumes through `vdb.py` (real flame shapes,
  ~25 s a frame at 960×540). `fire.py` (own Mantaflow simulation) runs but still looks like a glowing ball; it needs
  an irregular emitter, more velocity and noise before film use. Keep fire emission near 1; it clips to white fast.
- **Camera.** Add recorded shake (`shakify.py`): INVESTIGATION at 0.3–0.6 for calm shots, THE_CLOSEUP for tension,
  HANDYCAM_RUN for chaos. Synthetic sine shake looks mechanical.
- **Finish (2D).** Bloom, light halation, vignette, grain, letterbox. Text needs a shadow and must avoid bright sky.

## Camera language (`cine.py`; the user asked for more cinematic camera work, Nov 18)
Earlier films mostly used eye-level A-to-B slides with a fixed look point. Plan every shot with `cine.py` instead:
- **Describe shots as data** (`subject`, `size`, `angle`, `bearing`, `move`, `frame`, `lens`, `fstop`) in the EDL, and
  place the camera per frame with `cine.place(cam, shot, u, t, where, scene)`. `where(name, t)` returns feet position and
  heading from the scene's own animation, so moving characters stay framed.
- **Run `cine.solve()` on every shot when the EDL is built** (never per frame). It finds trees, walls or other
  characters between the lens and the face, or near objects covering more than 5 % of the frame, and swings the angle.
  Read its notes: a swing of 45 degrees or more can turn a face to profile; restage instead.
- **Vary the grammar.** Sizes change two steps between cuts (WS → MCU, not MS → MLS) or the angle changes 30+ degrees,
  otherwise it's a jump cut (`check_rules`). Keep dialogue on one side of the 180-degree line (`dialogue()` coverage).
- **Meaning of angles.** Low and pushing in = power, a big moment (`hero`). High = small or defeated. Dutch 5–12 degrees
  = chaos or unease, never for calm talk. Dolly zoom = realisation, once per film at most. Arc = reveal depth, and it
  gives parallax that makes toy-scale sets read as real.
- **Composition.** Eyes on the upper third, the character on the left or right third looking *into* the empty side
  (look room); moving characters get lead room (`move: track` does it automatically).
- **Lenses.** Over-the-shoulder shots come from well behind the near character on a long lens (the solver keeps the
  speaker at MCU size); near head soft at the frame edge, about a quarter of the frame. Close-ups 65–90 mm f/1.8–2.0.
- **Focus.** `place()` focuses on the surface the lens sees (a ray cast), not the head centre: at f/1.8 the 20 cm
  difference is visibly soft. Use a rack focus (`focus: ["rack", a, b, u0, u1]`) to pass attention between characters.
- **Ease.** Moves default to smootherstep (no jolt at cut points). `settle` lands with a ~1 % overshoot, good for snap
  reactions. Keep the recorded handheld (`shakify`) on top at 0.3–0.5.
- Review: `cine_demo.jpg` shows each preset. Before a full render, render the animatic and look at start / middle / end of
  every shot.

## Learned from Blender Studio's production guides
- Light the **key shot** of a sequence first (usually the wide), then derive close-ups from it.
- Only four light types: key, key-soft, fill, rim. Keep one colour per type per sequence (`lightrig.MOODS`) so shots
  match. Keep light direction consistent across a scene; sketch it top-down for outdoor scenes.
- Eyes sell appeal: give every close-up a catch-light (`lightrig.eye_light`).
- Effects come after animation is final, and need at least rough lighting to judge. Prefer a procedural or card
  fake over a physics simulation when it gives more control.
- Effects that glow must also light the scene (sparks, fire): add a light with them.
- Parent switches cause motion-blur streaks; switch on constant keys and check subframes.

## Learned from the lab test (`demo_lab.jpg`)
- The toy characters sit well in a scanned field under an HDRI sky at 85 mm f/2. The HDRI alone already looks
  natural; the rig should only *shape* (default powers are deliberately low). An over-strong key flattens the face.
- A rim light does not read against a bright sky. Use it against dark backgrounds, or darken the background.
- Explosion card behind a character is convincing even out of focus. Pair it with a point light around 15 000 W at
  14 m; 60 000 W washed the field yellow.
- Poly Haven grass is real-world scale, which suits the characters (about 1.7 m tall) without rescaling.

## Learned from "Scripting for Artists" (Sybren Stüvel, Blender Studio)
Studied: the 11 free chapters (1, 6–15) from their subtitles. Not studied: chapters 2–5, 16 and the four tech
chapters (F-curves, 10,000 OBJ files, bone renaming, all angles), which are subscriber-only; `pipeline.py` covers
those topics with my own code.
- Use the `context` passed in, not `bpy.context`: an operator's context can differ (pinned tabs, overrides).
- `bpy.data.x.new(name)` may return a different name (`.001`). Keep the returned data-block; never re-look-up by name.
- Don't modify what you loop over: `for c in list(obj.users_collection)`.
- `try: scene.collection.children[name]` / `except KeyError:` create. Never a bare `except`.
- Link assets with `bpy.data.libraries.load(path, link=True)`; inside the `with`, `data_to.collections` is names,
  after it, real collections. Instance each with an empty (`instance_type='COLLECTION'`).
- Describe a set in a JSON file next to the blend (`//set.json`, resolve with `bpy.path.abspath`), keep code generic.
- Remember where imported data came from in a custom property, so it can be reloaded; copy `matrix_world` before
  deleting an object; remove a data-block only when `users == 0`.
- Prefer data calls over operators (set `obj.scale` instead of `bpy.ops.transform.resize`).
- Readability: guard clauses and early return, one job per function, real names (no `utils`/`misc`), `if items:`
  not `if len(items) != 0`, PEP 8, one statement per line. **My film scripts break this last rule** (semicolon
  chains in `scene.py`); new code follows it, as `pipeline.py` does.
- Operators: `bl_idname` `category.name`, class `CATEGORY_OT_name`, `bl_options {'REGISTER','UNDO'}` for the redo
  panel, `poll()` to limit context; modal operators return `RUNNING_MODAL` / `PASS_THROUGH`, timers via
  `wm.event_timer_add`. Useful if we ever build tools for a human at the keyboard; headless renders don't need them.
- Batch work: skip finished outputs so a run can resume; remove imported objects and purge orphans each item.

## Applying the course (measured)
- A library is not automatically faster: six separate appends from a 54 MB library took 2.7 s against 0.9 s for
  glTF import, because each call reopens the file. One `libraries.load` for all six took 0.5 s. Measure first.
- Run `preflight.check` before every render longer than a few minutes; it costs under a second.
- `casting_sheet.jpg` shows every character under the same light. Look at it when casting a film: `bome`, `mensa`,
  `pnut` and `useless` have unusual proportions that need their own camera framing.
- Start a new film from `assets.load_many` + `lightrig` + `preflight` instead of copying an old `scene.py`.

## Learned from "The Final" (in progress, see `commercial/final/HANDOFF.md`)
- Video on a card: Blender clamps the movie frame to the clip before applying `frame_offset`. To show clip frame k at
  scene frame f set `frame_start = f - k + 1`, `frame_offset = 0`, `use_auto_refresh = True`.
- Stock explosion cards need emission strength ~1.7 under AgX; 4+ washes to white. Sphere smoke over them hides them.
- Characters standing behind a tower's cannon are hidden from every low angle: stand them on top of it.
- Never put a camera in the lane of running characters, or inside a smoke plume; check with a run-through.
- Building on the clash stadium takes ~12 min per rebuild (2286 crowd instances); batch shot fixes per rebuild.
- `pgrep -f` uses extended regex: `a|b`, not `a\|b`.
- Draw broadcast graphics at 1080p in the finish, not in 3D; test them on run-through frames before the full render.

## Learned from "Deployed" (see `commercial/deployed/HANDOFF.md`)
- Build new sets from code (`deployed/sets.py`): the whole film rebuilds in 30 s, against 12 min for the stadium, so
  staging can be fixed many times. A per-shot contact sheet (`animatic.py`) finds most camera mistakes in one pass.
- Geometry-nodes scatter works in the surface object's local space: an object scale stretches every instance and thins
  the density. Give the surface a real-size mesh. Poly Haven grass clumps are 3-15 cm; scale 4-6.5 for toy characters.
- Appending the same collection twice in one `libraries.load` crashes Blender 4.2: `assets.load_many` now loads repeats
  in further passes.
- Close-ups: 35-50 mm at about 1.7 m. 70-90 mm at that distance shows one eye. Check that no other character stands
  between camera and subject, and that the camera is not inside a tower, a hull or another mesh (grey or black frame).
- A sky seen straight toward the sun is a blank white. Put the sun 30-40 degrees off the view axis and give camera rays
  a darker sky than lighting rays (`sets.world(camera_gain=0.45)`).
- A camera that follows an accelerating fall must be cut into short linear pieces, or the subject leaves the frame.
- Render cost here is light calculation, not scene setup: bounces made no difference; haze volume +15 s and motion blur
  +12 s a frame. Switch them on per shot. 67 % size with 6 samples and OIDN is clean for these characters.
- Objects created by different helpers can collide by name (`boom` tail boom vs `boom` explosion card): prefix effects.

- **Use the game's own assets and rules.** For a game film, download the real models/textures (`assets/arena/*.glb`,
  `assets/arenas/<id>/props/*.glb`, `layout.json`, ground/backdrop) and replay a match recorded from the game's own simulation
  (`deployed/sim/record.mjs`, Node, no browser). It makes the arena and the action recognisable to players. Check the rules
  first (hand of 4 / queue of 4, Copium cap 10, placement rules): a story that ignores them reads as wrong.
- Memory: Cycles memory grows with every subdivided mesh (~130 MB each here) and every duplicated texture. 100 characters
  without subdivision and with deduplicated textures render in about 3 GB; with both it exceeded 14 GB and was killed.
- Text between camera and subject: characters standing in a row block a front close-up of the row behind. Put the bench in a
  line along a wall and shoot it from the aisle.

## Learned from "The Memetrix" (see `commercial/memetrix/HANDOFF.md`)
- **Measure eye heights** on an orthographic height-grid render of the cast (`face.py` pattern in the handoff); guesses were
  20 cm off. Long-bodied characters need `cine.EYE_FWD`, big cartoon heads `cine.FRAME_SCALE` ~1.35, or close-ups crop faces.
- **Attach props to faces with the cast spread apart.** With every character at the origin, the face ray hit whoever stood in
  front and the sunglasses ended up a metre away.
- **Show/hide by scale keys must keep the object's own scale**: keying (1,1,1) blew a 16 cm card up to 1 m.
- **Atmosphere objects need `cine_ignore`**: the solver treated a haze box as a wall and swung shots for nothing.
- Card art from the game is `.webp` (`assets/cards/<id>.webp`); a missing texture renders plain white without an error.
- Over-the-shoulder past bulky characters (sloth, book, big hair) fills the lens: use clean singles for them.
- A soft fill beside the lens (`camfill`) and a rim light opposite it, placed per frame from the shot's subject, lift a
  dark set to a film look more than any other change.
- **Two scene-change (cut) keys at the same moment**: the "hold until now" key of the second overwrote the first, and Blender
  slid the character between sets for 7 s (he vanished from three shots). `Actor.finish` now takes the last key strictly
  earlier. Scan tracks for same-time cuts before rendering.
- Check the finished film at one frame every 2-4 s before calling it done; the animatic only samples start/middle/end.
- **Glue props to the skin, not to bones** (`glue()` in `memetrix/scene.py`: vertex parent to three skin vertices). On the
  game's cartoon rigs the face and paws drift off the head and hand bones during emotes (the shades slid onto Slerf's
  forehead), and some meshes (zcat, alon) have no hand weights at all, so a hand-bone prop floats. When setting a vertex
  parent, set `matrix_parent_inverse` from the three vertices' frame; assigning `matrix_world` alone lands it ~1 m off.
- **Fit glasses to the face's depth, not just its eye height.** A sloth's snout sticks out 10 cm past its eyes; a flat lens
  in front of the snout floats off the eye and the eye shows past it at three-quarter angles. Ray-cast columns under each
  lens and lay the lens along the cheek (wraparound). Check at 3/4 views, not only front-on.
- **No motion blur on a shot's first frame**: the shutter straddles the cut and smears the previous set's pose in. Cuts
  also switch clips hard (no 3-frame NLA blend from the old set's pose).
- **A slowed clip runs on**: 'hit' at 0.12x for bullet time lasted ~8 s and left the hero bent over in later shots. Play
  `idle` once the slow beat ends.
- **Fights need contact**: put the fighters at striking distance (here 0.95 m centre to centre), drive the defender's
  blocks and push with IK targets (empties on his lean pivot, IK influence keyed in an action on top of the NLA clips),
  and move the struck character with the blow. Two-shots pass `with=[partner]` so the solver does not call him a wall.
- Full 1080p, 12 samples, haze and motion blur cost ~4 min a frame on 4 cores (≈200 CPU-hours for 2 min). Measure each
  effect at the real render size before deciding (`NOHAZE`, `MB` switches in `render_edl.py`).

## Edit and story
- Write the script first, record narration, then cut shots to the measured line durations.
- Speed ramps: 0.3–0.5× on impacts only. One joke per shot. Hold the last beat longer than feels natural.
- Render an animatic (every 6th frame at 25 %) and review all shots before the full render.
- Characters outside their scene must be hidden by keyed scale (`vis()`), not just out of frame.

## Speed and reliability
- `scene.render.use_persistent_data = True` cuts per-frame overhead from ~12 s to ~4.6 s.
- 10 samples + OIDN at 1280×544 is enough for stylised scenes; upscale in the finish.
- Never run two heavy renders at once (out of memory). Long jobs follow the root `CLAUDE.md` rules.
- `bmesh` grids need UVs created by hand. Scale helpers must not read animated (hidden) scales.
- Check every finished film with contact sheets and a dark-frame scan before sending.

## Sound
- Narration must sit ~6 dB over music; duck music and effects under speech. Claude cannot hear: report levels and
  say the mix is unlistened.
- No cloning of real people's voices. Kokoro stock voices: `bm_george` (British narrator), `am_onyx` (deep US).

## Toolbox
See `README.md` in this folder: camera shake, Poly Haven loader, scatter, fire simulation.


## "Deployed" rework 3: play the real game first (lessons)

- Before filming a game, PLAY it (Playwright + Chromium works: guest accounts, a throwaway password kept out of git) and look at real
  frames. A film built only from source code reads as made by someone who never played: wrong HUD, too many units, tap vs drag.
- Portrait game footage inside a 16:9 film: render the portrait view as its own shot (`res` per shot), draw the HUD at the
  phone's native size, then fit it as a phone over a blurred, darkened copy of itself.
- Close-ups blocked by crew in front of the speaker: hide everybody else for that shot (solo / `keep`), not new camera angles.
- A tall cartoon fall (20 m) can take 1.0 s; physical 2 s made the jump look like it happened before the tap.
- A recorded plan must replay exactly: round positions BEFORE the search plays them, and allow one tick of tolerance.

## Deployed rework 4: lessons (timing, rigs, workers)
- A rig with no animation clip at a frame drops to its bind pose (T-pose). Animate past the last shot (END_A) and never cut a one-shot clip (attack, emote) short: its first frames are the T-pose wind-up. `Actor.tidy_items` plays moves in full and merges flicker.
- Pin each line to the shot that carries it (`say_now`, film time). Looking a cue up by animation time picks the wrong shot when ranges overlap.
- Close-up cameras need per-character eye heights (the egg's face sits low) and the position where the actor stands once the shot is under way (`seat`).
- Ramp shot: view the open ramp head-on from outside the door; a camera inside the row only shows backs.
- Frames must be filed by edit hash (`frames_jpg/<hash>/`); a worker on a stale checkout otherwise mixes old frames in (this produced a giant Sarge on the phone screen).
- Containers restart without warning. render_worker.sh pushes every 15 min and loops by itself; relaunching the same command resumes.
- Workers will not take a range from a peer session without being told by the user; ask the user to nudge them if they sit idle.
- Worker sessions refused at create time ("Too many tasks at once", org_container_limit) stay PENDING and start when they receive a message. A finished worker's container is not released the instant it is archived: a start message sent in the same second was refused again (r10, 21:13). Archive the finished worker first, then message the queued one; confirm with list_events kinds env_manager_log ("Environment runner started" vs "Too many tasks at once").

## Real-game study (Deployed rework 5)
- Headless Chromium runs the game at about 1 fps, so mouse drags take ~30 s each. Play over the game's own websocket instead:
  wrap `window.WebSocket` with `addInitScript`, send `{"t":"play","slot":i,"x":..,"z":..,"card":id,"n":k}` (n counts messages after hello). Script: `commercial/deployed/reference/play_real_match.js`.
- Snapshots are deltas: `add` (new unit: card, team), `d.unit` rows `[id, mask, values for the set bits]` (bit0 x, bit1 z, bit3 state, bit5 hp), `ev` (play, tower_down, phase, end).
- Real rules seen: overdose x2 at 120 s, a tie at 180 s goes to OVERTIME until a tower falls, Copium x3 at 240 s. The server bot rushes a passive player (HQ down in about 52 s).
- Three real matches played with a defence-first controller (lost 0-1 twice on time, once in overtime): units on the field averaged 3.4-4.0 (peak 8-14, six or more for 17-26 % of the time; overtime floods the field). The game's own sim with both sides playing like its Bot gives the same numbers (mean 3.7-4.5). The first Deployed match (button masher, never defends) averaged 5.6 with a peak of 13: too crowded.
- Film match: `sim/search4.mjs` finds sparse matches (both sides play like the game's bot), `sim/record4.mjs` records one into pack/match.json.

## Rocketbox avatars as a real person ("Zach", `commercial/zach/`)
- Load with `commercial/zach/people.py`. The FBX imports at 0.01 scale, so mesh space is centimetres (displace strengths,
  noise scales and offsets are in cm). **Never `transform_apply` the rig**: Cycles then renders the skinned mesh invisible.
- **Clear the FBX T-pose action** (`animation_data_clear` on the rig, meshes and shape keys). Otherwise the pose you set is
  overwritten at render time; the eye moved 30 cm between the viewport check and the render.
- The thighs are children of Bip01 Spine: rotate the spine before the legs. Bone tails don't point down the limbs, so aim
  limbs with child-head minus head (`zach.aim`).
- Particle hair on the scaled rig renders as rays to the origin. Shells and painted beards look like felt or a mask; the
  user called it "AI slop". **Facial hair must be real strands** (`zach._beard_hair`). Grow ~150k 4-point strands
  in the rest pose inside the trimmed outline, combed by region (moustache out and down, cheeks back to the jaw,
  chin forward and down, short at every edge). Store them as an edge mesh with the face's bone weights blended from
  the root triangle, deformed by an Armature modifier. A hair *Curves* object (`bpy.data.hair_curves`) then reads that
  mesh with Object Info (Relative) > Mesh to Curve > Set Curve Radius and shades it with Principled Hair (melanin 0.975).
  Gotchas: curves made by nodes on a *mesh* object become legacy Curve data and Cycles draws nothing; the curve radius
  is in world metres, not scaled by the object (0.000075 m root); root positions must use the shape-keyed face.
  Keep a dark painted underlayer under the hair so skin doesn't show through.
- A vertex group and a colour attribute can't share a name (`color_attributes.new` returns None). Vertex groups
  aren't readable from a shader.
- Per-vertex masks are too coarse on a game-res head (triangles around 1 cm at the jaw), so trimmed lines zigzag and
  bleed down the neck. Rasterise the mask per texel in the head's UV layout from rest positions instead
  (`zach._beard_weights`): you get crisp lines, and the mask follows the face through the rig and shape keys. Draw a groomed beard
  as one outline: nose base, moustache, cheek line, sideburn, plus a neckline just under the jaw and a lip cutout.
- Hats: a tight ellipsoid with a Shrinkwrap in `OUTSIDE` mode plus Smooth fits any skull. Measure the head first (this
  avatar: eyes at 1.686, top at 1.815, front-high). Build the bill's pitch into its vertices: rotating the bill object
  pivots it on the crown centre and drops it over the eyes. Stuck-on logos need their own shrinkwrap to the crown.
- Debug fit in the rest pose with orthographic side and front renders (`ortho_scale` 0.36). That beats guessing from
  posed close-ups.

## Zach film: building 11 sets from one EDL (`commercial/zach/film/`)
- One `.blend` per set holding only its shots on the global timeline (`build.py <set>`); `render_all.sh` renders
  them in order and skips frames whose PNG is newer than the set's `.blend`, so a rebuilt set re-renders by itself.
- **Bone-parented props: set the parent inverse yourself.** Assigning `matrix_world` after parenting to a bone put
  the glowing-eye spheres at the world origin. Bone parenting is relative to the bone's TAIL:
  `matrix_parent_inverse = (rig.matrix_world @ pb.matrix @ Translation((0, bone.length, 0))).inverted()`, then
  `matrix_basis = wanted_world` (`common.bone_parent`). Rocketbox eyes: the cornea is ~1.9 cm in front of the eye bone.
- **Lights are visible to the camera in 4.2** (an area light showed as a white bar): `visible_camera = False` on
  every light before saving.
- A plane on a +Y wall must be rotated (90, 0, 0) to face into the room; (90, 0, 180) shows its back, i.e. mirrored
  text ("X TAKEOVER" read backwards). Check every sign and screen in the animatic.
- Interiors lit with room panels + a per-shot light rig + a visible window blew out at the first try (-2 EV was still
  bright). Start interiors at world 0.1, panels ~60 W, rig power ~0.1 and judge from a 50 % / 8-sample still.
- Cost at 720x1280: 24 samples 45 s/frame, 12 samples + adaptive 0.05 + bounces 4/2/2 22 s/frame with no visible loss
  after OIDN. Real strand hair (150k beard strands) was only ~4 s of that.
- Low-angle CUs keep the eyes under a cap brim visible; at eye level with the head tipped down the brim hides them.
- Over-the-shoulder in a small room: the solver pushes the camera through the wall or into the near head; place
  those cameras by hand (`cam_at`) behind the shoulder. A phone-screen insert is more reliable as a 2D overlay in post.
- Fog-glow bloom (compositor, threshold 6) sells glowing eyes, but the emitter must stay small (strength ~9) or the
  bloom swallows the face.
- Splitting a render across worker sessions: commit everything a fresh machine can't regenerate cheaply (generated
  textures, fonts) and let `setup.sh SET...` fetch only the avatars and Poly Haven assets those sets name. Drop any
  asset whose download is broken locally, or a worker whose download works renders a different scene. File frames
  under a hash of the *render* inputs only (sets, common, EDL, textures): hashing every .py meant a post.py edit
  changed the version mid-render. Workers push JPEGs to their own branches; `collect.sh VERSION` pulls them with
  `git archive` so frames never land on the working branch.

## Zach film 2: 16 sets, 102 shots (`commercial/zach/film2/`)
- Loading the same Rocketbox avatar twice (a crowd plus a hero) names the second copy's materials `body.001`; the
  texture lookup then finds nothing and the person renders plain white. `people.setup_materials` strips the suffix.
  For crowds, `clone_person` a loaded actor rather than loading the avatar again.
- A big emissive sun disc in the sky lands dead centre in every shot that looks down the course. Show sky props only
  in the shot that needs them (`key_vis`) and place them for that camera.
- Flat blanket boxes over a reclined avatar: the shoes poke straight through. Add a raised "feet" box with a big bevel.
- A glowing ring light in the foreground of a reverse shot is a white blob: hide the emitter mesh for that shot
  (`key_vis`) and keep its area light.
- Sidewalk shots with an overtaking walker: put the camera on the side away from the walker's lane, or she walks
  through the lens. The solver's "blocked" fallback (bearing -45) can put the camera in her path.
- Chapter cards and counters (CHAPTER n, 1x..382x, 0..413 followers) are cheaper and sharper as post overlays than
  as 3D text; the font (Montserrat) has no U+25CF dot, so draw shapes instead of symbol glyphs.
- Worker jobs can split a big set into frame chunks: `render_worker.sh living:2/3` (PART=k/n in render_frames.py).
- Restyling reused sets for a sequel: keep the set modules and cameras, and change the look in one pass after the
  build (`film2/look.py`: recolour materials by name, scale keyed light energy rather than overwrite it, swap HDRIs
  and window images, recolour the `L_<shot>.*` rig lights per mood). Darker restyles leave close-up faces grey,
  because the far rig keys lose to the coloured rims. Add a small soft area light about 0.8 m from the face
  (`look.face_light`, 15-20 W). 40 W already burns the skin.
- A camera inside a transparent emissive volume (a god-ray cone) sees nothing but glow. Hide the volume for that shot.
  A close-up square-on to a bright tile wall is a white frame anyway: shoot props at 3/4 with depth behind them and
  key the room lights down for that shot.
- Solid emissive spheres don't read as fire; under AgX they render as one pink-white blob. Use tapered cones with an
  emission that fades with height and breaks up in moving 4D noise (`f2_history.flame_mat`), and put the point light
  above the flames.
- A "hide between shots" scale key (0 at f1+1) after a "settled" key (1.0) makes the bezier shrink the object through
  the whole shot. Add a hold key at f1 first.
- A sunset HDRI has its sun baked in: the sky alone lit faces pale and khaki (black cap read as olive) with every lamp
  off. Keep the sky as the camera sees it and cut only its light: `look.swap_hdri(..., light=0.3)` (Light Path
  "Is Camera Ray" mix on the background strength); the scene sun then does the warm key with real shadows.
- The Read tool can show a cached image for a path that was overwritten. Copy a rebuilt contact sheet to a new name
  before re-checking it.

### Mix levels: compare like with like (film 2, 2026-12-19)
- Narration RMS taken over the whole film (pauses included) against effects RMS taken only where effects play made
  them look equal (-24.5/-24.5) when the voice was really only ~2 dB above the hits. Measure narration while speaking.
- Fix used in `zach/film2/post2.py`: trim effects 3 dB and duck them a further 6 dB under speech (80 ms envelope of
  the voice). Result: narration ~8 dB over effects overall, ~10 dB over them under speech; hits in the comic pauses
  keep their punch.

## Zach film 3: new sets, gag kit (`commercial/zach/film3/`)

- Rocketbox child avatars use a `Bip02` skeleton. `people.load` renames it to `Bip01` (the vertex groups follow), so
  every pose helper works on kids.
- Measure a person's eye height (`a.measure()`) after seating them. A standing measure puts the camera a head too high.
- Parent head props (headsets, helmets, goggles) while the head is in a neutral pose. Parenting during a pitched pose
  bakes the tilt in, and the prop sits across the eyes.
- Never key a person's root scale to 0 (`key_vis`) before attaching props to its bones: the parent inverse becomes
  singular. Attach first, key visibility last.
- `zach.aim` needs the bone in `LIMB` (bone -> child). For thumbs, add `Finger0 -> Finger01` first.
- A body "shell" (bunny suit, camo) copied from the skinned meshes also covers the face. Drop the head- and
  face-weighted vertices from the copy (`f3kit._drop_head`) so the face shows through.
- Phone screens: choose the face of the mount that points at the eyes (dot product), and compute prop positions at
  the shot's frame (`frame_set`) when the actor moves between shots.
- cine `focus=('rack', a, b, u0, u1)` takes actor names, not distances. Use a number for a fixed distance.
- Poly Haven: fetch through `tools/polyhaven.py`. Plain urllib gets a 403 without its User-Agent.
- To put an HDRI sun where you want it, find the brightest pixel (u) and rotate the world by `270 - (u - 0.5) * 360`
  degrees to bring it to +Y (Generated -> Mapping -> Environment, as in `wireless/video/wkit.hdri`). Verified by
  render on 2026-12-22: the older `90 - ...` puts the sun at -Y. Check with a probe render (camera at the sun
  elevation, 4 azimuths, read the peak pixel) before trusting any formula. Then add a sun lamp at the same bearing.
- Bright white sets (clean room, factory, lounge) overexpose fast under AgX. Keep ceiling banks near 70 W per area
  light, floors at 0.25-0.35 albedo, and a darker rug or floor under top-down shots.
- Keep every machine at least 3 m from a dialogue booth. Robot arms beside the actors block every OTS and push-in.
- Pans: `cine` shots with `look_at` take `look_at1` and `pan=(u0, u1)` (and `pan_ease`). The camera swings from one
  point to the other inside that slice of the shot. Use it to follow a gag and land on the reaction: the screaming
  volunteer runs out, and the camera lands on Zach chilling with a soda.
- Captions (film 3, user note): keep them small (about 74 px at 1080 wide). Place them per shot in the quietest band at
  the top or bottom, measured on the rendered frames, never across the middle. Punch the key words in yellow.
- Blender 4.2 can segfault inside Embree while building the BVH (`rtcSetSharedGeometryBuffer` in the crash log). It
  happened once on the clean set and not on a rerun. Retry crashes (rc >= 128) instead of failing the job:
  `film3/render_worker.sh` retries up to 3 times.
- Gag props near the lens: a prop rolling across at the subject's height in an ECU passes right in front of the camera
  and fills the frame with blur (the n4 tumbleweed). Run gags below or behind the subject line and frame both.
- Glowing eyes do not survive tight close-ups. The bloom spreads over the eyes and cheeks into a white mask. Use the
  glow in MS or wider, or on a CU where the eyes are small in frame.
- Puffs live 14-26 frames after birth. End an emitter about 26 frames before the shot ends, or a late puff sits in
  the last frame as a solid white ball.
- A phone or screen plane that reads upside down: add `pi` to the Y Euler after the X tilt. That spins it about its own
  normal and leaves the facing alone.
- Set dressing in the way of one shot (a tent leg on the pan line): hide it with `key_vis` for that shot's frames only.
  Nobody notices a missing pole for 2 s.
- A new object's `matrix_world` is identity until `view_layer.update()`. Reading it right after creating the object
  gives (0, 0, 0): the n4 camera ended up on the floor. Compute the point from the values you placed it with.
- Text on a `C.plane(..., rot=(90, 0, R))`: R = 0 faces -Y, R = 180 faces +Y. The image shows from both sides, but from
  the back it reads mirrored. In film 3 the ROBO VAC sign was mirrored in every booth shot and got past the stills.
  Read every word on screen in the stills.

## "Dead Man Rollin'" music video: look and chair (`commercial/zach/rollin/`)

- **Clipping QA before any render.** `rollin/qa_clip.py`: `check(person_meshes, solid_meshes)` uses BVH `find_nearest`
  on every evaluated vertex of the person; a vertex is inside when `(v - hit)·normal < 0` deeper than 4 mm. Run it on
  the body *and* every clothing shell. The old Permobil chair with `pose_seated` was 4 cm into the body (backrest,
  base, hangers); the user had seen "his back sticking out of the wheelchair". Fix the furniture, not the person.
- **Fit furniture to the measured body** (`rollin/slabchair.py`): measure the dressed, posed person (seat top =
  lowest point under the thighs, backrest face = rearmost point per 4 cm height band, footplates under the shoe soles,
  base behind the calves), then build around it. Angle the calves forward (`aim(calf, (0, -0.48, -1))`) so the feet
  land on footplates instead of inside the base. Stop the cushion front before the thighs droop toward the knees.
  Result: `CLIP lookdev: clean`.
- **Draping props on cloth shells: ray_cast from outside, not find_nearest.** find_nearest from a point inside the
  torso lands on the inner wall of the shell, so the chain was built inside the tee. Cast from 30 cm outside along
  the outward direction, flip the hit normal to face out, then offset. For a flat pendant, cast at rim points and push
  it out by the deepest hit plus clearance, so the disc never bites into the cloth.
- **Rocketbox jaw:** positive rotation of `Bip01 MJaw` about world X opens the mouth (seated pose). There is no
  teeth mesh: grills are separate boxes parented to the head (upper) and `MJaw` (lower).
- **Fisheye (Hype Williams look):** `cam.data.type='PANO'`, `panorama_type='FISHEYE_EQUISOLID'`, `fisheye_lens=7`,
  `fisheye_fov=radians(170)`, `sensor_width=18`. Cycles only.
- **Jewelry that reads on camera:** iced = Voronoi pavé (diamond transmission IOR 2.42 + thin film, mixed with a
  bright white-metal back so stones read white, not dark glass) over polished gold. For a *gold* grill keep the
  stone factor ~0.3 and gold roughness 0.05, or it reads silver. A watch dial must be opaque (black lacquer + gold
  batons), or it looks like a glass dome. Pendant text at ~0.046 m on a 9 cm disc is readable in a medium close-up.
- **Candy paint:** Principled with Metallic 1, bright base, Coat 1 with a deep Coat Tint, Thin Film ~260 nm, and a
  fine Voronoi flake bump (object space). Neon: emission 18 for text read from 2 m in a dark set.
- **Necklaces hug the neck, not the collar.** An XXL tee's collar opens ~11 cm from the neck centre while the neck is
  ~7 cm, so a chain draped on the tee rides out to the shoulders (the user: "chain too wide"). Lay the back and sides
  on the skin at the neck base (radial cast against the body only), hang the front U straight down (cast from
  straight ahead at its x, never radially, or the shoulders pull it out), blend by sag, then push any point that lands
  inside the skin back out with `find_nearest`. 31 cm across became a 21 cm loop / narrow V under the beard.
- **Clipping false positives:** the nearest-face test flagged chain links that sat *outside* the body, next to an
  inward-facing fold of the Rocketbox shirt collar. `qa_clip` now confirms with ray parity (odd crossings in 2 of 3
  directions). Self-test: a sphere inside a box is still caught.
- **Post filter star glints need a jewelry mask.** Picking "small bright peaks" from the image alone puts rows of
  stars along chrome rods and on white cloth. Render an Object Index mask (`rollin/blingmask.py`, pass index 7 ->
  ID Mask -> File Output) and only glint inside it; keep them 45 px apart, max 6 per frame, and twinkle each over
  ~14 frames (phase from a 40 px screen cell) so they pop instead of flickering. Grade is `rollin/grade.py`.
- **Procedural car (`rollin/slabcar.py`):** loft cross-sections along the length (one profile function gives the
  body, and the same function places trim, seams and pinstripes on the surface), a separate greenhouse loft with a
  material per face band (glass / pillar / vinyl), wheel arches as EXACT booleans baked with
  `bpy.data.meshes.new_from_object(obj.evaluated_get(dg))`. Open the cabin top afterwards for interior shots, and mix
  the paint to a trim colour on `Geometry.Backfacing` so the inside of the shell reads as door panels.
- **Thin car glass:** Transmission 1 with IOR 1.0 (no refraction offset through a single surface) and the
  reflections from Coat (IOR 1.52). Tint through the base colour.
- **Neon under AgX goes white:** emission strength 20+ desaturates to pastel. Strength ~7 keeps pink and blue
  saturated; put it on a satin black backing (roughness 0.4), not gloss, or it mirrors every rim light.


### Rollin sets (2026-12-21)
- **New objects have a stale `matrix_world`:** right after `C.sphere(...)`/`C.box(...)` the matrix is identity until
  `view_layer.update()`. Passing `o.matrix_world.copy()` to `C.bone_parent` then puts the prop at the world origin
  (the Neuralink chip, earpieces, flip phone, flashlight and clipboard all vanished this way). Use
  `rvkit.on_bone(o, rig, bone)`, which updates first.
- **Decals on skin vs. hair and hats:** a ray cast snaps a prop onto `zach_mesh0`, but beard curves (not hit by
  ray casts) and the cap brim still hide it from the camera. Ray-cast only the skin mesh (loop past other hits), then
  check a close-up test render; the visible temple on this avatar is in front of the sideburn, ~2.4 cm below the eye
  bone, under the brim.
- **Small LEDs under AgX:** strength 40 reads as a white dot; strength ~4 with a saturated colour (0.03, 0.3, 1.0)
  reads blue. Keep the spill light tiny (0.05 W) or it blows out the skin around it.
- **Chair swing on a child empty:** the actor root stays still and the chair (with the rig) swings under it, so cine
  cameras that follow the root heading don't swing with every beat.
- **Cyclic scenery for driving shots:** keep the car at the origin and scroll a repeating tile (period = lamp
  spacing multiple) with a REPEAT_OFFSET Cycles modifier; every camera is then a tracking shot, and motion blur
  streaks the passing lamps.
- **Avatars:** only some Rocketbox folders have `Export/*.fbx` on this machine (Male_Adult_19 does not); check before
  casting.
- **Inserts focus on what they frame:** `cine.focus_distance` used the subject's eyes even for `look_at` inserts,
  so every hands/watch/screen insert was soft. Fixed in cine: with `look_at` (and no `focus`), focus is the distance
  to the look_at point (follows `look_at1` pans).
- **Parent-inverse for props made in posed space:** `posing()` zeroes `location` on the root and swing, but once
  the root is keyed (path animation) the depsgraph re-applies the F-curves on `view_layer.update()`, so the
  "posed" matrices are really the frame's animated ones. Neither `Matrix()` nor the swing's later inverse is safe:
  capture `sw.matrix_world.inverted()` inside the posing block, right where the props are measured, and use that
  (both guesses put the drink and battery 7 m away; inserts showed bare asphalt). Better still, build chair props
  before keying any path.
- **Car interiors need real proportions:** front seat cushion 0.34 m, floor 0.20 m, roof 1.44 m puts a seated
  Rocketbox adult's eyes at ~1.23 m. Closed body/roof shells can't use the parity inside test (everything in the
  cabin is "inside"); gate headroom with an upward ray from the cap top instead (`HEADROOM` line in rv_ride).
- **Light rigs on street sets:** a 900 W magenta kick plus haze turned the whole underpass purple and it read as a
  parking garage. Sodium (orange) leads; magenta/blue kicks at ~250 W are accents; keep the overpass back and high
  enough that sky and skyline show above it.
- **Hidden cabin lights still print shapes:** a 0.25 m area light behind the dash, aimed up at the face, lit a
  hard-edged patch on the headliner behind him that the rear seat camera saw (visible_camera off does not help: it
  is real illumination). Spread and visible_glossy did not fix it; a tight SPOT aimed level at the face did. Put
  strong face keys for one shot on a light keyed to that shot only. Debug by rendering the frame tiny with each
  light group hidden and measuring the patch (the trunk light I blamed first was innocent).
- **Review fresh sheets only:** I once reviewed split halves of a contact sheet left over from the previous build
  and "found" bugs that were already fixed. Check timestamps, and delete derived images when the source is rebuilt.
- **Overpass placement:** a freeway deck 11 m up the street filled the top of every wide shot looking up the
  street and read as a parking-garage ceiling. At 27-39 m the wide shots see sky over the street and the overpass
  reads as a bridge. The tiny neon-coloured window texture on the skyline looked like glitter walls; use
  `windows_hou.png` (3 m bays, warm and fluorescent offices, dark floors) at scale (1/24, 1/24, 1/48).
- **Mirror shots:** aim the mirror at the bisector of camera and subject, focus at camera-to-mirror plus
  mirror-to-subject, stop down (f/5.6), and key the subject's mirror side with a light hidden from camera AND
  glossy, keyed to that shot only. Unlit, the reflection is just street lamps.
- **Inserts on things that move:** hold the chair still (`_quiet`) during inserts of small props (a 5 cm battery
  screen); a 4-degree swang moved it out of a static insert frame.
- **Lock inserts (`spec['locked'] = True`):** handheld shake (shakify) on a camera 0.2-0.4 m from a prop moves
  the frame by centimetres, enough to lose a 5 cm battery screen or tip a mirror reflection over the subject's
  head. Aim reflective props from the camera's real position after `build_cameras`, not from the spec.
- **Flat-shade mirrors:** a mirror made from a smooth-shaded cylinder cap reflects like a convex dome (the cap's
  normals blend into the sides): the subject shrank to a speck among street lights. Set `use_smooth = False` on the
  glass. For a readable side-mirror shot, go over the shoulder on a long lens (110 mm, ~1.4 m to the mirror) with
  the mirror aimed at the bisector of camera and eye, focus = camera-mirror + mirror-eye.
- **Dark shots get a full-size look before render, not a thumbnail glance:** the back-seat two-shot (r2) passed
  review as a small sheet tile and went to render with the driver invisible: dark hair and top on an unlit
  (`nolights`) cabin, the camera 0.45 m behind the heads at 16 mm cutting both off at the frame edges. Caught only
  in the final cut. Fix: camera high under the roof at the rear-seat centre (14 mm, aim 0.9 m) so heads clear the headrests,
  two small SPOT rims keyed to that shot (from each door, ahead of the head) plus a 1.5 W fill from the back seat.
  For any shot with a dark-clothed or dark-haired figure, check mean luminance and look at the still at full size.
- **Camera aim is a constraint:** cine cameras aim through a constraint on a target, so a test that only rotates the
  camera object changes nothing. Test framing by changing the spec (`look_at`, `cam_at`) and rebuilding.

## "Wireless Drip" music video (`commercial/zach/wireless/video/`)
- Rocketbox rigs have their origin at the pelvis: `T(-rig.location) @ matrix_world @ v.co` is not floor-based. For
  rest-pose coordinates evaluate with `pose_position='REST'` and subtract the floor minimum (`drip.rest_pose`).
- Clothing as a shell copied from the body: subdivide inside the shell (cuts=2) before deleting faces, so hems follow
  the weight boundary smoothly instead of the body's coarse polygons; clear custom split normals and the
  sharp/crease attributes on the copy, then subsurf → displace (vertex group) → smooth → solidify.
- Camera placement steps every frame of every shot: heavy modifiers (subsurf/displace/solidify on clothes) make a
  1000-frame set take 50+ minutes. Turn their `show_viewport` off while building (`wkit.lighten`), back on before save.
- Animatic stills: take a shot's last frame from the next marker; contiguous shots otherwise merge into one range.
- Objects built from world-space bmesh have their origin at 0: aim cameras at the geometry centroid, not
  `matrix_world.translation`.
- HDRI sun placement: the Mapping Z rotation that puts a sun at plate u into +Y is `270 - (u - 0.5) * 360`
  degrees (verified by a probe render; the earlier `90 - ...` note was wrong and put every set's sun behind the lamps).
- Grade per shot, not per frame: measure p2/p50/p98 on three frames of the shot and map them toward the chapter
  target (75 %), with the curve slope capped (flat backdrops band when stretched). Reference targets measured on
  the user's references are in the treatment.
- Space sets: keep the sky black. A nebula over the whole sky reads as purple smoke; gather it in one tilted band
  (dot product of the view direction with an axis), break it with dust-lane noise, and keep stars in two layers
  (many faint, few bright, tinted blue-white to warm). For the Earth, a real public-domain NASA mosaic on the sphere
  with explicit `atan2/asin` UV math beats any procedural land; `earth_rotation()` in `set_orbit.py` puts a chosen
  lat/lon under the camera with north ahead.
- Two avatars in one scene get `.001` material names: look materials up by base name (`name.split('.')[0]`).
- Grass patches: a hard-edged blade-density boundary shows as a seam whenever the camera moves; scatter blades with a
  gaussian density falloff from the patch centre (`set_golf.py`) and the edge disappears into the base turf.
- No Workbench or EEVEE in these containers (no libEGL): previews and probes go through Cycles at low samples.
- Never run 3 Blenders at once on a 4-core/15 GB box: the third one triggered an out-of-memory kill. Two is the cap.
- Render farm limits (2026-12-22): the account runs about 10 cloud sessions at once; more starts are refused and
  archiving idle sessions does not free a slot. Speed comes from balance, not more workers: cut sets into chunks
  that nest (`PART=k/n`, so 3/3 = 7..9/9 and 16/24 = 31..32/48), measure each worker's real rate after an hour or
  two (one relic chunk ran 2.5x slower than the rest), and split the slowest worker's chunk and hand the pieces to
  whoever finishes first. Three rebalances took the 78 CPU-hour render from a projected 16 h to 9 h.
- Workers launch the whole queue as one command, so moving a queued job means "stop your task, relaunch with this
  list" (finished PNGs are skipped); jobs a worker has not launched yet can be changed by message alone.
- Grade while rendering: once a shot's frames are all in, `look.py --ids` it; per-shot stats are cached in
  stats.json, so the final pass only grades the last shots.
- Don't pipe a worker through `| tail`: the pipe's status (0) hides exit 3 and the relaunch never happens. Save
  `rc=$?` after the redirect and `exit $rc`.

## Lessons from "Meme Royale" (black and white, 88 small sets, 2026-12-24)

- **Subdivision: turn the limit surface off.** `sub.use_limit_surface = False; sub.quality = 1`. With the default, a 12k-face
  character cost 750 MB; a crowd of 13 took 10 GB and the kernel killed Blender. Off: 1.7 GB, 3x faster, no visible change.
- **Weld glTF meshes before subdividing** (`remove_doubles`), or every UV seam opens into a crack.
- **Motion blur + persistent data can segfault Embree** between frames (repeatable). Use `use_persistent_data = not motion_blur`.
- **One small scene per shot, built in memory** (`@shot(id, bar0, bar1)`): 1-3 s to build, no .blend files to ship, and
  a worker can take any frame range (`render_worker.sh 827-1311`).
- **Check first / middle / last frame of every shot.** Middle stills looked right while lights slid off a title, a subject
  walked out of the moon behind them, and a push-in lost the eyes.
- **Hang a far backdrop on the lens-to-subject line** (moon at `cam + (subject - cam) * k`) and track; the silhouette then
  stays inside it for the whole move.
- **Glass over a subject:** without caustics a glass block shadows what is inside. Set `visible_shadow = False` on the glass.
- **Shadow characters:** build a puppet from cylinders and balls in profile (camera-invisible) in front of a small hard spot. A
  borrowed 3D character never read as a silhouette.
- **Jewellery needs something to reflect.** In a black set, give facets a painted studio looked up by reflection vector.
- **Black and white frames for git:** 8-bit log luma (14 stops, dithered) JPEG plus a mask PNG is 30-100 kB and still gradeable.
- 8 samples + denoise + grain matched 16 samples at 1:1 in black and white, at half the time.
- **Fit props in the rest pose.** Chains fitted to a turned or leaning pose hung beside the body. Set
  `arm.data.pose_position = 'REST'`, fit round the neck bone, parent to Spine2, then switch back to `'POSE'`.
- **Look at real frames at full size in the first half hour of a render.** The chain bug was invisible on contact sheets
  and cost 39 re-rendered shots.
- **Check wardrobe across neighbouring shots** (v7, v7b, v8): the close-up in the middle had lost the chain.
- **Re-split by measured speed:** give a finished worker the tail of the slowest share. Grade and encode shot-aligned
  sections as their frames arrive, then join with `-c copy`; pad the audio (`apad`) or `-shortest` drops the last frame.
- **`finish.py` `TRIM`** changes exposure per shot after rendering, so dim shots never need a new render.
- **Check flashing by area, not by whole-frame average.** A flickering TV light strobed a face at 10 Hz while the average
  said 0 flashes. `memeroyale_song/video/flash_check.py small.npy 9x16` (160x90 grey frames) finds it; `finish.py` `deflicker()` fixes it.
- **Join sections picture-only, then add the song.** Sections with their own audio start the joined file ~21 ms late, and a
  re-encode then repeats frame 1, putting every cut one frame off the beat. Count decoded frames before sending.

## Lessons from the anime test (Pepe vs Giga Chad, 2026-12-26)

- **Anime timing is a count, not a frame rate.** Keep the file at 24 fps and hold drawings: threes for calm, twos for action, one frame for the
  strike, 6-12 frames for the hit. Never interpolate between poses. 684 frames needed only about 240 renders.
- **Run three clocks.** Characters on their X-sheet, effects on twos, camera shake on ones. Holding everything together looks like a slow computer.
- **Step the 3D camera with the drawing.** A smooth camera round held poses gives away the 3D.
- **Hand-pose anime fights.** Motion capture looked timid. Poses written as limb directions, with a stretched forearm (1.3-1.6x) and a
  big fist (1.5x), read at once. `memetrix3/posed.py` reviews them (qa.py's pop and slide checks do not apply to held drawings).
- **"Nearest face normal" lies about inside and outside on open cloth.** Confirm with ray parity (`posed.inside`), or a correct pose fails forever.
- **Impact frame:** 3 frames of black field, white wedges, the fighters reduced to two tones, then the hold with rings, sparks and debris.
- **Effects must not cover the reaction.** Keep sound lettering and bursts off the face that carries the joke.
- **Cel smoke:** big circles look like marshmallows. A core with 7-13 smaller lobes, one outline and lit caps reads as drawn.
- **Smoke at partial opacity over a character looks like glass.** Put it fully in front or fully behind.
- **Speed lines strobe.** Redrawn on twos at full contrast they put 26 % of the picture over the flash limit. Hold them for fours, soften them where
  they cover the whole frame, and never shake a black and white impact frame. `memeroyale_anime/check.py DIR -v` shows which frames swing.

## Lessons from Meme Royale episode 1 (119 anime shots, 2026-12-26)

- **One small class per shot, one registry.** Cast, camera keys, light and effects of a shot sit together; render, comp, sound and checks all read the
  same registry, so a re-cut moves everything.
- **Camera on ones, characters on twos.** Render each drawing once with a margin and move the plate between drawings (a homography through the subject's plane).
  This removed the choppy look without adding a single render.
- **Put giants by angle, not by size.** A 700 m Whale left the frame in 4 shots. Work out atan(height / distance) of the head first, then aim the lens there.
- **A light on a dark face must come from the front-low side.** `sun` is the direction light comes from: a candle held by a character facing north is sun 0, not 180.
- **2D beams need a head and no visible ends.** Aim them past the frame edge and cover the near end with a burst.
- **Homing candles (many-missile chase):** store each path relative to the hero after the miss, not to the place of the miss, or the swarm is left behind.
- **Look at the review pictures even when the numbers pass.** The uppercut had contact and no overlap, and the hero was waist-deep in the floor.
- **Blows with the far arm hide the fighter's face.** Mirror the pose so the striking arm is on the camera's side.
- **Write the score in the song's key and chord loop** (measure it from the stems: bass root per half bar), then stems and orchestra can overlap anywhere.
- **Measure every voice line against what is under it** and lift only the ones below +5 dB.
- **A rig's hand bone can end in mid-air.** The handshake "matched" by bone tips and showed a 30 cm gap. Measure wrists (`RightHand[0]`, target about
  .15-.20 m apart) and mark the joints on a real frame once.
- **Check title cards for faces.** Clips turn and lunge: hold the pose the card is about (`act_op.HOLD`), and view first, middle and last frame.
- **Aerial shots: no poles, signs, road or cars.** Ink outlines slivers of them between the roofs as stray dashes (`street(poles=False, road=False, ...)`).
- **Fast camera + bright clouds strobes.** The chase broke the flash limit 4x through white trails and cloud tops, not explosions. Lower the
  highlights of the background for that shot, use mid-tone trails, and drop trail points close to the lens.
- **Head shakes stay under 3 a second** for a big bright character: a tremble on twos is a strobe.
- **Oversized first frame of lettering:** clamp it to the frame AND cap its overshoot (about 1.2x), or it lands on the face.
- **Dry-run every shot's `cast()` and `cam()` in plain Python before a long render** (`preflight.py`): finds all name errors in seconds.


## Lessons from episode 1, second cut (fast fights and acted voices, 2026-12-27)

- **Speed is blows per second, not faster clips.** The first cut landed 6 punches in 2.3 s and read as slow. Now: a blow every 2-4 frames, both sides
  attacking, the fight travels, then one held breath of 6-10 frames before the heavy one (`act_x.flurry`).
- **Fast fights are written as tables of poses** (`poses.FAST`: 28 moves for four characters). One key pose per blow, bodies snap over between them.
- **Exact contact beats nudging.** Poses are rigid, so one ray cast per blow from the striking skin into the struck skin along the line of the fight gives
  the distance (`ep1_troll.settle`). 92 issues became 0-4 in one pass. It also reports `EARLY`: another body part gets there first, so change the pose.
- **What sells the speed:** ghosts of the last 3 drawings in one tint, a tilting camera that runs 1-2 frames behind, a small kick of the camera along every blow,
  drawn extra fists with arms in a barrage, whip blur on the 3 frames beside a cut, a small burst per blow (big ones break the flash limit and hide the fighters).
- **Floating fists look like icons.** A drawn fist needs an arm or a smear that leads back to the shoulder.
- **Re-cutting scored film:** keep the old score on the old bars and move it with a bar map (`cut.py`); insert whole multiples of the chord loop; write new bars only
  for the inserts. Sound cues hang on shots and move by themselves. Clips can change by one frame from rounding: `clips.py` checks the length.
- **Voices: describe the character and direct the line** (`vdesign.py`, Qwen3-TTS VoiceDesign, Apache-2.0, local CPU, about 1 minute for 6 lines alone and 4-8 with
  renders beside it). Take 3 or more, let whisper check the words, choose the set that sounds like one person (`vpick.py`). One-word lines are unstable: give them more words.
- **Fast fights strobe by nature.** 12 of the 21 new shots broke the flash limit (worst 50 % of the picture). First fix the drawing: arms of a barrage stay in lanes and
  pump over 8 frames, speed lines hold for fours, the fan hangs on the average place of the body. Then `eguard.py` softens only the highlights that still flicker.
  Never lift shadows to remove a flicker: it looks like fog.
- **Giant voices: shift the voice 4 semitones at most and add an octave-down layer under 420 Hz.** Pitched down 8 with a long echo, whisper heard "Sell" as "So" and
  "Again" as "Okay". Transcribe every treated line again, not only the raw takes.


## Lessons from episode 1, third cut (creative cameras, relay battles, sound; 2026-12-27)

User notes that rule it: no hi-hats under the episode, music and effects never fall away under speech, close and inventive fight cameras, teamwork that moves the camera,
more effects, no "heroes in a circle" shot (it reads as a superhero film), eyes must have life.

- **Every fight moment gets its own camera idea,** not one style repeated: fixed to the bat, the victim's eyes, under the hand, over a shoulder, a crash zoom, a round
  while time stands still. Engine: `Shot.CUTS` (several cameras in a shot) and `core.Mount(f)` (the camera is solved from the posed bodies).
- **Aim close-ups at the face, not at a joint.** Heads differ in shape, so a camera set from the head bone filmed chins and backs of heads. `ekit.EYEC` holds the point
  between the eyes of every character, `act_v3.ecu()` frames it.
- **Relay battles** (`act_brawl.Relay`): a target is thrown from hero to hero (ground, air, walls, roofs, wires) and the camera rides the target. Data only: who, when, where.
  Measure the angle between lens and nose at each blow (0 = in the face): over 80 degrees we are filming a back. Turn the hero, not the camera, to keep the best background.
- **Effects go behind the hero.** Paper, dust, cracks and fire in front of the one who did it hide the only thing worth seeing. Behind the bodies, plus a few pieces in front.
- **A glow has to know what stands in front of it.** Eyes drawn over the picture shone through a bat and through other people. `erender.py` casts a ray from the lens to each eye
  (`J['hid']`). **A weapon trail** is a curve through the drawings, only the outer part of the blade, behind the people, and only during the swing: a full strip in the wind-up is a card over a face.
- **Look at finished clips, not only stills:** a sheet of every fourth frame of every fight showed the trails and a grey wash that the stills had missed.
- **Nobody crosses the lens before the blow:** extras between camera and hero are pushed out to the side (`packer.clear`).
- **Tumbling targets make whole turns** between two hits, so they arrive upright and the contact stays the reviewed one.
- **Contacts of many fighters: review each blow once** (`memetrix3/review_relay.sh`, about 40 s for 17 fighters). It writes `reach.json`; choreography is built on it.
- **Never duck music more than about 3 dB under speech,** and put a soft bed end to end. Make room with a small dip at 0.9-4.2 kHz, and lift a buried shout by itself.
- **A song with drums under an orchestral score sounds like two radios.** Theme song in the opening and the credits only.
- **Clustered flat textures eat eyes.** Paint eyes back with their own colours and add the highlight by hand (`eyes3.py`).

## Cut-paper puppets (memeroyale_paper, 2026-12-28)

- Layer order is body < arms < head. The user saw at once that arms lay over faces. Look at every pose for sheets over a face: own arms, a neighbour's prop, somebody running past.
- Bake the paper grain into one image; noise nodes in every material made the render three times slower.
- Give every sheet its own tiny z offset (coplanar sheets make black specks) and keep puppets close to the layer behind them, or the shadows float.
- **Get script and three stills approved before animating a comedy.** Five minutes of "REJECTED" were rendered on an unapproved script and look, and both were turned down.
- Cut-out TV look, third try and the one the user steered to (`memeroyale_paper/brayden/look.py`): everything visibly cut from construction paper, rooms and lettering too. What does it: short straight snips instead of smooth curves, a light cut edge top left, a tight double shadow scaled to the size of the piece, strong fibre, walls and floor pieced together from sheets of slightly different colour, single glued letters, torn edges, tape. Still no lamp. Ask for a reference picture first.
- Render cut-outs like cut-outs (`memeroyale_paper/brayden/`): Blender draws every loose PART once (legs, body, each arm in 10 degree steps, head with one face) on a transparent film, and rooms once in large
  (`cutouts.py`); `stage.py` moves the parts with OpenCV matrices in linear light. Head moves, hops, leans and any camera move then cost nothing, and 88 s of film needed about 720 small pictures.
- Acting for that look, measured on the user's clip (`act.py`): new drawing every 2nd frame; the head shifts, tilts 2-6 degrees and nods with nearly every word and leans to one side per phrase; ONE arm talks, is out in
  two drawings, beats on the stressed words (up just before, down on the word) and drops between phrases; body leans on planted feet. Listeners do not move at all, only pupils, half a beat late. Upset = hops of 5 frames on
  the stressed words plus a quick left-right wiggle. After the big line: 1.5-2.5 s of nothing, one blink. Write the acting into the text (`<R emo=mad>we had *three players`) on Whisper word times.
- Everybody needs three cut-outs: front, side, back. Side for walking across, back for walking away, for over-the-shoulder shots and for people watching a screen. Mirror the shapes, not the picture, or the light flips.
- In singles hide the neighbours; a half face at the edge of the frame looks like a mistake. Sound mixes with long pauses: one gain and a limiter, dynamic loudnorm pumps the pauses up.
- Blender writes tile files for pictures over 2048 px to /tmp; with a full disk it dies there: `cycles.use_auto_tile = False`.
- For the flat TV cut-out look use `memeroyale_paper/rejected/cut.py`, not a lamp and thick sheets: emission only, one hard shadow card a sheet, 6 samples, no denoiser: 2 s a drawing instead of 15.
- (Anime-like popping was the first idea; the measured rules above replaced it.) Eyes look at whoever talks, the head turns first, a blink comes just before a line, a joke gets a dead still frame. Notes to give yourself: "too floaty", "too digital".
- A z offset per sheet that grows with the sheet count (1e-4 x N) overtakes small hand-set offsets after a few thousand sheets: give props held in front of a puppet a full unit, and never scale a puppet's z.
- Arms need elbows (the user noticed at once). `brayden/limb.py`: upper arm, forearm and hand are three cut-outs on two pins, six hand shapes (mitt, flat, open, fist, point, thumb), the thumb flips when the forearm passes 40 degrees. Read off South Park clips frame by frame: at rest the arm hangs slightly bent; a talker takes ONE new hand pose per phrase (there in two drawings, then held), beats from the elbow on the stressed word with the wrist arriving late, often holds a hand in front of the chest, and drops the hands between phrases. `act.gesture()` does that for every line by mood and leaves alone what a scene orders by hand.
- Blender objects already have a `pose` attribute: test for your own class, not with hasattr.
- Mouths driven by loudness alone stay open through a whole line. Close them a step on every dip and on a third equal drawing (`flap()`).
- **"Needs a lot more details" (the user on a clean cut-out set) means this list,** read off the show's own frames: walls calm and muted, detail in the props. Indoors: sockets, switches, vents, sprinklers, exit sign, camera, clipboards, taped notes,
  a cork board, full shelves, drawers with handles, cables, a bin and what missed it, cracks and stains. Outdoors: three depths (hedge or car in front, people and furniture, then trees, hills, birds, wires), somebody in the windows. On people: finger lines,
  cuffs, seams, pockets, buttons, belt, hems, elbow creases, ears, single hairs; creases are dark strokes that thin out at both ends (`clutter.crease`). A patient gets a hose, a drip, creases in the pillow.
- Crowds: 19 different people (an odd count, so a step of 3 never repeats early), shoulder to shoulder, other hair on every head, signs on sticks behind, cardboard held at the chest in front. Nothing over a face.
- Extras in a set plate stand still for the whole shot: draw them standing, not in mid-step.
- 16 GB machine: Qwen TTS grows to 9 GB with batches of 8. Batches of 4 and `MALLOC_ARENA_MAX=2`, two single-thread Blenders beside it; more and the kernel kills one of them without a word.
- **Vocal range (the user noticed every line sat at one level).** Two causes: a clone copies the energy of its reference, and a loudness normaliser per line irons the rest flat. Fix (`memeroyale_paper/brayden/mood.py`, `voice.py`): one reference per mood from VoiceDesign ("SCREAMING at the
  top of his lungs, voice cracking"), clone with that recording's codes but the calm recording's speaker embedding, a dB value per line after the normaliser (-5 whisper to +8 scream). A clean model scream still sounds polite: add a 55-95 Hz flutter and hiss where it is loud, soft clipping,
  +5 dB at 2.7 kHz, a short wall echo, and hold the last vowel with rubberband. Never spell a stretched word ("NOOOOT" is read "newt"); write NOT!! and stretch the sound. A scream needs a flat line and a silent stare in front of it.
- Qwen TTS in bfloat16 on an AMX CPU: half the memory, same speed or better.
- Someone on the other end of a phone call shares the scene's cast list, so a wide shot of the room shows them standing in it. Give every shot without `only=` a `hide=` for people who are elsewhere, and look at the wides that come after a call (nurse in the Solana office, found on the contact sheet of the finished scene).

## Cut-paper comedy: talk, stand still, let the room show (Save Brayden, 2026-12-29)
The user turned down a full episode for sound and animation. What measuring against real clips of the genre taught (numbers in `memeroyale_paper/HANDOFF.md`):
- **More movement is not more life.** Aim for a picture that is completely still in 50-60 % of the frames; a phrase gets one head position and at most one hand. Listeners do not move.
- **Screams are rationed**: count them for the whole episode before recording. Pick takes at the speaker's own pitch; a line four semitones up sounds like shouting even when it is quiet.
- **Pace**: 160-175 words a minute with real beats (0.9-1.3 s) only where a face reacts. 110-130 drags, 200 swallows the jokes.
- Whole people in front of a wall, not heads on a floor; hold the shot over several lines.
- Send one finished scene for approval before building nine.
- **Heads belong in front of the wall, not the floor.** Move people up to the wall line and crop the camera to chest height above their feet; a row of heads on floor tiles reads as "looking down at toys" (approved scene: feet at y -1.75, camera centre 1.4 above).
- **Look at a scene at low size before drawing it properly.** A size factor on every part (`LOW=.3`) shows every shot of a 100 s scene in minutes; staging mistakes (a lamp over a mouth, a man cut in half at the edge) are all visible at that size.
- **Mouths come from the sounds, not the loudness** (`memeroyale_paper/brayden/lips.py`): espeak phonemes + wav2vec2 forced alignment (22 s for a 100 s scene), one mouth drawing every 2 frames, a frame early. M B P press, F V bite, O W round, EE teeth. Check with a strip: every drawing of a line with its sound written above it. Never freeze a talker's mouth as a gag: it reads as a bug.
- **A painted set has a floor plan too** (the user: "The characters are standing on top chairs"). In a flat set whoever's feet are higher in the picture than the feet of a chair at the same place stands ON it. Furniture on the wall sheet ends above the line people walk on; nearer things are their own layer in front; a chair in the scene is for sitting on. `memeroyale_paper/brayden/ground.py` checks every scene against the plan of its set.
- **No scene without a bed.** Music at about -12 dB between the lines (steady, never ducked) plus the sounds the place makes by itself; holes only where a joke needs one, and written down (`beds.py`: `hush`). Measure the loudness between the lines per scene, holes show up at once.
- **Check a voice's age with a model, not by its description**: the "elderly" grandmother measured about 35. An aged reference plus treatment of the finished line (tremor, breath, thinner, slower; `old.py`) moved it to 60 and more.
- **Torch beside Blender: leave Blender's core free.** 4 threads on 4 cores with one Blender running took 180 s for four lines, 3 threads 25 s (every thread waits for the slowest one).
- **Count the drawn parts before putting a long render together** and draw the longest scene first: one part with an error silently stopped 276 others, and it only showed an hour later. Put scenes together one at a time (each keeps gigabytes of pictures in memory).
- **A cloned voice can start its line with the end of its reference sentence** (Grandma's takes all began with "It was a good horse."). Always compare what a speech recogniser hears with the script before using a take, and trim at the word times.
- **Why generated voices sounded "AI" to the user, and the cure (Save Brayden, 2026-12-31).** (1) Pauses made by inserting zeros: dead air in mid-line is heard as a glitch. Make a hole longer or shorter only at a comma or full stop,
  in its own quiet middle, with its own noise, at most 0.5 s (`clock.py flow`, checked by `pauses.py`). (2) ffmpeg `loudnorm` in one pass rides the gain by up to 10 dB inside a short line: measure, then apply ONE gain. (3) An `aecho` with
  11-23 ms copies is a comb filter: hollow, robotic; put everybody in one faint diffuse room instead (`mix.py`). (4) A low-pass against engine hiss made one voice 10 dB duller than the others. (5) Sentence-by-sentence synthesis glued together.
- **Keep an accent, lose the machine.** Let the cloning model hear the accented reading of the SAME line as its reference, then say it again (`respeak.py`); a general reference loses the accent on long lines. `accent.py` (how far Whisper's language
  guess leans to Indian languages) ranks takes; American lines read 0.00.
- **Memory:** crowd plates need 3.4 GB per Blender. Never beside a voice model; at most two of them at a time.
- **Soft outlines overshoot.** `smooth()` through only four corners bulges past them: side-view trousers hung below the floor and hid the shoes. Put two extra points near each corner of a hem, and zoom into the feet of every side and back view, not only the faces.
- **A phrase said twice must be two performances.** A speech engine says "You guys! You guys!" or "three players ... three players" the same way both times, and viewers call it AI slop at once. Do not hope for a lucky take:
  give the second one other words around it (a build-up: "I am proud to say, we have... three players!"), or record the two halves as separate clips with different punctuation ("Hey! Guys?" / "You guys! I fixed it!") and join them with a real pause.
  `memeroyale_paper/brayden/twins.py` finds repeats in all lines and says how alike they sound (1 = copy; keep below about .3).
- **The prop a joke is about must be seen in the shot of the joke.** Between people standing shoulder to shoulder a hand prop disappears behind the neighbour's sleeve: hold it in front of the owner's own chest, in a colour that differs from the owner. Check with a still at the punchline, not only at the start of the shot.
- **"I can't hear her" can mean "there are no consonants", not "too quiet".** Measure the share of a voice's power at 1-4 kHz (clear voices: -3 to -8 dB; an unintelligible one had -20) and let Whisper read the line back through a phone filter (450 Hz-7 kHz) inside the finished mix. Loudness meters show nothing.
- **Do not make a voice old by lowering or dulling it.** Old and funny = high, nasal, bright, shaky, big melody. Design that voice, then add only a small shake (`memeroyale_paper/brayden/old.py quaver`: time-axis wobble, no vocoder). When a user sends a clip as a guide, measure its qualities (median pitch, range, tremor, band shares) and match those with an original voice.
- **A person in front of a painted crowd must be bigger than the front row**, feet or waist below theirs; the same size or smaller reads as standing in front of a screen.
- **After a character's concept changes, search his drawing switches** (`jaw=1` from the puppet version stayed on Ternus' face for two versions).
- **A massage, a handshake, a hug: work out the reach first.** An arm is shoulder, elbow and wrist on their pins with fixed lengths (`memeroyale_paper/brayden/scene5.py reach`). If the hand does not get there, change the staging (other target, stand closer), never stretch the arm or hide a gap behind a head.
- **Things and people get smaller with distance, the same thing too**: a hat on the back counter is smaller than the hat on a head in front, and whoever walks there shrinks on the way (feet higher in the picture = smaller).
- **Nothing changes in a cut that the viewer did not see or guess**: a hat that comes off must be put back on in the picture; whoever was in the room stays in the next wide shot or walks out.
- **A name imported inside one branch of a function is local to the whole function** (`from look import joint` under `if` broke every other prop): import at the top.
- **Know where every room's floor begins and check every pair of feet against it** (`memeroyale_paper/brayden/ground.py FLOOR`): feet above the line where wall meets floor float, however right the furniture is. Size by distance comes from one horizon per room: k = k0 * (h - y) / (h - y0) (playground: h 2.05, k0 .80 at y0 -1.80). Nobody is exempt from the check because he stands behind something. Counters and shelves reach the floor too.

## Lessons from "Into Imagine" (painted comic look, photoreal push-in)
- **Static photoreal set, moving camera**: render a clean key picture every 12-24 frames and a one-sample depth picture every 4th frame, then re-project
  (`memeroyale_comic/roomwarp.py`). Nine keys replace 217 frames. Depths in between are looked up along the rays of the neighbours (1 % of pixels off).
- **A lit screen in a dark room**: two strengths, one for the room's light and a far lower one for the lens (Light Path, Is Camera Ray), or it burns out. Put the real picture in afterwards by homography.
- **Painter's input in one sample**: three suns in pure red, green and blue (key, rim, fill) + flat colour, smoothed normals, ids and depth as AOVs. The look is then decided in 2D, without rendering again.
- **Line Art as data**: read the evaluated Grease Pencil strokes, project them, draw them yourself. Keep the modifier off except while reading: it re-runs on every bone you set and can crash Blender.
- Joining thousands of strokes must use a grid of end points (the plain way took minutes), and only strokes that touch a figure deserve the slow brush.
- **One motion library on any rig** with the same bone names: copy each bone's world turn against the T-pose. Measure the clip's walking speed at the standing foot.
- Web games pack models with meshopt and KTX2: `memeroyale_comic/web/unpack.mjs` opens them.
- Memory, not CPU, kills parallel Blenders here (`dmesg | grep -i killed`): add up their peaks before starting one more. Cap scanned textures (`texture_limit_render`).
- Persistent data on for a camera-only move, off when a long run keeps growing.

### More from Into Imagine (battlefield)
- **One sample, several suns:** Cycles follows only one light per sample, so three coloured suns arrive as a red/green/blue dither. Blur the raw light a little and divide by the cosine (`develop.sunlit`): clean light and shadow for free.
- **Lines that pass the lens** end millions of pixels away: cut them (`ink.inframe`), or the pen draws black bars over faces and eats 4 GB.
- **Speed shots:** smear the world without the figure, put the figure back sharp (`post.run`, `held`). Spin a falling figure round the hips, not the feet.
- **Impact bursts:** one frame in front at the knuckles, then they open behind the fighters. Never over a face.
- **Extras stay extras between cuts:** if an army is behind him in one shot, it is there in the next, or we see it leave.
- **Memory:** all commands share 14 GB and `/dev/shm` counts. `free` does not show it.
- Figures pop from a painted world when only they stay sharp: less brush on ids < 20, clean ink, eye whites never in shadow. Leave the world as it is.
- A change of drawing style reads best as 4 frames (a blow) or about 15 (entering a place), never a whole shot, and the figures keep their colours through it.
- Line Art draws objects that are `hide_render` too, in every collection. Set `lineart.usage = 'EXCLUDE'` while they are hidden, or stray outlines hang in the air.
- Put nobody of the crowd between the lens and the hero: keep a free lane in the middle for shots over shoulders.
- A camera that runs ahead of a hero into a portal must stop before it. He then leaps over the lens, which is the better picture anyway.
- A draft helper must delete the old picture before it starts and print refusals. Otherwise a failed draft looks like a fix that did nothing.
- **A low pose is measured onto the floor, not guessed** (Into Imagine, `adv.grounded`): dropping the hips by hand sank Pepe to the belt. Pose once, take the lowest vertex of the evaluated meshes, lift by the difference. Slides read best on two feet; a run frame used as a slide looks like hopping on one leg.
- **Walk the camera's own lane.** In a travelling side shot the lens runs 40+ frames down a lane; any walker placed there goes through it near the end. Check the LAST ten frames of every travelling shot, not only the middle (also for set pieces between lens and subject: a press head cut a man's head off for ten frames).
- **Light follows the camera side**: one key for three camera angles left the face black in the side view. Key compass per angle.

### More from Into Imagine: move them, don't slide them (2027-01-01)
The user rejected a whole finished film for its animation. Every still had been checked; nobody had looked at motion.
- **Judge motion from strips of consecutive frames** (`memeroyale_comic/prev.sh`, every 3rd frame, small, no ink, 35 s a shot) plus numbers, never from single stills.
- **Never animate by sliding one held pose.** Use real clips (UAL1/UAL2 move any mixamo-named rig), blend them over 4-7 frames, drive the gait by the ground covered, lock the standing foot with leg IK (`motion.py`).
- **Arms hang as the clip says, not as the rig's T-pose says**: correct by bone direction, and keep the upper arm off a round belly.
- **IK that starts at a small weight must be solved fully and then mixed in**; solving "a little" makes the elbow jump. Anything switched by a threshold (shoulder goes along) must fade in. After moving the shoulder, recompute ALL joints below it.
- **Something that hangs goes where its grip is**: pose the arm first, then move the whole body so the hand is on the rope.
- **Pop test**: third difference of each limb against the hips. Against the world every landing looks like a fault.
- **Effects are fired by contacts**: dust from the reported steps, a burst from the fist on the frame it closes, a light pinned over the palm, ghosts along the path really taken across the picture.
- **A style change needs a visible cause and opens at it.** Paint running out of a footprint reads at once; a full-screen flip reads as a glitch.
- Smooth on ones when the camera moves on ones: characters on twos under a gliding camera judder.
- A sky made of flat cards shows its edges as soon as a camera turns: use one closed ring.
- A burst that belongs to a hand follows the hand for its whole life; fixed in the air it is left behind after three frames.
- The camera follows a smoothed track of the hero (Gaussian over about 9 frames), never his raw hips: following them raw snaps the horizon at every take-off and hides the swing.
- Never wipe a whole picture from one style to another, and never put a smear or wash on one shot and not on its neighbour: the user saw both at once ("really obvious", "made it look ai generated"). Measure sharpness and saturation across every cut inside one place; they must match.
- When somebody starts to run, do not cut: run the landing and the chase as one take and let the camera be pulled along (soft maximum of "stands" and "follows"). Two halves of one take can still be rendered separately from the same builder with a frame offset.


## Living-comic film, second animation pass (2027-01-01)
- Camera beside the action, not behind it: throwing, pulling and planting only read in profile or from the front quarter. Every shot that started "from behind his hat" had to be re-shot from the side.
- Keep the strip between lens and actor empty by rule (grass, cubes, guests): a prop that is harmless from one camera covers a face from the next.
- A light that "goes to a lamp" must be checked in the picture: world position = object origin + local position. Ours flew twelve metres past the lamp for a whole version and nobody noticed on stills.
- Extreme head tilts under a brimmed hat read as a hood. Cap the look-up weight at about .5 and let the eyes and the spine do the rest.
- Sounds come from contacts: print every planted foot (`steps.sh`), never loop footsteps.
- One preview at a time beside a render. Two previews killed it.
- Never `cat >` a script name without looking whether the file exists: a working queue script was overwritten (recovered from git).

### Third pass: games people can read (2027-01-01, after the user's list of errors)
- **Measure which way every downloaded model really faces** before its first use (render it from above with an arrow along its heading) and keep the answer in ONE table (`guests.YAW`). Guessing per shot gave a hen and cars that travelled sideways.
- A vehicle drives when four things happen together: wheels are cut loose and turn with the ground covered, the front pair steers, the body leans out of the bend, and the tail slides with smoke. Parent every wheel to the same root as the body.
- Contact (a tackle, a push, a handshake) must lie on one line between the two bodies: put them chest to back first, then choose the camera. A camera along that line hides a miss AND a hit: stand to the side.
- Nobody waits in a pose. Every extra gets three beats per shot (arrive, react, answer) in its own phase; idle clips only as the layer under them.
- Sword work: write strokes as hand place + blade direction, make both blades meet at one point on one frame, and hold that frame one or two pictures. It goes through `memetrix3/review.py` like every fight (`fights/imagine_blades.py`).
- Acrobatics need at least a beat and a half per jump and a camera close and AHEAD of the jumper. A rider on his back hides his face in every jump seen from behind: choose the trick that turns him round there.
- Check six big stills before queueing (`H=640 prev.sh`): a strip of tiny pictures does not show that something covers a face.

### Loose pieces and props in hands (Into Imagine, 2027-01-01)
- Burst pieces that fly at the lens grow into blank plates, and orbiting lights cross faces. `film.tidy(f)` runs after every camera is set: no piece wider than 5% of the picture, none in front of a head. `TIDY=1 film.py -- SHOT ...` lists the affected pictures without rendering; `patch.py SHOT a-b` redoes only those.
- A prop that is glued to the chest reads as "not held" the moment hands move. Detach it, compute its pose from the character's own joints (`reach` entry with `body=`), and let BOTH hands reach for it (`games2.Gun`: aim, carry, joy). Fire comes out of the muzzle, never out of a hand.
- Check finished clips at full size at least once per scene: thumbnails hid both faults.

### Animals and cars (Into Imagine, 2027-01-02)
- A walk clip played fast is not a run. `games4.Gallop` builds one from rotations: fore and hind legs in opposite phase, each pair 9% apart, legs fold only on the way forward, neck and tail against the body, body height measured
  from the mesh so the lowest paw is on the ground; for a leap hold one stretched cycle over the whole flight.
- Check which bone moves what before posing an auto-rigged model: the jaguar's `Head_0` is its tail and its `0_` legs are the hind ones. Draw 12 phases from the side first.
- A car that turns right round in a race reads as a mistake. Let it fishtail (under 25 degrees) and catch it.
- A swing trail in the weapon's own colour reads as a bent weapon: nearly white, thin, short.
- End poses with a raised weapon: out to its own side, never between face and lens.
- Contact is judged in the picture, not by the reach numbers: two palms at the same point can still show a gap when a model's hand is short (Pepe's sits close to the wrist). Aim each hand 3 to 6 cm past the meeting point.
- Look at what stands behind a chin or hat: a fork tip there became a beard. Move the far thing a little.
- A foot check does not see a robe or knees under the floor. Short legs: keep extra crouch under 7 cm and look at the last pictures of every landing zoomed in.
- Loose things flying about: test their path against the line from lens to face as well as against the lens (`battle.rising(face=)`).
- /dev/shm does not survive a VM restart. Finished shots go to the real disk the moment they are done (lower CRF or delete old rejects to make room), never as links into memory; done marks too. 2027-01-02 cost six hours of rendering.
- A title that pops in starts bigger than it ends: check its FIRST frame against the picture edge, not only the settled one (Into Imagine's closing title lost its top edge for four frames).

### Arms, chests and glass doors (Into Imagine, 2027-01-02)
- Know which side is which before typing a hand target: with the motion layer's heading 0 he looks along +y and his RIGHT hand is at world +x. Two swapped numbers sent both arms through his chest, and nobody saw it on a contact sheet; the user did.
- Test it with numbers: forearm and hand against an ellipse for the chest AND an ellipsoid for the head, every frame, every shot. First prove that the test catches the known bad shot, then look at the pictures of whatever it flags (bent backs and hidden arms are false alarms).
- A short-armed character cannot finish a swing over the far shoulder: the arm takes the way through the head. End in front of the chest, staff level, below the chin: that also keeps the face free.
- Walking into glass is funny from BEHIND the glass: camera inside, eyes shut and smiling, flat (scale along the glass normal) for six frames, hands splayed, rings run over the pane from the point of touch, then he drops out of the picture and the empty frame holds before the hat comes up.
- Inserting time in a finished film: shift the score's bar function after the cut instead of editing every later number.
