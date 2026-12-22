# Gunna reference analysis (the user's five screen recordings)

Tracks: "so far ahead", "empire", "fukumean", "HIM ALL ALONG", "bread & butter". Ads were cut out first. Each song
was split into vocals, drums, bass/808 and "other" (melody instruments) with Demucs. Then:
- instruments: AudioSet tagger (AST) on each stem;
- drum pattern: kick, clap and hats found per band and placed on a 16-step bar;
- 808: notes, slides and range by pitch tracking;
- chords: chroma templates;
- vocals: word timing from Whisper on the vocal stem, loudness and pitch of every word, syllable onsets on the grid.

The script is `tools/analyze_refs.py`. Audio, stems and transcripts stay out of the repo, and no lyrics are written
here.

Accuracy notes:
- The beat grid is anchored on the clap. It is solid for fukumean, HIM ALL ALONG and bread & butter (clap exactly on
  beat 3 of every bar), rougher for so far ahead, and missing for empire, which has no drums.
- Numbers from a separated stem are estimates. The tagger is weak on stems (low probabilities); only its top
  instrument per stem is trusted.
- I can't listen. Everything here is measured.

## The beats

| | fukumean | HIM ALL ALONG | so far ahead | bread & butter | empire |
|---|---|---|---|---|---|
| Tempo | 129 | 129 | 82 (feels 164 half-time) | 85 (feels 170) | ~83 |
| Key | C# minor | E minor | D minor | F major / A minor | Bb major / G minor |
| Lead instrument | piano, brass stabs later | piano, keys, organ | piano | almost none (melody 8 dB quieter than the others) | plucked guitar only |
| Kick | beats 1 and 2 | 1, the "and" of 1, 2 | sparse | 1, the "and" of 1, 2 | none |
| Clap/snare | beat 3 only | beat 3 only | 3 (plus extra hits) | beat 3 only | none |
| Hi-hats | steady 8ths | steady 8ths, small rolls before beat 4 | steady 8ths, small rolls | steady 8ths | none |
| 808 | slides on 74% of notes, C#1 to E3 | low (A0 to D#2), few slides | slides on 78%, very low (D1-E1), long notes | long held notes (about 5 beats), few slides | none |
| Chord loop | mostly the i chord, turnaround v - iv | i - IV - VII - V (Em A D B) | i - iv - VI (Dm Gm Bb) | F to Fm to Am (major turning minor) | I - iii - vi - IV |

What they share:
- **Half-time trap.** The clap is on beat 3 only, the kick stays in the first half of the bar, and the hats run
  plain 8ths with a small roll now and then. No busy triplet hats.
- **Piano is the main melody** in three of the five. One song is guitar only, and one has nearly no melody at all.
- **The beat is sparse.** The melody sits about 8 dB under the vocal, and the 808 is as loud as the vocal or louder.
  The voice and the 808 carry the song.
- **Dark minor loops that barely move:** one chord for most of the bar, with a single turnaround.
- **Choir sound.** In fukumean the vocal stem holds a wide stack of voices, 4 notes at once, in the intro and quietly
  under the verses. That is the choir/vocal-chord layer. The tagger did not label it "choir", but the chord stack
  and the stereo width match one. The other songs' hooks are doubled (wider stereo) rather than choir-backed.

## The vocal

- **Timing:** syllables land within about 10 ms of the 16th-note grid. That is tight, not lazy or late.
- **Pitch correction:** 60-77% of voiced frames sit within 20 cents of a note. That is clearly tuned but not
  robotic.
- **Stereo:** verses are a single, nearly mono take; hooks are doubled (wider).

**Which words he hits hardest.** These are the loudest 20% of words compared with their neighbours:
- 80-85% are content words (nouns, verbs, adjectives, names, numbers), against 56% of all words. Little words
  ("the, my, I, it") are never the punch.
- In the melodic songs the punch goes on the **rhyme word at the end of the line**: 54% of emphasized words in
  fukumean are line-final, against 25% of all words; in HIM ALL ALONG it is 38% against 17%.
- In HIM ALL ALONG the punched words are also sung about **2 semitones higher** than the words around them (line
  ends +2.5). He lifts the rhyme word up. In fukumean the line ends drop slightly instead, which sounds more
  conversational.
- In bread & butter (straight rap) the loudness is even across the line. The punches cluster in the second half of
  the bar, and 2-syllable words get punched more often (27% against 17%).
- The punches land mostly on 16th notes just before the beat, not on the beat itself, which gives the bounce.

**Where the words fall in a bar** (16 steps, the clap on step 9, which is beat 3):
```
beat:          1 . . . 2 . . . 3 . . . 4 . . .
fukumean v1     :.-:#-#--=#.  .      words
                    -# - ####  -     punches
HIM ALL ALONG  .: :.-.-.=:#.: -      words
               .-       :.#-..#      punches
```
(blank = nothing, then . : - = # from a few to most)

- **fukumean:** the line starts on beat 1 or 2, packs the middle of the bar, punches around the clap, lands the rhyme
  just before beat 4, then rests on beat 4 to breathe.
- **HIM ALL ALONG:** the line starts around beat 2, fills the 16ths between beats, punches hardest on the step
  before beat 4 and on the last step of the bar (a pickup into the next line).

**Flow recipe from this:**
- Start the line late (on beat 1 or 2), not with a long pickup.
- Keep the little words light and quick in the middle.
- Put a content word on the rhyme and have it land just before beat 4, a little higher in pitch.
- Breathe on beat 4, or use the last 16th as a pickup into the next line.
