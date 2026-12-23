# Writing scenes

A scene file is plain JavaScript in `src/scenes/NN_name.js`. `build` pastes every file, in name order, into one
function in the engine (`src/film.src.html`), after the kit (`00_kit.js`, plus the generated `00a_code.js` and
`00b_amp.js`). Everything in `docs/kit.md` is in scope. Wrap each scene in `{ ... }` so its `const`s stay local.

## The pattern

```js
/* ===== words 16-28: "The tool behind it is called HyperFrames, and it's free and open source." ===== */
{
  const t0 = W[16] - 0.14, tEnd = W[29] - 0.14;           // starts just before its first word, ends as the next scene starts
  const s = scene("tool", t0, tEnd + 0.8), g = grp(s);     // shown from t0 to tEnd + 0.8; g = a group that moves as one
  const hf = circ(g, CX, 380, 250, img(LG("hyperframes.svg"), 150));
  pop(hf, W[16] - 0.06);                                   // arrives on its word
  wire(g, `M${CX} 507 V 640`, W[20] - 0.05, 0.3);          // a line draws down to the next object
  const pill = chip(g, CX, 706, "HYPERFRAMES", "font-size:60px;font-weight:800");
  pop(pill, W[22] - 0.1, { from: 0.5 });
  say([[16, 17, 18, 19, 20, 21], [[22, "B"]]]);            // the narration: two lines, the name big and bold
  drift(g, t0, tEnd, 1, 1.03);                             // never still: a slow zoom while it holds
  tl.to(g, { y: -1150, duration: 0.6, ease: "power3.in" }, tEnd);   // leaves: the camera pans up and away
}
```

## Timing

- **Word times only.** `W[i]` is when word i starts, `WE[i]` when it ends (indexes from `python3 reel.py words`).
  Fixed seconds break as soon as the real voice comes in.
- **Arrive on the word.** An object that a word names arrives 0.05-0.1 s before that word starts: `W[i] - 0.06`.
- **Scenes overlap a little.** A scene starts at `W[first] - 0.14`. The previous scene leaves at that moment
  (its `out` calls or a pan), and is hidden a moment later (`scene`'s end time).
- **Never leave before the words are said.** A phrase leaves on its own when the next phrase starts, never before
  its last word ends. Objects leave at or after the next scene's start.
- **The hook is instant.** The first object is on screen by 0.1 s: `pop(el, 0)` or less than `W[1]`.
- **Hold the ending.** The last scene runs to the end: `scene("cta", t0, null)`; `endCard` and `followCard` do it,
  starting at their script line's first word. The scene before must be gone by then (end it, or `out` its objects,
  at `W[lineOf(wFollow)[0]] - 0.14`), or the card rises over it.

## Narration: `say(lines, o)`

One call per phrase, in script order; every script word in exactly one `say` (build warns otherwise). A scene can
hold several `say` calls: the narration changes while the objects stay.
- `lines`: an array of lines; each line an array of items. An item is a word index, `[index, classes]` or
  `[index, classes, "text to show instead"]`.
- classes: `b` bold 1.2x, `B` bold 1.42x, `s` 0.8x, `i` italic, `box` white on dark, `obox` white on orange.
- `o.cy` (default 1400) moves the block; `o.fs` (default 72) the size, shrunk to fit `o.maxW` (950);
  `o.x` + `o.bullet: "spark" | "arrow" | "x"` makes a left-aligned list from x; `o.out` a fixed exit time.
- Punctuation at the end of a word is dropped on screen. Use the third item form to fix a shown word
  (`[85, "", "through"]`).

## Carrying objects across sentences

Start a new `scene()` only where the picture changes. While the same diagram keeps growing, keep one scene running
across several lines: keep calling `say()` and adding to the same group. To hand an object to the next scene, let
the old scene run on until the new one has covered it, or draw the same object at the same place in the new scene
and switch at the boundary (`tl.set(oldEl, { opacity: 0 }, t)`, `tl.set(newEl, { opacity: 1 }, t)`).

## Make it read on a phone

- Heroes are big: tiles and circles 200-400 px, cards 700-960 px wide. A diagram spans most of the width
  (x 120-960) and the upper 60 %, not one corner.
- No text inside objects under 26 px; labels 30-40 px. If a label won't fit at that size, drop it.
- Few things at once: at most 5-6 objects in a diagram. Three small dots read as a blob; use tiles with icons.
- A code window shows code about the concept (`codeCard(..., { lines: [...] })`), never the film's own code unless
  the reel is about how it was made.

## Making it move

- `pop(el, t, o)`: springs up from small. `o.from` start scale (0.35), `o.to`, `o.d`, `o.ease`.
- `rise(el, t, o)`: travels in from below (`o.y` 110 px). For cards and windows.
- `out(el, t, o)`: shrinks, blurs and fades (0.3 s). `o.x` / `o.y` push it as it goes.
- `drift(el, t0, t1, from, to)` slow zoom; `spin(el, t0, t1, deg)` slow turn; `stroke(path, t, d)` draws an SVG
  path; `typeInto(el, text, t0, dur)` types text in.
- `wire(p, d, t, dur, css)` draws any SVG path in frame pixels: lines (`M V H`), curves (`C`), arcs (`A`). An
  arrowhead is a second short `wire` drawn as the first ends. It returns its `<svg>`: keep it to fade it later
  (`g.querySelectorAll("svg")` would also catch the icons inside tiles).
- Anything else: GSAP on the scene timeline, `tl.to(el, {...}, time)`. A camera move is a tween on the group
  `g` (`y`, `x`, `scale`).
- Per-frame work (a counter, swapping text) goes in `ticks.push((T) => { ... })`. GSAP's `onUpdate` and
  `tl.set(el, { textContent })` don't work here, because the renderer seeks to each frame.
- `window.AE` (motion-toolkit) is loaded for springs, keyframe tracks and camera moves if a scene wants more.

## Sound

Sounds are placed from the picture on their own: `pop` makes a pop, `rise` a swish, `typeInto` key clicks,
`scene` a whoosh. On any move, `o.sfx: false` silences it, `o.sfx: "ding"` swaps it, `o.gain: -4` makes it
quieter (dB). Add one by hand with `sfx(t, kind, gain)`: kinds are `pop up whoosh swish ding shutter marker
scribble tick impact riser`, or a file in `engine/assets/sfx` ("whoosh-2"). Every sound belongs to something you
can see. More in `docs/music-and-sound.md`.

## Real video in a window

`vid(parent, "id", x, y, w, h, radius, { at, from })` puts a clip of the film itself in a window (a browser's
`.content`, a phone's `.screen`). It plays from `at` (default: the scene's start) to the scene's end. `from`
picks which second of the film it shows (pick a busy, good-looking moment, like the hook); without it the
tool picks a stretch with no clips in it. `still(n)` gives the nth still frame of the film as an image src.
Until `python3 reel.py plates` runs (`finish` does it) these show grey boxes. Details: `docs/plates.md`.

## Look at it

`python3 reel.py snap 6.9,7.4,8.2` renders stills at those seconds into `work/snap/custom.jpg`. Stills show
layout; motion only shows in the review sheets after a render (`python3 reel.py render --draft` then
`python3 reel.py review`).

## Learn from the example

`examples/video-as-code/scenes/` is a whole 57 s film. Good patterns to copy: the hook's two big objects and
the crossed-out tools (`01_hook.js`), a connector tree (`02_tool.js`), a browser playing the film with notes
drawn on it and frames captured to a film strip (`03_page.js`), a flipbook and a voice waveform (`04_flip.js`),
a chat on a phone and a render progress bar (`05_change.js`), a phone playing the reel with a checklist
(`06_limit.js`), the comment-for-a-DM ending (`07_cta.js`). Copy the patterns; write your own pictures and words.
