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
