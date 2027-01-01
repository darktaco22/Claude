# The user's script (2027-01-01), word for word in substance
Look: living, breathing comic book with Grease Pencil; "more of an animation style like this" = the Across the Spider-Verse trailer (technique only, no owned characters or designs).

1. **Photorealistic dark room.** Nobody there. He left Meme Royale open on his computer. (The user will send a clip of what the room should look like.) The camera slowly moves in on the photorealistic screen.
2. **Through the pixels** of the screen, into the computer.
3. **Through the internet**: "a crazy special effect", a zooming ride.
4. **Meme Royale's game**: the characters on the battlefield, fighting. One of them (Pepe) gets **sucked up** out of the game by the internet itself, with crazy effects.
5. **Imagine's world** (the website/studio Meme Royale was made on): a massive facility like the big hall with all the characters in the reference, a futuristic **mall with many levels**, clearly not our world. Pepe walks around looking at the characters and props of all the Imagine games.
   - he looks up: a game character flies past
   - he looks right: a storefront, "a hole in the wall almost", and inside it is literally the game
   - idea reference: Wreck-It Ralph, characters of many games in one metropolis
6. Games to feature: **Baton Factory** (major), **Arcadia**, top games (army shooters), recent ones (fighting games). The user will send the website link; look at the games there.
"This is going to be like a big build."

## Decisions
- 2027-01-01: the user saw the three look frames (neon street close-up, leap over the roof at dusk, wide on the ledge) and said: "I like this style. This is the style I want for when he's in the internet dimension." = `develop.py` + `gink.py` + `town.py` as committed on that day. Do not drift from it.
- Room reference: a Blender-made, very cluttered desk room (blinds, leather chair, lamp, two monitors, mugs, papers, figures, haze). We use its **night** mood. Hand-held feel, slow push to the screen.
- Games: https://imaginestudio.fun/play (323 games; list in `/api/play/games` of the backend). Flagships: Arcadia (hooded red wanderer, `arcadia.imaginestudio.fun`), Baton Factory (shiba CEO, `baton.`), Meme Royale, Neetopia (`neetopia.`).
- "All the other games need to be made in the same style so it looks like they all kind of share the same 'code' ... they all come from the same place. Imagine games universe." => every game model (Arcadia, Baton Factory, samurai, knights, cowboy ...) goes through `gink.py` + `develop.py` with the same ink, dots and lights. No game keeps its own render look.

## 2027-01-01, newest (replaces the Glitch story of the long version)

"We don't have to use the music. I kinda liked it in the teaser but maybe after he lands in the imagine universe we can transition to different cinematic music. Also let's make the music video about him running around and helping in different games, not a fight scene with "glitch" I think that would show more of an adventure."

"Not a music video sorry" (same day: it is an adventure FILM, not a music video).

"Yeah I like that more, he helps them across imagine games. Also can we make the characters just a small bit more clear like in the spider verse video I showed you for an example. I love the style of the environment and I don't think we should change that at all unless some visual glitches are found but I think if the characters were a bit more crisp then it will make everything kind of pop a bit more." (same day)

"Wow it looks incredible. Some special effects can kinda change styles every now and then like into the spiderverse did it. Use that as reference for a lot of the special effects and camera work too." (same day; technique only, no owned characters or designs)

## Notes on the finished adventure version (2027-01-01), word for word
- "Lots of glitches the animations need to be much better for everything. Needs lots more work. The effects are kinda mis placed too. I didn't really like it that much honestly."
- "The glitches where the style changes with special effects needs to make sense and happen when it makes sense."
What that means here: a style change needs a cause in the story and starts AT that cause (a door between worlds, a really big hit at its point of contact, something powering up). No other flips. Effects are fired by the action (contact point, real speed), never by hand-typed coordinates. Characters move with real clips, blended, feet locked, on ones. Judge motion from consecutive frames, never from single stills.
- On the Arcadia proof (2027-01-01): "Yes but I don't like how it immediately switches styles when he started running. It was pretty clear and made it look ai generated."
What that means here: the movement is approved for the whole film. Every shot of a place keeps EXACTLY the same finish: no smear or wash over one shot and not the next (the chase had `zoom` + `held`: sharpness halved and the figures paled on the cut). Speed is shown by the run, the camera and the grass.
- Right after, on the same clip: "The paint splatter for his environment switches back to the original style when he starts running and it's really obvious and looks bad."
Done about it: no wipe from one style to another anywhere (the water/blueprint/woodcut/8-bit/newsprint/crayon/ink/sepia/chalk entries are off, `adv.was()` returns None). A place has ONE look from its first picture to its last. Landing and chase are one unbroken take.
- 2027-01-01, later: "A noticed multiple other moments where the animations needed smoothing. Also noticed some visual glitches and strange animations that made no sense. Like when he kneels he just drops through the floor at the end, the players behind him float towards him instead of walk. It has many issues. Also the music isn't very fitting for the vibe of the game universe. It feels more like rpg adventure music when it needs more upbeat and cooler sounds."
What that means here: (1) the ending (`alone`, `lineup`, `relay`, `home2`) is redone next: a real sit-down ON the floor, everybody WALKS in with planted feet; (2) the orchestral score is out: upbeat electronic game music from his landing on (synth bass, arps, plucks, big drums; no hi-hats), at the song's tempo so the hand-over is one groove; (3) every old shot is watched in motion for pops, sliding and floating before it goes back in.
- "Just keep working on it overall, lots we can fix and add into it to make it much more entertaining." -> free hand: fix, add, more fun in every game.
