# fx: effects for HyperFrames

Small DOM + GSAP effects in one house look, one file each.

Used through `ytkit.Comp.fx(name, t0, t1, box=None, z=20, **opts)`; try one with `fx/lab.py`.

## Contract (every effect)

- `FX.<name> = function (tl, root, o)` in `fx/<name>.js`. `root` is an absolutely positioned box the caller sized
  (`o.w`, `o.h` in px); the effect builds its DOM inside it and never touches anything outside, except a node named
  by `o.target` (a selector such as `"#cam"`) for camera-style effects.
- Tweens go on the shared paused timeline `tl` at ABSOLUTE times between `o.t0` and `o.t1` (seconds). The effect
  must look right for any `t1 - t0` in its documented range: scale its timings to the window.
- Deterministic and seek-safe: no clocks, no requestAnimationFrame, randomness only from `FX.rng(seed)`, per-frame
  work only through `FX.driver(tl, t0, t1, fn)` with `fn` a pure function of time. Canvas 2D is fine; no WebGL.
- Brand defaults from `FX.brand`: orange #FF6A13 / #FF8A3D, a little blue #4C8DFF, black, white, cream #F4EDE3;
  Montserrat (600 for sentences, 800-900 for display), Instrument Serif italic for the one accent word, JetBrains
  Mono for small labels. Change the house palette in `fx/_base.js`; colours and
  fonts also stay overridable through `o`.
- `o.bg`: omitted or `null` draws over the footage (transparent); a colour makes the effect a full-frame card.
- Options are documented in the file's header comment.

## Effects

Each file's header comment has every option, the beat-time options and a good duration range.

### Transitions and camera

| Effect | What it does | Options |
|---|---|---|
| `soft_blur` | The calm change of topic: the footage goes out of focus, its cut happens while it is soft, and it comes back sharp. 0.6-1.2 s | `target`, `cut`, `most` |
| `white_flash` | A soft flash of light over a cut: up in three frames, one frame held on the cut, then it clears. Overlay only. 0.25-0.6 s | `cut`, `color`, `strength` |
| `cam_shake` | Decaying deterministic shake of `o.target` (seeded layered sines, attack, exp decay tapered to zero, auto overscale so no edge shows); stacks with the other camera effects. 0.25-1.2 s | `target`, `amp` 14, `rot`, `freq`, `decay`, `attack`, `axis`, `cover`, `seed` |
| `light_hit` | Brief warm light leak on a beat: orange bloom with a hot cream core and anamorphic streak from one side, screen-blended, flickers and burns off. 0.35-1.5 s | `side` or `at`, `drift`, `intensity`, `color`, `color2`, `core`, `streak`, `wash`, `attack`, `blend`, `seed` |

### Screens and numbers

| Effect | What it does | Options |
|---|---|---|
| `click_demo` | A pointer crosses a screenshot and presses a button on the word; the page leans in, the button darkens, a ring opens, and a line of text can say what happened. 3-8 s | `src`, `url`, region (`capture` + `find` or `select`, or `rect`), `size`, `at_click`, `travel`, `lean`, `note`, `accent`, `bg` |
| `screen_change` | The old page steps back, left and grey; the new one comes up in front on the right, so both can be compared. 3-9 s | `src`, `src2`, `url`, `url2`, `size`, `size2`, `label`, `label2`, `at_change`, `bg` |
| `count_up` | One number on a card counting to its value, a line under it and a bar that fills. Side column or full frame. 2-6 s | `value`, `from`, `before`, `after`, `decimals`, `label`, `at_count`, `count_dur`, `size`, `color`, `bg` |
| `stat_line` | A big tabular number counting up while a line chart draws itself rising, live dot and ring at the end | `value`, `from`, `prefix`, `suffix`, `compact`, `label`, `accent`, `at_count`, `count_dur`, `points`, `out` |

### Titles, lists and figures

| Effect | What it does | Options |
|---|---|---|
| `cover_title` | `font` anton (default) / sans / serif.  Magazine-cover title BEHIND the speaker in intro cutout scenes: one or two huge words fill the width at head height, each rises on its spoken time, the block drifts larger, soft orange glow behind them; they overlap the middle and it still reads | `words`/`text`, `lines`, `y`, `fill`, `color`, `accent`, `outline`, `drift`, `glow`, `kicker`, `out` |
| `kinetic_type` | Words rise out of masks on their spoken times; one serif accent word or an orange bar behind "mark" words; fast mask-down exit | `words`/`text`, `accent`, `mark`, `size`, `weight`, `align`, `color`, `accentColor`, `upper`, `valign`, `lines` (word counts per line), `out` |
| `versus` | Wrong way ✕ / Right way ✓ panels landing on their words; the wrong side dims and gets struck through | `left`, `right`, `at_left`, `at_right`, `leftNote`, `rightNote`, `size`, `accent`, `out` |
| `check_list` | Calm-glass rows landing on their spoken words, each ring fills orange and draws a check; lead text + one serif accent per row | `rows` [[lead, accent, t]], `size`, `gap`, `out` |
| `tool_stack` | Calm-glass chips (real logo tile + name + mono sub) landing one by one beside the speaker, all one width, an orange rail drawing along them. ~520 wide | `items` [[logo, name, t, sub]], `side`, `kicker`, `size`, `gap`, `out` |
| `edit_timeline` | (`clip_times` lands clips on given times; no footer unless `at_badge`) A small editor timeline in calm glass building itself beside the speaker: tracks fill with clips, the voice track grows a waveform, a playhead sweeps, and an "Edited by <logo> <brand>" badge lands on its word. ~640x400 | `title`, `tracks`, `at_clips`, `stagger`, `at_play`, `play_dur`, `at_badge`, `badge`, `brand`, `logo`, `dark`, `out` |
| `claude_link` | A spinning logo (Claude) on one side sends glowing pulses along an arc to a target on the other side; pair with `edit_timeline(clip_times=...)` so each pulse lands as an edit. On the behind layer of a cutout scene the light passes behind the speaker | `logo`, `at`, `size`, `to`, `lift`, `sends`, `travel`, `spin`, `color`, `out` |
| `ad_grid` | A spinning logo tile spits out a grid of small portrait ad cards while a big counter climbs to the total ("50 posters in one afternoon"); calm glass, ~560x520 | `logo`, `count`, `cols`, `at_fill`, `fill_dur`, `unit`, `size`, `out` |

### Lines and comments

| Effect | What it does | Options |
|---|---|---|
| `blur_line` | A sentence whose words rise out of a blur on their spoken times; serif accent words. Side columns and the chest band in intros | `text` or `words`, `accent`, `size`, `align`, `shade`, `kicker`, `pill` (avoid: shows empty before the words) |
| `comment_card` | A YouTube-style comment in calm glass; the words read aloud light up orange | `handle`, `age`, `text`, `likes`, `index` ("03 / 15"), `read` [[w,t]], `avatar`, `size`, `dark` |

## Notes

- Never put two timeline `set`s on the same element at t = 0 (seeking drops one): put the start state on with
  `gsap.set` and the first change at `Math.max(t0, .001)`. Don't pre-offset elements in CSS transforms that GSAP then
  animates with percent values (GSAP reads the CSS offset as pixels and the element never arrives).
- Effects that move the footage (`soft_blur`, `cam_shake`) go through `FX.camera(target)` in `_base.js`, so they add to each other and to
  GSAP punch-ins, and let go of the target after `t1`.
- `click_demo` and `screen_change` draw their page with `FX.page` in `_base.js`, from still captures. Regions come from the capture's JSON:
  `capture=json.load(open(png[:-4] + ".json")), find="..."` or `select="#id"`, or give `rect=[x, y, w, h]` in image pixels
  (add `size=[W, H]` if the image is not 2880x1800). For zooms, highlights and circles on a page use `screenkit` (`reference/screens.md`).
