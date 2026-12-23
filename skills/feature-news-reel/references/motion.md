# Motion: motion-toolkit and motion-kit in the explainer

The **motion-toolkit** skill (`~/.claude/skills/motion-toolkit`, `window.AE`) is this skill's motion layer. It builds on Hugh
Phan's motion-kit (MIT, in `references/motion-kit/`).

**Who decides what:**
- **This skill:** the structure. That covers the canvas and its areas, which beat goes where, the word timing (`W[i]`), the
  UI rebuilds and the receipts.
- **motion-toolkit:** how things move. It wins wherever it and motion-kit differ.
- **motion-kit:** still supplies the curve names (`kit.land`, `kit.heavy`, ...) and the kit helpers below.

## 0. How it's wired

- **Loading:** `build.py` copies `~/.claude/skills/motion-toolkit/ae-motion.js` into the project's `assets/` once, then loads it
  after GSAP in `index.html` and in the composition. To take a newer version, delete `assets/ae-motion.js`.
- **The camera:** `camSet` / `camTo` / `camFly` / `camPush` only queue moves. `src/scenes/99_end.js` calls `camFinish()`,
  which:
  - builds three AE keyframe tracks (X, Y, log zoom) driven onto `WORLD`
  - adds a handheld breath on `RIG` (`CAM_HANDHELD` px, 2.5 by default; 0 turns it off)
  - throws if two moves overlap
- **New motion is written with AE:**

| Moment | AE call |
|---|---|
| A card, window or tile thrown in | `cutOn(el, t)`, then `AE.keys(tl, el, { y: [[t, 160], [t + 0.8, 0, 'kit.land']], scale: [[t, .94], [t + .8, 1, 'spring(0.45,0.8)']] }, { smear: { max: 24 } })` |
| A tick drawing, a line or an underline | `AE.trim(tl, path, t, 0.26, { end: [0, 1], ease: 'kit.land' })` |
| Someone typing (a prompt, a caption, a field) | `AE.typeOn(tl, el, t, { cps, jitter: 0.35, seed })` |
| A number | `AE.count` (or the kit's `countTo`) |
| A title | `AE.textRange` (by chars from their masks). Supporting text still just `cutOn`s |
| A scene change | `AE.tx.stack / wipe / iris / flip / dip / whip / push`: 3-5 kinds per film, each caused by something on screen |
| A value over time | `AE.track` + `AE.drive` (seek-safe, one driver per property) |

Three of these are ready-made in `00_setup.js`: `landIn(el, t, {x, y, rot, scale, smear})` throws an object in,
`tickMark(p, x, y, s).done(t)` fills a status ring and draws its tick, and `typeIn(el, t0, t1)` types text that is already in
the element.

**motion-toolkit's rules that change this format:**
- **Holds:** a landed thing is dead still. Life goes to the camera (handheld, at most 3 px) or to the next element. No
  breathing or pulsing loops on UI, and no slow creeping push late in a scene. `camPush`, if used at all, goes early in a
  hold.
- **Blur:** blur belongs to speed. Use `smear` on the few fast movers, and never blur in type.
- **Bounces:** one visible bounce per scene, only where it's physical.
- **Transitions:** 3-5 kinds per film, each with an on-screen cause. The cut lands on the fastest frame.
- **Sizes:** text stays inside x 100-980 and y 270-1590, and left of x 890 below y 1150 (the apps' buttons).

## 1. Register

| Moment | Register | Curves |
|---|---|---|
| Most of the film | Explainer / editorial: clear cause and effect, a guided eye | `EZ.land`, `EZ.heavy`, `EZ.reveal` |
| Inside the product (modals, pages, the composer) | Technical / product: precise, out of the way | `EZ.ui` / `EZ.uiOut` (Material 3 emphasized), `carbon.productive.*` |
| The payoff: the badge, "Approved", the result | One expressive moment per film | a spring at damping 0.65-0.75, or `carbon.expressive.*` |

## 2. What each element's move is

Decide the treatment before the curve. Most supporting text cuts on.

| Element | Move | Helper |
|---|---|---|
| Narration sentence | cuts on, each word darkens as it is said, cuts off | `say()` (automatic) |
| Labels, source lines, node labels, table cells, tile captions | hard cut on its word | `cutOn(el, t)` |
| Anything being typed: a question, a search, a field, the CTA keyword | types on | `typeWrap` (wraps on words) or `typeOn` (one line, stepped clip) |
| IDs, codes, data, a verification code | decodes | `scramble(el, t, seconds)` |
| A title or lockup (product name, end card) | tracking settles | `trackIn(el, t)` |
| Cards, windows, tiles, chips, headline crops | travels in on `kit.land`, duration from distance, opacity snaps on in 5 frames | `appear(el, t, d?, from)` |
| The payoff (badge, approved, live) | spring landing | `popIn(el, t, response)` or `spring()` |
| A stamp ("Not claimed") | slams from big on `kit.heavy` | `stamp(el, t)` |
| A list, a row of nodes, a wall of cards | one leads, the rest answer at uneven offsets | `chain(els, t, f)` / `react(i)` |
| Numbers | roll on `kit.land` (race, then settle) | `countTo`, `statTile` |
| Lines, arrows, charts | drawn on (`carbon.expressive.standard`) | `wire`, `arrow`, `lineChart` |
| Emphasis on something already on screen | a wipe | `hilite`, `wipeOn` |
| Leaving | quicker than arriving, accelerating, or a cut, or the camera carries it off | `vanish` (`kit.leave`), `cutOff`, `closeModal` |
| Glide inside an area | `kit.heavy`, duration from distance when none is given | `camTo` |
| Travel between areas | `kit.heavy` travel while the lens pulls back and lands | `camFly` |
| Holds | still; the handheld camera carries them (motion-toolkit) | `CAM_HANDHELD` in `00_setup.js` |
| The cursor | arcs like a hand (x and y on different curves), duration from distance | `curTo`, `click` |

## 3. Rules, as they apply here

**Curves and timing:**
- **No preset eases.** No `power2.out`, `sine.inOut`, `back.out`, and no tween left on GSAP's default. Use an `EZ` curve,
  `curve("easings.outExpo")` or a hand-made `MK.bez(x1, y1, x2, y2)`. A tween written without an ease gets `kit.whip`
  (the timeline default in `00_motion.js`).
- **Durations come from distance and weight:** `dur(px, weight)`, where weight is 0.7 light, 1 normal, 1.35 heavy. The
  words decide *when* something moves; distance decides *how long* the move takes. If the gap before the next word is
  shorter than the move, cut it on instead of squeezing a fast move.
- **Exits run at about 0.65× the entrance** and accelerate out.
- **A lead and its reactions.** Never `t + k * 0.07`. Use `chain(els, t, f)` or `t + react(k)`. A fast 1-3 frame wave across
  many small items (the `dots` grid) is fine.

**Holds and looks:**
- **Holds stay alive.** The handheld camera, typing or a counter carries a hold. The landed thing itself does not move.
- **No AI looks:**
  - no blur-ins
  - no fade on everything
  - no drifting glow orbs (`GLOW = false` in `00_setup.js`)
  - no shimmer text

  Card shadows stay, because the film literally shows a UI.

**Restraint and springs:**
- **Restraint.** The camera's travel is the format's grammar, not a device. On top of it, spend one signature moment per
  film, usually the payoff. Don't spring, slam or scramble every beat.
- **Overshoot is a choice.** Springs at damping 0.65-0.75 are for the payoff and small celebrations (rail checks, ticks).
  UI moves use decelerating curves or damping ≥ 0.8.

## 4. The bindings (`00_motion.js`)

| Name | What it is |
|---|---|
| `EZ.land / heavy / whip / reveal / leave / wind / drift` | motion-kit's own curves, each a character (LIBRARY section 2) |
| `EZ.ui / uiOut / draw / flyOut / flyIn` | Material 3 emphasized curves, Carbon expressive (lines drawing on), and camFly's two lens curves |
| `curve(name)`, `MK.bez(...)` | any library curve by name (`m3.*`, `carbon.*`, `easings.*`, `kit.*`), or your own |
| `dur(px, weight)`, `FR(n)` | duration from distance; `n` frames at 60 fps in seconds |
| `react(i, spread)`, `chain(els, t, f, spread)` | uneven reaction offsets (0, 4, 9, 15, 22, 30 frames) |
| `cutOn`, `cutOff`, `typeOn`, `trackIn`, `scramble`, `revealWords`, `wipeOn` | text treatments. Each hides the element until its time |
| `appear`, `popIn`, `stamp`, `pulse`, `press`, `vanish` | object moves (`00_setup.js`) |
| `arcTo`, `anticipate`, `exitTo` | travel on a bent path, a wind-up before a move, an accelerating exit |
| `spring({response, damping})` | `{ease, duration}`. Use both, and on transforms only (it passes 1, so never on opacity) |
| `wiggle(el, amps, o)`, `loopMove`, `controller` + `linkTo`, `MK.withBounce`, `MK.ramp` | After Effects tools: seeded wiggle (on a wrapper only), loopOut, null + pick-whip, inertial bounce, time remap |

**Engine notes:**
- **Silent seeks.** The renderer seeks silently, and GSAP skips `onUpdate` on a silent seek. The engine copy therefore
  drives scramble, textRange, wiggle and link from a property setter. Don't add `onUpdate` anywhere. Use `ticks.push`, or a
  setter the way the camera does.
- **GSAP is not additive.** Two tweens on the same property of the same element at overlapping times fight. The handheld
  breath goes on `RIG` (the camera's wrapper), never on `WORLD`. Don't `arcTo` an element while `appear` is moving it.
- **The camera is a state.** It is `{X, Y, L = ln(scale)}`, tweened with `fromTo` from the shot before. Zooms are
  geometric and stay centred, and the old rule still holds: two camera moves must not overlap.

## 5. Checks (add to steps 7 and 9)

`scripts/check.sh` runs a motion lint. It warns about any preset ease, blur-in or engine `pop()` in the scenes. Then scrub
the sheets and ask:
- Do several things start on the same frame, or in an even 0.07 s line? Give them a lead and reactions.
- How does each piece of text arrive? If most of it moves in, cut most of it on.
- Do exits run faster than their entrances?
- Count the devices. More than one signature moment is too many.
