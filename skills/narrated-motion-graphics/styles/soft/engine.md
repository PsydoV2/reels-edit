# Soft engine: the pieces

The engine is `src/film.src.html`; scene files are pasted into its `build()` in name order, so a `const`
declared at the top level of one file (outside its `{ }` block) is visible in every later file: that is how
an element is carried from one scene into the next. Positions are pixels in a `VW` × `VH` frame (the
examples assume 1920 × 1080). Everything goes on the shared GSAP timeline `tl` at a time in seconds taken
from the words (`W[i]` start, `WE[i]` end, `TX[i]` text; `DUR` film length). No timers, no `Math.random`.

```js
/* ============ I · It won't replace an editor with taste. ============ */
{
  const t0 = W[72] - 0.5, s = scene("i", t0, W[79] + 0.3);
  const l = line(s, "c", "top:470px;font-size:76px", [72, 73, 74, 75, 76, 77, [78, "em ac"]], { maxW: 1640 });
  tl.fromTo(l, { scale: 1 }, { scale: 1.035, duration: W[79] - t0, ease: "none", transformOrigin: "960px 500px", immediateRender: false }, t0);
  blurOut(l, WE[78] + 0.22, 0.36);          // leave after the last word has been said
}
```

## Scenes and elements

- `scene(id, t0, t1)` → a full-frame container, shown at `t0`, hidden at `t1` (`null` = to the end). Let it
  outlive its exit: `scene("c", t0, W[next] + 0.4)`.
- `mk(parent, cls = "abs", css = "", html = "")` → a div. `svg(parent, x, y, w, h, inner)` → thin-stroke
  line art (class `ic`: 3 px charcoal, no fill).

## Type

- `line(parent, classes, css, items, opts)` → a `.t` element whose words blur in. `items` are word indexes;
  `[i, "em ac"]` gives that word classes; `[i, "", "text"]` overrides its text; `{ t: "literal", at: time }`
  adds a word that isn't in the narration. `opts`: `d` (blur-in seconds, default 0.75), `y`, `blur`,
  `maxW` (shrink the font so the whole line fits). The element's `.words` are the spans.
- Classes: `c` centred across the frame; `wh` white with shadow, for footage; `em` emphasis (600);
  `ac` accent colour; `mu` muted grey; `mono` monospace; `lbl` small caps label (use `mk(s, "lbl", ...)`).
- Right-aligned text over footage: `"right:150px;top:196px;font-size:68px;text-align:right"`.
- `say(el, items, opts)` is what `line` uses, if you need words inside your own element.
- `typeInto(el, "text", t0, dur, { fixed })` types characters (for cards and fields). `fixed: true` reserves
  the full width from the start: use it for centred or right-aligned text, which otherwise shifts with
  every character.
- Also in scope: `LINES` (each line of `script.txt` as `[first word, last word]`) and `HANDLE` (`handle`
  from `project.json`, set by `--handle`; this style shows no handle unless a scene places it).

## Movement

| | |
|---|---|
| `blurIn(el, t, d = .8, { y, blur, to })` | arrive out of blur |
| `blurOut(el, t, d = .6, { y, blur })` | leave into blur; use 0.35-0.4 for scene exits |
| `rise(el, t, d = 1, { y, scale })` | a card comes up out of blur |
| `drift(el, t0, t1, from = 1, to = 1.05)` | slow linear scale across a stretch |
| `bloom(t, peak = .92, d = 1.1)` | white veil peaking at `t` |
| `stroke(path, t, d = .9)` | draw an SVG path |

Anything else is a plain tween on `tl`. Never let two tweens of the same property on one element overlap in
time (a `blurIn` still running when the `blurOut` starts).

## Footage plates

Each use of a clip is one entry in `src/plates.json`:

```json
{"id": "sky-a", "src": "assets/plates/sky.mp4", "start": 0, "end": {"w": 7, "o": 0.9},
 "media_start": 0, "rate": 0.75, "length": 10, "poster": "assets/plates/sky_p.jpg"}
```

`start` / `end` are seconds or a word index plus an offset; `media_start` is where in the clip to begin;
`rate` its speed; `length` the clip's duration (the build warns if a use runs past it); `poster` an optional
still shown over the clip until you fade it (`"#i-<id>"`), for "the still begins to move".

`build.py` writes each as a timed, muted `<video>` inside a wrapper, which is how HyperFrames wants footage
declared. In scenes:

- `plate("sky-a")` → the wrapper. It starts invisible.
- `full(el)` places it full-frame; `put(el, x, y, w, h, radius)` places it as a card.
- Fade and move the wrapper with ordinary tweens (`opacity`, `left`/`top`/`width`/`height`/`borderRadius`,
  `rotationY`); the same clip can be several plates with different ids and times.
- Plates sit under the scenes, so type and cards are always above footage. A plate keeps playing across
  scene changes; that is how a card opens into the next scene's background.
- Blur a clip in ffmpeg and use the blurred file; don't put CSS filters on footage.

## Surfaces

- `mk(parent, "glass", "left:..;top:..;width:..;height:..")` → a glass card; `"card"` → an image card
  (put an `<img>` inside).
- `SHADOW` (from `00_setup.js`) is the card shadow for plates used as cards: `gsap.set(el, { boxShadow: SHADOW })`.
- Colours: `ACC` (accent), `INK`; in CSS `var(--a)`, `var(--ink)`, `var(--mute)`.

## Recipes

- **Strike a word**: make the word span `position: relative`, append a 4-5 px accent bar across it at
  `top: 54%` with `scaleX: 0` and `transform-origin: 0 50%`, tween to 1 in 0.35 s at `WE[i] + 0.03`.
- **A picture that develops**: `tl.fromTo(el, { opacity: 0, scale: 1.06, filter: "blur(36px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 1.7, ease: "power2.out" }, t)`.
- **A still that begins to move**: plate with a `poster`; at the word, `tl.to("#i-<id>", { opacity: 0, duration: 0.6 }, t)` (the clip's `start` is the same moment).
- **A card opens to the whole screen**: `tl.to(el, { left: 0, top: 0, width: VW, height: VH, borderRadius: 0, rotationY: 0, duration: 1.1, ease: "power3.inOut" }, t)`.
- **A point opens into a frame**: `put(el, cx - 35, cy - 35, 70, 70, 35)` with a white ring as `boxShadow`, then tween to the frame's box.
