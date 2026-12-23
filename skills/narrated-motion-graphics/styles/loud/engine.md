# Loud engine: the pieces

The engine is `src/film.src.html`. Scene files (`src/scenes/NN.js`) are pasted into its `build()` function
in name order, so everything below is in scope inside them, and a `const` declared at the top level of one
file (outside its `{ }` block) is visible in every later file. Also in scope: `LINES` (each line of
`script.txt` as `[first word, last word]`) and `HANDLE` (`handle` from `project.json`). The frame is `VW` × `VH` pixels (1920 × 1080
by default); positions are plain pixels from the top-left.

Contents: how a scene works · time · scenes and labels · big type · caption · movement · the comet ·
effects · UI pieces · cutting things · the flood · drawing lines · per-frame values · recipes

## How a scene works

A scene is a `{ }` block. It creates its elements once, then puts every movement on the shared GSAP
timeline `tl` at an absolute time in seconds. Nothing runs "live": the renderer seeks to each frame, so
never use timers, `Math.random` (use `rnd()`), CSS animations, or `onUpdate`.

```js
/* ============ 3 · It was built from words. ============ */
{
  const t0 = W[17] - 0.2, t1 = W[22] - 0.2, th = W[21] - 0.05, s = scene(3, t0, t1 + 0.1);
  label(t0, "03 · WHAT IT IS");
  cometTo(th - 0.34, 960, 620, 0.34, { c: [300, 200], ease: EI });                 // dive in
  const h = hero(s, [{ t: "WORDS", c: "a", at: th, stagger: 0.03 }], { maxW: 1560, maxH: 600, y: 610 });
  splat(th + 0.02, 960, 620, 70, 1.9); ring(th + 0.02, 960, 620, 900, 0.6); flash(th, 0.26); shake(s, th + 0.03, 20);
  tl.to(h.box, { scale: 1.6, opacity: 0, filter: "blur(24px)", duration: 0.17, ease: "power2.in" }, t1 - 0.13);   // rush the lens
}
```

## Time

| | |
|---|---|
| `W[i]`, `WE[i]`, `TX[i]` | start, end and text of script word `i` (indexes printed by `voice.py`) |
| `DUR` | film length in seconds (last word's end + the tail in `project.json`) |
| `W[i] - 0.03` | "on the word": letters start a frame early so the word is readable as it is said |
| `W[i] - 0.2` | a scene opens just before its first word |

Take every time from `W`/`WE`. A new voice take or new holds then move the picture automatically.

## Scenes and labels

- `scene(id, t0, t1)` → a full-frame container (3D perspective on), shown at `t0`, hidden at `t1`
  (`null` = stays to the end). Give the out-transition 0.1 s of margin: `scene(3, t0, t1 + 0.1)`.
- `label(t, "03 · WHAT IT IS")` sets the bottom-left read-out.
- `mk(parent, cls = "abs", css = "", html = "")` → a div. The workhorse for everything custom.
- Two scenes can share one container when something carries over (the composer that grows into the
  prompt; the editor that moves aside for the preview). Prefer that to rebuilding the thing.

## Big type

- `hero(parent, lines, opts)` → `{ box, lines: [{ el, ls }], size }`. A centred block of Anton, sized to
  fit. `lines`: `{ t: "TEXT", c: "w" | "a" | "b" | "k", at: time }` (white, accent, second colour, black);
  optional per line `stagger`, `sy` (how tall letters start), `d`, `s` (relative size). `opts`: `maxW`,
  `maxH`, `x`, `y` (centre), `size` (force), `left` / `top` (anchor by corner instead of centre). Omit
  `at` to make letters visible from the start and animate them yourself.
- `line(parent, x, y, size, parts, { maxW })` → `{ box, parts: [{ el, ls }] }`. One left-aligned line with
  differently coloured parts; `maxW` shrinks it to fit. Pass `maxW` whenever the text is long.
- `stretchIn(letters, t, { stagger, d, sy, sx, y, ease })` is the arrival; `letters(el, text)` splits
  text into `.lt` spans if you need to build something by hand.
- `meas(text)` → width in px at 100 px Anton. Use it to place underlines:
  `const w = meas("WILD.") * h.size / 100`.
- Classes: `hero` (Anton caps), `w` / `a` / `b` / `k` (colours with their glow), `mono`.

## Caption

`caption([[0, 4], [5, 9], ...])` in `src/scenes/00_setup.js`: one row per clause, first and last word index. Call it
more than once to leave a gap (for a flood). To hide it for a stretch: `tl.set(capEl, { opacity: 0 }, t)`.

## Movement

| | |
|---|---|
| `pop(el, t, d = .34, from = .3)` | scale up with overshoot: pills, tiles, knobs |
| `fade(el, t, d = .2, to = 1)` | small labels only |
| `flyIn(el, t, d = .55)` | a window arriving from below, tipped back in 3D |
| `smearOut(el, t, dir = -1)` / `smearIn(el, t, dir = 1)` | fast sideways exit / entrance with stretch and blur |
| `dropOut(el, t, rot = 12)` | falls off the bottom with a tilt |
| `shake(el, t, amp = 14)` | four-step jolt; `amp` 8-12 small, 20-26 for the big impacts |
| `flash(t, a = .16, d = .1)` | white frame flash; keep `d` at 0.1 |

Anything else is a plain tween: `tl.to(el, { ... }, time)`. For `fromTo` on an element that another tween
also touches, add `immediateRender: false`. Glows belong in `text-shadow` / `box-shadow`, because a
`filter` tween (blur) replaces a CSS `filter`.

## The comet

- `cometShow(t0, t1)`: when it is visible (set once in `00_setup.js`; split it around a flood).
- `cometTo(t, x, y, d = .3, { from, c, ease })`: travel to a point. `c: [x, y]` bends the path (a curve
  control point); `from: [x, y]` jumps there first; `ease`: `EIO` (default), `EO` (arrive softly), `EI`
  (accelerate into an impact), `LIN` (drawing a line at even speed).
- **Call `cometTo` in time order across the whole film.** Each call starts where the previous one ended.
  If a later scene's file adds a move that happens earlier, the path jumps.
- To draw with it, move it along the same line a `bar` or `stroke` is drawing, same start and duration.
- `cometAt(T)` gives its position at time `T` (for per-frame code).

## Effects (drawn on a canvas above the scenes)

| | |
|---|---|
| `splat(t, x, y, n = 26, power = 1, col = ACC)` | sparks and droplets. 16-26 at power 0.8-1.1 small; 60-90 at 1.8-2.1 for the big ones. `col: BLUE` or `"#ffffff"` |
| `ring(t, x, y, r = 500, d = .5, col)` | expanding shock ring |
| `slash(t, x0, y0, x1, y1, { d, col, w, quiet })` | the comet crosses in 0.13 s and leaves a bright line that fades; also splats mid-line |
| `glitch(t, d = .1)` | blocks over the frame for three frames |
| `lens.push([t0, t1, x, y, radius])` | brighten the dot field around a point for a while |

## UI pieces

- `win(parent, x, y, w, h, "title", cls)` → a window. Content starts under the 54 px title bar. `cls`:
  `"wire"` = black with a white outline and no bar; `"wire wa"` = accent outline.
- `mk(parent, "cream", "left:..;top:..;width:..;height:..")` → a light chat-style card.
- `mk(parent, "pill", "...;font-size:136px;line-height:186px", "PROMPT")` filled accent pill; `"pill o"`
  outlined; `"row"` second-colour outlined row. Set `height`, `font-size`, `line-height` yourself.
- `typeInto(el, "text", t0, dur)` → types characters into `el`, returns the spans. Type each spoken word
  at its own time: `typeInto(el, " " + TX[i], W[i] - 0.03, 0.2)`.
- `bar(parent, x, y, w, h = 14, col = ACC)` → a glowing bar at `scaleX: 0`; tween `scaleX` to 1 for an
  underline, a strike-through or progress.
- `logo(parent, x, y, size, src = "assets/mark.svg")`.
- Colours in your own CSS and tweens: `ACC`, `BLUE`, and `A(0.6)` / `B(0.5)` for them at an opacity
  (`box-shadow: 0 0 40px ${A(0.7)}`). In static CSS `var(--a)` and `rgba(var(--a-rgb), .5)` also work, but
  give GSAP real colour strings to tween.

## Cutting things in half

```js
const ed = sliceable(parent, x, y, w, h, 0.86, 0.10, (c, half) => {     // cut runs from 86 % down the left edge to 10 % down the right
  const w2 = win(c, 0, 0, w, h, "editor · untitled project");
  /* build the content here, with its tweens */
});
slash(t, x - 180, y + h + 30, x + w + 100, y - 80); ed.cut(t + 0.07);   // halves slide apart
ed.fall(t + 1.0);                                                        // and drop away
```

The builder runs twice (once per half), so both halves must come out identical: no `rnd()` inside it.
Animate `ed.wrap` to move the whole thing; put it in a tilted holder for 3D.

## The flood

`flood.el` is a full-screen layer in the accent colour, above the scenes and under the comet.

```js
flood.open(ts, 1640, 716);                                   // grows from a point (a button the comet just pressed)
const c = hero(flood.el, [{ t: "CRAZY", c: "k", at: tc }], { maxW: 1640, maxH: 860 });
flood.closeTo(te, 200, 445, 520, 190, 46);                   // shrinks onto a rounded box: put the next scene's pill exactly there
```

Words inside it are black (`c: "k"`), one at a time. Park hidden words with `opacity: 0`, not off-screen.

## Drawing lines

`svg(parent, x, y, w, h, '<path d="M330,790 Q800,-70 1270,600"/>')` → white 4 px strokes by default; add
`class="o"` (accent, glowing) or `class="bl"` (second colour). `stroke(path, t, d, ease)` draws it on.
A `Q` curve matches `cometTo(..., { c: [800, -70] })` exactly, with ease `"power2.inOut"` = `EIO`.

## Per-frame values

For anything that must be computed each frame (a counter, a clock, a value read-out), push a function:

```js
ticks.push((T) => { cnt.textContent = "frame " + String(Math.round(clamp((T - ra) / rd) * 1890)).padStart(4, "0"); });
```

It runs on every rendered frame, including seeks. Keep it cheap and guard it to the scene's time range.

## Recipes

- **Underline a landed word**: `const u = bar(s, x0, y, w); cometTo(t, x0, y + 7, .16); cometTo(t + .16, x0 + w, y + 7, .3, { ease: EO }); tl.to(u, { scaleX: 1, duration: .3, ease: "power3.out" }, t + .16);`
- **Strike something out**: the same, with the bar across the middle of the word, then `tl.to(word, { opacity: .4 })`.
- **Highlighter box on typed phrases**: wrap the phrase's words in a span with fixed padding and negative
  margin, and `tl.set` its `backgroundColor` to `ACC` when the phrase's last word ends (see example 04).
- **Rolling number**: a column of stacked digits moved up by `(n - 1) × line height` with `power3.out`
  inside a `clip-path: inset(2px -140px 2px -140px)` box (example 09).
- **Counting number**: `ticks.push` with `EO` between marks (example 10).
- **A setting that flips**: old value `rotationX → 90`, new value `rotationX -90 → 0` with `back.out`, and
  a border glow pulse (example 11).
- **Looping demo that changes character**: precompute the passes in a `while` loop and switch ease,
  duration or colour after a given time (example 11).
- **Stamp**: `fromTo(el, { scale: 3, opacity: 0 }, { scale: 1, opacity: 1, duration: .13, ease: "power4.in" })` then `shake`, `splat`, `ring` at the landing.
- **Through a letter**: `tl.to(h.box, { scale: 22, duration: .24, ease: "power3.in", transformOrigin: "33.5% 52%" }, t)` with the origin on the letter's hole.
