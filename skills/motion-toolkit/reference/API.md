# motion-toolkit API

Everything hangs off `window.AE`. Times are timeline seconds. `el` arguments take a selector, an element or a list
(of elements or selectors). Every procedural call is seek-safe (a property-setter driver, pure function of time).

## Time

| Call | Returns / does |
|---|---|
| `fps()`, `setFps(n)` | composition fps (read from `data-fps`, default 30) |
| `F(n)` | n composition frames in seconds |
| `snap(t)` | t rounded to a frame |
| `drive(tl, start, end, fn)` | calls `fn(t)` for every rendered time; before `start` it holds `fn(start)`, after `end` it holds `fn(end)` (exactly: times within a microsecond of either end snap to it) |
| `finish(tl, id, duration)` | pads the timeline to `duration` and registers `window.__timelines[id]` |

## Curves

| Call | Notes |
|---|---|
| `ease(x)` | resolves anything to an ease function: a function, `[x1,y1,x2,y2]`, `'kit.land'`, `'ae.easy'`, `'spring(0.45,0.8)'`, `'cubic-bezier(...)'`, `'hold'`, `'linear'`, `{ influence:[out,in], speed:[out,in] }`, AE handles `{ out, in, outVel, inVel }`, a spring object `{ response, damping }` or `{ overshoot, duration }`, or (last resort) a GSAP ease string such as `'steps(6)'` |
| `curve(name)` | a named curve from `LIB` (throws on a typo) |
| `bez(x1, y1, x2, y2)` | cubic bezier ease (same numbers as CSS, an AE speed graph, Blender handles) |
| `influence(out%, in%, outSpeed, inSpeed)` | AE Keyframe Velocity: handle lengths in %, speeds relative to the segment's average (0 = eased to a stop). `influence(33.33, 33.33)` = Easy Ease |
| `spring({ response, damping })` | `{ ease, duration, response, damping }`: a damped oscillator that lands on 1; use the duration it gives. Transforms only |
| `spring({ overshoot, duration })` | the same spring set like a motion designer: `overshoot` in percent past the target (10 = 10%; a value below 1 is read as a share, so 0.1 is also 10%), `duration` = settle time in seconds (sets `response`). `damping` wins over `overshoot`, `response` over `duration`. `{ overshoot: 7, response: 0.36 }` also works |
| `settle(ease, seconds, { freq, decay, share })` | inertial bounce: keeps arrival speed and rings past the target. `seconds` = that segment's length |
| `startSlope(fn)`, `endSlope(fn)` | speed at the ends of an ease, relative to average (for matching speed across a seam) |
| `C`, `LIB` | the curve objects (`C.land`, `LIB['m3.standard']`) |
| AE presets | `ae.punch` (bursts off the key, long settle: hits, slams), `ae.launch` (hangs, leaves at speed: exits), `ae.glide` (camera push-off, long settle), `ae.snap` (hang-snap-hang), `ae.ease60` / `ae.ease75` / `ae.ease90`, `ae.easyEase` (= `ae.easy`). |

## Timing

| Call | Notes |
|---|---|
| `dur(px, weight)` | duration from distance: (9 + 1.15*sqrt(px)) * weight sixtieths, snapped. weight 0.7 light, 1 normal, 1.35 heavy |
| `react(i, scale)` | uneven reaction offset for the i-th follower |
| `beats(bpm, offset)` | `n => time of beat n`, computed from the index so it never drifts (`grid` is the same) |
| `beats(hitsJson)` | the track's real beat sheet from `scripts/hits.py` (or `npx hyperframes beats --json`): `b(n)` beat n (past the list it continues at the tempo), `b.near(t)`, `b.after(t)`, `b.downbeat(i)`, `b.onsetNear(t)`, `b.onsetAfter(t)`, `b.hits`, `b.lifts`, `b.dips`, `b.bpm`. Every time is snapped to a frame |
| `hit(t, leadFrames = 1)` | a visual hit on, or a frame before, an audio transient |
| `words(list)` | word cues from `[{ text|word, start, end }]`: `.at('claude')`, `.at('claude', 2)`, `.at(14)`, `.end('claude code')`, `.after('so', 3.2)`, `.between(t0, t1)`, `.list` |

## Keyframes and motion

| Call | Notes |
|---|---|
| `track(keys, { ease })` | `f(t)` from `[[t, v, easeIntoThisKey], ...]` (or `{ t, v, ease, stop }`); `t` may be `'+0.4'`; `v` a number or an array; `f.velocity(t)` per second |
| `track(keys, { interp: 'auto', tension, monotone, log })` | continuous (auto) bezier, AE's Auto / Continuous Bezier: passes exactly through every key with continuous speed, so the move glides through middle keys. First and last keys ease to rest; a key whose third element is `'stop'` (or `stop: true`) rests; a key with its own ease keeps the segment into it eased (both its keys rest). Peaks get zero speed so nothing swings past a key (`monotone: false` = plain Catmull-Rom, may overshoot). `tension` 0..1 tightens toward ease in/out. `log: true` interpolates in log space (zoom, scale, distance; values > 0; works in either mode) |
| `keys(tl, el, { prop: keys | track | constant, ... }, { ease, units, from, until, smear, interp })` | an AE layer. Any GSAP-settable prop (x, y, scale, rotation, opacity, xPercent, '--var'...). `units: { letterSpacing: 'em' }`. `smear: { shutter: 180, max: 40, strength: 0.5 }` = directional blur from x/y velocity. `interp: 'auto'` (and `tension`, `monotone`) reach every track. Returns `{ tracks, value(k, t), velocity(k, t) }` |
| `smear(tl, el, at, until, t => [sx, sy])` | your own directional blur as a function of time |
| `camera(tl, stage, opts)` | 2.5D camera. Layers: children of `stage` with `data-z` (or `opts.layers: [{ el, z, fixed }]`; `data-camera-fixed` opts a layer out). Tracks or constants: `x`, `y`, `z` (dolly, + is toward the scene), `zoom` (lens), `roll` (degrees), `focus` (z in focus). `handheld: { x, y, roll, freq, seed, fadeIn }`, `dof: { amount, max }` (blur px per 1000 depth, off by default), `focal` (1200), `compensate` (true: layers look as authored at rest), `from`, `until`. Returns `{ at(t), tracks, layers }` |
| `camera3d(tl, opts)` | true 3D orbit camera; see the section below |
| `wiggle(tl, wrapper, { x, y, rotation, scale }, { freq, at, until, seed, fadeIn })` | AE wiggle, seeded |
| `shake(tl, wrapper, at, { amp: 10, rot: 0.6, freq: 24, decay: 8, duration: 0.5, seed })` | impact shake on a layer: seeded noise under a decaying envelope, still before `at` and after `duration`. Owns the wrapper's x, y, rotation. A hit, not a look (leave it out of calm talking-head edits) |
| `noise(x, seed)`, `rng(seed)` | seeded smooth noise in [-1, 1]; a seeded random sequence `() => [0, 1)` (mulberry32). Never `Math.random()` |
| `arc(tl, el, from, to, at, { weight, duration, xEase, yEase })` | travel on a bent path |
| `anticipate(tl, el, prop, from, to, at, opts)` | small counter-move, then the move |
| `drag(tl, child, prop, lagPx, at, parentDur, { delayFrames, extraFrames, ease })` | follow-through: the child lags and settles last |
| `exitTo(tl, el, to, at, opts)` | faster, accelerating exit |
| `loop(tl, el, fromVars, toVars, { period, mode: 'cycle'|'pingpong', at, until })` | finite loopOut |
| `ramp(tl, sectionTl, at, seconds, 'ramp.slowMid')` | time remap a paused section timeline |
| `controller({ from, to, at, duration, ease })` + `link(tl, ctl, el, v => ({...}))` | null and pick-whip; `textContent` allowed in the map |

## Text

| Call | Notes |
|---|---|
| `splitText(el, 'chars'|'words'|'lines', { mask })` | split once into masked units; returns the inner spans. Lines are measured, so split after fonts load |
| `textRange(tl, el, at, seconds, opts)` | AE range selector. `from: { yPercent, y, x, rotation, scale, opacity }`, `by`, `width` (soft edge share), `shape` ('smooth', 'ramp', 'square', a curve name), `direction` ('left', 'right', 'center', 'edges'), `order: 'random'` + `seed`, `origin`, `ease` (of the sweep), `out: true` to sweep out |
| `revealWords(tl, el, at, { by, duration, ease, spread })` | words rise through masks at reaction offsets |
| `revealLines(tl, el, at, opts)` | lines rise out of their baselines (auto-split) |
| `textOut(tl, el, at, { by, duration, to, ease, spread })` | units leave up through their masks; returns the end time |
| `cut(tl, el, at, on = true)` | hard cut on (or off) |
| `typeOn(tl, el, at, { chars, frames, duration })` | stepped character uncover for written text |
| `typeOn(tl, el, at, { cps: 22, jitter: 0.45, seed, caret: true, blink: 0.53, caretUntil, until })` | types like a person: characters appear at `cps` with a seeded uneven rhythm; class `ae-caret` rides the last typed character, then blinks until `caretUntil`; `ae-caret-pre` marks the first character for 0.4 s before typing. Style it: `#cmd .ae-caret::after { content: ""; display: inline-block; width: 0.55em; height: 1em; background: ...; }`. Returns the end time |
| `trackIn(tl, el, at, { from, to, duration })` | tracking settle (titles only, never reel captions) |
| `trackIn(tl, el, at, { glyphs: true, from: 0.35, anchor: 0.5, duration, ease })` | the same settle on each glyph's x instead of letter-spacing (which can step in whole pixels on a slow settle). `from` = extra tracking per gap in em; `anchor` 0..1 = the glyph that stays put |
| `scramble(tl, el, at, seconds, { text, glyphs })` | decode left to right |
| `roll(tl, el, ['one', 'two', 'three'], at, { each, land, align })` | slot roll through options, lands on the last |
| `count(tl, el, from, to, at, seconds, { decimals, prefix, suffix, format, ease })` | counter with tabular figures |
| `highlight(tl, bar, at, { from: 'left'|'right' })` | underline or highlight wipe (`scaleX`) |
| `slam(tl, el, at, { by: 'chars', gap: F(1.5), scale: 2.6, yPercent: -6, from, spring: { response: 0.36, overshoot: 7 }, origin })` | characters punch down from a large scale a frame or two apart and settle on the spring; opacity snaps on over 2 frames (never overshoots). Unmasked units. Returns each unit's land time (first frame at full size) for an SFX or a shake |
| `flip(tl, el, at, { by: 'chars', angle: -100, axis: 'x'|'y', duration, spread: 0.25, direction, order, seed, spring: { response: 0.5, overshoot: 4 }, perspective: 900 })` | 3D flip-up: characters hinge up from their baselines in perspective (GSAP `transformPerspective` per unit), swept across the line, each on a spring; opacity over 5 frames |
| `wiggly(tl, el, { amps: { y: 6, rotation: 3 }, freq: 2, seed: 7, at, until, ramp: 0.3, by, mask })` | AE wiggly selector: seeded per-unit jitter on each unit's outer span (mask or wrapper), so it adds to an animator on the inner spans. Reuses the element's existing split: call it after `textRange` / `slam` / `flip`. Returns the outer spans |
| `odometer(tl, el, { from, to, at, duration: 1.4, ease: 'kit.glide', separator, prefix, suffix, pad })` | mechanical counter: the ones spin, higher digits tick over as the ones below pass 9. Whole numbers >= 0; leading zeros hidden (keeping their width: right-align the element) unless `pad`. Tabular figures. `digitRoll(v, k)` is the pure digit position it draws |
| `swap(tl, el, [{ t, text }, ...], { in: 0.5, out: 0.24, overlap: 0.06, ease, outEase })` | word swap: at each `t` the old word leaves up through a mask and the new one rises in. `el` holds the first word; the mask is as wide as the widest word |
| `slot(tl, el, at, { rolls: 7, duration: 0.55, gap: F(1.4), ease: 'kit.land', mode: 'smooth'|'mech', seed: 5, glyphs, jitter, hidden: true })` | per-character slot roll: each character is a strip of seeded glyphs (no descenders) ending on the real one; strips roll in one after another (`mech` steps like a split-flap). Cells are sized by the final glyph (an invisible sizer), clip vertically only and stay hidden until their roll starts. `roll` is the other one: a whole word through options you choose |

## Mattes and paths

| Call | Notes |
|---|---|
| `matte.linear(tl, el, at, seconds, { angle, feather, out, ease })` | AE Linear Wipe with a feathered edge (`mask-image`). angle 90 = left to right |
| `matte.iris(tl, el, at, seconds, { x, y, r0, feather, out, ease })` | circle from a point (px in the element box or '50%') |
| `matte.box(tl, el, at, seconds, { from: 'left'|'right'|'top'|'bottom'|'center'|'x'|'y', radius, out, ease })` | mask expansion (`clip-path: inset`) |
| `matte.track(fillEl, svgMaskId)` | track matte through an SVG `<mask>`; check it in a render once |
| `matte.text(fill, text | [lines], { size: 300, x, y, font, weight: 800, tracking: 0, anchor: 'middle', lineHeight, width, height, id })` | text as a track matte: everything inside `fill` (footage, UI, a gradient) shows only through the glyphs. An SVG `<clipPath>` of live `<text>` (page fonts; load them first) applied as CSS `clip-path`, which Chrome draws on HTML. Hard-edged, alpha-exact. `x`/`y` are px in the fill's box (centre by default). Returns the `<text>` (or a list) to tween its attributes (`attr: { 'font-size', 'letter-spacing' }`); to zoom the type, scale a wrapper of the fill. Owns the fill's `clip-path` |
| `trim(tl, path, at, seconds, { start: [a, b], end: [a, b], offset: [a, b], ease, startEase, endEase, startDelay, endDelay })` | AE Trim Paths on SVG strokes; a fully drawn stroke drops its dash so its shape can keep changing |
| `follow(tl, el, path, at, seconds, { from, to, ease, orient, offsetAngle })` | follow an SVG path with auto-orient. The follower shares the SVG's box, and the viewBox matches its pixel size |

## Transitions (`AE.tx`)

Pass scene wrappers (children of timed `.clip` hosts, never the host). `at` is the seam. Either half may be omitted when it
lives in another composition. Each returns `{ start, end }`.

| Call | Options |
|---|---|
| `tx.whip(tl, { out, in, at, dir, duration = 0.5, distance = 0.55, smear, cover = true, outEase, inEase })` | accelerate off, cut at peak speed, land on `kit.land` at the matched speed; the outgoing keeps covering until the incoming lands |
| `tx.push(tl, { out, in, at, dir, duration = 0.7, ease, smear })` | both travel as one strip |
| `tx.stack(tl, { out, in, at, dir = 'up', duration = 0.8, depth = 0.33, recede = 0.94, darken = 0.45, smear, hideOut })` | parallax push: the new card rides over, the old one recedes, shrinks and darkens |
| `tx.iris(tl, { in, out, at, x, y, r0, duration = 0.6, feather, ease, push, pushScale })` | opens from a point or an object's radius |
| `tx.wipe(tl, { in, out, at, angle = 90, feather = 8, duration = 0.7, parallax = 60, pushScale, hideOut })` | feathered matte wipe; incoming drifts in, outgoing pushes away |
| `tx.zoom(tl, { out, in, at, duration = 0.6, origin, scale, fromScale, blur })` | zoom through a point (not for talking-head intros) |
| `tx.dip(tl, { out, at, frames = 3, amount = 0.4 })` | darken a few frames before a hard cut |
| `tx.bars(tl, { out, in, bars, at, dir = 'left', duration = 0.42, spread = 0.9, hold = 0.06, easeIn = 'ae.punch', easeOut = 'ae.launch' })` | bar sweep: bars (brand colours) sweep across in uneven order and cover the frame at the seam, the scenes swap underneath, the bars carry on and uncover. `bars` sit in a full-frame, overflow-hidden container above both scenes: full-width rows for `left`/`right`, full-height columns for `up`/`down`. The bars own their transform |
| `tx.flip(tl, { out, in, at, axis = 'y', angle = 90, duration = 0.7, scale = 0.86, perspective = 2200, outEase, inEase })` | 3D flip: the outgoing hinges away to edge-on, the cut lands there, the incoming hinges in from the other side at the same angular speed and settles. `axis: 'x'` turns like a lid. Uses `transformPerspective`, so parents are untouched |
| `tx.flash(tl, { el, at, peak = 1, hold = 2, decay = 5, out, in })` | flash frame: the overlay `el` pops to `peak` at the seam, holds `hold` frames, decays over `decay` frames; `out`/`in` hard-cut under it. Harsh over a talking head: for launches and music cuts |

`tx.whip` has no gap (`cover: true` keeps the outgoing travelling under the incoming until it lands), so it stays the default; for
the pan look use `tx.push` with `smear`.

## 3D camera (`AE.camera3d`)

```js
const cam = AE.camera3d(tl, { viewport: '#vp', world: '#world', perspective: 2000,
  keys: [{ t: 0, target: [960, 540, 0], fw: 3000, rx: 24, ry: -12 },
         { t: 0.5, target: [960, 520, 0], fw: 2080, rx: 7, stop: true },
         { t: 4, target: [1400, 580, 600], fw: 1600, ry: 30, focus: 600 }],
  handheld: { amp: 2.5 }, dof: { strength: 9 } });
cam.shake(lands[0], { amp: 22 });
```

Markup: `<div id="vp"><div id="world">` layers with `data-z` `</div></div>`; the world is a frame-sized box at 0,0. AE
conventions: x right, y down, +z farther. An orbit camera: it looks at `target` from a distance, turned around it.

| Option / method | Notes |
|---|---|
| `viewport`, `world` | elements or selectors (defaults `#vp`, `#world`); the viewport gets `perspective` (and `overflow: hidden` unless set), the world `preserve-3d` |
| `perspective` (2000), `width`, `height` | lens in px; frame size (default: the viewport's box) |
| `layers` | which layers get a GSAP `z` from `data-z` (default every `[data-z]` in the world) |
| `keys: [{ t, target: [x, y, z], fw | dist | zoom, rx, ry, rz, focus, stop, ease }]` | `fw` = px of width framed at the target, `dist` = px from the eye, `zoom` = scale at the target. `rx` tilt, `ry` orbit around the target, `rz` roll (degrees). A key only changes what it lists. `t` may be `'+0.5'` |
| `mode: 'auto'` (default) or `'segments'`, `tension`, `ease` | auto glides through every key (only `stop` keys and the ends rest); segments eases and settles at every key, each key's `ease` the curve into it. `dist` always moves in log space |
| `handheld: { amp: 3, rot: 0.12, freq: 0.55, seed, at, until }` | additive seeded breath, ramps in and out over 0.5 s |
| `shake: [{ at, amp: 16, rot: 0.5, freq: 22, decay: 7, duration: 0.7, seed }]` | additive impact shakes (or `cam.shake(at, opts)`) |
| `dof: { strength: 10, max: 16, layers: '[data-dof]' }` | layers marked `data-dof` blur by their depth from the focus plane; key `focus` to rack focus (default: the target's depth) |
| `from` (0), `until` | the driven window; `until` defaults to the composition's duration (pass it on a page without `data-duration`) |
| `.keys(list, opts)`, `.handheld()`, `.shake(at, opts)`, `.dof()`, `.offset(t => ({ tx, ty, tz, dist, rx, ry, rz }))` | chainable; `cam.state(t)` returns `{ tx, ty, tz, dist, rx, ry, rz, focus }` |

Ownership: the camera writes the **world's** CSS transform (never tween the world). Each layer's `z` is a GSAP transform set
once: animate layers' x, y, scale, rotation with GSAP or `keys`, never `z` or a CSS transform string. `dof` owns its layers'
`filter`; a filter flattens a layer's 3D subtree, so keep DOF on flat cards. **Blur:** HyperFrames' engine motion blur skips
everything inside a preserve-3d world (camera moves and movers render sharp), so smear fast movers in the world with
`keys(..., { smear })` or `smear()`, never on a `data-dof` layer (smear a child of it). Nothing may come within ~150 px of the
eye plane (it tears); far layers must still cover the frame at the widest framing. The 2.5D `camera` is unchanged and is
still the lighter choice for plain parallax.

## Finishing (opt-in only)

| Call | Notes |
|---|---|
| `grain(tl, overlay, { opacity: 0.12, amount: 0.55, size: 256, scale, fps: 12, seed: 11, blend: 'overlay', at, until })` | film grain: a seeded noise tile drawn once on a canvas, jumping to a seeded position `fps` times a second (`grainOffset(t, fps, seed, size)` is that position). Owns the overlay's background, opacity and blend. Never a default |
| `rgbSplit(tl, el, at, { px: 10, duration: 0.35, angle: 0 })` | RGB split on a hit: red and blue pull apart by `px` and decay. Owns the element's CSS `filter` while it runs (use a wrapper nothing else filters or smears). A hit, never a look; it looks cheap when repeated |

## Effects (`shatter`, `burst`, `rings`, `blob`, `orbit`, `slices`, `tx.blinds`, `tx.tiles`)

From open-motion's template menu (shatter reveal, particle burst, echo ripple, morphing blob, orbit, glitch, blinds and tile
transitions), built as seek-safe drivers.

| Call | Notes |
|---|---|
| `shatter(tl, el, at, { mode: 'out' | 'in', rows: 5, cols: 4, duration: 0.9, spread: 1, x: 0.5, y: 0.5, seed })` | jittered triangle shards (copies of `el` clipped, computed styles inlined) fly out from (x, y) and fade (`out`, starting at `at`), or fly in and lock together (`in`, whole at `at`). The original hides while shards move. Cut DOM, text and images (canvases and videos copy empty) |
| `burst(tl, box, at, { count: 60, x, y, angle: -90, spread: 120, speed: 1100, gravity: 1800, drag: 2.2, size: 12, colors, shape: 'confetti' | 'dots' | 'sparks', duration: 1.8, seed })` | particles thrown from (x, y) px with gravity and air drag (closed form, so any frame renders alone); confetti flutters, sparks point along their velocity; fades over the last 30 % |
| `rings(tl, box, at, { count: 3, x, y, r1: 380, width: 3, color, gap: 0.14, duration: 1.1, opacity: 0.9 })` | echo rings swell from (x, y) and fade |
| `blob(tl, box, { points: 7, r, wobble: 0.2, speed: 0.5, color, scale, at, until, seed })` | a smooth closed SVG shape whose radii wander on seeded noise; `scale` takes keys (grow it in on a spring) |
| `orbit(tl, els, { cx, cy, rx: 320, ry: 90, speed: 0.15, depth: 0.25, phase, at, until })` | elements circle an ellipse; nearer ones bigger and on top. Owns their transform and z-index |
| `slices(tl, el, at, { count: 8, amount: 60, duration: 0.4, fps: 15, seed })` | horizontal slices jump sideways, re-rolled `fps` times a second, then snap back. A hit, never a look |
| `tx.blinds(tl, { in, out, at, count: 9, dir: 'left' | 'right' | 'up' | 'down', duration: 0.7, ease })` | the incoming shows through stripes that widen until they close; runs `at` to `at + duration` (owns its `mask-image`) |
| `tx.tiles(tl, { in, out, at, cols: 6, rows, order: 'diagonal' | 'center' | 'random', duration: 0.8, tile: 0.32, ease, seed })` | the incoming arrives as tiles growing from their centres; runs `at` to `at + duration` (owns its mask) |

## Shader looks (`AE.shader`)

A WebGL layer drawn as a pure function of time, for textures and image treatments CSS can't do. Menu from
Yuan-ManX/open-motion (MIT); the shaders are rewritten (open-motion's halftone and dither never read the image).

```js
AE.shader(tl, '#bg', { look: 'paper' });                                        // a full-frame texture
AE.shader(tl, '#board', { look: 'dots', scale: 24, x: 0.5, y: 0.3, progress: [[2.1, 0], [3.6, 1, 'ae.easy']] });
AE.shader(tl, '#shot', { look: 'halftone', source: '#receipt', scale: 8, mix: [[4, 0], [5.2, 1, 'ae.easy']] });
AE.shader(tl, '#fx', { look: 'fluted', source: '#footage', amount: [[6, 0], [7, 0.6, 'kit.land']] });   // a <video> works
```

`target`: a `<canvas>`, or any sized box (a canvas filling it is made inside). Every param is a number, a function of `t`,
or keys `[[t, v, ease], ...]` like `keys`. Returns `{ canvas, draw(t), ready }`; `null` (with a warning) without WebGL.

| Option | Notes |
|---|---|
| `look` or `frag` | a look below, or your own GLSL body (`void main()` using the prelude: `fragPx()`, `frameSize()`, `srcAt(p)`, `fbm`, `vnoise`, `hash12`, `luma`, `rot`, `grain(p)`, uniforms `u_time u_c0..u_c3 u_amount u_scale u_speed u_angle u_progress u_x u_y u_clear u_cmyk u_mix`) |
| `colors` | up to 4: `'#hex'`, `'#rrggbbaa'`, `'rgba(...)'`; the look's defaults otherwise |
| `source`, `fit` | the image, canvas or `<video>` a treatment reads (`'cover'` default, `'contain'`, `'stretch'`). A video re-uploads every frame (`live: true` forces it for a canvas you redraw) |
| `at`, `until` | the driven window (default 0 to the composition's `data-duration`) |
| `res` | canvas pixels per CSS px (1). 0.5 is plenty for soft looks (grain, mesh, aurora) |
| `seed` | a different pattern from the same look |

Units: `scale` and `amount` are CSS px where a look says px; `x`, `y` are fractions of the canvas (top-left 0, 0); `angle`
is degrees. `mix` (treatments) fades from the plain source (0) to the full treatment (1): key it for a reveal.

| Look | Params (defaults) | Colours (defaults) |
|---|---|---|
| `paper` | `amount` 1, `scale` 1, `speed` 0 (grain boil at 12 fps) | paper `#F3EFE7` |
| `grain` | `amount` 0.6 (grain), `scale` 1, `speed` 1, `angle` 90 | three stops `#F6EFE6 #EBC9B4 #B9C6E4` |
| `mesh` | `amount` 0.4 (grain), `scale` 1 (warp), `speed` 1 | four fields `#F5E6D8 #E9B9A0 #B8C4E6 #F0D9C4` |
| `dots` | `scale` 24 (spacing px), `amount` 0.09 (radius / spacing), `progress` 0 (pulse 0 -> 1), `x` 0.5, `y` 0.5, `speed` 0 (breathing), `clear` 0 | ground `#F3EFE7`, dot `rgba(20,20,20,.22)`, pulse `#E8663D` |
| `aurora` | `amount` 1, `scale` 1, `speed` 1, `y` 0.4 (curtain line), `clear` 0 | light `#FF8A3D #8B5CF6`, ground `#0B1020` |
| `caustics` | `amount` 1, `scale` 1 (cell), `speed` 1, `clear` 0 | water `#123A40`, light `#D9FBF6` |
| `topo` | `amount` 1.2 (line px), `scale` 1, `speed` 1, `clear` 0 | ground `#F3EFE7`, line `rgba(20,20,20,.2)` |
| `halftone` | `scale` 9 (cell px), `angle` 45, `amount` 1 (contrast), `mix` 1, `cmyk` 0 (1 = four screens), `clear` 0 (dots only) | ink `#161616`, paper `#F3EFE7` |
| `dither` | `scale` 3 (pixel px), `amount` 1.1 (contrast), `mix` 1 | dark `#161616`, light `#F3EFE7` |
| `fluted` | `scale` 34 (rib px), `amount` 0.6 (refraction), `angle` 0, `mix` 1 | none |
| `pixelate` | `scale` 24 (block px; key it down to 1 to resolve), `mix` 1 | none |
| `ripple` | `progress` 0 (0 -> 1), `amount` 12 (push px), `scale` 60 (wavelength px), `x` 0.5, `y` 0.5, `mix` 1 | none |
| `rays` | `amount` 1, `scale` 1 (ray density), `speed` 1, `x` 0.5, `y` -0.05 (the source; below 0 = above the frame), `clear` 0 | light `#FFE2B8`, ground `#17120E` |
| `cells` | `amount` 1 (border), `scale` 1 (cell size), `speed` 1 | fill `#F3EFE7 #E3D6C4`, border `rgba(20,20,20,.28)` |
| `blobs` | `amount` 1 (core), `scale` 1 (blob size), `speed` 1, `clear` 0 | ground `#F3EFE7`, blob `#E8663D`, core `#FFB48A` |
| `chrome` | `amount` 1 (band count), `scale` 1, `speed` 1 | dark `#15171C`, light `#E9EBEF` |
| `foil` | `amount` 1 (colour), `scale` 1, `speed` 1 | none (silver + thin-film rainbow) |
| `plasma` | `amount` 1, `scale` 1, `speed` 1 | `#0B1020 #8B5CF6 #FF8A3D` |
| `smoke` | `amount` 1, `scale` 1, `speed` 1, `clear` 0 | smoke `#F3EFE7`, ground `#121212` |
| `waves` | `amount` 1 (swell), `scale` 1 (line spacing), `speed` 1, `y` 0.5, `clear` 0 | ground `#0E0E10`, lines `rgba(255,255,255,.55)` |
| `lightleak` | `amount` 1, `speed` 1 (always alpha: `mix-blend-mode: screen`) | `#FF6A2B #FFD29A` |
| `burn` | `progress` 0 (0 -> 1 burns the frame out to light), `scale` 1 (alpha; swap scenes under it at full cover, then fade it) | edge `#FF6A2B`, burnt `#FFF4E2` |
| `chroma` | `amount` 14 (px at the edge), `x` 0.5, `y` 0.5, `mix` 1 | none |
| `glitch` | `amount` 1 (0 = clean; key it in bursts), `scale` 1 (band height), `mix` 1 | none |
| `vhs` | `amount` 1, `mix` 1 | none |
| `crt` | `amount` 1 (curve, scanlines, mask; 2 reads on a phone), `mix` 1 | none |
| `thermal` | `amount` 1.2 (contrast), `mix` 1 | none |
| `frost` | `amount` 14 (scatter px), `mix` 1 | none |
| `duotone` | `amount` 1.1 (contrast), `mix` 1 | shadows `#1d2a5c`, highlights `#F6C9A8` |
| `swirl` | `angle` 180 (twist deg; key it), `scale` 420 (radius px), `x` 0.5, `y` 0.5, `mix` 1 | none |
| `warp` | `amount` 40 (push px), `scale` 260 (noise size px), `speed` 1, `mix` 1 | none |
| `dissolve` | `progress` 0 (0 -> 1 burns the source in through noise; 1 -> 0 out), `scale` 1, `mix` 1 | edge `#E8663D` |
| `kaleido` | `scale` 6 (segments), `amount` 1 (zoom), `speed` 1, `x` 0.5, `y` 0.5, `mix` 1 | none |
| `sketch` | `scale` 1.2 (edge reach px), `amount` 2.5 (ink), `mix` 1 | ink `#161616`, paper `#F3EFE7` |

`clear: 1` (dots, aurora, caustics, topo, halftone) draws only the marks, transparent elsewhere, to lay over your own
background. Treatments keep the source's alpha, so a cutout PNG or a head matte stays cut out.

HyperFrames: the layer registers `window.__hf.buildReady['ae-shader-N']` (source decoded, one throwaway draw and a pixel
readback), so the first frame is never blank. Every layer draws in ONE shared WebGL context and copies its pixels to its own
2D canvas, so Chrome's 16-context limit doesn't apply: 50+ layers in one film work. A layer only
draws inside `at`..`until`, so give each a tight window and hide it with `autoAlpha` outside. Renders use the host GPU
locally (`--browser-gpu` auto): 60 s with 50 layers renders in about 3 minutes on a recent Mac.

## Scripts

| Script | What |
|---|---|
| `scripts/hits.py <track> [--beats beats.json] [-o hits.json]` | onsets (with band), strongest hits, downbeats, energy per bar, lifts and dips of a music track; feed it to `AE.beats(json)`. Needs numpy and ffmpeg |
| `scripts/vendor.sh <project>` | copies `ae-motion.js` into `<project>/assets/` |
| `scripts/test.mjs` | headless checks of the math and seek safety |
