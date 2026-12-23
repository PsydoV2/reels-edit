# The look in numbers

For a 1080x1920 film at 29.97 fps.

## The gradient
- **Colour:** left edge `#001747`, a quarter in `#001a4a`, middle `#011f4d`, from three quarters on `#022250` and flat. Lightness only, one hue.
  It is a dark wall lit from the right, not a glow, not a mesh, no second colour.
- **Shape:** left to right only. Nothing changes from top to bottom.
- **Movement:** none. The same pixels in every scene, first to last. The calm is the point: type and camera move, it does not.
- **Grain:** fixed paper fibre, about half a level to one level in 255, slightly stretched sideways. You feel it more than see it. The whole
  film gets a light moving grain on top at export, which also stops the dark blue from banding.
- **Where it meets the speaker:** a long, drawn-out melt. Full above the head, about half at the collar, gone at the desk
  (`fade=(760, 1780)`, a smooth S curve). A short fade of 250 px or so reads as a cut-out; 1000 px reads as light.
  Never a line: the board itself also melts at its foot, so pulled back it has a top and sides but no bottom edge.
- **Between scenes:** it never changes colour. It slides down behind the speaker and lifts away again on its soft foot (never a cut: that looks like a glitch), or the camera leaves it: pull back and it is one board
  on a near-black app canvas (`#121114`), with rulers round it; whip away and you are on a screen; push in and it fills the frame again.
- **Why it works:** cool stage against a warm room. In a cool room use the `rust` palette.
- `engine/gradient.py` bakes it: `left`, `right`, `knee`, `fibre_amount`, `angle`. Keep the lightest channel under about 90.

## Layout (1080 x 1920)
| | Room | Stage |
|---|---|---|
| speaker size | whole height of the clip | about 7% larger |
| top of head | about y 660 | y 745 |
| headline | y 285-560 | y 285-650 |
| captions | 92 px above the head | 88 px above the head |
| backdrop | none, slight dark at the top | full to y 760, gone by y 1780 |

Screens are 820 px wide with a title bar and up to four rows, shown at 1.16 zoom, so the block ends just above the caption line.
Captions go above the head, never on the chin or chest: words there fight with the mouth and hands.

## Type
- **Heavy:** Archivo 900, width 102, tracked -0.03 em. Lowercase, solid white `#fdfbff`.
- **Serif:** Playfair Display Italic 400, squeezed to 86% width, -0.045 em.
- **Headline pair (lockup):** the serif is as tall as the heavy word and laps over its lower half. A 26 px gap in its shape is cut out of the heavy word, so they
  never touch. Heavy word 440-880 px wide.
- **Outlined letters:** `"St|ro|ke"` draws the letters between the bars as a thin outline. Once a film at most, when the word is about looks.
- **Captions:** Archivo 500, width 112, 58 px, one to three words, swapped hard on the word. A key word alone goes heavy at 100 px or serif at 104 px.
- **Screens:** Inter Tight 34 px.
- **Opener:** the same type in cream with the paper's texture in it.

## Motion
Everything is expo out: most of the travel in the first 3-4 frames, then a long settle, then still. Blur is real: the film renders at 240 fps and is
blended down with half a frame of shutter. Whips cross 1000-1700 px in a third of a second, so even at 240 fps they strobe; `f.cam` adds a smear along the
move, sized to the gap between two samples. The board, the paper and the footage-jump whip get the same treatment. No soft-focus blur, no fades longer than 5 frames.
- **Scene changes sit on whole frames** (the kit rounds them; a cut inside a frame shows as a double exposure) and **on the joins of the footage**:
  use `f.cut(t)`. If the clip already has jump cuts of its own, list their film times as `"jumps": [7.64]` in `film.json` so scenes change there too.
- **Word lands:** cut in at 110%, settles in 0.4 s. Or drops from above in 0.24 s with a smear.
- **Opener:** small for 0.25 s, jumps to size, then the camera dives 2.3 times closer to the small word in 0.34 s (`k=2.3, aim=(0, .22), land=600`), so all of it is in the picture; marker circle round it; three words pile up on the voice.
- **Room to backdrop and back** (`f.view`): the board travels the whole height in 0.5 s, slow-fast-slow, centred on the change, while the speaker glides from one size to
  the other and stays sharp. If the footage jumps at that moment the whole picture also whips the same way for 0.4 s, and the jump sits in the thickest frame of the smear.
  What is on the board rides with it: give its words, boxes and pointer an `out` 0.4 s after the change, and set the camera (`f.cam(t - .3, ..., 0)`) while the board is still out of
  sight. Things in the room clear off first: the tile drops back behind the head, the caption lifts out.
- **Out of the opener:** the paper is pulled up off the picture in 0.5 s and the speaker settles from a small push under it (`"reveal"`).
- **Words leave** with a short lift and fade (0.16 s), they do not blink off. Captions still swap on the word.
- **Fan:** opens from the right over 0.95 s, closes to the left in 0.36 s.
- **App tile:** rises from behind the shoulder in 0.7 s and stops half hidden by the head.
- **Whip:** 0.36-0.5 s with 2 degrees of tilt that straightens. Lands on the word, not after it.
- **Gather:** on the pull back, the screens slide in round the backdrop (`f.js("move", id, t, dx, dy, .6, "expo.inOut")`). Park them far enough out that none peeks into another scene.
- **Creep:** 2-6% over a scene, so a held frame is never dead.
- **Marker:** a felt pen circle right **round a whole word or row**, 0.36 s, thick and thin, its end passing outside its start.
  A loop hanging off half a letter looks like a mistake: it must hold what it circles, or leave it out.

## Rhythm
Opener 1.5-2.3 s, room 2-3 s, stage 2.5-3 s, question in the room 1.3 s, canvas run (0.8-2 s a screen), pull back, stage, room. A change of background or a whip
every 1.5 s on average, never two of the same kind of move back to back except inside the run of screens. Plain ending on the last word: it loops.

## Sound
The voice at one steady level, an air sound on nearly every camera move, a low hit on the opener's dive, on the reveal of the speaker and on the
tile, small clicks on ticks and pop-in words.

| Moment | Sound | Level |
|---|---|---|
| opener jump / dive | swish1 / whoosh1 + thump over a faint riser1 | .30 / .42 + .50 |
| words piling up | pop2 | .70 (a quiet file) |
| paper pulled off the speaker | whoosh1, then thump | .26, .34 |
| room to backdrop and back | whoosh_soft, starting 0.36 s before (plus whoosh1 when the picture whips) | .5, .2 |
| fan opens / closes | swish1 / swish2 | .30 / .16 |
| tile rises / lands | whoosh1 / pop1 + thump | .24 / .80 + .32 |
| every whip | whoosh_soft, starting 0.38 s before the word | .45 |
| tick | tick1 | .90 (a quiet file) |

**No music by default.** The voice and the effects carry it. Voice -15 LUFS before the mix, whole film -14 LUFS with peaks under -1 dBFS.
If a film should have music, `f.save(music="bed-upbeat.wav")` plays a bed from the shared kit (`~/.claude/skills/reels-shared/kit/music`) 16 LU under the voice; a full path plays your own file.
