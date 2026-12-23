# plan.py, line by line

Seconds are reel seconds. `FR` is one frame (1001/30000 s); `n * FR` turns a frame into seconds. Frame numbers count from 0. Everything is optional except
`NF`, `WORDS`, `EYE`, `LAY`, `CAM`, `CAP`. Copy patterns from `examples/bakery-page/plan.py`.

| Name | What it is |
|---|---|
| `NF`, `END` | Length in frames and seconds. The cut has about 0.4 s of real footage after the last word. |
| `FIX` | `{"cloud": "Claude"}` changes a word everywhere, `{88: "Here's"}` one word. |
| `JUMPS` | `[(first frame of the new shot, "what hides it")]`. `new_reel.py` fills in the frames. |
| `MORPH` | `{jump: (4, "flow")}` blends two shots across a jump inside a move. `flow` when the two poses are close, `fast` (3 frames) when they are not, `cut` for a very small jump. |
| `EYE`, `CROP`, `LAY` | Measured. `LAY[name] = (scale, canvas x, canvas y of EYE, split open)`: 0 speaker full frame, 1 split, 2 the picture fills the frame and the speaker waits below. |
| `SHIFT` | `[(until frame, dx, dy)]` in 4K px, cancels a camera nudge between recordings. Measured; empty is normal. |
| `PATCH` | `[(from, to, file, second in file)]` takes frames from elsewhere, for a longer tail or to keep the speaker moving under a slide. |
| `TOE` | `(until frame, levels in, levels out)` brings one recording's blacks to the others. |
| `CAM` | `[(centre, length, layout after it)]`. Length .62 is a move. Length 0 changes the framing on a cut and needs a burn there. A move that hides a jump is centred on it: `(452 * FR, .62, "P")`. |
| `REFS` | `[(from, to, "S" or "F", file, second in file, speed, (x, y, width), options)]`. A split needs a picture from before it opens (0.31 s before its centre) until after it closes. File `"code"` is the code wall, `"wall"` the reel wall. |
| `WALL` | Five rows of five `("clip name", second)`; the middle one is where it starts. |
| `MONT`, `MEND` | `[(first frame, clip, second, (x, y, width), options)]`, ending at frame `MEND`. `"@name"` reads `assets/ref/name.mp4`. |
| `FLASH`, `PUSH3` | Frames of the montage that open a new group: a short light flash; a caption that must leave. |
| `BURNS`, `LOOP` | `[(first frame of the new shot, "burn-20")]` and the clip for the loop. Clips and peaks: `reels-shared/kit/burns/v/burns.json`. |
| `CAP` | `[(first word, last word, place)]`: `F` on the chest, `S` under the seam, `H` low under a full-screen opening. |
| `FIRST` | `{word: second}` holds a phrase back, for example until the headline has gone. |
| `HOT` | `[((lead first, last), (key first, last), (serif words,), second it leaves)]`. |
| `MUSIC` | `under` (dB, 19.5), `bar` (seconds of one bar, for another track; the bundled bed is 3.333), `bars`, `splice=(second, bars back)`. Empty works it out. |
| `COVER` | The cover's second. |

## Options for a picture

`Y` canvas y of the chosen point. `wait` holds the first frame that long. `lift` below 1 brightens the mid-tones. `gain`, `floor` (near-black to black),
`sharp`. `bd` what continues past the clip's edge: `e` its edge, `r` mirrored, `k` black. `fix` a function on the raw frame, for example to correct its colour. `open` for an
opening that fills the frame and then makes room for the speaker (see `hook-onscreen`), with `shade` for the dark band behind a low caption.
Montage only: `rate` slows it, `max` stops on a frame, `black` / `cut` blanks or continues below a source row, `fade` falls to black between two source rows,
`pool=0` turns the vignette off.

## The headline

Spoken:

    HOOK = dict(kind="spoken", size=(98, 340), keyat=(300, 372), out=1.70, zoom=1.035, covers=(0, 1, 2),
                lead=[(330, 306, [("Sites", .10), ("don't", .50)])], key=[("sell", .835, .062)])

`lead` is a list of lines `(left, top, [(word, second)])`; `key` is `(word, second of its first letter, seconds between letters)`. `covers` lists the words it
replaces, so the checker knows they are on screen. If the words aren't in `WORDS`, give `said="…"` instead. Pick a key of four to six letters; make it span about
x 140 to 940 and sit just above the head.

On screen only: `kind="screen"`, `lead=[(left, top, "It has no")]`, `key=[("taste.",)]`, `serif=True`, and `move=(centre second, y, scale)` if it shrinks as the split opens.

## The light

`LIGHT` holds a path of canvas points and when the head of the light is where. To reuse the example's under another word, keep the path and add one offset
to every time, so that `"K"` lands 0.03 s before the first letter. Move the points only if the word sits somewhere else: `k` is under the first letter, `w` beside
the last, `top` above, `left` where it turns, `behind` how far it runs behind the head. `whoosh` is the sound's peak. `first` above 0 only if it is already lit on frame 0.
