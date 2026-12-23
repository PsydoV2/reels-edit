# paperkit components

`PaperReel(RD, P, pop=True, paper="leaf", morph=0.5, keywords=..., face=..., face_y_band=0.20, band_zoom=2.30, ...)` is a
long-video-to-reels `Reel`, so every engine method works. Times are reel seconds; get them with `r.at("spoken words")`.

## Geometry (1080x1920)

| Thing | Value |
|---|---|
| band (split) | x 0, y 1092, w 1080, h 900 (runs off the bottom), radius 64 |
| head-pop headroom | 330 px above the band |
| card | x 108, y 298, 864 x 486 (16:9), radius 34; `zone="card"` / `"slot"` = its centre (540, 541) |
| caption lines | seam 878 (split), chest 1380 (full), b-roll 1190, lockup 1330 |
| chapter | ordinal top 372 (210 px), tile 560 px square centred at y 930 |
| lockup | logo top 220 (230 px), counter top 572, grid top 690 (150 px tiles, 5 per row) |

## Shot changes and pacing

`morph=0.5` (default) makes full <-> split a camera move; `morph=0` is a hard
cut. Full-screen cards (`broll`, `chapter`, `lockup`) get their transitions at build (`_fs_motion`): a smooth slide in from
the speaker's shot, a one-strip push between back-to-back cards, a slide out to the shot (`AE.keys` S-curves with smear,
~130 px a frame at most), all travelling left, with
`AE.drag` follow-through on the inner card. Cards on the paper travel in on `kit.land` (`inUp`, riding in with the
band when their shot starts) and leave on `kit.leave` (`outUp`). One that's covered by a sliding card just stays until
it's covered. `build()` prints `pacing: N shots, a new one every X s`, counting layout changes, full-screen card edges,
card starts and punched jump cuts, and lists holds over 3.5 s.

**`number(t0, t1, to, frm=None, label="", land=None, start=None, dark=False)`**: a spoken number as the paper card.
A 250 px italic serif number counts from `frm` to `to` (eased, landing on `land`), with the label in mono under it.

**`broll(..., stage="auto" | "blur" | "light" | "dark")`**: the stage behind the card. `auto` (the default) measures a
still's brightness: over 150 of 255 it gets `light`, otherwise `blur`. Clips get `blur`. On the blur a white page turns
pale grey and the white caps wash out.

## Methods

**`serif(t0, t1, dark=None, y=None)`**: the captions in DM Serif Display italic caps for a stretch. Black on the
paper (`dark` defaults to True in split), white with a soft shadow over footage.

**`card(src=None, t0=0, t1=None, inner=None, dark=False, fit="cover", pos="50% 0%", push=1.05, outline=None,
media_start=0, sfx=True)`**: the rounded card on the paper. `src` is a png/jpg or a clip (mp4/mov/webm; trimmed with
`media_start`). It's copied into `$P/assets/pz/`. `t1` defaults to the next layout change. `outline=t` draws the
accent trace at t. `inner=` takes html instead of media. It travels up into place and leaves upward.

**`panel(t0, t1=None, dark=True)`**: an empty card (dark radial or white) under an engine figure placed with
`zone="card"`.

**`broll(src, t0, t1, stage="auto", outline=True, fit="cover", pos="50% 50%", media_start=0, y=None, push=1.06)`**:
full-screen b-roll card. A clip plays twice, once in the card and once as the blurred background (both trimmed the
same). It sets the captions to white serif caps at y 1190 (black on the `light` stage).

**`chapter(t0, t1, word, logo=None, img=None, name=None)`**: the cream chapter card. `word` is the ordinal (FIRST,
SECOND, #3, TOOL 4). `logo` is a name from the logo library (`fetch_logo.py` adds one), or pass `img=` for a tile
image. `name` sets the label under the logo in the tile; with `name` and no logo the tile is a wordmark. It mutes the captions for its window.

**`lockup(t0, t1, logo=None, count=None, grid=0, grid_at=None, big=False, words_y=None)`**: the white hook card.
- `count=(from, to, label[, land[, start]])` gives a mono counter that eases from `from` to `to` between `start` and
  `land`. With `land="tiles"` it steps up by one as each grid tile lands.
- `grid=15` gives pastel "?" tiles. `grid=["zoom", ...]` gives real logo tiles. `grid_at` is a time per tile (on the
  word); without it the tiles fill in evenly.
- `big=True`: the number is a 330 px italic serif figure with the label in mono under it.
- It sets the captions to black serif caps at y 1330.

**`cap_style(t0, t1, cls, y=None)`**: any caption look by hand. The classes are `pz-ink` (black grotesk),
`pz-full` (white grotesk, two-tier on keywords), `pz-serif` (+ `pz-dark`). Explicit windows win over the layout's
default look.

## Captions

- The engine chunks with `cap_rule` words=2, chars=13.
- In `full` (no explicit style), a keyword or number ends its line. One or two plain words just before it (gap
  < 0.35 s, no morph between) join it, and the line renders two-tier: small italic serif words over the big grotesk
  word (100 px). A keyword alone is just the big word.
- Layout windows get `pz-ink` (split) or `pz-full` (full) automatically. `serif`, `broll` and `lockup` add their
  own windows, and `chapter` adds a mute.

## Head pop

`build()` cuts the speaker out of `base.mp4` only where the pop can be seen (`_pop_windows`: split stretches minus full-screen
cards, slivers under 0.25 s dropped, padded 0.2 s) and adds `<div id="pzpop">` with one `fg_<start>_<end>.webm` per
window (VP9 with alpha, tracks 3+, `fg.json` keeps each clip's start and length). It sits at z-index 4: above the band,
under the full-screen cards (z 25) and the captions (z 30). The full-screen cards live outside `#fx` (`fs_html`, added
after the pop). The engine's shake puts a transform on `#fx`, which makes it its own stacking context, so cards inside
it drew under the pop. A driver gives it the band's exact
geometry, using the same `layAt` / `zoomAt` / face-anchor math as the engine camera, in a box that reaches 330 px above
the band. In `full` it's hidden. HyperFrames draws video frames as `img.__render_frame__` sized in px when injected;
a CSS rule keeps those at 100% of their box so the frame never lags a layout morph.

One window by hand:

```bash
PY=~/.cache/reels-edit/venv/bin/python
$PY ~/.claude/skills/reels-shared/tools/cutout.py "$P/base.mp4" T0 T1 "$P/fg_x.webm" --kind person
```
