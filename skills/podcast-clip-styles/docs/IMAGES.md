# Pictures for a clip

Scenes that want photos (a pile, a stop-motion run, an orbit) need 4 to 8 pictures each. Put files in the project's
`assets/img/` and place them in the scene as plain `<img>` elements.

## What to show

The picture is the thing the speaker names in that sentence, nothing cleverer. "Most of my regulars are cyclists" gets
cyclists. A row of pictures in one scene is the same subject from different angles, so the stack reads as one idea.

- **Real things come from their real source.** A product gets its own screenshots or press images. A named tool or
  company gets its real logo. An animal, place or object gets real photographs.
- **Generate only what has no source**: a mood, a made-up scene, a texture, an illustration in the film's look.
- **Never generate a real person's face**, and never put a generated face next to a real person's name.
- No watermarks, no text baked into the picture (the film's words are the text), nothing private.

## Where to get them

**Real photos.** The person's own pictures first. Then Wikimedia Commons and Openverse, which have public-domain and
Creative Commons photos: use CC0, public domain or CC BY, and save the title, licence and page address for every file in
`assets/img/credits.json`. Do not lift pictures from a search results page.

**Generated.** `picture.py batch` from `reels-shared` (see its `docs/pictures.md`), or any image generator you have the rights to use. One batch per scene:
- say the subject, the framing ("tight square crop, subject fills the frame"), and the look so the set matches, for
  example "black and white documentary photograph, hard light, film grain" for `podcast-collage`, "soft daylight, warm
  cream background" for `flower-collage-intro`, "high-contrast black and white, for two-colour print" for `riso-print`
- square for piles and orbits, 4:3 for a stop-motion run
- ask for variation between frames (angle, distance, pose) but one subject and one light
- check each picture before using it: no extra limbs, no garbled text. Four good pictures beat eight mixed ones
- if it costs money, plan the whole clip's pictures first, say what it will cost, and ask

## Making them fit

Crop with `object-fit: cover`, so the subject should be near the middle. Size: 800 px or more on the short side, JPG or
WebP. CSS can treat all photos of a film the same way (one ink, one border). For a stop-motion run that should feel like
movement, order the files so each is a small change from the last.

If pictures cannot be had, draw the thing in SVG or change the scene to one that needs none: a counter, a chart, one big word.
