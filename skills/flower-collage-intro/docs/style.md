# Flower collage intro: the look, piece by piece

Read `examples/bike-shop/index.html` next to this file; every rule below is visible in it.

## Contents
1. The idea
2. Colour and type
3. The three worlds
4. Scene rhythm (the example, scene by scene)
5. Words
6. Props
7. Transitions and film burns
8. Stop motion and motion blur
9. Sound
10. Kit helpers
11. Things that break

## 1. The idea

A talking-head line becomes a collage. Each sentence is split into scenes of about two seconds. Every scene shows
the words being said, big, landing on the frame they are said, and one picture of the thing being named (a count, a
document card, a clock, a notification). Three "worlds" rotate so the eye gets a new place every cut, but the same
few parts repeat in all of them, which is what makes it one style instead of nine slides.

Consistency comes from few kinds of thing: one navy, one black-and-white sticker cutout, one white number sticker, one
kind of transition plus burns. When adding a scene, reuse a part that already exists before inventing one.

## 2. Colour and type

| Token | Value | Used for |
|---|---|---|
| navy | `#080c1a` (centre `#141b38`, edge `#04060d`) | dark world, the room in footage scenes |
| orange | `#ff6a1f`, light `#ffb27a`, deep `#4a1703`, mid `#c24a0c` | keywords, glows, sticker shadows |
| cream | `#fbe6d2` to `#fff6ec` to white | light collage world |
| ink | `#17110d` | plain words on cream |

For another colour: regenerate the flowers (`THEME=teal OUT=<project>/assets/img tools/flowers.py`), change the
gradients in the kit CSS, and set `accent` and `navy` in `bake.json`.

Type, three voices only:
- **Plain words**: Poppins 500, tight tracking (`.sans`), 64 to 118 px. White on dark (`.wht .tsh`), ink on cream.
- **The keyword**: Instrument Serif italic (`.serif`), 196 to 480 px, always a gradient: `.gC .glowC` on dark
  (cream to orange, with glow), `.gT` on cream (deep brown to orange).
- **Giant caps behind the head**: League Gothic uppercase (`.caps`), 600 to 800 px, fading out at the bottom
  (`.gCapsL` on cream, `.gCapsD` on dark). One short word or number only ("CHAIN", "7x").

Each line is one plain phrase plus one serif keyword. The keyword is the noun or number the sentence is about.

## 3. The three worlds

**Footage** (`.camw > .cam > video.full`, `assets/v/foot.mp4`): the real room graded to navy monochrome with the speaker
in natural colour, a vignette on top. The camera is a slow push on a 2560x1440 plate: `cam(FACE[0], FACE[1], sx,
sy, zoom)` puts the eye line at screen point (sx, sy). Two framings:
- centred, `cam(.., 960, 436, 1.22 → 1.31)`: words either side of the head (right-aligned on the left at
  `right:1138px`, left-aligned on the right at `left:1140px`).
- off to the left, `cam(.., 650, 430, 1.36 → 1.46)`: a text column on the right from `left:1016px`.
A punch-in mid-scene (`1.45 → 1.60` in 0.34 s, `expo.out`) marks a turn inside a sentence.

**Light collage** (`.bgL`, `.dotsL`, `.dotsL2`, `.paper.pstep`): cream paper, dot grids fading in from the corners,
flower branches, the black-and-white sticker cutout, ink words. Always stop motion (section 8). The cutout sits
right of the words or in the middle with caps behind it.

**Dark graphic** (`.bgD`, `.dotsD`, `.hz` glow horizon with a dome, `.edgeD`): navy, an orange horizon glow at the
bottom that rises in, small orange squares drifting up (`.sq`), a rim-lit flower (`*_rim.png` with `.glowF`). Smooth
motion. This is where the diagram of the idea goes: number tiles, a document card, a strike-through.

## 4. Scene rhythm (the example, 18.6 s, 9 scenes, about 2 s each)

| # | Time | World | Motion | What is on screen | Into the next |
|---|---|---|---|---|---|
| 1 | 0.0 | footage, centred | smooth | words either side of the head | push up |
| 2 | 1.8 | light | stop | words left, cutout right, 1 2 3 stickers | push sideways |
| 3 | 3.4 | dark | smooth | three tiles, one lights up, line, big word struck out | **burn** |
| 4 | 6.5 | footage, left | smooth | number chip, three-line column | push down |
| 5 | 8.4 | light | stop | caps behind the cutout, speed streaks | **burn** |
| 6 | 10.0 | dark | smooth | document card builds in mosaic | push sideways |
| 7 | 11.8 | footage, left | smooth | notification card, then a punch-in and a clock | push up |
| 8 | 14.7 | dark | smooth | "7x" caps behind the cutout, count 1 to 7 | push sideways |
| 9 | 16.5 | light | stop | closing line, huge serif word, tick sticker | ends in a **burn** |

Never the same world twice in a row. Footage returns every third scene so it stays the speaker's video. Open on footage
(the face is the hook) and close on a graphic scene, because the film runs about 0.6 s past the clip.

## 5. Words

Every word appears on the frame it is said. Take times from `words.txt` (start, end, frame, word) and check them
against the picture: a word that lands early reads as a mistake.

- `lands("#line", [t1, t2, ...])`: each `.w` word rises 18 px and fades in over 0.16 s. For plain lines.
- `write("#key", t, d)`: the keyword types on letter by letter over `d` (0.2 to 0.3 s), starting on its word time.
- `pop(sel, t)`: scale 1.28 to 1 with a small rotation. For stop-motion scenes, where a rise would stutter.
- A keyword may scale `0.94 → 1.02` slowly after it lands so the scene never sits still.
- Gradient text and `write()`: `write` splits the text into `.ch` spans and the gradient moves onto them. That is
  why the kit declares `.gT .ch` and `.gC .ch`. Put the gradient class on the element you pass to `write` (or on a
  parent); do not add your own inline gradient to a word you will `write`.
- Keep every line inside x 100 to 1820. On footage, no word may cross the face: use the two framings above.

## 6. Props

Small set, reused:
- **Flowers** (`assets/img`): `star_a`, `star_b`, `dahlia`, `sprig`, `branch_a/b/c`, each with a `_rim` version
  for dark scenes. `grow()` them in with a spin, then `drift()` a slow rotation. Two or three per scene, at the
  edges, never over words. On light scenes wrap the image in `.boil` so it jitters with the stop motion.
- **Sticker** (`.stk`, `.chip`, `.tile`): white rounded card with an orange offset shadow and an orange gradient
  numeral or icon. The number chips, the 1 2 3 row, the tick.
- **Orange squares** (`.sq`): two or three, 12 to 22 px, pop in then float up 20 px.
- **Brackets** (`.brk.tl`, `.brk.br`): white corner marks around a card or the face.
- **Highlight bar** (`.hl`): a soft orange band that wipes in under a phrase on cream.
- **Card** (`.card`, `.bar`, `.ico`): a white document card; `pixelReveal()` builds it in mosaic.
- **Notification** (`.noti`) and inline SVG (a clock ring drawn with `draw()`, a strike line).
- **Giant caps** behind the cutout (section 2): layer order is caps, then cutout, then words.

The cutout (`assets/v/cut_bw.webm`, aspect 1264:1216): give its wrapper and the video the same width and height
(for example 1062x1021) and put it bottom-flush (`top` = 1080 minus height, plus about 10). Add `.fadeL` to the
wrapper when the matte ends in a straight line at the sleeve, so the body does not look chopped off. A sprig flower over the faded corner finishes it. `cut.json` gives `face_in_cut`, so the
head centre on screen is `left + fx * width`, `top + fy * height`: centre caps on that.

Media timing: a footage or cutout `<video>` always has `data-media-start` equal to its `data-start`, so the lips
stay on the voice. Its `data-duration` runs to the end of the scene's window.

## 7. Transitions and film burns

Two kinds only.

**Push** `push(old, new, t0, 0.34, axis, dir)`: both scenes travel together, with a directional blur that follows
the real speed. Alternate the axis (y, x, y, x) and vary the direction. Scene windows overlap by the push length:
`win(1, 0, 2.14); win(2, 1.80, ...)`. Whoosh under it.

**Film burn** (clips in `assets/burns`): screen blended, its white
peak exactly on a hard cut, about 0.3 s, three to five per film. One opens the film on its peak, one ends the film
on its peak, the others mark the turns in the story (hook ends, new sentence). Use a clip, not a CSS glow: the moving texture is what sells it.
- `python3 tools/burn.py <clip> --cut <frame>` prints the tag and the `tail()` line. `--open`, `--close END` for
  the bookends. `--list` shows the seven bundled clips.
- A burn cut is a hard cut: `win(a, .., T); win(b, T, ..)` with `T = frame * FR + 0.0005`, plus
  `burnCut(a, b, T)` (a small push-in across the cut).
- `tail()` fades the clip's red wash instead of letting it drop off.
- Do not reuse a clip twice in one film.

## 8. Stop motion and motion blur

Dropping the frame rate in the light scenes gives them the handmade look, and true motion blur makes the fast moves smooth.

- **Stop motion** on light scenes: write the scene inside `stepped("#sN", a, b, () => { ... })`. Inside, use `cur`
  instead of `tl` (the helpers already do). The scene's own timeline is sampled every 3 frames (about 10 fps) and
  `.boil` / `.boilc` wrappers get a small seeded jitter, the paper texture (`.pstep`) jumps. The cutout is baked on
  twos. Footage and dark scenes stay smooth: the contrast is the effect.
- **Motion blur**: the film is rendered at 240 fps and `blend.sh` averages 4 of every 8 sub-frames (a 180 degree
  shutter) down to 29.97. Pushes and fast props blur for real; footage stays sharp; stop-motion scenes stay crisp.
  `finish.sh` does this.
- A number that counts up changes on frame edges, one value a frame (`drive(n * FR, 7 * FR, ...)` in S8).

## 9. Sound

Voice at 1.0, music bed at 0.3 (`bed-steady.wav` from reels-shared by default, fade out over the last 1.6 s), quiet effects from
`assets/audio`. Every effect belongs to something visible. Starts are set so the effect's loudest point lands on
the action:

| File | Peak is at | Use | Volume |
|---|---|---|---|
| `whoosh_soft.wav` | 0.32 s | pushes: start at push start + 0.17 - 0.32 | 0.30 |
| `whoosh1.wav` | 0.38 s | burn cuts: start at cut - 0.38; some pushes | 0.36 / 0.24 |
| `swish1.wav` | 0.19 s | the opening, fast props | 0.20 to 0.26 |
| `riser1.wav` | 0.85 s | the ending: start at END - 0.885 | 0.26 |
| `pop1`, `pop2` | start | stickers, chips, keyword landing | 0.45 to 0.55 |
| `tick1`, `tick2` | start | counts, small things in a row | 0.45 to 0.5 |
| `ding2.wav` | start | a notification | 0.36 |

Every `<audio>` needs an `id`, `class="clip"`, `data-start`, `data-duration`, `data-volume`. Target about -14 LUFS
with peaks under -1 dBFS (`finish.sh` prints both; pass a gain if needed). The effects are made in code and free to use.
If you swap in your own files, measure where each one peaks and shift its start.

## 10. Kit helpers (in every index.html, from engine/kit.js)

| Helper | What it does |
|---|---|
| `win(i, a, b)` | scene `#si` is visible from a to b (b null = to the end) |
| `push(o, n, t0, d, axis, dir, ease)` | scene o leaves, n arrives; axis "x"/"y", dir 1/-1 |
| `burnCut(o, n, t)` | push-in across a hard cut at t (pair with a burn tag) |
| `tail(id, a, b)` | fade a burn layer from a to b |
| `stepped(id, a, b, build)` | run a scene on threes with paper boil |
| `lands(sel, [t...], {y, d})`, `land(sel, t, o)` | words rise in on their times |
| `write(sel, t, d)` | type a keyword on by letter |
| `pop(sel, t, {s, r, d})` | snap in from larger with a tilt |
| `grow(sel, t, {r, r1, d})` | scale from 0 with a spin (flowers, stickers) |
| `drift(sel, t0, t1, from, to)` | slow linear move between two states |
| `draw(sel, t, d)` | draw an SVG path that has `pathLength="1"` |
| `cam(px, py, sx, sy, zoom)` | camera transform putting plate point (px, py) at screen (sx, sy) |
| `pixelReveal(sel, t, d, {w, h, cell, seed})` | mosaic build of a card |
| `drive(t, d, fn, ease, T)` | call fn(0..1) from the timeline; for anything procedural |

## 11. Things that break

- **Procedural effects must go through `drive()`**. GSAP does not fire `onUpdate` on a seek, and the renderer only
  seeks. Anything set from `onUpdate` shows in preview and vanishes in the render.
- **No `<video class="clip">` inside an element that has `data-start`**. Scenes are plain `div.scene` shown and
  hidden with `win()`; only the videos, `#fx` and the audio tags are timed clips.
- **Never tween `display` or `visibility` on a `.clip`**; `win()` sets visibility on the scene div.
- No timers, no `Math.random()` (use `hsh(n)` or `rng(seed)` from the kit), no `repeat: -1`.
- Cut times on frame edges: `frame * FR + 0.0005`. A cut between frames flickers after the 240 fps blend.
- The first frame is the opening burn's white peak and the last is the closing burn's. Pick a cover frame from
  the middle.
- Lint attributes that are fine to use here: `data-layout-allow-overflow`, `data-layout-allow-overlap` and
  `data-layout-allow-occlusion` on scenes and burns (the check may sample a frame where a burn is white).
- ffmpeg: H.264 needs even sizes; single-image outputs need `-update 1`; to read `cut_bw.webm` with alpha put
  `-c:v libvpx-vp9` before `-i`.
