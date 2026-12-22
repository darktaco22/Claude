# Suno prompt: "Wireless Drip" v3 (patterns measured from the user's Gunna reference)

The user sent two screen recordings of Gunna's "so far ahead / empire" (a two-part song with a beat switch). Ads in
the recordings were skipped. Measured with word timestamps (faster-whisper) and librosa on the full mix, so figures
are approximate (timing about ±0.1 s, pitch from the mixed track). Only rhythm, structure and rhyme technique are
used. No lyrics from the song are copied, quoted or stored here.

| Section | Tempo | Syllables/s while voicing | Syllables per phrase | Phrase length |
|---|---|---|---|---|
| Part 1 verse | ~108 BPM | 4.5 | 14 | 4.0 s, only 8 breaths in 61 s |
| Part 1 hook | ~108 BPM | 3.5 (1.8 overall) | 7 | 2.1 s, lots of space |
| Part 2 verse 1 | ~86 BPM (hats double, 172) | 5.0 | 14 | 2.8 s = one bar |
| Part 2 sung bridge | ~86 BPM | 3.7 | 8 | 2.3 s, held notes, a line repeated |
| Part 2 verse 2 | ~86 BPM | 4.9 | 21 | 3.7 s, runs over the bar line |

What that means for writing:
- Verses are long, flowing streams with very few pauses: about 14 syllables a line, one line per bar.
- He holds one rhyme sound for 4 to 9 lines in a row, then switches to a new one. The rhymes are often two
  syllables (like "motion/ocean"), and sometimes letters spelled out rhyme with each other.
- The hook is a short phrase of about 7 syllables, repeated three times with space around it.
- The sung part has 8-syllable lines, held notes and a repeated line.
- The voice is low and relaxed: about G2 to A3, roughly one octave. Even the rap holds steady pitches, so it is
  half-sung.
- Almost no ad-libs.
- The song switches beat halfway, from about 108 to about 86 BPM.
- Our first Suno take was 3.7 syllables a second, had two-bar lines and an ad-lib after every line. That is why it
  did not sound like him.

**Title:** Wireless Drip

**Style of Music:**
```
explicit lyrics, spacey melodic trap, otherworldly cosmic ambience, dreamy reverb guitar loop, floating synth pads, soft twinkling bells, dark gliding 808s, sparse crisp drums, double-time hi-hats, beat switch halfway, low relaxed smooth male voice, half-sung melodic rap, long flowing lines with few pauses, calm and precise, sung hook with space, polished autotune, dry vocal up front, almost no ad-libs
```

**Exclude Styles:**
```
ad-libs, echo ad-libs, hype man, screaming, aggressive, distorted vocals, boom bap, rock, female vocals, live drums, EDM drop
```

**Lyrics:**
```
[Intro: cosmic pads and reverb guitar, no vocals]

[Hook: sung, smooth, space between lines]
Wireless, out of this world
Wireless, out of this world
Wireless, out of this world
I just think it and it's mine

[Verse 1: long flowing half-sung rap, few pauses, one line per bar]
Never moved a muscle but they swear they see the motion
Diamonds in a pile on my neck look like the ocean
Doctor put the chip in, now my mind is like a potion
Ice on my wrist and the whole thing frozen
Twenty-two of all of 'em, I'm the one that got chosen
Think it and the door open, think it and it's open
Lookin' at the stars from the chair, I been floatin'
Everybody quiet when I talk 'cause they focused
They said I'd be nothin', now they sayin' I'm somethin'
Can't lift a finger, but you know that I'm stuntin'
Can't walk a step, but the whole world runnin'
Told 'em I was comin', never needed no budget
Coin got my name on it, D-M-R, and they love it
A-L-S tried to stop me, I said fuck it
Candy on the chair like a slab, it's a car
Started from a bed, now look how we came far

[Hook: sung, smooth, space between lines]
Wireless, out of this world
Wireless, out of this world
Wireless, out of this world
I just think it and it's mine

[Beat Switch: slower, darker, deeper 808, double-time hats]

[Verse 2: smooth rap, one line per bar, steady flow]
Woke up in the future, I'm the twenty-second patient
Moved the cursor with my mind and the doctors call it amazin'
Whole world watchin', every stream is a statement
Came up out the bottom with no stairs in the basement
Chair sittin' candy like I'm pullin' up a spaceship
Ice on my neck and my wrist, it's so blatant
They was countin' on the fall, now they mad they still waitin'
I don't lift a finger, still I'm movin' with greatness
Brain on the computer, that's the B-C-I
Talkin' through the screen, you would think I'm A-I
Purple in the clouds, I'm pullin' up in the sky
Body on pause, but my mind still fly

[Bridge: sung, held notes, soft]
Take me where the stars live
I don't need a body there
Take me where the stars live
Floatin' in the purple air
Tell my people I'ma be okay
I just went a little far away

[Verse 3: smooth rap, flowing, a little faster]
They said I was gone, I was locked in the zone
Text the gang with my brain, never touchin' my phone
Screen light at night, got a glow on my dome
Take the chair to the stars, take the stars to the throne
Mind on remote, I can feel it in my bones
They don't know how I'm movin', got 'em scared of the unknown
Out of this world, I'm a long way from home
Out of this world, I'm a long way from home

[Outro: sung softly, fading]
Wireless, out of this world
Wireless, out of this world
```

**Settings:** Weirdness about 40%, Style Influence about 70%. If the beat switch doesn't happen, regenerate; Suno
follows a [Beat Switch] tag in some takes and ignores it in others. If the verses come out sung, add "rap verses" to
the front of the style.

**Clean version:** change "I said fuck it" to "now I'm above it", and drop "explicit lyrics" from the style.
