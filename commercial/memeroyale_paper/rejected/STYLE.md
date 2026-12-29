# How the paper episode looks and moves

The user (2026-12-28): "South Park has a very distinct animation style when it comes to pretty much everything. Make sure you understand what to do before continuing."
We take the technique, never their characters, town, logo, voices or a shot.

## From people who made that show
- Lucas Walker, senior animator for six years ([Game Informer, 2016](https://gameinformer.com/b/features/archive/2016/10/21/the-secrets-behind-south-park-s-pain-staking-animation)):
  "you blink before you speak and your head always turns before the body"; four views a character (left, right, front, back); poses and hands are *swapped*, not bent ("a slider that turns off one piece
  of geometry and turns on another"); "every single shadow is an individual piece of geometry"; "almost the exact same process as stop motion"; movement is sold on comic timing;
  the notes they give are "too floaty", "too digital", "make it crappier".
- Ryan Quincy, director of animation ([Creative Bloq, 2008](https://www.creativebloq.com/animation/profile-ryan-quincy-5089324)): colours come from scanned construction paper.
- [Wikipedia](https://en.wikipedia.org/wiki/South_Park): simple geometric shapes, mostly primary and secondary colours, shown flat from one angle, deliberately jerky; children share one build and are told apart by
  clothes, hair and hats.
## My own reading of the look (not sourced)
- Everything faces the camera like cards on a table. No perspective, no light from a side, no gloss. Floors are a flat strip.
- Heads are huge, bodies are a stub, no knees and elbows. Adults: same shapes, taller, smaller head.
- Walk: the whole card rocks left, right, left and hops; feet do not step. Held still otherwise. No easing, no overlap, no squash.
- Talking: mouth cards swap, the head nods a little on loud syllables. Listeners stare. Then one blinks.
- Camera: locked. Wide, two shot, single, hard cuts. A push in only when it is the joke.
- Shadows: thin, hard, close. Paper grain fine enough to see only in close-ups.

## What was wrong in the first test
Sun lamp and deep soft shadows (looked like expensive stop motion), wobbly edges, too many small parts, camera drifting, limbs rotating smoothly.

## Rules for the engine (`cut.py`)
1. Clean shapes: circles, ovals, straight cuts. Every sheet carries its own thin offset shadow card. No lamps at all.
2. One body for all memes, one for all adults. Difference = head, colour, one prop.
3. `say()` blinks two drawings before the first word. `turn()` swaps the head first, the body two drawings later.
4. Poses pop: a pose lasts at least 4 drawings, nothing travels between poses.
5. Nothing over a face. Order: body < arms < head (hands may come in front of the chest).
6. A joke gets a held, silent, completely still frame.
