# Blank engine: the pieces

The engine is `src/film.src.html`. Scene files (`src/scenes/NN.js`) are pasted into its `build()` function
in name order, so everything below is in scope inside them, and a `const` declared at the top level of one
scene file (outside its `{ }` block) is visible in every later file. The frame is `VW` × `VH` pixels.
Everything goes on the shared GSAP timeline `tl` at a time in seconds taken from the words. No timers, no
`Math.random` (use `hash(n)`), no CSS animations.

```js
{
  const t0 = W[10] - 0.2, s = scene("b", t0, W[20] + 0.2), out = WE[19] + 0.1;   // leaves after its last word
  label(t0, "B · drawing");
  const h = line(s, "c", `top:${VH * 0.24}px;font-size:${VW * 0.04}px`, [10, 11, 12, 13, [14, "em ac"]], { maxW: VW * 0.84 });
  [h].forEach((e) => leave(e, out));
}
```

## What the build gives every scene

| | |
|---|---|
| `W[i]`, `WE[i]`, `TX[i]` | start, end and text of script word `i` (indexes printed by `src/voice.py`) |
| `DUR` | film length in seconds (last word's end + `tail` in `project.json`) |
| `LINES` | each line of `script.txt` as `[first word, last word]` |
| `VW`, `VH` | frame size |
| `ACC`, `SEC`, `INK`, `GROUND` | theme colours as strings, for tweens (`var(--a)`, `--b`, `--ink`, `--mute`, `--ground` in CSS) |
| `HANDLE` | `handle` from `project.json` (`--handle` when the project was made), or `""` |
| `ticks` | per-frame work: `ticks.push((T) => { ... })`. GSAP's `onUpdate` does not fire when the renderer seeks |

## Scenes and elements

- `scene(id, t0, t1)` → a full-frame container, shown at `t0`, hidden at `t1` (`null` = to the end). Let it
  outlive its exit.
- `mk(parent, cls = "abs", css = "", html = "")` → a div. `svg(parent, x, y, w, h, inner)` → line art
  (class `ic`).
- `label(t, "text")` → the bottom-left corner label from `t` on. The top corners are `hud.left` /
  `hud.right` in `project.json`.

## Type

- `line(parent, classes, css, items, { maxW, d, y })` → a `.t` element whose words arrive as spoken; `.words`
  are the spans. `items`: word indexes; `[i, "em ac"]` adds classes; `[i, "", "text"]` replaces the text;
  `{ t: "literal", at: seconds }` is a word that isn't spoken. `maxW` shrinks the font so the line fits.
- Classes: `c` centred across the frame, `em` heavier, `ac` accent, `bc` second colour, `mu` muted, `mono`,
  `lbl` (small caps label, use with `mk`).
- `say(el, items, opts)` is what `line` uses, for words inside your own element.
- `caption(rows)` → the spoken sentence low in the frame, the current word in the accent. Rows are
  `[first, last, hideAt?]`; `caption(LINES)` follows the script. Call it once, in `00_setup.js`.
- `typeInto(el, "text", t0, dur, { fixed })` → characters appear one by one. `fixed: true` reserves the full
  width from the start; use it for centred or right-aligned text, which otherwise shifts with every
  character.

## Movement

| | |
|---|---|
| `arrive(el, t, d = .4, { y, to })` | the style's entrance. Rewrite it |
| `leave(el, t, d = .3, { y })` | the style's exit. Rewrite it |
| `drift(el, t0, t1, from = 1, to = 1.04)` | slow constant scale, so a held line is never frozen |
| `stroke(path, t, d = .6, ease)` | an SVG path draws itself; it is hidden until `t` |
| `erase(path, t, d = .3)` | a drawn path retracts the way it came |

Anything else is a plain tween on `tl`. Two tweens of the same property on one element must not overlap in
time.

## The travelling point

- `pointTo(t, x, y, d = .4, { ease, from })` → the point moves there. Calls may be made in any order; they
  are sorted by time, and each starts from wherever the point is at that moment.
- `pointShow(t)`, `pointHide(t)` fade it. `pointAt(T)` gives its position inside a `ticks` function.
- To keep it on the tip of a line that draws with `ease: "none"`, give `pointTo` the same start, duration
  and `{ ease: "none" }`.
- Restyle `#pt` in the CSS (a crosshair, a cursor, a pen). A style without one never shows it.

## Footage

`plate("id")`, `put(el, x, y, w, h, radius)`, `full(el)`, declared in `src/plates.json`: the same as the
soft engine (`styles/soft/engine.md`, "Footage plates"; `reference/footage.md`).

## Fonts

The list of `document.fonts.load(...)` calls at the bottom of the engine must name every family and weight
the film uses, or early frames can render in a fallback font. Families HyperFrames bundles resolve by name
(Inter, Montserrat, Anton, JetBrains Mono, Instrument Serif among them); any other needs an `@font-face`
pointing at a file in `assets/fonts/`.
