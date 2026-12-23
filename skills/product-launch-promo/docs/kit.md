# The kit: every piece a scene can use

Defined in `engine/src/film.src.html` (engine) and `engine/src/scenes/00_kit.js` (kit). Positions are in frame
pixels (1080 x 1920). `p` is the parent (a scene group, a card, a panel). Pieces built after a `scene()` call take
that scene's ground colours through `TH()`.

## Time, scenes and the headline

| | |
|---|---|
| `W[i]`, `WE[i]`, `TX[i]` | start, end and text of script word i |
| `DUR` | the reel's length (last word's end + `tail`) |
| `scene(id, t0, t1, o)` | a full-frame stage from t0. `o.g`: `"light"` / `"dark"`; the sweep or dissolve and the camera are automatic (`docs/scenes.md`). `o.enter`: your own starting pose; `o.still: true`: no camera |
| `grp(p)` | a full-frame group on the stage that keeps depth (build everything in it) |
| `cam(t, pose, d)` | a camera move on the current scene from t over d (0.8 s) to `pose` `{ x, y, z, rx, ry, rz, s }`, held until the next. A `cam(t0, pose, 0.01)` sets where a scene starts |
| `say(lines, o)` | the headline (`docs/scenes.md`): classes `k H bar s`; `o.top`, `o.fs`, `o.hold`, `o.home`, `o.out`, `o.icon` (a logo that springs in beside the hero word) |
| `mark(logo, name, o)` | the product's real logo and name at the top, once, in the first file. `o.invert: true` turns a black logo white on dark |
| `TH()` | the current scene's colours: `ink sub faint arriving card line track bar barInk shadow g` |
| `tl` | the GSAP timeline: `tl.to(el, vars, time)`, `tl.set(...)` |
| `ticks.push((T) => ...)` | code that runs every frame with the time T |
| `hash(n)`, `clamp(v)`, `lerp(a, b, u)`, `EASE(u)` | helpers; EASE is the house curve `cubic-bezier(.2,.7,.3,1)` |
| `lineOf(i)` | `[first, last]` word index of the script line word i is on |

## Moves (each logs its sound; `o.sfx: false` silences, `o.sfx: "kind"` swaps it, `o.gain` in dB)

| | |
|---|---|
| `pop(el, t, o)` | scales up from 0.9 out of an 8 px blur (0.36 s). `o.from`, `o.d` |
| `rise(el, t, o)` | rises 36 px out of a blur (0.42 s). `o.y`, `o.d` |
| `fade(el, t, o)` | fades to `o.to` (0) in 0.24 s |
| `drift(el, t0, t1, from, to)` | slow zoom (1 to 1.025) |
| `stroke(path, t, d)` | draws an SVG path |
| `typeInto(el, text, t0, dur)` | types text in, a letter at a time (key clicks) |
| `SPR` | the soft spring (about 4 % past, settled by the end) as a 0-1 function; also a GSAP ease: `ease: SPR` |
| `sfx(t, kind, gain)` | a sound by hand: `pop up whoosh swish ding shutter marker scribble tick impact riser type` |

## Motion pieces (what gives the style its density: use several in every scene)

| | |
|---|---|
| `fly(el, t, o)` | el travels in on a bent path, turning, lands on the spring with a motion blur from its speed. `o.dx`, `o.dy` (360), `o.rot` (-12), `o.ry`, `o.z` (220, toward you), `o.s` (0.72), `o.d` (0.62), `o.land: "pop"` (a sound on landing), `o.bits: true` (a puff of tiles where it lands). Owns el's transform, opacity and filter. A piece that docks into a card goes on the `grp`, at its place in the card |
| `bits(p, x, y, t, o)` | a puff of small rounded tiles thrown out from (x, y): `o.n` (12), `o.speed`, `o.spread`, `o.angle`, `o.cols` |
| `link(p, pts, t, o)` | a connector drawn through `[[x, y], ...]` (corners rounded), a dot landing at its end, then an orange runner travelling it. `o.d`, `o.dot`, `o.start`, `o.runner`, `o.period` |
| `ring(p, x, y, w, h, t, o)` | an orange outline that draws itself around a box (the thing you name). `o.pad`, `o.r`, `o.col` |
| `scan(p, w, h, t, o)` | a streak of light across a card or row; `o.dir: "y"` is a scanner line moving down |
| `pixelIn(el, t, o)` | el resolves out of big square pixels (needs detail: text, a logo, a chart). `o.from` (36 px), `o.d` |
| `roll(el, to, t, d, o)` | a mechanical counter: the digits spin up to `to`. `o.from`, `o.prefix`, `o.suffix`, `o.sep` (",") |
| `gauge(p, cx, cy, r)` | a half-round dial; `.to(frac, t, d)` swings the needle on the spring |
| `fan(p, cx, cy, n, w, h, fill, t, o)` | n cards in a 3D arc with faint copies behind each, flying in from the middle out; `fill(card, i)` draws them. `o.spread`, `o.R` |
| `clickFx(p, x, y, t)` | the click burst (a cursor's `.click` makes one by itself) |

## Building blocks

| | |
|---|---|
| `mk(p, cls, css, html)` | a div (class `abs` = absolutely placed) |
| `bx(p, cx, cy, w, h, css, html)` | a box centred on (cx, cy) |
| `txt(p, x, y, html, css)` / `txtR(p, right, y, html, css)` | text by its top-left corner / right-anchored (prices, values) |
| `sub(p, x, y, html, css)` | small grey text (labels, sources) |
| `card(p, cx, cy, w, h)` | the house card: radius 28, white with a soft long shadow on light, `#1C1D20` with a hairline edge on dark |
| `panel(p, x, y, w, h)` | a flat inner panel (sidebars, rows) |
| `tile(p, cx, cy, s, inner)`, `logo(p, cx, cy, s, file)` | a glossy rounded app tile; one with a logo in it |
| `img(src, size, css)`, `LG("x.svg")`, `IC("x.svg")` | an `<img>` html string; logo and icon paths |
| `ico(name, s)` | a Lucide line icon (`reel.py icon <name>`), turned light on dark |
| `skel(p, x, y, w, h)` | a grey bar for text nobody needs to read |
| `avatar(p, cx, cy, s, letter)` | a neutral round avatar |
| `tick(p, cx, cy, s, col)` | a filled round check |
| `verified(s, col)` | the product's verified badge (html) |
| `CX`, `flexc` | the frame's centre x (540), flex-centre css |

## State pieces (each lands on a word time)

| | |
|---|---|
| `listCard(p, cx, cy, w, items, o)` | rows of `{ icon, title, sub, right }`; `o.head`, `o.rowH` (104), `o.rank` (numbers that stay in their slots). `.focus(i, t)` steps the outline to row i, `.check(i, t)` ticks row i, `.enter(t, gap)` slides the rows in, `.order([2, 0, 1], t)` moves the rows, `.scan(t)` |
| `meter(p, x, y, w, o)` | a track; `.to(frac, t, d)` fills it |
| `counter(el, to, t0, t1, o)` | el's text counts from `o.from` (0) to `to`; `o.fmt` formats (`roll` is the mechanical one) |
| `lineChart(p, x, y, w, h, pts, t0, t1, o)` | a line that draws, a soft fill under it, a dot that lands |
| `barChart(p, x, y, w, h, vals, t0, o)` | bars rise in turn; `o.hero`, `o.tHero`, `o.heroVal` shoots one past the rest |
| `cursor(p, x, y, t)` | an arrow; `.to(x, y, t, d)` moves its tip, `.click(t)` presses with a click burst (call them in time order) |
| `button(p, x, y, w, h, label, o)` | `.press(t, "Done")` presses it and swaps the label. `o.ghost`, `o.col` |
| `toggle(p, x, y, on)` | `.flip(t)` turns it on |
| `field(p, x, y, w, label, value, t0, dur)` | a labelled input that types its value |
| `strike(p, x1, y1, x2, y2, t)` | an ink line drawn across something (a crossed-out price) |
| `tag(p, cx, cy, text, t, o)` | a small tilted-bar label ("Example", "Beta", "Not for sale"); `o.fs`, `o.col`, `o.ink` |
| `bubble(p, x, y, w, html, o)` | a chat bubble; `o.me` (right, filled), `o.t` (rises in) |
| `browser(p, cx, cy, w, h, url)` | a window with a URL bar; `.content` is the page |
| `phone(p, cx, cy, w, h)` | a phone; `.screen` is the display |

## Logos and icons

`python3 reel.py logo <slug> ...` downloads brand logos from Simple Icons into the run's `assets/logos/`. A
brand Simple Icons doesn't carry: save its own SVG from its press page as `assets/logos/<name>.svg`. Never draw a
stand-in logo for a real product (the example's `corner.svg` belongs to an invented app).

`python3 reel.py icon <name> ...` downloads Lucide line icons (names as on lucide.dev/icons) into
`assets/icons/`. Use them through `ico("store", 36)`.
