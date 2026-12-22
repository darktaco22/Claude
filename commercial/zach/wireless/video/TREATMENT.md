# "Wireless Drip" music video: treatment

Song: `Wireless_Drip_3.m4a` (Suno, 3:19.2, 129.2 BPM half-time, bar 1.857 s). Format: 16:9. Rendered at 1280x720 in
Blender Cycles and finished at 1920x1080. **Nothing is reused from "Dead Man Rollin'"**: new chair, wardrobe, sets,
grade and edit. Only Zach's body and face carry over.

## What the references are, and how they were made
- **"so far ahead / empire" (DS4EVER visualizer).** A 3D-scanned, cast-resin bust of Gunna by Daniel Arsham. Arsham's
  "future relic" method: cast an object from the present in hydrostone or volcanic ash, erode its corners and edges,
  and fill the fractures with quartz, selenite or blue calcite crystals. The bust wears his chain and angular black
  shades, cracked open to ice-like crystal in places. The visualizer is slow macro dollies over the bust (lips,
  crystals, chain, shades) on a grey studio sweep, 3.3 s median shot.
- **"HIM ALL ALONG"** (dir. Spike Jordan). Warm, soft film look on location (golf course in the hills, coastal town at
  dusk, warm wood-and-plaster villa interiors, a horse arena, a deli at night). Lifestyle details: hands laying out
  jewelry, clothes on a bed, shoes, an orchid. Small monospace location supers in the lower corner. Fast cutting
  (0.73 s median), 30% of shots locked off, the rest gentle handheld.
- **"bread & butter"** (dir. Leff). Stark black and white in LA: palms against blown-out sky, a hillside modern
  house, dark interiors with hot windows, close macro passes over a car's curves, a bird crossing the sun, an aerial
  over switchback roads, a masked driver, hands on the wheel. Crushed blacks and blown whites, 0.83 s median shot.

## Measured grade targets (median over every shot of the user's recordings)
| Look | Black p2 | Mid p50 | White p98 | Saturation | Tint |
|---|---|---|---|---|---|
| RELIC (sculpture) | 0.04 | 0.41 | 0.64-0.69 | 0.10 | cool blue-grey shadows (0.23 0.25 0.27) |
| GOLD HOUR (film) | 0.066 | 0.27 | 0.675 | 0.27 | warm highs (0.60 0.59 0.53), neutral-warm shadows, no teal |
| MONO (B&W) | 0.016 | 0.21 | 0.99 | 0 | none |

`look.py` in post grades every frame toward these numbers and checks them. The ORBIT look (space) has no reference:
GOLD HOUR's soft film curve with deep violet shadows.

## Concept: "Out of this world"
Zach is patient 22: the man who moves things with his mind. The video treats him like a monument and a jet-setter at
once. In the RELIC chapters, a stone bust of Zach cracks open to show crystal underneath, and the cracks spread as the
song goes on. In GOLD HOUR he lives the life: a villa above the sea, a golf green where a robot caddie swings when he
thinks it, a bed laid with outfits. MONO is the flat-rap verse: hard, quiet power in black and white. ORBIT is the
bridge ("take me where the stars live"): the chair drifts through space with no body needed.

## Wardrobe and props (all new)
- **GOLD HOUR:** sand-coloured knit cardigan with chocolate tipping over an ivory tee, ivory wide-leg trousers,
  brown suede loafers, rectangular black shades, thin iced tennis chain with an iced "22" pendant, iced watch.
- **MONO:** black leather overshirt, black tee, black trousers, the same shades, a heavy iced Cuban link.
- **RELIC:** the bust is Zach's head and shoulders cast in grey hydrostone. Shades and chain are cast in stone too.
  Blue-white crystal grows out of the eroded cheek, the collarbone and the chain, and the Neuralink chip at the
  temple is a single clear crystal.
- **Chair (new design):** a low, sleek luxury power chair: satin black carbon shell, brushed titanium frame, cream
  quilted leather, thin spoked wheels with a soft white light ring. It reads as a grand-touring car, not a slab.
- **Car (MONO):** an unbadged long-hood grand-touring convertible in pearl white. No real brands or logos anywhere.

## Song map (section starts from the Suno lyrics file, refined on the drum grid)
| Time | Section | Chapter | Cutting |
|---|---|---|---|
| 0:00-0:29 | intro + hook 1 | RELIC: reveal of the bust, macro dollies, title card | 2-bar shots (3.7 s) |
| 0:29-1:14 | verse 1 (half-sung) | GOLD HOUR: villa terrace, golf green, bedroom, coast at dusk | 1-2 beats in the busy lines, 1 bar on the rhyme lines |
| 1:14-1:30 | hook 2 | RELIC: cracks spread, crystal glints | 1-2 bars |
| 1:30-2:14 | verse 2 (flat rap) | MONO: palms, hillside house, car curves, balcony silhouette, bird, aerial road | 2 beats to 1 bar |
| 2:14-2:34 | bridge | ORBIT: chair adrift, earth limb, violet nebula | 2-4 bars, slow |
| 2:34-2:50 | verse 3 | all three looks intercut, faster | 1-2 beats |
| 2:50-3:19 | final hook + outro | RELIC in orbit: the bust floats in space, crystal light, fade | 2 bars, final hold |

## Camera rules
- RELIC: 85-135 mm macro, f/2.8, slow lateral dollies and push-ins locked to bars, no shake.
- GOLD HOUR: 35-65 mm, f/2, soft handheld (shakify INVESTIGATION 0.3), low sun behind the subject, about 30% of shots
  locked off.
- MONO: 18-28 mm low angles up at palms and the house, 100 mm details on car curves, hard sun, silhouettes.
- ORBIT: 24-50 mm, slow arcs, no shake.
- Every shot goes through `cine.solve`, varied sizes and angles, no jump cuts. The clipping gate runs on every shot.

## Finish
Per-chapter grade (`look.py`) hitting the targets above, with film halation, gate weave on GOLD HOUR and fine grain
throughout. Monospace location supers ("COSTA AZUL, 22:00", "LOW EARTH ORBIT"): fictional places only. Title card in
the RELIC opening. A 1.43:1 matte on GOLD HOUR to match the reference player shape is optional: decide at the
animatic.
