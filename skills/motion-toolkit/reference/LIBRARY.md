# Motion library

Ammunition, not a style. Pick a register, then curves, timing and devices that carry it. Curves, registers, springs and the
timing formula come from hughminhphan/motion-kit (MIT, LIBRARY.md there has sources for every published curve); the AE
mapping, camera, blur and per-skill notes are added here.

## 1. Registers

| Register | Feel | Start from | Timing |
|---|---|---|---|
| Technical / product | precise, efficient | `carbon.productive.*`, `m3.standard*`, `kit.snap`, `kit.whip` | short, few devices |
| Explainer / editorial | clear cause and effect | `kit.land`, `kit.heavy`, `kit.reveal`, `kit.glide` for the camera | distance-driven; camera keeps holds alive |
| Premium / cinematic | weight, long settles | `easings.outExpo`, `easings.inOutQuint`, `kit.heavy`, springs at damping 1 | fewer, bigger moves |
| Launch / expressive | moments meant to be noticed | `carbon.expressive.*`, `kit.whip`, springs 0.7 to 0.8 | snaps against holds |
| Playful | elastic, physical | springs 0.55 to 0.7, `settle(...)` | quicker reactions |
| Calm | breathing, continuous | `easings.inOutSine`, `kit.drift`, linear for constant drift | long, overlapping |

## 2. Curves

| Name | Bezier | Use |
|---|---|---|
| `kit.land` | 0.1, 0.75, 0.15, 1 | arrives at speed, long settle (entrances from off-frame) |
| `kit.heavy` | 0.75, 0, 0.18, 1 | slow push-off, decisive arrival (big objects, camera) |
| `kit.whip` | 0.85, 0, 0.15, 1 | hang, snap, hang (state changes) |
| `kit.reveal` | 0.22, 1, 0.36, 1 | masked type |
| `kit.leave` | 0.55, 0, 0.9, 0.35 | exits, never settles |
| `kit.wind` | 0.45, 0, 0.55, 1 | anticipation |
| `kit.drift` | 0.4, 0, 0.6, 1 | camera breath |
| `kit.glide` | 0.6, 0.05, 0.1, 1 | camera travel that lands just before the payoff |
| `kit.snap` | 0.2, 0.9, 0.1, 1 | crisp UI state change |
| `kit.accel` / `kit.decel` | 0.5, 0, 0.75, 0.25 / 0.25, 0.75, 0.5, 1 | into / out of a seam at 3x average speed (speeds match) |
| `ae.easy` | influence 33.33 / 33.33 | AE Easy Ease (F9) |
| `ae.easyIn` / `ae.easyOut` | AE Easy Ease In / Out | one side eased |
| `ae.arrive` / `ae.depart` | influence 10/85 / 85/10 | leave at speed and land slow / the reverse |
| `ae.strong` | influence 85 / 85 | the curve the demo's race shows |

Also by name: easings.net (`easings.outQuint` and so on), Material 3 (`m3.emphasizedDecelerate`...), IBM Carbon
(`carbon.expressive.entrance`...), speed ramps (`ramp.slowMid`, `ramp.speedUp`, `ramp.slowDown`).

**From an AE graph editor to code.** In AE's Keyframe Velocity dialog, the outgoing handle of key A and the incoming handle of
key B give `influence(outInfluence, inInfluence, outSpeed / avgSpeed, inSpeed / avgSpeed)`. Speeds are 0 for eased keys. The
same numbers go back into AE, CSS `cubic-bezier()` or Blender (handle = key + x*(span), value + y*(delta)).

## 3. Springs

`spring({ response, damping })` returns `{ ease, duration }`. Transforms only (it passes 1). Or set it the way a motion
designer thinks: `spring({ overshoot: 10, duration: 0.6 })` swings 10% past and settles in 0.6 s (overshoot 3 to 5 is felt,
8 to 12 is seen, 20+ is a cartoon).

| damping | Feel |
|---|---|
| 1.0 | no overshoot, long premium tail |
| 0.8 to 0.85 | alive; overshoot felt, not seen (UI, cards) |
| 0.6 to 0.75 | visible settle (keys popping, landings) |
| below 0.55 | cartoon; only for a comic beat |

`response`: 0.25 to 0.35 snappy, 0.35 to 0.5 standard, 0.5 to 0.7 weighty. Something dropped or thrown that keeps its
speed into the stop: `settle('easings.inQuad', seconds)` instead.

## 4. Timing

- Duration from distance and weight (`dur`). A 1560 px heavy throw is about 1.2 s; a 40 px light chip about 0.2 s.
- Exits run 0.6 to 0.7 of the entrance and accelerate out.
- Reactions answer a lead at uneven offsets (`react`). A one-frame wave across many small items is a different, fine thing.
- Phrases start on beats or words (`beats`, `words`); reactions inside a phrase stay off the grid.
- Holds: a line the viewer reads holds about 0.5 s plus 0.3 s a word, and the last line at least 2 s.
- Hold 0.3 to 0.75 s before a payoff, then play it at normal speed.

## 5. Devices (spend them where the story turns)

| Device | Call |
|---|---|
| Arc, anticipation, drag | `arc`, `anticipate`, `drag` |
| Spring land, dropped settle | `spring(...)` in `keys`, `settle(...)` |
| Depth and parallax | `camera` with `data-z` layers (2.5D, cheap); `camera3d` for real orbits and tilts (needs `smear` on fast movers) |
| Continuous motion through keys | `track(keys, { interp: 'auto' })` (AE auto bezier, no stops at middle keys) |
| Slams, flips, wiggles, odometers | `slam`, `flip`, `wiggly`, `odometer`, `slot`, `swap` |
| Music hits | `scripts/hits.py` → `AE.beats(json)`: onsets, strongest hits, downbeats, energy lifts |
| Handheld | `camera({ handheld })`, or `wiggle` on a wrapper |
| Rack focus | `camera({ focus: [[t, z], ...], dof })` |
| Motion blur | `keys(..., { smear })`, or HyperFrames root `data-motion-blur` |
| Range-selector type | `textRange` |
| Trim-path strokes | `trim` |
| Cause and effect | `track` + `drive`, or `controller` + `link` |
| Textures and image treatments | `shader`: `paper`, `grain`, `mesh`, `dots` (pulse), `aurora`, `caustics`, `topo`, `rays`, `cells`, `blobs`, `chrome`, `foil`, `plasma`, `smoke`, `waves`, `lightleak`, `burn`; over an image or footage `halftone`, `dither`, `fluted`, `pixelate`, `ripple`, `chroma`, `glitch`, `vhs`, `crt`, `thermal`, `frost`, `duotone`, `swirl`, `warp`, `dissolve`, `kaleido`, `sketch` |
| Shards, particles, rings | `shatter`, `burst` (confetti / dots / sparks), `rings`, `blob`, `orbit`, `slices`; transitions `tx.blinds`, `tx.tiles` |
| Time remap | `ramp` |
| Transitions with a cause | `tx.*` |

About one signature transition per piece; 3 to 5 transition kinds in a film.

## 6. Text treatments

| Treatment | Reads as | Call |
|---|---|---|
| Hard cut on the word or beat | confident; right for most supporting text | `cut` |
| Range sweep through masks | crafted title | `textRange` |
| Word cascade through masks | kinetic, controlled | `revealWords` |
| Line mask rise | broadcast title | `revealLines` |
| Slot roll | a value or term changing | `roll` |
| Counter | numbers | `count` |
| Type-on | written text (prompts, terminals) | `typeOn` |
| Scramble | IDs, hashes, machine output | `scramble` |
| Underline / highlight wipe | emphasis on a word on screen | `highlight`, or `trim` on a hand-drawn stroke |
| Tracking settle | premium titles only | `trackIn` |

Never the default: opacity fades on everything, blur-in type, glow or shimmer sweeps.

## 7. Per skill

| Skill | Use from here | Keep from the skill |
|---|---|---|
| narrated-motion-graphics | `keys` with springs instead of `back.out` pops; `camera` for its one camera glide; `tx.whip` / `tx.iris` for its smear and flood seams; `smear` instead of tweened `filter: blur` | its looks (loud / soft), its word timing `W[i]`, its gotchas |
| feature-news-reel | `camera` (z-depth, `kit.glide`) for its world flights, one track per axis so moves never jump; `trim` for step rails and connectors; `count` for counters | white product-native look, no music, its UI kit |
| long-video-to-reels | `keys` for figure entrances (curve per property, `react` offsets); `words().at()` for the spoken word; `smear` on fast figures | caption rules (no letter-spacing, on the word), split-screen camera |
| youtube-full-edit | `spring` and `settle` for `screen_change` / `click_demo`; `matte.*` for screen changes | fx catalogue, punch-in limits |
| youtube-hook-intro | `keys` with `kit.glide` or `influence(80, 85)` for elastic push-ins; `beats(128)` to put entrances on the grid | its bans: no flash cuts, zoom-throughs, shakes, glitches |
