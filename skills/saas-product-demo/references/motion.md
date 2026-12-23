# Motion: motion-toolkit in the teaser

Every scene loads `assets/ae-motion.js` (window.AE, vendored by `new_teaser.py`) and `assets/fx.js` (window.VF). The full API is in the `motion-toolkit` skill (`reference/API.md`). This page covers what the teaser uses and the numbers that work.

## Curves and springs
| Move | Use |
|---|---|
| camera hops between UI parts | `AE.C.heavy`, 0.55-0.65 s |
| whip out into the next scene | `AE.C.accel` (ends at full speed into the cut), 0.3 s |
| cursors | `AE.C.glide` |
| claims in / out | rise through masks with `AE.C.land`, leave with `AE.C.leave`, quicker out than in |
| cards landing | `spring(0.42, 0.8)`-ish: damping 0.8-0.85, so the overshoot is felt, not seen |
| end-card dot | spring with a visible settle (damping 0.62) |
| background silk | `AE.C.drift` over the whole scene |

No blur-ins and no fades as the main move. Blur comes from speed: the render blur plus smear.

## Text
- **Claims:** `VF.say(tl, el, "S3", START, { minAt, fallbackAt })`. Each word rises out of its own mask (`vf-mask`) at its spoken time from `assets/vo.js`, and `minAt` holds it until its camera move lands. `VF.wordsOut(tl, el, at)` sends the words up through the same masks, then hides the block (autoAlpha), so the layout checker doesn't see stale text.
- **Name:** `VF.letters(tl, el, at, { dur: 0.9 })` is an AE range selector sweeping the letters up. `AE.textOut` takes them out.
- **Live transcript / typing:** `VF.words(tl, el, at, { mode: "transcript" })` (words ink in two behind the caret) and `VF.typeOn`.
- Words that haven't been said yet take no space (`display:none` until spoken), so the caret follows the last word.

## Camera
One `#xx-cam` div per scene (transform-origin 0 0) holds the rebuilt UI. A camera state is `{scale, x, y}`. To frame a box (left, top, w, h, in UI pixels) at screen point (cx, cy) with scale s, use `x = cx - s*(left + w/2)` and `y = cy - s*(top + h/2)`. Keep claims in the free side of the frame: claim left, UI right, or the reverse. Snapshot every state. It is easy to push rows off the top edge.

## The slot reel (reveal)
`compositions/reveal.html`. These are the template's numbers.
- A reel of N=72 cards at pitch P=122 px, scaled 1.9x, centred where the hero card sits. Cards tilt (`rotationX: -d*15`), shrink (`1 - 0.05*|d|`) and dim (`1 - 0.34*|d|`) with distance d from the centre, like a drum. Cards more than 3.4 away are hidden.
- Arrival: the reel rises from y 760 on `spring(0.42,0.8)`, landing on the music's lift.
- **Spin-up schedule** (pure function of t, built once as a 600 Hz lookup table):
  - hold to beat 2 (`STEP0 = 2*B`)
  - then `STEPS = 5` steps, each `R_STEP = 0.72` of the last interval. The first two land on a clunky spring (`spring(0.26,0.62)`), the rest snap (`AE.C.whip`).
  - then a run with speed `v0·e^(u/TAU)` (`TAU = 0.25`), capped at `VMAX = 70` cards/s.
  - Never jump straight to fast. The speed has to build.
- **Blur:** the render blur can't follow cards moving through a fixed window, so the reel opts out (`data-motion-blur="off"`) and gets `AE.smear` from its real speed: `screen px/frame × 0.25`, capped at 95.
- **World sweep:** the hero card is scaled to 13x and centred, so its gradient fills the frame. It sweeps up from +1420 px on `kit.decel` (2.5 → 2.8125 s), at the reel's direction and speed. Its smear switches off below 18 px/frame, because a light blur on a 13x gradient bands in Chrome. Cut the reel at 2.69 s, once the world covers the frame. The name lands at 2.8125 on the downbeat.
- **Out:** the name and line leave through their masks, and the world folds back into the hero card at scale 1 (`AE.C.heavy`).
- Card ink: glass cards use the product's light ink (`#rv-col { color: var(--ink) }`), and the hero keeps its dark-on-light text.

## Render blur
The root has `data-motion-blur="on" data-motion-blur-shutter="300" data-motion-blur-events="on"`. Events-on blurs the setter-driven `AE.drive` moves. Render at 30 fps: each frame's smear is twice as long as at 60, which reads as light motion blur. The render blur skips preserve-3d movers, so use smear there.

## Seek safety
- Each timeline is registered at `window.__timelines[id]`, paused.
- Per-frame logic goes through `AE.drive(tl, t0, t1, fn)`, which is setter-based. `onUpdate` doesn't fire on silent seeks.
- No `setTimeout`, no runtime `Math.random` (seed it), and no reading `offsetHeight` at build time (scenes are hidden, so it reads 0: hard-code sizes).
