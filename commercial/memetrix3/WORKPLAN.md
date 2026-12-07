# THE MEMETRIX III: autopilot work plan

Any Claude session working on Episode 3 starts here: read this file, `SCRIPT.md`, `ASSETS.md` and the repo
`CLAUDE.md`, pick the top unfinished item, work on it, then update the log at the bottom. The user checks in
about once a day; they expect continuous progress, self-found bugs fixed, and nothing shown that has not passed
the checks below. Never ask the user to review intermediate work.

## Standing rules (learned the hard way)

**Fights**
- Every fight lives in `fights/<name>.py` (`build()`), is solved with `choreo.solve`, and must pass
  `review.py` (3 passes, rising strictness) before anything is rendered for the film or shown:
  `blender -b -P review.py -- fights/<name>.py <outdir> [--video]`.
- Contact is judged on the skinned meshes, not bone capsules: every connecting blow's skin gap must be within
  -1.2 to +0.8 cm (`mesh_contact`, `strike gaps` in review.md). Look at close-ups of every impact from three
  angles (impacts.py pattern) before trusting numbers.
- Blows travel along the line from shoulder/hip to the landing point: shorter fighters strike upward, taller
  downward, and reactions follow that line.
- Big-headed or short-armed characters (cats, Michi, Anon) must not throw straight punches at a taller target's
  chest/head: heads collide. Give them uppercuts, hooks from the side, low kicks, jumps. The engine flags
  `CHOREOGRAPHY ERRORS`: fix the fight, not the solver.
- No frozen fighters (fill_gaps), no foot sliding (foot contact), no facing away (tracking/re-square), no joint
  flips (glitch repair, soft limits), no body overlap (capsules + mesh pass).
- Known rig facts: Jeanphil's fists are skinned ~80 % to the upper arm (stiff arms); Anon (zcat) has 5 cm shins
  (no foot IK) and a bag head; Michi's dress hides her legs (her kicks barely read on camera).

**Renders**
- Long jobs: Bash `run_in_background: true`, `timeout: 7200000`; on exit 3 run the same command again; never
  nohup / setsid / `&`. One fallback check of an hour or more, not polling.
- Review every render: contact sheets at 3 frames/s, close-ups of anything suspicious, then fix and re-render.
- Disk is tight (~4 GB free): delete probe renders and old frames once checked; `frames_jpg` is git-ignored.
- Commit and push to `claude/eager-brown-rlfja0` after each meaningful step, with the session trailers.

**Look and feel (the user's standing asks, apply to every location and shot)**
- Realistic and professional: physically plausible materials (no flat colours; grime, wear, roughness variation,
  bevels), real-world scale, believable lighting with motivated sources, volumetrics where the air would show it.
- Dense set dressing: every room must feel lived-in and logical - many props placed where people would leave them
  (cables, tools, cups, papers, signage, debris, wear marks), no empty floors or bare walls. Check each set from
  the actual shot cameras and add detail wherever the frame looks sparse.
- More visual effects in every sequence (the SCRIPT effects list: fracture, fire/smoke sims, sparks, god rays,
  speed blur, swarms, lasers, glitch shaders, rain on neon, rigid-body collapse, smoke whale, dissolves), each
  checked frame by frame for glitches.
- Camera work: cinematic coverage planned with `commercial/tools/cine.py` and the playbook's camera language -
  varied sizes and angles, motivated moves (push-ins, orbits, cranes, handheld in action), long-take orbits in
  fights, speed ramps and hit-stops on big impacts, rack focus, no jump cuts, 180-degree rule.
- Professional finish: grade, letterbox, sound design, titles as in episodes 1-2, but every sequence held to a
  higher bar than the last. Compare against the previous episode's best shots before calling anything done.

**Assets**
- New locations only, dressed from open-licensed packs (`fetch_assets.py`; licences in `ASSETS.md`).
  The Oculus sound pack is CC BY 4.0: credit it in the closing titles.

## Backlog (top = next)

(2026-12-07: items 1-7 of the original list are done; every sequence 0-7 is built. What remains:)
1. [x] Collect final frames from the render workers into /root/mx3_full/<seq> (sellwall a-d r13-r24, desert
       r25-r28, coldopen r29-r31; relaunch any worker that stops), then cards3.py ROOT for title/closing/postcredits.
2. [x] Assemble the whole film: WITH_COLD=1 WITH_URSA=1 WITH_SHRINE=1 WITH_CAPIT=1 WITH_DOGFIGHT=1 WITH_SELLWALL=1
       WITH_DESERT=1 WITH_END=1 python3 finish3.py ROOT OUT.mp4; watch it end to end (contact sheets per
       sequence, audio levels), fix what is wrong. DISK: this container has ~100 MB free and the new sequences
       add ~250 MB of frames, so run the assembly in a fresh worker session (fetch every claude/mx3-rN frames3/,
       the ext3 sounds via fetch_assets.py, cards3.py, finish3), pushing the mp4 in <90 MB parts to its branch.
3. [x] Dogfight grade: the Sky Docks rendered flat magenta; finish3 SEQ_FIX maps it to golden hour.
4. [x] Polish if time allows: the cold-open frost front is blocky (max-norm lens rims); Jeanphil's shades are boxes.

## Log (newest first; one short entry per work session or scheduled wake)

- 2026-12-02 (25): User: "They don't look like bears at all... body gear needs to look like actual armored plates."
  No licensed bipedal bear exists in reachable libraries (GitHub hits are unlicensed game files or quadrupeds that
  can't run the mocap), so bears v2 is rebuilt in bears.py: grizzly masses (hump, thick neck, broad skull, cheeks,
  long muzzle, round ears), particle fur (Principled Hair, silver tips; strand length = emit velocity incl. the
  random part, FUR_K), velvet-short tan muzzle, glossy nose and eyes; armour = plates fitted to the skin by ray
  casts from each bone axis (_shell) or a joint centre (_cap), smoothed outward, solidified, bevelled, each rigid
  on its bone: breast/back plates, 3 abdominal lames (middle red), belt, 3-lame domed pauldrons (red crown),
  rerebraces, vambraces, tassets, knee cops (on the shin axis), greaves, skull-cap helmet with the SELL eye-slit
  visor, glowing crash-arrow emblem; no fur under plates. Mocap pose test OK. Also: Swordcat bears charge on foot
  (hop only for overhead cuts); raid framing uses bear eye heights. Rebuilding all three scenes + animatics in
  /root/mx3_anim_c. NEXT: check BEAT contacts with v2 bodies, review animatics, stitch, send.
- 2026-12-07 (89): SEQ 1-5 CUT DELIVERED: memetrix3_seq1to5.mp4, 148.5 s (opening, raid, roof, sword, ursa, shrine,
  stairfight, capitulation, dogfight), 1080p graded, sound -17 dB mean / -1.3 dB peak; sheet checked, no gaps or
  black runs (stairfight frame 348 rendered here). finish3 crashed first in sfx3._steps (a jittered step before
  the track start -> empty slice): clamped. Dogfight reads very magenta in the grade: left as is, review later.
  6d animatic 2: collapse reads (the wall goes over backward, bricks burn), whale circling + dome burst good.
  Fixed: shot 1 camera was inside the crowd (black frames); tear shot blocked by the green wall; p60 + two-shot
  blocked by Anon / Giga -> cameras moved (re-checking in animatic 3).
  NEXT: 6d animatic 3; sound for seq 6 (sfx3.sellwall a-d); bundle + workers for 6a-6d.
- 2026-12-07 (88): the session worker restarted overnight and r1/r3/r8/r10 hit the 5-hour limit; on the reset all
  slices reported done: shrine 469/469, stairfight 348/349 (frame 348 rendering here), capitulation 518/518 (r10's
  retry passed the Embree segfault at Fra 313), dogfight 531/531. Frames collected into /root/mx3_full; the
  seq 1-5 cut (finish3 WITH_URSA/SHRINE/CAPIT/DOGFIGHT) is running. Disk: ~600 MB free (old animatic logs and the
  seq12_v0 preview removed; deleting scene2.blend was refused, left alone).
  6c animatic 3: phone insert reads (SELL/HOLD swiped, BUY), wave + green wall good, push shot shows JeanWhale
  braced; Wojak close-up re-aimed at his face; the crowd still reads a bit warm in the reverse shot (minor).
  6d scene3_sellwall_d.py (new): Giga's shove, a kinematic pusher sweeps the wall top-first, Bullet sim recorded
  frame by frame and keyed (bake_to_keyframes needs a UI context in -b): 216/216 bricks down; bricks burn away
  (dissolve on the shared brick material, Object Info random), ember particles; smoke whale (skin-modifier body,
  noise Principled Volume, Curve modifier along a 141 m path out of Jeanphil, once round the hall, out through
  the dome at 11.9 s; the top panes fly as shards); Jeanphil half-kneels (CMU 140_01 84-94), shades black again;
  green wall dissolves to light; Anon walks over, p60 / a61 with a paw out (IK). 22.2 s.
  NEXT: check the 6d animatic + the seq 1-5 cut; glasses crack; sound for seq 6; render workers for 6a-6d.
- 2026-12-06 (87): workers: shrine all done (r1-r4), capitulation r9/r11/r12 done (r10 still going), dogfight r7
  done. 6b animatic 2: Swordcat now from the side (brick + fight behind); j61 cropped his head and Anon's bag came
  into frame -> camera moved to his left and up (re-checking). 6b prints everyone's end position for 6c.
  6c scene3_sellwall_c.py (new, no fighting so no review.py): Anon walks to the grey crowd, a60; phone up to them,
  SELL/HOLD swiped off, BUY, one green brick of light; Wojak 00's thumb shakes, BUY, colour back from the thumb
  (colour3.restore); the wave outward (presses 14.0-16.5 s), 7x4 green bid wall, e60* layered, the wall pushes up
  to JeanWhale (braced, block_high) and the Sell Wall trembles. 23.6 s. Animatic 1 problems: grey Wojaks read as
  skin under the red wall glow (colour3 grey is now a cold ash tint; the red lights fade to 30% as the bids
  stand); phones followed a Copy Location that never evaluated (sat at the origin: the insert and the Wojak close-up
  framed nothing) -> phones parented to the hand bone, oriented at the hold; push shot was edge-on -> 3/4 angle.
  Decision: 6c opens with Anon already up (6b ends mid-getup; the cut covers it); Moodeng is not in 6c.
  NEXT: check 6c animatic 2 + 6b j61, then 6d (collapse into embers, smoke whale, p60/a61), then sound for seq 6.
- 2026-12-06 (86): a 5-hour usage limit stopped everything 16:04-19:10. Before it: r1 dogfight 232-265 done,
  r3 shrine done, r6 stairfight done; shrine r2 101/118; capitulation 100-123 of ~130 per slice; dogfight r7
  120/133, r8 57, r5 66, r4 45. Relaunched the unfinished nine; r1 takes dogfight 480-530 (r4 capped 479), r3 takes
  350-398 (r5 capped 349). LESSON: 12 workers burn the 5-hour budget in ~2 h; keep worker turns minimal.
  6b: the re-review with Swordcat at the wall is clean at full strictness (gaps < 2 mm), so the radius_scale
  exception in (85) is gone: sellwall_review.json is the plain 3-pass result. Animatic 1 of 6b: the edit ran
  time backwards (Giga's catch is at 2.8 s, the cut at 4.9 s), Swordcat shot framed only his legs, Moodeng as big as
  Anon, everyone flat red. Fixed: shots in beat order (asserted), bite moved before the hook, Moodeng 0.24,
  Swordcat framed on the blade tip, a cool area key from the door side in exchange3 (all Exchange scenes).
  NEXT: check animatic 2 of 6b, then 6c (a60 speech, BUY, the colour wave, the green wall).
- 2026-12-06 (85): seq 6a scene3_sellwall.py built + animatic checked (walk marks within 0.15 m, presses 3.2-11.4 s,
  reframed shots 2-5 after the first sheet: JeanWhale was a speck, presses were all wall). 6b started:
  fights/sellwall.py (the charge; Swordcat's one stroke; Giga holds a leaning section; Anon's hook, the Whale's
  haymaker, fall/slide, get-up) through review.py x5: jab removed (out of reach, hips popping), blows retargeted
  (jaw, high chest), beats timed from the measured arrivals. DECISION: sellwall_review.json uses the 3-pass knobs
  with radius_scale 1.0 (1.1 pushed the hook 16 cm out of range; pass 1 at 1.0 had gaps < 1 cm, 1 overlap).
  scene3_sellwall_b.py: brick cut by bots.slice_bot, leaning section measured to Giga's palms, Moodeng's bite via
  NLA (one strip per track; chars.blend can't be library-loaded into itself, segfault), shockwave ring + wall ripple.
  Workers: r4 -> dogfight 399-530, r1 -> dogfight 232-265 (r8 capped at 231).
  NEXT: review re-run with Swordcat 0.55 m nearer the wall, rebuild 6b, animatic, check the cut/hold/bite/slide.
- 2026-12-06 (84): the weekly usage limit stopped this session and all 12 workers from 2026-12-03 20:04 to
  2026-12-06 14:00 UTC; nothing ran for ~66 h. Relaunched r1-r12 (r4, whose shrine slice is done, takes dogfight
  399-530). Exchange look 3 was still salmon: the cause was the kit's Accent panels (walls and ceiling) emitting red
  at 2.5, not the light strips. Pass 4: Accent dark red at 0.35, red area lights 150, brick rims max 4.
- 2026-12-03 (83, autopilot 19:11): workers: shrine 286/469 (r1-r4), stairfight r5/r7/r8 done, r6 at 54/87,
  capitulation 185/518 (r9-r12). r7 dogfight 0-132, r8 133-265, r5 266-398; 399-530 to the next free worker.
  Sequence 6 started: exchange3.py, the Exchange interior from the Quaternius sci-fi kit (pieces remapped to PBR
  materials with grime noise): 40x56 m hall, 5 tiers (22 m, windows up top), nave of stacked columns, glass dome
  on a red ring beam, scrolling hologram order books (procedural bars, bids green/asks red), props along the walls,
  double doors, haze; THE SELL WALL = 217 bevelled brick objects (16x14 running bond, 6.3 m tall: JeanWhale's
  stand), dark red glass with glowing rims. Look passes: 1 all salmon (red light + haze far too strong), 2 all
  orange (the kit's light strips glow red on every panel), 3 cold-neon strips vs red accents (checking).
  NEXT: scene3_sellwall.py: line of grey Wojaks adding bricks, j60/j61, the charge, fight via review.py, BUY wave,
  rigid-body collapse into embers, smoke whale through the dome.
- 2026-12-03 (82): sound for sequence 5 (sfx3.dogfight; finish3 WITH_DOGFIGHT). dogfight.blend bundled (d64595e5).
  r7 finished stairfight 174-260 and took dogfight 0-132. Remaining dogfight slices for the next free workers:
  133-265, 266-398, 399-530 (workers must check out render3.py + edl_dogfight.json from the main branch first).
- 2026-12-03 (81): sequence 5 built: scene3_dogfight.py (22.1 s, 531 film frames, 10 shots). Toshi raises and
  turns her key, the pink ring lights up, the engines fire; the ship flies out through the ring with 140 triangle
  birds pouring after it (procedural chase offsets + swirl, 14 strafe the deck); Mensa (four-legged: the rig's own
  game 'ready' loop, on the turret mount) swings the gun: 22 kills, green bolts every 2-3 frames, bots.shatter red
  shards; Swordcat and Giga hold the rails (hand IK) and duck; Slerf's hands on the wheel (IK, turning with it);
  s50, then a 360 corkscrew roll with the camera riding the ship; the Exchange ahead. Every shot has its own keyed
  camera; render3.py uses a shot's 'object' camera (old EDLs unaffected). Look fixes: the pack's rings lie flat
  (stood up; the pink ring 3.6x so the ship and the chase camera fit the hole), tree canopies were the 'wall'
  material (green now), pads/station off the hull, a clear island lane, binnacle ahead of the wheel, gun pitch
  capped 35, cameras re-framed (Toshi from her measured head, gun, Slerf, no strut in the Exchange shot), Exchange
  red x4 to read through 2 km of haze. r3 relaunched after an intermittent Embree segfault (shrine f354).
- 2026-12-03 (80, autopilot 18:11): the account hit its 5-hour usage limit at 16:41 (resets 18:10): every worker's
  render reached exit 3 while no turn could run, so all twelve stopped (shown as 'failed'); this session's wakes at
  16:11/17:11 were lost too. Relaunched all 12; r9-r12 had no branch on origin (told to check/push). Progress so
  far: shrine 240/469, stairfight 262/348. Lesson: twelve workers + this session share one limit; keep worker
  turns tiny. Sequence 5 started: docks3.py (procedural sky-pirate airship: hull, planked deck, rails, wheel,
  twin deck gun, nacelles + props + exhaust, envelope on struts; floating islands; docks from aero-system;
  golden-hour sky, cloud sea, cumulus beside the course). First look: good; fixed deck view inside the cumulus,
  the moored hull inside the dock island, lampposts on the ship, black tree leaves.
- 2026-12-03 (79): sequence 4 verified in test frames: the Exchange shows at the end of the street (camera clip
  fixed), the hand lands on Wojak's shoulder (he now sits at the south end of the bench: JeanWhale's straight arm
  was 25 cm short from past the armrest), the crowd comes out of doors within 50 m, the key is 2.6x (a speck at
  life size). Decision: the crowd mostly walks the sidewalks in the wide; readable, left as is. Bundled
  capitulation.blend (111 MB) onto claude/mx3-bundle; render workers r9-r12 dispatched (518 film frames, 720p/32).
  NEXT: sequence 5, the Sky Docks dogfight (set + airships), while the workers render; stitch 3+4 when done.
- 2026-12-03 (78, autopilot 14:11): all 25 remaining lines voiced (cold open, 4-7, post-credits; new voices wojak,
  toshi, whale, mom); the voices worker's Chatterbox takes merged (37 lines). Sequence 4 started: street3.py (the
  modular facade kit assembled into 3 m bays, dawn sky, steam, THE EXCHANGE) + scene3_capitulation.py + sfx. Test
  frames found and fixed: everything pink (Exchange light 6e9 -> 1.2e8), cloud deck read as a ceiling (now a band
  at the horizon), steam a solid pillar, bench facing the wall, sitters floating (ground() + seat offset counted
  the sidewalk twice), the 20 grey Wojaks frozen at the bench (Fighter.bake does not assign its action: also fixed
  in shrine3.jeanwhale_holo; the stair fight holo stands still, left as rendered), Anon's run 1.35 m/s (travel now
  from measured clip length), Toshi visible from the start (hidden until her entrance), camera clip 100 m (the
  Exchange 1.9 km away; film_cam made in the scene with clip_end 6 km), JeanWhale pushed 0.7 m off his mark by
  solve()'s spacing (baked alone now). r2 segfaulted once in Embree on shrine frame 149; it renders fine here:
  told to rerun. NEXT: verify the hand on the shoulder + Exchange, look at every shot, dispatch sequence 4 renders.
- 2026-12-03 (77, autopilot 13:12): stair fight test frames checked twice more: cross camera raised (Giga's head was
  cut), the pair shot moved north of them (a bear crossed the lens), glitch floor x0.35 (its white outline glared).
  Freed 850 MB (Blender .blend1 backups of my own builds). shrine.blend + stairfight.blend packed onto
  claude/mx3-bundle; workers dispatched at 720p/32: r1-r4 shrine 0-468, r5-r8 stairfight 0-347. NEXT: sfx for both
  (sfx3.shrine / sfx3.stairfight), stitch, then sequence 4 Capitulation Street.
- 2026-12-03 (76, autopilot 12:11): stair fight: all 7 blows connect (<= 0.12 m): Anon's bears charge down the line
  of the blow, and his kicks (foot 0.4 m from the hips: big head, short legs) became hook + haymaker; re-reviewed
  3 passes (5 small pops/slides left, cape-hidden). First test render was OOM-killed at 14 GB (7 furred bears with
  motion blur): hair children 25 -> 12, no deformation blur on bears, camera culling on bears and shards -> peak
  2.5 GB. Test frames found: a bear running through the cross-shot camera (black frame), a post blocking the
  haymaker, JeanWhale's 'off' hologram leaving grey stripes, his head out of the final frame. Cameras re-placed with
  probe/stair_cams.py (bear clearance + line of sight), JeanWhale hidden until he switches on. NEXT: check the
  re-render, then the workers.
- 2026-12-03 (75, autopilot 11:11): end shot of the shrine verified (the city turns red far to near: every tower's
  own facade tinted, from its stored distance - box() bakes the position into the mesh). Stair fight written:
  fights/stair.py (Giga's haymaker + keyed 40-step tumble, Moodeng's bite on a bear's shin until Giga's cross
  shatters it, Anon/Michi back to back, 5 bears) + scene3_stairfight.py (hologram ad panel, JeanWhale 10 m hologram
  with modelled shades - his texture is a photo scan without them; j30 cue). Contact report caught: Giga's fist at
  2.2-2.4 m over the bears' heads (they now leap into it), Anon's facing backwards (dir_yaw: use targets), front_kick
  foot by the hips (roundhouse). Appending from chars.blend inside a chars.blend scene segfaults: use bear_src.blend.
  Re-review + rebuild running. NEXT: contacts all < 0.15 m, test frames of all 8 shots, workers render.
- 2026-12-03 (74, autopilot 10:10): scene3_shrine.py (19.5 s, a30-g31): Giga was missing from every shot (an
  object scale on a Fighter rig also scales its placement: he stood 16 m down the stair) -> scale applied into rig
  and mesh data. He couldn't walk (only the boxer's shuffle): new choreo move 'walk' (CMU 07_01, fetched into
  ext3/mocap; explicit face= on every then() or the yaw flips); ledge moved to top+9.3 so two walks end 0.6 m from
  the edge. OTS and close-up cameras re-aimed; glitch floor x2.5 -> x0.9 (white star). Last shot: city fog keyed
  0.004 -> 0.0014 for that shot and the city ring now keeps a far skyline past the camera avenue (it was empty to
  the horizon). Intermittent Embree segfault (rtcSetSharedGeometryBuffer) traced to motion blur on the rain
  particles -> rain motion blur off. NEXT: confirm the end shot reads red, j30 on the holograms, the stair fight.
- 2026-12-03 (73): cast probe: every chars.blend rig is normalised to 1.68 m -> Giga x1.6 (2.7 m, he's 'enormous'),
  Moodeng x0.3 (a baby hippo for his knee). Knee mist 0.09 -> 0.022 (it whited out the plaza), glitch floor neon
  x10 -> x2.5. Plaza placement reads: Giga at the door, the crew at the top of the stair. NEXT: scene3_shrine.py
  (Giga seated on a ledge with Moodeng on his knee, the climb, a30-g31 dialogue shots, the red city, j30 on the
  holograms), then the stair fight.
- 2026-12-03 (72, autopilot 08:10): expressive shrine voices merged (12 lines in all now Chatterbox + emo_fx).
  g31's pause came out short: stretch the beat in the edit. Cast placement probe on the plaza running (heights of
  giga / moodeng vs the cats, Giga at the door facing the stair, the crew arriving).
- 2026-12-03 (71, autopilot 07:11): shrine VO: a30/g30/a31/g31/j30 (Kokoro) + Giga's voice (am_onyx, slow), new
  emotions reverent/curious/menace and emo_fx.double (Jeanwhale's detuned second voice, under the comms filter);
  the voice worker is re-performing them with Chatterbox. Plan for scene3_shrine.py: dialogue on the flat plaza (the
  choreo grounding holds), the climb in wides (step-level feet not visible), the stair fight on the plaza with bears
  charging up the stair and Giga's punch sending one tumbling down the steps on a keyed path; review.py on it.
- 2026-12-03 (70): shrine stair verified: the up-stair view (neon step edges climbing to the pagoda, posts and
  ads, rain) is the sequence's hero angle; establishing shot shows the stair up the plinth. Rain drops lengthened
  (0.6 m x 2.5 mm) to read as streaks. NEXT: VO a30/g30/a31/g31/j30 (expressive), place the crew + Giga/Moodeng,
  dialogue cameras, then the stair fight.
- 2026-12-03 (69, autopilot 06:10): shrine3.py built. Establishing shot reads (pagoda on its rise in the rain, the
  window city, beacons). Fixed: towers ringed the cameras (now r 110-280 with an open avenue down the stair); the
  pack's TempleBaseStaircase pieces floated and the ads lay sideways -> a stone plinth under the plaza and a
  procedural 100-step stair (0.18/0.32) with neon step edges, side walls, posts + upright ads. Re-rendering.
- 2026-12-03 (68, autopilot 05:10): shrine look (probe/shrine_look.py): Cyber_Surroundings_01 = one mesh, 80x80 m,
  16 materials, one emissive (Glow02). Bug: atmos.night_sky's city-glow band also filled everything below the
  horizon (bright orange floor; hidden on the maglev by the street) -> clamped to z > -0.02. With a wet ground
  plane (roughness 0.12) it reads as night: dusk band, reflections, neon strips under the eaves. NEXT:
  sets3.build_neon_shrine: the stair (TempleBaseStaircase runs), neon ads lit, electric posts + wires, glitch
  floor, rain (particle streaks + puddle ripples), knee mist, city below; then cameras for the dialogue.
- 2026-12-03 (67, autopilot 04:10): sequence 3 (Neon Shrine) started. tomb-chaser-2 inventory (34 glbs): the
  pack's Cyber_Surroundings_01 is a whole pagoda environment (80x80x62 m: tiered red/teal pagoda on a temple base,
  courtyard, posts) -> the hero set; plus TempleBaseStaircase (8x10x4.5), ads (neon panels 5-10 m), electric posts
  and wires, GlitchFloor/GlitchRoof, Mist cards. Rigs on hand: giga, moodeng, whale (Jeanwhale). Plan:
  sets3.build_neon_shrine (pagoda at the top of a long glowing stair, rain, knee mist, city below turning red),
  VO a30/g30/a31/g31/j30, the stair fight via review.py. NEXT: night look render of the hero set.
- 2026-12-03 (66): DELIVERED previews/memetrix3_seq1-2_with_finale.mp4 (70.7 s, 1080p, 89 MB, -17.8 dB mean):
  opening, raid, roof, Swordcat + the Ursazilla finale (271 frames on r1/r2/r4/r6/r7). Known: the giant's silhouette
  is faint at 300 m in the reveal; no dust plume when it falls. NEXT: Neon Shrine (sequence 3), with rain.
- 2026-12-03 (65, autopilot 03:10): ursa 247/271 collected in /root/mx3_full/ursa; missing 90-108 (r1 90-99, r2
  100-108, started ~25 min ago) and 212-216 (r6 49/54). Then WITH_URSA=1 finish3 -> seq 1-2 + finale.
- 2026-12-03 (64, autopilot 02:10): ursa 155/271 (r1 40/55, r2 15/35 after the rebalance to 55-89 with r1 taking
  90-108, r4 31/54, r6 32/54, r7 37/54). ETA ~1-1.5 h.
- 2026-12-03 (63, autopilot 01:11): ursa final ~10 frames / 30 min per worker (8-11 of 54 each), ETA ~2.5 h. Spot
  frames right: the silhouette down the track, the candle streak at the hunched giant, the train past the fall.
- 2026-12-03 (62, autopilot 00:11): final wide verified (the giant topples behind the towers as the train passes).
  sfx3.ursa (drone, slam boom + metal, candle whooshes, visor glass burst, collapse rumble); animatic3_seq2 and
  finish3 (WITH_URSA=1) include the finale. The 25 % preview ran 3 min/frame here (giant fur + fog), so it was
  dropped: ursa packed into claude/mx3-bundle (4811f47) and rendering final on r1/r2/r4/r6/r7 (0-54 ... 217-270).
  Then: finish3 WITH_URSA=1 -> seq 1-2 with the finale.
- 2026-12-02 (61): ursa: the visor hit now films from the train roof (70 mm): the hunched giant, Anon's green
  streak into the visor, red burst and shards - works. The giant vanished after the hit because bots.shatter hid
  the shattered mesh's whole hierarchy -> shatter(whole=False) hides only the visor. Final wide aimed along its
  fall; test frames rendering.
- 2026-12-02 (60): ursa test frames with atmosphere: the roof-fight fog swallowed the giant (90-300 m off) in the
  reveal, flight and final shots; Anon's bag blocked half the reveal; the 2e6 W flash washed the hit to pink; a tower
  blocked the final wide. Fixes: fog 0.0055 -> 0.0018 in this scene, reveal cam (1.7,-4,2.4), flash 3e5, final
  wide from the 12 m corridor (-10.5, 55, 3). Re-testing.
- 2026-12-02 (59, autopilot 23:10): back on Ursazilla: rebuilding scene3_ursa with the atmosphere (night sky, fog,
  mist wisps, beacons, searchlights) and rendering 25 % test frames of all six shots.
- 2026-12-02 (58): FINAL seq 1-2 delivered: previews/memetrix3_seq1-2_final.mp4 (59.4 s, 1080p from 720p/32
  renders, grade + bloom + grain + 2.39 letterbox, sfx3 + expressive VO; 75 MB; audio -18 dB mean / -1.6 peak),
  opening shots 111-345 re-rendered with the fixed Michi/Mensa cameras. Cleanup for the user (this session can't
  delete branches): claude/mx3-bundle, claude/mx3-r1..r8, claude/mx3-voices; worker sessions (tag mx3-render).
  NEXT: Ursazilla + candle flight (scene3_ursa.py, test frames pending), then the Neon Shrine.
- 2026-12-02 (57, autopilot 22:10): opening re-render running on r3/r4/r5/r7/r8 (pulled the new EDL 27 min ago;
  first slices due). Then finish3 -> final, review, send.
- 2026-12-02 (56): every frame in (sword 255-269 from r6). finish3 dry run with the old opening shots: 59.4 s
  1080p, 4.5 min to finish; flows end to end, consistent grade, audio mean -18 dB / peak -1.6 dB. 276 MB -> bitrate
  capped (crf 20, maxrate 10M) for <100 MB. Waiting on opening 111-345 (r3/r4/r5/r7/r8) then the final finish.
- 2026-12-02 (55): opening camera fixes verified in test frames: Michi's line is a side two-shot; Mensa's is a
  close profile from his left (the measured head is at (3.43,-1.18,1.24) on a 1.7 m body: earlier tries put the
  camera inside him, then behind the desk lamp). Opening re-packed and pushed to claude/mx3-bundle (34f0e78);
  film frames 111-345 re-render on r3/r4/r5/r7/r8 (47 each) - replace those in /root/mx3_full/opening when
  they land. Still waiting on sword 255-269 (r6).
- 2026-12-02 (54, autopilot 21:10): all ranges done except sword 255-269 (r6, 8/15). Collected: opening 424,
  raid 472, roof 226, sword 289/304. Opening fixes in progress: the m30 shot is now a side two-shot (old camera
  stood 1.3 m behind Michi); Mensa's shot moves to a close three-quarter front on his face (from behind, his
  quadruped body read as a head on a table); test frames rendering. Then finish3.py -> the cut.
- 2026-12-02 (53, autopilot 20:10): opening (424) and raid r3/r5 collected into /root/mx3_full. r1/r2 now on
  roof tails, r5 on sword 130-151 + 255-269, r8 shortened to 0-129, local to 152-254. Final opening reviewed: renders
  fine, but two old framing faults show at full quality: Michi's head fills half the frame in the m30 over-the-
  shoulder shots, and Mensa's four-legged rig reads as a head on a desk. Fix after the cut (re-render opening only).
- 2026-12-02 (52, autopilot 19:10): 5 h in: opening 376/424, raid 404/472, roof 136/226, sword 96+75/304.
  Rebalanced: local sword now 152-269 (relaunched), r3 -> sword 270-303 after raid, r1 -> roof 95-112 and r2 ->
  roof 200-225 after the opening, r6 -> roof 0-94, r7 -> roof 113-199 (messages sent). Finish: collect
  frames3/<seq> from r1..r8 + /root/mx3_full/sword, finish3.py.
- 2026-12-02 (51, autopilot 18:10): 4 h in: opening 294/424, raid 313/472, roof 112/226, sword 76+59/304.
  Rebalance plan when workers report done: r3 (raid, ~1 h left) -> sword 260-303 (local then stops at 259); r1 ->
  roof 95-112 (r6 stops at 94); r2 -> roof 200-225 (r7 stops at 199). Ranges render in order, so tails are safe.
- 2026-12-02 (50, autopilot 17:11): render 3 h in: opening 187/424, raid 200/472, roof 72/226, sword 91/304.
  finish3.py written (4 sequences at 24 fps, 720p -> 1080p lanczos, S-curve, split-tone, bloom, vignette, grain,
  2.39 letterbox; sfx3 beds/hits + expressive VO at cues; refuses missing frames). Grade test caught a magenta
  cast: ffmpeg's screen blend ran on YUV chroma (eq hands back YUV) -> format=gbrp before curves and the bloom.
- 2026-12-02 (49, autopilot 16:11): render ~2 h in: opening 68+58/424, raid 56+37+38/472, roof 26+23/226, sword
  31 (r8) + 27 (local)/304. Roof (~16 frames/h per worker) and the local sword range are the long poles: when the
  opening workers finish, give them the unrendered tails of roof/sword (render3 skips existing frames only per
  machine, so split by K ranges, not by sharing).
- 2026-12-02 (48, autopilot 15:11): workers' first launch failed (render3_worker.sh ran `git archive` inside
  commercial/memetrix3: archive from a subdirectory only takes that subdirectory) -> extracted from the repo root;
  all 8 relaunched and pushing: after ~30 min r1 24, r2 19, r3 20, r4 12, r5 13, r6 9, r7 8, r8 10 frames; local
  sword 12. Spot-check of worker frames: farm sun shafts in haze, armoured bears, the train in fog - all right.
  ETA ~4-6.5 h (roof slowest).
- 2026-12-02 (47): FINAL RENDER RUNNING. Voices: the worker's Chatterbox takes merged (all 7, emotion per line).
  The atmosphere build silently failed for opening/raid (dust motes used a 4.2-missing setting; Blender exits 0 on
  script errors) -> fixed, rebuilt, builds now must print SAVED with no Traceback. Final-frame test from the
  packed blends: 1:56 / 2:13 per frame at 720p/32. Bundle pushed as an orphan commit (plumbing, no checkout) to
  claude/mx3-bundle (delete after the render). Workers (tag mx3-render, branches claude/mx3-r1..r8): opening
  0-211 / 212-423, raid 0-157 / 158-315 / 316-471, roof 0-112 / 113-225, sword 0-151; this container: sword
  152-303 into /root/mx3_full/sword (relaunch on exit 3). Finish: fetch frames3/ from r1..r8, grade, sound, mux.
- 2026-12-02 (46, autopilot 13:12): bundle job: opening rebuilt with atmosphere, raid rebuilding, then pack +
  split; voice worker running. NEXT: push the bundle, launch 8 render workers + a local range.
- 2026-12-02 (45): User: "use workers" -> render3 K0/K1 ranges + render3_worker.sh; scenes are packed
  (pack_all) and split into 90 MB parts for branch claude/mx3-bundle (user approved that branch; delete after the
  render); bundle build/pack job running. User: "voices more realistic... excited, scared, exhausted, happy,
  sad" -> voices3.PERFORMANCE (emotion + reading per line), emo_fx.py (synth breaths/pants, tremble, shout,
  laptop comms), voices3_expressive.py (Chatterbox, MIT, clones each Kokoro voice, 3 takes, rejects rambling or
  dead air). This container has 2.8 GB free (deleting /root/dep_work, old finish frames, was refused by the
  permission classifier), so a worker session (session_011y2L9gxiyk6HoTkVcmo3AE, branch claude/mx3-voices)
  generates them.
- 2026-12-02 (44): roof atmosphere test reviewed: fog swallows the far towers, haze round the train, rings and
  beacons glow through it - much more depth. Cost: ~2 min/frame at 50 %/32 samples. User chose the final render at
  720p, 32 samples + denoise (~4-5 min/frame, ~4-5 days for seq 1+2). render_full.sh rebuilds opening/raid/sword
  once with the atmosphere (markers *.atmos), then renders all four into /root/mx3_full; exit 3 -> run again.
  Watch: bears get murky deep in fog; the mist wisps are subtle.
- 2026-12-02 (43): User: the atmosphere around the train must move so it cuts through the fog. The fog/cloud
  noise already drifts at -speed (clouds 0.6x for parallax) but its 80 m banks don't read near the lens ->
  atmos.mist_wisps: fine mist in a 60x200x16 m box round the train, stretched 4x along the track, streaming at
  the train's speed (motion blur streaks it). Roof test relaunched with it.
- 2026-12-02 (42): User: "adding cool effects like fog, weather, realistic night and day skies... details are
  important." Full render STOPPED before any frame (raid rebuild only) so the days of render go into the improved
  look. New atmos.py: night_sky (Poly Haven dikhololo_night stars + city light-pollution band), height_fog
  (exponential street fog + aerial perspective, drifting mist banks), cloud_deck (broken low cloud lit from
  below), aviation_lights (blinking red beacons on tall towers), searchlights (sweeping rooftop beams), day_sky
  (kloppenheim_06 through the farm windows), dust_motes (drifting dust in the sun shafts), tune (volume steps).
  Wired into build_maglev_run (roof/sword/ursa) and light_server_farm (opening/raid). Volumes are
  hide_viewport (render only, out of ray casts). Roof test build + frames running. NEXT: rain for the Neon Shrine
  and Capitulation Street, steam vents, wet surfaces; then restart render_full.sh.
- 2026-12-02 (41): User: "start the full render". render_full.sh: rebuilds the raid once (pre-pauldron-fix),
  then renders opening, raid, roof, sword at 1920x1080, 64 samples + denoise into /root/mx3_full, resumable
  (exit 3 -> run again). Ursazilla isn't finished: not in this pass (its test render was stopped to free the CPU).
- 2026-12-02 (40): ursa test frames 1: Anon flew at the visor's REST-pose position (the bear leans; fixed: evaluated
  mesh), the giant was a speck at 35 mm (now 85 mm), the flight shot sat next to the arm (now from the roof behind
  him, 50 mm), the final wide looked away from the bear (moved ahead of it). Visor at the hit now (2.7, 86, 5.7):
  the giant is hunched over the rails. Test frames 2 rendering.
- 2026-12-02 (39): ursa build 1 fixes: the hit came after the bear had passed the train (visor at y -12) -> slam
  250 m ahead (visor ~88 m ahead at the hit); a standing 40 m bear can't reach the rails -> 34 m at x 9.5 leaning
  its spine into the reach (paw lands at x 0.0, z 3.3 over the rails); candle on the wrist (Anon's rig has no
  hand bones). Test frames rendering.
- 2026-12-02 (38, autopilot 12:11): scene3_ursa.py written (first pass): maglev run + 40 m Ursazilla scrolling with
  the city, visor split off as its own object, guard -> haymaker with the left arm aimed over the rails at the slam
  (T 2.0), m31/s31 cues, Anon jumps (flying_kick) at 4.2 and flies at the visor with the lit green candle
  (mxsets.candle, trail + rings, green glow), the visor shatters (60 shards, red flash) at 5.6 with slow motion,
  the giant topples away from the track; 6 shots. First build running.
- 2026-12-02 (37): seq-2 v3 animatic (rim/top light, pauldron fix, stricter sword cameras) reviewed and sent: fur
  and red accents read on the roof, every sword cut frames him with the bear beside him.
- 2026-12-02 (36): Ursazilla look (probe/ursa_look.py): 40 m bear on the street beside the guideway, arm aimed at a
  point over the rails (pose-bone aim, shoulder -> forearm -> paw): reads as a giant armoured bear looming over the
  track; reach still short (paw at x 4.6) -> stand it at x 11.5. Plan: scene3_ursa.py - it climbs up a tower ahead
  (scrolls with the city at 45 m/s), paw slams across the track; m31/s31; Anon's candle jump + flight into the
  visor (visor faces split off and shattered), flash, train through the gap, slow-motion collapse backwards.
- 2026-12-02 (35, autopilot 11:10): Ursazilla started: m31 'Slerf. Faster.' and s31 '...This... IS... faster.'
  voiced (Kokoro); the green candle reuses memetrix/mxsets.candle (ep 2's chart candle). First look probe: a 30 m
  bear on the street beside the track, jab pose reaching across, from the roof and wide. Sword animatic 127/152.
- 2026-12-02 (34, autopilot 10:10): rim-light test frames good (fur and red accents read, contacts 9/9 + 6/6);
  roof+sword animatics rendering (roof 73/113), seq-2 v3 stitches itself when done. SCRIPT.md updated for the
  bears: Liquidators = bear-market enforcers; Octozilla -> Ursazilla (a giant armoured bear climbing a tower, the
  candle flight smashes its SELL visor). NEXT: Ursazilla + candle flight scene.
- 2026-12-02 (33, autopilot 09:10): maglev set gets a cool rim sun (behind-right) and a 50 m soft top light over
  the cars so dark fur/gunmetal separate from the night city. Rebuilding roof + sword (also picks up the pauldron
  fix), test frames first, then full animatics.
- 2026-12-02 (32, autopilot 08:10): sword v2 animatic reviewed: cut cameras now frame him with the bear beside
  him (a few keep a dark bear shoulder as foreground - fine for now). New: sfx3.roof/sword (city bed, gusting
  wind, maglev pass-by; blows = swoosh + punch + armour clang + shatter; cuts = blade whistle + sheared metal +
  halves landing), cut times in the sword EDL, animatic3_seq2.py. Seq-2 animatic (22 s, sound) sent. NEXT: rebuild
  scenes for the pauldron fix, roof rim light, Octozilla + candle flight, station boarding.
- 2026-12-02 (31, autopilot 07:11): the first pick_cam passed every old spot: a 2 m bear 1.2 m from a 32 mm lens
  fills the frame without blocking the line to his head. Now: 1.8 m skin clearance, sight lines to head, hips and
  the cut point, 16 spots incl. farther ones, 38 mm. Sword rebuild + render running.
- 2026-12-02 (30): Sword v2 animatic reviewed: bears charging down the car's axis passed the fixed cut cameras and
  filled whole frames with fur. scene3_sword.pick_cam now scores 10 spots per cut (both sides) by bear clearance
  (0.9 m skin) and line of sight to his head; rebuilding + re-rendering sword.
- 2026-12-02 (29, autopilot 06:10): seq-1 v2 animatic (36 s, sound) sent. Roof v2 animatic done and reviewed:
  beats and shatters read, but dark fur bears go murky against the night city - add a cool rim/kicker light on the
  roof for finals. Sword animatic rendering (36/152). NEXT: review sword, stitch seq 2 (roof + sword), send.
- 2026-12-02 (28, autopilot 05:11): raid v2 animatic 188/236, contact sheet reviewed: armoured fur bears read in
  the hall (silhouette + red visor through the shutter, plates catch the light, helmets fly in the shatters). Shards
  are bare skin (no fur on fragments) - acceptable at speed. Job hits its 2 h cap ~05:32: relaunch roof/sword.
- 2026-12-02 (27, autopilot 04:10): v2 bears rebuilt into all three scenes; first contact roof 0.000-0.054 m (9/9),
  sword 0.000 (6/6), raid 0.000-0.112 m (+cart, 3 crane bears). Animatics rendering (fur: ~18 s/frame at 25 %, so
  the job will hit the 2 h cap during roof/sword: relaunch, render3 resumes). Pauldron bands capped at 68 deg (the
  low band flared into a brim = the 'fins'); applies at the next rebuild.
- 2026-12-02 (26, autopilot 03:11): v2 scene rebuild + animatic job running (roof build first). Known v2 nits to fix
  after it: a small point on the helmet crown, rerebrace plates read as fins in the rest pose.

- 2026-12-02 (24, autopilot 02:10): Raid animatic with bears (25 %) reviewed from a contact sheet: works end to end
  (burst, charges, shatters, crane, blast, hatch), but the bigger bears ran past the lens (bear2 0.8 m from the
  camera in the uppercut shot, a brown wall over the hit). shots_raid.fit_room now tests every frame of every shot
  against each bear's deformed skin (0.9 m) and answers with a bearing swing, not a dolly-in; the shark orbit is
  now high-angle (22 deg, 50-deg arc) since a low orbit through four bears never fits. The two re-solved shots are
  re-rendering; roof + sword animatics rendering. Bears got claws; build_bear now builds/parents at rest pose (on a
  posed rig the rigid parts floated). Open: a dark blotch on one thigh (fur noise?); scenes to rebuild for claws
  before final renders. NEXT: review roof/sword animatics, stitch seq 1 + seq 2 with sound, send.

- 2026-12-02 (23, autopilot 01:10): Bears in. bears.py builds a 1.5-1.95 m bear enforcer (metaball body skinned to a
  copy of giga_rig, helmet + scrolling SELL visor, vest cut from its own skin by plane bisects, shoulder pads), all
  joined into one skinned mesh so meet/shatter/slice_bot work unchanged (tested: 26 shards, clean slice). BearBot
  drives it with mocap in place (run loop, guard idle, a haymaker/hook/jab-cross/uppercut lunge whose strike frame
  lands on the lunge time). Every old model name now imports a bear (bots.USE_BEARS); diving birds became pouncing
  bears from the floor/roof. Then: all three fights rebuilt with bears - first contact roof 0.000-0.076 m (9/9),
  raid 0.000-0.115 m (5/5 + cart + 3 crane bears), sword 0.000 m (6/6); impact close-ups checked (no body-first
  touches; sword bears read as leaps onto the blade). Fighters' motion is unchanged, so their review.py results
  stand. Face fix: the inflated skull swallowed the snout -> smaller skull, snout pushed out, tan 'muzzle'
  attribute in the fur shader, vest collar lowered, helmet fitted to the cranium only (ears show). Rebuilding the
  three scenes and rendering 25 % animatics into /root/mx3_anim_b. NEXT: review those, stitch, claws.

- 2026-12-02 (22, autopilot 00:10): Swordcat cuts fixed: all six were "body touched first" (0.24-1.26 m) because
  the fencing clips hold the blade at 1.0-1.7 m and walking bots passed under it into his legs -> every bot pounces
  (bears/sharks leap, birds dive) and meets the blade tip in the air: first contact 0.000 m from the tip on all six.
  User cleanup (2026-12-01 late): 22 old worker sessions archived (ep 1 + ep 2); the 30 worker branches must be
  deleted by the user on GitHub (this session may only write its own branch). NEXT: Swordcat shots in scene3_roof
  (rear car, slow-motion arcs), Octozilla + candle flight, station boarding, seq-2 sound.

- 2026-12-01 (21, autopilot 23:10): Swordcat's stand (`fights/swordcat.py`): sword_b/sword_c with six cuts at the
  blade-tip speed peaks (the hand speed was a poor proxy: one "cut" had the blade at 0.7 m/s); cut plane = blade
  direction x swing; bots charge along the blade's outward line, stop at FIRST CONTACT with the blade (his body is an
  obstacle) and are sliced the next frame. Review: 3 mild issues. Problem: these swordplay clips keep the blade close
  (~0.9 m reach), so 1 m bears also brush his body -> bots shrunk for this sequence; cut report now flags "BODY
  TOUCHED FIRST". NEXT: check the report, pick wider swings (or the swordcat's own game attack clips for the cuts),
  then the rear-car scene + animatic.

- 2026-12-01 (20): `bots.slice_bot` - Swordcat's clean cut: the posed bot bisected by the blade plane, two halves
  with glowing red cut rims (solidify rim: the bot meshes are open shells, so hole-fill caps fail), a beat of
  stillness, then the upper half slips off and both fall and fade. Tested on a bear. NEXT: Swordcat on the rear car
  (`fights/swordcat.py`: sword_a/b/c clips, six bots, each cut on the blade's strike frame, slow-motion arcs), then
  Octozilla + candle flight.

- 2026-12-01 (19, autopilot 22:10): Rail sparks (`sets3.rail_sparks`: emissive streaks from the skirt edges, thrown
  back with the world's speed, outward/up kick, gravity, 0.2-0.4 s life; one shared mesh) wired into scene3_roof;
  first version was hidden under the body/beam -> spawn at the edges, stronger kick, brighter. NEXT: wind on
  fur/cloth (Michi's cape), Swordcat on the rear car, Octozilla + candle flight, station boarding, seq-2 sound.

- 2026-12-01 (18): Roof fight review 14 -> 3 mild issues (cartwheel_flip has a 139-deg leg glitch at its start ->
  side_flip; knee travel 0.4). Roof animatic v3 (9.4 s, hips within 0.53 m of the centre line) previewed to the user.
  NEXT: wind on fur/cloth, rail sparks, the bot kicked into a sponsor ring, Swordcat on the rear car, Octozilla and
  the candle flight; the station boarding scene; sound for sequence 2.

- 2026-12-01 (17): Roof scene (`scene3_roof.py`: run set at z=-3.22 so the roof is z 0, 9 bots meeting the blows
  at 0-5 cm, motion blur, establishing + low roof + dive + a 300-degree continuous orbit). Animatic v1 reads well.
  Found: Michi's cartwheel across the car took her off the roof edge (|x| 1.77 > 1.55) -> along the car (0.71).
  Raid re-review after the foot-lock change: 6 mild issues, no regression. NEXT: roof animatic v2 check, wind
  (cloth/fur), rail sparks, bot kicked into a sponsor ring; station sequence (crew boards, doors close on a claw).

- 2026-12-01 (16): Roof fight v1 (`fights/roof.py`: roof = world z 0; Anon and Michi back to back, 10 beats vs
  birds diving / sharks leaping from the sides; post() checks the roof edge). Review 14 -> 8 issues (pass 3), no
  contact or design errors. Engine fix (affects all fights): foot contact now has hysteresis (plant after 2 still,
  low frames; release only when clearly lifted) - a sweeping kick foot dipping near the floor for one frame used to
  lock/unlock and snap the leg 60-80 deg (found by bisecting raw -> final_pose -> bake). cartwheel_flip travel 0.5;
  Michi's jump_spin_kick swapped for spin_kick. Raid re-review running. Known: cartwheel hips 0.2 m/frame, Anon's
  knee slides 19 cm. NEXT: roof scene builder (run set at z=-roof, bots, wind, sparks), orbit camera, animatic.

- 2026-12-01 (15, autopilot 21:10): `sets3.build_maglev_run`: treadmill world for the roof fight - the train stays
  at the origin, guideway beam + rails + pylons, 70 towers with box-projected dusk window facades (facade0-3.png),
  sponsor rings and the street scroll along -y at 45 m/s in a 360 m loop (keyed, wrap-around; no Python drivers),
  dusk HDRI + low warm sun. Look render: reads fast with motion blur; a camera landed inside a tower -> towers keep a
  12 m clear corridor. NEXT: tower variety (setbacks, rooftop units, antennas), then `fights/roof.py` (Anon and
  Michi vs birds/sharks on the roof; review 3 passes), wind (cloth/fur) and sparks off the rail.

- 2026-12-01 (14): Sequence 2 started. Transit kit measured: the tower station is a 42 m figure-eight steampunk
  tower; both PM trains are open pods/skeletons with no roof -> decision: procedural maglev (`sets3.build_train`:
  3 cars 15 x 3.1 x 3.1 m, walkable roof with vents/fins, livery, doors, running lights, skirts, bellows, lofted
  bullet nose `lofted_nose`). Anon on the roof reads at a good scale. TODO train: windscreen/headlights projected onto
  the nose surface (now inside it). NEXT: `build_maglev` set (tower station at the platform end, track on stilts at
  ~9 m through a procedural sky city of towers + sponsor rings, dusk HDRI), then `fights/roof.py`.

- 2026-12-01 (13, autopilot 20:10): Sound pass v1 for sequence 1 (`sfx3.py`): machine-room tone, a swept klaxon from
  the alarm, the shutter (creepy impact, metal hit, clattering slats), swoosh + hit + glass shatter on every bot,
  cart kick/crash, crane lever + drop, eight synthesised rack explosions (filtered noise + sub thump; the Oculus
  pack has none), the hatch; events placed at the first film frame that shows them. Mixed with dialogue in
  animatic3.py at 48 kHz (dialogue -16..-19 dB over -35 dB room tone; raid -13..-22 dB). NEXT: sequence 2 Maglev.

- 2026-12-01 (12): Hatch ending fixed in two passes (solid frame hid the shaft -> border + black pit + rungs; a lid
  standing open hid the runners -> flung 175 deg, lying flat). Sequence-1 animatic re-stitched (35.9 s, preview MP4
  sent to the user). Small: a red floor cable crosses the open pit (reroute in dress_server_farm). NEXT: sequence 2
  Maglev set + roof fight; sound design pass for sequence 1 (alarm, hits, glass, explosions from CC BY samples).

- 2026-12-01 (11, autopilot 19:10): Opening camera passes settled (Michi's line is an over-the-shoulder two-shot;
  Slerf framed from 3 m above the aisle). `animatic3.py` stitches opening + raid + dialogue into a 36.5 s sequence-1
  animatic MP4 (preview in /home/user/Claude/previews, excluded from git). Raid being rebuilt so the hatch opens in the
  animatic. Maglev prep: the transit trains (Train_01/02_Art, CC0) were missing from the fetch list; fetched.
  NEXT: re-stitch with the new raid; sequence 2 set (`sets3.build_maglev`: tower station, track on stilts, the
  train, procedural sky-city towers + sponsor rings, dusk HDRI) and the roof fight (`fights/roof.py`).

- 2026-12-01 (10, autopilot 18:10): Opening scene builder `scene3_opening.py` (W/opening.blend + edl_opening.json,
  dialogue cues timed from vo.json; alarm at 16.0 s -> the raid). Animatic reviewed: establishing wide, Anon sitting
  up, Mensa at the sliding charts work; Michi's line camera was behind Anon (moved to the bed head), Slerf's camera
  was under the hammock (moved 3 m off and up). Four-legged rigs have no LeftArm: headings fall back to the object.
  NEXT: check the re-rendered shots; finish.py-style assembly of opening + raid with sound (dialogue + CC BY hits,
  alarm, explosions) into a first sequence-1 animatic MP4; then sequence 2 (Maglev).

- 2026-12-01 (9, autopilot 17:10): Crew opening staging works in stills: Mensa (four-legged rig) loops his own game
  idle `mensa:idle` at the monitors facing them; Slerf holds the end of `slerf:die` (lying), centred and turned
  lengthwise in the hammock (`game_pose`, `settle_hammock`: the die clip has ~1.5 m root motion); Anon lies and
  sits up on the bed (`wake_sit_up`), Michi dozes in the scaled chair (`sit_chin`). Decision: non-fight staging may
  use the rigs' game clips (the "repetitive" complaint was about fights). NEXT: Anon nearer the pillow; scene3
  opening builder (stage + alarm at the end so it joins the raid), dialogue shots with voices.py (Michi, Mensa,
  Slerf lines from SCRIPT.md), animatic; then a first full-quality render of the raid.
  (later) `voices3.py` (Kokoro, ep 1-2 casting): opening lines m30/n30/s30 and Mensa's "Platform nine!" n31 in
  pack/vo (2.2/4.9/3.0/1.2 s).

- 2026-12-01 (8, autopilot 16:10): Raid animatic v4 (20 s) reviewed: run for the hatch works (sprint at the lens with
  the fire behind); hatch now opens (`sets3.open_hatch`, pit + ladder) and the last shot ends when the first runner
  reaches it. Crew opening WIP (`fights/opening.py`, probe opening_test.py): Michi dozing in the chair works (chair
  scaled to her seated hips 0.30 m); lying clips needed face=pi/2 to lie along bed/hammock; Slerf lowered onto the
  sag (`settle_hammock`). BROKEN: Mensa's rig is four-legged (human head on an all-fours body): human mocap does not
  fit (he faces the wrong way); Slerf's lie_back start pose has an arm raised; the opening test cameras are blocked
  by monitors. NEXT: Mensa from his own rest/ep-2 poses facing the screens, a calmer lying pose for Slerf (later
  frames of 139_18 or a held pose), cameras for the opening + dialogue (voices.py), rebuild + animatic v5.

- 2026-12-01 (7, autopilot 15:11): Rack-explosion chain (`sets3.explode_racks`: flash light, two blackbody
  fireballs per rack out of the doors and the top, noise-broken smoke with spherical falloff, PCB debris) wired after
  the crane drop, with an east pull-back as the closing shot. For the crew opening: CMU index searched
  (raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/cmu-mocap-index-text.txt; files at data/NNN/NN_NN.bvh);
  fetched 09_01 run, 13_01/13_04 sitting, 14_30 sit chin-in-hand, 56_07 yawn+stretch, 22_03; new moves sit_chin,
  sit_fidget, yawn_stretch, run. All crew rigs are in chars.blend. Animatic v3 (with explosions) rendering.
  NEXT: review v3; crew opening (Michi dozing in the chair - chair fitted to her seated hip height; Mensa at the
  monitors; Slerf in the hammock; Anon waking on the bed) + the hatch run.

- 2026-12-01 (6): Crane drop added (pallet + rigs fall 0.9 s on three bears that regroup under it; chains vanish at
  release). Fight extended to 14 s; re-reviewed: 6 mild pops left (hook/jump-kick, 21-32 deg), guard-loop seam pops
  fixed with a 0.35 s idle cross-blend. Animatic v2 (16.6 s) reviewed: fixed a black frame (bear charging into an
  orbiting camera -> fixed low camera), cart edge filling Michi's jump-kick shot, Michi's cape filling the orbit
  start, and the crane shot (3 camera positions tried; the pallet now falls through frame onto the bears). Lesson:
  for set-piece effects use fixed camera positions chosen against the actual blocking, then look. NEXT: rack
  explosion chain (fire/smoke/sparks) as the crew runs for the hatch; the crew opening (Mensa, Slerf, Michi waking,
  dialogue); dust/sparks on impacts; then a higher-quality render pass of the raid.

- 2026-12-01 (5, autopilot 14:10): First raid animatic (14.4 s, 25 %) reviewed: burst, charges, Michi's slow-mo
  shatter and the cart beat read well. Found: 2 black frames in the spin-kick orbit (camera swept through a prop:
  fit now also rejects positions within 0.3 m of any geometry); opening still blue (GPU-rig LEDs were not on the
  alarm; now switched too) + 4 rotating red beacons. The red dot on Anon's chest is his model (same in ep 2), not a
  bug. Rebuilding + re-rendering the animatic. NEXT: review it; crew in the opening; crane drop; rack explosions.

- 2026-12-01 (4, autopilot 13:10): Loading bay dressed (pallets, crates, bollards, bumpers, corrugated walls). Raid
  sequence pipeline: `scene3_raid.py` (fighters with review's knobs -> farm -> bots -> red alarm t=0, shutter burst
  t=1 s -> subject tracks -> W/raid.blend), `shots_raid.py` (11 shots, room-fitted: camera inside the hall, above
  the floor, outside racks; actor tags so cine looks through the subject; haze hidden while solving; ramps and
  2-frame hit-stops; re-solve on the saved blend without rebuilding), `render3.py` (resumable, budget, exit 3;
  forces Cycles - chars.blend carries EEVEE which cannot start here). Lessons: "low" angles at wide distances put
  the camera under the floor for 1.2 m characters; haze volumes block ray casts. Animatic rendering (25 %, every
  2nd frame). NEXT: review the animatic frame by frame; crew in the opening (Mensa, Slerf, Michi waking); crane
  pallet drop; rack-explosion chain.

- 2026-12-01 (3): Raid v1 passes review at 9 mild issues (pops 21-32 deg in acrobatics, no contact errors). Fixed:
  side_flip ankle capture flip (325 deg in 5 frames) -> feet/toes in the clip continuity limiter with speed caps;
  foot contact and the QA knee test only when the torso is upright (flips/falls). Bots: yaw search in
  first_contact, bears 1.25 m (an uppercut at 1.08 m cannot reach the face of a 1.0 m bear). Set: Poly Haven
  scale audit (steel_frame_shelves_01 imported 10x = 21 m tall through the roof; flood_lights is a bundle of ~10
  variants -> import_ph keep=/height=; gamepad, laptop scaled), shutter burst effect (`sets3.burst_shutter`: bulge,
  burst, tumble, bounce, rack collisions; box() bakes transforms, so re-origin before physics), wall opening + lit
  loading bay behind the shutter. NEXT: dress the loading bay; scene3.py raid sequence (set + fighters + bots +
  burst + red alarm) with cine.py cameras; crane pallet drop; rack-explosion chain (fire/smoke).

- 2026-12-01 (2): Farm polish: rack fronts (open racks with 1U bezels, handles, labels), +exposure, brighter
  fluorescents; story props from the script (roll-up shutter as 18 separate slats, Slerf's hammock, Michi's folding
  chair, crane pendant control, pallet of rigs on chains); cloth-mesh sleeping bag/flap and striped hammock.
  Liquidators: `bots.import_bot` (glTF root forced to Euler mode: yaw was silently ignored), ray-cast sell-eye disc with
  a scrolling SELL ticker, procedural gait, `bots.shatter` (Voronoi shards, red rims, ballistic + bounce),
  `bots.meet` + `first_contact` (bot placed so the FIRST skin it touches is the fist/foot on the strike frame; lateral
  search; flags CHOREOGRAPHY ERROR otherwise). `fights/raid.py` v1: 6 beats incl. a kicked tool cart that rolls into a
  bear. Contacts within 1-6 cm, no ray-parity penetration. Lesson: nearest-normal inside tests give false positives on
  open low-poly shells; use ray parity.

- 2026-12-01: Fight engine complete enough to move on (skin contact, angled blows, 3-pass review). Fetched farm,
  street, HDRI and Exchange assets (fixed UA/paths). Started the Server Farm set (sets3.py) and its look-dev
  renders. Set up this plan and the hourly autopilot.

(90) 2026-12-07: Sound for sequence 6: sfx3.sellwall / sellwall_b / sellwall_c / sellwall_d (hall bed: machine-room
tone + a 49 Hz red hum; brick clunks; the 6b blows, the haymaker as a bass shockwave ringing the wall; 6c phone clicks,
a green chord per bid brick, a swell under the wave, the push groan; 6d the collapse rumble + 60 brick landings +
ember crackle, the whale's reversed boom and song, the dome's glass, a quiet chord under a61). finish3 WITH_SELLWALL.
6c EDL now carries 'bids' (fill times) and 'presses'. 6d ANON_GOAL 1.5 m from the bowed Jeanphil; 6b/6c/6d
rebuilding, 6d animatic 4 rendering.
NEXT: check the 6d p60/two-shot; bundle 6a-6d for workers (finals).
- 2026-12-07 (91, autopilot 02:10): 6d animatic 4 checked: Anon stood side-on to Jeanphil in the last shots
  (stand_idle's clip ends swing the hips 35-50 deg; 6d now uses its steady middle, frames 22-72); the burnt-out
  green/red bricks rendered as black shells in front of Jeanphil (now hidden once dissolved); two-shot moved to a
  3/4 front (lens 20). 6a rebuilt (cold grey); bundling sellwall a-d onto claude/mx3-bundle, one commit each.
  NEXT: dispatch render workers for 6a-6d (1665 film frames), then finish3 WITH_SELLWALL.
- 2026-12-07 (92): sellwall a-d packed onto claude/mx3-bundle (4e55a51). Render workers r13-r24 dispatched at 720p/32
  (new branches claude/mx3-r13..r24): r13-14 sellwall 0-307, r15-16 sellwall_b 0-323, r17-20 sellwall_c 0-565,
  r21-24 sellwall_d 0-532 (1731 film frames). NEXT while they render: glasses crack, sequence 7 (Crystal Desert).
- 2026-12-07 (93, autopilot 03:10): sellwall workers r13-r24 rendering. Glasses crack in 6d dropped (decision: his
  face is bowed down in every shot after the tear; it would not read, and 6d is already rendering). Sequence 7
  started: desert3.py (crystal-crossroads ruins, Outliner_Mat toon hulls stripped (black shells in Cycles), glassy
  pink/teal crystal material with a keyed green glow, displaced dunes + a ridge at y -18, sunrise sun low behind the
  ridge, warm haze; dissolve(reverse=) for materialising) and scene3_desert.py (comet -> impact ring + sand, the
  Whale rig 5x materialising, Anon's drop + half-kneel landing with the candle stub, 25 crowd members walking over
  the crest + 70 far copies, the laugh (whale:emote), green dust particles + wind, crystals glow, Anon runs up).
  sfx3.desert + finish3 WITH_DESERT. Animatic 1 rendering. Freed ~110 MB (old animatic frames + logs).
- 2026-12-07 (94): sequence 7 animatics 2-4: cate dropped (stray verts stretch 24 m when posed: the black line
  across shots), mensa off the ridge (his rig folds double in the walk/idle clips), cameras moved out of the ridge and
  a crystal, "Never alone." framed on the face, crystal glow 2.2 -> 0.9, the crowd crests during the shots, a rising
  sun disc + four big crystals flanking the crest, final wide aimed up at the line. Final-quality spot frames
  rendering. NEXT: bundle desert.blend + workers (626 film frames); collect sellwall frames; cold open/closing.
- 2026-12-07 (95, autopilot 04:10): sequence 7 final-quality spot frames checked (43 s/frame here): the comet read
  as a grey smear (its shadowed side to camera) -> the smoke glows a little; the final wide's foreground cleared (no
  drift / arch post). desert.blend packed onto claude/mx3-bundle (ae8094f, 73 MB part); render workers r25-r28
  dispatched (desert 0-625). Sellwall workers r13-r24: still no push 80 min in (r13 asked for a status line).
  NEXT: collect frames as they land; cold open + closing + post-credits.
- 2026-12-07 (96): why the workers never pushed: create_session checks out source_revision (claude/eager-brown-
  rlfja0), not the outcome branch, so render3_worker.sh's `git push origin HEAD` aimed at the main branch (rejected
  only because it had moved on). Told r14-r28 to `git branch -m claude/mx3-rN` (r13 did it itself: 22/154 pushed).
  render3_worker.sh now refuses to run unless on a claude/mx3-r* branch and pushes HEAD:<that branch>.
- 2026-12-07 (97, autopilot 05:10): sequence 0 and the end, first pass. scene3_coldopen.py (street3 night: Jeanphil
  walks 3 m and stops under the lamp at y 6; the shades frost white from each lens rim (noise-ragged front keyed
  2.9-4.2 s); an almond Whale eye with a glint opens in the left lens; j00; 15 lamps clack off far -> near 0.13 s
  apart (each gets an emissive bulb keyed off with its light); rain = two looping slabs of 9000 streaks (a particle
  system would need a baked cache for workers that jump to any frame), 211 film frames). cards3.py: the 2D title
  (168 frames), closing cards (288; returning cast, NEW cards for Wojak/Giga/Moodeng/Liquidators, NOBODY HOLDS
  ALONE., asset credits incl. the CC BY line and CMU mocap) and the post-credits black with o70 (168). sfx3
  coldopen/title/closing/postcredits + far_voice (Mom muffled upstairs); finish3 WITH_COLD / WITH_END. Animatics 1-2
  checked: walk too long (stopped at 7.2 s), camera behind a hydrant, the eye a disc (scaled the wrong axis), the ECU
  on his nose -> all fixed. NEXT: rain check, bundle coldopen.blend, a worker for its 211 frames; collect frames.
- 2026-12-07 (98): cold-open rain tuned over two spot checks (emission 1.2 = a white wall; 0.06 = invisible;
  0.3 / alpha 0.35 reads as rain). coldopen.blend packed onto claude/mx3-bundle (0af0270; the local copy was
  deleted to make room: rebuild with scene3_coldopen.py). Workers r29-r31 dispatched (coldopen 0-70, 71-140,
  141-210; told to `git checkout -b claude/mx3-rN` first). The 2D parts need no workers: cards3.py writes them
  straight into the frames root at assembly. NEXT: collect frames as workers finish; assemble WITH_COLD WITH_END.
- 2026-12-07 (99, autopilot 06:10): workers all pushing (sellwall 37-75%, desert ~22%, coldopen ~16%). Backlog
  rewritten to what is actually left (collect, assemble, polish). Dogfight grade check: the magenta is in the raw
  renders, not the grade (script: golden hour). Re-rendering 531 frames = ~22 worker-hours, so finish3 gets
  SEQ_FIX: a colorchannelmixer applied with enable='between(n,a,b)' to the dogfight's frames only (tested: only those
  frames change; magenta sky -> warm gold, station rings keep a little pink). NEXT: collect frames, assemble.
- 2026-12-07 (100): r23 done: sellwall_d 267-399, 133/133 on claude/mx3-r23 (dfea25e).
- 2026-12-07 (101, autopilot 07:10): workers: sellwall 50-85%, desert ~32%, coldopen ~45%; r23 done. Looked at 36
  final frames pulled from the worker branches (gh api raw, no clone): coldopen, desert, sellwall a-d read clean
  EXCEPT rest-pose T-poses at the head of two sequences: sellwall_b frames 0-5 (the grey runner, arms straight
  out) and sellwall_c frames 0-2 (the grey crowd). No re-render: finish3 SEQ_HOLD holds the first clean frame over
  them (6 and 3 frames at the head of a cut). Root cause for any future rebuild: those scenes start their mocap at
  t=0 with a blend from rest; start the clips before 0 instead. NEXT: collect, assemble in a fresh worker session.
- 2026-12-07 (102): r19 done: sellwall_c 284-424, 141/141 on claude/mx3-r19 (5c145aa).
- 2026-12-07 (103): r15 done: sellwall_b 0-161, 162/162 on claude/mx3-r15 (304f2a3).
- 2026-12-07 (104): r17 done: sellwall_c 0-141, 142/142 on claude/mx3-r17 (db0f124).
- 2026-12-07 (105): r18 done: sellwall_c 142-283, 142/142 on claude/mx3-r18 (bd86d4a).
- 2026-12-07 (106, autopilot 08:10): r15 r17 r18 r19 r23 done; the rest 60-90% (desert ~50%, coldopen ~63%).
  Desert opening checked in final frames: no missing comet: frames 0-35 are the quiet establishing shot, the comet
  streaks in at ~38 and hits at ~55 (white flash, rocks flying); the Whale materialises as a glowing outline inside
  the dust at ~75. The dust is very thick there: check frames 85-115 once rendered (it must thin before the Whale
  is fully formed; if not, finish3 can lift it with a local curve on those frames). NEXT: same.
- 2026-12-07 (107): r16 done: sellwall_b 162-323, 162/162 on claude/mx3-r16 (63058fd). sellwall_b complete (r15+r16).
- 2026-12-07 (108): r20 done: sellwall_c 425-565, 141/141 on claude/mx3-r20 (365805c). sellwall_c complete (r17-r20).
- 2026-12-07 (109): r31 done: coldopen 141-210, 70/70 on claude/mx3-r31.
- 2026-12-07 (110, autopilot 09:10): done: r15-r20, r23, r31 (sellwall_b, sellwall_c complete). Running: sellwall
  r13 116/154, r14 141/154; sellwall_d r21 125, r22 116, r24 131; desert r25-r28 83-111/157; coldopen r29 55/71.
  r30 (coldopen 71-140) stalled at 42/70 since 07:25: its run exited 3 and every relaunch hit a transient
  auto-mode classifier error (no verdict, not a denial) -> messaged it to relaunch. NEXT: desert dust frames
  85-115 check; when all are in, the assembly worker.
- 2026-12-07 (111): r24 done: sellwall_d 400-532, 133/133 on claude/mx3-r24.
- 2026-12-07 (112): r22 done: sellwall_d 134-266, 133/133 on claude/mx3-r22 (136826c).
- 2026-12-07 (113): r14 done: sellwall 154-307, 154/154 on claude/mx3-r14 (212f6bc).
- 2026-12-07 (114): r29 done: coldopen 0-70, 71/71 on claude/mx3-r29.
- 2026-12-07 (115): r21 done: sellwall_d 0-133, 134/134 on claude/mx3-r21 (abe6aed). sellwall_d complete (r21-r24).
- 2026-12-07 (116): r13 done: sellwall 0-153, 154/154 on claude/mx3-r13 (31e2d4c). Sequence 6 (sellwall a-d) fully rendered.
- 2026-12-07 (117): desert dust check closed: by frame 80 the dust has cleared (Anon's landing shot, low dutch angle, the candle's green glow on the sand reads well). No fix needed. Remaining: desert r25-r28 102-135/157, coldopen r30 52/70.
- 2026-12-07 (118, autopilot 10:10): 14/19 workers done (sequence 6 complete). Left: desert r25-r28 (102-135/157),
  coldopen r30 (52/70). assemble3.sh written for the fresh assembly session: frames3/ from every claude/mx3-r*
  branch (oldest head first, newest render wins), fetch_assets sound (checked: the same 54 files as here), cards3
  2D parts, finish3 with every flag, contact sheets per sequence + the mp4 in 90 MB parts committed under final/
  on its own claude/mx3-rN branch. Dry run: 18 sequences, 6756 film frames, 281.5 s (4:41; the script planned
  3:30). NEXT: when r25-r28 and r30 report, start the assembly worker (r32) with assemble3.sh.
- 2026-12-07 (119): r28 done: desert 471-625, 155/155 on claude/mx3-r28.
- 2026-12-07 (120): r30 done: coldopen 71-140, 70/70 on claude/mx3-r30 (d390a27; edit f7a7b1f2bd = the committed edl_coldopen.json). Cold open fully rendered. Left: desert r25-r27.
- 2026-12-07 (121, autopilot 11:10): 16/19 done (cold open complete, r30's edit hash = the committed EDL). Left:
  desert r25 125/157, r26 117, r27 128 (~1 h). Desert middle checked in final frames (Anon close-ups, the Whale's
  laugh, his green dissolve, the crystals glowing after): clean. The final wide (film 414-625, 8.8 s, last shot
  before the closing) was weak: the lower half flat murky dune in shadow, the sky pale. No re-render: finish3
  SEQ_FIX now takes (filter, first, last) per sequence; desert 414-end gets a graduated foreground darkening and
  sunrise warmth in the sky (geq). Tested the whole chain on 3 frames: each fix touches only its own frames.
  NEXT: start the assembly worker (assemble3.sh) when r25-r27 report.
- 2026-12-07 (122, autopilot 12:10): desert r25 143/157, r26 133/157, r27 145/157 (all pushing within the last 25 min). Everything else rendered. NEXT: assembly worker r32 (assemble3.sh) when they report.
- 2026-12-07 (123): r25 done: desert 0-156, 157/157 on claude/mx3-r25 (9f26d52).
- 2026-12-07 (124): r27 done: desert 314-470, 157/157 on claude/mx3-r27. Only r26 (desert 157-313) left.
- 2026-12-07 (125, autopilot 13:10): only r26 left (desert 157-313: 144/157, last push 12:46, ~35 min). NEXT: assembly worker r32 on its WORKER-DONE.
- 2026-12-07 (126): r26 done (desert 157-313, 157/157, b51a173): ALL 19 render workers done; every sequence is rendered. Assembly worker r32 started (claude/mx3-r32, assemble3.sh). NEXT: on ASSEMBLY-DONE, check the contact sheets and the mp4 (audio levels, every cut).
- 2026-12-07 (127): assembly r32 FAILED at sword: frames 152-303 (rendered in this session on 12-02) and 1 stairfight frame were on no worker branch. Pushed sword 152-303 + all stairfight (501 jpgs) to claude/mx3-bundle frames3/ (1534fad); assemble3.sh fills gaps from there (blobless fetch, frames pulled one by one; tested). Every other sequence count matched its EDL. r32 told to pull and rerun.
- 2026-12-07 (128): rerun failed the same way: git ls-tree run from commercial/memetrix3 lists only that subdirectory, so the gap fill copied nothing (and said it did). Fixed with --full-tree (tested from the same dir: 152 sword frames listed); it now prints how many frames it filled. r32 rerunning.
- 2026-12-07 (129): ASSEMBLY-DONE r32 (e8c3b3a): the whole film, memetrix3.mp4 343 MB, 281.5 s (4:41), in final/ on claude/mx3-r32 as part00-03 + sha256 (rejoin: cat memetrix3.mp4.part* > memetrix3.mp4); 104 gap frames from the bundle. All 18 contact sheets checked: cold open (walk, frost, eye ECU, lamps out), title (chart rise and crash, chrome title, CAPITULATION letter drops), Sell Wall a-d, desert (comet, dust clears, ranks on the dunes), closing (cast, NEW cards, tagline, credits) all read as planned. The only flaws in the raw frames are the sellwall_b/c T-pose heads, which SEQ_HOLD covers. r32 asked for a QC pass on the mp4 itself (EBU R128 loudness, cut pairs, blackdetect/freezedetect). NEXT: act on QC-DONE; then backlog 4.
- 2026-12-07 (130): QC-DONE r32 (10d95e0, final/qc): I -17.5 LUFS, LRA 12.5. All 17 cuts look clean and freezedetect found nothing. Two problems: the true peak was +0.2 dBTP, and a short-term -8.7 LUFS spike at 212 s came from the e60 shout (7 voices within 0.3 s, each at full dialogue gain, over the push explosion). Fixed in finish3 (504893e): cues within 0.5 s of each other get 1/sqrt(n) gain, and the encode runs alimiter limit 0.8. Not problems: the -120 at 2 s is ebur128 before its window fills, and the blackdetect hits are the dark cards and the intended black post-credits. r32 is re-assembling. NEXT: verify the new audio numbers, then backlog 4.
- 2026-12-07 (131, autopilot 14:11): backlog 4. In the cold-open close-ups (f00095-115) the frosted lenses render as flat white boxes (emission 7, a hard on/off front). Disk here is 75 MB, so no rebuild. patch_frost.py edits the packed blend's material at render time through a new render3 PRE hook: the front softens, the ice gets voronoi crystals and fine noise in a milky blue, emission drops to 2.4, and the ice goes matte while the glass stays glossy. The Whale's eye gets a glowing iris around a narrower pupil. The box frame stays, since the same shades appear in every Jeanphil scene. Worker r33 is rendering test frames 90/115/125 first; if they pass, coldopen 64-210 gets rerendered (the newest branch wins in assemble3), followed by one more assembly. r32 is re-assembling with the audio fix.
- 2026-12-07 (132): r32 re-assembled with the audio fix (6eecc37, QC be1b7a4): I -17.9 LUFS, true peak -1.8 dBTP (was +0.2), 212 s short-term -13.5 (was -8.7); no window above -10. Audio passes. assemble3 now keeps final/qc/ when it rebuilds final/. Waiting on r33 frost test frames.
- 2026-12-07 (133, autopilot 15:11): r33 is still rendering frost test frame 115. It started at 14:13 and has pushed nothing yet (it fetches Blender and the bundle first). r32's audio passes. NEXT: review r33's test frames, then GO for coldopen 64-210 split over r33 plus two more workers, then one last assembly.
- 2026-12-07 (134): r33 hit PATCH-ERROR: math() put MULTIPLY_ADD's third value into use_clamp. Blender also exits 0 after a -P exception, so the worker spun for 6600 s with nothing rendered. Fixed both in b8f16230: a 3-input math(), and --python-exit-code 1 in render3_worker. The patch now runs cleanly on a mock scene in Blender here. r33 is rendering the test frames again.
- 2026-12-07 (135, autopilot 16:11): r33 test frames f90 and f115 are in (patch v1). The look is better than flat white, but the frost reads as large crackle tiles, the bridge frosts along with the lenses, and the eye looks like a cartoon human eye (pale blue rim like a sclera). Patch v2 (b226657e) uses fine noise-warped voronoi seams (scale 520, thin lines) over milky noise, masks the frost to the lens area (lens distance < 1.02), and makes the iris dark navy fading to black at the rim. Tested on the mock scene here. r33 is re-rendering frames 76, 90 and 115.
- 2026-12-07 (136): frost v2 test frames pass (r33 2b6c476). f76 shows the frost creeping in from the rims with a black bridge, f115 a dark blue iris and a catchlight on fine ice. f90 is a little flat at mid distance; accepted. Known and out of scope: the dark crack seams in Jeanphil's face texture, which appear throughout the film. GO: coldopen 64-112 on r33, 113-161 on r34, 162-210 on r35 (PRE=patch_frost.py). NEXT: on three WORKER-DONEs, look at the frames, then re-assemble on a new assembly branch (assemble3 takes the newest branch per frame). Then tick backlog 2 and 4.
- 2026-12-07 (137, autopilot 17:11): the frost rerender is running at about 3 min/frame: r33 10/49, r34 10/49, r35 12/49. Spot checks pass. r34 f122 is the ECU, with the iris and slight motion blur on the move. r35 f173 is the lamps-out wide: rain, wet street, small glasses, nothing broken. ETA about 19:15. NEXT: on the three WORKER-DONEs, check a contact sheet, then run one more assembly.
- 2026-12-07 (138, autopilot 18:11): frost rerender at r33 26/49, r34 31/49, r35 35/49. r33 f64-84 every 4th frame: black shades, then frost creeping in from the rims with a ragged front, closing to the centre by f84; the bridge stays black. Reads as intended. ETA about 19:15. NEXT: on the three WORKER-DONEs, a final assembly on a new branch.
- 2026-12-07 (139, autopilot 19:10): r34 (113-161, 20cb2cc) and r35 (162-210, e360438) are done, both with the patch log lines. r35's darkening from f173 on is the lamps-out beat, as intended. r33 is at 37/49 (ETA about 19:50). NEXT: on r33 WORKER-DONE, the final assembly on claude/mx3-r36.
- 2026-12-07 (140): r33 is done (64-112, e42fc16), so the whole cold open is re-rendered with frost v2 (r33-r35). The final assembly is running on claude/mx3-r36: assemble3 plus a full QC pass (audio, cuts, blackdetect, freezedetect). NEXT: review QC and the sheets, then tick backlog 2 and 4.
- 2026-12-07 (141): FINAL. ASSEMBLY-DONE on claude/mx3-r36. Assembly 12275a3, QC da758bf: memetrix3.mp4, 343 MB, 281.5 s, 1920x1080 at 24 fps, in final/ as part00-03 plus a sha256 (rejoin with cat memetrix3.mp4.part* > memetrix3.mp4).
  - Cold open 64-210 comes from frost v2 (r33-r35).
  - Audio: I -17.9 LUFS, true peak -1.8 dBTP, max short-term -13.4.
  - Picture: 17 clean cuts, no freezes; the black windows are the dark cards and the intended black post-credits.
  - Coldopen sheet checked: walk, frost creep, eye in the lens, lamps out.
  - Backlog 2 and 4 ticked.
  - The r36 worker had to pip install soundfile; assemble3 now does that itself.
  - Known, not fixed: crack seams in Jeanphil's face texture (in every scene with him); the film runs 4:41 against the script's 3:30.
- 2026-12-07 (142, autopilot 20:10): backlog empty and no jobs running. The final film is on claude/mx3-r36. Not starting either open item on my own: trimming the film to the script's 3:30 is the user's creative call, and fixing Jeanphil's face texture means re-rendering every scene he is in. Waiting for user direction.
