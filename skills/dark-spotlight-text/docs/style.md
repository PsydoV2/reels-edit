# Dark spotlight text: the look, piece by piece

`../examples/bake-rye/index.html` is a whole film written by hand; read it next to this file. This file is the rules.

1. The idea
2. Colour and type
3. The footage: two plates and a cutout
4. The three scene kinds
5. Lockups: where the rows go
6. Scene changes (no hard cuts)
7. Timing words to the voice
8. Sound
9. Kit helpers
10. Things that break

## 1. The idea

The speaker sits small and low in a dark room under one top light. What they say is set as type in the empty space
above the head, a few words at a time, and the one big word of each line tucks slightly behind the hair, which is
what makes it feel like a set instead of captions. Small orange props (a glass phone outline, plus marks, loader
squares, a white streak, a pointer) keep the frame alive between words. Twice a scene the picture turns: a pointer
clicks, the phone collapses into an app icon, the camera eases in, and the lockup swaps to the next line.

Between the shots of the speaker, a black card carries one line with one huge word. That is the whole vocabulary: wide
shot, black card, close shot. Reuse those three before inventing a fourth.

## 2. Colour and type

Black, white, a silver gradient on big words, and one accent: orange `#ff6a1f` (light `#ffb27a`). For your own
colour, replace those two values where they appear in `engine/` (or in one project's `index.html`).

Three voices only:

| Voice | Class | Font | Size | Use |
|---|---|---|---|---|
| thin | `.thin` | Helvetica Neue Light, tracking -0.055em | 56 to 68 px (one `to`/`in` link word at 112) | every ordinary word |
| script | `.script` | Snell Roundhand, orange, thin stroke | 126 to 132 px | one or two words a lockup: the verb or the turn ("bake rye", "within", "more likely") |
| big | `.big` | Helvetica Neue Bold, tracking -0.06em | 166 to 236 px | the one word the line is about, with its full stop |

Big word fills: `.big` white to silver top to bottom with an orange full stop (`<i>.</i>`); `.big.ac` orange to
cream (the close shot, a number); `.big.card` white to orange left to right (black cards, inside `.gl` for the
glow). On footage wrap it in `.sh` (soft shadow). Each animated big word is its own `.big` element: the gradient
does not paint through a transformed child.

Helvetica Neue and Snell Roundhand are macOS system fonts loaded with `local()`. On Linux and WSL Inter Tight and Z003 take their place, so the film looks a little different there.
The lint warning `font_face_local_only` is expected. Inter Tight is bundled as the fallback.

## 3. The footage: two plates and a cutout

`tools/bake.py` frames everything from the face position, so every project gets the same geometry:

| File | In the frame | The face (centre) | Top of the hair |
|---|---|---|---|
| `wide.mp4` | the speaker is small and low, the top 35% is wall (stretched upward if the source has none) | about (540, 1315), 205 px wide | about y 1120 |
| `close.mp4` | head and shoulders, 2.2x the wide size | about (540, 1209), 450 px wide | about y 780 |
| `cut_col.webm` | the real cutout of the speaker with alpha, placed by the `--cw-*` / `--cc-*` variables | | |

Layer order in a footage scene, bottom to top: plate, vignette, top light (`.beam`), props behind the words, the
word rows, **the cutout**, props in front (streak, pointer, badge), foot vignette. The cutout sits over the type,
so anything that reaches below the top of the hair goes behind them.

The room is graded darker than the speaker: `.plate` is `brightness(.78)`, the cutout `brightness(1.04)`. That difference
is what makes the light feel like a spotlight. In the close shot only a band of the cutout is used (`.cutw.band`, the hair), so both layers
share one grade there; a different grade would show a seam at the band's soft lower edge.

If bake.py prints that a framing is off its target, move that scene's rows by the same number of pixels.

## 4. The three scene kinds

Markup for each is in the starter `index.html` and the example. Copy a whole scene and change the ids (`s1` to
`s4`: every id inside starts with the scene's id).

**Wide (beat A), 4.5 to 6 s.** `class="scene wideshot"`. Opens with the phone outline, three plus marks flying in,
loader squares in the big word's slot, the white streak (`comet`) across the top. Lockup A builds on the words.
Then the click: the pointer lands on the pill, the phone collapses into an icon with a tick badge, the plus marks
are sucked into it, the camera starts one slow push to 1.2x, lockup A leaves and lockup B builds in the same
place, its big word popping out of a point with an orange ring (`ringBurst`) behind the head. Before the cut the
upper lines whip away and the big word is left alone for a beat.

**Black card (beat B), 1.5 to 2.2 s.** `class="scene card"`. Dot grid, soft orange glow, vignette. A thin line,
then one huge `.big.card` word, optionally a second smaller bold line under it and a short thin tail. Two thick
white arcs turn slowly around the word. The whole group slides in from one side (alternate sides card to card) and
drifts. Use a card for the line that is a claim or a source rather than a moment of the speaker ("doesn't even have to do
with kneading", "A battered recipe notebook says that").

**Close (beat C), 3 to 4 s.** `class="scene close"`. A slow 5% push for the whole scene (`shotPush`). A thin line
lands word by word, loader squares hold the slot, then two big orange words drop in large and settle (`pop` with
`{s: 1.5, y: 30, d: 0.3}`), the second one behind the top of the hair. Three white outline loops fly in and
settle beside the thin line.

**Rhythm.** About one scene every 3.5 s: five scenes in 18 s, never more than seven. Alternate the speaker and cards
(wide, card, close, card, wide). More changes than that feel restless. Open
on a wide scene and end on the speaker, not on a card.

## 5. Lockups: where the rows go

Everything that matters stays inside the phone safe area: **x 100 to 980, y 270 to 1590, and under x 890 below
y 1150**. Words never sit on the face or chest; the rows live above the head and only the big word touches the hair.

Wide scene, three rows (tops in px, `.row` is full width and centred):

| Row | Top | Size | Notes |
|---|---|---|---|
| thin line | 846 to 852 | 64 to 68 | nudge left with `margin-left:-40px` to `-70px` so it sits over the start of the script |
| script (+ thin tail) | 866 to 878 | 132 (+ 64) | the script overlaps the rows above and below on purpose |
| big word | 998 (226 px) or 1028 (172 px) | long words 172, short words 226 | its lower third is behind the head: bottom edge about 60 px below the top of the hair |
| loader squares | 1062 | 62 px, five of them from x 365 | they sit where the big word will land |

A four-row lockup (the example's last one: "are / 7 times / more likely / to lift that loaf.") starts higher:
698 / 746 (204 px) / 878 (script) / 1034 (thin, last word bold).

Close scene: thin line top 352 (62 px), loader squares top 520, first big word top 404 (236 px), second big word
top 604 with a thin link word before it, cutout band `--bt:660px; --bh:330px`.

Card: thin line top 626 left-aligned at x 158 (60 px), big word top 684 (166 px); or thin 538, big 606 (188 px),
second bold line 786 (98 px), thin tail 894 right-aligned.

Props in the wide scene: phone `left:190 top:600 700x1020`, icon box after the collapse `[440, 620, 200]` (use a
smaller, higher box such as `[450, 508, 180]` when lockup B is four rows), plus marks at (918, 960) big, (150, 786)
and (190, 1262) small. The `into` offsets of each plus mark are the icon's centre minus the mark's own position.
The ring centre is the middle of the new big word.

## 6. Scene changes (no hard cuts)

Every scene change is buffered on both sides, and nothing snaps:

| Change | Out (before the cut) | In (after the cut) |
|---|---|---|
| film opens | | `sIn(1, 0)`: blur 30 px and 1.42x to sharp, 0.7 s power3.out |
| the speaker to card | `sOut(i, C, 1.2)`: defocus and a 6% push, 0.3 s power2.in | `cIn` (card out of blur, 0.6 s) + `cardBody` (words slide in over 0.7 s power3.out) |
| card to the speaker | `sOut(i, C)` with a **film burn** rising through it | burn's bright frame on the cut, then `sIn(n, C)` (0.7 s) |
| click punch-in | | `pushIn`: ONE power3.out curve from the click to 0.3 s before the scene ends |

Moves take about 0.3 s out and 0.6 to 0.8 s in, on power2/power3 or sine. No expo eases, no instant jumps of the
camera. The quick things are the small ones: words (0.2 s), a big word (0.3 to 0.4 s), the loader squares.

Film burns are the 9:16 clips in `assets/burns`, screen blended: made in code, free to use, and you can swap in your
own burn footage (keep `burns.json` in step). Use them on the bigger turns only: in the example that is each cut from a card back to the speaker, two in 18 s. At most
three or four in a film, no clip twice. `tools/burn.py <clip> --cut <frame> --id b1` prints the tag and the
`burnFade()` line; the burn starts a few frames before the cut so red rises through the defocus, its first bright
frame is the first frame of the new scene, and the tail fades over 0.16 s.

**The clip's own jump cuts.** A cut clip still jumps where pauses came out. `jumps.txt` lists those frames. Put the
scene cuts on them (`const C2 = fr(194)`), so each jump hides inside a buffered change. A jump that cannot be a
scene change needs its own buffer.

**Speed of the small things**, in frames at 29.97: loader squares pop 2 frames apart; the phone collapses in 7; a new big word
grows in 9 with a small overshoot; the two upper lines whip out over about 12. Finished lockups hold 0.7 to 1.7 s.

## 7. Timing words to the voice

`words.txt` has every word's start, end and frame. A word appears on the frame the speaker starts saying it (up to two
frames early is fine, never late). Only words the speaker says go on screen, spelled as spoken: no invented numbers,
claims or labels.

- The thin line builds word by word: `lands("#s1a2", [t1, t2, t3])`, one time per `.w` span.
- The script word writes on over the time the speaker takes to say it: `writeOn(sel, start, end - start)`.
- The big word lands on its own start time. The loader squares pop on the words before it (one per word, or
  evenly spaced) and wipe 0.05 s before it lands, so the slot is never empty while the speaker is getting there.
- The click goes where the sentence turns (between "…weekday." and "I check…"), not on a word.
- Leave the finished lockup alone for at least 0.7 s before anything leaves.

## 8. Sound

Voice at 1.0, music bed at 0.26 (`reels-shared/kit/music/bed-steady.wav` by default, fade out over the last 1.6 s), quiet effects from
`assets/audio`. Every effect belongs to something visible:

| File | Length | Use | Start | Volume |
|---|---|---|---|---|
| `whoosh_soft.wav` | 0.90 | every scene change, and the click push | change - 0.21; click + 0.02 | 0.24 to 0.28 |
| `whoosh1.wav` | 0.90 | the speaker to card (a little harder) | cut - 0.22 | 0.28 |
| `swish2.wav` | 0.19 | a big word sliding in, a line whipping out | 0.02 before the move | 0.20 to 0.30 |
| `swish1.wav` | 0.67 | the upper lines whipping away before a cut | with the first whip | 0.22 |
| `tick1`, `tick2` | 0.17 / 0.19 | loader squares (alternate them), the click (tick2 at 0.50) | on the pop | 0.22 to 0.30 |
| `pop1`, `pop2` | 0.26 / 0.19 | a big word landing | on the landing | 0.36 to 0.42 |
| `ding2.wav` | 1.20 | the tick badge after the click | pop + 0.015 | 0.22 |

Every `<audio>` needs an `id`, `class="clip"`, `data-start`, `data-duration`, `data-volume`. Target about -14 LUFS
with peaks under -1 dBFS (`finish.sh` prints both; pass a gain if needed). The effects and the music
beds were made in code and are free to use; swap in your own licensed files if you like.

## 9. Kit helpers (in every index.html, from engine/kit.js)

| Helper | What it does |
|---|---|
| `fr(n)` | time on the edge of frame n; every cut uses it |
| `win(i, a, b)` | scene `#si` is visible from a to b (b null = to the end) |
| `sIn(i, t, z, d)` / `sOut(i, t, s0, d)` | footage scene in (defocus pull-back) / any scene out (defocus + push; s0 = current scale) |
| `cIn(i, t)`, `cardBody(i, a, b, dir, arcs)`, `glowUp(sel, t)` | black card in, its slide/drift/arcs (dir -1 from the left, 1 from the right), glow swell under the big word |
| `burnFade(sel, cut, hold)` | fades a burn's tail (line printed by burn.py) |
| `pushIn(i, t, tEnd, s)` | the click punch-in, one curve to 1.2x |
| `shotPush(i, a, b, s, fx, fy)` | slow push of plate and cutout together about one frame point (close scenes) |
| `lands(sel, [t…], o)`, `land(el, t, o)` | thin words slide in from the right out of blur (`o.c0` start tint) |
| `rises(sel, [t…])` | words rise in (second line on a card) |
| `revealRL(sel, t, d)` | thin line appears letter by letter, last letter first (the opening line only) |
| `writeOn(sel, t, d, later)` | script word writes on with a hot edge; `later` = true when it starts hidden |
| `slideIn(sel, t, {x, d})` | big word shoots in from the side, smeared |
| `pop(sel, t, {s, y, d})` | big word grows from a point (default) or drops in large (`s: 1.5`) |
| `shrinkOut`, `whipOut`, `ghostOut` | big word shrinks away / lines leave right, smeared / thin line ghosts out |
| `squares(box, [t×5], tOut)` | loader squares pop, shimmer, wipe |
| `plus(sel, t, from, tSwap, into)` | plus mark flies in, turns every 0.64 s, is sucked into the icon at the swap |
| `comet(cls, t, d, ease)` | white streak along the three stacked paths with that class |
| `pointer(cur, badge, tIn, tClick, pillXY, badgeXY)` | pointer drifts to the pill, clicks, becomes the tick badge |
| `collapse(phone, pill, t, [left, top, size])` | phone outline becomes the app icon |
| `ringBurst(sel, t, cx, cy, R)` | orange hand-drawn loop bursts from behind the big word |
| `loopsIn([[sel, r, x, y, delay]…], t)` | white outline loops fly in and settle |
| `drive(t, d, fn, ease)` | call fn(0..1) from the timeline; for anything procedural |

## 10. Things that break

- **Procedural effects must go through `drive()`**. The renderer only seeks; anything set from `onUpdate`, a timer
  or `Math.random()` shows in preview and is wrong in the render. No `repeat: -1`.
- **Never ease a blur with an overshoot** (`back.out`, `elastic`). A negative `blur()` is invalid CSS, the browser
  keeps the old value and the word stays blurred. `pop()` splits scale (back ease) from blur and opacity (power2).
- **A second tween on the same property needs `immediateRender: false`** in its `fromTo` (see `sOut`, `burnFade`),
  or its start values are applied at time 0.
- **Cut times on frame edges** (`fr(n)`). A cut between frames flickers after the 240 fps blend.
- **Plate and cutout videos: `data-media-start` equals `data-start`** (film time is clip time). Burn videos use
  `data-media-start="0"`. Every timed element has `class="clip"`, `data-start`, `data-duration`; scenes are plain
  divs shown with `win()`. Never tween `display` or `visibility` on a `.clip`.
- **CSS `filter` is applied before `clip-path`**: to blur a clipped shape, put the blur on a wrapper and the clip
  on a child (the `.beam` and its `<i>`).
- **Gradient text does not paint through transformed children**: animate the whole `.big` element, one per word.
- `offsetLeft` is read at load by `collapse` and `shotPush`: give the phone its position inline, as in the starter.
- Lint attributes that are fine here: `data-layout-allow-overflow` and `data-layout-allow-overlap` on scenes,
  `data-layout-allow-occlusion` on rows. Expected warnings: `font_face_local_only`, `outside_safe_zone` for the
  TikTok right edge on a wide big word, `text_occluded` info for the word behind the head.
- ffmpeg: H.264 needs even sizes; single-image outputs need `-update 1`; to read `cut_col.webm` with alpha put
  `-c:v libvpx-vp9` before `-i`.
- A computer monitor in the shot must stay out of both crops or unreadable. Check the bake sheet.
