# The kit: every piece a scene can use

Defined in `engine/src/film.src.html` (engine) and `engine/src/scenes/00_kit.js` (kit). All positions are in
frame pixels (1080 x 1920). `p` is the parent element (a scene, a group, a card). Most pieces are centred on
`(cx, cy)`. Every piece returns its element unless noted.

## Time and words

| | |
|---|---|
| `W[i]`, `WE[i]`, `TX[i]` | start, end and text of script word i |
| `DUR` | the film's length in seconds (last word's end + `tail`) |
| `scene(id, t0, t1, o)` | a new layer shown from t0 to t1 (`null` = to the end). Logs a whoosh at t0 (`o.sfx`, `o.gain`). Returns the layer |
| `grp(p)` | a full-frame group that moves as one: the "camera" of a scene |
| `ground(t, dots, rings, d)` | fade the dot grid and the ring arcs to these opacities (0-1) at t |
| `tl` | the scene timeline (GSAP): `tl.to(el, vars, time)`, `tl.set(...)`, `tl.fromTo(...)` |
| `ticks.push((T) => ...)` | run code on every frame with the time T (counters, text swaps) |
| `hash(n)`, `clamp(v, a, b)`, `lerp(a, b, u)` | helpers |

## Moves (each logs its sound; `o.sfx: false` silences, `o.sfx: "kind"` swaps, `o.gain` in dB)

| | |
|---|---|
| `pop(el, t, o)` | springs up from small. `o.from` (0.35), `o.to` (1), `o.d` (0.6), `o.ease` |
| `rise(el, t, o)` | travels in from below. `o.y` (110), `o.d` (0.7), `o.ease` |
| `out(el, t, o)` | shrinks, blurs, fades in 0.3 s. `o.scale`, `o.blur`, `o.d`, `o.x`, `o.y` |
| `drift(el, t0, t1, from, to)` | slow zoom (default 1 to 1.035) |
| `spin(el, t0, t1, deg)` | slow turn |
| `stroke(path, t, d, ease)` | draws an SVG path |
| `typeInto(el, text, t0, dur, o)` | types text in, one letter at a time (key clicks). `o.fixed` keeps the width |
| `sfx(t, kind, gain)` | a sound by hand: `pop up whoosh swish ding shutter marker scribble tick impact riser`, or a file name |

## Narration

`say(lines, o)`: see `docs/scenes.md`. Classes `b B s i box obox`; options `cy fs maxW x bullet out`.

## Building blocks

| | |
|---|---|
| `mk(p, cls, css, html)` | a div (class `abs` = absolutely placed) |
| `svg(p, x, y, w, h, inner)` | an SVG element |
| `bx(p, cx, cy, w, h, css, html)` | a box centred on (cx, cy) |
| `tile(p, cx, cy, s, inner)` | white rounded app tile with the big shadow |
| `circ(p, cx, cy, s, inner)` | white circle with the big shadow |
| `card(p, cx, cy, w, h, css, html)` | white card, radius 24, shadow, clips its content |
| `chip(p, cx, cy, html, css)` | small rounded label (returns a wrapper to animate) |
| `txt(p, x, y, html, css)` | text placed by its top-left corner |
| `wire(p, d, t, dur, css)` | a thin dark line that draws itself: any SVG path in frame pixels (`M V H`, `C` curves, `A` arcs). Returns its `<svg>` |
| `img(src, size, css)` | an `<img>` html string; `LG("github.svg")` = `assets/logos/github.svg`, `IC("laptop.svg")` = `assets/icons/laptop.svg` |
| `lineOf(i)` | `[first, last]` word index of the script line word i is on |
| `SH`, `SHS`, `flexc`, `CX` | the big shadow, the small shadow, flex-centre css, the frame's centre x (540) |

## Objects

| | |
|---|---|
| `star(p, cx, cy, s)` | the Claude asterisk |
| `clawd(p, cx, cy, w, o)` | the orange pixel mascot. `o.eyes: "band" \| "closed"`, `o.color` |
| `codeCard(p, cx, cy, w, h, o)` | dark editor window. `o.lines`: your lines (code, a config, a terminal); without it, this film's own code. `o.diff: true` shades `+` lines green and `-` lines red. `o.file`, `o.fs`. Returns `{ el, bar, view, body, rows, lh }`: scroll by tweening `body`'s `y`, light a line with `rows[i]` |
| `browser(p, cx, cy, w, h, url)` | light browser window. Returns `{ el, bar, urlEl, content }`: put things (or a `vid`) in `content` |
| `phone(p, cx, cy, w, h)` | phone with a black bezel and island. Returns `{ el, screen }` |
| `fileIcon(p, cx, cy, s, label, colour)` | a file with a coloured band ("MP4") |
| `xBadge(p, cx, cy, s)`, `check(p, cx, cy, s, colour)` | dark circled cross, green tick |
| `markTile(p, el, cx, cy, t, kind, s)` | stamps a cross (`"x"`, dims `el`, marker sound) or a tick (`"check"`, ding) |
| `ICON.warning(s)`, `ICON.gear(s)`, `ICON.question(s)` | small drawn icons (html) for tiles |
| `vid(parent, id, x, y, w, h, r, { at, from })` | a clip of this film playing in a window (`docs/plates.md`) |
| `still(n)` | src of still frame n of this film (`assets/stills/fNN.jpg`), for film strips and flipbooks |
| `plate(id)`, `put(el, x, y, w, h, r)` | low level: the clip wrapper, and place it |

## Recipes (whole pieces from the example film)

| | |
|---|---|
| `waveCard(p, cx, cy, i0, i1, o)` | the voice's real waveform for words i0..i1, a playhead running across, each word dropping onto it as it is said. `o.w` (940), `o.h` (380), `o.bars` (56) |
| `ampBars(t0, t1, n)` | n bar heights (0-1) from the voice's real loudness, for your own meters |
| `chatPhone(p, cx, cy, o)` | a phone with a chat app. `o.title`, `o.icon`, `o.first` (assistant's opening line), `o.placeholder`, `o.user`, `o.accent`. Returns `{ el, screen, msgs, turn }`; `turn(text, tTypeStart, tSend, reply)` types, sends, and the reply fades in; the thread scrolls itself |
| `progressCard(p, cx, cy, ta, tb, o)` | a bar fills from ta to tb with a counter, then says Done (ding). `o.label`, `o.done`, `o.total`, `o.unit` |
| `endCard(o)` | the comment-for-a-DM ending, held to the end: a comment box types the keyword and posts, a DM with the file drops in. `o.keyword`, `o.wKey` (keyword's word index), `o.wSend`, `o.wHi`, `o.file`, `o.fileSub`, `o.fileIcon`, `o.avatar`. Only with a real freebie |
| `followCard(o)` | the plain ending: a profile card whose Follow button turns to Following on a word. `o.wFollow`, `o.name` (handle), `o.line` (default `config.json` → `bio`), `o.avatar` |

Both endings make their own scene from the start of their script line; the scene before must be gone by then. The
scene file still calls `say(...)` for their words (see `examples/video-as-code/scenes/07_cta.js`).

## Logos

`python3 reel.py logo <slug> ...` downloads brand logos from Simple Icons (slugs as on simpleicons.org) in
their brand colour into the run's `assets/logos/`; `--color 2b2b2b` gets them in one colour. Already in
`engine/assets/logos/`: aftereffects, premierepro, davinciresolve, hyperframes, github, googlechrome, instagram,
elevenlabs, claude, gsap, html5, ffmpeg. A brand Simple Icons doesn't carry: save its own SVG from its press or
brand page as `assets/logos/<name>.svg`. Never draw a stand-in logo.

## Icons

`python3 reel.py icon <name> ...` downloads plain line icons from Lucide (ISC licence; names as on
lucide.dev/icons: laptop, user, save, git-branch, git-merge, folder, mail, calendar, lock, cloud, database...) in
the ink colour into `assets/icons/`. Show them in a tile: `tile(g, CX, 500, 240, img(IC("laptop.svg"), 130))`.
