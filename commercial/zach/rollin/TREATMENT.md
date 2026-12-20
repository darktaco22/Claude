# "Dead Man Rollin'": music video treatment (2:03 cut)

A professional 2005 Houston rap video, made in Blender. Not deadpan: flashy, confident, shot like a big-budget
Hype Williams-era video. Zach is the star. The song is the user's Suno track (third person, about Zach); cut list
in `cut.py` (`cut.json`).

## Research (2026-12-20)
- **Houston slab culture:** old American sedans (the classic is a boxy '80s Cadillac Fleetwood or Brougham) with
  "candy" paint (layers of translucent paint over metallic, so it looks wet), "swangas" or "elbows" (chrome wire
  wheels whose spokes poke out like cones) on whitewall "vogue" tires, a popped trunk with a neon sign and speakers,
  TVs in the headrests. Driving style is "swangin'": slow side-to-side weaving down the street, not LA hydraulics.
  Songs: "Still Tippin'", "Sittin' Sidewayz", "Ridin'" (2004-05).
- **Fashion:** oversized white tees (XXXL, past the hips), baggy jeans or Dickies, fitted cap, white sneakers,
  big iced chains with a medallion, diamond watch, diamond earrings, and gold/diamond grills (Houston's signature).
- **Video grammar (Hype Williams school):** fisheye close-ups and low angles (the subject's face bulging toward the
  lens), banks of lights, slow motion on big moments, saturated colour, smoke, cuts on the beat (twice as fast in
  the hook), quick whip pans and flash frames between sections.
- **Tools:**
  - Blender 4.2 Cycles has a real fisheye (`cam.data.type='PANO'`, `panorama_type='FISHEYE_EQUISOLID'`).
  - Principled BSDF has Coat and Thin Film, which together give the candy paint its wet, iridescent shimmer.
  - Poly Haven (CC0) supplies night skies and the street dressing: street lamps, a fire hydrant, chain-link fence,
    utility boxes, power poles, concrete barriers, trash cans.
  - No usable free '80s Cadillac exists, so the slab is built from code. Its boxy shape suits that.

## Zach, 2005 edition
- White XXXL tee over baggy dark jeans, a fitted cap (he always wears one), white sneakers.
- Iced Cuban chain plus a big diamond "DMR" medallion, a diamond watch on the wrist, diamond studs.
- **A grill:** gold with diamond facets on the front teeth, shown in grins and in fisheye close-ups.
- He doesn't dance with his arms. He has ALS, and the song's own line is "he ain't lift a finger". Instead his chair
  does the moves (swangin' left and right, a hop on the big hits). His head nods to the beat and his face sells it:
  grin, grill flash, brow up, shades down. The crew, the cameras and the lights do the rest.
- **His chair as a slab:** candy-paint shell, chrome swangas, whitewalls, neon underglow, a mini popped trunk on the
  back with a neon "DEAD MAN ROLLIN'" sign and speakers.

## Locations (2 builds)
1. **Light-bank stage:** black void, smoke, rows of light tubes that switch on with the beat (the intro).
2. **Houston street at night:**
   - under a freeway overpass, wet asphalt, sodium street lamps, skyline glow, haze;
   - a candy-paint slab with its trunk popped (neon sign, speakers, TVs);
   - his robot crew from film 3 as the posse, with onlookers;
   - an open garage ("candy shop") where a robot arm sprays candy paint;
   - a cop stop with red and blue lights;
   - the slab interior for the ride.

## The cut (video time)
| time | part | picture |
|---|---|---|
| 0:00-0:20 | spoken intro | Stage: light banks pop on one row per beat; Zach silhouetted in smoke. "Patient number twenty-two": chip glint. "No hands": ECU of iced hands and watch, still. "Dead Man Rollin'": full blast, fisheye grill grin. |
| 0:20-0:34 | hook | Street: Zach swangin' in front of the slab, crew behind, onlookers staring. Cuts every beat; fisheye low angles; "nah": slow head shake and grill grin. |
| 0:34-1:30 | verse 1 (16 lines) | One gag per line, cuts every half bar: computer in the dome (orbit, chip glows); robot drill (sparks, slow-mo, in the candy shop); doctor and Zach's brow; cursor moving on the trunk TVs; "TUESDAY" on an LED marquee; crew flexing 2005 Bluetooth earpieces ("hands-free"); hands on vacation (watch glints, tiny umbrella drink on the armrest); cop stop; flashlight on the grill grin; think-and-drive down the street; lane change with amber blinkers on the chair; swangas ECU; battery 90 % and a "ROME 5,382 MI" sign; chip blinking blue in the slab's mirror; TV static clearing into a crisp shot. |
| 1:30-1:45 | hook | In the slab: Zach riding passenger, a woman at the wheel (seen only from behind, never named), fisheye from the dash, city lights streaming; his chair strapped on the roof. |
| 1:45-2:03 | outro, chopped and screwed | Slow motion, ghost trails (still the hype grade: the user chose hype for the whole video); the chair swangs away under the freeway; neon trunk glow; fade. |

## Quality gates before any render
1. A still of every new asset under the shot lighting. Read every word on screen (no mirrored signs).
2. Automated clipping check on every shot frame: distance from Zach's hands, back, legs and feet to the chair
   meshes. No vertex may sit inside the seat, back or armrests.
3. An animatic contact sheet: start, middle and end of every shot, plus a frame every 2 s.
4. Fix, re-check, then render on workers.
