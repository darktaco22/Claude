# "Meme Royale" music video: black world / white world

170.6 s, 24 fps, 16:9, true black and white. 88 shots cut on the song's own grid (130.06 BPM, first downbeat 0.297 s).

## Idea
The memes live in a black world: black sets, one hard light, nothing on screen ever quite white. Pepe climbs a staircase of
candlesticks to the moon in every chorus, higher each time. When the song stops dead (bar 56) the god candle stands up out of
black water: the first true white in the film. It floods the frame and the next chorus plays **reversed**, black figures on
white. The bridge is one candle in a dark room. The last chorus, on the moon, has both worlds at once.

Verse 1 plays the cards (each line of the lyric is a card's power). Verse 2 climbs the game's arenas in order, basement to
penthouse, then three towers fall and the king with them.

## Rules, and where they come from
| Rule used here | Source |
|---|---|
| Channel mix first, grade under it. Green-heavy lifts the frog, red-heavy for skin and fire, blue-heavy (orthochromatic) for ice | [RedShark: colour is still important in B&W](https://www.redsharknews.com/production/item/6827-colour-is-still-incredibly-important-even-if-you-are-shooting-in-black-white) |
| A mask per character to part them from the ground (render object index, `lift` / `bg`); distinct greys; contrast held back on moving detail so it never strobes | [RedShark: color grading in black and white](https://www.redsharknews.com/post-vfx/item/143-color-grading-in-black-and-white) |
| Black ground with light figures *or the reverse*; no mid-grey haze; push both ends; grain; one idea per frame | [RedShark: want emotion? go black and white](https://www.redsharknews.com/production/item/2986-want-emotion-go-black-and-white) |
| Contrast built on set, not in post; underexpose for inky blacks | [RedShark: RED Epic Monochrome field test](https://www.redsharknews.com/production/item/361-red-epic-monochome-field-test-with-video) |
| Shadows about 4 stops down for drama (negative fill) | [RedShark: negative fill](https://www.redsharknews.com/negative-fill-and-what-its-for) |
| 8:1 key to fill in the black world, near 4:1 in the bridge | [StudioBinder: lighting ratios](https://www.studiobinder.com/blog/lighting-ratios/), [low-key lighting](https://www.studiobinder.com/blog/what-is-low-key-lighting-definition/) |
| Small, distant sources; blinds and window cookies; flags (the slit across Pepe's eyes) | [StudioBinder: hard light](https://www.studiobinder.com/blog/what-is-hard-light-photography/) |
| Side light for texture, back light for separation, light the ground for a silhouette | [StudioBinder: film lighting techniques](https://www.studiobinder.com/blog/basics-of-film-lighting-techniques/) |
| Shadows as characters (Mama on the stairs, the laughing wall) | [StudioBinder: film noir](https://www.studiobinder.com/blog/what-is-film-noir/), [chiaroscuro](https://www.studiobinder.com/blog/what-is-chiaroscuro-definition-examples/) |

House rules: white tops out at 0.92 until bar 57.45. World flips and hard flashes stay under 3 a second. No lip sync.
The characters are memes, never "cartoons". No cards that stand for real people.

## Shot list
`edl.json` (written by `dump_edl.py`) has ids, frames, bars, grades and a line on each shot.

Moon: NASA SVS / LRO. Earth: NASA Blue Marble. Both public domain. Characters, props and cards: the user's own game.
