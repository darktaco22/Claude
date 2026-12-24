# "Meme Royale" song: Suno sheet v3 (2026-12-24)

Lyrics: `lyrics.txt` (clean; "Meem" is a pronunciation spelling). Title: Meme Royale. v2: the user disliked "mama room" in the hook; it is now "Out the basement, up to the moon".
v3: the characters are MEMES, never "cartoons" (user correction); hook line 2 is now "Iced out memes, the whole platoon".

**Style of Music**
```
melodic trap, smooth low male rapper, loud dry vocal up front, half-sung on a few repeating notes, quick bouncy flow, tight on the beat, 130 BPM half-time, quiet dark minor pluck melody, wide choir chords, gliding 808s, clap on beat 3, steady 8th-note hi-hats, sparse beat, brass stabs on the chorus, polished autotune
```
**Exclude Styles**
```
slow flow, long held notes, loud melody, busy drums, hype man, screaming, distorted vocals, female lead, guitar, rock, boom bap, EDM drop
```
**Settings:** Style Influence ~80 %, Weirdness ~40 %, Variety 0 (v6 only, keeps the style text as written).

## What was wrong with "Wireless Drip" (measured on the finished Suno take, vocals split with Demucs)
| | Wireless Drip 3 | reference tracks | fix here |
|---|---|---|---|
| melody loudness vs vocal | 1-2 dB louder | 7-16 dB quieter | vocal first in the style, melody "quiet" |
| vocal onsets per second | 3.6-4.0 | 5.1-7.0 | longer lines, see below |
| different notes in a section | 11-14 | 5-11 | "half-sung on a few repeating notes" |
| syllables/s, verse 1 | 4.8, then 2.9 from line 9 | about 5 | same |
Suno stretched 8-14 syllable lines over two bars. Each verse line is now 18-21 syllables with a rhyme in the middle and
at the end, so two bars holds about 5 syllables a second even at the slow setting. This is a bet until a take is measured.

## Writing plan
- Hook: one rhyme sound, equal line lengths, title answered by the crowd four times.
- Verse 1: the deck worn as drip (Cold Wallet = ice, Diamond Hands = rings). Effects match `data.js`.
- Verse 2: the arena ladder in game order (Basement, Backyard BBQ, Strip Mall Lot, Plaza After Dark, Muscle Beach,
  Trading Floor, Casino, Cold Storage, Penthouse), then a match. It doubles as the video's location list.
- Skipped on purpose: cards that stand for real people (Alon, Cupsey, Mitch) and the car brand in the penthouse arena.

## Checking a take
Split with Demucs, then `python3 tools/measure_take.py NAME STEM_DIR START END`. `tools/check.py lyrics.txt` counts syllables.
Want: "other" at least 6 dB under the vocal, 5+ onsets per second in the verses.
