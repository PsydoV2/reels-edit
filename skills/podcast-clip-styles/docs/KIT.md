# The kit

A film is two files in the project folder (`$REELS_HOME/<name>/`). `film.py` writes the page: the look, each scene's markup, the sound.
`film.js` holds time: how the footage is framed, and what every element does on which word.
`python3 clip.py build` joins them with `kit/kit.js` and `kit/kit.css` into `index.html`.

## film.py  (`from kit.page import Film, ink, hero, heroline, pencil`)

| call | what it does |
|---|---|
| `f = Film(__file__)` | reads `project.json` (fps, size, length). `Film(__file__, end=16.4)` to end earlier. |
| `f.plate_pos = "37% 50%"` | which part of the footage stays in frame when it is cropped (9:16 from a wide source). |
| `f.font(family, file, style=, weight=)` | a font file from the project's or the skill's `assets/fonts`. Unique family names only. |
| `f.css(text)` | the look and every drawn thing's CSS. Define `--accent`. Positions are px on the film's own size. |
| `f.scene(id, html, ground=None, origin=, base=1, drift=.015)` | the next scene. No ground = the speaker's footage shows. `ground="night"` = a painted ground from look.json. `drift` is a slow push-in per second; `origin` is where it pushes toward. |
| `f.move(t, "right"/"down", settle=12, leave=20, sfx=, vol=)` | between two scenes: the camera slides, fastest at `t`. Higher numbers are snappier. A soft whoosh is placed on it unless `sfx=None`. |
| `f.under(html)` | inside the footage's own frame, above the picture: a colour wash, a still that covers a source cut. Give elements `class="under"` to fill it. |
| `f.over(html)` | fixed to the screen, above everything. |
| `f.sfx(name, at, vol)` | a sound whose loudest moment lands on `at`. Names: `kit/sfx.json` (`tick-1`, `pop-2`, `whoosh_soft`...). Volumes 0.12 to 0.4. |
| `f.burn(name, peak, opacity=.6)` | a film-burn clip from `reels-shared/kit/burns` (`burn-02`, `burn-20`, `burn-33`...), brightest on `peak`. |
| `f.music(until=T)` | cut the bed off at T (make it with `clip.py music`). |
| `f.close(t)` | two black bars shut the frame, closed at `t`. |
| `f.write()` | last line. |

Markup helpers (they return HTML strings; x, y, size in px):
- `ink(t, d, x, y, size, text, cls)`: lead words that appear letter by letter from `t` over `d` seconds (the time it takes to say them).
- `hero(id, x, y, size, text, cls)`: a big word, hidden until film.js brings it in.
- `heroline(x, y, size, [("break", 9.56), ("even?", 9.84)], cls)`: big words that each rise on their own time, no JS needed.
- `pencil(id, path_d, width)`: a hand-drawn stroke inside an `<svg>`; draw it with `draw()`.
- Anything else is plain HTML, SVG or `<canvas>`: cards, charts, counters, photos (`<img>` from `assets/img`).
  Give drawn SVG paths `pathLength="1"`. Things that appear later start at `opacity:0`.

## film.js  (`const K = Kit(), { tl, $, $$, at, set, on, drive, rng, E, step, rise, decode, word, draw, pop } = K;` ... `K.done();`)

| call | what it does |
|---|---|
| `K.shot(id, (t) => [zoom, x, y], "35% 33%")` | how the footage is framed during footage scene `id`; the last argument is the point the zoom holds still (the face, from `work/face.json`). Zoom at least 1.05, always creeping: `1.06 + 0.015 * t`. |
| `rise(sel, t)` | a word comes up letter by letter and settles. |
| `decode(sel, t, d, seed)` | a word arrives as accent-coloured digits that settle into letters over `d`. |
| `word(container, text, a, b, {c, st})` | one big word at a time in the same spot, from `a` until `b`. |
| `draw(sel, t, d)` | a stroke draws itself. `pop(sel, t, {from, rot})`: lands with a small overshoot. |
| `on(sel, a, b)` / `set(sel, vars, t)` | show from `a` (to `b`) / set anything exactly on a frame. |
| `tl` | the GSAP timeline: `tl.fromTo(sel, {...}, {..., duration, ease, immediateRender: false}, at(t))`. |
| `at(t)` | snaps a time to just before a frame edge, so a change lands on the frame. Use it for anything timed to a word. |
| `drive(t, d, fn)` | run `fn(p)` with p from 0 to 1: counters, canvases, anything computed. |
| `K.slide(sel, (t) => [x, y])` | move something by a function of time, smeared by its own speed. |
| `K.crop((t) => [x%, y%])` | when the footage is cropped to fit (a wide source in a 9:16 film): which part stays in frame. `new` writes one that keeps the face centred, with one setting per camera angle of the source. |
| `K.each((t) => ...)` | run something every frame. |
| `step(t, c, settle, leave)` | the camera's own curve, 0 to 1 around time `c`: for pushes that should feel like the moves. |
| `rng(seed)` | seeded random numbers. `E` is `Math.exp`. |

How it fits together: scenes sit side by side on a board in the order written, each `f.move` shifting the next one
right or down. A scene is visible from just before the move into it until just after the move out. The footage is
one video under the board; it hops to its next scene while a ground covers it, which is why two footage scenes
cannot be neighbours. Content in a scene lags its ground slightly during a move (depth) and drifts in slowly while
it is on. The final render runs at four times the frame rate and blends down, and the kit smears fast moves to match,
so moves have real motion blur; a draft render has none.

## Patterns worth copying

- A counter: `drive(at(4.4), 0.44, (p) => el.innerHTML = fmt(Math.floor(Math.pow(10, 6 * p))))`.
- A wall of marks on a `<canvas>`, drawn from `rng` inside `drive`.
- A chart line in two colours: the same path twice, each inside a `clipPath` (below and above the line).
- A sheet that steps up a row per sentence: `K.slide("#Bg", (t) => [0, ...])`.
- A source camera cut hidden by a still of the next angle (`f.under('<img id="still" class="under" ...>')`, `on("#still", a, b)`).
- A colour wash over the footage for the turn (`#wash` with `mix-blend-mode:multiply`, faded in with `tl.to`).

From the finished films in `looks-built/`:
- A soft pixel wipe: 160 px blocks that fade up and away in one colour, spread over 0.4 s, in 0.14, hold 0.04, out 0.26 (`cyan-glow`).
- Tall words tucked behind the head: the words sit in `f.under(...)` with the cutout video above them, so one `K.shot` moves plate,
  words and cutout together. Keep the words clear of a microphone, which the cutout leaves out (`amber-caps`).
- Handwriting that draws itself: letter outlines from `tools/script_paths.py`, traced in order, then filled. The pen starts
  0.1 s before the word so there is ink on screen as it is said (`gold-script`).
- A row of cards that slides, and a pull back until the clip is on a phone (`gold-script`).
- A torn paper edge that sweeps the frame and hides a camera cut underneath, with the old shot still running on the far side (`yellow-caps`).

More scene ideas that suit a clip with pictures:
- A pile: photos dealt one by one on each word, each a few degrees off, with a soft shadow. The last one lands square.
- A stop-motion run: six to eight pictures of one subject swapped every 3 frames while the speaker lists things.
- Giant words that melt in from a blur behind the speaker's cutout.
- An orbit: pictures circling one big word, passing behind it and in front of it.
