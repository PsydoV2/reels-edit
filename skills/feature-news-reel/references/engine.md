# The engine and the explainer kit

The project runs on the narrated-motion-graphics loud engine (`src/film.src.html`).
- `assets/ae-motion.js` (window.AE) is copied in and loaded by `build.py`. It's the motion layer; see `references/motion.md`.
- `src/scenes/00_motion.js` comes first: the engine copy of motion-kit and its bindings. The helpers below use its curves.
- `src/scenes/99_end.js` comes last: it builds the camera from the moves the scenes queued.
- `00_setup.js` switches off the engine's ground, comet, HUD and captions, re-skins it white and adds the kit below.
- `00_ui.js` adds the product's UI (a neutral assistant app by default).

Scene files `src/scenes/*.js` are pasted, in name order, into one function (`build()`), so a top-level `const` in one
file is visible in later files. Everything moves on the GSAP timeline `tl` at absolute seconds. Never use timers,
`Math.random`, CSS animations or `onUpdate`: the renderer seeks frame by frame. For per-frame work, use `ticks.push((T) => …)`.

**Names the engine already owns.** Don't redeclare these: `ACC`, `BLUE`, `pop`, `svg`, `stroke`, `mk`, `$`, `EO`,
`clamp`, `logo`, `win`, `plate`, `put`.
- **`ACC` breaks the build silently.** A `const ACC` in a scene shadows the engine's global, so the engine's own code then
  hits it before it is set. The page throws, renders all black, and the syntax check still passes. The kit's accent
  colour is `BRAND`.
- **Engine functions get overridden.** A *function* named like one of the engine's quietly replaces it everywhere.

**Names the kit owns** (also don't redeclare at the top level of a scene):
- from `00_motion.js`: `MK`, `EZ`, `FR`, `curve`, `dur`, `react`, `spring`, `chain`, `cutOn`, `cutOff`, `typeOn`,
  `trackIn`, `scramble`, `revealWords`, `wipeOn`, `arcTo`, `anticipate`, `exitTo`, `popIn`, `wiggle`, `loopMove`,
  `controller`, `linkTo`
- from `00_setup.js`: `RIG`, `CAM`, `CAM0`, `CAMQ`, `CAM_HANDHELD`, `camFinish`, `camBreathe`, plus everything listed below
- `AE` is motion-toolkit's global; don't shadow it
- **Never `onUpdate`:** the renderer seeks silently, and GSAP skips `onUpdate` then. Use `ticks.push` or a property setter.

## Time

| Name | What it is |
|---|---|
| `W[i]`, `WE[i]`, `TX[i]` | start, end and text of script word `i` (indexes printed by `src/voice.py`) |
| `LINES` | each line of `script.txt` as `[first, last]` word index |
| `SENTENCES` | lines joined into sentences; the narration shows one sentence at a time |
| `S0(k)`, `S1(k)` | start and end time of sentence `k` |
| `DUR` | film length (last word end + `tail` in `project.json`) |

## Narration (type at the top)

`say()` runs for every sentence from `00_setup.js`. Words sit at the top (left 100, top 270, 880 wide, Inter 600 52 px), grey
`#c9c9c9`, and turn black as they are spoken. A white wash covers the top 640 px of the screen (solid to about 500), so the canvas never
fights the text. Four lines fit, so split a longer sentence in `script.txt`.

`SHOW` maps a word index to how it is written: `{27: "1.2", 28: "", 29: ""}` shows "one point two million" as
"1.2 million". It sits at the top of `00_setup.js` and is the one thing edited there per film (plus `BRAND`).

## The camera

`WORLD` is a 6000 × 6000 canvas. A shot places world point (X, Y) at screen (540, 1100) at scale `s`. The camera calls
queue moves. `99_end.js` builds them into AE keyframe tracks for X, Y and log zoom (zooms stay centred and even), adds the
handheld breath on `RIG` (`CAM_HANDHELD`), and throws if two moves overlap.

| Helper | What it does |
|---|---|
| `camSet(X, Y, s)` | the opening shot, instant. Call it once at the top of the first scene |
| `camTo(t, X, Y, s, d?, ease = EZ.heavy)` | glide to a nearby shot (same area): zoom into a sidebar, pan to the next field. Without `d`, the duration comes from the distance |
| `camFly(t, X, Y, s, d = 1, sMid = .42)` | travel to another area on `kit.heavy` while the lens pulls back to `sMid` and lands |
| `camPush(t, d, k = 1.05, dx, dy)` | a slow push (`kit.drift`). motion-toolkit: early in a hold if at all, never creeping late in a scene |
| `CAM_HANDHELD` | the handheld breath in px for the whole film (2.5 by default, 0 = off). `camBreathe` only acts when it is 0 |
| `CAM` | the current shot `{X, Y, s}` (updated by the calls above, in the order they are written) |

**Rules:**
- **Visible area:** at scale `s`, the visible world below the narration is X ± 540/s wide and Y − 500/s … Y + 820/s tall.
  Anything from a neighbouring area inside that box peeks into the shot. Move the area, or the shot.
- **Never overlap tweens.** Two `WORLD` tweens must not overlap: a hold (`camTo` with a long sine duration) starts after
  the flight that lands the shot has ended. Overlapping tweens fight, and the later one wins with a jump.
- **Fly timing:** a fly starts about 0.3 s before its sentence, so it lands as the first words are said.
- **Shot scales:** the in-product shots worked at 0.86-0.93 for the whole window, and 1.25-1.3 for a zoom into the sidebar or a
  badge.

## Appearing, typing, counting

| Helper | What it does |
|---|---|
| `appear(el, t, d?, from = {y: 36})` | an object (card, window, tile, chip) arrives on `kit.land`. Hidden until `t`, opacity snaps on in 5 frames, and without `d` the duration comes from the distance |
| `cutOn(el, t)` / `cutOff(el, t)` | supporting text (labels, source lines, captions) just arrives or goes. The default for text |
| `typeWrap(el, text, t0, dur)` / `typeOn(el, t)` | written text types on (wrapping on words / one line, stepped) |
| `trackIn(el, t)`, `scramble(el, t, s)`, `revealWords(el, t)` | a title's tracking settles / data decodes / words rise through masks (use sparingly) |
| `vanish(el, t, d = .16)` | a quick exit that accelerates out (`kit.leave`) |
| `popIn(el, t, response = .36)` | a spring landing. Use it, not the engine's `pop` (back.out), which the lint flags |
| `pulse(el, t)` / `press(el, t)` | a wind-up then a spring back / a button press |
| `stamp(el, t)` | a label slammed on from big on `kit.heavy` ("Not claimed", "Approved") |
| `chain(els, t, f)` / `react(i)` | a lead and its reactions at uneven offsets |
| `lightUp(el, t, tOff)` | border + background in the accent while it is said, then back |
| `landIn(el, t, {x, y, rot, scale, smear})` | an object thrown in on motion-toolkit keyframes, for the few fast movers |
| `tickMark(p, x, y, s).done(t)` | a status ring that fills green and draws its tick |
| `typeIn(el, t0, t1)` | types the text already in the element, with a person's uneven rhythm |
| `countTo(el, n, t0, t1, fmt)` | a number rolling up on `kit.land` |

## Lines, arrows, diagrams

| Helper | What it does |
|---|---|
| `wire(d, t, dur, {col, w, dash})` | an SVG path in world coords, drawn on (dashed ones fade in) |
| `drawPath(p, d, t, dur, o)` | the same inside any parent |
| `arrow(x1, y1, x2, y2, t, {col, w, head, dur, p})` | a line plus an arrowhead |
| `node(x, y, html, label, size = 210)` | a diagram node centred on (x, y), with a label under it. Returns `{n, l}`. Fill it with `NODE.circle(I.user)`, `NODE.brand(logoSrc)` or `NODE.list(["Products", "Prices"])` |

SVG strokes must be set with inline `style`. The engine's `svg.dr *` CSS overrides stroke *attributes* (white, 4 px).

## UI pieces

| Helper | What it does |
|---|---|
| `cardEl`, `txt`, `btn(…, "k" or "o")`, `fld`, `lbl`, `tag` | card, text, black / outline pill button, input field, field label, small tag |
| `modal(p, x, y, w, h, t, dimRect)` → `{md, dim}`, `closeModal(m, t)` | a dimmed backdrop + a modal card |
| `phone(p, x, y, w = 500, h = 900)` | a phone frame to put an app screen in |
| `rail(p, x, y, w, names)` → `{el, done(k, t)}` | numbered steps on a line that fill in as each is done |
| `statTile(p, x, y, w, h, label, n, t)` | a tile whose number counts up at `t` |
| `lineChart(p, x, y, w, h, vals, t0, t1)` | a line drawn left to right |
| `donut(p, x, y, size, [[fraction, colour], …], t)` | segments filling one by one (`stroke-linecap:butt`, or the segments draw as dots) |
| `dots(p, x, y, cols, rows, t)` | a grid of people-dots filling diagonally, every 5th in the accent |
| `dateTile(p, x, y, "MAR", "3", "Tuesday", t)` | a calendar tile |
| `checklist(p, x, y, w, [[label, value], …], times)` | rows that tick on their words |
| `ic(I.name, size, colour, strokeWidth)` | line icons. `I` holds pen, search, book, code, grid, store, phone, mail, globe, up, plus, file, upload, user, page, check, x, bot, id, chat, cart, star, lock, link, bolt, cal, chart, clock and gear |
| `BADGE(s)`, `TICK(s)`, `CROSS(s)` | blue verified badge, green tick, red cross |

**The cursor:**
- `curShow(t, X, Y)` shows it. `curTo(t, X, Y, d?)` moves it on an arc (x and y on different curves); without `d`, the
  duration comes from the distance.
- `click(t, target)` dips the pointer, spreads a ring and presses the target.
- `curHide(t)` hides it.

All of these take world coords. Inside the app window, get them from `APP.M(x, y)` (main area) or `APP.itemAt(el)` (sidebar).

## Product UI kit (`00_ui.js`)

**`appWindow(x, y, w = 1560, h = 1300, {items, chats, logo})`** returns `{win, sb, main, M, item, itemAt, page}`:
- `item(label, icon, "New")` adds a sidebar item. It is used for the new feature; the third argument adds the small
  "New" tag after the label, and `el.note` holds it so you can pop it.
- `page()` makes a main-area page. The first is visible and the rest start hidden; swap them with `swapPage(a, b, t)`.

**The chat pieces:**
- `appHello(pg)`: the centred "What can I help with?".
- `composer(p, x, y, w)` returns `{el, q, send, ph}`. `askFlow(pg, c, text, t0, t1, tSend, heading)` types the question,
  sends it, drops the composer and shows the user bubble.
- `answer(pg, text, t)`: typed answer text.
- `bizCard(p, x, y, w, {cover, logo, name, cat, h, badgeX})`: a business card as the app shows it.

**For another product:** rebuild these from its screenshots. Keep its real labels and wording, colours, radii and type
scale. If its UI font isn't Inter, load it in `film.src.html` and add it to the classes.

## Real images (receipts)

| Helper | What it does |
|---|---|
| `img(p, src, x, y, w, h, css)` | a cover-fit image |
| `imgCard(p, src, natW, x, y, w, h, [rx, ry, rw, rh])` | a rounded card showing a region of an image in its own pixels. Keep `rw / rh` = `w / h` |
| `goTo(c, region, t, d)` / `drift(c, region, t, d)` | glide to another region inside the card |
| `hilite(c, x, y, w, h, t)` | a yellow highlighter stroke over a line of the image (follows zooms) |
| `srcLine(p, x, y, "The Daily Byte · 3 March", t)` | the grey source line under a receipt |
| `R` | `"assets/real/"` |

These sizes worked on the canvas:
- headline cards: 460 wide, two side by side
- help-center quote: 920 × 345
- profile cover: 1120 × 274

## Footage plates

`vidCard(id, WORLD, x, y, w, h, t)` moves a plate onto the canvas, so it travels with the camera. Declare each
use in `src/plates.json`:

```json
{"id": "launch-claim", "src": "assets/plates/launch.mp4", "start": {"w": 45, "o": -0.2}, "end": {"w": 55, "o": 0.2},
 "media_start": 3.8, "rate": 1.3, "length": 48.6}
```

Crop a 16:9 launch film to the UI first, rather than scaling the whole frame down:
`ffmpeg -i film.mp4 -vf "crop=1080:1080:420:0,fps=30,format=yuv420p" -an -c:v libx264 -crf 16 -g 15 assets/plates/launch.mp4`.

To see which seconds show which UI, make a timestamped sheet:
`ffmpeg -i film.mp4 -vf "fps=1,scale=320:-1,drawtext=text='%{pts\:hms}':x=6:y=6:fontsize=22:fontcolor=red,tile=7x7" -frames:v 1 sheet.jpg`

## Sound

`src/mix_sfx.py` provides `hit(t, file, gain_db)` and `typing(t0, t1, n, gain)`. The `LEVEL` table at the top sets the level
for each kind of sound. A file whose name prefix is missing from that table raises a KeyError, and the OLD `sfx.wav`
silently stays in the render, so add a `LEVEL` entry for any new file.

The explainer plan:

| Moment | Call |
|---|---|
| Fly (camFly) | `hit(t + 0.35, "whoosh_soft.wav", 0)` |
| Glide (camTo) | the same at `t + 0.25`, −7 dB |
| Click | `"tick-1.wav"` |
| Typing | `typing(...)` |
| Send | `"pop-2.wav"` |
| Tile | `"pop-3.wav"` |
| Rail step or tick | `"pop-1.wav"`, −6 dB |
| Badge | `"ding-1.wav"` |
